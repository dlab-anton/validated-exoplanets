"""The public folder of one star: what people and search engines read first, and the part of the record from which every number of it can be worked out again.

    make(record, numbers, out, ...)     writes it, and returns its size

  README.md                              the page: every name of the star, the numbers, each rule with its limit and its source, what is not claimed
  TOI-9_TIC-1.json                       the same for programs
  TOI-9.01_transit.svg                   the folded light with the fitted transit, and each single transit
  TOI-9.01_transit_folded_light.csv      the numbers that the folded light in this picture is drawn with
  TOI-9.01_folded-light.csv              the light curve that the odds were worked out for
  TOI-9.01_transits.csv                  every transit: when, how deep, in which sector
  TOI-9_light-curve-files.csv            the public files: address, size, SHA-256. The files themselves stay where they came from
  record/                                the files of the record that the numbers rest on
  VERSION, SHA256SUMS.txt                the version of the programs, and the checksums

Only what stands in KEEP goes out, and of these files only what `clean` leaves. So a file that a later version of the programs writes into a record stays at home until somebody has put it on the list.
Only verified image citations go out. The curves, permission letters and other uploads stay private. What the lists say (who listed the signal first) is named and credited.
The page is a function of the folder alone. tools/again draws it once more and compares.
"""
import csv
import datetime
import gzip
import html
import json
import math
from pathlib import Path
import re
import shutil
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
import answer
from core import need
import bulk
import catalogue
import doubts as _doubts
import source_sentences
import hashlib
import image_rights
import kepler_noise
import plain
import first_lister
import first_evidence
import short
import verdict
import volume

FORMAT = "4"    # since 4 each picture has its numbers beside it (folded_light)
CAVEAT = "I did not measure a mass. Statistical validation is not dynamical confirmation."
CAVEAT_MANY = "I did not measure planet masses. Statistical validation is not dynamical confirmation."


def caveat(many=False):
    return CAVEAT_MANY if many else CAVEAT
# What may go out of a record: the name of the file, with NN for the number of the signal
KEEP = ("star.txt", "identity.json", "catalogues.json", "companions.json", "signals.json", "data.json", "star.json", "explanation.json", "settle.json", "prior.json", "prior_old.json", "followup.json", "verdict.json", "background.csv", "tic_neighbours.csv", "gaia_dr3_neighbours.csv", "gaia_dr4_neighbours.csv", "gaia_dr4_epoch_astrometry.fits", "doubts.json", "finding_sources.json", "known_planets.json", "listed_companions.json", "refereed_odds.json", "odds_explained.json", "odds_explained_NN.json", "waves_explained.json", "waves_explained_NN.json", "other_signals.json", "planet_NN.json", "planet_NN_chain.csv", "planet_NN_fold.csv", "planet_NN_model.csv",
        "fpp_NN.json", "fpp_NN_trials.csv", "public_odds_NN.json", verdict.speeds.FILE, "first_lister.json", "how.json", "status.json")
# tools/again asks whether the middle and the width of the samples are those of the record, to a tenth of the error. The middle of n samples of a normal law is known to 1.2533/sqrt(n) of it. With n = (1.2533 x 5/.1)^2 a true record fails once in some two million times (5 sigma)
SAMPLES = math.ceil((1.2533*5/.1)**2)
TELLING = ("TOI", "KOI", "K2", "Kepler", "EPIC", "KIC", "HD", "HIP", "GJ", "TIC", "Gaia DR3", "Gaia DR4", "2MASS", "WISE", "TYC", "LHS", "LTT", "LP", "Wolf", "Ross", "BD", "CD", "WASP", "HAT")    # the first ones lead


def read(p):
    return json.loads(Path(p).read_text()) if Path(p).is_file() else {}


def dump(p, d):
    Path(p).write_text(json.dumps(d, indent=1, ensure_ascii=False, allow_nan=False)+"\n")


# ---------------------------------------------------------------- names
def all_names(who):
    """Every name of the star, the telling ones first. Gaia DR4 is there even if no list has it yet."""
    out = [who.get("name")]+[n["name"] if isinstance(n, dict) else n for n in who.get("names") or []]
    out += [f"TIC {who['tic']}"] if who.get("tic") else []
    out += [f"Gaia DR4 {who['gaia_dr4_source_id']}"] if who.get("gaia_dr4_source_id") else []
    out += [f"Gaia DR3 {who['gaia_dr3_source_id']}"] if who.get("gaia_dr3_source_id") else []
    out += [f"{k.upper()} {x}" for k in ("kic", "epic") for x in (who.get(k) or [])]
    rank = lambda n: next((i for i, t in enumerate(TELLING) if re.match(re.escape(t)+r"[- ]?[A-Z]?[\dJ]", n)), len(TELLING))
    return sorted(dict.fromkeys(n for n in out if n), key=lambda n: (n != who.get("name"), rank(n), n))


def title_of(who):
    """The name of its folder: the name that people use, and the number in the TESS Input Catalog."""
    name = re.sub(r"[^A-Za-z0-9.+-]+", "-", who["name"]).strip("-")
    return name if not who.get("tic") or f"TIC {who['tic']}" == who["name"] else f"{name}_TIC-{who['tic']}"


def spellings(name):
    """TIC 123, TIC123 and TIC-123: a search for one of them does not find the others."""
    m = re.fullmatch(r"(TIC|TOI|KOI|EPIC|KIC|HD|HIP)[- ]?(\d+(?:\.\d\d)?)", name)
    return [f"{m[1]} {m[2]}", f"{m[1]}-{m[2]}", f"{m[1]}{m[2]}"] if m else [name]


def label(who, nn):
    return f"{who['name']}.{nn}"


def file_of(who, nn):
    """The same in the name of a file: without a blank, which breaks links."""
    return re.sub(r"[^A-Za-z0-9.+-]+", "-", label(who, nn))


# ---------------------------------------------------------------- what may go out
_GAIA_WHY = re.compile(r"^(?:no table of Gaia in the record|(?:catalogues\.json(?:/[\w.-]+)*|gaia[\w.-]*neighbours[\w.-]*\.csv|catalogues/[\w.-]+\.csv)(?: does not hold the star with its neighbours)?)$")


def _benign_followup_check(c):
    what, why = str(c.get("what") or ""), str(c.get("why") or "").strip()
    if what == "single speeds of Gaia DR4":
        return why == "they are in the record" and c.get("state", "OK") == "OK" and not c.get("serious")
    return (what == "neighbours of Gaia in the apertures" and bool(_GAIA_WHY.match(why))) or (what == "remarks on the star" and why == "0 read")


def uploads(record, numbers):
    """List unlicensed images and other observer uploads that still affect this record."""
    record, numbers, out = Path(record), list(numbers) or [None], []
    _, page = volume.page_of(record)
    gone = volume.stripped(page)[1] if page else {}
    if gone and volume.touched(record, gone):
        out.append("the programs had uploads in hand: "+", ".join(f"{k} {n}" for k, n in gone.items()))
    f = [read(record/"followup.json")]
    for n in numbers:
        specific = read(record/f"followup_{n}.json") if n else {}
        f.append(specific)
        try:
            image_rights.page_inputs(record, read(record/f"fpp_{n}.json") if n else {}, (f[0], specific))
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            out.append(f"signal {n}: {exc}" if n else str(exc))
    out += [f"{len(x[k])} {k} of other observers" for x in f for k in ("spectra", "observations", "contradictions") if x.get(k)][:3]
    bad_checks = [c for x in f for c in (x.get("checks") or []) if not _benign_followup_check(c)]
    if bad_checks:
        out.append(f"{len(bad_checks)} followup checks of other observers")
    vals = read(record/"star.json").get("values") or {}
    for param in ("star_temperature", "star_radius", "star_mass", "star_logg"):
        v = vals.get(param)
        if isinstance(v, dict) and re.search(r"(?i)spectr", str(v.get("how"))) and not re.search(r"(?i)\b(?:apogee|galah|lamost|rave|cks)\b", str(v.get("source"))):    # those are published catalogues. CKS: J/AJ/156/264, asked for by fetch.py, never an upload
            out.append(f"{param} of the star comes from an uploaded spectrum ({v.get('source')})")
    return out


THEIRS = re.compile(r"^exofop_notes$")    # notes that observers wrote for each other
SECTIONS = ("spectroscopy", "imaging", "time_series", "notes", "files", "stellar_companions", "planet_parameters", "stellar_parameters", "magnitudes")
HIT = ("source", "source_name", "id", "part", "data", "title", "year", "url", "doi", "arxiv", "what", "signal", "says", "period", "planets", "against", "against_words", "own_work", "how", "raised", "arcsec", "by", "was", "work", "repository", "mean_score", "score")
SOURCE = ("id", "name", "archive", "kind", "group", "part", "must", "state", "reason", "asked_utc", "as_of", "control", "hits")


def clean(name, d, *, companions=()):
    """One file of the record without what is not needed or not ours to give away."""
    d = dict(d)
    if name in ("identity.json", "catalogues.json", "signals.json"):
        d.pop("requests", None)    # the questions, one by one. tools/fetch asks them again
    if name == "identity.json":
        d["names"] = [n for n in d.get("names") or []]
    if name == "signals.json":
        d.pop("exofop", None)
    if name == "prior.json":    # what was asked, when, and what it said, in our words. The texts of the works themselves belong to their authors
        keep = [h for h in d.get("hits") or [] if not THEIRS.match(str(h.get("source"))) and not (h.get("source") == "exofop" and h.get("section") in SECTIONS)]
        cut = len(d.get("hits") or [])-len(keep)
        def short_(h):
            out_h = {k: (str(h[k])[:600] if k in ("says", "title", "against_words") and h[k] else h[k]) for k in (*HIT, *(("text",) if h.get("source") == "auto_fpp" else ())) if h.get(k) not in (None, "", [])}
            if str(h.get("source") or "") in ("exofop_ctoi", "exofop_toi"):
                out_h.pop("says", None)    # observer comments/usernames stay private
            return out_h
        star = {k: v for k, v in (d.get("star") or {}).items() if k in ("name", "names", "ra", "dec", "tic", "periods", "period_from", "keys")}
        d = dict(what_this_is="The search for earlier work on this star: every source, when it was asked, what it said. The texts that were found are named with their address and not copied. Notes of observers on ExoFOP are left out.", program=d.get("program"), version=d.get("version"), made_utc=d.get("made_utc"), code=d.get("code"),
                 star=star, sources=[{k: s[k] for k in SOURCE if k in s} for s in d.get("sources") or []], hits=[short_(h) for h in keep], left_out=f"{cut} entries of ExoFOP on observations", **({"own_earlier": d["own_earlier"]} if d.get("own_earlier") else {}))
    if name == "explanation.json":    # a signal that nobody has listed is work in progress, and no part of this result
        d["signals"] = {k: v for k, v in (d.get("signals") or {}).items() if not k.startswith("new")}
    if name == "settle.json":
        d.pop("also", None)
    if name.startswith("fpp_") and "checks" in d:
        # A refusal can include a private path or letter status. Keep its outcome.
        d["checks"] = [dict(what=c["what"], state=c.get("state"), why="excluded from the odds")
                       if c.get("what") == "image not used" else c for c in d["checks"]]
    if name == "followup.json":
        d = {k: v for k, v in d.items() if k in ("what_this_is", "tic", "checks", "contradictions", "images", "spectra", "observations", "companions")}
        # Only the odds carry image citations. Never copy free text or local curve paths.
        if d.get("images") or d.get("companions"):
            d.pop("what_this_is", None)
            d["images"] = []
            d["companions"] = [f"{c['sep']} arcsec ({image_rights.reference(c)}, {c['table']})" for c in companions]
        if "checks" in d:
            d["checks"] = [c for c in d["checks"] if _benign_followup_check(c)]
    return d


def thin(path, to, rows=SAMPLES):
    """The samples of the fit: uniformly across the whole chain, each value to a thousandth of its own scatter."""
    with Path(path).open(newline="") as f:
        head, *body = csv.reader(f)
    if len(body) > max(rows, 1):
        n_ = max(rows, 2)
        body = [body[round(i*(len(body)-1)/(n_-1))] for i in range(n_)]
    digits = []
    for i in range(len(head)):
        x = [float(r[i]) for r in body]
        s = statistics.pstdev(x)
        digits.append(max(0, 3-math.floor(math.log10(s))) if s > 0 else 12)
    with Path(to).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows([f"{float(v):.{n}f}" for v, n in zip(r, digits)] for r in body)


def names_of_files(numbers):
    return [k.replace("NN", n) for k in KEEP for n in (numbers if "NN" in k else [""])]


# ---------------------------------------------------------------- the numbers
def display_planet(sig_name, po_sig=None):
    """Well-known name first in human-facing tables when the record uses a TIC primary name."""
    old_n = (po_sig or {}).get("old_name") if isinstance(po_sig, dict) else None
    if old_n and str(sig_name).startswith("TIC ") and not re.match(r"^(?:TIC|CTOI)\b", str(old_n)):
        return f"{old_n} ({sig_name})"
    return sig_name


def summary(repo):
    """The outcome in one small file, from the record in the folder."""
    record = Path(repo)/"record"
    how, status, who = read(record/"how.json"), read(record/"status.json"), read(record/"identity.json")
    d = short.result(record, how["title"], how["repository"])
    d.update(what_this_is="The outcome for this star in one file. README.md says the same in words.", format=FORMAT, statement=CAVEAT, names=all_names(who), programs=how["programs"])
    judged = read(record/"verdict.json")["signals"]
    prior_j = read(record/"prior.json")
    prior_old_j = read(record/"prior_old.json")
    for s in d["signals"]:
        n = s["number"]
        x, o = how["signals"][n], (judged.get(n) or {}).get("odds") or {}
        fpp_d = read(record/f"fpp_{n}.json")
        nfpp_plain = verdict.number(fpp_d, "nfpp_plain")
        nfpp_all = verdict.number(fpp_d, "nfpp")
        s["odds"] = dict(what_this_is="What the rules hold against the limits. fpp: with the other sound signals of the star counted in favour, where there are any; alone: without them. nfpp: as TRICERATOPS prints it, for which the limit was made; nfpp_with_all_light: with the term for the light of each neighbour given back.",
                         fpp=o.get("used"), fpp_upper=o.get("upper"), alone=o.get("alone"), factor=o.get("factor"), nfpp=nfpp_all if nfpp_plain is None else nfpp_plain, nfpp_with_all_light=nfpp_all)
        t3 = plain.three_odds(repo, n, sv=judged[n])
        em_low = plain.exominer_low_scores(repo, n, period=verdict.number(read(record/f"planet_{n}.json"), "period"))
        po_sig = (prior_old_j.get("signals") or {}).get(n) if verdict.is_prior_old(prior_old_j) else None
        searched_day = (po_sig.get("search_date") or prior_old_j.get("search_date")) if po_sig else ((prior_j.get("made_utc") or "")[:10] or None)
        s.update(names=[f"{a}.{n}" for a in all_names(who) if re.match(r"(?:TOI|KOI|TIC|EPIC|KIC)\b", a)], listed_first=x["listed_first"], period_by=x["period_by"], exam=x["exam"], public_triceratops=read(record/f"public_odds_{n}.json") or None, three_odds=t3, exominer_low=em_low, earlier_work_searched=searched_day)
        if po_sig:
            s["previous_publication"] = dict(first_published=po_sig["first_published"], doi=po_sig["doi"], url=po_sig["url"], search_date=po_sig.get("search_date") or prior_old_j.get("search_date"), old_period_d=po_sig["old_period_d"], old_radius_rearth=po_sig["old_radius_rearth"], **({"old_name": po_sig["old_name"]} if po_sig.get("old_name") else {}))
        w = (status.get("signals") or {}).get(n)
        if w:
            s["status"] = w
    d["changes"] = status.get("changes") or []
    return d


def source_of(r):
    """The published source of a rule, as people cite it, with a link."""
    s = r.get("source") or {}
    if not s.get("paper"):
        return "a duty of whoever publishes" if r.get("decides", True) else "shown, does not decide"
    e = bib().get(s["paper"]) or {}
    m = re.match(r"(.+?)(\d{4})", s["paper"])
    name = f"{m[1]} et al. {m[2]}" if m else s["paper"]
    link = f"https://doi.org/{e['doi']}" if e.get("doi") else f"https://arxiv.org/abs/{e['eprint']}" if e.get("eprint") else ""
    return (f"[{name}]({link})" if link else name)+(f", {s['place']}" if s.get("place") else "")


def bib(cache={}):
    if not cache:
        for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", (HERE/"more.bib").read_text(), re.S):
            cache[m[1]] = {k.lower(): v.strip("{} ") for k, v in re.findall(r"(?m)^\s*(\w+)\s*=\s*[{\"](.*?)[}\"],?\s*$", m[2])}
    return cache


# ---------------------------------------------------------------- the picture
W, H = 760, 300
DOT, FIT, INK, SOFT, LINE = "#1b3a5c", "#c44e1f", "#22272d", "#5d6b7a", "#d5dbe2"


def ticks(low, high, most=5):
    step = 10**math.floor(math.log10((high-low)/most))
    step = next(step*k for k in (1, 2, 5, 10) if (high-low)/(step*k) <= most)
    a = math.ceil(low/step-1e-9)
    return [k*step for k in range(a, math.floor(high/step+1e-9)+1)]


def picture(repo, nn):
    """The light on top of each other with the fitted transit, and every single transit, as SVG. No program but Python is needed, and the same record gives the same bytes."""
    record = Path(repo)/"record"
    rows = lambda p: [{k: float(v) for k, v in r.items() if v not in ("", None)} for r in csv.DictReader(p.read_text().splitlines())] if p.is_file() else []
    fold, model, p, who = rows(record/f"planet_{nn}_fold.csv"), rows(record/f"planet_{nn}_model.csv"), read(record/f"planet_{nn}.json"), read(record/"identity.json")
    text = lambda x, y, s, size=12, ink=INK, anchor="start", more="": f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{ink}" text-anchor="{anchor}"{more}>{html.escape(str(s))}</text>'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif" role="img">', f"<title>Transits of {html.escape(label(who, nn))}</title>", f'<rect width="{W}" height="{H}" fill="#ffffff"/>']

    def panel(x0, x1, xs, ys, title, xname, yname, draw):
        top, foot = 44, H-46
        (a, b), (c, d) = xs, ys
        X, Y = lambda v: x0+(v-a)/(b-a)*(x1-x0), lambda v: foot-(v-c)/(d-c)*(foot-top)
        out.append(text(x0, 22, title, 13))
        for v in ticks(c, d):
            out.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{LINE}" stroke-width="1"/>'+text(x0-6, Y(v)+4, f"{v:g}", 11, SOFT, "end"))
        for v in ticks(a, b):
            out.append(text(X(v), foot+16, f"{v:g}", 11, SOFT, "middle"))
        out.append(text((x0+x1)/2, foot+34, xname, 11, SOFT, "middle")+text(x0, 38, yname, 11, SOFT))
        draw(X, Y, lambda v: c <= v <= d)
    if fold:
        low, high = min(min(r["flux_ppm"]-r["err_ppm"] for r in fold), min((r["flux_ppm"] for r in model), default=0)), max(r["flux_ppm"]+r["err_ppm"] for r in fold)
        pad = .06*(high-low) or 1

        def light(X, Y, inside):
            for r in fold:
                out.append(f'<line x1="{X(r["hours"]):.1f}" x2="{X(r["hours"]):.1f}" y1="{Y(r["flux_ppm"]-r["err_ppm"]):.1f}" y2="{Y(r["flux_ppm"]+r["err_ppm"]):.1f}" stroke="{DOT}" stroke-width="1" opacity="0.45"/><circle cx="{X(r["hours"]):.1f}" cy="{Y(r["flux_ppm"]):.1f}" r="2.6" fill="{DOT}"/>')
            if model:
                out.append(f'<polyline fill="none" stroke="{FIT}" stroke-width="2" points="{" ".join(f"{X(r["hours"]):.1f},{Y(r["flux_ppm"]):.1f}" for r in model)}"/>')
        n = verdict.number(p, "transits_used")
        panel(62, 420, (min(r["hours"] for r in fold), max(r["hours"] for r in fold)), (low-pad, high+pad), f"{label(who, nn)}: {n:.0f} transits on top of each other" if n else label(who, nn), "hours from the middle of the transit", "change of the light (ppm). Dots: means of the light. Line: fitted transit", light)
    some = [t for t in p.get("transits", []) if t.get("state") == "kept" and t.get("depth_ppm") is not None and t.get("depth_err_ppm")]
    if some:
        y = sorted(t["depth_ppm"] for t in some)
        cut = lambda q: y[min(len(y)-1, int(q*len(y)))]
        few = len(some) <= 60
        low, high = (min(0, min(t["depth_ppm"]-t["depth_err_ppm"] for t in some)), max(t["depth_ppm"]+t["depth_err_ppm"] for t in some)) if few else (cut(.02)-.3*(cut(.98)-cut(.02)), cut(.98)+.3*(cut(.98)-cut(.02)))
        pad = .06*(high-low) or 1

        def singles(X, Y, inside):
            for t in some:
                if not inside(t["depth_ppm"]):
                    continue
                odd, x, v = t["n"] % 2, X(t["n"]), Y(t["depth_ppm"])
                if few:
                    out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(t["depth_ppm"]-t["depth_err_ppm"]):.1f}" y2="{Y(t["depth_ppm"]+t["depth_err_ppm"]):.1f}" stroke="{FIT if odd else DOT}" stroke-width="1" opacity="0.55"/>')
                out.append(f'<rect x="{x-2.8:.1f}" y="{v-2.8:.1f}" width="5.6" height="5.6" fill="#ffffff" stroke="{FIT}" stroke-width="1.4"/>' if odd else f'<circle cx="{x:.1f}" cy="{v:.1f}" r="2.9" fill="{DOT}"/>')
        a, b = min(t["n"] for t in some), max(t["n"] for t in some)
        room = .04*(b-a) or 1
        panel(492, W-14, (a-room, b+room), (low-pad, high+pad), "Each transit alone", "number of the transit", "depth (ppm). Dots: even. Squares: odd", singles)
    return "\n".join([*out, "</svg>", ""])


# ---------------------------------------------------------------- the page
ONE = ((r"\bour answer\b", "the answer of the programs", re.I), (r"\bour (\w+)", r"the \1 of the programs", re.I), (r"\bnobody but us\b", "nobody else", re.I), (r"\bourselves\b", "themselves", re.I), (r"\bours\b", "that of the programs", re.I), (r"\bwe\b", "the programs", re.I), (r"\bus\b", "the programs", 0))


def single(text):
    """One person stands behind these pages, and the rules speak of "our" programs."""
    for a, b, flags in ONE:
        text = re.sub(a, b, text, flags=flags)
    return text


def _star_version_info(how, d):
    """Deterministic version, date, and one-line change summary from how.json / status."""
    ver = str(how.get("version") or (1 + len(d.get("changes") or []) + sum(1 for s in d["signals"] if s.get("status"))))
    day = how.get("updated") or next((c.get("at") for c in reversed(d.get("changes") or []) if c.get("at")), None) or next((s["status"].get("at") for s in d["signals"] if s.get("status") and s["status"].get("at")), None) or next((s.get("earlier_work_searched") for s in d["signals"] if s.get("earlier_work_searched")), None) or "unknown"
    what = how.get("what_changed")
    if not what:
        gone = [s for s in d["signals"] if s.get("status")]
        if gone:
            what = f"withdrew {', '.join(s['name'] for s in gone)}"
        elif d.get("changes"):
            what = single(d["changes"][-1]["why"])
        else:
            n_g = len(d["signals"])
            what = f"initial statistical validation of {n_g} {'planet' if n_g == 1 else 'planets'}"
    return ver, day, what


def _date_span(days):
    if not days or not days[0]:
        return "an unknown date"
    return f"on {days[0]}" if days[0] == days[1] else f"from {days[0]} to {days[1]}"


def _missions_plain(light_list):
    """Introduce space-telescope names cleanly on first use (explaining TESS)."""
    joined = " ".join(light_list or ())
    parts = []
    if "TESS" in joined:
        parts.append("the Transiting Exoplanet Survey Satellite (TESS)")
    if "Kepler" in joined:
        parts.append("Kepler")
    if "K2" in joined:
        parts.append("K2")
    return parts or ["public space-telescope light curves"]


def _join_list(parts):
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def _fpp_words(v):
    if v is None:
        return "not given"
    return "below 0.0001 percent" if v < 1e-6 else f"{plain.percent_digits(v)} percent"


def _fpp_cell(v):
    if v is None:
        return "not given"
    return "below 0.0001 %" if v < 1e-6 else f"{plain.percent_digits(v)} %"


def _missions_short_list(light_list):
    joined = " ".join(light_list or ())
    return [m for m in ("TESS", "Kepler", "K2") if m in joined]


def display_names(names, cat=None, who=None):
    """Format star identifiers for human pages. If both Gaia DR3 and DR4 exist in the record from their
    own releases and carry the same source ID, show the number once as 'Gaia DR3 and DR4 <id>'.
    Never fill one release from the other."""
    cat, who = cat or {}, who or {}
    dr3_cat = str(((cat.get("gaia_dr3") or {}).get("star") or {}).get("source_id") or "").strip()
    dr4_cat = str(((cat.get("gaia_dr4") or {}).get("star") or {}).get("source_id") or "").strip()
    has_cat_gaia = bool(dr3_cat or dr4_cat)
    if has_cat_gaia:
        dr3, dr4 = dr3_cat, dr4_cat
    else:
        dr3 = str(who.get("gaia_dr3_source_id") or "").strip()
        dr4 = str(who.get("gaia_dr4_source_id") or "").strip()
    out = []
    merged_done = False
    for nm in names:
        if dr3 and dr4 and dr3 == dr4 and nm in (f"Gaia DR3 {dr3}", f"Gaia DR4 {dr4}"):
            if not merged_done:
                out.append(f"Gaia DR3 and DR4 {dr3}")
                merged_done = True
            continue
        if has_cat_gaia:
            if nm.startswith("Gaia DR3 ") and not dr3:
                continue
            if nm.startswith("Gaia DR4 ") and not dr4:
                continue
        out.append(nm)
    return out


def _fmt_val_list(vals):
    """Format a list of FPP/NFPP fractions in plain percent words (range if >= 3, 'a and b' if 2)."""
    xs = [v for v in vals if v is not None]
    if not xs:
        return ""
    if len(xs) == 1:
        return _fpp_words(xs[0])
    if len(xs) == 2:
        a, b = _fpp_words(xs[0]), _fpp_words(xs[1])
        return a if a == b else f"{a} and {b}"
    lo, hi = min(xs), max(xs)
    a, b = _fpp_words(lo), _fpp_words(hi)
    return a if a == b else f"{a} to {b}"


def _switched_off_point(sigs, judged, good):
    """Write 1-2 short plain sentences strictly from verdict.json switched_off for this star."""
    return plain.switched_off_point_star(sigs, judged, good)


def _open_neighbours(judged, sigs):
    """(number, neighbours ruled out by the pixels, neighbours left open) of every signal, if any signal has one left open; else nothing."""
    rows = []
    for s in sigs:
        why = next((r.get("why") or "" for r in (judged.get(s["number"]) or {}).get("rules") or [] if r.get("rule") == "no neighbour can be the source"), "")
        if m := re.match(r"(\d+) neighbours excluded, (\d+) not, (\d+) could not", why):
            rows.append((s["number"], int(m[1]), int(m[2])+int(m[3])))
    return rows if any(x[2] for x in rows) else []


RULE_COUNT_NOTE = "I count only the rules that apply to this mission and the available data."


def _why_points(d, P, judged, how, good):
    """At most 5 plain bullet points, each one idea in 1-2 short sentences, strictly from this star's record.
    Specialist numbers (SNR, wrong-period odds, pixel probability, NFPP) live in RULES.md."""
    sigs = d["signals"]
    many = len(sigs) > 1
    out = [plain.dip_point(sigs, P, how.get("light"))]

    # Point 2: the period is settled by two programs
    exam = plain.small_exam(sigs)
    p2 = f"Two independent programs found {'each period' if many else 'the period'} from the light curves without using any target list."
    for s in sigs:
        period = (s.get("values") or {}).get("period") or {}
        if period.get("wrong_period") is not None:
            subject = f"The period of {s['name']}" if many else "The period"
            p2 += f" {subject} is settled {period['how']}, with a {period['wrong_period']:.2g} chance of being wrong."
    if exam:
        p2 += " " + plain.exam_periods(exam)
    out.append(p2)
    if giants := plain.giant_point(sigs):
        out.append(giants)

    # Point 3: the dip is on this star (only if aperture patches or pixel measurements are in the record)
    is_patched = any(P[s["number"]].get("patches") for s in sigs)
    has_pixels = any(verdict.number(P[s["number"]], "source_target") is not None or verdict.number(P[s["number"]], "offset_sigma") is not None for s in sigs)
    if is_patched:
        out.append(f"Light curves measured in apertures of several sizes show that {'each' if many else 'the'} dip comes from this star, not from a nearby star.")
    elif has_pixels and (left := _open_neighbours(judged, sigs)):    # say what the pixels leave open; the odds count those stars
        rest = "others" if sum(x[2] for x in left) > 1 else "other one"
        if many:
            out.append(f"Telescope pixel images rule out most nearby stars as the source of the dips: {_join_list([f'{x} of {x+o} for .{n}' for n, x, o in left])}. The false-positive probability counts the {rest}.")
        else:
            out.append(f"Telescope pixel images rule out {left[0][1]} of {left[0][1]+left[0][2]} nearby stars as the source of the dip. The false-positive probability counts the {rest}.")
    elif has_pixels:
        out.append(f"Telescope pixel images show that {'each' if many else 'the'} dip comes from this star, not from a nearby star.")

    # Point 4: the odds against another cause + fixed rules count from verdict.json (only what was worked out)
    fpps = [(judged.get(s["number"]) or {}).get("odds", {}).get("used") for s in sigs if isinstance((judged.get(s["number"]) or {}).get("odds"), dict) and (judged[s["number"]]["odds"]).get("used") is not None]
    fpp_span = _fmt_val_list(fpps)
    rules_lists = [(judged.get(s["number"]) or {}).get("rules") or [] for s in sigs]
    n_rules = len(rules_lists[0]) if rules_lists and all(rules_lists) else 0
    all_hold = bool(n_rules) and all(r.get("state") == verdict.YES for rl in rules_lists for r in rl)
    hold_word = "passed before withdrawal" if not good else "pass"
    rules_bit = f"All {n_rules} validation rules {hold_word} ([RULES.md](RULES.md)). {RULE_COUNT_NOTE}" if all_hold else ("Full rule results are in [RULES.md](RULES.md)." if any(rules_lists) else "")
    if fpp_span and rules_bit:
        out.append(f"TRICERATOPS (a statistical validation program) estimates a false-positive probability of {fpp_span}. {rules_bit}")
    elif fpp_span:
        out.append(f"TRICERATOPS (a statistical validation program) estimates a false-positive probability of {fpp_span}.")
    elif rules_bit:
        out.append(rules_bit)

    # Point 5: what would fall without a piece of evidence (ONLY from verdict.json switched_off)
    sw_pt = _switched_off_point(sigs, judged, good)
    if sw_pt:
        out.append(sw_pt)
    return out


def giant_size(name, planet):
    """Why the size of a giant is not enough, and whose limit its mass is held against."""
    e = bib()["Christiansen2025"]
    return (f"{name} has {verdict.number(planet, 'planet_radius'):.2f} Earth radii. From {verdict.RADIUS:.0f} Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. "
            f"So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to {verdict.MOST:.0f} Jupiter masses ([Christiansen et al. {e['year']}](https://doi.org/{e['doi']})).")


def velocity_sentence(record, star):
    """What the page says where Gaia's summary finds that the star's velocity varies, or nothing. No page may leave it out: without the single speeds this stops."""
    if not verdict.scatters(record):
        return ""
    why = next(c["why"] for c in verdict.with_alone(record, star)["checks"] if verdict.HINT in (c.get("why") or ""))
    need(verdict.UNREAD not in why, f"{Path(record).name}: Gaia's summary says that the velocity of the star varies, and its single speeds are not in the record ({verdict.speeds.FILE})")
    says = re.sub(r"^.*?of Katz et al\. 2023\)\. ", "", why).replace("+/-", "±").replace(" -", " −").replace("(-", "(−")
    after = "So the star may have a companion, and the odds have to hold with a companion taken for certain (see \"the star shows no sign of a companion\" in [RULES.md](RULES.md))." if why.startswith(verdict.ITSELF) else "So I do not take it for a sign of a companion."
    if why.startswith(verdict.ITSELF):
        after += _both_cases(record)
    return f"Gaia's summary says that the star's velocity varies (the test of Katz et al. 2023). {says}. {after}"


def _both_cases(record):
    """The two chances behind a star whose velocity alone varies, for each signal, in the words of its page: with a companion for certain, and both cases weighted. The weighting has no published model, so the page says whose step it is."""
    out = ""
    for number_, v in sorted((read(Path(record)/"verdict.json").get("signals") or {}).items()):
        for rule in v.get("rules") or ():
            told = re.search(r"With a companion taken for certain, .*? the chance of another cause is ([\d.e-]+), and both cases together give ([\d.e-]+)", rule.get("why") or "")
            if told:
                out += f" For signal .{number_} the chance of another cause is then {told[1]}. With both cases, each weighted by its chance, it is {told[2].rstrip('.')}, and the limit is {verdict.FPP:g}. This weighting is my own step."
    return out


NUMBER = r"[\d.]+(?:e-?\d+)?"


def weighed(record, certain=False):
    """{signal: the chance of another cause with the case of a companion weighed in}, where the star may have one. This is the number that the rules hold against the limit, and it is larger than the one of the tables. certain: only the signals of a star that is taken to have a companion for certain."""
    out = {}
    for number_, v in (read(Path(record)/"verdict.json").get("signals") or {}).items():
        for rule in v.get("rules") or ():
            told = re.search(rf"With a companion taken for certain, .*? the chance of another cause is ({NUMBER})(?:, and both cases together give ({NUMBER}))?", rule.get("why") or "")
            if told and not (certain and told[2]):
                out[number_] = float((told[2] or told[1]).rstrip("."))
    return out


def held(record):
    """{signal: {fpp, nfpp}}: the numbers that the rules held against the two limits, as the verdict file tells them. The tables show them beside the odds of the star as it is catalogued: FPP is larger where a companion is weighed in, NFPP where the light of a neighbour is counted right.
    The file tells NFPP to two digits. The whole number comes from the odds of the record, and the two have to agree."""
    record, out = Path(record), {}
    pairs = weighed(record)
    for number_, v in (read(record/"verdict.json").get("signals") or {}).items():
        said = lambda rule: next((float(m[0].rstrip(".")) for r in v.get("rules") or () if r["rule"].startswith(rule) and (m := re.match(NUMBER, r.get("why") or ""))), None)
        same = lambda x, told, what: need(x is not None and f"{x:.2g}" == f"{told:.2g}", f"{record.parent.name}: signal {number_} shows {what} {x}, and the verdict held {told:g} against the limit")
        fpp, nfpp, odds = said("the chance of another cause is below"), said("the part of known neighbours is below"), read(record/f"fpp_{number_}.json")
        if fpp is not None:
            same((v.get("odds") or {}).get("used"), fpp, "FPP")
            fpp = v["odds"]["used"]
        if nfpp is not None:
            most = max((x for x in (verdict.number(odds, "nfpp"), verdict.number(odds, "nfpp_plain")) if x is not None), default=None)
            same(most, nfpp, "NFPP")
            nfpp = most
        if number_ in pairs:    # the sentence on the companion tells only its FPP. Its NFPP is worked out as the rule did, and the FPP proves that it is the same step
            double, share = verdict.surely_double(odds), verdict.only_scatter(verdict.with_alone(record, read(record/"star.json")))
            both = [double[k] if share is None else share*double[k]+(1-share)*(verdict.number(odds, name) or 0.) for k, name in enumerate(("fpp", "nfpp"))]
            same(both[0], pairs[number_], "FPP with a companion")
            fpp, nfpp = max(fpp or 0., pairs[number_]), max(nfpp or 0., both[1])
        out[number_] = dict(fpp=fpp, nfpp=nfpp)
    return out


def deciding(folder, rows):
    """{planet: that number}, for the rows of a table of planets."""
    found = {r["planet"]: weighed(Path(folder)/r["folder"]/"record").get(r["planet"][-2:]) for r in rows}
    return {k: v for k, v in found.items() if v is not None}


def deciding_sentence(folder, rows, spelled=False):
    """What a text about many planets says of them. The tables give the odds of the star as it is catalogued. spelled: for a text that has not named FPP before."""
    some, fpp = deciding(folder, rows), "the false-positive probability (FPP)" if spelled else "FPP"
    sure = {r["planet"] for r in rows if r["planet"] in some and r["planet"][-2:] in weighed(Path(folder)/r["folder"]/"record", certain=True)}
    return " ".join(f"For {k}, whose star {'shows a sign of' if k in sure else 'may have'} a companion, {fpp} with {'a companion taken for certain' if k in sure else 'that case weighed in'} is {plain.percent_digits(v)} percent, and this number is held against the limit." for k, v in some.items())


def expected_false(folder, rows):
    """How many of these planets are false by their own odds, each counted with the number that decided."""
    some = deciding(folder, rows)
    return sum(some.get(r["planet"], r["fpp"] or 0.) for r in rows)


OTHER_SIGNALS = Path(__file__).resolve().parents[2]/"data/batch/other_signals.json"


def write_other_signals(record, rec, numbers, listed=OTHER_SIGNALS):
    """A signal of this star that is measured in the record and not validated here, with what others say of it, for the public folder."""
    tic, mine = str(read(rec/"identity.json").get("tic")), {str(s["number"]): s for s in read(Path(record)/"signals.json").get("signals") or []}
    out = [dict(x, period=mine[x["number"]]["period"]) for x in read(listed).get("signals") or [] if str(x["tic"]) == tic and x["number"] in mine and x["number"] not in numbers]
    if out:
        dump(rec/"other_signals.json", dict(what_this_is="Signals of this star that are not validated here, and what others say of them.", signals=out))


def period_passage(record, name, n, evidence):
    """Where a list has this signal at twice my period: the dips between theirs, each measured alone. Nothing without such a list.
    It stops where these dips do not carry my period, because then theirs may be right."""
    hit = next((h for h in first_evidence.listers(evidence)+first_evidence.further(evidence) if h.get("multiple")), None) if evidence else None
    if not hit:
        return ""
    who, planet = first_evidence.named(hit), read(Path(record)/f"planet_{n}.json")
    signal = next(s for s in read(Path(record)/"signals.json")["signals"] if str(s["number"]).zfill(2) == n)
    epoch = next((x["epoch"]["value"] for x in signal.get("listings") or [] if (x.get("epoch") or {}).get("value")
                  and first_lister.dates.same_period((x.get("period") or {}).get("value"), hit["period"])), None)
    period, mine = verdict.number(planet, "period"), verdict.number(planet, "epoch")
    need(hit["multiple"] == 2 and epoch, f"{name}: {who} has another period, {hit['period']} days, and no day of a transit at twice mine. So the page cannot say why mine is right")
    theirs = round((epoch-mine)/period)
    need(abs(epoch-mine-theirs*period) < period/4, f"{name}: the transit of {who} at {epoch} is none of mine")
    between = [t for t in planet["transits"] if (t["n"]-theirs) % 2]
    weak = [t for t in between if t["state"] != "kept" or t["depth_ppm"] < 3*t["depth_err_ppm"]]
    need(between and not weak, f"{name}: {who} has twice this period, and {len(weak)} of {len(between)} transits between theirs are not seen alone at 3 sigma or were not watched")
    sigma = []
    for rule in ("odd and even transits are equally deep", "the times of odd and even transits fit one period"):
        r = next((r for r in read(Path(record)/"verdict.json")["signals"][n]["rules"] if r["rule"] == rule), {})
        told = re.search(r"([\d.]+) sigma", r.get("why") or "")
        need(r.get("state") == verdict.YES and told, f"{name}: {who} has twice this period, and it is not known that {rule}")
        sigma.append(told[1])
    shown = sorted(between, key=lambda t: t["depth_ppm"]/t["depth_err_ppm"])[:4]
    dips = [f"BJD {t['time_bjd']:.2f} ({t['depth_ppm']:.0f} ± {t['depth_err_ppm']:.0f} ppm)" for t in sorted(shown, key=lambda t: t["time_bjd"])]
    lead = "the weakest of them" if len(between) > len(shown) else "measured alone"
    return (f"{who} {'give' if 'et al' in who else 'gives'} {name} twice my period: {float(hit['period']):.4f} days, with a transit at barycentric Julian date (BJD) {epoch:.2f}. "
            f"Halfway between {'their' if 'et al' in who else 'these'} transits I see {len(between)} more {'dip' if len(between) == 1 else 'dips'}, {lead}, with the depth in parts per million (ppm): {', '.join(dips)}. "
            f"Odd and even transits are equally deep ({sigma[0]} sigma apart) and fit one period ({sigma[1]} sigma). So I take {period:.5f} days.")


def other_signals(record, who):
    """The lines about them: who took the candidate back and why, and why the validated planets are on this star all the same, with the numbers of the pixels."""
    out = []
    for x in read(Path(record)/"other_signals.json").get("signals") or []:
        own, far = [], None
        for p in sorted(Path(record).glob("planet_[0-9][0-9].json")):
            d = read(p)
            near = next((n for n in d.get("neighbours") or [] if str(n["who"]) == str(x["other_gaia"])), None)
            need(near and near["verdict"] == "EXCLUDED" and near.get("needs"), f"{who}: {x['other_star']} is not excluded for .{p.stem[-2:]}, so the withdrawal by {x['by']} has no answer")
            off, far = d["values"]["offset"], near["arcsec"]
            own.append(f"The light of .{p.stem[-2:]} is lost {off['value']:.1f} ± {off['err_plus']:.1f} arcseconds from {who}, and {x['other_star']} would need {near['needs']:.0f} times its light in my aperture for this dip.")
        out.append(f"{who} shows one more signal, at {x['period']:.4f} days. I do not validate it here. {x['by']} withdrew a candidate at this period on {x['when']} ([{x['work']}]({x['url']})): a pixel test there puts the dip most likely on the faint star {x['other_star']}. That star is {far:.0f} arcseconds away. It cannot make the dips of the validated planets. "+" ".join(own))
    return out


def known_planets(record):
    kp_doc = answer.read(record/"known_planets.json").require().value
    kp_list = kp_doc.get("planets")
    need(isinstance(kp_list, list), "invalid known_planets.json")
    if not kp_list:
        proof = kp_doc.get("absence") or {}
        need(proof.get("state") == "NOTHING", "missing known_planets.json proof")
        answer.NOTHING(proof.get("value"))
    return kp_list


def wide_pair_note(pair):
    return (f"El-Badry et al. ({pair['year']}) list a possible companion "
            f"{pair['arcsec']:g} arcseconds away. Gaia sees two separate stars. "
            "This pair alone cannot tell me whether another star is hidden.")


SEARCH_NOTE = "I count separate searches within one archive here."


def doubted_by_lists(hits, periods):
    """The signals that a saved list calls doubtful. A row names its signal by number or by period, and a row that names none belongs to the only signal of its star."""
    out = set()
    for h in hits:
        if h.get("signal") != "this" or not (h.get("against") or h.get("source") == "auto_fpp" and "failed" in (h.get("says") or "")):
            continue
        if h.get("planets"):
            out.update(h["planets"])
        elif h.get("period"):
            out.update(n for n, p in periods.items() if p and verdict.same_period(float(h["period"]), p))
        elif len(periods) == 1:
            out.update(periods)
    return out


def page(repo):
    """README.md of one star: concise plain-language page, from the files of the folder alone."""
    repo = Path(repo)
    record = repo/"record"
    d, who, how, judged = summary(repo), read(record/"identity.json"), read(record/"how.json"), read(record/"verdict.json")["signals"]
    cat = read(record/"catalogues.json")
    names, star = d["names"], read(record/"star.json")
    shown_names = display_names(names, cat, who)
    stem = title_of(who)
    good = [s for s in d["signals"] if not s.get("status")]
    gone = [s for s in d["signals"] if s.get("status")]
    P = {s["number"]: read(record/f"planet_{s['number']}.json") for s in d["signals"]}
    num = lambda v, form: "not given" if v is None else f"{v:{form}}"
    dist = verdict.number(star, "star_distance")
    ver, day, what_changed = _star_version_info(how, d)
    ai = how.get("ai") or {}
    ai_full = ai.get("full") or f"{plain.DEFAULT_AI_SYSTEMS} {plain.DEFAULT_AI_DECIDED}"
    v_ = d["programs"]["folder"]

    # First line: heading (always carries WITHDRAWN when any planet is withdrawn)
    head_title = d["title"]
    if gone and "WITHDRAWN" not in head_title.upper():
        head_title = f"WITHDRAWN ({', '.join(s['name'] for s in gone)}): {head_title}"
    out = [f"# {head_title}", ""]
    for s in gone:
        out += [f"> **{s['name']} was {s['status']['what']} on {s['status']['at']}.** {single(s['status']['why']).rstrip('.')}. The earlier record stays below and nothing was deleted.", ""]
    for c in d["changes"]:
        out += [f"> Updated on {c['at']}: {single(c['why']).rstrip('.')}.", ""]

    # First screen: one sentence (with distance and BOTH TOI and TIC names), small table, picture, who found it
    # Introduce even a mission whose maker was missing from the file list.
    light = list(how.get("light") or ())
    for planet in P.values():
        light.extend(plain.dip_counts(planet) or {})
    missions_parts = _missions_plain(light)
    missions_with_gaia = _join_list([*missions_parts, "Gaia"])
    missions_only = _join_list(missions_parts)
    dist_mid = f", {dist:.0f} parsecs away," if dist is not None else ""
    dist_end = f", {dist:.0f} parsecs away" if dist is not None else ""
    alt_ids = [
        *(f"KIC {x}" for x in (who.get("kic") or [])[:1] if x and f"KIC {x}" != names[0]),
        *(f"EPIC {x}" for x in (who.get("epic") or [])[:1] if x and f"EPIC {x}" != names[0]),
        *([f"TIC {who['tic']}"] if who.get("tic") and f"TIC {who['tic']}" != names[0] else []),
    ]
    id_paren = f" ({', '.join(alt_ids)})" if alt_ids else ""
    star_both = f"{names[0]}{id_paren}"
    po_good = [s for s in good if s.get("previous_publication")]
    if good and not gone:
        if po_good and len(po_good) == len(good):
            if len(good) == 1:
                g = good[0]
                po0 = g["previous_publication"]
                disp0 = display_planet(g["name"], po0)
                out += [
                    f"I first published {disp0} on {po0['first_published']} ([{po0['doi']}]({po0['url']}), December 2026). Here I measure it again with one program; it is not a new discovery. {g['name']} is a statistically validated planet around {star_both}{dist_end}, tested with public data from {missions_with_gaia}.",
                    "",
                ]
            else:
                out += [
                    f"I first published these {len(good)} planets around {star_both}{dist_end} one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. {star_both}{dist_mid} has {len(good)} statistically validated planets, tested with public data from {missions_with_gaia}.",
                    "",
                ]
        elif po_good:
            po_names = _join_list([display_planet(s["name"], s["previous_publication"]) for s in po_good])
            po_note = f" I first published {po_names} in December 2026 (DOI below) and measure {'it' if len(po_good) == 1 else 'them'} again here with one program; nothing here is a new discovery."
            if len(good) == 1:
                g = good[0]
                out += [f"{g['name']} is a statistically validated planet around {star_both}{dist_end}, tested with public data from {missions_with_gaia}.{po_note}", ""]
            else:
                out += [f"{star_both}{dist_mid} has {len(good)} statistically validated planets, tested with public data from {missions_with_gaia}.{po_note}", ""]
        elif len(good) == 1:
            g = good[0]
            out += [f"{g['name']} is a statistically validated planet around {star_both}{dist_end}, tested with public data from {missions_with_gaia}.", ""]
        else:
            out += [f"{star_both}{dist_mid} has {len(good)} statistically validated planets, tested with public data from {missions_with_gaia}.", ""]
    elif good and gone:
        out += [f"{star_both}{dist_mid} has {len(good)} statistically validated {'planet' if len(good) == 1 else 'planets'} and {len(gone)} withdrawn {'signal' if len(gone) == 1 else 'signals'} from {missions_only}.", ""]
    else:
        out += [f"I have withdrawn the earlier statistical validation for {star_both}{dist_mid} from {missions_only}; this page keeps the record.", ""]

    t3_map = {s["number"]: plain.three_odds(repo, s["number"], sv=judged[s["number"]]) for s in d["signals"]}
    any_factor = any(plain.has_multi_factor(t3_map[s["number"]]) for s in d["signals"])
    if any_factor:
        out += ["| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | With the factor for several planets | Status |", "|---|---|---|---|---|---|---|---|"]
    else:
        out += ["| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |", "|---|---|---|---|---|---|---|"]
    for s in d["signals"]:
        n = s["number"]
        per = num(verdict.number(P[n], "period"), ".5f")
        rad = num(verdict.number(P[n], "planet_radius"), ".2f")
        t3 = t3_map[n]
        st_s = s["status"]["what"] if s.get("status") else s["verdict"].lower()
        if any_factor:
            wf_s = plain.fmt_odds_cell(t3["with_factor"]) if plain.has_multi_factor(t3) else "same"
            out.append(f"| {s['name']} | {per} | {rad} | {plain.fmt_odds_cell(t3['public'])} | {plain.fmt_odds_cell(t3['gaia'])} | {plain.fmt_odds_cell(t3['full'])} | {wf_s} | {st_s} |")
        else:
            out.append(f"| {s['name']} | {per} | {rad} | {plain.fmt_odds_cell(t3['public'])} | {plain.fmt_odds_cell(t3['gaia'])} | {plain.fmt_odds_cell(t3['full'])} | {st_s} |")
    out.append("")

    giants = [s for s in good if (verdict.number(P[s["number"]], "planet_radius") or 0) >= verdict.RADIUS]
    if giants:
        out += [plain.GIANT_TERMS, ""]
        for s in giants:
            out += [giant_size(s["name"], P[s["number"]]), "", plain.giant_row(repo, s["name"]), ""]

    prev_lines = []
    for s in d["signals"]:
        po = s.get("previous_publication")
        if not po:
            continue
        n = s["number"]
        new_p = num(verdict.number(P[n], "period"), ".5f")
        new_r = num(verdict.number(P[n], "planet_radius"), ".2f")
        old_p = num(po.get("old_period_d"), ".5f")
        old_r = num(po.get("old_radius_rearth"), ".2f")
        prev_lines.append(
            f"- {s['name']}: first published on {po['first_published']}, [{po['doi']}]({po['url']}); measured again with the current program. Period {old_p} days then, {new_p} days now; radius {old_r} Earth radii then, {new_r} Earth radii now."
        )
    if prev_lines:
        out += prev_lines + [""]

    for s in d["signals"]:
        n = s["number"]
        out += [f"![Folded light and single transits of {s['name']}, period {num((s['values'].get('period') or {}).get('value'), '.5f')} days]({file_of(who, n)}_transit.svg)", ""]

    out += ["## Who found it", ""]
    explained = {"TESS"} if any("TESS" in m for m in missions_parts) else set()
    fl_proof_doc = read(record/"first_lister.json")
    for s in d["signals"]:
        evidence = how["signals"][s["number"]].get("first_evidence")
        if evidence is not None:
            out.append(first_evidence.page_sentence(s["name"], evidence, explained))
            if passage := period_passage(record, s["name"], s["number"], evidence):
                out.append("  "+passage)
            continue
        x = s["listed_first"]
        lf_state = x.get("state")
        need(lf_state != first_lister.UNKNOWN, f"{s['name']}: first lister is UNKNOWN ({x.get('question') or x.get('reason') or 'unresolved'})")
        who_listed = plain.clean_listed_by(x.get("who"))
        if "ExoFOP" in who_listed and "ExoFOP" not in explained:
            who_listed = who_listed.replace("ExoFOP", "the Exoplanet Follow-up Observing Program (ExoFOP)", 1)
            explained.add("ExoFOP")
        if re.search(r"\bTESS\b", who_listed) and "TESS" not in explained:
            who_listed = re.sub(r"\bTESS\b", "the Transiting Exoplanet Survey Satellite (TESS)", who_listed, count=1)
            explained.add("TESS")
        when = f" on {x['when']}" if x.get("when") and str(x["when"]) not in who_listed else ""
        if who_listed:
            out.append(f"- {first_evidence.first_claim(s['name'], who_listed+when)}.")
        else:
            sig_fl = (fl_proof_doc.get("signals") or {}).get(s["number"]) or {}
            ok_proof, why_proof = first_lister.valid_nobody_proof(sig_fl.get("proof"), required_lists=None if sig_fl.get("proof") else ())
            need(lf_state == first_lister.NOBODY and sig_fl.get("state") == first_lister.NOBODY and ok_proof,
                 f"{s['name']}: cannot write 'was not in any public candidate list I searched' without state=NOBODY and valid record/first_lister.json proof ({why_proof})")
            out.append(f"- {s['name']} was not in any public candidate list I searched.")
    kp_list = known_planets(record)
    if kp_list:
        kp_items = [
            f"{p['pl_name']}, {float(p['pl_orbper']):.2f} days ({p['disc_refname']})"
            if p.get("pl_orbper") is not None else f"{p['pl_name']} ({p['disc_refname']})"
            for p in kp_list
        ]
        if len(kp_items) == 1:
            out += ["", f"Another planet of this star is already known: {kp_items[0]}."]
        elif len(kp_items) == 2:
            out += ["", f"Other planets of this star are already known: {'; '.join(kp_items)}."]
        else:
            out += ["", "Other planets of this star are already known:", "", *(f"- {x}." for x in kp_items)]
    ddoc_r = read(record/"doubts.json")
    prior_new = read(record/"prior.json")
    prior_old = read(record/"prior_old.json")
    has_prior_new = bool(prior_new.get("sources"))
    has_prior_old = verdict.is_prior_old(prior_old)
    if has_prior_old and not has_prior_new:
        orecs = prior_old.get("old_records") or []
        if len(orecs) == 1:
            r0 = orecs[0]
            sd0 = r0.get("search_date") or prior_old.get("search_date")
            fp0 = r0.get("first_published") or sd0
            po_sent = f"Earlier work was searched on {sd0}, before the first publication on {fp0} ([{r0['doi']}]({r0['url']}))."
        elif orecs:
            parts_po = [f"{r.get('search_date') or prior_old.get('search_date')} before {r.get('first_published')} ([{r['doi']}]({r['url']}))" for r in orecs]
            po_sent = f"Earlier work was searched on {_join_list(parts_po)}."
        else:
            po_sent = f"Earlier work was searched on {prior_old.get('search_date') or 'an unknown day'}, before the first publication."
        out += ["", po_sent, ""]
    else:
        search_day = (prior_new.get("made_utc") or "")[:10] or next((s.get("earlier_work_searched") for s in d["signals"] if s.get("earlier_work_searched")), "an unknown day")
        _, _, _, opt_sent = verdict.silent_optional(prior_new, iso_dates=True)
        ecr = ddoc_r.get("earlier_claims_read") or {}
        ecr_sent = ""
        if ecr.get("works_read"):
            nw = int(ecr["works_read"])
            notable = ecr.get("notable") or []
            if notable:
                n_lbls = ", ".join(f"[{x['label']}]({x['url']})" if x.get("url", "").startswith(("http://", "https://")) else x["label"] for x in notable[:2])
                ecr_sent = f" AI readers also checked {nw} earlier {'work' if nw == 1 else 'works'} for this signal, notably {n_lbls}, and found no prior validation."
            else:
                ecr_sent = f" AI readers also checked {nw} earlier {'work' if nw == 1 else 'works'} for this signal and found no prior validation."
        extra_po = ""
        if has_prior_old:
            orecs = prior_old.get("old_records") or []
            if len(orecs) == 1:
                r0 = orecs[0]
                sd0 = r0.get("search_date") or prior_old.get("search_date")
                fp0 = r0.get("first_published") or sd0
                extra_po = f" Earlier work was searched on {sd0}, before the first publication on {fp0} ([{r0['doi']}]({r0['url']}))."
            elif orecs:
                parts_po = [f"{r.get('search_date') or prior_old.get('search_date')} before {r.get('first_published')} ([{r['doi']}]({r['url']}))" for r in orecs]
                extra_po = f" Earlier work was searched on {_join_list(parts_po)}."
        out += ["", f"A search of {how['searched']} public lists and archives on {search_day} found no earlier validation. {SEARCH_NOTE} Full results are in [record/prior.json](record/prior.json)." + (f" {opt_sent}" if opt_sent else "") + ecr_sent + extra_po, ""]

    # Why it passes as a planet (bulleted list of at most 5 points, from this star's own record)
    why_head = "## Why it was previously validated" if not good else ("## Why it passes as a planet" if len(good) == 1 else "## Why these pass as planets")
    why_pts = _why_points(d, P, judged, how, good)
    # Optional prior-FPP comparison from record/doubts.json (e.g. Dutta & Chaturvedi 2026 on fewer sectors)
    other_fpps = (ddoc_r or {}).get("other_fpp") or []
    edition = source_sentences.seal(record)
    if other_fpps:
        if not edition or not edition["why_sha256"]:
            raise ValueError("prior FPP prose needs saved finding sources")
        why_pts.extend(row["sentence"] for row in other_fpps if row.get("sentence"))
    # Settled one-sentence explanation for waves beside the dip from record/waves_explained[_NN].json
    for s in d["signals"]:
        we = verdict._waves_explanation(verdict.explained_waves(record, s["number"]), s["number"])
        if we:
            line = (we.get("sentence") or we["reason"]).strip().rstrip(".") + "."
            if len(d["signals"]) > 1:
                line = f"For .{s['number']}: {line[:1].lower() + line[1:]}"
            why_pts.append(line)
    for number_, v in sorted(weighed(record).items()):
        if any(s["number"] == number_ for s in good):
            why_pts.append(f"{'For .'+number_+' the' if len(good) > 1 else 'The'} star may have a companion. With that case weighed in, the false-positive probability is {plain.percent_digits(v)} percent. This number is held against the limit of 1.5 percent.")
    out += [why_head, "", *(f"- {pt}" for pt in why_pts), ""]

    images = image_rights.page_section(record)
    if images:
        out.append(images)
        if "ExoFOP" not in explained:
            out += ["Candidate lists are available from the Exoplanet Follow-up Observing Program (ExoFOP).", ""]

    # What is not established
    exofop_line = "- I used no observer uploads from ExoFOP (such as high-resolution images or spectra)." if "ExoFOP" in explained else "- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra."
    caveat_line = caveat(len(good) > 1) if good else "I did not measure a mass. The earlier validation rested on statistics, not dynamical confirmation."
    out += ["## What is not established", "",
            f"- {caveat_line}",
            "- This work has not been reviewed by referees for a journal.",
            *([] if images else [exofop_line]),
            "- An unseen companion star could still change the planet radius or refute the validation.",
            *(f"- {x}" for x in [velocity_sentence(record, star), *other_signals(record, who["name"])] if x)]
    for s in good:
        t3_s = t3_map[s["number"]]
        if t3_s["full"] is not None and t3_s["full"] < 0.015 and (kind := plain.public_kind(repo, s["number"])) not in (None, "public"):
            says = plain.gaia_needed_sentence_star(repo, s["number"])
            out.append(f"- {says if len(good) == 1 else 'For .' + s['number'] + ': ' + says[:1].lower() + says[1:]}")
    orb_star = plain.orbits_only_star(repo, good)
    if orb_star:
        out.append(f"- {plain.orbits_sentence_star(orb_star)}")
    unpub_star = [p for p in plain.unpublished_method_star(repo, good) if p not in orb_star]
    if unpub_star:
        out.append(f"- The validation of {_join_list(unpub_star)} relies on an unpublished extension of TRICERATOPS.")
    for s in good:
        for em in plain.exominer_low_scores(repo, s["number"], period=verdict.number(P[s["number"]], "period")):
            out.append(f"- {plain.exominer_sentence(s['name'], em['score'])}")
    if any(not (s.get("exam") or {}).get("name") for s in d["signals"]):
        out.append("- No blind test with planted planets covers this kind of light curve yet.")
    flagged = {n for n, j in judged.items() for rule in j["rules"]
               if rule["rule"].startswith("nobody has") and "without settling" in str(rule.get("why"))}
    if flagged:
        saved = doubted_by_lists(prior_new.get("hits", []), {s["number"]: verdict.number(P[s["number"]], "period") for s in d["signals"] if s["number"] in P})
        if not ddoc_r.get("doubts") and not flagged <= saved:
            raise ValueError("catalogue doubt needs its saved source")
        out.append("- One external automated catalogue flagged a signal here as doubtful without settling it.")
    if pair := how.get("wide_pair"):
        out.append("- " + wide_pair_note(pair))
    for lc_sent in plain.listed_companion_sentences(repo, good):
        out.append(f"- {lc_sent}")
    sigs_doc = read(record/"signals.json") or {}
    has_kepler_noise = any(
        r.get("rule") == "the dip is not instrumental noise"
        for j in judged.values()
        for r in (j.get("rules") or [])
    )
    for s in good:
        if any(r.get("rule") == "the dip is not instrumental noise" for r in (judged.get(s["number"]) or {}).get("rules") or []):
            dr25 = kepler_noise.dr25_row(sigs_doc, s["number"], period=verdict.number(P[s["number"]], "period"))
            fam = verdict.family(record, s["number"])
            mult = (1 + len(fam["signals"])) if (fam and fam.get("factor") and fam.get("signals")) else 1
            kn = kepler_noise.assess(dr25, period=verdict.number(P[s["number"]], "period"), multiplicity=mult)
            if kn.get("prob_p95") is not None and kn["prob_p95"] >= kepler_noise.LIMIT:
                out.append(
                    f"- I checked {s['name']} against Kepler instrumental noise using Burke et al. (2019). "
                    f"With their wider signal-strength scatter test, the 95th-percentile noise chance rises to {plain.fmt_pct_words(kn['prob_p95'])}, above my 1 percent limit."
                )
    if has_kepler_noise:
        non_gk = kepler_noise.outside_gk_dwarf(star)
        if non_gk:
            if (non_gk["hot"] or non_gk["cool"]) and non_gk["low_logg"]:
                why_star = f"This star lies outside that range ({non_gk['teff']:.0f} kelvin, log g {non_gk['logg']:.2f}), so that sample does not cover it directly."
            elif non_gk["hot"]:
                why_star = f"This star is hotter ({non_gk['teff']:.0f} kelvin), so that sample does not cover it directly."
            elif non_gk["cool"]:
                why_star = f"This star is cooler ({non_gk['teff']:.0f} kelvin), so that sample does not cover it directly."
            else:
                why_star = f"This star has lower surface gravity (log g {non_gk['logg']:.2f}), so that sample does not cover it directly."
            out.append(
                "- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars "
                f"(3900 to 6000 kelvin, log g above 3.8). {why_star}"
            )
    out.append("")

    # Doubts raised by other works and refereed odds (omitted when none)
    numbers = [s["number"] for s in d["signals"]]
    if edition:
        out += source_sentences.historical_section(record, edition, ddoc_r, numbers)
    else:
        if ddoc_r.get("doubts") or (record/source_sentences.FILE).exists():
            source_sentences.replay(ddoc_r.get("doubts", []), read(record/source_sentences.FILE))
        out += _doubts.record_section(record, ddoc_r, numbers)

    # Use of AI
    out += ["## Use of AI", "", ai_full, "",
            f"The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/{v_}/src/astronomy/basis.json).", ""]

    # Check it (all file names linked)
    alt_names = [n for n in shown_names[:5]]
    alt_spell = [x for n in names[:4] for x in spellings(n)[1:] if x not in names][:6]
    data_links = ", ".join(
        "".join(f"{x} (the numbers of the picture), " for x in folded_light_link(repo, who, s["number"]))+
        f"[{file_of(who, s['number'])}_folded-light.csv]({file_of(who, s['number'])}_folded-light.csv), "
        f"[{file_of(who, s['number'])}_transits.csv]({file_of(who, s['number'])}_transits.csv)"
        for s in d["signals"]
    )
    pub_data = _join_list([*_missions_short_list(light), "Gaia"])
    out += ["## Check it", "",
            f"- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [{stem}.json]({stem}.json).",
            f"- Public light-curve file list: [{stem}_light-curve-files.csv]({stem}_light-curve-files.csv).",
            f"- Folded light and transit tables: {data_links}.",
            f"- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/{v_}/src/astronomy/again.py) (`python3 ../../programs/{v_}/src/astronomy/again.py .`).",
            f"- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/{v_}/src/astronomy/twice.py --odds .` (or [twice](../../programs/{v_}/tools/twice)).",
            f"- Star identifiers: {', '.join(alt_names)}.",
            *([f"- Alternate spellings: {', '.join(alt_spell)}."] if alt_spell else []),
            "",
            f"Author: {how['author']}. Licence: {how['licence']} (results); MIT (programs in `../../programs/`). Public data from {pub_data} (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.",
            "",
            plain.ASKULLY_CREDIT,
            "",
            plain.living_line(ver, day, what_changed), ""]
    return "\n".join(out)


def rules_page(repo):
    """RULES.md beside README.md: complete table of all rules, full measurements, star properties, switched-off tests, and test results."""
    repo = Path(repo)
    record = repo/"record"
    d, who, how, judged = summary(repo), read(record/"identity.json"), read(record/"how.json"), read(record/"verdict.json")["signals"]
    cat = read(record/"catalogues.json")
    names, star, cell = d["names"], read(record/"star.json"), lambda x: " ".join(str(x).replace("|", "/").split())
    shown_names = display_names(names, cat, who)
    pm, stem = volume.pm, title_of(who)
    many = len(d["signals"]) > 1
    good = [s for s in d["signals"] if not s.get("status")]
    P = {s["number"]: read(record/f"planet_{s['number']}.json") for s in d["signals"]}
    line = lambda name, get: f"| {name} | "+" | ".join(get(s["number"], s) for s in d["signals"])+" |"
    num = lambda v, form: "not given" if v is None else f"{v:{form}}"
    fpp = _fpp_cell
    ver, day, what_changed = _star_version_info(how, d)
    v_ = d["programs"]["folder"]
    t3_r = {s["number"]: plain.three_odds(repo, s["number"], sv=judged[s["number"]]) for s in d["signals"]}
    any_factor_r = any(plain.has_multi_factor(t3_r[s["number"]]) for s in d["signals"])
    out = [f"# Rules and full measurements: {names[0]}", "", f"Back to summary: [README.md](README.md). {caveat(len(good) > 1)}", "",
           "## Full measurements", "", "| | "+" | ".join(s["name"] for s in d["signals"])+" |", "|---|"+"---|"*len(d["signals"]),
           line("Period (days)", lambda n, s: pm(P[n], "period", ".6f")),
           line("Middle of a transit (BJD, TDB)", lambda n, s: pm(P[n], "epoch", ".4f")),
           line("Length of the transit (hours)", lambda n, s: pm(P[n], "duration", ".2f")),
           line("Depth (parts per million)", lambda n, s: pm(P[n], "depth", ".0f")),
           line("Radius (Earth radii)", lambda n, s: pm(P[n], "planet_radius", ".2f")),
           line("Size of the orbit (AU)", lambda n, s: pm(P[n], "orbit_au", ".4f")),
           line("Equilibrium temperature, no reflection (K)", lambda n, s: pm(P[n], "temperature", ".0f")),
           line("Transits measured", lambda n, s: num(verdict.number(P[n], "transits_used"), ".0f")),
           line("Public TRICERATOPS alone (FPP)", lambda n, s: "not computed" if t3_r[n]["public"] is None else f"FPP {plain.fmt_odds_cell(t3_r[n]['public'])}, NFPP {fpp(s['public_triceratops'].get('nfpp') if s.get('public_triceratops') else None)}"+(f"; without {x['excluded']} pixel-excluded neighbours FPP {fpp(x['fpp'])}, NFPP {fpp(x['nfpp'])}" if (x := (s.get('public_triceratops') or {}).get("without_excluded_neighbours") or {}).get("excluded") else "")),
           line("With Gaia published limits (FPP)", lambda n, s: plain.fmt_odds_cell(t3_r[n]["gaia"])),
           line("With all additions (FPP)", lambda n, s: plain.fmt_odds_cell(t3_r[n]["full"])),
           *([line("With the factor for several planets (FPP)", lambda n, s: plain.fmt_odds_cell(t3_r[n]["with_factor"]) if plain.has_multi_factor(t3_r[n]) else "same")] if any_factor_r else []),
           line("Part of known neighbours in it (NFPP)", lambda n, s: fpp(s["odds"]["nfpp"])),
           line("The rules say", lambda n, s: s["verdict"].lower()+(f", {s['status']['what']}" if s.get("status") else "")), ""]
    v = lambda k, f: pm(star, k, f)
    out += ["## The star", "",
            f"{names[0]}: {v('star_radius', '.2f')} solar radii, {v('star_mass', '.2f')} solar masses, {v('star_temperature', '.0f')} K, {v('star_distance', '.0f')} parsecs away, TESS magnitude {num(who.get('tess_mag'), '.2f')}, right ascension {num(who.get('ra_deg'), '.5f')}, declination {num(who.get('dec_deg'), '.5f')} degrees (epoch {who.get('epoch')}).", "",
            "Names of this star: "+", ".join(shown_names)+". Also written: "+", ".join(dict.fromkeys(x for n in names[:6] for x in spellings(n)[1:] if x not in names))+".", "",
            "Names of the "+("planets" if many else "planet")+": "+"; ".join(", ".join(s["names"] or [s["name"]]) for s in d["signals"])+".", ""]
    out += short.switch_table(record)
    out += ["## All rules", "", "Fixed rules decide, and no AI model takes part. A test that was not done does not count as passed.", ""]
    for n, j in judged.items():
        out += [f"**{label(who, n)}: {j['verdict'].lower()}**", "", "| Rule | Result | Why | Limit from |", "|---|---|---|---|",
                *(f"| {single(cell(plain.display_rule(r['rule'], j)))} | {r['state'].lower()} | {single(cell(r['why']))} | {source_of(r)} |" for r in j["rules"]), ""]
    out += ["## How the programs were tested", ""]
    for s in d["signals"]:
        e = s["exam"]
        if not s.get("status") and (verdict.number(P[s["number"]], "planet_radius") or 0) >= verdict.RADIUS:
            out += ["- " + giant_size(s["name"], P[s["number"]]), "- " + plain.giant_row(repo, s["name"])]
        if e.get("name") and e.get("most_wrong") is None:
            out.append(f"- Period of {s['name']}: {plain.exam_summary(e)}")
        elif e.get("name"):
            mw = 100 * e["most_wrong"]
            mw_s = f"{mw:.0f}" if mw >= 10 else f"{mw:.2g}"
            out.append(f"- Period of {s['name']}: covered by {e['name']} ({e['date']}). Planets were planted into the real light of {e['stars']:,} {'star' if e['stars'] == 1 else 'stars'}, and nobody knew the truth before the programs were frozen. Of {e['stars_released']} periods that passed, {e['stars_wrong']} {'was' if e['stars_wrong'] == 1 else 'were'} wrong (at most {mw_s} % at 95 % confidence).")
        else:
            out.append(f"- Period of {s['name']}: no exam with planted planets covers this kind of light yet. {e.get('why', '')}")
    if giants := plain.giant_exam([s["exam"] for s in d["signals"]]):
        out.append(f"- {giants}")
    out += [f"- {x}" for x in how["tested"]]
    if any(any(r.get("rule") == "the dip is not instrumental noise" for r in j.get("rules") or []) for j in judged.values()):
        out.append("- Instrumental noise (Kepler): chance of a Kepler systematic false alarm from the Burke et al. (2019) DR25 kernel density ratio of 51 inverted and scrambled false alarms against 346 planet candidates in transit count and MES (limit 0.01 for period above 12 days, fewer than 100 transits, MES below 15).")
    out += ["- The odds: where the two lines in the first table differ, the first counts Gaia companion limits, leaves out pixel-excluded neighbours, and does not favour bright stars in the likelihood. The second is public TRICERATOPS with the same light and star.", ""]
    out += ["## Files in this folder", "",
            f"- [{stem}.json]({stem}.json): machine-readable summary",
            *(f"- {x}: the numbers that the folded light in {file_of(who, s['number'])}_transit.svg is drawn with" for s in d["signals"] for x in folded_light_link(repo, who, s["number"])),
            *(f"- [{file_of(who, s['number'])}_folded-light.csv]({file_of(who, s['number'])}_folded-light.csv), [{file_of(who, s['number'])}_transits.csv]({file_of(who, s['number'])}_transits.csv): folded light curve and individual transits" for s in d["signals"]),
            f"- [{stem}_light-curve-files.csv]({stem}_light-curve-files.csv): public input files with address, size, and SHA-256",
            "- [record/](record/): measurements, trials, fit samples, and prior-work search",
            f"- Program equations and published sources: [basis.json](../../programs/{v_}/src/astronomy/basis.json)",
            "",
            plain.ASKULLY_CREDIT,
            "",
            plain.living_line(ver, day, what_changed), ""]
    return "\n".join(out)


def folded_light_name(who, nn):
    """Beside the picture `TOI-9.01_transit.svg`. `TOI-9.01_folded-light.csv` is another curve: the one of the odds."""
    return f"{file_of(who, nn)}_transit_folded_light.csv"


def folded_light(repo, nn):
    """The dots and the line of the folded picture as one table, each number as it stands in the record. None without folded light: then the picture has none either."""
    dots, line = ([r.split(",") for r in p.read_text().splitlines()[1:] if r] if (p := Path(repo)/f"record/planet_{nn}_{what}.csv").is_file() else [] for what in ("fold", "model"))
    rows = [["hours", "light_change_ppm", "error_ppm", "fitted_transit_ppm"], *([*r[:3], ""] for r in dots), *([r[0], "", "", r[1]] for r in line)]
    return "".join(",".join(r)+"\n" for r in rows) if dots else None


def folded_light_link(repo, who, nn):
    """[link], or [] without folded light."""
    name = folded_light_name(who, nn)
    return [f"[{name}]({name})"] if folded_light(repo, nn) else []


def has_folded_light(star):
    """Was this folder drawn by a program that writes the numbers beside the picture? What is public from before stays as it is."""
    star = Path(star)
    return int(read(star/f"{star.name}.json").get("format") or 0) >= 4


def tables(repo):
    """The light, the transits and the list of the public files as small tables, by name: text."""
    record = Path(repo)/"record"
    who, out = read(record/"identity.json"), {}

    def table(head, rows):
        return "\n".join(",".join("" if x is None else f"{x:.12g}" if isinstance(x, float) else str(x) if not re.search(r'[",\n]', str(x)) else '"'+str(x).replace('"', '""')+'"' for x in r) for r in [head, *rows])+"\n"
    for n in sorted(read(record/"verdict.json")["signals"]):
        p, odds = verdict.measured_times(read(record/f"planet_{n}.json")), read(record/f"fpp_{n}.json").get("light_curve") or {}
        if light := folded_light(repo, n):
            out[folded_light_name(who, n)] = light
        if odds:
            out[f"{file_of(who, n)}_folded-light.csv"] = table(["days_from_middle", "flux_minus_one_ppm", "error_ppm"], [[a, b, verdict.number(read(record/f"fpp_{n}.json"), "light_curve_error")] for a, b in zip(odds["days"], odds["flux_minus_one_ppm"])])
        def transit_row(t):
            beat = t.get("beside_the_beat_min") or 0.
            exp = t.get("expected_bjd") - beat/1440. if beat and t.get("expected_bjd") is not None else t.get("expected_bjd")
            shift = lambda k: t[k] + beat if beat and t.get(k) is not None else t.get(k)
            return [t.get("n"), t.get("sector"), t.get("state"), exp, t.get("time_bjd"), shift("late_min"), shift("late_from_min"), shift("late_to_min"), t.get("depth_ppm"), t.get("depth_err_ppm"), t.get("observed_hours")]
        out[f"{file_of(who, n)}_transits.csv"] = table(["number", "light_curve", "state", "expected_bjd_tdb", "time_bjd_tdb", "late_minutes", "late_from", "late_to", "depth_ppm", "depth_error_ppm", "hours_watched"], [transit_row(t) for t in p.get("transits", [])])
    out[f"{title_of(who)}_light-curve-files.csv"] = table(["file", "what", "telescope", "sector_quarter_or_campaign", "made_by", "seconds_between_points", "bytes", "sha256", "address"], [[f.get(k) for k in ("name", "what", "mission", "no", "maker", "cadence_s", "bytes", "sha256", "url")] for f in read(record/"data.json").get("files", []) if not f.get("error")])
    return out


def drawn(repo):
    """Everything in the folder that follows from its record: {name: text}. tools/again asks for it too."""
    repo = Path(repo)
    who = read(repo/"record/identity.json")
    return {"README.md": page(repo), "RULES.md": rules_page(repo), f"{title_of(who)}.json": json.dumps(summary(repo), indent=1, ensure_ascii=False)+"\n", **{f"{file_of(who, n)}_transit.svg": picture(repo, n) for n in sorted(read(repo/"record/verdict.json")["signals"])}, **tables(repo)}


def allowed(path, title=r"[^/ ]+"):
    """May this file stand in the folder of a star? By its name alone."""
    keep = "|".join(
        re.escape(k)
        .replace("NN", r"\d\d")
        .replace(r"background\.csv", r"background\.csv\.gz")
        .replace(r"gaia_dr4_epoch_astrometry\.fits", r"gaia_dr4_epoch_astrometry\.fits(?:\.gz)?")
        for k in KEEP
    )
    return bool(re.fullmatch(rf"README\.md|RULES\.md|VERSION|SHA256SUMS\.txt|{title}\.json|{title}_light-curve-files\.csv|[^/ ]+\.\d\d_(?:transit\.svg|transit_folded_light\.csv|folded-light\.csv|transits\.csv)|record/(?:{keep})", path))


MAKERS = {"SPOC": "the TESS mission (SPOC)", "TESS-SPOC": "the TESS mission (TESS-SPOC)", "QLP": "the TESS mission (QLP)", "Kepler": "the Kepler mission", "K2": "the K2 mission", "EVEREST": "the K2 mission (EVEREST)", "K2SFF": "the K2 mission (K2SFF)"}


def heading(who, planets, words):
    """`TOI-9.01: a statistically validated planet, 2.5 Earth radii, 2.2282 days (TIC 1)`"""
    if len(planets) > 1:
        planets = sorted(planets, key=lambda pair: verdict.number(pair[1], "period"))
    first = planets[0]
    size, days = verdict.number(first[1], "planet_radius"), verdict.number(first[1], "period")
    tic = f" (TIC {who['tic']})" if who.get("tic") and f"TIC {who['tic']}" != who["name"] else ""
    if len(planets) == 1:
        return f"{label(who, first[0])}: {words[0]}"+(f", {size:.1f} Earth radii" if size else "")+(f", {days:.4f} days" if days else "")+tic
    return f"{who['name']}: {len(planets)} {words[1]}, "+", ".join(f".{n} ({verdict.number(p, 'period'):.4f} days)" for n, p in planets)+tic


def make(record, numbers, out, programs, signals, author, licence, tested=(), repository=None, status=None, whole=None, odds=None, ai=None, updated=None, version=1, what_changed=None):
    """The folder. record: one whose images and other inputs passed uploads; whole: the record with everything, from which who listed it first is read. programs: dict(made_by=[versions], folder=version). signals: {number: dict(exam, period_by)}. odds: {number: what the public TRICERATOPS says by itself}."""
    record, out, numbers = Path(record), Path(out), sorted(numbers)
    bad = uploads(record, numbers)
    need(not bad, f"{record.name} rests on uploads of others: {'; '.join(bad)}")
    shutil.rmtree(out, ignore_errors=True)
    (out/"record").mkdir(parents=True)
    rec, old = out/"record", read(record/"verdict.json")["signals"]
    dr4_epoch_sha = None
    for name in names_of_files(numbers):
        p = record/name
        if name == "gaia_dr4_epoch_astrometry.fits":
            gz_src = record/"gaia_dr4_epoch_astrometry.fits.gz"
            if p.is_file():
                raw_b = p.read_bytes()
                dr4_epoch_sha = hashlib.sha256(raw_b).hexdigest()
                with gzip.GzipFile(rec/"gaia_dr4_epoch_astrometry.fits.gz", "wb", 9, mtime=0) as f:
                    f.write(raw_b)
            elif gz_src.is_file():
                raw_b = gzip.decompress(gz_src.read_bytes())
                dr4_epoch_sha = hashlib.sha256(raw_b).hexdigest()
                with gzip.GzipFile(rec/"gaia_dr4_epoch_astrometry.fits.gz", "wb", 9, mtime=0) as f:
                    f.write(raw_b)
            continue
        if not p.is_file():
            continue
        if name == "background.csv":
            with gzip.GzipFile(rec/"background.csv.gz", "wb", 9, mtime=0) as f:
                f.write(p.read_bytes())
        elif name.endswith("_chain.csv"):
            thin(p, rec/name)
        elif name == "companions.json":    # the odds name the sha256 of this very file
            shutil.copyfile(p, rec/name)
        elif name.endswith(".json"):
            data = json.loads(p.read_text())
            companions = ()
            if name == "followup.json" and (data.get("companions") or any(i.get("companion") for i in data.get("images") or [])):
                companions = image_rights.published_companions(record)
            dump(rec/name, clean(name, data, companions=companions))
        else:
            (rec/name).parent.mkdir(exist_ok=True)
            shutil.copyfile(p, rec/name)
    write_other_signals(record, rec, numbers)
    who, data = read(rec/"identity.json"), read(rec/"data.json")
    for n in numbers:
        need((rec/f"planet_{n}.json").is_file() and (rec/f"fpp_{n}.json").is_file(), f"{record.name} has no measured planet or no odds for signal {n}")
    # the rules once more, on what is left: a rule that needs something that is not here may not count as passed
    withdrawn = {k for k, v in ((status or {}).get("signals") or {}).items() if isinstance(v, dict) and v.get("what") == "withdrawn"}
    for n, new in verdict.record(rec, numbers).items():
        was = {r["rule"]: r["state"] for r in old[n]["rules"]}
        lost = [r["rule"] for r in new["rules"] if r.get("decides", True) and was.get(r["rule"]) == verdict.YES and r["state"] != verdict.YES]
        need(new["verdict"] == old[n]["verdict"] and not lost, f"{record.name} {n}: with the public files alone the rules say {new['verdict'].lower()}{' ('+'; '.join(lost[:3])+')' if lost else ''}, and the record says {old[n]['verdict'].lower()}")
        need(n in withdrawn or new["verdict"] == "VALIDATED", f"{record.name} {n}: the rules say {new['verdict'].lower()}, not validated")
    signals = first_evidence.bind(signals)
    listed = {}
    for n in numbers:
        entry = signals[n]
        name = f"{who['name']}.{n}"
        if "listed_first" in entry:
            # A sibling that was already public keeps its original credit.
            listed[n] = entry.pop("listed_first")
            continue
        if "first_evidence" not in entry:
            entry["first_evidence"] = first_evidence.lookup(whole or record, n)
        listed[n] = first_evidence.credit_for(name, first_evidence.validate(entry["first_evidence"]))
    makers = list(dict.fromkeys(MAKERS.get(f["maker"], f["maker"]) for f in data.get("files", []) if f["what"] == "light curve" and not f.get("error")))
    prior_j = read(rec/"prior.json") or read(rec/"prior_old.json")
    asked = verdict.searched_sources(prior_j)
    opt_names, opt_iso, _, _ = verdict.silent_optional(prior_j, iso_dates=True)
    kept_planets = [(n, read(rec/f"planet_{n}.json")) for n in numbers if n not in withdrawn] or [(n, read(rec/f"planet_{n}.json")) for n in numbers]
    base_title = heading(who, kept_planets, ("a statistically validated planet", "statistically validated planets"))
    if all(n in withdrawn for n in numbers):
        base_title = "WITHDRAWN: "+heading(who, kept_planets, ("validation withdrawn", "validations withdrawn"))
    elif withdrawn:
        base_title = f"{who['name']}: {len(kept_planets)} statistically validated {'planet' if len(kept_planets) == 1 else 'planets'}, {len(withdrawn)} WITHDRAWN"+(f" (TIC {who['tic']})" if who.get("tic") and f"TIC {who['tic']}" != who["name"] else "")
    day = updated or datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    how_doc = dict(what_this_is="What this folder says that does not follow from the other files: which programs, who listed the signal first, which exam covers it.", format=FORMAT, title=base_title,
                   repository=repository, programs=programs, author=author, licence=licence, light=makers, searched=len(asked),
                   searched_sources=[verdict.source_key(s) for s in asked],
                   **({"not_answered": opt_names, **({"not_answered_on": opt_iso} if opt_iso else {})} if opt_names else {}),
                   tested=list(tested), signals={n: dict(listed_first=listed[n], **signals[n]) for n in numbers},
                   **({"gaia_dr4_epoch_sha256": dr4_epoch_sha} if dr4_epoch_sha else {}),
                   updated=day, version=version, **({"what_changed": what_changed} if what_changed else {}), **({"ai": ai} if ai else {}))
    dump(rec/"how.json", how_doc)
    if status:
        dump(rec/"status.json", status)
    for n, x in (odds or {}).items():
        dump(rec/f"public_odds_{n}.json", x)
    draw(out)
    return sum(p.stat().st_size for p in out.rglob("*") if p.is_file())


def draw(out):
    """Everything that follows from the record, the version and the checksums, written anew."""
    out = Path(out)
    (out/"VERSION").write_text(read(out/"record/how.json")["programs"]["folder"]+"\n")
    for name, text in drawn(out).items():
        (out/name).write_text(text)
    strange = [str(p.relative_to(out)) for p in out.rglob("*") if p.is_file() and not allowed(str(p.relative_to(out)))]
    need(not strange, f"not on the list of what may go out: {', '.join(strange)}")
    catalogue.seal(out)
