"""Where does each printed number come from? Traced to the files of the bundle, without a model.

A measured value is traced with its errors: 1.520 +/- 0.085 counts when one place of one file has all
of it. A number on its own counts when it is long enough that a chance match among thousands of numbers
is unlikely, or when the name of the value in the file fits the words around it. Units may differ by
the factors people use, and that is said.

  TRACED   the bundle has it, rounded as printed
  CLOSE    the same place has the errors, or the name, but another value. Most likely a slip
  UNTRACED the bundle does not have it. It was worked out, looked up or mistyped
"""
import argparse
import bisect
import csv
import json
import math
from pathlib import Path
import re
import sys
import urllib.parse

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import cited

BARE = r"(?:[0-9]{1,3}(?:(?:\{,\}|,)[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?"
UP, DOWN = rf"\^\{{?\s*\+?\s*({BARE})\s*\}}?", rf"_\{{?\s*[-−]?\s*({BARE})\s*\}}?"
VALUE = re.compile(rf"(?<![0-9A-Za-z.\\_^{{])([+\-−]?{BARE})(?![0-9])(?:\s*(?:\\,)?\s*(?:{UP}\s*{DOWN}|{DOWN}\s*{UP}|\\pm\s*({BARE})))?(?:\s*(?:\\times|\\cdot)\s*10\^\{{?\s*([+\-−]?[0-9]+)\s*\}}?)?")
FACTORS = {1: "", 100: "in percent", .01: "", 1e3: "times 1000", 1e-3: "divided by 1000", 1e6: "in ppm", 1e-6: "", 24: "in hours", 1/24: "in days", 1440: "in minutes", 86400: "in seconds", 3600: "", 60: "", 1/60: ""}
OFFSETS = (2457000, 2454833, 2459000, 2460000, 2450000, 2400000.5)
SKIP = re.compile(r"\\(?:label|ref|eqref|cite[a-z]*|url|href|nolinkurl|includegraphics|input|bibliography|vspace|hspace|resizebox|setlength|scalebox|rule|fontsize|texttt|tag|cmidrule|multicolumn|multirow|begin|end)\*?(?:\[[^\]]*\])*(?:\{[^{}]*\})?")

# A bold value is a value. Elsewhere a number right behind a brace is a width or an exponent.
INSIDE = re.compile(r"\\(?:mathbf|textbf|boldsymbol|bm|mathrm|text|textit|emph|underline|mbox|sqrt|caption|(?:sub)*section|\{)\*?\{?(?=[+\-−]?[0-9])")
# The name of a star or a record is no number.
CALLED = re.compile(r"(?<![A-Za-z])(?:(?:C?TOI|TIC|KIC|EPIC|KOI|TYC|HIP|HD|BD|GJ|LHS|NGC|UCAC4|WASP|HATS?-P?|KELT|Gaia[~ ]DR[0-9](?=[^0-9]{1,12}[0-9]{15,})|arXiv|zenodo|ADV)(?:\\,|\\texttt\{|[-~\s:.{}])*|(?:Kepler|K2|2MASS J)[-~ ]?(?=[0-9])(?<![0-9] )|2MASS[~ ]J)[0-9]+(?:[-+−.][0-9]+)*(?:\.[0-9]+)?(?![0-9])")


def number(text):
    return float(text.replace("{,}", "").replace(",", "").replace("−", "-"))


def digits(text):
    """Significant digits as printed."""
    s = re.sub(r"[^0-9.]", "", text.replace("{,}", ""))
    return len(s.replace(".", "").lstrip("0")) if "." in s else len(s.lstrip("0").rstrip("0")) or 1


def step(text, power=0):
    s = text.replace("{,}", "").replace(",", "")
    return 10.0**(power-(len(s.split(".")[1]) if "." in s else 0))


def printed(tex):
    """Every number of the paper with its errors and the words around it."""
    # Nothing is cut out, only blanked, so every place in this text is the place in the file.
    blank = lambda m: re.sub(r"[^\n]", " ", m[0])
    body = re.sub(r"(?<!\\)%.*", blank, tex)
    start = body.find("\\begin{document}")+1
    ends = [i for i in (body.find("\\bibliography{", start), body.find("\\begin{thebibliography}", start), body.find("\\end{document}", start)) if i > 0]
    body = " "*start+body[start:min(ends, default=len(body))]
    clean = INSIDE.sub(blank, CALLED.sub(blank, SKIP.sub(blank, body)))
    out = []
    for m in VALUE.finditer(clean):
        up, down = m[2] or m[5] or m[6], m[3] or m[4] or m[6]
        power = int((m[7] or "0").replace("−", "-"))
        near = body[max(0, m.start()-90):m.start()]+" ¦ "+body[m.end():m.end()+40]
        out.append(dict(text=m[0], value=number(m[1])*10.0**power, up=up and number(up)*10.0**power, down=down and number(down)*10.0**power,
                        step=step(m[1], power), estep=min(step(x, power) for x in (up, down)) if up else None, digits=digits(m[1]), near=" ".join(near.split()), at=m.start(), end=m.end()))
    return out


def key(k):
    """A name in a path. What a path or a mark uses itself is written another way."""
    return urllib.parse.quote(str(k), safe="_-.()+@:=*")


def stored(bundle):
    """Every number of the bundle's data files, and each group of numbers that stands together."""
    singles, groups = [], []

    def walk(o, name, path):
        if isinstance(o, dict):
            here = {str(k): float(v) for k, v in o.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)}
            here.update({str(k): float(v) for k, v in o.items() if isinstance(v, str) and re.fullmatch(r"[+-]?[0-9]+\.[0-9]+(?:e[+-]?[0-9]+)?", v)})
            if len(here) > 1:
                groups.append((name, path, list(here.items())))
            for k, v in here.items():
                singles.append((v, name, f"{path}/{key(k)}"))
            for k, v in o.items():
                if isinstance(v, (dict, list)):
                    walk(v, name, f"{path}/{key(k)}")
                elif isinstance(v, str) and len(v) < 4000:
                    text(v, name, f"{path}/{key(k)}")
        elif isinstance(o, list):
            nums = [(str(i), float(v)) for i, v in enumerate(o) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)]
            if 1 < len(nums) < 12:
                groups.append((name, path, nums))
            if len(nums) < 400:
                singles.extend((v, name, f"{path}/{i}") for i, v in nums)
            for i, v in enumerate(o[:400]):
                if isinstance(v, (dict, list)):
                    walk(v, name, f"{path}/{i}")

    def text(v, name, path):
        for m in re.finditer(r"(?<![0-9A-Za-z.])[+-]?[0-9]+\.[0-9]{2,}(?![0-9])", v):
            singles.append((float(m[0]), name, path+"~"))
    for p in sorted(bundle.rglob("*.json")):
        if p.stat().st_size < 30_000_000 and not re.search(r"(?i)sha256|checksum|zenodo_metadata|\.numbers\.json$", p.name):    # a record of what was copied is no source
            try:
                walk(json.loads(p.read_text(errors="replace")), str(p.relative_to(bundle)), "")
            except ValueError:
                continue
    for p in sorted(bundle.rglob("*.csv")):
        if p.stat().st_size < 400_000:
            with open(p, newline="", errors="replace") as f:
                rows = list(csv.reader(f))[:600]
            head = rows[0] if rows else []
            for n, row in enumerate(rows[1:], 2):
                some = [(h, float(c)) for h, c in zip(head, row) if re.fullmatch(r"\s*[+-]?[0-9.]+(?:[eE][+-]?[0-9]+)?\s*", c) and c.strip(" .+-")]
                if 1 < len(some):
                    groups.append((str(p.relative_to(bundle)), f"/{n}", some))
                singles.extend((v, str(p.relative_to(bundle)), f"/{n}/{key(h)}") for h, v in some)
    return singles, groups


class Store:
    def __init__(self, bundle):
        singles, self.groups = stored(bundle)
        self.singles = sorted(singles, key=lambda s: abs(s[0]))
        self.sizes = [abs(s[0]) for s in self.singles]
        JUDGE.paths.clear()
        # groups by each of their numbers, to look up errors fast
        self.by = sorted((abs(v), g) for g, (_, _, items) in enumerate(self.groups) for _, v in items)
        self.keys = [k for k, _ in self.by]

    def like(self, x, room):
        a, b = bisect.bisect_left(self.sizes, abs(x)-room), bisect.bisect_right(self.sizes, abs(x)+room)
        return self.singles[a:b]

    def together(self, x, room):
        a, b = bisect.bisect_left(self.keys, abs(x)-room), bisect.bisect_right(self.keys, abs(x)+room)
        return {g for _, g in self.by[a:b]}


def exact(v):
    return min(len(repr(abs(v)).split("e")[0].replace(".", "").strip("0")), 9)


def fits(x, stored_value, unit, slack=.5):
    return abs(abs(stored_value)-abs(x)) <= slack*unit*1.0001+1e-12*abs(x)


WORDS = [(r"(?i)t_?\{?14|duration", r"(?i)t14|dur"), (r"(?i)fpp", r"(?i)fpp"), (r"(?i)teq|\\teq", r"(?i)teq"), (r"(?i)teff", r"(?i)teff"), (r"(?i)rhat", r"(?i)rhat"), (r"(?i)\bess\b|ESS", r"(?i)ess"),
         (r"(?i)snr|S/N", r"(?i)snr|sn_"), (r"(?i)ruwe", r"(?i)ruwe"), (r"(?i)tsm", r"(?i)tsm"), (r"(?i)esm", r"(?i)esm"), (r"(?i)depth|delta", r"(?i)depth|delta"), (r"(?i)logg", r"(?i)logg"),
         (r"(?i)parallax|varpi", r"(?i)parallax|plx"), (r"(?i)period|P\s*=", r"(?i)period|_p$|/p$"), (r"(?i)epoch|T_0|bjd", r"(?i)t0|bjd|epoch"), (r"(?i)radius|R_p|rearth", r"(?i)rp|radius|rearth"), (r"(?i)mass|M_p|mearth", r"(?i)mp|mass|mearth"),
         (r"(?i)insol|S_", r"(?i)insol|seff|s_inc"), (r"(?i)a/R|a_\{?R", r"(?i)a_rs|a_over|ars"), (r"(?i)impact|\bb\s*=", r"(?i)/b$|/b/|impact"), (r"(?i)rho", r"(?i)rho"), (r"(?i)chi", r"(?i)chi"), (r"(?i)K_\{?\\?(?:mathrm\{)?RV|semi-?ampl", r"(?i)k_rv|krv|semi")]


UNITS = {100: r"^\s*\$?\s*\\?%", 1e6: r"(?i)^[\s$\\,{}a-z]{0,14}ppm", 1e3: r"(?i)^[\s$\\,{}a-z]{0,14}(?:ppt|ms\b|m\s*/?\s*s|mmag|muas|\\ms)", 24: r"(?i)^[\s$\\,{}a-z]{0,14}h(?:r|ours?)?\b", 1440: r"(?i)^[\s$\\,{}a-z]{0,14}min",
         86400: r"(?i)^[\s$\\,{}a-z]{0,14}(?:s|sec)\b"}
RESULT = re.compile(r"(?i)^(?:step|final|release|validation|.*master|.*verdict|.*completeness|.*dynamics|signal_catalog)")
RAW = re.compile(r"(?i)neighbors|controls|trilegal|stars_|receipt|raw_inputs|store/|windows|catalog_query|manifest|exofop|gaia_dr4_full|prior_art|\.csv$")


# A printed unit against the unit a field's name ends in. Different ones cannot be the same value.
SAID = [(k, re.compile(r"^[\s$}\\,{~]*(?:\\(?:mathrm|text|rm)\{)?"+v)) for k, v in dict(rearth=r"(?:\\?rearth|R_\{?\\oplus)", mearth=r"(?:\\?mearth|M_\{?\\oplus)", rsun=r"(?:\\?rsun|R_\{?\\odot)", msun=r"(?:\\?msun|M_\{?\\odot)",
        time=r"(?:yr|d|days?|hr|hours?|min|s)\b", ppm=r"pp[mt]\b", kelvin=r"K\b", angle=r"(?:mas|muas|''|deg|\^\\circ)", speed=r"\\?(?:ms|kms)\b", mag=r"m?mag\b").items()]
NAMED = dict(rearth="rearth re", mearth="mearth me", rsun="rsun", msun="msun", time="yr d day days hr hours min s sec", ppm="ppm ppt", kelvin="k", angle="mas muas arcsec deg uas", speed="ms kms mps", mag="mag mmag")
UNIT = {w: k for k, words in NAMED.items() for w in words.split()}


# A probability has no unit, so it is itself or in percent.
CHANCE = re.compile(r"(?i)prob|fpp|p_?val|(?:^|[/_])(?:p|fap|rhat)(?:_|$)|ratio|frac")
ERROR = re.compile(r"(?i)err|sig|std|unc|plus|minus|rms|mad|sem|spread|scatter|(?:^|_)(?:hi|lo|up|low|upper|lower|e|s)(?:_|$)|^[0-9]+$|^p[0-9]+$")


def topics(text, side):
    return frozenset(i for i, w in enumerate(WORDS) if re.search(w[side], text))


def letter(x):
    return "bcdefgh"[int(x)-1] if x.isdigit() else x


def planet(text):
    """Which planet these words are about, as a letter, if they say so."""
    return {letter(x) for x in re.findall(r"(?<![A-Za-z])(?:planet[~_ ]?|TOI-?[0-9]+[~\s\\]*(?=[b-h]))([b-h]|[1-7])(?![A-Za-z0-9])", text)}


def owner(path):
    """Which planet a place in a file belongs to. A b that holds the value itself is the impact parameter,
    and a bare number may count from zero, so neither says anything."""
    found = set(re.findall(r"(?i:planet)_?([b-h]|[1-7])(?![A-Za-z0-9])", path))
    found |= set(re.findall(r"/([b-h])/(?!(?:median|mean|value|best|err|std|sig|p[0-9]|q[0-9]|lo|hi|up|[0-9])[^/]*$)", path))
    if "impact" not in path:
        found |= set(re.findall(r"[a-z0-9]_([bc])(?=/|$)", path))    # _d and _h are days and hours
    return {letter(x) for x in found}


class Judge:
    """How well a place in the files fits the words around a printed number."""

    def __init__(self):
        self.paths = {}

    def about(self, name, path):
        if (name, path) not in self.paths:
            self.paths[name, path] = topics(path[-60:], 1), owner(path), 2 if RESULT.search(name) else -2 if RAW.search(name) else 0
        return self.paths[name, path]

    def score(self, n, name, path):
        theirs, whose, weight = self.about(name, path)
        leaf = {w for part in path.rsplit("/", 3)[-3:] if not re.fullmatch(r"p[0-9]+", part) for w in re.split(r"[^A-Za-z]+|(?<=[a-z])(?=[A-Z])", part) if w}
        words = bool(n["topics"] & theirs) or n.get("symbol") in leaf or len(n.get("symbol") or "") > 1 and n["symbol"].casefold() in {w.casefold() for w in leaf} or bool({w.casefold() for w in leaf if len(w) > 3} & n.get("nouns", frozenset()))
        other = bool(whose and n["planet"] and not whose & n["planet"])
        last = [UNIT[w] for w in re.split(r"[^a-z]+", path.rsplit("/", 1)[-1].casefold()) if w in UNIT][-1:]
        if last and n.get("unit") and last[0] != n["unit"]:
            words = False
        return weight+3*words-4*other-path.count("/")*.1, words, other


JUDGE = Judge()


def trace(n, store):
    """Where the bundle has this number. Of several places the one whose name fits best."""
    before, _, after = n["near"].partition("¦")
    n = dict(n, topics=topics(before[-45:], 0), planet=planet(before[-70:]))
    symbol = re.search(r"([A-Za-z]+)(?:_\{?\\?(?:mathrm\{|rm )?[A-Za-z]*\}*)?[^A-Za-z0-9]{0,8}=\s*\$?\\?[a-z]*\{?\$?\s*$", before)
    n["symbol"] = symbol[1] if symbol else None
    n["unit"] = next((k for k, v in SAID if v.search(after)), None)
    n["nouns"] = frozenset(w.casefold() for w in re.findall(r"[A-Za-z]{4,}", before[-45:]))-{"mathrm", "textbf", "text", "with", "from", "citet", "citep"}
    whole, best = n["up"] is not None, []
    factors = [(1, "")]+[(f, FACTORS[f]) for f, unit in UNITS.items() if re.search(unit, after)]
    for f, how in factors:
        unit, x = n["step"]/f, n["value"]/f
        if whole:
            eu = n["estep"]/f
            for g in store.together(n["up"]/f, .5*eu*1.0001) & store.together(n["down"]/f, .5*eu*1.0001):
                name, path, items = store.groups[g]
                for o in (0, *OFFSETS) if f == 1 else (0,):
                    hit = next((k for k, v in items if fits(x+o, v, unit)), None)
                    if not hit:
                        continue
                    # The upper error is the one called so.
                    up = [k for k, v in items if fits(n["up"]/f, v, eu) and k != hit]
                    down = [k for k, v in items if fits(n["down"]/f, v, eu) and k != hit]
                    up = next((k for k in up if re.search(r"(?i)plus|up|hi|err1|84", k)), up[0] if up else None)
                    down = next((k for k in down if re.search(r"(?i)minus|low|lo|err2|16", k)), down[0] if down else None)
                    if up and down and ERROR.search(up) and ERROR.search(down) and (f in (1, 100) or not CHANCE.search(path+"/"+hit)):
                        score, _, other = JUDGE.score(n, name, path+"/"+hit)
                        best.append((score+(2 if re.search(r"(?i)median|value|best", hit) else 0), dict(state="TRACED", file=name, path=path, keys=[hit, up, down], how=how, factor=f, offset=o, other=other), exact(dict(items)[hit])))
                    break
        else:
            for o in (0, *(OFFSETS if f == 1 and n["value"] < 10000 and n["step"] < .01 else ())):
                for v, name, path in store.like(x+o, .5*unit*1.0001)[:4000]:
                    if fits(x+o, v, unit) and (f in (1, 100) or not CHANCE.search(path)) and (o or (v < 0) == (n["value"] < 0) or n["value"] == 0 or n["text"].strip()[0] not in "+-−"):
                        score, words, other = JUDGE.score(n, name, path)
                        # A short number needs its name in a file of results, a long one can hardly match by chance.
                        sure = words and score > (2 if n["digits"] == 3 else .5) and n["digits"] > 2 or n["digits"] > (4 if RESULT.search(name) else 7)
                        best.append((score, dict(state="TRACED", file=name, path=path, how=how, factor=f, offset=o, weak=not sure, other=other), exact(v)))
    if best:
        # A rounded copy is a copy. Among places that fit as well, the most exact one is the origin.
        top = max(best, key=lambda b: (not b[1].get("weak"), b[0]))
        if not top[1].get("weak"):
            top = max((b for b in best if not b[1].get("weak") and b[0] > top[0]-1), key=lambda b: (b[2], b[0]))
        if top[1].get("weak") and n["digits"] > 3:
            # No name fits, but the files of results have it under one name only.
            named = {b[1]["path"].rsplit("/", 1)[-1] for b in best if RESULT.search(b[1]["file"])}
            if len(named) == 1:
                top = max((b for b in best if RESULT.search(b[1]["file"])), key=lambda b: b[0])
                top = top[0], dict(top[1], weak=False, how=(top[1]["how"]+" by the number").strip())
        if not top[1].get("weak") or n["digits"] > 3:
            return dict(top[1], score=round(top[0], 1), places=len(best))
    if whole:
        # The value alone, when its errors were worked out elsewhere.
        alone = trace(dict(n, up=None, down=None), store)
        if alone["state"] == "TRACED" and not alone.get("weak"):
            return dict(alone, how="value only, its errors are elsewhere", alone=True)
    # A share that is left over: 98.14 percent excluded is 0.01865 surviving.
    if not whole and n["digits"] > 3:
        scale = 100 if re.search(UNITS[100], after) else 1
        rest = 1-n["value"]/scale
        found = [s for s in store.like(rest, .5*n["step"]/scale*1.0001) if fits(rest, s[0], n["step"]/scale) and RESULT.search(s[1])] if 0 < rest < 1 else []
        if found:
            return dict(state="TRACED", file=found[0][1], path=found[0][2], how="what is left of one", factor=scale, rest=True, offset=0, weak=len(found) > 3)
    # The errors stand in one place with a value that is nearly this one: a slip of a digit.
    if whole and sum(len(str(round(n[x]/n["estep"]))) for x in ("up", "down")) >= (4 if n["up"] != n["down"] else 3):
        for g in store.together(n["up"], .5*n["estep"]*1.0001) & store.together(n["down"], .5*n["estep"]*1.0001):
            name, path, items = store.groups[g]
            if RAW.search(name) or not any(re.search(r"(?i)err|sig|unc|plus|minus|std", k) for k, _ in items):
                continue
            for k, v in items:
                if JUDGE.score(n, name, f"{path}/{k}")[1] and abs(v) > 3*n["up"] and abs(abs(v)-abs(n["value"])) < min(.35*abs(v), 30*n["up"]) and not re.search(r"(?i)err|sig|unc|plus|minus|std", k):
                    return dict(state="CLOSE", file=name, path=f"{path}/{key(k)}", found=v)
    return dict(state="UNTRACED")


def check(bundle, least=4):
    bundle = Path(bundle)
    tex = [t for t in bundle.glob("*.tex")]
    need(len(tex) == 1, "needs exactly one .tex")
    store = Store(bundle)
    need(store.singles, "no data files with numbers in this bundle")
    rows = []
    for n in printed(tex[0].read_text(errors="replace")):
        if n["up"] is None and n["digits"] < least or 1900 < n["value"] < 2100 and n["step"] == 1:
            continue
        rows.append(dict(n, **trace(n, store)))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("bundle", nargs="+")
    ap.add_argument("--all", action="store_true", help="also list what was traced")
    ap.add_argument("--json", action="store_true")
    args, bad = ap.parse_args(), 0
    for b in args.bundle:
        try:
            rows = check(b)
        except (ValueError, OSError) as exc:
            print(Path(b).name, "· HOLD", exc)
            bad = 2
            continue
        count = {s: sum(r["state"] == s for r in rows) for s in ("TRACED", "CLOSE", "UNTRACED")}
        bad = max(bad, int(count["CLOSE"] > 0))
        if args.json:
            print(json.dumps(dict(bundle=str(b), numbers=rows)))
            continue
        print(Path(b).name, "·", " · ".join(f"{v} {k}" for k, v in count.items()))
        for r in rows:
            if r["state"] != "TRACED" or r.get("other") or args.all:
                print(f"  {'OTHER PLANET?' if r.get('other') else r['state']} {r['text'].strip()}"+(f" · the file has {r['found']:.8g} at {r['file']}{r['path']}" if r["state"] == "CLOSE" else f" · {r['file']}#{r['path']}{'/'+'|'.join(r['keys']) if r.get('keys') else ''} {r['how']}" if r["state"] == "TRACED" else "")+f"\n      {r['near'][-130:]}")
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
