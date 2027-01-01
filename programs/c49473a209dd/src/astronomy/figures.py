"""Does anything in a figure cover, cross or cut something else? Computed from the drawing itself. No model takes part.

A vector figure is a list of strokes, areas and letters in the order they were drawn. So a program can say what lies on
what, to a hundredth of a point, where an eye has to search.

  TEXT ON TEXT    letters of two different labels run into each other
  LINE IN TEXT    a line goes through the letters of a label
  MARK ON TEXT    a data point lies on a label
  BOX ON DATA     a legend or a text box shares its place with data points, error bars, bars or a curve
  HIDDEN TEXT     a box was drawn over a label
  OVER THE EDGE   a text box sticks out of its panel
  RAW CODE        a label shows a backslash or a dollar sign of its source
  CUT             a marker or an error bar is cut at the edge of its panel, or a label at the edge of the figure

These are places to look at, not verdicts: --crops cuts each one out as a picture. What a picture means, whether the
right thing is plotted and whether it can be understood is left to a reader.
"""
import argparse
import collections
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
import zlib

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need

SVG, LINK = "{http://www.w3.org/2000/svg}", "{http://www.w3.org/1999/xlink}href"
NUMBER = r"[-+]?(?:[0-9]*\.[0-9]+|[0-9]+\.?)(?:[eE][-+]?[0-9]+)?"
KINDS = ("TEXT ON TEXT", "LINE IN TEXT", "MARK ON TEXT", "BOX ON DATA", "HIDDEN TEXT", "OVER THE EDGE", "RAW CODE", "CUT")


DIGITS = [r.split() for r in """.###. #...# #..## #.#.# ##..# #...# .###.
..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
.###. #...# ....# ..##. .#... #.... #####
####. ....# ....# .###. ....# ....# ####.
...#. ..##. .#.#. #..#. ##### ...#. ...#.
##### #.... ####. ....# ....# #...# .###.
.###. #.... #.... ####. #...# #...# .###.
##### ....# ...#. ..#.. .#... .#... .#...
.###. #...# #...# .###. #...# #...# .###.
.###. #...# #...# .#### ....# ....# .###.""".splitlines()]


def times(m, n):
    a, b, c, d, e, f = m
    g, h, i, j, k, l = n
    return a*g+c*h, b*g+d*h, a*i+c*j, b*i+d*j, a*k+c*l+e, b*k+d*l+f


def matrix(text):
    out = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(matrix|translate|scale)\(([^)]*)\)", text or ""):
        v = [float(x) for x in re.findall(NUMBER, args)]
        out = times(out, tuple(v) if name == "matrix" else (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0) if name == "translate" else (v[0], 0, 0, v[-1], 0, 0))
    return out


def colour(text):
    """(luminance, saturation) between 0 and 1, or None for nothing."""
    if not text or text == "none" or text.startswith("url"):
        return None
    v = [float(x) for x in re.findall(NUMBER, text)]
    if text.startswith("rgb"):
        v = [x/100 for x in v[:3]] if "%" in text else [x/255 for x in v[:3]]
    else:
        return (0, 0)
    return .299*v[0]+.587*v[1]+.114*v[2], max(v)-min(v)


def lines(d, m):
    """The path as straight pieces, page coordinates. A curve becomes four."""
    out, at, start = [], None, None
    p = lambda x, y: (m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5])
    for op, args in re.findall(r"([MLCHVZ])([^MLCHVZ]*)", d or ""):
        v = [float(x) for x in re.findall(NUMBER, args)]
        if op == "M":
            at = start = p(v[0], v[1])
            v = v[2:]
            op = "L"
        if op == "L":
            for i in range(0, len(v)-1, 2):
                q = p(v[i], v[i+1])
                out.append((at, q))
                at = q
        elif op == "C":
            for i in range(0, len(v)-5, 6):
                a, b, c, e = at, p(v[i], v[i+1]), p(v[i+2], v[i+3]), p(v[i+4], v[i+5])
                for k in range(1, 5):
                    t = k/4
                    q = tuple((1-t)**3*a[j]+3*(1-t)**2*t*b[j]+3*(1-t)*t*t*c[j]+t**3*e[j] for j in (0, 1))
                    out.append((at, q))
                    at = q
        elif op == "Z" and at != start:
            out.append((at, start))
            at = start
    return [(a, b) for a, b in out if a and b and a != b]


def around(pieces):
    x, y = [q[0] for s in pieces for q in s], [q[1] for s in pieces for q in s]
    return (min(x), min(y), max(x), max(y)) if x else None


def meet(a, b):
    return max(0, min(a[2], b[2])-max(a[0], b[0])), max(0, min(a[3], b[3])-max(a[1], b[1]))


def inside(p, b, room=0):
    return b[0]+room < p[0] < b[2]-room and b[1]+room < p[1] < b[3]-room


def crosses(s, b):
    """How long the piece s runs inside the box b."""
    (x0, y0), (x1, y1) = s
    lo, hi = 0., 1.
    for d, a, z in ((x1-x0, b[0]-x0, b[2]-x0), (y1-y0, b[1]-y0, b[3]-y0)):
        if abs(d) < 1e-9:
            if not a < 0 < z:
                return 0
            continue
        t, u = sorted((a/d, z/d))
        lo, hi = max(lo, t), min(hi, u)
    return max(0, hi-lo)*math.hypot(x1-x0, y1-y0)


def read(svg):
    """(size, letters, strokes, areas), each with its place in the order of drawing."""
    root = ET.fromstring(svg)
    need(root.tag == SVG+"svg", "no SVG")
    size = [float(x) for x in root.get("viewBox").split()]
    glyphs, clips = {}, {}
    for g in root.iter(SVG+"g"):
        if (g.get("id") or "").startswith("glyph"):
            path = g.find(SVG+"path")
            glyphs[g.get("id")] = around(lines(path.get("d"), (1, 0, 0, 1, 0, 0))) if path is not None else None
    for c in root.iter(SVG+"clipPath"):
        path = next((x for x in c if x.tag in (SVG+"path", SVG+"rect")), None)
        if path is not None:
            clips[c.get("id")] = around(lines(path.get("d"), matrix(path.get("transform")))) if path.tag == SVG+"path" else (float(path.get("x") or 0), float(path.get("y") or 0), float(path.get("x") or 0)+float(path.get("width")), float(path.get("y") or 0)+float(path.get("height")))
    letters, strokes, areas, order = [], [], [], [0]

    def clipped(e, clip):
        m = re.match(r"url\(#(.+?)\)", e.get("clip-path") or "")
        c = clips.get(m[1]) if m else None
        return c if clip is None else clip if c is None else (max(c[0], clip[0]), max(c[1], clip[1]), min(c[2], clip[2]), min(c[3], clip[3]))

    def walk(e, m, clip, ink, group):
        if e.tag in (SVG+"defs", SVG+"clipPath", SVG+"symbol", SVG+"mask"):
            return
        m, clip = times(m, matrix(e.get("transform"))), clipped(e, clip)
        ink = e.get("fill") or ink
        if e.tag == SVG+"g" and any(x.tag == SVG+"use" for x in e):
            order[0] += 1
            group = order[0]
        if e.tag == SVG+"use":
            box = glyphs.get((e.get(LINK) or "")[1:])
            if box:
                x, y = float(e.get("x") or 0), float(e.get("y") or 0)
                pts = [(m[0]*(a+x)+m[2]*(b+y)+m[4], m[1]*(a+x)+m[3]*(b+y)+m[5]) for a in (box[0], box[2]) for b in (box[1], box[3])]
                base = m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5]
                letters.append(dict(box=(min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)), base=base, group=group, at=group, clip=clip, turned=abs(m[1]) > abs(m[0]), name=e.get(LINK)[1:]))
        elif e.tag in (SVG+"path", SVG+"rect"):
            order[0] += 1
            d = e.get("d")
            if e.tag == SVG+"rect":
                x, y, w, h = (float(e.get(k) or 0) for k in ("x", "y", "width", "height"))
                d = f"M {x} {y} L {x+w} {y} L {x+w} {y+h} L {x} {y+h} Z"
            pieces = lines(d, m)
            if pieces:
                box, fill, line = around(pieces), colour(e.get("fill")), colour(e.get("stroke"))
                if fill is not None:
                    areas.append(dict(box=box, pieces=pieces, ink=fill, solid=float(e.get("fill-opacity") or 1), at=order[0], clip=clip))
                if line is not None:
                    wide = float(e.get("stroke-width") or 1)*math.sqrt(abs(m[0]*m[3]-m[1]*m[2]))
                    strokes.append(dict(box=box, pieces=pieces, ink=line, solid=float(e.get("stroke-opacity") or 1), wide=wide, at=order[0], clip=clip, closed=bool(re.search(r"Z", d or ""))))
        for x in e:
            walk(x, m, clip, ink, group)
    walk(root, (1, 0, 0, 1, 0, 0), None, None, 0)
    return size, letters, strokes, areas


def labels(letters):
    """Letters that belong to one label: drawn one after the other, next to each other, on about one line."""
    out = []
    for g in letters:
        last = out[-1]["letters"][-1] if out else None
        if last:
            tall = max(last["box"][3]-last["box"][1], g["box"][3]-g["box"][1], last["box"][2]-last["box"][0] if g["turned"] else 0, 4)
            gap = max(g["box"][0]-last["box"][2], last["box"][0]-g["box"][2], 0), max(g["box"][1]-last["box"][3], last["box"][1]-g["box"][3], 0)
            along, across = (1, 0) if g["turned"] else (0, 1)
            if last["turned"] == g["turned"] and gap[along] < 1.3*tall and gap[across] < .5*tall and abs(g["base"][across]-last["base"][across]) < 1.1*tall and (g["box"][2] > last["box"][0] if not g["turned"] else True):
                out[-1]["letters"].append(g)
                continue
        out.append(dict(letters=[g]))
    for i, l in enumerate(out):
        b = [g["box"] for g in l["letters"]]
        l.update(n=i, box=(min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)), at=l["letters"][0]["at"], turned=l["letters"][0]["turned"])
    return out


def shown(box, clip):
    return box if clip is None else (max(box[0], clip[0]), max(box[1], clip[1]), min(box[2], clip[2]), min(box[3], clip[3]))


def find(svg):
    size, letters, strokes, areas = read(svg)
    words, out = labels(letters), []
    page = (size[0], size[1], size[0]+size[2], size[1]+size[3])
    faint = lambda s: s["ink"][0] > .72 and s["ink"][1] < .15 or s["solid"] < .35    # a grid, a band
    solid = [a for a in areas if a["solid"] >= .6]

    holds = lambda b, l: inside(((l["box"][0]+l["box"][2])/2, (l["box"][1]+l["box"][3])/2), b)
    # The panels: what was laid down first as background, before anything in it was drawn, and is no box with a text.
    panels = [a["box"] for a in areas if a["ink"][0] > .8 and a["box"][2]-a["box"][0] > 45 and a["box"][3]-a["box"][1] > 30 and (a["box"][2]-a["box"][0])*(a["box"][3]-a["box"][1]) < .95*size[2]*size[3]
              and sum(s["clip"] is not None and s["at"] > a["at"] and inside(((max(s["box"][0], s["clip"][0])+min(s["box"][2], s["clip"][2]))/2, (max(s["box"][1], s["clip"][1])+min(s["box"][3], s["clip"][3]))/2), a["box"], -1) for s in strokes) > 1]

    def panel(s):
        b = shown(s["box"], s["clip"])
        mine = [p for p in panels if inside(((b[0]+b[2])/2, (b[1]+b[3])/2), p, -1)]
        return min(mine, key=lambda p: (p[2]-p[0])*(p[3]-p[1])) if mine else s["clip"] or page

    def level(s):
        """A straight line across the whole panel. It goes on behind a box, and everybody sees that."""
        c, b = panel(s), shown(s["box"], s["clip"])
        return b[2]-b[0] > .9*(c[2]-c[0]) and b[3]-b[1] < 1 or b[3]-b[1] > .9*(c[3]-c[1]) and b[2]-b[0] < 1

    def grid(s):
        return s["clip"] is not None and s["ink"][1] < .15 and s["ink"][0] > .4 and s["wide"] < 1.3 and level(s)

    # ---- letters on letters
    for i, a in enumerate(words):
        for b in words[i+1:]:
            w, h = meet(a["box"], b["box"])
            if w <= 0 or h <= 0:
                continue
            hits = 0
            for g in a["letters"]:
                for k in b["letters"]:
                    w, h = meet(g["box"], k["box"])
                    small = min((x["box"][2]-x["box"][0])*(x["box"][3]-x["box"][1]) for x in (g, k))
                    hits += w > .6 and h > .6 and w*h > .12*small
            # A later box over the first label hides it, and then nothing collides.
            if hits >= 2 and not any(a["at"] < s["at"] < b["at"] and meet(s["box"], a["box"])[0] > .9*(a["box"][2]-a["box"][0]) and meet(s["box"], a["box"])[1] > .9*(a["box"][3]-a["box"][1]) for s in solid):
                out.append(dict(kind="TEXT ON TEXT", box=(min(a["box"][0], b["box"][0]), min(a["box"][1], b["box"][1]), max(a["box"][2], b["box"][2]), max(a["box"][3], b["box"][3])), much=hits))
    # ---- lines through letters
    for a in words:
        inner = [(g["box"][0]+.18*(g["box"][2]-g["box"][0]), g["box"][1]+.18*(g["box"][3]-g["box"][1]), g["box"][2]-.18*(g["box"][2]-g["box"][0]), g["box"][3]-.18*(g["box"][3]-g["box"][1])) for g in a["letters"]]
        for s in strokes:
            seen = shown(s["box"], s["clip"])
            grown = (seen[0]-.01, seen[1]-.01, seen[2]+.01, seen[3]+.01)
            if faint(s) or grid(s) or not all(meet(grown, a["box"])) or s["wide"] > 6:
                continue
            # An area under the label keeps the line away from it.
            if s["at"] < a["at"] and any(s["at"] < f["at"] < a["at"] and f["box"][0] <= a["box"][0]+1 and f["box"][1] <= a["box"][1]+1 and f["box"][2] >= a["box"][2]-1 and f["box"][3] >= a["box"][3]-1 for f in solid):
                continue
            hit = sum(any(crosses(p, g) > .25*min(g[2]-g[0], g[3]-g[1]) and (s["clip"] is None or inside(((p[0][0]+p[1][0])/2, (p[0][1]+p[1][1])/2), s["clip"], -.5) or crosses(p, meetbox(g, s["clip"])) > 0) for p in s["pieces"]) for g in inner)
            if hit:
                out.append(dict(kind="LINE IN TEXT", box=a["box"], much=hit))
    # ---- data points on letters
        for f in areas:
            w, h = f["box"][2]-f["box"][0], f["box"][3]-f["box"][1]
            if f["clip"] is None or f["solid"] < .5 or f["ink"][0] > .72 and f["ink"][1] < .15 or not 2 < max(w, h) < 16 or not all(meet(f["box"], a["box"])):
                continue
            hit = sum(min(meet(f["box"], g)) > .35*min(g[2]-g[0], g[3]-g[1]) for g in inner)
            if hit and not any(f["at"] < k["at"] < a["at"] and all(m > 0 for m in meet(k["box"], a["box"])) and k["box"][2]-k["box"][0] >= a["box"][2]-a["box"][0] for k in solid):
                out.append(dict(kind="MARK ON TEXT", box=(min(a["box"][0], f["box"][0]), min(a["box"][1], f["box"][1]), max(a["box"][2], f["box"][2]), max(a["box"][3], f["box"][3])), much=hit))
    # ---- data under a box, or a box in the data
    boxes = [f for f in solid if f["ink"][0] >= .8 and f["box"][2]-f["box"][0] >= 12 and f["box"][3]-f["box"][1] >= 6 and f["box"] not in panels and (f["box"][2]-f["box"][0])*(f["box"][3]-f["box"][1]) < .25*size[2]*size[3]
             and any(holds(f["box"], l) and l["at"] > f["at"] for l in words)]
    for f in boxes:
        under, b = 0, f["box"]
        core = (b[0]+1, b[1]+1, b[2]-1, b[3]-1)
        for s in strokes+areas:
            seen = shown(s["box"], s["clip"])
            if s is f or s["clip"] is None or faint(s) or seen[2] < core[0] or seen[0] > core[2] or seen[3] < core[1] or seen[1] > core[3] or level(s):
                continue
            if "wide" not in s:
                w, h = seen[2]-seen[0], seen[3]-seen[1]
                c = panel(s)
                # A band or a shaded half of the panel is a background. A marker or a bar is data.
                if w > .5*(c[2]-c[0]) or s["ink"][1] < .1 and s["ink"][0] > .6 or s["solid"] < .5:
                    continue
                under += min(meet(seen, core)) > .8
                continue
            short = meetbox(core, s["clip"])
            under += sum(crosses(p, short) for p in s["pieces"]) > 2 if short[0] < short[2] and short[1] < short[3] else 0
        if under:
            out.append(dict(kind="BOX ON DATA", box=b, much=under))
        for p in panels:
            w, h = meet(b, p)
            over = max(b[2]-p[2], p[0]-b[0], b[3]-p[3], p[1]-b[1])
            if w*h > .5*(b[2]-b[0])*(b[3]-b[1]) and over > 2.5:
                out.append(dict(kind="OVER THE EDGE", box=b, much=round(over)))
        for l in words:
            if l["at"] < f["at"]:
                gone = sum(min(meet(g["box"], b)) > .3*min(g["box"][2]-g["box"][0], g["box"][3]-g["box"][1]) for g in l["letters"])
                if gone:
                    out.append(dict(kind="HIDDEN TEXT", box=l["box"], much=gone))
    # ---- cut at an edge
    for l in words:
        b = l["box"]
        if b[0] < page[0]-.3 or b[1] < page[1]-.3 or b[2] > page[2]+.3 or b[3] > page[3]+.3:
            out.append(dict(kind="CUT", box=b, much=len(l["letters"])))
    for s in areas+strokes:
        w, h = s["box"][2]-s["box"][0], s["box"][3]-s["box"][1]
        if s["clip"] is None or faint(s) or not 1.5 < max(w, h) < 12 or min(w, h) < 1.5:
            continue
        middle = (s["box"][0]+s["box"][2])/2, (s["box"][1]+s["box"][3])/2
        seen = shown(s["box"], s["clip"])
        if inside(middle, s["clip"], -.2) and (seen[2]-seen[0] < .8*w or seen[3]-seen[1] < .8*h):
            out.append(dict(kind="CUT", box=s["box"], much=1))
    return size, gather(out)


def meetbox(a, b):
    return max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])


def gather(found):
    """One row per place."""
    out = []
    for x in sorted(found, key=lambda x: (KINDS.index(x["kind"]), x["box"])):
        for o in out:
            if o["kind"] == x["kind"] and all(m > 0 for m in meet((o["box"][0]-2, o["box"][1]-2, o["box"][2]+2, o["box"][3]+2), x["box"])):
                o["box"] = (min(o["box"][0], x["box"][0]), min(o["box"][1], x["box"][1]), max(o["box"][2], x["box"][2]), max(o["box"][3], x["box"][3]))
                o["much"] += x["much"]
                break
        else:
            out.append(dict(x))
    return out


def svg_of(pdf):
    with TemporaryDirectory() as tmp:
        subprocess.run(["pdftocairo", "-svg", str(pdf), tmp+"/f.svg"], check=True, capture_output=True, timeout=300)
        return Path(tmp, "f.svg").read_text()


def words_in(pdf, box):
    """What the label says, for the report."""
    done = subprocess.run(["pdftotext", "-x", str(int(box[0])-1), "-y", str(int(box[1])-1), "-W", str(int(box[2]-box[0])+3), "-H", str(int(box[3]-box[1])+3), str(pdf), "-"], capture_output=True, timeout=60)
    return " ".join(done.stdout.decode(errors="replace").split())[:70]


def raw_code(pdf):
    done = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, timeout=60)
    return [dict(kind="RAW CODE", box=tuple(float(x) for x in m[:4]), much=1) for m in re.findall(r'<word xMin="([0-9.-]+)" yMin="([0-9.-]+)" xMax="([0-9.-]+)" yMax="([0-9.-]+)">([^<]*)</word>', done.stdout.decode(errors="replace")) if re.search(r"\\|\$|_\{|\^\{|nan\b|&lt;[a-z]+&gt;", m[4])]


def ppm(path):
    raw = Path(path).read_bytes()
    m = re.match(rb"P6\s+([0-9]+)\s+([0-9]+)\s+255\s", raw)
    return int(m[1]), int(m[2]), raw[m.end():]


def png(path, w, h, rows):
    part = lambda kind, data: struct.pack(">I", len(data))+kind+data+struct.pack(">I", zlib.crc32(kind+data))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n"+part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))+part(b"IDAT", zlib.compress(b"".join(b"\0"+r for r in rows), 6))+part(b"IEND", b""))


def sheet(places, path, wide=1500, most=360):
    """All places on one picture, row by row, each in a frame with its number printed as a bar code of dots above it."""
    with TemporaryDirectory() as tmp:
        tiles = []
        for n, (pdf, f, size) in enumerate(places, 1):
            long = max(f["box"][2]-f["box"][0], f["box"][3]-f["box"][1])+36
            dpi = max(70, min(170, most*1.25/long*72))
            crop(pdf, f["box"], Path(tmp)/str(n), size, 18, dpi, "ppm")
            tiles.append((n, *ppm(Path(tmp)/f"{n}.ppm")))
        rows, line, x = [], [], 0
        for t in tiles:
            if x+t[1]+12 > wide and line:
                rows.append(line)
                line, x = [], 0
            line.append(t)
            x += t[1]+12
        rows += [line] if line else []
        out = []
        for line in rows:
            tall = max(t[2] for t in line)
            for y in range(-14, tall+6):
                r = bytearray(b"\xff"*(3*wide))
                x = 0
                for n, w, h, data in line:
                    w_ = min(w, wide-x)
                    if 0 <= y < h:
                        r[3*x:3*(x+w_)] = data[3*w*y:3*w*y+3*w_]
                    elif -12 <= y < -4:
                        for k, digit in enumerate(str(n)):
                            for c in range(5):
                                if DIGITS[int(digit)][(y+12)][c] == "#" if y+12 < 7 else False:
                                    at = 3*(x+3+7*k+c)
                                    if at+3 <= 3*wide:
                                        r[at:at+3] = b"\xc0\x00\x00"
                    elif y in (-2, h+1):
                        r[3*x:3*(x+w_)] = b"\xc0\xc0\xc0"*w_
                    x += w+12
                    if x >= wide:
                        break
                out.append(bytes(r))
        png(path, wide, len(out), out)


def crop(pdf, box, to, size, room=26, dpi=200, kind="png"):
    k = dpi/72
    x, y = max(0, box[0]-room), max(0, box[1]-room)
    w, h = min(size[2]-x, box[2]-box[0]+2*room), min(size[3]-y, box[3]-box[1]+2*room)
    subprocess.run(["pdftoppm", *(["-png"] if kind == "png" else []), "-singlefile", "-r", str(dpi), "-x", str(int(x*k)), "-y", str(int(y*k)), "-W", str(int(w*k)), "-H", str(int(h*k)), str(pdf), str(to)], check=True, capture_output=True, timeout=120)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("what", nargs="+", type=Path, help="a bundle, or figures")
    ap.add_argument("--crops", type=Path, help="cut each place out as a picture into this folder")
    ap.add_argument("--sheet", type=Path, help="all places on one numbered picture")
    ap.add_argument("--json", action="store_true")
    args, worst = ap.parse_args(), 0
    pdfs = [p for w in args.what for p in (sorted((w/"figures").glob("*.pdf")) if w.is_dir() else [w])]
    if not pdfs:
        print("HOLD no vector figures here")
        return 2
    total, places = collections.Counter(), []
    for pdf in pdfs:
        try:
            size, found = find(svg_of(pdf))
            found = gather(found+raw_code(pdf))
        except (ValueError, OSError, ET.ParseError, subprocess.SubprocessError) as exc:
            print(pdf.name, "· HOLD", str(exc)[:200])
            worst = 2
            continue
        for n, f in enumerate(found, 1):
            f["says"] = words_in(pdf, f["box"])
            if f["kind"] != "CUT" or f["much"] > 2 and max(f["box"][2]-f["box"][0], f["box"][3]-f["box"][1]) > 12:
                places.append((pdf, f, size))
                f["number"] = len(places)
            if args.crops:
                args.crops.mkdir(parents=True, exist_ok=True)
                f["crop"] = str(args.crops/f"{pdf.stem}-{n}")+".png"
                crop(pdf, f["box"], args.crops/f"{pdf.stem}-{n}", size)
        total.update(f["kind"] for f in found)
        worst = max(worst, int(bool(found)))
        if args.json:
            print(json.dumps(dict(figure=str(pdf), found=found)))
            continue
        small = [f for f in found if "number" not in f]
        if small:
            print(f"  CUT           {pdf.name} · {len(small)} points at the edge of a panel are cut")
        for f in (f for f in found if "number" in f):
            print(f"  {f['number']:3} {f['kind']:13} {pdf.name} at {f['box'][0]:.0f},{f['box'][1]:.0f} · {f['much']} · {f['says']}"+(f" · {f['crop']}" if args.crops else ""))
    if args.sheet and places:
        sheet(places[:40], args.sheet)
    if not args.json:
        print(len(pdfs), "figures ·", " · ".join(f"{total[k]} {k}" for k in KINDS))
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
