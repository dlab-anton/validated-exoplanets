"""All dips and the star itself in one equation.

    y = sum of d_j m_j + star + noise

The star is a Gaussian process with the covariance a^2 (1+r) exp(-r), r = sqrt(3) |t-t'| / tau (Matern 3/2), and an offset and a slope that are free. With C, the covariance of star and noise, everything that the light says about any
set of dips is in

    b = M' C^-1 y      G = M' C^-1 M      gain in 2 ln L = b' G^-1 b

Nothing is cut out and no line is drawn beside a dip, so a deep dip leaves no false ones around it, and one beside a gap keeps what it is worth.

The process has a state of two numbers (its value and its slope), so C^-1 comes out of a matrix with a band of four: the time goes with the number of points and not with its cube.

Where the program spends its time, fast.py has the same in C (`if fast.on`). What stands here is what it has to be, and what is done where C is not to be had."""
import math

import numpy as np
from scipy.linalg import cholesky_banded, cho_solve_banded
from scipy.ndimage import median_filter
from scipy.optimize import minimize
from scipy.special import gammainc

import fast

fast.check_periods()


class Star:
    """The star in one light curve: C^-1, and the light itself. t in days, y in parts of the light, one white error for all.
    For light in steps of ten minutes or more, as the search has it. In steps of two minutes and with a star that takes 20 days, C^-1 of a constant comes out as the small difference of large numbers, and it is wrong."""
    def __init__(self, t, p):
        self.t, self.p = t, tuple(map(float, p))
        if fast.on:
            fast.star(self)
            return
        a, tau, s = np.exp(self.p)
        x = math.sqrt(3)/tau*np.maximum(np.diff(t), 1e-6)
        e, n = np.exp(-x), len(t)
        # From one point to the next: state -> A state + noise with covariance Q. The slope is counted in units of the time scale
        A = np.array([[e*(1+x), e*x], [-e*x, e*(1-x)]])
        q = a*a*np.array([gammainc(3, 2*x), 2*e*e*x*x, -np.expm1(-2*x)+e*e*(2*x-2*x*x)])    # gammainc(3, 2x) = 1-exp(-2x)(1+2x+2x^2), exact for small steps too
        det = q[0]*q[2]-q[1]**2
        R = np.array([[q[2], -q[1]], [-q[1], q[0]]])/det
        AR = np.einsum("jik,jlk->ilk", A, R)    # A' Q^-1
        ARA = np.einsum("ijk,jlk->ilk", AR, A)
        J = np.zeros((2, 2, n))
        J[0, 0, 0] = J[1, 1, 0] = 1/a**2
        J[:, :, 1:] += R
        J[:, :, :-1] += ARA
        J[0, 0] += 1/s**2
        band = np.zeros((4, 2*n))    # upper form: band[3+i-j, j]
        band[3, 0::2], band[3, 1::2], band[2, 1::2] = J[0, 0], J[1, 1], J[0, 1]
        band[2, 2::2], band[1, 3::2], band[1, 2::2], band[0, 3::2] = -AR[1, 0], -AR[1, 1], -AR[0, 0], -AR[0, 1]
        self.w, self.chol = s**-2, cholesky_banded(band, check_finite=False)
        self.logdet = 2*np.log(self.chol[3]).sum()+np.log(det).sum()+4*math.log(a)+2*n*math.log(s)
        free = np.stack([np.ones(n), (t-t.mean())/max(np.ptp(t), 1e-9)], 1)
        self.solved = self.raw(free)
        self.free, self.inner = free, np.linalg.inv(free.T@self.solved)

    def raw(self, x):
        """C^-1 x without the free offset and slope."""
        if fast.on:
            return fast.raw(self, x)
        wide = np.zeros((2*len(self.t), *x.shape[1:]))
        wide[0::2] = self.w*x
        return self.w*(x-cho_solve_banded((self.chol, False), wide, overwrite_b=True, check_finite=False)[0::2])

    def solve(self, x):
        """C^-1 x, with the offset and the slope of the light curve free."""
        if fast.on:
            return fast.raw(self, x, line=True)
        z = self.raw(x)
        return z-self.solved@(self.inner@(self.free.T@z))

    def misfit(self, y):
        """-2 ln L of a light curve without dips."""
        return float(y@self.solve(y))+self.logdet-np.linalg.slogdet(self.inner)[1]


def learned(t, y, white):
    """How much the star changes and how fast, by the likelihood of the light itself: ln of (amplitude, days, white error)."""
    def cost(p):
        if not (-3 < p[1] < 4 and abs(p[2]-math.log(white)) < 1.5 and math.log(white)-7 < p[0] < 3):
            return 1e300
        try:
            v = Star(t, p).misfit(y)
        except (np.linalg.LinAlgError, ValueError, FloatingPointError):
            return 1e300
        return v if math.isfinite(v) else 1e300
    much = max(1.4826*float(np.median(np.abs(y-np.median(y)))), white/3)
    if fast.on:
        return fast.learned(t, y, much, white)
    tries = [(math.log(much), math.log(d), math.log(white)) for d in (.5, 3.)]    # always from anew: what was learned while a dip was still in the light is a place that the search does not leave again
    got = min((minimize(cost, p, method="Nelder-Mead", options=dict(maxiter=120, xatol=.02, fatol=.1)) for p in tries), key=lambda r: r.fun)
    return tuple(got.x)


def trapezoid(u, days, edge, cad):
    """A dip with its edges, 1 deep: u days from the middle, `days` long altogether, each edge takes the part `edge` of that (above 0, at most a half), and each point was exposed for `cad` days."""
    ramp = lambda u: np.where(u <= -cad/2, 0, np.where(u >= cad/2, u, (u+cad/2)**2/(2*cad)))
    return (ramp(days/2-np.abs(u))-ramp(days/2-edge*days-np.abs(u)))/(edge*days)


def dips_of(star, y, middles, hours, edge, cad, solved=None):
    """(b, G) of one dip with edges (trapezoid) at each of these days, each alone and beside the star, a free offset and a free slope: its depth is b/G, and its weight G. Where no light is, both are 0. `solved`: star.solve(y), if it is known."""
    solved, middles = star.solve(y) if solved is None else solved, np.asarray(middles, float)
    if fast.on:
        return fast.dips_of(star, solved, middles, hours/24, edge, cad)
    b, G = np.zeros((2, len(middles)))
    for i in range(0, len(middles), 64):    # a light curve for each dip: not all at once
        m = trapezoid(star.t[:, None]-middles[i:i+64], hours/24, edge, cad)
        b[i:i+64], G[i:i+64] = m.T@solved, (m*star.solve(m)).sum(0)
    return b, G


def comb_of(star, solved, period, epoch, hours, edge, cad):
    """(b, G) of all dips of a clock together, as one shape with one depth. solved: star.solve(y)."""
    if fast.on:
        return fast.comb_of(star, solved, period, epoch, hours/24, edge, cad)
    m = trapezoid((star.t-epoch+period/2) % period-period/2, hours/24, edge, cad)
    return (float(m@solved), float(m@star.solve(m))) if m.any() else (0., 0.)


def calm(t, y, white):
    """The points that no deep dip has made dark (y counts missing light): the star is learned from these. A dip among them would be learned as something that the star does, and then it would not be seen any more."""
    n = max(5, int(1./max(float(np.median(np.diff(t))), 1e-4)))
    line = median_filter(y, size=2*n+1, mode="nearest")
    dark = y-line > 4*white
    dark = dark & (np.roll(dark, 1) | np.roll(dark, -1))    # one point alone is no dip
    near = np.convolve(dark, np.ones(5), mode="same") > 0
    return ~near


class Weights:
    """m' C^-1 m for any box in one light curve, all of them at once and at a cost that does not depend on how long they are. That was the slow part: one solution of the whole light curve for each box, 450 times slower for light of two minutes.

    The covariance is taken apart into steps from point to point (Kalman filter): what a box leaves behind in the state of the star is carried on by a product of 2x2 matrices. Between its edges a box is a straight line in time, and for a
    straight line the sums over any stretch come out of tables that are made once for the light curve. (From the second specification of the kernel solver, sections 1.3 and 2; checked against Star.solve.)"""
    def __init__(self, star):
        t, n = star.t, len(star.t)
        self.t, self.mid, self.star = t, t.mean(), star
        if fast.on:
            self.X, self.S, self.P, self.H, self.many = fast.weights(t, np.exp(star.p), self.mid)
        else:
            self.tables()
        line = np.stack([np.ones(n), t-self.mid], 1)
        solved = star.raw(line)
        self.inner = np.linalg.inv(line.T@solved)
        self.free = np.concatenate([np.zeros((1, 2, 2)), np.cumsum(solved[:, :, None]*line[:, None], 0)])

    def tables(self):
        t, n, star = self.t, len(self.t), self.star
        a, tau, white = np.exp(star.p)
        r = math.sqrt(3)/tau*np.maximum(np.diff(t), 1e-6)
        e = np.exp(-r)
        go = np.zeros((n, 2, 2))
        go[:-1] = np.stack([np.stack([e*(1+r), e*r], -1), np.stack([-e*r, e*(1-r)], -1)], -2)
        new = a*a*np.stack([gammainc(3, 2*r), 2*e*e*r*r, -np.expm1(-2*r)+e*e*(2*r-2*r*r)], 1)
        f, k, p = np.empty(n), np.empty((n, 2)), (a*a, 0., a*a)
        for i, ((A, B), (C, D)) in enumerate(go.tolist()):    # the filter. Plain numbers, for numpy is slower on single ones
            F = p[0]+white**2
            x, y = p[0]/F, p[1]/F
            f[i], k[i] = F, (x, y)
            if i < n-1:
                u, v, w = p[0]-x*p[0], p[1]-x*p[1], p[2]-y*p[1]
                q = new[i]
                p = float(A*(A*u+B*v)+B*(A*v+B*w)+q[0]), float(A*(C*u+D*v)+B*(C*v+D*w)+q[1]), float(C*(C*u+D*v)+D*(C*v+D*w)+q[2])
        into = np.einsum("nij,nj->ni", go, k)
        step = go.copy()
        step[:, :, 0] -= into
        # What a constant and a straight line leave in the state (X), what they add up to (S), and what a state adds to all that comes after it (P, H)
        X, x = [], [0.]*4
        for ((A, B), (C, D)), (c, d), u in zip(step.tolist(), into.tolist(), (t-self.mid).tolist()):
            X.append(x)
            x = [A*x[0]+B*x[2]+c, A*x[1]+B*x[3]+c*u, C*x[0]+D*x[2]+d, C*x[1]+D*x[3]+d*u]
        self.X = np.array([*X, x]).reshape(n+1, 2, 2)
        line = np.stack([np.ones(n), t-self.mid], 1)
        out = (line-self.X[:n, 0])/np.sqrt(f)[:, None]
        self.S = np.concatenate([np.zeros((1, 2, 2)), np.cumsum(out[:, :, None]*out[:, None], 0)])
        P, H, p, h = [(0.,)*4], [(0.,)*4], (0., 0., 0.), (0.,)*4
        for ((A, B), (C, D)), w, (g, l) in zip(step[::-1].tolist(), (f**-.5)[::-1].tolist(), out[::-1].tolist()):
            m = p[0]*A+p[1]*C, p[0]*B+p[1]*D, p[1]*A+p[2]*C, p[1]*B+p[2]*D
            p = A*m[0]+C*m[2]+w*w, A*m[1]+C*m[3], B*m[1]+D*m[3]
            h = A*h[0]+C*h[2]+w*g, A*h[1]+C*h[3]+w*l, B*h[0]+D*h[2], B*h[1]+D*h[3]
            P.append((p[0], p[1], p[1], p[2])), H.append(h)
        self.P, self.H = (np.array(x[::-1]).reshape(n+1, 2, 2) for x in (P, H))
        # The products of any stretch of steps out of two that are known: each block of 2, 4, 8 ... steps has its products from the middle outwards
        size = 1 << max(1, math.ceil(math.log2(n+1)))
        every, self.many = np.tile(np.eye(2), (size, 1, 1)), []
        every[:n] = step
        half = 1
        while half < size:
            block = every.reshape(-1, 2*half, 2, 2)
            got, one = np.empty_like(block), np.tile(np.eye(2), (len(block), 1, 1))
            for j in range(half-1, -1, -1):
                one = one@block[:, j]
                got[:, j] = one
            one = np.tile(np.eye(2), (len(block), 1, 1))
            for j in range(half, 2*half):
                got[:, j] = one
                one = block[:, j]@one
            self.many.append(got.reshape(size, 2, 2))
            half *= 2
        self.many = np.array(self.many)

    def product(self, a, b):
        """All steps from a to b, one after the other."""
        level = np.floor(np.log2(np.maximum(a ^ b, 1))).astype(int)
        out = self.many[level, b]@self.many[level, a]
        out[a == b] = np.eye(2)
        return out

    def of(self, middle, half, cad):
        """m' C^-1 m of boxes, with the time that each point was exposed, and beside a free offset and slope."""
        ends = np.stack([middle-half-cad/2, middle-half+cad/2, middle+half-cad/2, middle+half+cad/2], 1)
        cut, n = np.searchsorted(self.t, ends), len(middle)
        lines = np.zeros((3, n, 2))    # going down, dark, coming up again: value at self.mid and slope
        lines[0, :, 0], lines[0, :, 1], lines[1, :, 0] = (self.mid-ends[:, 0])/cad, 1/cad, 1
        lines[2, :, 0], lines[2, :, 1] = (ends[:, 3]-self.mid)/cad, -1/cad
        two = lambda x, M, y: np.einsum("ni,nij,nj->n", x, M, y)
        state, total, free = np.zeros((n, 2)), np.zeros(n), np.zeros((n, 2))
        for a, b, c in zip(cut.T[:-1], cut.T[1:], lines):
            off, over = state-np.einsum("nij,nj->ni", self.X[a], c), self.product(a, b)
            back = over.transpose(0, 2, 1)
            total += two(c, self.S[b]-self.S[a], c)-2*two(off, self.H[a]-back@self.H[b], c)+two(off, self.P[a]-back@self.P[b]@over, off)
            state = np.einsum("nij,nj->ni", self.X[b], c)+np.einsum("nij,nj->ni", over, off)
            free += np.einsum("nij,nj->ni", self.free[b]-self.free[a], c)
        return total+two(state, self.P[cut[:, 3]], state)-np.einsum("ni,ij,nj->n", free, self.inner, free)


class Boxes:
    """All boxes of one length in one light curve, one at every step of a clock that all light curves share."""
    def __init__(self, weights, cad, hours, zero, steps):
        t, half = weights.t, hours/48
        step = hours/24/steps
        k = np.arange(math.ceil((t[0]+.6*2*half-zero)/step), math.floor((t[-1]-.6*2*half-zero)/step)+1)
        c = zero+k*step
        seen = lambda a, b: (np.searchsorted(t, b)-np.searchsorted(t, a))*cad/(b-a)
        ok = (2*half >= cad) & (seen(c-half, c+half) >= .7) & (np.minimum(seen(c-3*half, c-half), seen(c+half, c+3*half)) >= .3) if len(k) else np.zeros(0, bool)
        self.k, self.c, self.half, self.cad, self.t = k[ok], c[ok], half, cad, t
        self.G = weights.of(self.c, half, cad) if ok.any() else np.zeros(0)

    def of(self, x):
        """M' x: the sum of x under each box."""
        left = self.t-self.cad/2
        whole = np.concatenate([np.zeros((1, *x.shape[1:])), np.cumsum(x, 0)])
        def up_to(z):
            j = np.searchsorted(left, z)
            part = np.clip((z-left[np.maximum(j-1, 0)])/self.cad, 0, 1)-1
            return whole[j]+np.where(j > 0, part, 0.).reshape(-1, *(1,)*(x.ndim-1))*x[np.maximum(j-1, 0)]
        return up_to(self.c+self.half)-up_to(self.c-self.half)

    def dips(self, star, y, loose=None):
        """(depth, weight) of each box beside the star. `loose`: what is not known of the signals that were taken out of y, one column for each dip and way, as large as it may be. It counts as noise, together with all the rest."""
        if fast.on:
            return fast.dips(self, star, y, loose)
        b, G = self.of(star.solve(y)), self.G
        if loose is not None and loose.shape[1]:
            z = star.solve(loose)
            R, inner = self.of(z), np.linalg.inv(np.eye(loose.shape[1])+loose.T@z)
            b, G = b-R@(inner@(z.T@y)), np.maximum(G-np.einsum("ij,jk,ik->i", R, inner, R), 1e-6*G)
        return b/G, G
