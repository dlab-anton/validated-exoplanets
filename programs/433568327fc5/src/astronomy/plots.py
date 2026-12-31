"""Draws the figures that draft.py describes. Runs under a Python with matplotlib. Prints one line for each thing it could not draw.

Nothing is placed by hand: legends stand under their panel, never in it. Values of bars stand in the labels beside them. Every
axis leaves room around its data, so that no point is cut at an edge.
"""
import json
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
import numpy as np

INK = ("#1b3a5c", "#c44e1f", "#1a8a72", "#8a5ab8", "#c99a12", "#5d6b7a", "#b0305c")
SHAPES = "osD^vPX"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Latin Modern Roman", "CMU Serif", "STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "cm", "font.size": 9, "axes.titlesize": 9, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.fontsize": 7, "legend.frameon": False,
                     "axes.linewidth": .8, "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True, "pdf.fonttype": 42, "axes.grid": False, "figure.constrained_layout.use": True})


def one(v):
    return v[0] if isinstance(v, list) and v else v


def arr(v):
    return np.array([np.nan if a is None else a for a in (v if isinstance(v, list) else [v])], float)


def dimmed(z, k, u1, u2, rings=40, points=90):
    """Flux of a star with quadratic limb darkening behind a planet: the light of the covered spots, spread evenly over the planet's own disk.
    Rings of the star instead would make a small planet's curve jagged."""
    r = k*np.sqrt((np.arange(rings)+.5)/rings)[:, None]
    a = 2*np.pi*(np.arange(points)+.5)/points
    x, y = r*np.cos(a), r*np.sin(a)
    whole = np.pi*(1-u1/3-u2/6)
    out = np.ones_like(z)
    for i, d in enumerate(z):
        if d < 1+k:
            w = (d+x)**2+y**2
            mu = np.sqrt(np.clip(1-w, 0, None))
            out[i] = 1-(np.where(w < 1, 1-u1*(1-mu)-u2*(1-mu)**2, 0).mean()*np.pi*k**2)/whole
    return out


def fold(ax, m, n, say):
    t, f, P, T = arr(m["time"]), arr(m["flux"]), float(one(m["period"])), float(one(m["t0"]))
    t = np.where(t < 2.4e6, t+2457000, t)
    T = T if T > 2.4e6 else T+2457000
    if np.nanmedian(f) > .5:
        f = (f-1)*1e6
    steps = np.diff(np.unique(t[np.isfinite(t) & np.isfinite(f)]))
    exposure = float(np.median(steps))*24 if len(steps) else 0    # hours
    h = ((t-T+P/2) % P-P/2)*24
    wide = float(m.get("hours", 6))
    ok = np.isfinite(h) & np.isfinite(f) & (np.abs(h) < wide)
    h, f = h[ok], f[ok]
    if len(h) < 20:
        say(f"fold has only {len(h)} points inside {wide} hours")
        return
    step = float(m.get("bin_min", 10))/60
    at = np.floor(h/step)
    x, y, e = [], [], []
    order = f[np.argsort(h, kind="stable")]
    noise = 1.4826*float(np.median(np.abs(np.diff(order))))/math.sqrt(2)
    few = 0
    for b in np.unique(at):
        some = f[at == b]
        # A mean of one or two points has no scatter of its own. It is drawn with that of all, never left out in silence.
        few += len(some) < 3
        x.append(h[at == b].mean()), y.append(some.mean()), e.append((some.std(ddof=1) if len(some) > 2 else noise)/math.sqrt(len(some)))
    if few:
        say(f"look: {few} of {len(x)} means hold one or two points and carry the scatter of all points as error, so the caption has to say it")
    if len(h) < 6000:
        ax.plot(h, f, ".", ms=1.4, color="#c9d1da", zorder=1, rasterized=False, label=m.get("raw", "Single cadences"))
    ax.errorbar(x, y, e, fmt="o", ms=3, lw=.8, color=INK[n % len(INK)], zorder=3, label=m.get("label", "Means"))
    if m.get("model"):
        k, a, b, u1, u2 = (float(one(m["model"][q])) for q in ("rp", "a", "b", "u1", "u2"))
        g = np.linspace(-wide, wide, 500)
        # Long exposures smear ingress and egress. The curve has to be what the telescope would see, not the star at one instant.
        long_ = 1/12 < exposure < 1.1
        each = np.linspace(-.5, .5, 11)*exposure if long_ else [0.]
        seen = np.mean([dimmed(np.sqrt((a*np.sin(2*np.pi*(g+o)/24/P))**2+(b*np.cos(2*np.pi*(g+o)/24/P))**2), k, u1, u2) for o in each], axis=0)
        ax.plot(g, (seen-1)*1e6, color=INK[1], lw=1.6, zorder=4, label=m.get("model_label", "Median model")+(f", {60*exposure:.0f}-min exposures" if long_ else ""))
    s = np.nanpercentile(f, [1, 99]) if len(h) < 6000 else (min(y), max(y))
    low, high = min(min(np.array(y)-e), s[0]), max(max(np.array(y)+e), s[1])
    ax.set_ylim(low-.08*(high-low), high+.08*(high-low))
    ax.set_xlim(-wide*1.02, wide*1.02)


def draw(ax, m, n, say):
    kind, ink, label = m["kind"], INK[m.get("colour", n) % len(INK)], m.get("label")
    if kind == "fold":
        fold(ax, m, n, say)
    elif kind in ("points", "line"):
        x, y = arr(m["x"]), arr(m["y"])
        if len(x) != len(y) or not len(x):
            say(f"{kind} \"{label}\": {len(x)} x and {len(y)} y")
            return
        if kind == "line":
            o = np.argsort(x) if m.get("sort", True) else slice(None)
            ax.plot(x[o], y[o], color=ink, lw=1.4, ls=m.get("style", "-"), label=label)
        else:
            err = [np.abs(arr(m["err_lo"])), np.abs(arr(m["err_hi"]))] if m.get("err_lo") and m.get("err_hi") else np.abs(arr(m["err"])) if m.get("err") else None
            if err is not None and np.shape(err)[-1] == 1:
                err = np.full(len(x), float(np.ravel(err)[0]))
            ax.errorbar(x, y, err, np.abs(arr(m["xerr"])) if m.get("xerr") else None, fmt=SHAPES[n % len(SHAPES)], ms=2 if len(x) > 200 else 4, lw=.9, color=ink, alpha=.5 if len(x) > 200 else 1, label=label)
    elif kind == "hist":
        x = arr(m["x"])
        x = x[np.isfinite(x)]
        # Of a long chain the last wings are left out. Of a few runs every one counts, and so does their number.
        few = len(x) < 2000
        low, high = (x.min(), x.max()) if few else np.percentile(x, [.2, 99.8])
        ax.hist(x, np.linspace(low, high, int(m.get("bins", 50 if not few else 12))), density=not few, histtype="step", lw=1.5, color=ink, label=label)
        if few:
            ax.yaxis.get_major_locator().set_params(integer=True)
        else:
            ax.set_yticks([])
    elif kind == "bars":
        v, top = arr(m["values"]), arr(m["top"]) if m.get("top") else None
        names = [str(a) for a in m["names"]]
        if len(names) != len(v):
            say(f"bars: {len(names)} names and {len(v)} values")
            return
        y = np.arange(len(v))[::-1]
        small = v[v > 0].min()/3 if (v > 0).any() else 1e-12
        ax.barh(y, np.where(v > 0, v, small if m.get("log") else 0), .58, color=ink, label=label or "Mean")
        if top is not None:
            ax.plot(top, y, "|", ms=9, mew=1.6, color=INK[1], label=m.get("top_label", "Largest single value"))
        form = lambda a: f"{a:.2e}".replace("e-0", "e-") if 0 < a < 1e-3 else f"{a:.4g}"
        ax.set_yticks(y, [f"{a}  {form(b)}" for a, b in zip(names, v)])
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(-.7, len(v)-.3)
        if m.get("log"):
            ax.set_xscale("log")
    elif kind == "odds":
        # Chances in per cent, each on a line of its own, on a scale of powers of ten. What is below the left end stands at the end as an arrow.
        v, floor = arr(m["values"]), float(m.get("floor", 1e-4))
        y = np.arange(len(v))[::-1]+float(m.get("shift", 0))
        low = v < floor
        if m.get("low") is not None and m.get("high") is not None:    # how far the mean would move with other trials
            a, b = np.maximum(arr(m["low"]), floor), np.maximum(arr(m["high"]), floor)
            ax.hlines(y[~low], a[~low], b[~low], lw=1.1, color=ink, alpha=.55)
        ax.plot(np.where(low, floor, v)[~low], y[~low], SHAPES[n % len(SHAPES)], ms=5, color=ink, label=label)
        ax.plot(np.full(low.sum(), floor), y[low], "<", ms=5, color=ink, label=None if (~low).any() else label)
        ax.set_yticks(np.arange(len(v))[::-1], m["names"])
        ax.set_ylim(-.6, len(v)-.4)
        ax.grid(axis="y", lw=.4, color="#dde2e8")
        ax.tick_params(axis="y", length=0)
    elif kind == "grid":
        x, y, z = arr(m["x"]), arr(m["y"]), arr(m["z"])
        X, Y = np.unique(x), np.unique(np.round(y, 4))
        Z = np.full((len(Y), len(X)), np.nan)
        for a, b, c in zip(x, np.round(y, 4), z):
            Z[np.searchsorted(Y, b), np.searchsorted(X, a)] = c*(100 if m.get("percent") else 1)
        im = ax.imshow(Z, origin="lower", aspect="auto", cmap="Blues", vmin=0, vmax=100 if m.get("percent") else None)
        ax.set_xticks(range(len(X)), [f"{a:g}" for a in X], rotation=45 if len(X) > 7 else 0)
        ax.set_yticks(range(len(Y)), [f"{b:.2g}" for b in Y])
        ax.tick_params(length=0)
        size = min(7, 330/max(len(X), 1)/6)
        for i in range(len(Y)):
            for j in range(len(X)):
                if np.isfinite(Z[i, j]):
                    ax.text(j, i, f"{Z[i, j]:.0f}", ha="center", va="center", fontsize=size, color="white" if Z[i, j] > .6*(100 if m.get("percent") else np.nanmax(Z)) else "#223")
    elif kind == "level":
        (ax.axhline if m.get("y") is not None else ax.axvline)(float(one(m.get("y") if m.get("y") is not None else m["x"])), color=ink, lw=1.7, ls=m.get("style", "--"), label=label)    # thinner, a small preview shows it grey
    elif kind == "band":
        (ax.axhspan if m.get("of", "y") == "y" else ax.axvspan)(float(one(m["from"])), float(one(m["to"])), color=ink, alpha=.15, lw=0, label=label)
    elif kind == "circle":
        g = np.linspace(0, 2*np.pi, 200)
        r = float(one(m["r"]))
        ax.plot(float(one(m.get("x", 0)))+r*np.cos(g), float(one(m.get("y", 0)))+r*np.sin(g), color=ink, lw=1.1, ls=m.get("style", "--"), label=label)
    else:
        say(f"no such kind: {kind}")


def visible_bars(fig, say):
    """No dot may hide its own error bar: it shrinks until the bar shows, and a bar too short for that is named, so the caption can say it."""
    fig.canvas.draw()
    for ax in fig.get_axes():
        for c in ax.containers:
            if not hasattr(c, "has_yerr") or c.lines[0] is None or not c.lines[2]:
                continue
            half = []
            for bars in c.lines[2]:
                for seg in bars.get_segments():
                    if len(seg) == 2 and np.isfinite(seg).all():
                        a, b = ax.transData.transform(seg)
                        half.append(np.hypot(*(b-a))/2*72/fig.dpi)
            half = [h for h in half if h > 0]
            dot = c.lines[0].get_markersize()
            if half and min(half) < .75*dot:
                c.lines[0].set_markersize(max(1.6, min(dot, 1.1*min(half))))
                if min(half) < 1.2:
                    say(f"some error bars of \"{c.get_label()}\" are shorter than their dots, so the caption has to say it")


def figure(f, out, say):
    panels, columns = f["panels"], int(f.get("columns", 2))
    columns = min(columns, len(panels))
    rows = math.ceil(len(panels)/columns)
    fig = plt.figure(figsize=(7.2, float(f.get("height", 3.1*rows))))
    subs = np.ravel(fig.subfigures(rows, columns, squeeze=False))
    for s, p in zip(subs, panels):
        ax = s.subplots()
        ax.set_title(p.get("title", ""))
        ax.set_xlabel(p.get("x", ""))
        ax.set_ylabel(p.get("y", ""))
        for n, m in enumerate(p.get("marks", [])):
            try:
                draw(ax, m, n, lambda t: say(f"{'look: ' if t.startswith('look: ') else ''}{f['file']} {p.get('title', '')}: {t.removeprefix('look: ')}"))
            except (KeyError, ValueError, TypeError, IndexError) as exc:
                say(f"{f['file']} {p.get('title', '')} {m.get('kind')}: {type(exc).__name__} {exc}"[:240])
        kinds = {m.get("kind") for m in p.get("marks", [])}
        if p.get("xlog"):
            ax.set_xscale("log")
            plain = lambda v, _: f"{v:g}" if v >= 1e-4 else f"$10^{{{round(np.log10(v))}}}$"    # 0.5 and not 5 times ten to the minus one
            ax.xaxis.set_major_formatter(plain)
            wide = np.log10(ax.get_xlim()[1]/ax.get_xlim()[0]) if ax.get_xlim()[0] > 0 else 9
            ax.xaxis.set_minor_formatter((lambda v, _: f"{v:g}" if f"{v:.0e}"[0] in "25" else "") if wide < 2.5 else (lambda v, _: ""))
        if p.get("ylog"):
            ax.set_yscale("log")
        if not kinds & {"fold", "grid", "bars", "odds"}:
            ax.margins(.09)
            ax.autoscale_view()
        elif "bars" in kinds:
            ax.margins(x=.09)
        if p.get("xlim"):
            ax.set_xlim(p["xlim"])
        if p.get("ylim"):
            ax.set_ylim(p["ylim"])
        if p.get("xnames"):
            ax.set_xticks(range(1, len(p["xnames"])+1), p["xnames"])
            ax.set_xlim(.5, len(p["xnames"])+.5)
        if p.get("invert_y"):
            ax.invert_yaxis()
        if p.get("equal"):
            ax.set_aspect("equal", "datalim")
        handles, names = ax.get_legend_handles_labels()
        if names:
            s.legend(handles, names, loc="outside lower center", ncols=2 if max(map(len, names)) > 16 or len(names) in (2, 4) else 3)
    for s in subs[len(panels):]:
        s.set_visible(False)
    visible_bars(fig, lambda t: say(f"look: {f['file']}: {t}"))
    fig.savefig(out/f"{f['file']}.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def main():
    out = Path(sys.argv[2])
    for f in json.loads(Path(sys.argv[1]).read_text()):
        try:
            figure(f, out, print)
        except Exception as exc:    # one figure that fails must not cost the others
            print(f"{f.get('file')}: {type(exc).__name__}: {exc}"[:300])


if __name__ == "__main__":
    main()
