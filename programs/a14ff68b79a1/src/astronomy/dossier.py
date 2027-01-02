"""Everything a judge needs of a paper, once, on a few pages. No model takes part.

Thirteen judges who each open the same hundred files spend nearly all their effort on finding things. This writes them down:

  paper.txt     the text, every line numbered, without the parts that only set type
  data.txt      every value of the data files with its name. Of a list or table: how many, smallest, largest, sum, median
  sources.txt   the works cited: who, when, title, and the facts about them that were read twice in the source
  open.txt      what the programs could not settle
  figures/      each figure as a picture, and one sheet with every place where things lie on each other

The data files stay where they are. Whoever doubts a value here can open its file.
"""
import argparse
import array
import collections
import csv
import json
import math
from pathlib import Path
import re
import sqlite3
import statistics
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import catalogs
import cited
import facts
import figures
import pipe as pp

QUIET = re.compile(r"(?i)sha256|md5|digest|checksum|url|receipt|query|traceback|user_agent|_path$|^path$|request_key|authority|pin$|timestamp|created|elapsed|http|bibcode|fid$|observer|headers?$|command|stdout|script|hostname|seed_list|git_|commit")
OWN = re.compile(r"(?i)sha256sums|manifest|verify_|canary|positive_control|posctrl|bench|authority|receipt|expected_|zenodo_metadata|tap_|gate0|exofop_|_live|raw_inputs|prior_art")
TYPE = re.compile(r"\\(?:vspace|hspace|setlength|addtolength|renewcommand|setcounter|captionsetup|definecolor|pagestyle|thispagestyle|bibliographystyle|bibliography|includegraphics|label|centering|clearpage|newpage|FloatBarrier|noindent|small|footnotesize|scriptsize|tiny|hyphenation)\b\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})*")


SIGNS = {"pm": "±", "times": "×", "sigma": "σ", "mu": "μ", "rho": "ρ", "chi": "χ", "xi": "ξ", "beta": "β", "alpha": "α", "delta": "δ", "Delta": "Δ", "theta": "θ", "omega": "ω", "Omega": "Ω", "lambda": "λ", "varpi": "ϖ", "pi": "π", "phi": "φ",
         "eta": "η", "tau": "τ", "gamma": "γ", "epsilon": "ε", "star": "*", "oplus": "⊕", "odot": "☉", "approx": "≈", "sim": "~", "simeq": "≈", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ll": "≪", "gg": "≫", "ne": "≠", "neq": "≠", "to": "→", "rightarrow": "→",
         "cdot": "·", "degree": "°", "circ": "°", "S": "§", "ldots": "…", "dots": "…", "infty": "∞", "propto": "∝", "in": "∈", "cap": "∩", "cup": "∪", "arcsec": "arcsec", "hline": "", "midrule": "", "toprule": "", "bottomrule": "", "item": "-", "sin": "sin", "cos": "cos", "ln": "ln", "log": "log", "exp": "exp", "max": "max", "min": "min"}


def plain(x):
    """The same line with every number and word, in a fifth fewer signs. What means something, such as a root or a fraction, stays."""
    x = re.sub(r"\\cite[a-zA-Z]*\*?((?:\[[^\]]*\])*)\{([^}]*)\}", lambda m: "["+"; ".join([m[2].replace(" ", "")]+[t for t in re.findall(r"\[([^\]]+)\]", m[1])])+"]", x)
    x = re.sub(r"\^\{\s*\+?\s*([0-9.]+)\s*\}\s*_\{\s*-\s*([0-9.]+)\s*\}", r" +\1/-\2", x)
    x = re.sub(r"_\{\s*-\s*([0-9.]+)\s*\}\s*\^\{\s*\+?\s*([0-9.]+)\s*\}", r" +\2/-\1", x)
    x = re.sub(r"\\([A-Za-z]+)(?![A-Za-z])\s?", lambda m: SIGNS[m[1]]+(" " if len(SIGNS[m[1]]) > 1 and SIGNS[m[1]].isalpha() else "") if m[1] in SIGNS else m[0], x)
    x = re.sub(r"([*⊕☉°])(?=[A-Za-z(])", r"\1 ", x)
    x = re.sub(r"([_^])\{([^{}\\]{1,24})\}", r"\1\2", x)
    x = re.sub(r"\\(?:sub)*section\*?\{([^{}]*)\}", r"# \1", x)
    x = re.sub(r"\\(?:multicolumn\{[0-9]+\}\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|caption|footnotesize|item|textsuperscript|textsubscript|mathcal|mathbb|bm|boldsymbol|operatorname\*?|tfrac|dfrac)(?=\{)", "", x) if "frac" not in x else x
    x = x.replace("\\%", "%").replace("\\&", "+").replace("\\_", "_").replace("\\#", "#").replace("---", " - ").replace("--", "-").replace("\\\\", "")
    return " ".join(re.sub(r"(?<!\\)[{}]", "", x) if "\\" not in x else x.split() and x for x in [x]).strip()


def paper(tex):
    body = re.sub(r"(?<!\\)%.*", "", tex)
    macros = re.findall(r"\\(?:newcommand|def)\s*\{?(\\[A-Za-z]+)\}?(?:\[[0-9]\])?\s*\{((?:[^{}]|\{[^{}]*\})*)\}", body)
    body = body.split("\\begin{document}", 1)[-1].split("\\end{document}")[0]
    # The writer's own short names, spelled out where that takes no argument.
    for name, text in macros:
        text = re.sub(r"\\ensuremath\{(.*)\}$", r"\1", text.strip()).replace("\\xspace", "")
        if "#" not in text and len(text) < 60:
            body = re.sub(re.escape(name)+r"(?![A-Za-z])", lambda m, t=text: t, body)
    body = TYPE.sub("", body)
    body = re.sub(r"\\(?:mathrm|text|textbf|textit|emph|texttt|mathbf|textsc|nolinkurl|url|mbox)\{([^{}]*)\}", r"\1", body)
    body = re.sub(r"\\(?:mathrm|text|textbf|textit|emph|texttt|mathbf|textsc|nolinkurl|url|mbox)\{([^{}]*)\}", r"\1", body)
    body = re.sub(r"\\[,;! ]|\\(?:left|right|big|Big|quad|qquad)(?![A-Za-z])", " ", body).replace("~", " ").replace("{,}", ",").replace("$", "")
    lines = [plain(" ".join(x.split())) for x in body.splitlines()]
    return [x for x in lines if x and not re.match(r"\\begin\{(?:tabular|table|figure|threeparttable|tablenotes|center|itemize|enumerate|adjustbox)", x) and not re.fullmatch(r"\\(?:begin|end)\{[a-z*]+\}(?:\[[^\]]*\])?(?:\{[^}]*\})?|\\(?:toprule|midrule|bottomrule|hline)|[{}]+", x)]


EXACT = re.compile(r"(?i)t0|bjd|btjd|epoch|period|^ra|^dec|_ra|_dec|tdb|_id$|^id$|tic")


def short(v, exact=False):
    # Five digits tell every value from its neighbours. Only times, periods and places need more.
    if isinstance(v, str) and re.fullmatch(r"-?[0-9]*\.[0-9]{4,}(?:[eE][-+]?[0-9]+)?", v.strip()):
        v = float(v)
    if isinstance(v, float):
        return f"{v:.10g}" if exact else f"{v:.5g}"
    return str(v) if len(str(v)) < 160 else str(v)[:150]+" …"


def spread(values, exact=False):
    v, short = sorted(values), lambda x: globals()["short"](float(x), exact) if isinstance(x, float) else str(x)
    out = f"n={len(v)} min={short(v[0])} max={short(v[-1])}"
    if len(v) > 2:
        out += f" median={short(statistics.median(v))}"
    if len(v) >= 200:
        q = lambda p: v[min(len(v)-1, int(p*len(v)))]
        out += f" 16%={short(q(.15865))} 84%={short(q(.84135))}"
    elif len(v) > 1:
        out += f" sum={short(math.fsum(v))}"
    return out


def number(x):
    if isinstance(x, bool) or x is None:
        return None
    try:
        f = float(x)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def flat(x, at="", out=None):
    """name = value for everything in a JSON file. A list of alike records becomes one line for each of their fields."""
    out = [] if out is None else out
    if isinstance(x, dict) and len(x) > 40 and any(re.search(r"(?i)source_?id|^tic$|^id$", str(k)) for k in x):
        # A whole row of a catalogue. tools/catalogs holds it against the live one, and the paper uses a few of its columns.
        x = {k: v for k, v in x.items() if k in catalogs.GAIA or k in catalogs.TIC or re.search(r"(?i)teff|logg|mh_|radius|mass|lum|chisq|uwe|vbroad|non_single|variab|duplic|epoch|contratio|disposition", str(k))}
    if isinstance(x, dict):
        kids = list(x.values())
        # Many records under names of their own, one for each sector say, are a table too.
        alike = len(kids) > 5 and all(isinstance(k, dict) for k in kids) and len(set.intersection(*(set(k) for k in kids))) >= max(2, .5*max(map(len, kids)))
        if alike:
            out.append((at, f"{len(kids)} records: "+", ".join(list(map(str, x))[:40])))
            columns(kids, at, out)
        else:
            for k, v in x.items():
                if not QUIET.search(str(k)):
                    flat(v, f"{at}.{k}" if at else str(k), out)
    elif isinstance(x, list):
        nums = [number(v) for v in x]
        if x and all(n is not None for n in nums):
            out.append((at, "["+", ".join(short(v) for v in x)+"]" if len(x) <= 8 else spread(nums)))
        elif x and all(isinstance(v, list) and all(isinstance(w, int) for w in v) for v in x):
            out.append((at, f"{len(x)} pairs of whole numbers"))
        elif x and all(isinstance(v, dict) for v in x) and len(x) > 3:
            out.append((at, f"{len(x)} records"))
            columns(x, at, out)
        elif x and all(isinstance(v, (str, int, float)) for v in x):
            out.append((at, "; ".join(short(v) for v in x[:30])+(f" … {len(x)} in all" if len(x) > 30 else "")))
        else:
            for i, v in enumerate(x[:12]):
                flat(v, f"{at}[{i}]", out)
    elif x is not None and str(x).strip():
        parts = re.split(r"[.]", at)
        out.append((at, short(x, bool(EXACT.search(parts[-1]) or len(parts) > 1 and re.match(r"(?i)median|mean|value|med$", parts[-1]) and EXACT.search(parts[-2])))))
    return out


def columns(rows, at, out):
    keys = collections.OrderedDict((k, None) for r in rows for k in r if not QUIET.search(str(k)))
    for k in keys:
        some = [r[k] for r in rows if r.get(k) not in (None, "")]
        nums = [number(v) for v in some]
        if not some:
            continue
        if all(n is not None for n in nums):
            out.append((f"{at}[].{k}", spread(nums) if len(nums) > 14 else "["+", ".join(short(v) for v in some)+"] "+spread(nums)))
        elif all(isinstance(v, (str, int, float, bool)) for v in some):
            kinds = collections.Counter(map(str, some))
            out.append((f"{at}[].{k}", "; ".join(f"{short(v)}"+(f" x{n}" if n > 1 else "") for v, n in kinds.most_common(12))+(f" … {len(kinds)} different" if len(kinds) > 12 else "")))
        else:
            for i, v in enumerate(some[:3]):
                flat(v, f"{at}[{i}].{k}", out)


def packed(rows, wide=230):
    """What belongs together on one line, and the name of its group only once. Names cost more than values."""
    out, group = [], None
    for k, v in rows:
        parent, _, leaf = k.rpartition(".")
        item = f"{leaf}={v}" if leaf else v
        if parent == group and out and len(out[-1])+len(item) < wide:
            out[-1] += "; "+item
        elif parent == group and out:
            out.append("    "+item)
        else:
            out.append(f"  {parent}: {item}" if parent else "  "+item)
            group = parent
    return out


KINDS = {"<f8": ("d", 8), "<f4": ("f", 4), "<i8": ("q", 8), "<i4": ("i", 4), "<i2": ("h", 2), "|u1": ("B", 1), "|b1": ("B", 1), "<u4": ("I", 4), ">f4": ("f", 4), ">f8": ("d", 8)}


def orbit(bundle):
    """Period and one transit time of each planet, from the fit's own file."""
    out = []
    def walk(x):
        if isinstance(x, dict):
            low = {k.lower(): number(v.get("median", v.get("med")) if isinstance(v, dict) else v) for k, v in x.items()}
            p = next((low[k] for k in low if re.fullmatch(r"(?:p|per|period)(?:_d|_days)?|p_days", k) and low[k]), None)
            t = next((low[k] for k in low if re.fullmatch(r"(?:t0|tc|t_?mid|epoch)(?:_bjd|_btjd)?(?:_tdb)?", k) and low[k] and low[k] > 1000), None)
            if p and t and .2 < p < 1000 and not any(abs(p-a) < 1e-3 for a, _ in out):
                out.append((p, t if t > 2.4e6 else t+2457000))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x[:50]:
                walk(v)
    for p in sorted(Path(bundle).glob("*.json"), key=lambda p: not re.search(r"step3|mcmc", p.name)):
        if p.stat().st_size < 1e7 and not OWN.search(p.name):
            try:
                walk(json.loads(p.read_text(errors="replace")))
            except ValueError:
                pass
        if out:
            break
    return out[:4]


def arrays(path, orbits=()):
    """The columns of a saved NumPy file: how many, from where to where. Of times around a transit also how many lie near it."""
    out = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            raw = z.read(name)
            m = re.match(rb"\x93NUMPY(.)(.)", raw, re.S)
            if not m:
                continue
            size, at = (int.from_bytes(raw[8:10], "little"), 10) if m[1] == b"\x01" else (int.from_bytes(raw[8:12], "little"), 12)
            head = raw[at:at+size].decode("latin1")
            kind, shape = re.search(r"'descr': '([^']+)'", head), re.search(r"'shape': \(([^)]*)\)", head)
            if not kind or not shape:
                continue
            shape, name = [int(x) for x in re.findall(r"[0-9]+", shape[1])], name.removesuffix(".npy")
            if kind[1] not in KINDS:
                out.append((name, f"shape {shape}"))
                continue
            v = array.array(KINDS[kind[1]][0])
            v.frombytes(raw[at+size:at+size+math.prod(shape)*KINDS[kind[1]][1]])
            if kind[1][0] == ">":
                v.byteswap()
            v = [x for x in v if x == x and abs(x) != math.inf]
            if not v:
                continue
            text = (f"shape {shape} " if len(shape) > 1 else "")+f"n={math.prod(shape)}"+(f" finite={len(v)}" if len(v) < math.prod(shape) else "")+f" min={short(float(min(v)), True)} max={short(float(max(v)), True)}"
            if re.search(r"(?i)^(?:time|t|bjd|btjd)(?:_|$)", name) and max(v)-min(v) > 5 and len(v) < 400000:
                times = [x if x > 2.4e6 else x+2457000 for x in v]
                for P, T in orbits:
                    near = [(x-T+P/2) % P-P/2 for x in times]
                    epochs = collections.Counter(round((x-T)/P) for x, d in zip(times, near) if abs(d) < .06)
                    text += f" · around the transits of P={P:.6g} d: farthest {max(map(abs, near)):.3f} d, "+", ".join(f"±{w:g} d: {sum(abs(d) <= w for d in near)}" for w in (.1, .15, .2, .25, .3, .4, .5) if w < P/2)+(f"; {len(epochs)} transits have points in their middle: epochs {', '.join(map(str, sorted(epochs)))}" if len(epochs) < 60 else f"; {len(epochs)} transits have points in their middle")
            if re.search(r"(?i)^(?:dt|phase|t_?rel|time_from|x|t)(?:_|$)|_dt$|hours|_hr$", name) and min(v) < 0 < max(v):
                edge = max(-min(v), max(v))
                text += " · within ±"+", ±".join(f"{w:g}: {sum(abs(x) <= w for x in v)}" for w in (.1, .15, .2, .25, .3, .4, .5, 1, 3, 6, 12) if w < edge)
            elif len(set(v)) <= 40 and len(v) > 40:
                text += " · "+", ".join(f"{k:g} x{n}" for k, n in sorted(collections.Counter(v).items()))
            out.append((name, text))
    return out


def told(v):
    """A value with its errors on one line, with as many digits as the error needs."""
    if isinstance(v, dict) and number(v.get("value")) is not None:
        lo, hi = number(v.get("err_minus")), number(v.get("err_plus"))
        unit = f" {v['unit']}" if v.get("unit") else ""
        return f"{float(v['value']):.10g}"+(f" -{abs(lo):.3g} +{hi:.3g}" if None not in (lo, hi) else "")+unit
    return f"{v:.10g}" if isinstance(v, float) else str(v)[:120]


def measured_again(r):
    """What the fixed program measured, value by value, and what it said to each saved one."""
    lines = ["A fixed, tested program measured the planet again from its light curves and pixel files. OK: the saved value agrees. DIFFERS: it does not. NOT DONE: the program could not say.", ""]
    lines += [f"{c['state']:8} {c['what']}: {'' if c['state'] == 'NOT DONE' else f"saved {told(c.get('saved'))}, measured {told(c.get('measured'))}. "}{c.get('why') or ''}" for c in sorted(r.get("checks", []), key=lambda c: ("DIFFERS", "NOT DONE", "OK").index(c["state"]) if c["state"] in ("DIFFERS", "NOT DONE", "OK") else 3)][:140]
    lines += ["", "Measured values"]+[f"{k} = {told(v)}  {v.get('how') or ''}" for k, v in r["values"].items() if isinstance(v, dict)][:160]
    return "\n".join(lines)+"\n"


def data(bundle, most=75000, each=15000):
    out, seen = [], {}
    files = [p for p in sorted(Path(bundle).glob("*")) if p.is_file() and not OWN.search(p.name)]
    # The files of the single steps first. The collected ones mostly repeat them.
    again = lambda p: bool(re.search(r"master|verdict|contract|catalog|summary", p.name))
    first = lambda p: next((n for n, x in enumerate((r"step3|mcmc", r"step4|completeness|stp_ecc|validation", r"step2|phot", r"step5|ephem|dynam")) if re.search(x, p.name)), 9)
    files.sort(key=lambda p: (again(p), p.suffix != ".json", first(p), p.name))
    for p in files:
        rows = []
        if p.suffix == ".json" and p.stat().st_size < 2e7:
            try:
                rows = flat(json.loads(p.read_text(errors="replace")))
            except ValueError:
                rows = [("", "cannot be read as JSON")]
        elif p.suffix == ".csv" and p.stat().st_size < 3e7:
            with p.open(newline="", errors="replace") as f:
                table = list(csv.DictReader(line for line in f if not line.startswith("#")))
            if table:
                rows = [("", f"{len(table)} rows")]
                columns(table, "", rows)
        fresh = []
        for k, v in rows:
            # The same value under the same last name was said already.
            mark = (re.split(r"[.\]]", k)[-1], v)
            if mark in seen and (len(v) > 3 or again(p)):
                continue
            seen[mark] = p.name
            fresh.append((k, v))
        if fresh:
            lines, n = [x if len(x) <= 420 else x[:400]+" …" for x in packed(fresh)], 0
            # One long file must not push the others out.
            while n < len(lines) and sum(map(len, lines[:n+1])) < each:
                n += 1
            out += [f"== {p.name}", *lines[:n]]+([f"  … {len(lines)-n} more lines, which are only in the file"] if n < len(lines) else [])
    for p in sorted(Path(bundle).rglob("*.sqlite")):
        try:
            with sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1", uri=True) as db:
                rows = db.execute("SELECT state, count(*) FROM trial_slot GROUP BY state").fetchall()
                names = db.execute("SELECT label, count(DISTINCT request_key) FROM label_history GROUP BY label").fetchall() if db.execute("SELECT 1 FROM sqlite_master WHERE name='label_history'").fetchone() else []
            out += [f"== {p.relative_to(bundle)}", *(f"  trials {s}: {n}" for s, n in rows), *(f"  trials under {l}: {n}" for l, n in names)]
        except sqlite3.Error:
            continue
    orbits = orbit(bundle)
    for p in sorted(Path(bundle).glob("*.npz")):
        try:
            rows = arrays(p, orbits)
        except (ValueError, zipfile.BadZipFile, OSError):
            continue
        out += [f"== {p.name}, a saved light curve or fold", *(f"  {k}: {v}" for k, v in rows[:24])] if rows else []
    counts = []
    for p in sorted(Path(bundle).rglob("*.json")):
        if re.search(r"(?i)gate0|step0|prior_art", p.name) and not re.search(r"(?i)posctrl|bench", p.name) and p.stat().st_size < 2e7:
            try:
                rows = [(k, v) for k, v in flat(json.loads(p.read_text(errors="replace"))) if re.search(r"(?i)hits|total|count|match|n_|disposition|status|outcome|verdict", re.split(r"[.]", k)[-1]) and len(v) < 90 and (re.split(r"[.]", k)[-1], v) not in seen]
            except ValueError:
                continue
            seen.update({(re.split(r"[.]", k)[-1], v): p.name for k, v in rows})
            counts += [f"== {p.name}, counts only", *packed(rows)] if rows else []
    counts = "\n".join(x for n, x in enumerate(counts) if sum(map(len, counts[:n])) < 6000)
    text, most = "\n".join(out), most-len(counts)
    # Nothing is left out without saying so.
    if len(text) > most:
        text = text[:most]+f"\n… and {len(out)-text[:most].count(chr(10))} more lines, which are only in the files"
    return (counts+"\n" if counts else "")+text


def meanings(text):
    """What a text itself says its short names stand for."""
    text, out = " ".join(re.sub(r"-\s*\n\s*", "", text).split()), {}
    for m in re.finditer(r"((?:[A-Za-z][A-Za-z'’-]*\s+){1,7}[A-Za-z][A-Za-z'’-]*)\s*\(([A-Z][A-Za-z]{1,5}[A-Z])s?\)", text):
        short_, words = m[2], m[1].split()
        if short_ in out:
            continue
        # The first letters of the last words, where "non-simulated" counts as two and small words may be skipped.
        for n in range(1, len(words)+1):
            some = [p for w in words[-n:] for p in w.split("-") if p]
            if re.fullmatch("".join(f"(?:{c})" for c in short_.lower()), "".join(p[0] for p in some if len(p) > 3 or p[0].lower() in short_.lower()).lower()) and some[0][0].lower() == short_[0].lower():
                out[short_] = " ".join(words[-n:])
                break
    return out


def other_meanings(tex, bib):
    """Short names that the paper spells out in another way than every work it cites that explains them."""
    known, used, said = cited.entries(bib), {k.strip() for m in cited.CITE.finditer(tex) for k in m[2].split(",")}, collections.defaultdict(dict)
    stem = lambda t: {w[:5] for w in re.findall(r"[a-z]+", t.lower()) if len(w) > 2}
    for key in used & set(known):
        path = cited.CACHE/(re.sub(r"[^a-z0-9]+", "_", (known[key].get("doi") or "").casefold())+".txt")
        if known[key].get("doi") and path.is_file():
            for k, v in meanings(path.read_text(errors="replace")).items():
                said[k][key] = v
    return [f"  the paper spells out {k} as \"{v}\", but {', '.join(f'{a} as {b!r}' for a, b in list(said[k].items())[:3])}" for k, v in meanings(re.sub(r"[{}$]|\\[a-z]+", " ", tex)).items() if said.get(k) and not any(len(stem(v) & stem(b)) >= .6*len(stem(v)) for b in said[k].values())]


PLAIN_NAMES = set("TESS MCMC UTC WCS GCRS OOT RMS SNR PDCSAP SAP AAA TSM ESM FOP TFOP JWST ZAMS RLOF CTOI TOI PRF TPF FPP NFPP GP IRSA SIMBAD FFI BJD TDB".split())
USUAL = {"Vanderburg2014K2SFF", "Morton2012VESPA", "Kovacs2002BLS", "Kipping2013bTRICERATOPS", "Claret2011LSM"}    # rightly cited under a name that came later


def not_named(tex, bib):
    """A catalogue, survey or code named right beside a citation, of which the cited work never speaks."""
    known, out = cited.entries(bib), []
    tex = re.sub(r"(?<!\\)%.*", "", tex)
    for m in cited.CITE.finditer(tex):
        keys = [k.strip() for k in m[2].split(",")]
        near = [x for x in (re.search(r"([A-Z][A-Z0-9]{2,7})(?:\}|~|\s|\()*$", tex[max(0, m.start()-18):m.start()]), re.match(r"(?:\s|~)*([A-Z][A-Z0-9]{2,7})(?![A-Za-z0-9-])", tex[m.end():m.end()+14])) if x]
        texts = []
        for k in keys:
            doi = (known.get(k) or {}).get("doi") or ""
            path = cited.CACHE/(re.sub(r"[^a-z0-9]+", "_", doi.casefold())+".txt")
            texts.append(path.read_text(errors="replace") if doi and path.is_file() else None)
        if None in texts:
            continue
        for x in near:
            if x[1] not in PLAIN_NAMES and not any(k+x[1] in USUAL for k in keys) and not any(re.search(rf"(?i){re.escape(x[1])}", t) for t in texts):
                titles = "; ".join(" ".join(re.sub(r"[{}$]", "", str(known[k].get("title"))).split())[:90] for k in keys)
                out.append(f"  \"{x[1]}\" stands beside {', '.join(keys)}, which never names it: {titles} · … {' '.join(tex[max(0, m.start()-70):m.end()+40].split())} …")
    return list(dict.fromkeys(out))


def sources(tex, bib):
    known, used = cited.entries(bib), collections.Counter(k.strip() for m in cited.CITE.finditer(tex) for k in m[2].split(","))
    by_doi = collections.defaultdict(list)
    for f in facts.load():
        by_doi[(f.get("doi") or "").lower()].append(f)
    out = []
    for key in sorted(used):
        e = known.get(key)
        if not e:
            out.append(f"{key}: NOT IN THE LIST OF REFERENCES")
            continue
        names = str(e.get("author") or "").replace("{", "").replace("}", "").split(" and ")
        out.append(f"{key}: {names[0].split(',')[0]}{' et al.' if len(names) > 2 else ''} ({e.get('year')}), {' '.join(re.sub(r'[{}$]', '', str(e.get('title'))).split())} · cited {used[key]} times")
        for f in by_doi.get((e.get("doi") or "").lower(), []):
            out.append(f"    {f.get('place') or ''} {f.get('says') or ''}".rstrip()[:420])
    return "\n".join(out)


def unsettled(bundle):
    """What the programs have against the paper. Names of stars and years are no results."""
    out = []
    for script, *more in (("facts.py", "check"), ("fit_check.py",), ("equations.py",), ("numbers_check.py",), ("references.py",), ("queries.py",)):
        done = subprocess.run([sys.executable, "-IBS", str(HERE/script), *more, str(bundle)], capture_output=True, text=True, timeout=1200)
        lines = [x for x in done.stdout.splitlines() if x.strip()]
        keep, on = [], False
        for x in lines[1:]:
            if re.match(r"\s{1,3}[A-Z]", x):
                on = not re.match(r"\s+(?:OK|PROVED|PLAIN|HOLDS)\b", x) and not re.search(r"UNTRACED -?(?:20[0-9]{2}|[0-9]{6,}(?:\.[0-9]+)?|[0-9.]*)$", x) or bool(re.search(r"UNTRACED .*(?:\{,\}|\.[0-9]{2,})", x))
            if on:
                keep.append(x)
        # The same complaint about ten equations of one source is one.
        head = pp.ended_why(done.returncode, done.stderr or done.stdout) if pp.is_signal(done.returncode) or (not lines and done.returncode) else (lines[0] if lines else "no answer")
        out += [f"== {script.removesuffix('.py')}: {head}", *list(dict.fromkeys(keep))[:60]]
    return "\n".join(out)


def pictures(bundle, out):
    """Every figure as a picture, and where things lie on each other."""
    (out/"figures").mkdir(parents=True, exist_ok=True)
    for old in (out/"figures").glob("*"):
        old.unlink()
    said = subprocess.run([sys.executable, "-IBS", str(HERE/"figures.py"), "--sheet", str(out/"figures/overlaps.png"), str(bundle)], capture_output=True, text=True, timeout=900).stdout
    (out/"figures/overlaps.txt").write_text(said)
    for pdf in sorted((bundle/"figures").glob("*.pdf")):
        subprocess.run(["pdftoppm", "-png", "-singlefile", "-scale-to", "1500", str(pdf), str(out/"figures"/pdf.stem)], check=True, capture_output=True, timeout=120)


def make(bundle, out):
    bundle, out = Path(bundle).resolve(), Path(out)
    texs = [p for p in bundle.glob("*.tex") if "\\begin{document}" in p.read_text(errors="replace")]
    need(len(texs) == 1, f"needs exactly one manuscript, found {len(texs)}")
    need(not out.exists(), f"{out} exists already")
    (out/"figures").mkdir(parents=True)
    tex, bib = texs[0].read_text(errors="replace"), (bundle/"references.bib").read_text(errors="replace")
    (out/"paper.txt").write_text("".join(f"{n}: {x}\n" for n, x in enumerate(paper(tex), 1)))
    (out/"data.txt").write_text(data(bundle)+"\n")
    (out/"sources.txt").write_text(sources(tex, bib)+"\n")
    (out/"open.txt").write_text("\n".join([unsettled(bundle), "== short names", *(other_meanings(tex, bib)+not_named(tex, bib) or ["  nothing"])])+"\n")
    pictures(bundle, out)
    return {p.name: p.stat().st_size for p in sorted(out.rglob("*")) if p.is_file()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("bundle", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    try:
        for name, size in make(args.bundle, args.out).items():
            print(f"{size:9} {name}")
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print("HOLD", exc)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
