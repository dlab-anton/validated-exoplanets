"""The slow loops of joint.py and explain.py out of kernels.c, for the program is used on thousands of stars.

At the first use kernels.c is built with gcc into .local/kernels, which git does not see. A copy of the programs without their history (in the repository of a star, or on a rented computer) builds into ~/.cache/autolab/kernels: nothing may come into
such a repository that is not of the CLI. The name of what is built holds a hash of the source, of the options and of the processor, so another version or another computer builds its own. decide.c is built in the same way by decide.py.
Many processes may start at once: each builds under a name of its own and then renames, and a rename is done or not done, never half.

`on` is False if anything is missing: gcc, a processor with AVX2 and FMA, the source, a folder to write to. Then joint.py and explain.py do everything with numpy, more slowly. AUTOLAB_PLAIN=1 asks for that.

What was built is tried before anybody uses it, against sums that are done here in another way. That is no formality: gcc 15.2 with plain -O3 made a wrong program out of this source without a word."""
import ctypes
import hashlib
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np

SOURCE = Path(__file__).resolve().parent/"kernels.c"
ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT/".local"/"kernels" if (ROOT/".git").exists() else Path.home()/".cache"/"autolab"/"kernels"
OPTIONS = ("-O3", "-march=native", "-ffp-contract=off", "-fno-tree-slp-vectorize", "-shared", "-fPIC")    # the third and the fourth each keep gcc 15.2 from its mistake. Nothing is allowed that changes the order of sums
NO_AVX512 = "-mno-avx512f", "-mno-avx512dq", "-mno-avx512bw", "-mno-avx512vl"
if os.environ.get("AUTOLAB_NO_AVX512") == "1":
    OPTIONS += NO_AVX512
NEEDED = {"avx2", "fma"}

whole, real, at = ctypes.c_int64, ctypes.c_double, ctypes.c_void_p
CALLS = dict(    # name: (what it gives, what it takes)
    folds=(None, [at, at, whole, at, whole, whole, at, at, at, at]),
    star=(ctypes.c_int, [at, whole, at, at, at, at, at, at, at]),
    raw=(None, [at, whole, real, at, whole, at]),
    beside_line=(None, [whole, at, at, at, whole, at]),
    dips_of=(None, [at, whole, at, at, at, at, real, at, at, whole, real, real, real, at, at]),
    comb_of=(None, [at, whole, at, at, at, at, real, at, real, real, real, real, real, at, at]),
    pieces=(whole, [at, whole, real, real, at, whole, whole, real, real, real, whole, at, at, at, whole, whole, whole]),
    dips=(whole, [at, whole, real, at, at, at, at, whole, at, at, at, at, at, whole, at, at, at, at, at]),
    learned=(None, [at, at, whole, real, real, at]),
    weights=(None, [at, whole, at, real, at, at, at, at, whole, whole, at]),
    hits=(whole, [at, whole, real, real, real, real, at, at]),
    peaks=(None, [at, at, at, whole, at, whole, at, at, at]),
    fitted=(real, [at, at, at, whole, real, real, real, real, real, whole, ctypes.c_int, at]),
    together=(None, [at, at, whole, at, at, whole, real, real, at]))


def processor():
    """What /proc/cpuinfo says about the first processor: its name and what it can do."""
    try:
        lines = [x.split(":", 1) for x in Path("/proc/cpuinfo").read_text().split("\n\n")[0].splitlines() if ":" in x]
    except OSError:
        return "", set()
    said = {k.strip(): v.strip() for k, v in lines}
    return " ".join(said.get(k, "") for k in ("vendor_id", "cpu family", "model", "stepping", "model name", "flags")), set(said.get("flags", "").split())


def opened(path, calls=CALLS):
    lib = ctypes.CDLL(str(path))
    for name, (gives, takes) in calls.items():
        f = getattr(lib, name)
        f.restype, f.argtypes = gives, takes
    return lib


def right(lib):
    """Does it calculate? The star against its covariance written out in full, and folding against sums made one by one."""
    t = np.cumsum(np.r_[0, np.tile([.007, .007, .02, .007, .5], 12)])
    pars, x = np.array([2e-3, .7, 6e-4]), np.sin(np.arange(3*len(t))**1.3).reshape(-1, 3)
    r = math.sqrt(3)*np.abs(t[:, None]-t)/pars[1]
    C = pars[0]**2*(1+r)*np.exp(-r)+pars[2]**2*np.eye(len(t))
    n, band, tail, two, inner, logdet = len(t), np.empty((len(t), 8)), np.empty((len(t)+1, 4)), np.empty((2, len(t), 2)), np.empty((2, 2)), np.empty(1)
    if lib.star(t.ctypes, n, pars.ctypes, band.ctypes, tail.ctypes, two[0].ctypes, two[1].ctypes, inner.ctypes, logdet.ctypes):
        return False
    z, one = np.empty_like(x), np.empty(n)
    lib.raw(band.ctypes, n, pars[2]**-2, x.ctypes, 3, z.ctypes), lib.raw(band.ctypes, n, pars[2]**-2, x[:, 0].copy().ctypes, 1, one.ctypes)
    true = np.linalg.solve(C, x)
    good = np.allclose(z, true, rtol=0, atol=1e-8*np.abs(true).max()) and np.allclose(one, true[:, 0], rtol=0, atol=1e-8*np.abs(true).max()) and abs(logdet[0]-np.linalg.slogdet(C)[1]) < 1e-6
    middles, line, b, G = np.array([.03, .57, 2.2]), np.stack([np.ones(n), t], 1), *np.empty((2, 3))    # dips with edges, each beside offset and slope
    y = np.linalg.solve(C, x[:, 0])
    y -= np.linalg.solve(C, line)@np.linalg.solve(line.T@np.linalg.solve(C, line), line.T@y)
    lib.dips_of(t.ctypes, n, band.ctypes, tail.ctypes, two[1].ctypes, inner.ctypes, pars[2]**-2, y.ctypes, middles.ctypes, 3, .06, .3, .007, b.ctypes, G.ctypes)
    ramp = lambda u: np.where(u <= -.0035, 0, np.where(u >= .0035, u, (u+.0035)**2/.014))
    m = np.stack([(ramp(.03-np.abs(t-c))-ramp(.012-np.abs(t-c)))/.018 for c in middles], 1)
    z = np.linalg.solve(C, m)
    z -= np.linalg.solve(C, line)@np.linalg.solve(line.T@np.linalg.solve(C, line), line.T@z)
    good = good and np.allclose(b, m.T@y, rtol=1e-7, atol=1e-7*np.abs(b).max()) and np.allclose(G, (m*z).sum(0), rtol=1e-7)
    x, y, out, many, up = np.sin(np.arange(68.)**1.7).astype(np.float32), np.ones(68, np.float32), np.zeros((4, 4)), np.zeros(1, np.int32), np.zeros(1)
    lib.folds(x.ctypes, y.ctypes, 68, np.array([17], np.int32).ctypes, 1, 4, None, out.ctypes, many.ctypes, up.ctypes)
    moves = lambda d: (0, (d//2+1)//2, (d+1)//2, (d+1)//2+(d//2+1)//2)    # by how much row d moves each of the four orbits
    rows = [max(sum(float(x[17*m+(i+k) % 17]) for m, k in enumerate(moves(d)))/2 for i in range(17)) for d in range(4)]
    return bool(good and many[0] == 4 and np.allclose(out[:, 0], sorted(rows, reverse=True), rtol=1e-5))


def wanted():
    """May the C of kernels.c be used here? It needs AVX2 and FMA, and AUTOLAB_PLAIN=1 asks for numpy."""
    return os.environ.get("AUTOLAB_PLAIN", "") in ("", "0") and NEEDED <= processor()[1]


def built(folder=None, source=None, calls=CALLS, right=right, failure=None):
    """Load a checked library. Only kernels.c needs vector instructions."""
    def failed(reason, report=False):
        if failure:
            failure(reason)
        elif report:
            print(reason, file=sys.stderr)
        return None

    if os.environ.get("AUTOLAB_PLAIN", "") not in ("", "0"):
        return failed("AUTOLAB_PLAIN=1 disables C")
    if source is None and not wanted():
        return failed("AVX2 and FMA are required but were not detected")
    source = source or SOURCE
    try:
        folder, key = Path(folder or FOLDER), hashlib.sha256("\0".join([source.read_text(), *OPTIONS, processor()[0]]).encode()).hexdigest()[:24]
        path = folder/f"{source.stem}-{key}.so"
        if not path.is_file():
            if not shutil.which("gcc"):
                return failed(f"gcc not found and no cached build of {source.name}")
            folder.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=folder, prefix="building-") as d:
                new = Path(d)/path.name
                subprocess.run(["gcc", *OPTIONS, "-o", str(new), str(source), "-lm"], check=True, capture_output=True, timeout=300)
                if not right(opened(new, calls)):
                    return failed(f"{source.name} failed its numerical self-test", True)
                os.replace(new, path)
        return opened(path, calls)
    except (OSError, subprocess.SubprocessError, AttributeError) as exc:
        if getattr(exc, "stderr", None):
            return failed(f"gcc does not build {source.name}: {exc.stderr.decode(errors='replace').splitlines()[0]}", True)
        return failed(f"cannot use {source.name}: {exc}")


reason = None


def slow(why):
    """One diagnostic even when both period libraries are unavailable."""
    global reason
    if reason is None:
        reason = why
        print(f"WARNING: period search will run slowly with NumPy ({why})", file=sys.stderr)


# measure and fpp also import the build helper. Only announce a slow
# period search when a period caller actually needs these kernels.
_unavailable = []
C = built(failure=_unavailable.append)
on = C is not None


def check_periods():
    if _unavailable:
        slow(_unavailable[0])


def numbers(x):
    return np.ascontiguousarray(x, np.float64)


# ---------------------------------------------------------------- the star

def star(s):
    """What joint.Star.__init__ works out, put into s."""
    s.t, n, pars = numbers(s.t), len(s.t), np.exp(s.p)
    s.band, s.tail, s.free, s.solved, s.inner, logdet = np.empty((n, 8)), np.empty((n+1, 4)), np.empty((n, 2)), np.empty((n, 2)), np.empty((2, 2)), np.empty(1)
    if C.star(s.t.ctypes, n, pars.ctypes, s.band.ctypes, s.tail.ctypes, s.free.ctypes, s.solved.ctypes, s.inner.ctypes, logdet.ctypes):
        raise np.linalg.LinAlgError("not positive")
    s.w, s.logdet = pars[2]**-2, float(logdet[0])


def raw(s, x, line=False):
    """C^-1 x; with `line`, offset and slope free."""
    x = numbers(x)
    z, many = np.empty_like(x), 1 if x.ndim == 1 else x.shape[1]
    if many:
        C.raw(s.band.ctypes, len(x), s.w, x.ctypes, many, z.ctypes)
        if line:
            C.beside_line(len(x), s.free.ctypes, s.solved.ctypes, s.inner.ctypes, many, z.ctypes)
    return z


def learned(t, y, much, white):
    t, y, best = numbers(t), numbers(y), np.empty(3)
    C.learned(t.ctypes, y.ctypes, len(t), much, white, best.ctypes)
    return tuple(best)


def weights(t, pars, middle):
    """X, S, P, H and the products of joint.Weights."""
    n, levels = len(t), max(1, math.ceil(math.log2(len(t)+1)))
    t, pars, out, many = numbers(t), numbers(pars), np.empty((4, n+1, 2, 2)), np.empty((levels, 1 << levels, 2, 2))
    C.weights(t.ctypes, n, pars.ctypes, middle, *(x.ctypes for x in out), 1 << levels, levels, many.ctypes)
    return (*out, many)


# ---------------------------------------------------------------- dips in one light curve

class Pieces:
    """What Light.loose gives, only where it is not zero: a column has a few points and a light curve has thousands. numpy sees the whole matrix, if it asks."""
    def __init__(self, points):
        self.points, self.many, self.first, self.at, self.val = points, 0, np.zeros(4096, np.int64), np.zeros(4097, np.int64), np.empty(65536)

    @property
    def shape(self):
        return self.points, self.many

    def __array__(self, dtype=None, copy=None):
        out = np.zeros(self.shape, dtype or float)
        for c in range(self.many):
            a, b = self.at[c:c+2]
            out[self.first[c]:self.first[c]+b-a, c] = self.val[a:b]
        return out

    def wider(self):
        self.first, self.at, self.val = np.resize(self.first, 2*len(self.first)), np.resize(self.at, 2*len(self.at)), np.resize(self.val, 2*len(self.val))

    def add(self, t, period, epoch, off, days, piece, much, half):
        """The pieces of all dips of one signal in this light curve."""
        t = numbers(t)
        low, high = (int(np.rint((x-epoch)/period)) for x in t[[0, -1]])
        late = np.interp(np.arange(low, high+1), *zip(*off)) if off else np.zeros(high-low+1)
        while (many := C.pieces(t.ctypes, len(t), period, epoch, late.ctypes, low, high-low+1, days, piece, much, half, self.first.ctypes, self.at.ctypes, self.val.ctypes, self.many, len(self.first), len(self.val))) < 0:
            self.wider()
        self.many = many

    def small(self):
        """Without the empty room, to be kept."""
        self.first, self.at, self.val = self.first[:self.many+1].copy(), self.at[:self.many+1].copy(), self.val[:max(int(self.at[self.many]), 1)].copy()
        return self

    @classmethod
    def of(cls, x):
        """Out of a whole matrix."""
        self, x = cls(len(x)), np.asarray(x, float)
        rows = [np.flatnonzero(c) for c in x.T]
        parts = [x[i[0]:i[-1]+1, c] if len(i) else np.zeros(1) for c, i in enumerate(rows)]
        self.many, self.first, self.at = x.shape[1], np.array([i[0] if len(i) else 0 for i in rows], np.int64), np.cumsum([0, *map(len, parts)]).astype(np.int64)
        self.val = np.concatenate([*parts, np.zeros(1)])
        return self


def edges(t, cad, x):
    """Where an edge lies: behind how many points, and which part of the last one stays outside. As Boxes.of has it."""
    left = t-cad/2
    j = np.searchsorted(left, x)
    return j.astype(np.int32), numbers(np.clip((x-left[np.maximum(j-1, 0)])/cad, 0, 1)-1)


def ends(boxes):
    """Box edges do not change when a different signal is hidden."""
    if not hasattr(boxes, "ends"):
        boxes.ends = *edges(boxes.t, boxes.cad, boxes.c-boxes.half), *edges(boxes.t, boxes.cad, boxes.c+boxes.half)
    return boxes.ends


def dips(boxes, s, y, loose):
    return solve_boxes(ends(boxes), boxes.G, s, y, loose)


def all_dips(boxes, s, y, loose):
    """The piece covariance and its Cholesky factor depend on the star and
    hidden signals alone. Concatenate the right hand sides across lengths.
    The kernel handles each box independently, even across SIMD blocks."""
    edges = tuple(map(np.concatenate, zip(*(ends(b) for b in boxes))))
    G = np.concatenate([b.G for b in boxes])
    v, w = solve_boxes(edges, G, s, y, loose)
    cuts = np.cumsum([len(b.G) for b in boxes[:-1]])
    return zip(np.split(v, cuts), np.split(w, cuts), strict=True)


def solve_boxes(edges, G, s, y, loose):
    loose = loose if loose is None or isinstance(loose, Pieces) else Pieces.of(loose)
    y, G, (v, w), many = numbers(y), numbers(G), np.empty((2, len(G))), loose.many if loose is not None else 0
    # A recursive closure keeps every input and both outputs alive until
    # cyclic GC. Use a stack for retries so each call releases its scratch.
    pending = [(0, len(G))]
    while pending:
        lo, hi = pending.pop()
        status = C.dips(s.band.ctypes, len(y), s.w, s.free.ctypes, s.solved.ctypes, s.inner.ctypes, y.ctypes, hi-lo, *(x[lo:hi].ctypes for x in edges), G[lo:hi].ctypes, many, *((x.ctypes for x in (loose.first, loose.at, loose.val)) if many else (None,)*3), v[lo:hi].ctypes, w[lo:hi].ctypes)
        if status:
            # The concatenated right hand sides need more scratch space than
            # a single length. Retry smaller blocks without dropping a box.
            if hi-lo <= 1:
                raise MemoryError("No room for the piece covariance and a single box")
            mid = (lo+hi)//2
            pending.extend(((mid, hi), (lo, mid)))
    return v, w


def dips_of(s, solved, middles, days, edge, cad):
    middles, solved = numbers(middles), numbers(solved)
    b, G = np.empty((2, len(middles)))
    C.dips_of(s.t.ctypes, len(s.t), s.band.ctypes, s.tail.ctypes, s.solved.ctypes, s.inner.ctypes, s.w, solved.ctypes, middles.ctypes, len(middles), days, edge, cad, b.ctypes, G.ctypes)
    return b, G


def comb_of(s, solved, period, epoch, days, edge, cad):
    b, G = real(), real()
    C.comb_of(s.t.ctypes, len(s.t), s.band.ctypes, s.tail.ctypes, s.solved.ctypes, s.inner.ctypes, s.w, solved.ctypes, period, epoch, days, edge, cad, ctypes.byref(b), ctypes.byref(G))
    return b.value, G.value


# ---------------------------------------------------------------- clocks

class FoldInput:
    """Split the interleaved input once for all period ranges in a search."""
    def __init__(self, both):
        both = np.ascontiguousarray(both, np.complex64)
        self.x, self.y = both.real.copy(), both.imag.copy()
        self.x.flags.writeable = self.y.flags.writeable = False


def folds(both, periods, most, need=None):
    """[(sigma, period, row, phase, how many rows)] and the strongest brightening. need: for each period how many sigma are asked for: only what has more is told, and then nothing of brightenings."""
    if not on or C is None:
        check_periods()
        from explain import folded
        out, up = [], 0.
        for index, p in enumerate(periods):
            sums = folded(both, int(p))
            z = np.where(sums.imag > 0, sums.real/np.sqrt(np.where(sums.imag > 0, sums.imag, 1)), 0)
            at, up = z.argmax(1), max(up, float(-z.min()))
            best = z[np.arange(len(z)), at]
            for i in np.argsort(-best, kind="stable")[:most]:
                score = float(best[i])
                if need is None or score > need[index]*(1-1e-9):
                    out.append((score, int(p), int(i), int(at[i]), len(z)))
        return out, up if need is None else None
    if not isinstance(both, FoldInput):
        both = FoldInput(both)
    x, y, periods = both.x, both.y, np.ascontiguousarray(periods, np.int32)
    out, many, up = np.empty((len(periods), most, 4)), np.empty(len(periods), np.int32), np.zeros(1)
    if need is not None:
        need = numbers(need)
        C.folds(x.ctypes, y.ctypes, len(x), periods.ctypes, len(periods), most, need.ctypes, out.ctypes, many.ctypes, up.ctypes)
        i, k = np.nonzero((np.arange(most) < many[:, None]) & (out[:, :, 0] > need[:, None]*(1-1e-9)))    # the caller asks once more, in units of its own
        return [(z, p, int(row), int(phase), int(rows)) for p, (z, row, phase, rows) in zip(periods[i].tolist(), out[i, k].tolist())], None
    C.folds(x.ctypes, y.ctypes, len(x), periods.ctypes, len(periods), most, None, out.ctypes, many.ctypes, up.ctypes)
    return [(z, p, int(row), int(phase), int(rows)) for p, some, n in zip(periods.tolist(), out.tolist(), many.tolist()) for z, row, phase, rows in some[:n]], float(up[0])


def peaks(task):
    """First two columns of seek.fold. Pad both work arrays for the last vector."""
    k, vw, w, periods, step = task
    k, vw, w, periods = map(numbers, (k, vw, w, periods/step))
    top, low = np.empty((2, int(periods.max())+8))
    out = np.empty((len(periods), 2))
    C.peaks(k.ctypes, vw.ctypes, w.ctypes, len(k), periods.ctypes, len(periods), top.ctypes, low.ctypes, out.ctypes)
    return out


def hits(k, zero, step, period, epoch):
    """(orbits, places in the table) of the steps that lie at the times of a clock."""
    k = np.ascontiguousarray(k, np.int64)
    n, i = np.empty((2, len(k)+1), np.int64)
    many = C.hits(k.ctypes, len(k), zero, step, period, epoch, n.ctypes, i.ctypes)
    return n[:many].copy(), i[:many]


def fitted(k, v, w, zero, step, period, epoch, days, ways, single):
    """(score, where the first dip goes, where the last one goes, first orbit, orbits between them), or None if there is no light."""
    k, v, w, ends = np.ascontiguousarray(k, np.int64), numbers(v), numbers(w), np.empty(4)
    best = C.fitted(k.ctypes, v.ctypes, w.ctypes, len(k), zero, step, period, epoch, days, ways, single, ends.ctypes)
    low, wide, a, b = ends.tolist()
    return (best, a, b, low, wide) if best >= 0 else None


def together(v, w, sizes, shares, often, steps):
    v, w, sizes, shares, out = numbers(v), numbers(w), numbers(sizes), numbers(shares), np.empty(3)
    C.together(v.ctypes, w.ctypes, len(v), sizes.ctypes, shares.ctypes, len(sizes), often, steps, out.ctypes)
    return tuple(map(float, out))
