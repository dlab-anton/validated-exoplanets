"""A star with waves of its own. The wave belongs to the star and is no rival of the planets.

    C' = C + X L X'      X: cosine and sine at f and 2f for each wave, in this light curve; L = size^2

The amplitudes and phases are integrated, each light curve has its own, for a star changes from one to the next. Everything that asks a star for C^-1, for ln det or for the weight of a dip gets it with the waves in it. So a planet, a wave or both together need no
decision of their own: the weight of the whole explanation has it. (Woodbury. The determinant is the price of the free amplitudes, so no number of free parameters is counted.)"""
import functools
import math

import numpy as np

import joint


def columns(t, waves):
    """waves: [(frequency per day, size), ...]. The phase is integrated, so any zero of the time does."""
    return np.stack([g(2*math.pi*n*f*(t-t[0])) for f, _ in waves for n in (1, 2) for g in (np.cos, np.sin)], 1)


def sums(t, Z):
    """Three sums along the light curve for each column of Z, out of which against() has every dip."""
    if C is not None:    # the same in decide.c, to the last digit
        t, Z = np.ascontiguousarray(t, float), np.ascontiguousarray(Z, float)
        out = [np.empty((len(t)+1, Z.shape[1])) for _ in range(3)]
        C.sums(len(t), t.ctypes, Z.shape[1], Z.ctypes, *(x.ctypes for x in out))
        return out
    return [np.concatenate([np.zeros((1, Z.shape[1])), np.cumsum(Z*(t-t[0])[:, None]**k, 0)]) for k in (0, 1, 2)]


def against(t, sums, middles, days, edge, cad, columns=None):
    """m' Z for dips at these days: a dip is made of four ramps (joint.trapezoid), and the sum over a ramp comes out of the three sums, however long the dip is. columns: for each day one column of Z, or None for all of them."""
    if C is not None:    # the same in decide.c, to the last digit
        t, middles = np.ascontiguousarray(t, float), np.ascontiguousarray(middles, float)
        if columns is None:
            sums = [np.ascontiguousarray(x) for x in sums]
            out = np.empty((len(middles), sums[0].shape[1]))
            C.against(len(t), t.ctypes, out.shape[1], *(x.ctypes for x in sums), len(middles), middles.ctypes, days, edge, cad, out.ctypes)
        else:
            columns, out = np.ascontiguousarray(np.broadcast_to(columns, middles.shape), np.int64), np.empty(len(middles))
            C.against_one(len(t), t.ctypes, *(x//8 for x in sums[0].strides), *(x.ctypes for x in sums), len(middles), middles.ctypes, columns.ctypes, days, edge, cad, out.ctypes)
        return out
    t0, t, out, middles = t[0], t-t[0], 0., np.asarray(middles, float)
    pick = (lambda x, k: x[k]) if columns is None else (lambda x, k: x[k, columns])
    turn = (lambda x: x[:, None]) if columns is None else (lambda x: x)
    whole = [x[-1] if columns is None else x[-1, columns] for x in sums]
    for sign, at in ((1, -days/2), (-1, -days/2+edge*days), (-1, days/2-edge*days), (1, days/2)):
        c = middles-t0+at
        i, k = np.searchsorted(t, c-cad/2, side="right"), np.searchsorted(t, c+cad/2)
        c, h = turn(c), turn(c-cad/2)
        upper = [pick(x, k) for x in sums]
        bent = [x-pick(y, i) for x, y in zip(upper, sums)]
        out = out+sign*((bent[2]-2*h*bent[1]+h*h*bent[0])/(2*cad)+whole[1]-upper[1]-c*(whole[0]-upper[0]))
    return out/(edge*days)


class Waved:
    def __init__(self, star, waves, basis=None):
        self.star, self.t, self.p, self.w, self.waves = star, star.t, star.p, star.w, waves
        if basis is None:
            self.X = columns(star.t, waves)
            self.Z = star.solve(self.X)
        else:
            self.X, self.Z = (np.concatenate(xs, axis=1) for xs in zip(*(basis[f] for f, _ in waves)))
        size = np.repeat([s for _, s in waves], 4)
        M = np.eye(len(size))+size[:, None]*(self.X.T@self.Z)*size    # I + L^1/2 A L^1/2 stays good for a wave of size 0
        self.inner, self.price = np.ascontiguousarray(size[:, None]*np.linalg.inv(M)*size), np.linalg.slogdet(M)[1]

    @functools.cached_property
    def sums(self):
        # Only evaluating dips needs these three full matrices.
        return sums(self.t, self.Z)

    def solve(self, x):
        z = self.star.solve(x)
        return z-self.Z@(self.inner@(self.X.T@z))

    def misfit(self, y):
        r = self.Z.T@y
        return self.star.misfit(y)-float(r@self.inner@r)+self.price

    def wave(self, y):
        """The likeliest light of the waves in y (which counts missing light)."""
        return self.X@(self.inner@(self.Z.T@y))


class Trials:
    """Reuse the fixed stellar covariance and the waves common to nearby trials.
    fast.raw solves each column independently. Each sine/cosine pair spans
    the full curve, so no lane can shorten the solve. Keep both dense matrix
    products at their original dimensions and in their original order."""
    def __init__(self, stars):
        self.stars = [s.star if isinstance(s, Waved) else s for s in stars]
        self.basis = [{} for s in stars]
        self.last = None

    def __call__(self, waves):
        if not waves:
            return self.stars
        if self.last != waves:
            self.last = list(waves)
            self.models = []
            for s, cache in zip(self.stars, self.basis):
                if joint.fast.on:
                    for f in list(cache):
                        if not any(f == x for x, _ in waves):
                            del cache[f]
                    for f, size in waves:
                        if f not in cache:
                            X = columns(s.t, [(f, size)])
                            cache[f] = X, s.solve(X)
                self.models.append(Waved(s, waves, cache or None))
        return self.models


def star(t, p, waves=()):
    s = joint.Star(t, p)
    return Waved(s, waves) if waves else s


C = None    # the same sum in decide.c, which decide.py puts here


def taken(star, middles, days, edge, cad):
    """The part of the weight of each dip that the waves of the star take."""
    if C is None:
        R = against(star.t, star.sums, middles, days, edge, cad)
        return np.einsum("ij,jk,ik->i", R, star.inner, R)
    middles, out = np.ascontiguousarray(middles, float), np.empty(len(middles))
    C.waves(len(star.t), star.t.ctypes, len(star.inner), *(x.ctypes for x in star.sums), star.inner.ctypes, len(middles), middles.ctypes, days, edge, cad, out.ctypes)
    return out


def dips_of(star, y, middles, hours, edge, cad, solved=None):
    """joint.dips_of for any star."""
    if not isinstance(star, Waved):
        return joint.dips_of(star, y, middles, hours, edge, cad, solved)
    b, G = joint.dips_of(star.star, None, middles, hours, edge, cad, solved=star.solve(y) if solved is None else solved)
    return b, np.where(G > 0, np.maximum(G-taken(star, middles, hours/24, edge, cad), 0), 0)


def comb_of(star, solved, period, epoch, hours, edge, cad):
    """joint.comb_of for any star."""
    if not isinstance(star, Waved):
        return joint.comb_of(star, solved, period, epoch, hours, edge, cad)
    b, G = joint.comb_of(star.star, solved, period, epoch, hours, edge, cad)
    first = np.ceil((star.t[0]-epoch)/period-.5)
    r = against(star.t, star.sums, epoch+period*np.arange(first, np.floor((star.t[-1]-epoch)/period+.5)+1), hours/24, edge, cad).sum(0)
    return b, max(G-float(r@star.inner@r), 0.)
