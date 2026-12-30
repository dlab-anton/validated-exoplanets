"""Does a finished analysis keep the rules that were learned the hard way? No model takes part.

Each rule stands for a mistake that judges found more than once in this project. The first three kinds are certain, the last one is a
place to look at.

  BROKEN    a number or a file breaks the rule
  MISSING   an analysis that every paper needs is in none of the files
  LEFT      a word that says something was not finished: a fallback, a placeholder, something pending
  LOOK      code that did harm before
"""
import argparse
import collections
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import dossier
import queries
import replay

NEEDED = (    # what every paper needs, and the names under which the files keep it
    ("a fit with free limb darkening", r"free_?ld"), ("a fit with free stellar density", r"run_b|free_?(?:rho|dens|ars)|photoecc"), ("the red-noise factor", r"beta_?(?:eff|red|rn)"), ("odd and even transits", r"odd_?even|mod_?2|parity"), ("every fourth transit", r"mod_?4"),
    ("raw against corrected light curves", r"sap"), ("a search for eclipses at all phases with its own null", r"secondary|eclipse|full_phase"), ("orbital harmonics with errors clustered by orbit", r"ellip\w*(?:_|\.)|a_ellip|beaming"), ("the place of the transit in the pixels", r"tpf|prf|centroid|difference_image"),
    ("false-positive runs with raw trials", r"fpp_all_trials|fpp_mean"), ("runs with inflated noise", r"beta_?(?:red_)?stress|red_?noise_?stress|stress"), ("the correction for the change of variable", r"jac"), ("eccentricity priors", r"stp_?ecc|prior.*(?:rayleigh|eylen)|reweighted"),
    ("companions excluded over separation and mass", r"completeness|det_frac"), ("star counts against the real field", r"trilegal"), ("future transits", r"ephemer"), ("Roche limit and dynamics", r"roche|amd"), ("earlier work", r"prior_?art|gate0|gate_0"), ("archives of radial velocities", r"eso|harps|koa|neid|precision_?rv|prv"))
LEFTOVER = re.compile(r"(?i)not_installed|placeholder|\bpending\b|pending_|_pending|analytic_fallback|fallback_rebound|\bTODO\b|\bFIXME\b|to_be_|dispatch to|incomplete|not yet (?:run|done|integrated)|requires_manual_inspection=?true")
CODE = (    # (pattern, what it did)
    (r"\b0(?:\.0)?\s*<=\s*[a-z_]*(?:x|y|col|row)[a-z_0-9]*\s*<\s*(?:[a-z_]*n[a-z_]*|[\w.]*shape\[\d\])\b", "a pixel with number i reaches from i-0.5 to i+0.5, so a star in the outer half of an edge pixel counts as off the image, or the other way round"),
    (r"\b1\.23\d*\s*\*[^#\n]{0,40}\*\*\s*\(?\s*1\.70?\b", "1.23 is the radius where the relation of Chen & Kipping changes. The factor before R**1.70 is 1.436 (Kempton et al. 2018), so masses come out 14 per cent too small"),
    (r"(?i)(?<!zero )(?<!no )\bDESnookerMove", "this sampler move breaks detailed balance and makes errors too small"),
    (r"_zeng19_mass_from_radius|zeng19_powerlaw", "a power law instead of the tables of Zeng et al. (2019)"),
    (r"0\.98\s*\*\s*\(?\s*\w+\s*\)?\s*\*\*\s*\(?\s*3\.57", "the rocky relation of Parc et al. (2024). It ends at about 1.75 Earth radii"),
    (r"(?i)parc[^\n]{0,40}1\.02\s*\)\s*\*\*\s*\(\s*1(?:\.0)?\s*/\s*0\.27\s*\)|1\.02\s*\)\s*\*\*\s*\(\s*1(?:\.0)?\s*/\s*0\.27\s*\)[^\n]{0,30}\bparc", "R = 1.02 M**0.27 is Equation 5 of Mueller et al. (2024). Parc et al. (2024) print 0.28, so the name is wrong"),
    (r"except\s*(?:Exception)?\s*:\s*\n\s*(?:pass|continue|return\s+(?:\[\]|\{\}|None|0))", "an error is swallowed, so a failed step can look like an empty result"),
    (r"(?:status|verdict|clean|pass(?:ed)?|clear)\"?\]?\s*[=:]\s*(?:True|\"(?:PASS|CLEAN|CLEAR)[^\"]*\")\s*(?:,|\n)", "a verdict that is written down, not worked out"),
    (r"(?:fpp|nfpp|oc_min|sigma|rhat|offset)\w*\"?\]?\s*[=:]\s*-?[0-9]+\.[0-9]{2,}\s*(?:,|\n|#)", "a result typed into the code"))


def convergence(o, at=""):
    if isinstance(o, dict):
        r = next((float(v) for k, v in o.items() if re.search(r"(?i)max_?r_?hat|rhat_?max", str(k)) and dossier.number(v) is not None), None)
        e = next((float(v) for k, v in o.items() if re.search(r"(?i)min_?ess|ess_?min", str(k)) and dossier.number(v) is not None), None)
        if r is not None and r > 1.01 or e is not None and e < 2000:
            yield at, r, e
        for k, v in o.items():
            yield from convergence(v, f"{at}.{k}" if at else str(k))
    elif isinstance(o, list):
        for n, v in enumerate(o[:50]):
            yield from convergence(v, f"{at}[{n}]")


def pairs(o, at=""):
    if isinstance(o, dict):
        yield at, o
        for k, v in o.items():
            yield from pairs(v, f"{at}.{k}" if at else str(k))
    elif isinstance(o, list):
        for n, v in enumerate(o[:200]):
            yield from pairs(v, f"{at}[{n}]")


def wide_images(folder):
    """Contrast curves that reach farther than 4 arcsec, and how far."""
    out = {}
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.suffix in (".csv", ".txt", ".tbl", ".dat") and p.stat().st_size < 200000 and re.search(r"(?i)contrast|_cc|cc_|_plot|pharo|nirc2|niri", str(p.relative_to(folder))):
            rows = [[dossier.number(x) for x in re.split(r"[,\s]+", line.strip())[:2]] for line in p.read_text(errors="replace").splitlines()]
            far = [r[0] for r in rows if len(r) == 2 and None not in r]
            if len(far) > 4 and 4 < max(far) < 30:
                out[p.name] = max(far)
    return out


def forecasts(folder):
    """Printed errors of future transits that are what one gets without the correlation of period and start time: (table, epoch, printed, right)."""
    chains, out = [], []
    for c in sorted(p for p in folder.glob("*.csv") if re.search(r"(?i)chain|posterior", p.name)):
        with c.open(newline="", errors="replace") as f:
            rows = csv.reader(f)
            head = [h.lower() for h in next(rows, [])]
            ip = next((i for i, h in enumerate(head) if re.fullmatch(r"p|per|p_days|period(?:_days|_d)?", h)), None)
            it = next((i for i, h in enumerate(head) if re.match(r"t0|tc|t_0", h)), None)
            if None in (ip, it):
                continue
            v = [(dossier.number(r[it]), dossier.number(r[ip])) for n, r in enumerate(rows) if n % 5 == 0 and len(r) > max(it, ip)]
        v = [x for x in v if None not in x]
        if len(v) > 200:
            t, p = statistics.fmean(x[0] for x in v), statistics.fmean(x[1] for x in v)
            chains.append((statistics.fmean((x[0]-t)**2 for x in v), statistics.fmean((x[1]-p)**2 for x in v), statistics.fmean((x[0]-t)*(x[1]-p) for x in v)))
    for table in sorted(p for p in folder.glob("*.csv") if re.search(r"(?i)ephem", p.name)) if chains else []:
        with table.open(newline="", errors="replace") as f:
            rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
        if not rows:
            continue
        e = next((k for k in rows[0] if k and re.search(r"(?i)epoch|^e$|cycle|transit_n", k)), None)
        errors = [k for k in rows[0] if k and re.search(r"(?i)unc|sig|err", k) and re.search(r"(?i)min", k)]
        E = dossier.number(rows[-1][e]) if e else None
        said = [x for x in (dossier.number(rows[-1][k]) for k in errors) if x]
        if E is None or not said:
            continue
        full = [math.sqrt(max(0, a+2*E*c+E*E*b))*1440 for a, b, c in chains]
        without = [math.sqrt(a+E*E*b)*1440 for a, b, _ in chains]
        if not any(abs(s/x-1) < .08 for s in said for x in full) and any(abs(s/w-1) < .03 and x/w > 1.1 for s in said for w, x in zip(without, full)):
            s, x = next((s, x) for s in said for w, x in zip(without, full) if abs(s/w-1) < .03 and x/w > 1.1)
            out.append((table.name, E, s, x))
    return out


def stand_ins(folder):
    """Archives that were never asked, though a paper may say so: the record names a list from somewhere else that was read in their place."""
    for p in sorted(Path(folder).rglob("*.json")):
        if p.stat().st_size < 3e7 and re.search(r"(?i)sophie[^\"]{0,40}(?:rvfitting|mirror|proxy|index)|rvfitting[^\"]{0,60}sophie|rv_systems\.txt|adv071_sophie", p.read_text(errors="replace")):
            return ["SOPHIE"]
    return []


HONEST = r"(?i)\b(?:list|lists|compilation|index|mirror|catalogue of stars|refused|not reach|could not|did not search|was not searched|no access)\b"


def unasked(folder, text):
    """Passages that report a search of such an archive without a word on what was really read."""
    out = []
    for name in stand_ins(folder):
        for m in re.finditer(name, text):
            near = text[max(0, m.start()-250):m.end()+250]
            if not re.search(HONEST, near):
                out.append((name, " ".join(text[max(0, m.start()-60):m.end()+50].split())))
    return out


ARCHIVES = ("ESO", "HARPS-N", "HARPS", "ESPRESSO", "HIRES", "KPF", "NEID", "SOPHIE", "ELODIE", "CARMENES", "CORALIE", "CADC", "GALAH", "APOGEE", "SIMBAD", "VizieR", "OpenAlex", "arXiv", "Crossref", "Zenodo", "DataCite",
            "ExoFOP", "NASA Exoplanet Archive", "MAST", "GitHub", "Skydex", "RAVEN", "Semantic Scholar", "Europe PMC", "DACE")
EMPTY = re.compile(r"(?i)\b(?:returned|return|hold|holds|held|has|have|had|contain|contains|list|lists|found|find|gave|give|show|shows|yielded|turned up|there (?:is|are|was|were))\s+(?:\w+\s+){0,2}?(?:no|nothing|none|zero|neither|no other)\b"
                   r"|\b(?:no|zero) (?:\w+ ){0,3}(?:match|matches|entry|entries|hit|hits|spectrum|spectra|paper|papers|record|records|mention|mentions|validation|velocities)\b|\bdo(?:es)? not (?:list|have|hold|contain|mention)\b|\b(?:is|are) (?:absent|not listed|not in)\b")


def search_claims(folder, text):
    """Every sentence that says an archive has nothing, held against the record of the search. Only the state NOTHING lets it stand.
    Returns (sentence, archive, what the record says)."""
    path = Path(folder)/"prior.json"
    if not path.is_file():
        return [(where, name, "it was never asked, only a list from elsewhere was read") for name, where in unasked(folder, text)]
    record = json.loads(path.read_text())
    state, out = collections.defaultdict(list), []
    for s in record["sources"]:
        state[s["archive"].casefold()].append(s)
    names = sorted({*ARCHIVES, *(s["archive"] for s in record["sources"])}, key=len, reverse=True)
    own = " ".join(" ".join(record.get("sentences", {}).values()).split())
    for said in re.split(r"(?<=[.;!?])\s+(?=[A-Z(\\])", " ".join(text.split())):
        if said in own or not EMPTY.search(said) or re.search(r"(?i)\bsharp images?\b.{0,60}\bshows? no other star\b", said):    # that no star is seen in an image of Gemini says nothing about the archive of Gemini
            continue
        rest = said
        for name in names:
            if re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", rest):
                rest = re.sub(rf"(?<![\w-]){re.escape(name)}(?![\w-])", " ", rest)    # HARPS-N is not HARPS
                got = state.get(name.casefold())
                bad = [s for s in got or [] if s["state"] != "NOTHING"]
                if not got:
                    out.append((said[:160], name, "the search never asked it"))
                elif bad:
                    out.append((said[:160], name, f"its state is {bad[0]['state']}"+(f" ({bad[0]['reason']})" if bad[0].get("reason") else "")))
    return out


def plain_star(steps, code):
    """Values of one star that cannot all be true: more dust in front of it than on the whole line of sight, a rotation too slow for its measured speed."""
    one = [(name, at, str(k).casefold(), float(n)) for name, o in steps.items() for at, x in pairs(o) for k, v in x.items() if not isinstance(v, (dict, list, bool)) for n in [dossier.number(v)] if n is not None]
    elsewhere = r"(?i)liter|compar|tic_|exofop|vizier|ap_|gsp(?!phot_mag)|flame|trilegal|esphs|\[|morton|berger|3d"
    # What the TESS catalogue has ends at the star. Some analyses saved it as the total of the line of sight, and nothing may be tested against that.
    ends = [3.1*n for _, at, k, n in one if n > 0 and re.search(r"(?i)tic", at) and re.fullmatch(r"e_?bv|ebv_tic", k)]
    total = [n*(3.1 if "ebv" in k else 1) for _, at, k, n in one if n > 0 and not any(abs(n*(3.1 if "ebv" in k else 1)/e-1) < .01 for e in ends) and re.fullmatch(r"sf11_av_upper_bound|av_inf(?:_max)?_mag|ebv_inf_mag|sf11_ebv_upper_bound|a_?v_sf11", k)]
    used = [(name, at, k, n) for name, at, k, n in one if n > 0 and re.search(r"(?i)adopt|host_?(?:star|param)", at) and not re.search(elsewhere, at) and re.fullmatch(r"a_?v(?:_mag|_adopted|_gspphot_mag)?", k)]
    if total and used:
        name, at, k, n = max(used, key=lambda x: x[3])
        if n > 1.05*max(total):
            yield f"{name} {at}.{k}", f"the adopted extinction of {n:g} mag is more than all the dust on this line of sight, {max(total):.3g} mag. The star is then taken as too bright and too large"
    radius = [n for name, at, k, n in one if re.search(r"(?i)adopt|host_?(?:star|param)", at) and not re.search(elsewhere, at) and re.fullmatch(r"r(?:adius)?_?s(?:tar)?(?:_rsun)?|radius_rsun", k) and .05 < n < 60]
    speed = [n for _, at, k, n in one if re.search(r"vsini", k) and not re.search(r"err|template|floor|limit", k) and not re.search(r"(?i)rows\[|gaia", at) and n > 1]
    ends = {float(m[1]) for m in re.finditer(r"(?i)min(?:imum)?_?freq\w*\s*=\s*1(?:\.0*)?\s*/\s*([0-9.]+)", code)} | {float(m[1]) for m in re.finditer(r"(?i)max(?:imum)?_?period\w*\s*=\s*([0-9]+(?:\.[0-9]+)?)", code)}
    for name, at, k, n in one:
        if n > 0 and re.search(r"(?i)rot|lomb", f"{at}.{k}") and re.fullmatch(r"(?:ls_)?(?:best|peak|ls_peak|p_?rot|ls_prot)_?(?:period)?_?d(?:ays)?", k) and not re.search(elsewhere, at):
            if any(abs(n/e-1) < .001 for e in ends):
                yield f"{name} {at}.{k}", f"the rotation period of {n:g} days is the end of the range that was searched, so it is no measurement"
            if radius and speed and n > 1.15*50.6*max(radius)/min(speed):
                yield f"{name} {at}.{k}", f"the rotation period of {n:g} days is too long: at v sin i = {min(speed):g} km/s and {max(radius):.3g} solar radii it is at most {50.6*max(radius)/min(speed):.1f} days"


def fixed_notes(steps):
    """A sentence that calls values consistent, beside a test that says they are not."""
    for name, o in steps.items():
        for at, x in pairs(o):
            low = [(k, dossier.number(v)) for k, v in x.items() if not isinstance(v, (dict, list, bool)) and re.search(r"(?i)(?:^|_)p_?val|chi2?_?p$|^p$|p_chi2", str(k))]
            p = min((n for _, n in low if n is not None), default=1)
            said = next((v for v in x.values() if isinstance(v, str) and re.search(r"(?i)\bconsistent\b(?! with)", v) and not re.search(r"(?i)\b(?:in|not )consistent", v)), None)
            if said and p < .001:
                yield f"{name} {at}", f"the note says \"{' '.join(said.split())[:90]}\", the test beside it gives p = {p:.1g}"


def check(folder):
    folder, out = Path(folder), []
    say = lambda kind, where, what: out.append((kind, where, what))
    js = {}
    for p in sorted(folder.glob("*.json")):
        if p.stat().st_size < 3e7:
            try:
                js[p.name] = json.loads(p.read_text(errors="replace"))
            except ValueError:
                say("BROKEN", p.name, "is no valid JSON")
    need(js, "no JSON files here")
    steps = {n: o for n, o in js.items() if not re.search(r"(?i)posctrl|verify_|manifest|metadata|exofop_|bench", n)}
    # ---- everything that a paper needs
    names = "\n".join(k for o in steps.values() for a, x in pairs(o) for k in [a, *map(str, x)]).casefold()+"\n"+"\n".join(p.name.casefold() for p in folder.rglob("*") if p.is_file())
    for what, pattern in NEEDED:
        if not re.search(pattern, names):
            say("MISSING", "", what)
    # ---- the chains
    for n, o in steps.items():
        for at, r, e in convergence(o):
            say("BROKEN", f"{n} {at}", f"not converged: largest R-hat {r}, smallest effective sample {e}. The rule is below 1.01 and above 2000")
    # ---- errors of the star
    for n, o in steps.items():
        if not re.match(r"step1", n):
            continue
        for at, x in pairs(o):
            low = {str(k).casefold(): v for k, v in x.items()}
            # "Teff_K": {"value": 5518, "err": 85} says the same as two names beside each other.
            for k, v in list(low.items()):
                if isinstance(v, dict) and dossier.number(v.get("value", v.get("median"))) is not None:
                    low[k] = v.get("value", v.get("median"))
                    low[k+"_err"] = next((v[e] for e in ("adopted_err", "err", "error", "err_plus") if dossier.number(v.get(e)) is not None), None)
            if not re.search(r"(?i)adopt|consensus|host_?(?:star|param)|stellar_param", at) or re.search(r"(?i)tayar|breakdown|compar|catalog|tic_|ap_|gsp|flame|spec|exofop", at):
                continue
            for name, least in (("teff", .02), ("r_star|radius", .042), ("m_star|mass", .05)):
                v = next((float(low[k]) for k in low if re.match(name, k) and not re.search(r"err|sig|unc|floor", k) and dossier.number(low[k])), None)
                e = [float(low[k]) for k in low if re.match(name, k) and re.search(r"err|sig|unc", k) and not re.search(r"formal|stat", k) and dossier.number(low[k])]
                if v and e and max(e)/v < least*.99:
                    say("BROKEN", f"{n} {at}", f"the error of {name.split('|')[0]} is {100*max(e)/v:.1f}%, below the floor of {100*least:.1f}% of Tayar et al. (2022)")
    # ---- what was left unfinished
    for n, o in steps.items():
        seen = collections.OrderedDict()
        for at, x in pairs(o):
            for k, v in x.items():
                if isinstance(v, str) and LEFTOVER.search(v) or LEFTOVER.search(str(k)) and v not in (None, False, 0, "", [], {}):
                    seen.setdefault(re.sub(r"\[[0-9]+\]", "[]", f"{at}.{k}"), str(v)[:110])
        for k, v in list(seen.items())[:8]:
            say("LEFT", f"{n} {k}", v)
    # ---- searches that failed
    try:
        failed = collections.OrderedDict()
        for f in queries.searches(folder):
            refused = f["status"] in ("400", "403") or f["status"] == "404" and f["service"] not in ("skydex", "github", None)
            if f["broken"] or refused:
                failed.setdefault((f["file"], f["service"] or "an archive", f["status"] or "error"), set()).add(f["question"][:70] or f["at"])
        for (file, service, status), asked in failed.items():
            say("BROKEN", file, f"{len(asked)} searches of {service} without an answer ({status}): {'; '.join(sorted(asked)[:4])}")
    except (ValueError, OSError):
        pass
    # ---- transit times
    state, said = replay.timing(folder)
    if state == "FOUND":
        for x in said:
            if "agree" not in x:
                say("BROKEN", "transit times", x)
    # ---- contrast curves
    for p in sorted(folder.glob("contrast_curves/*.csv")):
        with p.open(newline="", errors="replace") as f:
            rows = [[dossier.number(a) for a in r[:2]] for r in csv.reader(line for line in f if not line.startswith("#"))]
        rows = [r for r in rows if len(r) == 2 and None not in r]
        if len(rows) > 2:
            if any(a[0] > b[0] for a, b in zip(rows, rows[1:])):
                say("BROKEN", f"contrast_curves/{p.name}", "its separations do not rise")
            if any(b[1] < a[1]-.5 for a, b in zip(rows, rows[1:])):
                say("LOOK", f"contrast_curves/{p.name}", "the limit falls by more than half a magnitude farther out")
            if rows[0][0] < .02 and rows[1][1] > 0 and rows[0][1] == 0:
                say("LOOK", f"contrast_curves/{p.name}", "the limit rises from zero at the star itself. Inside the width of the image nothing is excluded")
    # ---- what must not get out
    ends = []
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.stat().st_size > 3e7 or re.search(r"mast_data|tess_data|exofop_(?:files|downloads)|raw_inputs", str(p)) or p.suffix in (".ps", ".fits", ".html"):
            continue
        name = str(p.relative_to(folder))
        if p.suffix in (".pkl", ".pyc"):
            say("BROKEN", name, "a binary file that does not belong into a package")
            continue
        data = p.read_bytes()
        if p.suffix != ".py":
            for what, pattern in replay.SECRET.items():
                if pattern.search(data):
                    say("BROKEN", name, f"holds {what}")
            if re.search(rb"(?i)[a-z0-9._-]+@(?!(?:example|users)\.)[a-z0-9-]+\.[a-z]{2,}", data) and p.suffix in (".json", ".csv", ".txt") and re.search(rb"(?i)mailto|\"email", data):
                say("BROKEN", name, "holds a private email address")
            if p.suffix in (".csv", ".json") and b"\r\n" in data[:20000]:
                ends.append(name)
    if ends:
        say("LOOK", ", ".join(ends[:8]), "have the line ends of another system")
    # ---- masses of model planets from a power law that the cited tables do not have
    radii = {round(r, 5) for o in steps.values() for _, x in pairs(o) for k, v in x.items() if re.fullmatch(r"(?i)r_?p\w*(?:earth|_re)\w*|median", str(k)) for r in [dossier.number(v.get("median", v.get("value")) if isinstance(v, dict) else v)] if r and 1 < r < 5}
    for name, o in steps.items():
        for at, x in pairs(o):
            for k, v in x.items():
                m = dossier.number(v) if not isinstance(v, (dict, list, bool)) else None
                if m and not re.search(r"(?i)official|curves", at) and re.search(r"(?i)h2o|water", f"{at}.{k}") and re.search(r"(?i)mass|mearth|m_?p|_me\b", f"{at}.{k}") and any(abs(m/(r/1.26)**(1/.278)-1) < .004 for r in radii):
                    say("BROKEN", name, f"{at}.{k} = {m:g} is a power law, (R/1.26)^(1/0.278), and not the tables of Zeng et al. (2019), which give 30 to 50 per cent more for half water. Take it from the tables")
    # ---- distances of neighbours, measured from the star or from where the search began
    for p in sorted(folder.glob("*.csv")):
        if p.stat().st_size < 3e6 and re.search(r"(?i)gaia|neigh|vizier|scene", p.name):
            with p.open(newline="", errors="replace") as f:
                rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
            k = next((k for k in (rows[0] if rows else {}) if k and re.fullmatch(r"(?i)sep(?:aration)?_?(?:arcsec|as)?|_r|dist_arcsec", k)), None)
            near = min((s for s in (dossier.number(r[k]) for r in rows) if s is not None), default=None) if k else None
            if near is not None and .05 < near < 1:
                say("LOOK", p.name, f"the nearest source, most likely the star itself, stands at {near:.2f} arcsec and not at 0. The separations count from the centre of the search, not from the star: work them out from the two positions at one epoch")
    # ---- what the authors of the validation method ask of the data
    times = [dossier.number(v) for o in steps.values() for _, x in pairs(o) for k, v in x.items() if re.fullmatch(r"(?i)(?:exp(?:osure)?_?(?:time)?|cadence)_?(?:d(?:ays)?|min\w*|s(?:ec)?)", str(k)) and dossier.number(v) is not None]
    near = lambda *ts: any(abs(v/t-1) < .03 for v in times for t in ts)
    # Kepler's long cadence, or full-frame images alone. One slow sector beside fast ones is no reason.
    long_ = any(p.is_file() for p in folder.rglob("*_llc.fits*")) or near(.0204336, 29.424, 1765.5, 1800.) and not near(20., 120., 200., 2., 3.333, 120/86400, 200/86400) and not any(re.match(r"(?i)tess.*_(?:lc|tp)\.fits", q.name) for q in folder.rglob("tess*.fits*"))
    weak = []
    for name, o in steps.items():
        for at, x in pairs(o):
            for k, v in x.items():
                if re.search(r"step3|mcmc", name) and re.fullmatch(r"(?i)r_?p_?(?:over_?)?r_?s(?:tar)?|k_ror|ror", str(k)) and isinstance(v, dict) and re.search(r"(?i)run_a|adopted|canonical|primary", at) and not re.search(r"(?i)free", at):
                    m, e = dossier.number(v.get("median", v.get("value"))), [abs(q) for q in (dossier.number(v.get(z)) for z in ("err_plus", "err_minus", "err", "std")) if q]
                    if m and e:
                        weak.append(m/(2*sum(e[:2])/len(e[:2])))
    if long_ or weak and min(weak) < 15:
        say("LOOK", "", "the method's own rule: Giacalone et al. (2021) ask for high-cadence observations besides FPP and NFPP, found no confident validation with 30-minute data, and call the FPP alone unreliable below a signal-to-noise ratio of 15. Here "
            + " and ".join(filter(None, ["the light curves are 30-minute data" if long_ else "", f"the depth is about {min(weak):.0f} times its error" if weak and min(weak) < 15 else ""]))+". The paper has to say so")
    # ---- errors of future transits
    for name, E, said, right in forecasts(folder):
        say("BROKEN", name, f"errors of predicted times leave out that period and start time are correlated: at transit {E:g} it says {said:.1f} min, the chain gives {right:.1f} min. Every error there and in the text is too small")
    # ---- a wide image makes unseen background stars likelier, not rarer
    wide = wide_images(folder)
    if wide:
        near = {}
        for o in steps.values():
            for at, x in pairs(o):
                k = {str(a).upper(): dossier.number(v) for a, v in x.items() if not isinstance(v, (dict, list, bool))}
                if None not in (k.get("TP"), k.get("PTP"), k.get("DTP")) and 0 < k["DTP"] < 1:
                    fpp = 1-k["TP"]-k["PTP"]-k["DTP"]
                    if 0 < fpp < .015 <= fpp/(1-k["DTP"]):
                        near.setdefault((round(fpp, 4), round(k["DTP"], 3)), at)
        name, reach = max(wide.items(), key=lambda t: t[1])
        say("LOOK", name, f"reaches {reach:.1f} arcsec. TRICERATOPS counts background stars too faint for it over the whole image, and most of them as planets. An FPP is then too small by at most 1/(1-DTP)")
        for (fpp, dtp), at in list(near.items())[:4]:
            say("BROKEN", at[-90:], f"passes the limit only with that effect: FPP {fpp}, up to {fpp/(1-dtp):.4f} without it (DTP {dtp})")
    for name in stand_ins(folder):
        say("LOOK", "", f"the archive of {name} was not searched itself: a list of stars from a repository on GitHub was read in its place, which names most stars by their main name in SIMBAD. The paper says that, or leaves {name} out")
    # ---- values that cannot stand beside each other
    for where, what in [*plain_star(steps, "\n".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.py")))), *fixed_notes(steps)]:
        say("LOOK", where, what)
    # ---- the code
    for p in sorted(folder.glob("*.py")):
        text = p.read_text(errors="replace")
        bare = re.sub(r'(?s)(\"\"\"|\'\'\').*?\1', lambda m: "\n"*m[0].count("\n"), text)
        for pattern, why in CODE:
            for m in list(re.finditer(pattern, bare))[:4]:
                line = bare.count("\n", 0, m.start())+1
                now = bare.splitlines()[line-1]
                if not now.lstrip().startswith("#") and "cutoff" not in now:
                    say("LOOK", f"{p.name}:{line}", f"{why}: {' '.join(now.split())[:110]}")
    return list(dict.fromkeys(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("folder", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true")
    args, worst = ap.parse_args(), 0
    for d in args.folder:
        try:
            found = check(d)
        except (ValueError, OSError) as exc:
            print(d.name, "· HOLD", exc)
            worst = 2
            continue
        count = collections.Counter(k for k, _, _ in found)
        worst = max(worst, int(bool(count["BROKEN"] or count["MISSING"])))
        if args.json:
            print(json.dumps(dict(folder=str(d), found=found)))
            continue
        print(d.name, "·", " · ".join(f"{count[k]} {k}" for k in ("BROKEN", "MISSING", "LEFT", "LOOK")))
        for k, where, what in found:
            print(f"  {k:8} {where}{' · ' if where else ''}{what}"[:300])
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
