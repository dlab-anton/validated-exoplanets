#!/usr/bin/env python3
"""Build one compact vector figure (PDF and optional SVG) for a whole validation batch.

Pure Python (standard library only, zero new dependencies, deterministic output).
Reads only planets.csv (or rows from batch.py), folded light/model CSV tables inside
the package, and one saved public NASA Exoplanet Archive table with date and DOI.

Layout:
  Orbital period against planet radius of all planets in the table, on top of the confirmed exoplanets
  (NASA Exoplanet Archive ps, DOI 10.26133/NEA12), with the radius valley of Fulton et al. (2017), the limit of
  8 Earth radii, and a histogram on each axis (5 planets or more).
"""
import argparse
import csv
import gzip
import html
import math
from pathlib import Path
import time
import zlib

# Colour-blind and greyscale-safe palette (matches starfolder.py / plots.py)
C_BG_DOT = (0.77, 0.80, 0.84)      # light cool grey  (lum ~0.80) - confirmed NEA planets
C_BG_HIST = (0.88, 0.90, 0.92)     # very light grey  - confirmed marginal outline fill
C_BG_HLINE = (0.64, 0.68, 0.73)    # medium grey      - confirmed marginal outline stroke
C_VALLEY = (0.93, 0.91, 0.85)      # soft warm sand   (lum ~0.91) - Fulton+ 2017 valley
C_NAVY = (0.11, 0.23, 0.36)        # deep navy        (lum ~0.22) - batch planets & data
C_ORANGE = (0.77, 0.31, 0.12)      # burnt orange     (lum ~0.44) - highlighted examples & fit
C_INK = (0.13, 0.15, 0.18)         # near-black text
C_SOFT = (0.34, 0.40, 0.46)        # muted slate labels
C_GRID = (0.86, 0.88, 0.91)        # subtle grid / reference line
C_FRAME = (0.28, 0.33, 0.38)       # panel frame

VALLEY_LO, VALLEY_HI = 1.5, 2.0    # Fulton et al. (2017), AJ 154, 109 (arXiv:1703.10375)
LIMIT_RE = 8.0                     # Validation ceiling (basis.json / Giacalone+ 2021 / Collier+ 2026)


def _rgb_hex(c):
    return "#{:02x}{:02x}{:02x}".format(*(int(round(255 * v)) for v in c))


def _rgb_pdf(c):
    return f"{c[0]:.3f} {c[1]:.3f} {c[2]:.3f}"


def _esc_pdf(s):
    return (
        str(s)
        .encode("cp1252", "replace")
        .decode("cp1252")
        .replace("\\", r"\\")
        .replace("(", r"\(")
        .replace(")", r"\)")
    )


def _text_width(s, size, bold=False):
    w = 0.0
    for ch in str(s):
        if ch in "ilI1.,:;|!'` ":
            w += 0.28
        elif ch in "mwMW@%":
            w += 0.82
        elif ch.isupper():
            w += 0.66
        else:
            w += 0.52
    return w * size * (1.05 if bold else 1.0)


def _fmt_pct(x):
    if x is None:
        return "not given"
    import plain
    return "below 0.0001 %" if x < 1e-6 else f"{plain.percent_digits(x)} %"


def _fmt_per(p):
    if p is None:
        return "not given"
    return f"{p:.4f}" if p < 100 else f"{p:.2f}"


def load_known(path):
    """Load saved NASA Exoplanet Archive (period_days, radius_earth) table + header metadata."""
    path = Path(path)
    opener = gzip.open if path.suffix == ".gz" else open
    meta, lines = {}, []
    with opener(path, "rt", encoding="utf-8", newline="") as fh:
        for raw in fh:
            if raw.startswith("#"):
                if ":" in raw:
                    k, v = raw[1:].split(":", 1)
                    meta[k.strip()] = v.strip()
            else:
                lines.append(raw)
    pts = []
    for r in csv.DictReader(lines):
        try:
            p, rad = float(r["period_days"]), float(r["radius_earth"])
            if p > 0 and rad > 0 and math.isfinite(p) and math.isfinite(rad):
                pts.append((p, rad))
        except (ValueError, KeyError, TypeError):
            pass
    return pts, meta


def load_batch_csv(csv_path):
    rows = []
    with Path(csv_path).open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            def fopt(k):
                v = r.get(k)
                try:
                    x = float(v)
                    return x if math.isfinite(x) else None
                except (ValueError, TypeError):
                    return None
            rows.append(dict(
                planet=r["planet"].strip(),
                folder=r.get("folder", "").strip(),
                status=(r.get("status") or "validated").strip().lower(),
                period_days=fopt("period_days"),
                radius_earth=fopt("radius_earth"),
                radius_plus=fopt("radius_plus"),
                radius_minus=fopt("radius_minus"),
                depth_ppm=fopt("depth_ppm"),
                fpp=fopt("fpp"),
            ))
    return rows


class Canvas:
    """Dual vector backend writing identical geometry to compressed PDF 1.4 and/or compact SVG."""

    def __init__(self, w, h, svg_scale=1):
        self.w, self.h = w, h
        self.pdf = []
        sw, sh = int(round(w * svg_scale)), int(round(h * svg_scale))
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{sw}" height="{sh}" font-family="Helvetica, Arial, sans-serif" role="img">',
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
        ]

    def _sy(self, y):
        return self.h - y

    def clip_push(self, x0, y0, x1, y1, cid):
        self.pdf.append(f"q {x0:.2f} {y0:.2f} {x1-x0:.2f} {y1-y0:.2f} re W n")
        self.svg.append(f'<defs><clipPath id="{cid}"><rect x="{x0:.2f}" y="{self._sy(y1):.2f}" width="{x1-x0:.2f}" height="{y1-y0:.2f}"/></clipPath></defs><g clip-path="url(#{cid})">')

    def clip_pop(self):
        self.pdf.append("Q")
        self.svg.append("</g>")

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.6):
        if fill is not None and stroke is not None:
            self.pdf.append(f"{_rgb_pdf(fill)} rg {_rgb_pdf(stroke)} RG {lw:.2f} w {x:.2f} {y:.2f} {w:.2f} {h:.2f} re B")
        elif fill is not None:
            self.pdf.append(f"{_rgb_pdf(fill)} rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")
        elif stroke is not None:
            self.pdf.append(f"{_rgb_pdf(stroke)} RG {lw:.2f} w {x:.2f} {y:.2f} {w:.2f} {h:.2f} re S")
        f_s = _rgb_hex(fill) if fill is not None else "none"
        s_s = f' stroke="{_rgb_hex(stroke)}" stroke-width="{lw:.2f}"' if stroke is not None else ""
        self.svg.append(f'<rect x="{x:.2f}" y="{self._sy(y + h):.2f}" width="{w:.2f}" height="{h:.2f}" fill="{f_s}"{s_s}/>')

    def line(self, x0, y0, x1, y1, stroke=C_FRAME, lw=0.6, dash=None):
        d_pdf = f"[{dash}] 0 d " if dash else "[] 0 d "
        self.pdf.append(f"{d_pdf}{_rgb_pdf(stroke)} RG {lw:.2f} w {x0:.2f} {y0:.2f} m {x1:.2f} {y1:.2f} l S [] 0 d")
        d_svg = f' stroke-dasharray="{dash.replace(" ", ",")}"' if dash else ""
        self.svg.append(f'<line x1="{x0:.2f}" y1="{self._sy(y0):.2f}" x2="{x1:.2f}" y2="{self._sy(y1):.2f}" stroke="{_rgb_hex(stroke)}" stroke-width="{lw:.2f}"{d_svg}/>')

    def polyline(self, pts, stroke=C_ORANGE, lw=1.0, fill=None):
        if len(pts) < 2:
            return
        path = " ".join(f"{x:.2f} {y:.2f} {'m' if i == 0 else 'l'}" for i, (x, y) in enumerate(pts))
        if fill is not None and stroke is not None:
            self.pdf.append(f"{_rgb_pdf(fill)} rg {_rgb_pdf(stroke)} RG {lw:.2f} w {path} h B")
        elif fill is not None:
            self.pdf.append(f"{_rgb_pdf(fill)} rg {path} h f")
        else:
            self.pdf.append(f"{_rgb_pdf(stroke)} RG {lw:.2f} w 1 j 1 J {path} S 0 j 0 J")
        spts = " ".join(f"{x:.2f},{self._sy(y):.2f}" for x, y in pts)
        f_s = _rgb_hex(fill) if fill is not None else "none"
        s_s = f' stroke="{_rgb_hex(stroke)}" stroke-width="{lw:.2f}" stroke-linejoin="round"' if stroke is not None else ""
        tag = "polygon" if fill is not None else "polyline"
        self.svg.append(f'<{tag} fill="{f_s}"{s_s} points="{spts}"/>')

    def dots_batch(self, pts, r, fill):
        """Ultra-compact vector round dots (round line caps in both PDF and SVG)."""
        if not pts:
            return
        segs = " ".join(f"{x:.1f} {y:.1f} m {x+0.02:.1f} {y:.1f} l" for x, y in pts)
        self.pdf.append(f"1 J {_rgb_pdf(fill)} RG {2*r:.2f} w {segs} S 0 J")
        d_svg = "".join(f"M{x:.1f} {self._sy(y):.1f}h.02" for x, y in pts)
        self.svg.append(f'<path fill="none" stroke="{_rgb_hex(fill)}" stroke-width="{2*r:.2f}" stroke-linecap="round" d="{d_svg}"/>')

    def circle(self, x, y, r, fill=None, stroke=None, lw=0.6):
        k = 0.55228475 * r
        p = (
            f"{x+r:.2f} {y:.2f} m "
            f"{x+r:.2f} {y+k:.2f} {x+k:.2f} {y+r:.2f} {x:.2f} {y+r:.2f} c "
            f"{x-k:.2f} {y+r:.2f} {x-r:.2f} {y+k:.2f} {x-r:.2f} {y:.2f} c "
            f"{x-r:.2f} {y-k:.2f} {x-k:.2f} {y-r:.2f} {x:.2f} {y-r:.2f} c "
            f"{x+k:.2f} {y-r:.2f} {x+r:.2f} {y-k:.2f} {x+r:.2f} {y:.2f} c"
        )
        if fill is not None and stroke is not None:
            self.pdf.append(f"{_rgb_pdf(fill)} rg {_rgb_pdf(stroke)} RG {lw:.2f} w {p} B")
        elif fill is not None:
            self.pdf.append(f"{_rgb_pdf(fill)} rg {p} f")
        elif stroke is not None:
            self.pdf.append(f"{_rgb_pdf(stroke)} RG {lw:.2f} w {p} S")
        f_s = _rgb_hex(fill) if fill is not None else "none"
        s_s = f' stroke="{_rgb_hex(stroke)}" stroke-width="{lw:.2f}"' if stroke is not None else ""
        self.svg.append(f'<circle cx="{x:.2f}" cy="{self._sy(y):.2f}" r="{r:.2f}" fill="{f_s}"{s_s}/>')

    def diamond(self, x, y, r, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.8):
        pts = [(x, y + r), (x + r, y), (x, y - r), (x - r, y)]
        self.polyline(pts, stroke=stroke, lw=lw, fill=fill)

    def cross(self, x, y, r, stroke=C_SOFT, lw=0.9):
        self.line(x - r, y - r, x + r, y + r, stroke=stroke, lw=lw)
        self.line(x - r, y + r, x + r, y - r, stroke=stroke, lw=lw)

    def text(self, x, y, s, size=7.0, color=C_INK, bold=False, align="left", rotate=False):
        s = str(s)
        font = "F2" if bold else "F1"
        tw = _text_width(s, size, bold)
        if not rotate:
            tx = x if align == "left" else (x - tw / 2.0 if align == "center" else x - tw)
            self.pdf.append(f"{_rgb_pdf(color)} rg BT /{font} {size:.2f} Tf {tx:.2f} {y:.2f} Td ({_esc_pdf(s)}) Tj ET")
            anc = {"left": "start", "center": "middle", "right": "end"}[align]
            wt = ' font-weight="bold"' if bold else ""
            self.svg.append(f'<text x="{x:.2f}" y="{self._sy(y):.2f}" font-size="{size:.2f}" fill="{_rgb_hex(color)}" text-anchor="{anc}"{wt}>{html.escape(s)}</text>')
        else:
            ty = y if align == "left" else (y - tw / 2.0 if align == "center" else y - tw)
            self.pdf.append(f"{_rgb_pdf(color)} rg BT /{font} {size:.2f} Tf 0 1 -1 0 {x:.2f} {ty:.2f} Tm ({_esc_pdf(s)}) Tj ET")
            anc = {"left": "start", "center": "middle", "right": "end"}[align]
            wt = ' font-weight="bold"' if bold else ""
            self.svg.append(f'<text x="{x:.2f}" y="{self._sy(y):.2f}" font-size="{size:.2f}" fill="{_rgb_hex(color)}" text-anchor="{anc}"{wt} transform="rotate(-90 {x:.2f} {self._sy(y):.2f})">{html.escape(s)}</text>')

    def write_pdf(self, path):
        raw = ("\n".join(self.pdf) + "\n").encode("cp1252")
        comp = zlib.compress(raw, level=9)
        objs = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Count 1 /Kids [5 0 R] >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.w} {self.h}] /Contents 6 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>".encode("cp1252"),
            f"<< /Filter /FlateDecode /Length {len(comp)} >>\nstream\n".encode("cp1252") + comp + b"\nendstream",
        ]
        out, offs = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"), []
        for i, o in enumerate(objs, 1):
            offs.append(len(out))
            out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
        xref = len(out)
        out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
        for a in offs:
            out += f"{a:010d} 00000 n \n".encode()
        out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
        Path(path).write_bytes(out)

    def write_svg(self, path):
        Path(path).write_text("\n".join(self.svg + ["</svg>", ""]), encoding="utf-8")


def _axis_limits(all_pts):
    p_lo, p_hi = 0.3, 300.0
    r_lo, r_hi = 0.6, 20.0
    if all_pts:
        mp_lo = min(r["period_days"] for r in all_pts)
        mp_hi = max(r["period_days"] for r in all_pts)
        mr_lo = min(r["radius_earth"] for r in all_pts)
        mr_hi = max(r["radius_earth"] for r in all_pts)
        if mp_lo < 0.38:
            p_lo = 10 ** math.floor(math.log10(mp_lo * 0.7))
        if mp_hi > 220:
            p_hi = 10 ** math.ceil(math.log10(mp_hi * 1.4))
        if mr_lo < 0.7:
            r_lo = max(0.3, mr_lo * 0.75)
        if mr_hi > 16:
            r_hi = mr_hi * 1.3
    return p_lo, p_hi, r_lo, r_hi


def draw_batch_figure(base_dir, rows, known_path, out_pdf=None, out_svg=None, batch_label=None, highlight=None, highlight_label=None, svg_scale=1):
    """Draw the complete batch overview figure to vector PDF and/or SVG.
    When `highlight` (a set of planet names) is given, earlier catalogue planets are drawn in navy
    and highlighted (this batch's) planets are marked on top in burnt orange."""
    known_pts, kmeta = load_known(known_path)
    valid = [r for r in rows if r["status"] == "validated" and r["period_days"] and r["radius_earth"]]
    withdrawn = [r for r in rows if r["status"] != "validated" and r["period_days"] and r["radius_earth"]]
    all_pts = valid + withdrawn
    hl_set = set(highlight) if highlight else set()
    earlier = [r for r in valid if r["planet"] not in hl_set] if hl_set else valid
    marked = [r for r in valid if r["planet"] in hl_set] if hl_set else []
    examples = []    # one chart only; the light curves stand on the star pages and in the papers
    ex_by_name = {r["planet"]: (tag, role) for tag, role, r in examples}
    show_hists = len(valid) >= 5
    all_shown_as_ex = len(all_pts) > 0 and len(all_pts) == len(examples)

    # Axis limits (expand cleanly only if a batch planet lies outside defaults)
    p_lo, p_hi, r_lo, r_hi = _axis_limits(all_pts)

    lp0, lp1 = math.log10(p_lo), math.log10(p_hi)
    lr0, lr1 = math.log10(r_lo), math.log10(r_hi)

    W, H = 312, 266
    c = Canvas(W, H, svg_scale=svg_scale)

    sx0, sy0 = 42.0, 40.0
    if show_hists:
        sx1, sy1 = 266.0, 194.0
        hx_y0, hx_y1 = 199.0, 228.0
        hy_x0, hy_x1 = 271.0, 300.0
    else:
        sx1, sy1 = 300.0, 228.0
        hx_y0 = hx_y1 = hy_x0 = hy_x1 = 0.0

    X = lambda p: sx0 + (math.log10(p) - lp0) / (lp1 - lp0) * (sx1 - sx0)
    Y = lambda r: sy0 + (math.log10(r) - lr0) / (lr1 - lr0) * (sy1 - sy0)

    # ---- Top legend bar above left plot (2 compact rows, zero data collision)
    n_k, n_v = sum(p_lo <= p <= p_hi and r_lo <= x <= r_hi for p, x in known_pts), len(valid)    # the known planets that are drawn
    n_file = len(known_pts)
    n_all = int(kmeta["total_planets"]) if kmeta.get("total_planets") else n_file
    k_cnt = f"{n_k:,} of {n_all:,}" if n_all > n_k else f"{n_k:,}"
    title_txt = batch_label or (f"This batch ({n_v} {'planet' if n_v == 1 else 'planets'})" if n_v else f"Withdrawn ({len(withdrawn)})")
    if marked and earlier:
        c.circle(sx0 + 3, 254.5, 2.0, fill=C_BG_DOT)
        k_lbl = f"Known ({k_cnt})"
        c.text(sx0 + 8, 252.0, k_lbl, size=6.4, color=C_SOFT)
        x_e = sx0 + 12 + _text_width(k_lbl, 6.4) + 8
        c.circle(x_e + 3, 254.5, 2.3, fill=C_NAVY, stroke=(1, 1, 1), lw=0.4)
        e_lbl = f"Earlier ({len(earlier)})"
        c.text(x_e + 8, 252.0, e_lbl, size=6.4, color=C_INK)
        x_m = x_e + 12 + _text_width(e_lbl, 6.4) + 8
        c.circle(x_m + 3, 254.5, 2.6, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.4)
        m_lbl = highlight_label or f"This batch ({len(marked)})"
        c.text(x_m + 8.5, 252.0, m_lbl, size=6.4, color=C_INK, bold=True)
    elif marked:
        c.circle(sx0 + 3, 254.5, 2.0, fill=C_BG_DOT)
        k_lbl = f"Known planets ({k_cnt})"
        c.text(sx0 + 8, 252.0, k_lbl, size=6.4, color=C_SOFT)
        x_l2 = sx0 + 12 + _text_width(k_lbl, 6.4) + 8
        c.circle(x_l2 + 3, 254.5, 2.6, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.4)
        m_lbl = highlight_label or f"This batch ({len(marked)})"
        c.text(x_l2 + 8.5, 252.0, m_lbl, size=6.4, color=C_INK, bold=True)
    else:
        c.circle(sx0 + 3, 254.5, 2.0, fill=C_BG_DOT)
        k_lbl = f"Known planets ({k_cnt})"
        c.text(sx0 + 8, 252.0, k_lbl, size=6.4, color=C_SOFT)
        x_l2 = sx0 + 12 + _text_width(k_lbl, 6.4) + 8
        if all_shown_as_ex:
            c.diamond(x_l2 + 3, 254.5, 3.0, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.5)
            c.diamond(x_l2 + 3, 254.5, 3.0, fill=None, stroke=C_INK, lw=0.4)
            lbl_tag = f"{title_txt} (at right)"
            c.text(x_l2 + 8.5, 252.0, lbl_tag, size=6.4, color=C_INK, bold=True)
        else:
            if valid:
                c.circle(x_l2 + 3, 254.5, 2.5, fill=C_NAVY, stroke=(1, 1, 1), lw=0.4)
            else:
                c.cross(x_l2 + 3, 254.5, 2.4, stroke=C_SOFT, lw=0.9)
            c.text(x_l2 + 8.5, 252.0, title_txt, size=6.4, color=C_INK, bold=True)
            x_l3 = x_l2 + 12 + _text_width(title_txt, 6.4, bold=True) + 8
            if examples:
                c.diamond(x_l3 + 3, 254.5, 3.0, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.5)
                c.diamond(x_l3 + 3, 254.5, 3.0, fill=None, stroke=C_INK, lw=0.4)
                ex_lbl = "Light curve (a)" if len(examples) == 1 else f"Light curves (a-{examples[-1][0]})"
                c.text(x_l3 + 8.5, 252.0, ex_lbl, size=6.4, color=C_INK)
    # Row 2
    c.rect(sx0, 241.0, 9.0, 5.5, fill=C_VALLEY, stroke=(0.78, 0.74, 0.65), lw=0.4)
    c.text(sx0 + 12.5, 241.3, "Radius valley, 1.5-2.0 Earth radii (Fulton et al. 2017)", size=6.0, color=C_SOFT)
    x_lim = sx0 + 178
    c.line(x_lim, 243.8, x_lim + 11, 243.8, stroke=C_SOFT, lw=0.8, dash="3 2")
    c.text(x_lim + 14, 241.3, "8 Earth radii: mass rule" if any(r["radius_earth"] >= 8 for r in valid) else "8 Earth radii rule limit", size=6.0, color=C_SOFT)

    if withdrawn and valid:
        c.cross(W-49, 254.5, 2.4, stroke=C_SOFT, lw=0.9)
        c.text(W-44, 252.0, "Withdrawn", size=6.4, color=C_SOFT)

    # ---- Main scatter background & published reference features
    c.rect(sx0, sy0, sx1 - sx0, sy1 - sy0, fill=(1, 1, 1))
    c.clip_push(sx0, sy0, sx1, sy1, "clip_main")

    yv0, yv1 = Y(VALLEY_LO), Y(VALLEY_HI)
    c.rect(sx0, yv0, sx1 - sx0, yv1 - yv0, fill=C_VALLEY)
    c.line(sx0, yv0, sx1, yv0, stroke=(0.82, 0.79, 0.71), lw=0.4)
    c.line(sx0, yv1, sx1, yv1, stroke=(0.82, 0.79, 0.71), lw=0.4)

    p_ticks = [v for v in (0.5, 1, 3, 10, 30, 100, 300, 1000) if p_lo * 1.02 <= v <= p_hi * 0.99]
    r_ticks = [v for v in (1, 2, 4, 8, 16) if r_lo * 1.02 <= v <= r_hi * 0.99]
    for v in p_ticks:
        c.line(X(v), sy0, X(v), sy1, stroke=C_GRID, lw=0.35)
    for v in r_ticks:
        if abs(v - LIMIT_RE) > 0.01:
            c.line(sx0, Y(v), sx1, Y(v), stroke=C_GRID, lw=0.35)

    if r_lo < LIMIT_RE < r_hi:
        c.line(sx0, Y(LIMIT_RE), sx1, Y(LIMIT_RE), stroke=C_SOFT, lw=0.8, dash="3 2")

    k_in = [(X(p), Y(r)) for p, r in known_pts if p_lo <= p <= p_hi and r_lo <= r <= r_hi]
    c.dots_batch(k_in, r=0.95, fill=C_BG_DOT)

    dot_r = 2.8 if len(valid) <= 5 else (2.4 if len(valid) <= 35 else 1.95)
    batch_xy = []
    for r in earlier:
        px, py = X(r["period_days"]), Y(r["radius_earth"])
        batch_xy.append((px, py))
        if r.get("radius_minus") and r.get("radius_plus"):
            yl = Y(max(r_lo, r["radius_earth"] - r["radius_minus"]))
            yh = Y(min(r_hi, r["radius_earth"] + r["radius_plus"]))
            if yh - yl > 1.2:
                c.line(px, yl, px, yh, stroke=C_NAVY, lw=0.55)
    for r in earlier:
        if r["planet"] in ex_by_name:
            continue
        c.circle(X(r["period_days"]), Y(r["radius_earth"]), dot_r, fill=C_NAVY, stroke=(1, 1, 1), lw=0.45)

    if marked:
        m_dot_r = dot_r + 0.45
        for r in marked:
            px, py = X(r["period_days"]), Y(r["radius_earth"])
            batch_xy.append((px, py))
            if r.get("radius_minus") and r.get("radius_plus"):
                yl = Y(max(r_lo, r["radius_earth"] - r["radius_minus"]))
                yh = Y(min(r_hi, r["radius_earth"] + r["radius_plus"]))
                if yh - yl > 1.2:
                    c.line(px, yl, px, yh, stroke=C_ORANGE, lw=0.65)
        for r in marked:
            if r["planet"] in ex_by_name:
                continue
            c.circle(X(r["period_days"]), Y(r["radius_earth"]), m_dot_r, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.5)

    for r in withdrawn:
        if r["planet"] in ex_by_name:
            continue
        c.cross(X(r["period_days"]), Y(r["radius_earth"]), 2.6, stroke=C_SOFT, lw=0.9)

    placed_boxes = []
    for tag, _role, r in examples:
        px, py = X(r["period_days"]), Y(r["radius_earth"])
        c.diamond(px, py, 3.8, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.7)
        c.diamond(px, py, 3.8, fill=None, stroke=C_INK, lw=0.45)
        bw, bh = 8.5, 8.0
        best_pos, best_score = (px + 6, py + 4), -1e9
        cands = (
            (7, 4), (-15, 4), (7, -12), (-15, -12), (0, 8), (0, -14), (11, -3), (-19, -3),
            (14, 10), (-22, 10), (14, -18), (-22, -18), (18, -4), (-26, -4),
        )
        for dx, dy in cands:
            bx, by = px + dx, py + dy
            if bx < sx0 + 3 or bx + bw > sx1 - 3 or by < sy0 + 3 or by + bh > sy1 - 3:
                continue
            cx_, cy_ = bx + bw / 2.0, by + bh / 2.0
            d_pts = min((math.hypot(cx_ - ox, cy_ - oy) for ox, oy in batch_xy if math.hypot(ox - px, oy - py) > 0.5), default=40.0)
            ov_box = any(not (bx + bw + 1 < ox or ox + obw + 1 < bx or by + bh + 1 < oy or oy + obh + 1 < by) for ox, oy, obw, obh in placed_boxes)
            dist_self = math.hypot(cx_ - px, cy_ - py)
            score = min(d_pts, 18.0) - 0.18 * dist_self - (100.0 if ov_box else 0.0)
            if score > best_score:
                best_score, best_pos = score, (bx, by)
        bx, by = best_pos
        placed_boxes.append((bx, by, bw, bh))
        cx_, cy_ = bx + bw / 2.0, by + bh / 2.0
        if math.hypot(cx_ - px, cy_ - py) > 13.0:
            c.line(px, py, cx_, cy_, stroke=C_ORANGE, lw=0.5)
            c.diamond(px, py, 3.8, fill=C_ORANGE, stroke=(1, 1, 1), lw=0.7)
            c.diamond(px, py, 3.8, fill=None, stroke=C_INK, lw=0.45)
        c.rect(bx, by, bw, bh, fill=(1, 1, 1), stroke=C_ORANGE, lw=0.55)
        c.text(bx + bw / 2.0, by + 1.8, tag, size=6.2, color=C_ORANGE, bold=True, align="center")

    c.clip_pop()
    c.rect(sx0, sy0, sx1 - sx0, sy1 - sy0, stroke=C_FRAME, lw=0.7)

    # ---- Axes ticks & plain-word labels
    for v in p_ticks:
        tx = X(v)
        c.line(tx, sy0, tx, sy0 + 3.0, stroke=C_FRAME, lw=0.6)
        c.line(tx, sy1 - 3.0, tx, sy1, stroke=C_FRAME, lw=0.6)
        c.text(tx, sy0 - 9.0, f"{v:g}", size=6.6, color=C_SOFT, align="center")
    c.text((sx0 + sx1) / 2.0, sy0 - 20.5, "Orbital period (days)", size=7.4, color=C_INK, align="center")

    for v in r_ticks:
        ty = Y(v)
        c.line(sx0, ty, sx0 + 3.0, ty, stroke=C_FRAME, lw=0.6)
        c.line(sx1 - 3.0, ty, sx1, ty, stroke=C_FRAME, lw=0.6)
        c.text(sx0 - 4.0, ty - 2.3, f"{v:g}", size=6.6, color=C_SOFT, align="right")
    c.text(13.5, (sy0 + sy1) / 2.0, "Planet radius (Earth radii)", size=7.4, color=C_INK, align="center", rotate=True)

    # ---- Marginal histograms (when N >= 5); labels placed OUTSIDE plot boxes for zero line-in-text
    if show_hists:
        nb_p = 18
        bp, mp_h, kp = [0] * nb_p, [0] * nb_p, [0] * nb_p
        for r in valid:
            i = int((math.log10(r["period_days"]) - lp0) / (lp1 - lp0) * nb_p)
            if 0 <= i < nb_p:
                bp[i] += 1
                if r["planet"] in hl_set:
                    mp_h[i] += 1
        for p, rad in known_pts:
            if p_lo <= p <= p_hi and r_lo <= rad <= r_hi:
                i = int((math.log10(p) - lp0) / (lp1 - lp0) * nb_p)
                if 0 <= i < nb_p:
                    kp[i] += 1
        m_bp, m_kp = max(bp) or 1, max(kp) or 1
        c.rect(sx0, hx_y0, sx1 - sx0, hx_y1 - hx_y0, fill=(1, 1, 1))
        step_pts = [(sx0, hx_y0)]
        for i, cnt in enumerate(kp):
            x_a = sx0 + i / nb_p * (sx1 - sx0)
            x_b = sx0 + (i + 1) / nb_p * (sx1 - sx0)
            yh = hx_y0 + (cnt / m_kp) * 0.85 * (hx_y1 - hx_y0)
            step_pts.extend([(x_a, yh), (x_b, yh)])
        step_pts.append((sx1, hx_y0))
        c.polyline(step_pts, stroke=C_BG_HLINE, lw=0.5, fill=C_BG_HIST)
        for i, cnt in enumerate(bp):
            if cnt > 0:
                x_a = sx0 + i / nb_p * (sx1 - sx0) + 0.6
                bw = (sx1 - sx0) / nb_p - 1.2
                bh = (cnt / m_bp) * 0.90 * (hx_y1 - hx_y0)
                c.rect(x_a, hx_y0, bw, bh, fill=C_NAVY)
                if mp_h[i] > 0:
                    bh_m = (mp_h[i] / m_bp) * 0.90 * (hx_y1 - hx_y0)
                    c.rect(x_a, hx_y0, bw, bh_m, fill=C_ORANGE)
        c.line(sx0, hx_y0, sx1, hx_y0, stroke=C_FRAME, lw=0.6)
        c.line(sx0, hx_y0, sx0, hx_y1, stroke=C_FRAME, lw=0.5)
        c.text(sx0 - 3.5, hx_y0 + 0.90 * (hx_y1 - hx_y0) - 2.0, str(m_bp), size=5.5, color=C_SOFT, align="right")
        c.text(sx0 - 3.5, hx_y0, "0", size=5.5, color=C_SOFT, align="right")
        c.text(13.5, (hx_y0 + hx_y1) / 2.0, "Count", size=5.6, color=C_SOFT, align="center", rotate=True)

        nb_r = 16
        br, mr_h, kr = [0] * nb_r, [0] * nb_r, [0] * nb_r
        for r in valid:
            i = int((math.log10(r["radius_earth"]) - lr0) / (lr1 - lr0) * nb_r)
            if 0 <= i < nb_r:
                br[i] += 1
                if r["planet"] in hl_set:
                    mr_h[i] += 1
        for p, rad in known_pts:
            if p_lo <= p <= p_hi and r_lo <= rad <= r_hi:
                i = int((math.log10(rad) - lr0) / (lr1 - lr0) * nb_r)
                if 0 <= i < nb_r:
                    kr[i] += 1
        m_br, m_kr = max(br) or 1, max(kr) or 1
        c.rect(hy_x0, sy0, hy_x1 - hy_x0, sy1 - sy0, fill=(1, 1, 1))
        c.rect(hy_x0, yv0, hy_x1 - hy_x0, yv1 - yv0, fill=C_VALLEY)
        step_r = [(hy_x0, sy0)]
        for i, cnt in enumerate(kr):
            y_a = sy0 + i / nb_r * (sy1 - sy0)
            y_b = sy0 + (i + 1) / nb_r * (sy1 - sy0)
            xh = hy_x0 + (cnt / m_kr) * 0.85 * (hy_x1 - hy_x0)
            step_r.extend([(xh, y_a), (xh, y_b)])
        step_r.append((hy_x0, sy1))
        c.polyline(step_r, stroke=C_BG_HLINE, lw=0.5, fill=C_BG_HIST)
        for i, cnt in enumerate(br):
            if cnt > 0:
                y_a = sy0 + i / nb_r * (sy1 - sy0) + 0.5
                bh = (sy1 - sy0) / nb_r - 1.0
                bw = (cnt / m_br) * 0.90 * (hy_x1 - hy_x0)
                c.rect(hy_x0, y_a, bw, bh, fill=C_NAVY)
                if mr_h[i] > 0:
                    bw_m = (mr_h[i] / m_br) * 0.90 * (hy_x1 - hy_x0)
                    c.rect(hy_x0, y_a, bw_m, bh, fill=C_ORANGE)
        if r_lo < LIMIT_RE < r_hi:
            c.line(hy_x0, Y(LIMIT_RE), hy_x1, Y(LIMIT_RE), stroke=C_SOFT, lw=0.6, dash="3 2")
        c.line(hy_x0, sy0, hy_x0, sy1, stroke=C_FRAME, lw=0.6)
        c.line(hy_x0, sy0, hy_x1, sy0, stroke=C_FRAME, lw=0.5)
        c.text(hy_x0 + 1.0, sy0 - 9.0, "0", size=5.5, color=C_SOFT, align="left")
        c.text(hy_x0 + 0.90 * (hy_x1 - hy_x0), sy0 - 9.0, str(m_br), size=5.5, color=C_SOFT, align="center")
        c.text((hy_x0 + hy_x1) / 2.0, sy0 - 20.5, "Count", size=5.6, color=C_SOFT, align="center")

    doi_s = kmeta.get("doi", "10.26133/NEA12")
    acc_s = kmeta.get("accessed_utc", "unknown date")
    n_miss, n_out = max(0, n_all - n_file), max(0, n_file - n_k)
    if n_miss or n_out:
        c.text(sx0, 10.5, f"Grey: NASA Exoplanet Archive Planetary Systems (DOI {doi_s}, {acc_s}). Histograms scaled to fit.", size=4.9, color=C_SOFT)
        why = []
        if n_miss:
            why.append(f"{n_miss:,} lack a measured radius or period")
        if n_out:
            why.append(f"{n_out:,} lie outside the axes")
        c.text(sx0, 4.2, f"Plotted: {n_k:,} of {n_all:,} planets ({'; '.join(why)}).", size=4.9, color=C_SOFT)
    else:
        c.text(sx0, 8.0, f"Grey: NASA Exoplanet Archive Planetary Systems (DOI {doi_s}, {acc_s}). Its histograms are scaled to fit.", size=5.0, color=C_SOFT)

    if out_pdf:
        c.write_pdf(out_pdf)
    if out_svg:
        c.write_svg(out_svg)


def chart_tokens(rows, known_path, highlight=None):
    """Exact numbers, IDs, and dates printed by draw_batch_figure (for plain.check_numbers verification)."""
    known_pts, kmeta = load_known(known_path)
    valid = [r for r in rows if r.get("status") == "validated" and r.get("period_days") and r.get("radius_earth")]
    withdrawn = [r for r in rows if r.get("status") != "validated" and r.get("period_days") and r.get("radius_earth")]
    all_pts = valid + withdrawn
    hl_set = set(highlight) if highlight else set()
    earlier = [r for r in valid if r["planet"] not in hl_set] if hl_set else valid
    marked = [r for r in valid if r["planet"] in hl_set] if hl_set else []
    p_lo, p_hi, r_lo, r_hi = _axis_limits(all_pts)
    lp0, lp1 = math.log10(p_lo), math.log10(p_hi)
    lr0, lr1 = math.log10(r_lo), math.log10(r_hi)
    n_k = sum(p_lo <= p <= p_hi and r_lo <= x <= r_hi for p, x in known_pts)
    n_file = len(known_pts)
    n_all = int(kmeta["total_planets"]) if kmeta.get("total_planets") else n_file
    n_miss, n_out = max(0, n_all - n_file), max(0, n_file - n_k)
    nums = {
        "0", "1.5", "2.0", "8", "2017",
        str(n_k), f"{n_k:,}", str(n_all), f"{n_all:,}", str(n_miss), f"{n_miss:,}", str(n_out), f"{n_out:,}",
        str(len(valid)), str(len(earlier)), str(len(marked)), str(len(withdrawn)),
    }
    for v in (0.5, 1, 3, 10, 30, 100, 300, 1000):
        if p_lo * 1.02 <= v <= p_hi * 0.99:
            nums.add(f"{v:g}")
    for v in (1, 2, 4, 8, 16):
        if r_lo * 1.02 <= v <= r_hi * 0.99:
            nums.add(f"{v:g}")
    if len(valid) >= 5:
        nb_p, nb_r = 18, 16
        bp, br = [0] * nb_p, [0] * nb_r
        for r in valid:
            ip = int((math.log10(r["period_days"]) - lp0) / (lp1 - lp0) * nb_p)
            if 0 <= ip < nb_p:
                bp[ip] += 1
            ir = int((math.log10(r["radius_earth"]) - lr0) / (lr1 - lr0) * nb_r)
            if 0 <= ir < nb_r:
                br[ir] += 1
        nums.add(str(max(bp) or 1))
        nums.add(str(max(br) or 1))
    doi_s = kmeta.get("doi", "10.26133/NEA12")
    acc_s = kmeta.get("accessed_utc", "")
    return nums, {doi_s}, ({acc_s} if acc_s else set())


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("planets_csv", type=Path, help="Path to planets.csv")
    ap.add_argument("--base", type=Path, help="Base folder for star folders (default: planets_csv parent)")
    ap.add_argument("--known", type=Path, default=Path(__file__).resolve().parent / "known_planets_nea.csv.gz")
    ap.add_argument("--out-pdf", type=Path)
    ap.add_argument("--out-svg", type=Path)
    ap.add_argument("--label", help="Legend label for this batch")
    ap.add_argument("--highlight", type=Path, help="Optional CSV whose validated planets are marked in orange")
    ap.add_argument("--highlight-label", help="Legend label for highlighted planets")
    ap.add_argument("--svg-scale", type=float, default=1.0)
    args = ap.parse_args()

    t0 = time.perf_counter()
    rows = load_batch_csv(args.planets_csv)
    hl = {r["planet"] for r in load_batch_csv(args.highlight) if r["status"] == "validated"} if args.highlight else None
    base = args.base or args.planets_csv.parent
    draw_batch_figure(base, rows, args.known, args.out_pdf, args.out_svg, batch_label=args.label, highlight=hl, highlight_label=args.highlight_label, svg_scale=args.svg_scale)
    dt = time.perf_counter() - t0
    sz_pdf = args.out_pdf.stat().st_size if args.out_pdf else 0
    sz_svg = args.out_svg.stat().st_size if args.out_svg else 0
    svg_part = f" | SVG {sz_svg:,} B ({sz_svg/1024:.1f} KB)" if args.out_svg else ""
    name = args.out_pdf.name if args.out_pdf else (args.out_svg.name if args.out_svg else "overview")
    print(f"{name}: {len(rows)} planets | PDF {sz_pdf:,} B ({sz_pdf/1024:.1f} KB){svg_part} | {dt:.3f} s")


if __name__ == "__main__":
    main()
