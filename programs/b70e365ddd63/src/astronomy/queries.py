"""Did a search that failed end up as a search without a match? No model takes part.

The bundle keeps what each archive answered. An answer of "too many requests" or a timeout is no answer, but it has zero hits
like a clean one, and a paper then says that nothing was found. This lists every search that failed, what else was asked of
the same service with success, and whether the paper says that the service was out of reach.

  UNSAID    it failed, nothing else answered in its place, and the paper does not say so
  SAID      it failed, and the paper names the outage
  REPEATED  it failed, but the same question was answered in another place of the bundle
"""
import argparse
import collections
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need

KEEP = re.compile(r"(?i)gate0|step0|receipt|prior|exofop|zenodo|simbad|vizier|tap_|openalex|arxiv|crossref|catalogs_|query|queries")
STATUS = re.compile(r"(?i)^(?:http(?:_?status|_?code)?|status(?:_?code)?|response_code)$")
BROKEN = re.compile(r"(?i)timed? ?out|rate.?limit|too many requests|unavailable|connection (?:error|refused|reset)|max retries|service error|\b(?:429|50[0-4])\b.{0,30}(?:error|server|gateway|too many)|HTTP(?:Error)?[ :]*(?:429|50[0-4])")
SERVICES = {n: re.compile(p, re.I) for n, p in dict(openalex="openalex", arxiv="arxiv", crossref="crossref", simbad="simbad|sesame", vizier="vizier", exofop="exofop", zenodo="zenodo", ads=r"\bads(?:abs)?\b|harvard.edu/search", skydex="skydex",
            eso=r"\beso\b|archive\.eso", nea="exoplanetarchive|nasa_exoplanet|\\bnea\\b", github="github", holaxis="holaxis|auto-?fpp", koa=r"\bkoa\b|keck", tng=r"(?<![a-z])tng(?![a-z])|harps-?n\b|\bia2\b", cadc=r"cadc|canadian", neid=r"(?<![a-z])neid(?![a-z])", mast=r"\bmast\b", gaia=r"gea\.esac|gaia_tap", catalogs="catalog").items()}
OUT = r"(?i)unavailab|outage|offline|out of reach|time[sd]?.?out|rate.?limit|HTTP|could not be (?:reached|queried)|not respond|fallback|unreachable|failed|error [45][0-9]{2}|too many|refused|(?:returned|with|gave|by) an? (?:\w+ )?error|(?:server|service|query|connection) errors?|did not answer|no answer|not available"


def searches(folder):
    """Every place in the kept answers that has a status or an error: (file, path, service, status, broken, question)."""
    out = []

    def walk(x, at, name, line):
        if isinstance(x, dict):
            status = next((v for k, v in x.items() if STATUS.match(str(k)) and re.fullmatch(r"[1-5][0-9]{2}", str(v))), None)
            words = " ".join(str(v)[:300] for k, v in x.items() if isinstance(v, str) and re.search(r"(?i)err|exception|note|reason|message|status", str(k)))
            asked = " ".join(str(v)[:160] for k, v in x.items() if isinstance(v, (str, int)) and re.search(r"(?i)query|url|alias|name|term|doi|id$", str(k)))
            where = f"{at} {asked}"
            service = next((n for n, p in SERVICES.items() if p.search(where)), None) or next((n for n, p in SERVICES.items() if p.search(name)), None)
            if status or BROKEN.search(words):
                bad = str(status) in ("429", "500", "502", "503", "504") or status is None and bool(BROKEN.search(words))
                out.append(dict(file=name, at=at, service=service, status=str(status or ""), broken=bad, question=(asked or at.rsplit("/", 1)[-1])[:120], words=words[:160] if bad else ""))
            for k, v in x.items():
                walk(v, f"{at}/{k}", name, line)
        elif isinstance(x, list):
            for i, v in enumerate(x[:5000]):
                if isinstance(v, str) and re.search(r"(?i)err", at) and BROKEN.search(v):
                    service = next((n for n, p in SERVICES.items() if p.search(f"{at} {v}")), None) or next((n for n, p in SERVICES.items() if p.search(name)), None)
                    out.append(dict(file=name, at=f"{at}[{i}]", service=service, status="", broken=True, question=v[:120], words=v[:160]))
                walk(v, f"{at}[{i}]", name, line)
    for p in sorted(Path(folder).rglob("*.json")):
        name = str(p.relative_to(folder))
        if KEEP.search(name) and not re.search(r"(?i)posctrl|bench", name) and p.stat().st_size < 3e7:
            try:
                walk(json.loads(p.read_text(errors="replace")), "", name, None)
            except ValueError:
                out.append(dict(file=name, at="", service=None, status="", broken=True, question="the file cannot be read", words=""))
    return out


def check(folder):
    texs = [p for p in Path(folder).glob("*.tex") if "\\begin{document}" in p.read_text(errors="replace")]
    need(len(texs) == 1, "needs exactly one manuscript")
    text = " ".join(re.sub(r"(?<!\\)%.*", "", texs[0].read_text(errors="replace")).split())
    found = searches(folder)
    need(found, "the bundle keeps no answers of archives with a status")
    fine = collections.Counter(f["service"] for f in found if not f["broken"])
    last = lambda f: re.sub(r"\W", "", f["question"].lower())[-40:]
    answered = {(f["service"], last(f)) for f in found if not f["broken"]}
    rows = []
    for f in (f for f in found if f["broken"]):
        names = SERVICES.get(f["service"])
        said = bool(names) and any(re.search(OUT, text[max(0, m.start()-160):m.end()+220]) for m in names.finditer(text))
        rows.append(dict(f, state="SAID" if said else "REPEATED" if (f["service"], last(f)) in answered else "UNSAID", others=fine[f["service"]]))
    return rows, len(found)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("bundle", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true")
    args, worst = ap.parse_args(), 0
    for b in args.bundle:
        try:
            rows, n = check(b)
        except (ValueError, OSError) as exc:
            print(b.name, "· HOLD", exc)
            worst = 2
            continue
        count = collections.Counter(r["state"] for r in rows)
        worst = max(worst, int(count["UNSAID"] > 0))
        if args.json:
            print(json.dumps(dict(bundle=str(b), searches=n, failed=rows)))
            continue
        print(b.name, "·", n, "answers kept ·", " · ".join(f"{count[s]} {s}" for s in ("UNSAID", "SAID", "REPEATED")))
        seen = collections.OrderedDict()
        for r in rows:
            if r["state"] == "UNSAID":
                seen.setdefault((r["file"], r["service"], r["status"]), []).append(r)
        for (file, service, status), some in seen.items():
            print(f"  UNSAID {service or 'a service'} {status or 'error'} in {file}: {some[0]['at'] or some[0]['question']} · {some[0]['question']}"[:260]+(f" · and {len(some)-1} more" if len(some) > 1 else "")+f" · {some[0]['others']} other answers of this service")
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
