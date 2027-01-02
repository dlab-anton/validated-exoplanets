"""The first complete text of the short paper, written by a program from the record. No model takes part.

  tools/words [--repository URL] [--date "24 December 2026"] RECORD [NN ...]     writes words.json

Every sentence is fixed and is used only where the record holds what it says. Every number is a mark that names its place in the record. What is
missing is said as missing. A writer may then smooth context, question, finding and evidence, and nothing else: tools/words --check RECORD holds
the changed text against this one and names every number, name and "not" that is gone or new.
"""
import argparse
import csv
import datetime
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import dossier
import draft
import own
import plain as plain_mod
import short
import verdict

COUNT = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight")
AI = f"{plain_mod.DEFAULT_AI_SYSTEMS} {plain_mod.DEFAULT_AI_DECIDED}"
CITES = {"Mann et al. (2015)": "Mann2015", "Mann et al. (2019)": "Mann2019", "Torres et al. (2010)": "Torres2010", "Pecaut & Mamajek (2013)": "Pecaut2013", "Casagrande et al. (2021)": "Casagrande2021", "Andrae et al. (2018)": "Andrae2018"}
FALLS = {    # what it means for a reader when a rule does not hold. The beginning of the rule as tools/verdict names it
    "at least three": "fewer than three transits were seen", "the signal is at least": "the signal is weaker than 7 times the noise", "there is a dip": "the dip is missing at some times where it should be", "odd and even": "odd and even transits differ in depth", "no second": "there may be a second eclipse",
    "no neighbour": "a neighbouring star is not excluded", "the length of": "the length of the transit does not fit this star", "the lost light": "the lost light may not come from this star", "the chance of": "the chance of another cause is above the limit", "that is sure": "the chance of another cause may be above the limit", "no other period": "its period is not sure enough, so it is not a validated planet with this period", "the dip is not instrumental noise": "the chance that the dip is instrumental noise of Kepler is above the limit",
    "the part of": "a known neighbour is not unlikely enough as the cause", "it holds when": "the result changes when an assumption changes a little", "the data are": "the light was measured too slowly for this method", "it is smaller": "it is so large that only a mass can tell it from a small star",
    "the star shows": "the star shows a sign of a companion", "a sharp image": "a sharp image shows a close companion", "no observation": "an observation contradicts it", "the search for": "the search for earlier work is not complete", "nobody has": "others have called it a false alarm",
    "others' refereed odds": "another refereed table gives higher odds than ours, and the difference is not yet explained"}
ASKS = {"our answer": "whether the period and the day that were found explain the light of every sector", "there is a dip": "whether there is a dip wherever one should be", "every archive": "whether an archive that did not answer knows something against it", "no second": "whether there is a second eclipse", "no neighbour": "whether a neighbouring star is the source", "the star shows": "whether the star has a companion", "a sharp image": "whether a sharp image shows a companion", "the search for": "the search for earlier work is not complete", "no observation": "whether an observation contradicts it",
        "nobody has": "whether others have called it a false alarm", "others' refereed odds": "whether another refereed table gives higher odds than ours", "that is sure": "how sure the chance of another cause is", "no other period": "whether the light allows another period", "the dip is not instrumental noise": "whether the dip is instrumental noise of Kepler"}    # and when it was not tested. The others begin with whether
CAUSE = {"odd and even": "odd and even dips are not equally deep, as in a pair of stars", "no second": "there is a second eclipse, so the smaller body shines", "the lost light": "the lost light does not come from this star", "the chance of": "another cause is more likely than a planet", "the part of": "a known neighbour is a likely source"}
NEXT = {}    # Askully papers do not ask for follow-up observations
SCENARIOS = {"STP": "a planet that orbits an unseen companion of the star", "SEB": "an unseen companion of the star that is an eclipsing pair", "PEB": "an eclipsing companion of the star itself with a third star near", "EB": "a star that eclipses the target", "NTP": "a planet around a known neighbour",
             "BTP": "a planet around a star far behind", "BEB": "an eclipsing pair far behind", "DEB": "an eclipse of the target in the light of a star behind", "neighbours": "a known neighbour"}
HIDDEN = r"saved|analysis|of their own|^(?:planet_mass|velocity|tsm)$"    # checks against an older analysis, and remarks that say nothing about the planet


SPECTRA = (("LAMOST", "the Large Sky Area Multi-Object Fiber Spectroscopic Telescope (LAMOST)", "Cui2012"), ("CKS", "the California-Kepler Survey (CKS)", "Fulton2018"),
           ("APOGEE", "the Apache Point Observatory Galactic Evolution Experiment (APOGEE)", "Abdurrouf2022"), ("GALAH", "the Galactic Archaeology with HERMES survey (GALAH)", "Buder2025"))    # the published catalogues that fetch.py asks

def falls(r):
    """What it means that this rule does not hold, or was not tested, in words that need no list of rules."""
    if r["state"] == verdict.NO and r["rule"].startswith("a sharp image") and (apart_ := [x for x in verdict.near(r.get("why")) if x < verdict.GAIA]):
        return f"a sharp image shows another star {min(apart_):.2g} arcseconds away"
    if r["state"] == verdict.NO and r["rule"].startswith("the signal is at least") and (r.get("value") or 0) >= verdict.SNR:
        return "the signal is too weak against the flicker of the star"
    if "the listed period may be wrong" in str(r.get("why")):
        return "a deeper dip comes at other times, so the listed period may be wrong"
    return next((w for b, w in (ASKS if r["state"] == verdict.OPEN else FALLS).items() if r["rule"].startswith(b)), ("whether " if r["state"] == verdict.OPEN else "not true: ")+r["rule"])


def reason(why):
    """The reason behind a rule: in brackets, or as sentences of its own where it is made of sentences."""
    why = str(why).strip()
    return f". {esc(why)}" if re.match(r"[A-Z]", why) and why.endswith(".") else f" ({esc(why.rstrip('.'))})."


CALLED = (("CONFIRMED", "a confirmed planet"), ("VALIDATED", "a validated planet"), ("FALSE POSITIVE", "a false alarm"))


def others(record, numbers, periods=None):
    """What others call each signal, from the search for earlier work: the strongest word, and up to two papers that say it."""
    found = {}
    r = verdict.read(Path(record)/"prior.json") or {}
    for level, words in CALLED:
        for h in r.get("hits", []):
            if h.get("own_work"):    # what we said ourselves is no word of somebody else
                continue
            named = [n for n in h.get("planets") or [] if n in numbers]
            for n in named or [n for n, p in (periods or {}).items() if p and isinstance(h.get("period"), (int, float)) and abs(h["period"]/p-1) < .002]:    # papers call it b, and only the period says which one that is
                if h.get("what") == level and h.get("signal") == "this" and found.get(n, (level,))[0] == level:
                    papers = found.setdefault(n, (level, words, {}))[2]
                    for url, name in re.findall(r"href=(\S+)[^>]*>([^<]+)</a>", str(h.get("text")))[:1]:
                        papers.setdefault(name, url)
    return {n: (level, words, list(papers.items())[:2]) for n, (level, words, papers) in found.items()}


def paper(name, url):
    return r"\href{"+url.replace("%", r"\%").replace("#", r"\#").replace("&", r"\&")+"}{"+esc(name)+"}"


def shape_of_orbit(planets):
    """The circle is what others use too as long as no mass is measured. How much does it matter? The second fit knows nothing of the star, so it allows every shape of the orbit."""
    if not isinstance(planets, dict):
        return ""
    off = {}
    for n, p in planets.items():
        a, b = (verdict.number(p, k) for k in ("radius_ratio", "radius_ratio_free_density"))
        if a and b:
            off[n] = (abs(b/a-1), "radius_ratio_free_density" if b >= a else "radius_ratio", "radius_ratio" if b >= a else "radius_ratio_free_density")
    if not off:
        return ""
    n = max(off, key=lambda n: off[n][0])
    x, top, low = off[n]
    far = [100*((v["value"]+v["err_plus"])/a-1) for p in planets.values() if p for v, a in [(p.get("values", {}).get("radius_ratio_free_density") or {}, verdict.number(p, "radius_ratio"))] if v.get("value") and v.get("err_plus") and a]
    return f" A fit that leaves the density of the star free moves the radi{'us' if len(off) == 1 else 'i'} by {'0.1' if x < 1e-3 else f'@{{= 100*({{planet_{n} values.{top}.value}}/{{planet_{n} values.{low}.value}}-1) .1}}'} per cent{' at most' if len(off) > 1 else ''}"+(f", and its error reaches {max(far):.0f} per cent upwards" if far and max(far) >= 1 else "")+"."


def wide_companion(record):
    """A neighbour that belongs to the star: as far away, and moving with it as slowly as a pair may (El-Badry et al. 2021, equations 2, 3 and 6). (row, magnitudes fainter) of the nearest, or None.
    TIC 404736082: a red dwarf 5.1 arcseconds away with 4 per cent of the light, in the same pixels. A referee missed it in the paper."""
    path = next((p for p in (Path(record)/"gaia_dr4_neighbours.csv", Path(record)/"gaia_dr3_neighbours.csv") if p.is_file()), None)
    if not path:
        return None
    with path.open(newline="") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    num = lambda r, k: dossier.number(r.get(k))
    rows = sorted((r for r in rows if num(r, "arcsec") is not None), key=lambda r: num(r, "arcsec"))
    keys = ("parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "phot_g_mean_mag")
    if not rows or num(rows[0], "arcsec") > 1 or any(num(rows[0], k) is None for k in keys) or num(rows[0], "parallax") <= 0:
        return None
    a = {k: num(rows[0], k) for k in keys}
    for r in rows[1:]:
        far, b = num(r, "arcsec"), {k: num(r, k) for k in keys}
        if None in b.values() or far > 60 or b["parallax"] < 5*b["parallax_error"]:
            continue
        x, y = a["pmra"]-b["pmra"], a["pmdec"]-b["pmdec"]
        moves = math.hypot(x, y)
        err = math.sqrt((a["pmra_error"]**2+b["pmra_error"]**2)*x*x+(a["pmdec_error"]**2+b["pmdec_error"]**2)*y*y)/moves if moves else 0.
        if abs(a["parallax"]-b["parallax"]) <= (3 if far > 4 else 6)*math.hypot(a["parallax_error"], b["parallax_error"]) and moves <= .44*a["parallax"]**1.5/math.sqrt(far)+2*err:
            return dict(who=r.get("source_id"), arcsec=far, fainter=b["phot_g_mean_mag"]-a["phot_g_mean_mag"], au=1000*far/a["parallax"])
    return None


def patched(planet):
    """Were the neighbours tested by light summed over patches of several sizes, as for K2?"""
    return bool((planet or {}).get("patches"))


def method(star, planets, odds=None, images=True):
    """What was really done, with the papers whose relations were used."""
    v = (star or {}).get("values", {})
    said = " ".join(str(v.get(k, {}).get("source"))+" "+str(v.get(k, {}).get("how")) for k in ("star_temperature", "star_luminosity", "star_radius", "star_mass"))
    keys = [k for n, k in CITES.items() if n in said]
    spectra = "spectra" in said
    gaia = any(c["what"] == "companions that Gaia would have shown" and c["state"] == "OK" for o in odds or () if o for c in o.get("checks", []))
    some = [p for p in (planets.values() if isinstance(planets, dict) else planets) if p]
    alone = any(c["what"] == "star and transit in one fit" for p in some for c in p.get("checks", []))
    uneven = any("own_times_largest" in p.get("values", {}) for p in some)
    limbs = " ".join(c["why"] for p in (planets.values() if isinstance(planets, dict) else planets) for c in (p or {}).get("checks", []) if c["what"] == "limb darkening")
    edges = [k for n, k in (("Claret (2017)", "Claret2017"), ("Claret & Bloemen (2011)", "Claret2011")) if n in limbs]
    out = [f"The distance comes from Gaia. Light, temperature, radius and mass of the star follow from its brightness in {'the infrared' if 'absolute Ks' in said else 'the light of Gaia'}{', from spectra' if spectra else ''} and from tested relations"+(f" \\citep{{{','.join(keys)}}}" if keys else "")+("." if "Mann2015" not in keys else ". The metals of the star are not used.")
           +(r" The errors are not smaller than such relations allow \citep{Tayar2022}." if "Tayar" in said else "")] if star else []
    out += ["All transits of a planet were fitted together on a circular orbit"+(", with the density of the star as prior." if not alone else ". The star was left out of the fit, because its density and the length of the transit do not go together on a circle.")+(" The transits do not come evenly, so each was taken at its own time." if uneven else "")+shape_of_orbit(planets)+(f" The darkening towards the edge started from tables \\citep{{{','.join(edges)}}}." if edges else "")+" The noise was measured at many times without a transit.",
            "The light curve was searched for a second eclipse at every phase, and odd and even transits were compared.",
            *([r"The light was summed over patches of many sizes around the star \citep{Vanderburg2014}. The dip of a neighbour would change with the size of the patch in another way than that of the star \citep{Mayo2018,Livingston2018}, and each neighbour was held against that."] if any(patched(p) for p in some) else []),
            *(["Images taken during transits were subtracted from images taken before and after, which shows where the light is lost. Each neighbour was held against that place."] if images and not (some and all(patched(p) for p in some)) else []),
            *([r"TRICERATOPS, a statistical validation program \citep{Giacalone2021}, gives the false-positive probability (FPP): how likely eclipsing stars or planets of other stars are as the cause. It was run again with changed assumptions. "+(r"Three things differ from the original. A companion that Gaia would have shown counts less \citep{Wood2021}. Miss rates come from published pair surveys \citep{Law2014,Baranec2016,Furlan2017}. Further pairs come from later surveys \citep{Ziegler2017,Ziegler2020,Ziegler2021}. " if gaia else "Two things differ from the original. ")+r"Background stars come from Gaia counts, and faint neighbours keep their full weight. The repository has the numbers both ways."] if odds is None or any(odds) else ["No odds were worked out, because the light itself already decided, or was too weak."]),
            "Fixed rules decide (Table 2). A test that was not done does not count as passed.",
            "The SOPHIE (spectrograph at Observatoire de Haute-Provence) and ELODIE (its predecessor) archives refuse automated queries, so programs do not ask them."]
    return out


def tally(rules):
    """18 hold, or 10 hold, 4 do not and 4 were not tested."""
    n = lambda s: sum(r["state"] == s for r in rules)
    parts = [f"{n(verdict.YES)} hold"]+([f"{n(verdict.NO)} do{'es' if n(verdict.NO) == 1 else ''} not"] if n(verdict.NO) else [])+([f"{n(verdict.OPEN)} {'was' if n(verdict.OPEN) == 1 else 'were'} not tested or not needed"] if n(verdict.OPEN) else [])
    return "all hold" if len(parts) == 1 else listing(parts)


def listing(words, and_="and"):
    words = list(words)
    return words[0] if len(words) == 1 else ", ".join(words[:-1])+f" {and_} "+words[-1] if words else ""


def odds_mark(n, signal, path, form):
    """A chance in per cent as the rules used it: as it stands, or shared with the other signals of the star."""
    k = (signal.get("odds") or {}).get("factor")
    return f"@{{= 100*{{{path}}}/({{{path}}}+{k:.0f}*(1-{{{path}}})) {form}}}" if plain_mod.has_multi_factor(k) else f"@{{= 100*{{{path}}} {form}}}"


def shared(signal, x):
    return verdict.shared(x, signal.get("odds"))


def esc(x):
    s = re.sub(r"\bNOT (DECIDED|DONE|TESTABLE|EXCLUDED)\b", lambda m: "not " + m[1].lower(), str(x))
    return re.sub(r"([%&_#])", r"\\\1", s)


def _clean_drift_why(why):
    """Split long measure.py period-drift sentences cleanly so every sentence stays <= 30 words."""
    s = esc(why)
    s = re.sub(r",\s+against\s+", ". That compares with ", s)
    s = re.sub(r"\s+at the times that both have and\s+", " at the times that both have. It is ", s)
    return s


def tested(signals, planets, odds):
    """Every rule in one line: what is asked, the limit, and what each signal has. The numbers are marks, so they come from the record."""
    val = lambda n, k: verdict.number(planets[n], k)
    P = lambda n, k, f: f"@{{planet_{n} values.{k}.value {f}}}"
    def odd_(n, k):
        x = verdict.number(odds[n], k)
        y = x if x is None or k.startswith("nfpp") else shared(signals[n], x)
        return None if y is None else "below 0.01" if y < 1e-4 else odds_mark(n, {} if k.startswith("nfpp") else signals[n], f"fpp_{n} values.{k}.value", f".{0 if y >= .1 else 1 if y >= .01 else 2}")

    room = lambda n, r: f"@{{= 3/{{verdict signals.{n}.rules[{r['at']}].room}} .1}}" if r.get("room") and r["room"] < 3 else "fits" if r.get("room") else None
    yes = lambda word, no: lambda n, r: word if r["state"] == verdict.YES else no
    def few_of(n):
        """How many of each kind, where one kind has only one or two."""
        ns = [t["n"] % 2 for t in (planets[n] or {}).get("transits", []) if t.get("state") == "kept"]
        return f" ({ns.count(1)} odd, {ns.count(0)} even)" if ns and 0 < min(ns.count(0), ns.count(1)) < 3 else ""
    def slow_of(n):
        """Light curves that are slower than the limit, beside faster ones."""
        all_ = [s["cadence_s"] for s in (planets[n] or {}).get("sectors", []) if s.get("cadence_s")]
        late = [x for x in all_ if x > 1.01*verdict.CADENCE]
        rest = sorted({round(x) for x in all_ if x <= 1.01*verdict.CADENCE})
        return (f" to {rest[-1]}" if len(rest) > 1 else "")+(f" ({len(late)} of {len(all_)}: {max(late):.0f})" if late and len(late) < len(all_) else "")
    def measured_required(r):
        return r.get("measured_noise_required", verdict.only_ours(r["why"]))

    required = [n for n, signal in signals.items()
                if any(measured_required(r) for r in signal["rules"])]
    flicker = f"{verdict.SNR:g} or more" if required else "told only"
    if required:
        if len(signals) == 1:
            flicker += ", for it is from my own search"
        else:
            flicker += " for " + ", ".join("." + n for n in required) + ", from my own search"
    ROWS = (("at least three", "Transits that the data cover", "3 or more", lambda n, r: f"@{{= {{verdict signals.{n}.rules[{r['at']}].value}} .0}}" if r.get("value") else P(n, "transits_used", ".0")), ("the signal is", "Signal over noise, formal error", "7 or more", lambda n, r: f"@{{= {{verdict signals.{n}.rules[{r['at']}].value}} .1}}" if r.get("value") else None),
            ("the signal is", "The same with the flicker of the star", flicker, lambda n, r: f"@{{= {{planet_{n} values.depth_mean.value}}/{{planet_{n} values.depth_mean.err_plus}} .1}}" if val(n, "depth_mean") else None),
            ("there is a dip", "Parts of the data where the dip is missing", "none, or 1 in 10", lambda n, r: P(n, "parts_without_a_dip", ".0")+" of "+P(n, "parts_tested", ".0") if (val(n, "parts_tested") or 0) >= 2 else "too weak to tell"),
            ("odd and even", "Odd and even depths differ by (errors)", "below 3", lambda n, r: P(n, "odd_even_sigma", ".1")+few_of(n)), ("no second", "Noise alone makes such a second dip (\\% of cases)", "0.27 or more", lambda n, r: f"@{{= 100*{{planet_{n} values.eclipse_chance.value}} .{0 if val(n, 'eclipse_chance') >= .01 else 2}}}"),
            ("no second", "That dip against the transit (\\%), and its errors", "10, unless noise", lambda n, r: f"@{{= 100*{{planet_{n} values.eclipse_strongest_depth.value}}/{{planet_{n} values.depth_mean.value}} .0}}, {P(n, 'eclipse_strongest_sigma', '.1')}" if val(n, "eclipse_strongest_depth") and val(n, "eclipse_strongest_sigma") and val(n, "depth_mean") else None),
            ("no neighbour", "Neighbours that the images leave possible", "0 (or part below 0.1)", lambda n, r: P(n, "neighbours_not_excluded", ".0")+" of "+f"@{{= {{planet_{n} values.neighbours_excluded.value}}+{{planet_{n} values.neighbours_not_excluded.value}} .0}}"+(f", and {P(n, 'neighbours_not_testable', '.0')} not tested" if val(n, "neighbours_not_testable") else "")), ("the lost light", "Lost light, distance from the star (errors)", "below 3", lambda n, r: "no place found" if r["state"] == verdict.NO and val(n, "offset_sigma") < 3 else P(n, "offset_sigma", ".1")+(", but no star there" if r["state"] == verdict.YES and val(n, "offset_sigma") >= 3 else "")),
            ("the length of", "Density of the star against the transit (times off)", "below 3", room), ("the chance of", "Chance of another cause, FPP (\\%)", "below 1.5", lambda n, r: odd_(n, "fpp")), ("that is sure", "The same, upper end over random draws (\\%)", "below 1.5", lambda n, r: odd_(n, "fpp_upper_95")),
            ("no other period", "Chance of another period (\\%)", "below 1", lambda n, r: "less than 0.01" if (r.get("value") or 0) < 1e-4 else f"@{{= 100*{{verdict signals.{n}.rules[{r['at']}].value}} {'.2' if r['value'] < .1 else '.0'}}}"),
            ("the part of", "Part of known neighbours in it (\\%)", "below 0.1", lambda n, r: odd_(n, "nfpp" if verdict.number(odds[n], "nfpp_plain") is None else "nfpp_plain")), ("the data are", "One measurement every (seconds)", "at most 600", lambda n, r: f"@{{= {re.search(r'every ([0-9]+) s', r['why'])[1]} .0}}"+slow_of(n) if re.search(r"every ([0-9]+) s", r["why"]) else None),
            ("it is smaller", "Radius (Earth radii)", "below 8", lambda n, r: f"@{{planet_{n} values.planet_radius.value .1}}"+(", light enough" if r["state"] == verdict.YES and "Jupiter masses" in r["why"] else "")), ("the star shows", "Signs of an unseen companion", "none", yes("none", "some")), ("a sharp image", "Close companion in a sharp image", "none", lambda n, r: "yes" if r["state"] == verdict.NO else "no image" if r["why"].startswith("0 images") else "none"),
            ("our answer", "Light that the answer leaves unexplained", "none", yes("none", "some")), ("no observation", "Observations that contradict a planet", "none", yes("none", "some")), ("nobody has", "Others who call it a false alarm", "nobody", lambda n, r: "somebody" if r["state"] != verdict.YES else "nobody, but one list doubts it" if "without settling" in r["why"] else "nobody"), ("others' refereed odds", "Others' refereed odds", "agree, or explained", lambda n, r: "explained" if r["state"] == verdict.YES and "Explained by" in r["why"] else "agree" if r["state"] == verdict.YES else "to be explained"), ("the search for", "Search for earlier work", "complete", yes("complete", "not complete")), ("every archive", "Archives that the rules need", "all answered", yes("all answered", "one is open")))
    blind = {"no neighbour": "all count in the FPP", "the lost light": "not measured", "odd and even": "all of one kind"}    # the rule holds, but not by a number of its own
    out = []
    for start, name, limit, cell in ROWS:
        cells = []
        if start == "at least three" and any((s["rules"][0].get("value") or val(n, "transits_used") or 9) < 3 for n, s in signals.items()):
            limit = "3, or 2 that are alike"
        if start == "it is smaller" and any((val(n, "planet_radius") or 0) >= verdict.RADIUS for n in signals):
            limit = "below 8, or a low mass"
        if start == "the data are" and any(r["rule"].startswith(start) and "Kepler and K2" in r["why"] for s in signals.values() for r in s["rules"]):
            limit = "at most 600, for Kepler and K2 1800"
        for n, s in signals.items():
            r = next((dict(r, at=k) for k, r in enumerate(s["rules"]) if r["rule"].startswith(start)), None)
            try:
                x = cell(n, r) if r and r["state"] != verdict.OPEN else None
            except (TypeError, KeyError):
                x = None
            if r and r["state"] == verdict.YES and val(n, {"no neighbour": "neighbours_not_excluded", "the lost light": "offset_sigma", "odd and even": "odd_even_sigma"}.get(start, "transits_used")) is None:
                x = blind.get(start)
            held = r and r["state"] == verdict.YES
            if start == "the signal is" and r and r["state"] == verdict.NO and x:    # one rule, two rows: bold is the one that fails
                dm = ((planets[n] or {}).get("values") or {}).get("depth_mean") or {}
                held = (r.get("value") or 0) >= verdict.SNR if "formal" in name else not measured_required(r) or bool(dm.get("err_plus")) and dm["value"]/dm["err_plus"] >= verdict.SNR
            cells.append("one is open" if start == "every archive" and r and r["state"] == verdict.OPEN else "not tested" if r is None or r["state"] == verdict.OPEN else (x or "yes") if held else f"\\textbf{{{x or 'no'}}}")
        if any(c != "not tested" for c in cells) or any(r["rule"].startswith(start) for s in signals.values() for r in s["rules"]):
            out.append([name, limit, *cells])
    return out


SAY = {"the sharp images": "without the sharp images", "the other planets of the star": "without the other planets", "the place of the lost light": "without the place of the lost light", "heavier star": "with a heavier star", "lighter star": "with a lighter star", "larger errors": "with larger errors", "circular orbits": "with circular orbits only",
       "half the background stars": "with half the background stars", "twice the background stars": "with twice the background stars", "colours of the original": "with TRICERATOPS' own colours", "image cut where a run without one ends": "with images cut at 2.2 arcsec", "unknown neighbours as small red stars": "with unknown neighbours as red dwarfs"}


def switched_chart(signals, label):
    """The chance of another cause with one piece switched off at a time, all signals in one picture."""
    here = {n: {("two changes together" if x["off"].endswith(" together") else x["off"]): k for k, x in enumerate(s.get("switched_off") or []) if isinstance(x.get("changes"), bool) and x.get("verdict") is not None and x.get("fpp") is not None and (x.get("kind") == "assumption" or x.get("off") in (verdict.IMAGES, verdict.PIXELS))} for n, s in signals.items()}
    here = {n: x for n, x in here.items() if x}
    names = list(dict.fromkeys(k for x in here.values() for k in x))
    names = [k for k in names if all(k in x for x in here.values())]
    if not here or len(names) < 3:
        return None
    step = .24 if len(here) > 1 else 0
    marks = [dict(kind="odds", names=["everything as it is", *(SAY.get(k, "with "+k) for k in names)], shift=step*((len(here)-1)/2-i), label=label(n),
                  values=[odds_mark(n, signals[n], f"fpp_{n} values.fpp.value", "")[2:-2].strip(), *(f"= 100*{{verdict signals.{n}.switched_off[{x[k]}].fpp}}" for k in names)],
                  **({e: [odds_mark(n, signals[n], f"fpp_{n} values.fpp_{'lower' if j == 0 else 'upper'}_95.value", "")[2:-2].strip(), *(f"= 100*{{verdict signals.{n}.switched_off[{x[k]}].range[{j}]}}" for k in names)] for j, e in enumerate(("low", "high"))} if all(signals[n]["switched_off"][x[k]].get("range") for k in names) else {})) for i, (n, x) in enumerate(here.items())]
    more = "".join(f" {label(n)} {SAY.get(k, 'with '+k)} fails all the same, on known neighbours." for n, x in here.items() if signals[n]["verdict"] == "VALIDATED" for k in names
                   for r in [signals[n]["switched_off"][x[k]]] if r["changes"] and r["fpp"] < verdict.FPP and any(f.startswith("the part of") for f in r.get("falls", [])))
    arrow = any(signals[n]["switched_off"][x[k]]["fpp"] < 1e-6 for n, x in here.items() for k in names)
    return dict(caption="Chance of another cause with one piece changed at a time. Lines: how far the mean would move with other trials. The first row has more trials than the others. Dashed: the limit of 1.5 per cent."+(" Arrow: still smaller." if arrow else "")+more,
                spec=dict(file="fig2_switched", columns=1, height=(.75+.18*(len(names)+1)) if len(here) >= 3 else (.95+.23*(len(names)+1)), panels=[dict(title="", x="Chance of another cause (per cent)", y="", xlog=True, marks=[*marks, dict(kind="level", x=1.5, label="Limit", colour=3)])]))


def headline(name, label, good, open_, bad, size, period, light, teff, logg, distance):
    """What it is about and why it is worth a look, in the words of the field and without praise. Every word follows from a number."""
    host = "star" if teff is None else "giant" if logg is not None and logg < 3.5 else next(k for t, k in ((3900, "red dwarf"), (5300, "K dwarf"), (5500, "G dwarf"), (6000, "Sun-like star"), (7300, "F star"), (1e9, "hot star")) if teff < t)
    if distance and distance < 30:
        host = "nearby "+host
    kind = lambda n: "planet" if size[n] is None else next(k for r, k in ((.8, "sub-Earth"), (1.25, "Earth-sized planet"), (2, "super-Earth"), (4, "sub-Neptune"), (8, "Neptune-class planet"), (1e9, "giant planet")) if size[n] < r)
    adds = lambda n: "temperate " if light[n] and .2 <= light[n] <= 1.8 else "ultra-short-period " if period[n] and period[n] < 1 else ""
    def some(ns, last=""):
        kinds = {}
        for n in ns:
            kinds.setdefault(adds(n)+kind(n), []).append(n)
        return listing(f"{('an' if k[0] in 'aeEuU' and not k.startswith('ultra') or k.startswith(('Earth', 'ultra')) else 'a') if len(v) == 1 else COUNT[len(v)]} {k}{last}{'s' if len(v) > 1 else ''}" for k, v in kinds.items())
    named = lambda ns: " and ".join([", ".join(map(label, ns[:-1])), label(ns[-1])] if len(ns) > 1 else [label(ns[0])])
    pair = ""
    if len(good) > 1:
        a, b = [*sorted(period[n] for n in good if period[n]), 0, 0][:2]    # one whose period is not settled is in no resonance
        near = next((f"{p}:{q}" for p, q in ((3, 2), (2, 1), (4, 3), (5, 3), (5, 4)) if b and abs(b/a/(p/q)-1) < .02), None)
        pair = f" near a {near} resonance" if near else ""
    if good:
        return f"Statistical validation of {named(good)}: {some(good)}{pair} around the {host} {name}"+(f", and {'a further candidate' if len(open_) == 1 else 'further candidates'}" if open_ else "")
    if open_:
        return f"{named(open_)}: {some(open_, ' candidate')} around the {host} {name}"
    return f"{named(bad)}: {'no planet' if len(bad) == 1 else 'no planets'} of the {host} {name}"


def depends(signals, label):
    """One paragraph for all planets: what the verdicts hang on. Only worked-out switched_off entries are counted."""
    out, groups = [r"Figure 2 shows the chance of another cause with one piece of evidence or one assumption changed at a time, as Collier et al. did for sharp images \citep{Collier2026}."], {}
    turned, any_asked = [], False
    for n, s in signals.items():
        some = [x for x in (s.get("switched_off") or []) if isinstance(x.get("changes"), bool) and x.get("verdict") is not None]
        groups.setdefault(tuple(x["off"] for x in some if x.get("kind") == "evidence" and x.get("changes") is True), []).append(n)
        asked = [x for x in some if x.get("kind") == "assumption"]
        if asked:
            any_asked = True
        other = [SAY.get(x["off"], "with "+x["off"]) for x in asked if x.get("changes") is True]
        if other:
            turned.append(f"{label(n)} "+("with every one of them" if len(other) == len(asked) > 2 else f"with {COUNT[len(other)] if len(other) < len(COUNT) else len(other)} of the {len(asked)}" if len(other) > 4 else listing(other)))
    for needs, ns in groups.items():
        if needs and signals[ns[0]].get("verdict") == "VALIDATED":
            open_ = any(x["off"] in needs and (r := x.get("range")) and r[0] < verdict.FPP <= r[1] for n in ns for x in (signals[n].get("switched_off") or []))
            out.append(f"{listing(map(label, ns))} {'may need' if open_ else 'needs' if len(ns) == 1 else 'need'} {listing(needs)}."+(" The few trials without them reach to both sides of the limit." if open_ else ""))
    ends = [x for s in signals.values() for x in (s.get("switched_off") or []) if x.get("kind") == "assumption" and isinstance(x.get("changes"), bool) and x.get("verdict") is not None and x.get("changes") is True]
    if turned:
        out.append(f"With changed assumptions the verdict changes for {'; for '.join(turned)}."+(" The chance itself stays below the limit there, and only the upper end of its range passes it." if all(x.get("fpp") is not None and x["fpp"] < verdict.FPP for x in ends) and all(f.startswith("that is sure") for x in ends for f in (x.get("falls") or [])) else ""))
    elif any_asked:
        out.append("No changed assumption changes a verdict.")
    return " ".join(out)


def pace(used):
    """How fast the light was measured, in every sector and not only in the fastest."""
    every = {}
    for s in used:
        every.setdefault(round(s["cadence_s"]), []).append(s)
    fast = min(every)
    slow = sorted(k for k in every if k != fast)
    return f"one measurement every {fast} seconds"+(f" ({listing(f'{len(every[k])} of them every {k}' for k in slow)})" if slow else "")


def absent(record, used):
    """The sectors that saw the star and are not here."""
    lost = sorted({x["no"] for x in (verdict.read(Path(record)/"data.json") or {}).get("not_found", []) if x.get("mission") == "TESS"})
    if not lost or not all(s["name"].startswith("TESS") for s in used):
        return ""
    others_ = " Others have made some. They were not used." if any(x["no"] in lost and "Others have one" in str(x.get("why")) for x in (verdict.read(Path(record)/"data.json") or {}).get("not_found", [])) else ""
    if len(lost) > 8:
        return f" {len(lost)} other sectors from {lost[0]} to {lost[-1]} saw the star too, but the mission has no light curve of them.{others_}"
    return f" {'Sector' if len(lost) == 1 else 'Sectors'} {listing(map(str, lost))} saw the star too, but the mission has no light curve of {'it' if len(lost) == 1 else 'them'}.{others_}"


def kind_of_star(teff, logg=None):
    if logg is not None and logg < 3.9:
        return "giant star" if logg < 3.5 else "star that has begun to swell"
    return next(k for t, k in ((3900, "red dwarf"), (5300, "star cooler than the Sun"), (5500, "star a little cooler than the Sun"), (6000, "star like the Sun"), (1e9, "star somewhat hotter than the Sun")) if teff < t)


def compose(record, numbers=(), repository="", date=None):
    record = Path(record)
    v = verdict.read(record/"verdict.json")
    need(v, "no verdict in this record: tools/verdict first")
    signals = {n: s for n, s in v["signals"].items() if not numbers or n in numbers}
    star, who, cat = verdict.with_alone(record, verdict.read(record/"star.json")), verdict.read(record/"identity.json") or {}, verdict.read(record/"catalogues.json") or {}
    planets = {n: verdict.with_speeds(record, verdict.read(record/f"planet_{n}.json")) for n in signals}
    odds = {n: verdict.read(record/f"fpp_{n}.json") for n in signals}
    follow = verdict.read(record/"followup.json") or next((verdict.read(p) for p in sorted(record.glob("followup_*.json"))), None) or {}
    name = (record/"star.txt").read_text().strip().split(".")[0] if (record/"star.txt").is_file() else str(who.get("name") or "the star")
    plain = lambda x: re.sub(r"[^a-z0-9]", "", str(x).lower())
    if who.get("tic") and plain(name) == "toi"+plain(who["tic"]):    # the number of the TESS catalogue, typed as that of a TOI
        name = f"TIC {who['tic']}"
    label = lambda n: f"{name}.{n}"
    many = len(signals) > 1
    val = lambda n, k: verdict.number(planets[n], k)
    fpp = lambda n, k="fpp": verdict.number(odds[n], k)
    P = lambda n, k, f: f"@{{planet_{n} values.{k} {f}}}"
    prior_doc, settlement = verdict.read(record/"prior.json"), verdict.read(record/"settle.json")
    answers = {n: verdict.period_answer(planets[n], odds[n], prior_doc, n, settlement)
               for n in signals if val(n, "period") is not None}
    loose_ = {n: x for n, (_, x) in answers.items() if x}
    at = lambda n: loose_[n]["mark"].replace("NN", n)
    tiny = 1e-4    # below this the method is no longer good enough to tell one number from another
    F = lambda n: odds_mark(n, signals[n], f"fpp_{n} values.fpp.value", ".2") if shared(signals[n], fpp(n)) >= tiny else "less than 0.01"
    def each(some, text):
        """A value for each signal, and those that have the same one together: less than 0.01 per cent for TOI-1233.01, TOI-1233.02 and TOI-1233.03."""
        if not many:
            return text(some[0]) if some else ""
        same = {}
        for n in some:
            same.setdefault(text(n), []).append(label(n))
        return listing(f"{x} for {listing(who)}" for x, who in same.items())
    good, explain_, open_, bad = ([n for n, s in signals.items() if s["verdict"] in k] for k in (("VALIDATED",), (verdict.EXPLAIN,), ("CANDIDATE", "UNDECIDED"), ("FALSE POSITIVE",)))
    alive = good+explain_+open_
    # ---- the summary
    teff = verdict.number(star, "star_temperature")
    context = f"{name}{f' (TIC {who["tic"]})' if who.get('tic') and plain(name) != 'tic'+plain(who['tic']) else ''} is a {kind_of_star(teff, verdict.number(star, "star_logg")) if teff else 'star'}"+(r" @{star values.star_distance! .0} parsecs (@{= 3.26156*{star values.star_distance.value} .0} light years) away." if verdict.number(star, "star_distance") else ".")
    context += f" {COUNT[len(signals)].capitalize() if len(signals) < 9 else len(signals)} repeating dip{'s' if many else ''} in its light {'are' if many else 'is'} known: something passes in front of a star, which is called a transit."
    pair_ = wide_companion(record)
    if pair_:
        context += f" It has a companion: a star {pair_['fainter']:.1f} magnitudes fainter, {pair_['arcsec']:.1f} arcseconds away, moves with it \\citep{{ElBadry2021}}."
    known = others(record, signals, {n: val(n, "period") for n in signals})
    called = {}    # signals that others call the same, with the same papers, in one sentence
    for n in signals:
        if n in known:
            called.setdefault((known[n][1], tuple(map(tuple, known[n][2]))), []).append(n)
    for (what, papers), some in called.items():
        context += f" Others already call {listing(map(label, some)) if many else 'it'} {what if len(some) == 1 else re.sub(r'^an? (.*)$', r'\1s', what)}"+(f" ({listing(paper(*x) for x in papers)})" if papers else "")+"."
    listed_ = {str(r.get("number")).zfill(2): r for r in ((verdict.read(record/"signals.json") or {}).get("signals") or []) if r.get("number")}
    ours_ = [n for n in signals if n not in known and (listed_.get(n) or {}).get("listed_by") == "this project"]
    fresh = [n for n in signals if n not in known and n not in ours_]
    if ours_:
        context += f" {listing(map(label, ours_)) if many else 'It'} {'are' if len(ours_) > 1 else 'is'} in no public list: we found {'them' if len(ours_) > 1 else 'it'} ourselves."
    if fresh:
        context += f" {listing(map(label, fresh)) if many else 'So far it'} {'are' if len(fresh) > 1 else 'is'} listed as {'planet candidates' if len(fresh) > 1 else 'a planet candidate'}."
    if known:
        context += " This is an independent test."
    before = (verdict.read(record/"prior.json") or {}).get("own_earlier") or []
    if before:
        claim = any("validation" in x["title"].lower() or "validated" in x["title"].lower() for x in before)
        context += f" {'An earlier paper' if len(before) == 1 else 'Earlier papers'} by the same author, not reviewed by scientists for a journal, {'already called '+('them validated planets' if many else 'it a validated planet') if claim else 'treated this star'} ({listing(paper('doi:'+x['doi'], 'https://doi.org/'+x['doi']) for x in before[:3])}). This is a new analysis of the public data with new programs."
    question = f"{'Are the dips' if many else 'Is the dip'} caused by {'planets that orbit' if many else 'a planet that orbits'} this star?"
    say = []
    sized = [n for n in alive if val(n, "planet_radius")]
    days_ = lambda n: f"perhaps @{{{at(n)} .1}}" if n in loose_ else P(n, "period!", ".1")
    if len(sized) > 1:
        say.append(f"The dips fit planets {listing(P(n, 'planet_radius!', '.1') for n in sized)} times as large as the Earth on orbits of {listing(days_(n) for n in sized)} days ({listing(map(label, sized))}).")
    elif sized:
        say.append(f"The dip fits a planet {P(sized[0], 'planet_radius!', '.1')} times as large as the Earth on an orbit of {days_(sized[0])} days.")
    for n, (error, _) in answers.items():
        if error is not None:
            form = ".6" if error == 0 or error >= 1e-6 else ".2e"
            say.append(f"The period of {label(n)} is settled {verdict.PERIOD_BASIS}. Its chance of being wrong is @{{settle signals.{n}.error! {form}}}.")
    for n in sized:    # two transits only, or three
        fit = verdict.number(odds.get(n), "periods_left") or 0
        if fit > 1 and answers.get(n, (None, None))[0] is None:
            say.append(f"Only {COUNT[int(val(n, 'transits_used') or 2)]} transits of {label(n)} were seen, so its period is not sure: {fit:.0f} periods from @{{fpp_{n} values.period_shortest.value .1}} to @{{fpp_{n} values.period_longest.value .1}} days fit them."+(" Others have settled the one named here." if n in loose_ and loose_[n]["said"] else "")+(f" Long periods are rarely seen twice \\citep{{Kipping2018}}: 95 per cent of the chance lie up to @{{fpp_{n} values.period_of_95.value .0}} days." if verdict.number(odds.get(n), "period_of_95") else ""))
    if star and star.get("values") and not verdict.number(star, "star_radius"):
        why = verdict.check(star, r"everything that needs light and distance")[1]
        say.append(f"The star itself could not be worked out{f' ({esc(why)})' if why else ''}. So neither the size of a planet nor the chance of another cause can be told.")
    odd_ = [n for n in alive if fpp(n) is not None]
    helped = [n for n in odd_ if plain_mod.has_multi_factor(signals[n])]
    if odd_:
        say.append(f"The calculated chance of another cause (FPP) is {each(odd_, lambda n: F(n)+' per cent')}. The usual limit is 1.5 per cent \\citep{{Giacalone2021}}.")
        if helped:    # the number without the argument stands beside the one with it
            who_ = "It" if len(odd_) == 1 else "That of "+listing(map(label, helped))
            say.append(f"{who_} counts that the signals of a star with several are {' or '.join(f'{x:.0f}' for x in sorted({signals[n]['odds']['factor'] for n in helped}))} times less often false \\citep{{Guerrero2021}}. Taken alone it is {each(helped, lambda n: f'@{{= 100*{{fpp_{n} values.fpp.value}} .2}} per cent') if len(helped) > 1 else f'@{{= 100*{{fpp_{helped[0]} values.fpp.value}} .2}} per cent'}.")
    if good:
        say.append(f"Every rule for a validated planet holds{f' for {listing(map(label, good))}' if len(good) < len(signals) else ''}. Validated means that every other cause we know is very unlikely.")
    if explain_:
        subject = f"{listing(map(label, explain_))} {'wait' if len(explain_) > 1 else 'waits'}" if many else "It waits"
        say.append(f"{subject} to be explained, because another refereed table gives higher odds than ours and the reason of the difference is not yet settled.")
    same = {}
    for n in open_:
        no, not_ = (tuple(falls(r) for r in signals[n]["rules"] if r["state"] == s) for s in (verdict.NO, verdict.OPEN))
        if FALLS["the chance of"] in no:    # said once is enough
            no = tuple(x for x in no if x != FALLS["that is sure"])
        if val(n, "period") is None and any("too weak" in x or x == FALLS["the signal is at least"] for x in no):
            no, not_ = tuple(x for x in no if "too weak" in x or x == FALLS["the signal is at least"]), ()    # everything else follows from that
        same.setdefault((no, not_), []).append(n)
    for (no, not_), some in same.items():
        subject = f"{listing(map(label, some))} {'are' if len(some) > 1 else 'is'}" if many else "It is"
        points = no or not_
        more = len(no)+len(not_)-len(points[:2])    # Table 2 has them all
        say.append(f"{subject} called {'candidates' if len(some) > 1 else 'a candidate'}, because "+("" if no else "one point is open: " if len(not_) == 1 else "not enough was tested: ")+listing(points[:2])+(f" ({COUNT[more] if more < 9 else more} more point{'s' if more > 1 else ''} in Table 2)" if more else "")+".")
    for n in bad:
        r = next(r for r in signals[n]["rules"] if r["another_cause"])
        much = {"the lost light": f"it lies ${P(n, 'offset', '.1')}$ arcseconds away, {P(n, 'offset_sigma!', '.1')} times the error counted in both directions", "odd and even": f"{P(n, 'odd_even_sigma!', '.1')} times the error apart", "no second": f"{P(n, 'eclipse_strongest_sigma!', '.1')} times the noise"}
        line = f"{label(n) if many else 'The dip'} is no planet of this star: {next((w for b, w in CAUSE.items() if r['rule'].startswith(b)), r['rule'])}"+next((f" ({w})" for b, w in much.items() if r["rule"].startswith(b)), "")+"."
        near = [x for x in (planets[n] or {}).get("neighbours", []) if x.get("verdict") == "NOT EXCLUDED" and .4 < (x.get("shown") or 0) < 2.5 and x.get("needs") and x["needs"] < 1]
        if r["rule"].startswith("the lost light") and len(near) == 1:
            line += f" One other star fits the image: Gaia DR4 {near[0]['who']}, {near[0]['arcsec']:.0f} arcseconds away, if {100*near[0]['needs']:.2g} per cent of its light goes out."
        say.append(line)
    # ---- what it hangs on
    evidence = []
    run = lambda n, what: next(((k, d) for k, d in enumerate((odds[n] or {}).get("depends_on", [])) if d["what"].startswith(what) and d.get("fpp") is not None), None)
    images = [i for i in follow.get("images", []) if i.get("contrast_curve")]
    bare = [n for n in alive if run(n, "without any image")]
    if bare:
        apart_ = sorted(verdict.separation(c) for c in follow.get("companions") or [])
        close, wide = [x for x in apart_ if x < verdict.GAIA], [x for x in apart_ if x >= verdict.GAIA] or [i for i in follow.get("images", []) if i.get("companion")]
        nights = sorted({i.get("day") for i in images if i.get("day")})
        k_best = max((k for k, i in enumerate(follow.get("images", [])) if i.get("contrast_curve") and i.get("at_half")), key=lambda k: follow["images"][k]["at_half"], default=None)
        where = "followup" if (record/"followup.json").is_file() else next(p.stem for p in sorted(record.glob("followup_*.json"))) if follow else "followup"
        ruled = [r for s in signals.values() for r in s["rules"] if r["rule"].startswith("a sharp image")]
        told = next((m[1] for r in ruled if (m := re.search(r"the star ([\d.]+) arcsec away is in Gaia too", r["why"]))), None) if all(r["state"] == verdict.YES for r in ruled) else None
        close = [] if told else close
        clean = images and not close and (told or not any(map(verdict.unseen, follow.get("images", []))))
        if clean:
            shown = f"Sharp images from {COUNT[len(nights)] if len(nights) < 9 else len(nights)} night{'s' if len(nights) != 1 else ''} show {f'one other star near it, {told} arcseconds away, which the odds count among the neighbours. There is no further one' if told else 'no other star '+('near it' if not wide else 'within 1.5 arcseconds')}"
            if k_best is not None:
                b = follow["images"][k_best]
                shown += f", down to @{{{where} images[{k_best}].at_half .1}} magnitudes (@{{= 10**(0.4*{{{where} images[{k_best}].at_half}}) .0}} times) fainter at 0.5 arcseconds ({', '.join(filter(None, (esc(b.get('telescope') or ''), esc(b.get('instrument') or ''), b.get('day') or 'no date')))})"
            shown += "."
        else:
            shown = f"Sharp images were used. They show a star {close[0]:.2g} arcseconds away." if close else "Sharp images were used."
        over = [shared(signals[n], run(n, "without any image")[1]["fpp"]) >= verdict.FPP for n in bare]
        if len(bare) > 2:    # the odds of each stand in Figure 2
            high = [label(n) for n, x in zip(bare, over) if x]
            evidence.append(f"{shown} Without them the chance of another cause would be {'above the limit for '+listing(high) if high else 'still below the limit for all'}.")
        else:
            evidence.append(f"{shown} Without them the chance of another cause would be {each(bare, lambda n: (odds_mark(n, signals[n], f'fpp_{n} depends_on[{run(n, "without any image")[0]}].fpp', '.1') if shared(signals[n], run(n, "without any image")[1]["fpp"]) >= 1e-3 else 'still less than 0.1')+' per cent')}, {'above the limit' if all(over) else 'still below the limit' if not any(over) else 'partly above the limit'}.")
    cleared = [n for n in signals if val(n, "neighbours_not_excluded") == 0 and not val(n, "neighbours_not_testable") and (val(n, "neighbours_excluded") or 0) > 0 and any(r["rule"].startswith("the lost light") and r["state"] == verdict.YES for r in signals[n]["rules"])]
    if cleared:
        full = [n for n in cleared if run(n, "all neighbours")]
        near_ = [n for n in full if (run(n, "all neighbours")[1].get("nfpp_plain") or run(n, "all neighbours")[1].get("nfpp") or 0) >= verdict.NFPP or shared(signals[n], run(n, "all neighbours")[1]["fpp"]) >= verdict.FPP]
        whose = f" of {listing(map(label, cleared))}" if len(cleared) < len(signals) else ""
        first_ = (f"The dip{'s' if many else ''}{whose} {'are' if many else 'is'} as deep as {name} would make {'them' if many else 'it'} in small and in large patches of the images. No neighbour within 65 arcseconds fits that." if patched(planets[cleared[0]]) else
                  f"The images of the telescope{', as the Kepler project measured them,' if any(x.get('by') for x in (planets[cleared[0]] or {}).get('neighbours', [])) else ''} show that the lost light{whose} comes from {name}: no neighbour within 65 arcseconds fits them.")
        evidence.append(first_+(f" If the neighbours were not excluded, {listing(map(label, near_)) if many else 'the result'} would miss a limit of the method." if near_ else " The result does not hang on this: with every neighbour kept as a suspect the limits hold too." if full else ""))
    pairs_ = [n for n in odd_ if (fpp(n, "fpp_with_a_pair_of_stars") or 0) > max(1.2*(fpp(n) or 0), 1e-3)]
    if pairs_:
        say_ = re.search(r"the star (\d+) times\. It scatters by ([\d.]+) km/s.*?would swing it by (\d+)(?:, a twin in twice the period by (\d+))?", verdict.check(odds[pairs_[0]], r"^a pair of stars ruled out")[1])
        evidence.append(f"The {say_[1]} speeds that Gaia measured scatter by {say_[2]} km/s. The lightest star on this orbit would swing the target by {say_[3]}{f', a twin by {say_[4]}' if say_[4] else ''}, so this is no pair of stars that eclipse each other. If that were still counted, the chance of another cause would be {each(pairs_, lambda n: odds_mark(n, signals[n], f'fpp_{n} values.fpp_with_a_pair_of_stars.value', '.1')+' per cent')}.")
    for n in good:
        r_ref = next((r for r in signals[n]["rules"] if r["rule"].startswith("others' refereed odds") and r.get("explained_by")), None)
        if r_ref:
            papers_ = listing(r_ref.get("explained_papers") or ["another refereed table"])
            adds_ = listing(r_ref["explained_by"])
            evidence.append(f"For {label(n) if many else 'this signal'}, {esc(papers_)} gave higher odds than ours; without {esc(adds_)}, our odds also exceed the limit, and this addition brings them below.")
    rest_ = {}
    for n in odd_ if len(signals) < 3 else []:
        shares = {k: sum((odds[n]["values"].get(f"share_{k}{twice}") or {}).get("value") or 0 for twice in ("", "x2P")) for k in SCENARIOS}    # a pair of stars in twice the period is the same kind of cause
        top = max(shares, key=shares.get, default=None)
        if top and fpp(n) and shares[top] > .5*fpp(n):
            next_ = max((k for k in shares if k != top), key=shares.get)
            line = f"is {SCENARIOS[top]}." if shares[top] > .9*fpp(n) else f"is for {100*shares[top]/fpp(n):.0f} per cent {SCENARIOS[top]}. Another {100*shares[next_]/fpp(n):.0f} per cent is {SCENARIOS[next_]}."
            rest_.setdefault(line, []).append(n)
    for line, ns in rest_.items():
        evidence.append(f"{'Almost all of the' if line.startswith('is a') else 'The'} chance that remains{' for '+listing(map(label, ns)) if many else ''} {line}")
    for n in bad:
        who_ = f" of {label(n)}" if many else ""
        if val(n, "neighbours_not_excluded") is not None:
            evidence.append(f"{'Summed over patches of many sizes, the light'+who_+' tells which star dims.' if patched(planets[n]) else f'The images of the telescope, taken during the dips{who_} and beside them, show where the light is lost.'} {COUNT[int(val(n, 'neighbours_excluded') or 0)].capitalize() if (val(n, 'neighbours_excluded') or 0) < 9 else f'{val(n, "neighbours_excluded"):.0f}'} other stars within 65 arcseconds were excluded in the same way.")
        for r in signals[n]["rules"]:
            if r["state"] == verdict.NO and r["rule"].startswith(("the length of", "odd and even", "no second")) and not r["another_cause"]:
                evidence.append(f"{falls(r).capitalize()}{who_}: {esc(r['why'])}.")
    for c in follow.get("contradictions", []):
        if c.get("kind") == "neighbour" and not c.get("cleared_by"):
            evidence.insert(0, esc(c["sentence"]))
    if verdict.companion(star)[2] and verdict.companion(star)[0] == "OK":
        v_ = re.search(r"p = ([\d.e-]+)", verdict.companion(star)[2])
        s_ = re.search(r"(?:One of its|The [0-9]+ single speeds).*", verdict.companion(star)[2])
        evidence.append(f"The velocities of {name} in Gaia scatter by more than their errors{f' (p = {float(v_[1]):.1g})' if v_ else ''} \\citep{{Katz2023}}. "+(f"{s_[0].replace('+/-', '$\\pm$')}. So this is no sign of a companion, and the method does not count it." if s_ else "A companion could do that, and so could wide lines. The method does not count this, and precise velocities would decide it."))
    evidence = [x.strip() for x in evidence]
    spare = [x for x in evidence if "chance that remains" in x]    # Figure 2 and the record tell the same
    filled = draft.Values(record)
    while spare and len(short.simple(draft.together(draft.resolve(" ".join([context, question, *say, *evidence[:5], short.CAVEAT]), filled, [], ""))).split()) > short.ABSTRACT+70*(len(signals)-1):
        evidence.remove(spare.pop())
    # ---- data and table
    first = next((p for p in planets.values() if p), None) or {}
    used = first.get("sectors", [])
    tele = sorted({s["name"].split()[0] for s in used})
    space = {"TESS": "the Transiting Exoplanet Survey Satellite (TESS)", "Kepler": "Kepler", "K2": "K2"}
    data = [f"Light curves of {listing(space.get(x, x) for x in tele)}: {len(used)} {'sector' if tele == ['TESS'] else 'campaign' if tele == ['K2'] else 'quarter' if tele == ['Kepler'] else 'light curve'}{'' if len(used) == 1 else 's'} and the images behind them. Cadence: {pace(used)}.{absent(record, used)}"] if used else ["The light curves are not in the record."]
    broken = verdict.check(first, r"^light curves that were not used$")[1]
    if broken and data:
        data[0] += f" Not used: {esc(re.sub(r'tess[0-9]+-s0*([0-9]+)-[^ ,;]*', r'that of Sector \1', broken))}."
    bursts = plain_mod.burst_words(planets)
    if bursts and data:
        data[0] += f" {esc(bursts)}"
    full = sum(str(s.get("file")).startswith("hlsp_qlp") for s in used)
    if full and data:
        data[0] += f" {str(COUNT[full]).capitalize() if full < len(COUNT) else full} of them {'is' if full == 1 else 'are'} from the full images, by the Quick-Look Pipeline \\citep{{Huang2020}}. The mission itself made none there, and the place of the lost light could not be measured in {'it' if full == 1 else 'them'}."
    seen_ = [w for w, k in (("sharp images", "images"), ("observations from the ground", "observations"), ("spectra", "spectra")) if follow.get(k)]
    survey_ = str((((star or {}).get("values") or {}).get("star_temperature") or {}).get("source") or "")
    data += [r"Gaia Data Release 4 (DR4) for distance, motion and neighbouring stars \citep{Gaia2026}.", *(rf"Spectra of {name} for the temperature of the star \citep{{{key}}}." for mark, name, key in SPECTRA if mark in survey_), r"The Exoplanet Follow-up Observing Program (ExoFOP) was asked for sharp images, observations from the ground and spectra. It has none \citep{ExoFOP5}." if follow and not seen_ else r"The Exoplanet Follow-up Observing Program (ExoFOP) for sharp images and observations from the ground"+(", and for spectra" if any(str(c.get("what")).startswith("speeds of") for c in follow.get("checks", [])) or "spectra" in " ".join(str((v or {}).get("how")) for v in ((star or {}).get("values") or {}).values()) else "")+r" \citep{ExoFOP5}."]
    loose = {n for n in signals if verdict.check(planets[n], r"^convergence of the joint fit$")[0] == "NOT DONE"}    # the program that fitted them says that these values may not be used
    rows = []
    for title, key, form in (("Period (days)", "period", ".6"), ("Middle of one transit (BJD in TDB, a count of days)", "epoch", ".4"), ("Radius ($R_\\oplus$)", "planet_radius", ".2"), ("Transit lasts (hours)", "duration", ".2"), ("Depth (parts per million)", "depth", ".0"), ("Size of the orbit over that of the star", "orbit_over_star", ".1"), ("Where it crosses (0 centre, 1 edge)", "impact_parameter", ".2"),
                             ("Equilibrium temperature, no reflection (K)", "temperature", ".0")):
        if any(val(n, key) is not None for n in signals) and not (not alive and key in ("planet_radius", "orbit_over_star", "impact_parameter", "temperature")):    # of a dip that another star makes only what was seen is told
            rows.append([title, *("no planet" if n in bad and key in ("planet_radius", "temperature", "orbit_over_star", "impact_parameter") else "not settled" if n in loose and key in ("planet_radius", "impact_parameter", "orbit_over_star", "duration") else f"${P(n, key, form)}$" if val(n, key) is not None else "not measured" for n in signals)])
            for i, n in enumerate(signals, 1):    # one period of several, and what hangs on it. The fit was made with the measured one, and the third law of Kepler gives the orbit for the one named here
                if n in loose_ and n not in bad and key in ("period", "orbit_over_star", "impact_parameter", "temperature") and val(n, key) is not None:
                    turned_ = lambda power, f: f"about @{{= {{planet_{n} values.{key}.value}}*({{{at(n)}}}/{{planet_{n} values.period.value}})**({power}) {f}}}, with that period"
                    rows[-1][i] = f"@{{{at(n)} .1}}, one of {loose_[n]['count']} that fit" if key == "period" else "not settled" if key == "impact_parameter" else turned_("2/3", ".0") if key == "orbit_over_star" else turned_("-1/3", ".0")
            if key == "epoch":    # the count says nothing to most readers
                rows.append(["That was on (UTC)", *((datetime.datetime(2000, 1, 1, 12)+datetime.timedelta(days=val(n, key)-2451545, seconds=-69)).strftime("%-d %B %Y") if val(n, key) else "not measured" for n in signals)])
    if bad:
        rows.append(["Lost light, distance from the star (arcsec)", *(f"${P(n, 'offset', '.1')}$" if val(n, "offset") is not None else "not measured" for n in signals)])
    if alive:
        t3_map = {n: plain_mod.three_odds(record, n, sv=signals[n]) for n in signals}
        fmt3 = lambda v: "not computed" if v is None else "below 0.01" if v < 1e-4 else f"{100*v:.2g}"
        F_alone = lambda n: f"@{{= 100*{{fpp_{n} values.fpp.value}} .2}}" if fpp(n) >= tiny else "less than 0.01"
        rows.append(["Public TRICERATOPS alone, FPP (\\%)", *(fmt3(t3_map[n]["public"]) if n not in bad else "not needed" for n in signals)])
        rows.append(["With Gaia published limits, FPP (\\%)", *(fmt3(t3_map[n]["gaia"]) if n not in bad else "not needed" for n in signals)])
        rows.append(["With all additions, FPP (\\%)", *(F_alone(n) if fpp(n) is not None else "not needed" if n in bad else "not computed" for n in signals)])
        if helped:
            rows.append(["With the factor for several planets, FPP (\\%)", *(F(n) if n in helped else "same" if fpp(n) is not None else "not needed" for n in signals)])
        wrong = {n: (signals[n].get("odds") or {}).get("wrong_period") for n in signals}
        if any(x is not None for x in wrong.values()):    # what is validated is a planet with its period, and tools/verdict holds both chances together against the limit
            rows.append(["Chance of another period (\\%)", *("not known" if x is None else "less than 0.01" if x < 1e-4 else f"@{{= 100*{{verdict signals.{n}.odds.wrong_period}} {'.2' if x < .1 else '.0'}}}" for n, x in wrong.items())])
    rows.append(["The rules say", *(s["verdict"].lower() for s in signals.values())])
    # ---- results
    dm_ok = lambda p: bool((((p or {}).get("values") or {}).get("depth_mean") or {}).get("err_plus"))
    who_label = lambda n: f"{(record/'star.txt').read_text().strip().split('.')[0] if (record/'star.txt').is_file() else name}.{n}"
    results = []
    if star:
        text = (r"It has @{star values.star_mass .2} times the mass and " if verdict.number(star, "star_mass") else "It has ")+(r"@{star values.star_radius .2} times the radius of the Sun, and a temperature of @{star values.star_temperature .0}\,K." if teff and verdict.number(star, "star_radius") else "no radius in the record.")
        gaia = cat.get("gaia_dr4") or {}
        speed, metal = (dossier.number((gaia.get(a) or {}).get(b)) for a, b in (("star", "radial_velocity"), ("ap_rvs", "mh_gspspec_calib")))
        # A single catalogue is no witness for the metals of a star: for TOI-714 the values reach from -1.1 to +0.2. Only where a spectrum of another survey agrees is it told.
        spectra = [fe for r in (cat.get("spectra") or {}).values() for q in (r if isinstance(r, list) else [r]) if (fe := dossier.number(q.get("feh"))) is not None]
        if metal is not None and not (spectra and all(abs(x-metal) < .25 for x in spectra)):
            metal = None
        rare = [x for x in [r"moves at @{= {catalogues gaia_dr4.star.radial_velocity} .0}\,km\,s$^{-1}$ along the line of sight" if speed is not None and abs(speed) > 80 else None, r"has few heavy elements, [M/H] = @{= {catalogues gaia_dr4.ap_rvs.mh_gspspec_calib} .2}" if metal is not None and metal < -.4 else None] if x]
        if rare:
            text += f" By Gaia it {listing(rare)}, which is unusual for a star near the Sun"+(" and suggests that it is old." if len(rare) == 2 else ".")
        if pair_:
            text += f" Its companion is at least {float(f'{pair_["au"]:.2g}'):.0f} times as far from it as the Earth from the Sun."
            pair_hits = []
            for n in alive:
                k, x = next(((k, x) for k, x in enumerate((planets[n] or {}).get("neighbours") or []) if str(x.get("who")) == str(pair_["who"])), (None, None))
                if x and x.get("needs") and x["needs"] < 1:
                    ver_p = "NOT TESTABLE" if x.get("verdict") == "EXCLUDED" and not verdict.pixel_evidence(planet=planets[n], neighbour=x)["can_exclude"] else x.get("verdict")
                    pair_hits.append((n, k, x, ver_p))
            if len(pair_hits) > 1 and len({v for _, _, _, v in pair_hits}) == 1:
                ver_p = pair_hits[0][3]
                needs_s = listing(f"@{{= 100*{{planet_{n} neighbours[{k}].needs}} .1}}" for n, k, _, _ in pair_hits)
                who_p = "they" if len(pair_hits) == len(alive) else listing(map(label, (n for n, _, _, _ in pair_hits)))
                text += f" If {who_p} crossed the companion instead, they would hide {needs_s} per cent of its light and would be far larger."
                if ver_p == "EXCLUDED":
                    sigs_s = listing(f"@{{planet_{n} neighbours[{k}].sigma .1}}" for n, k, _, _ in pair_hits)
                    text += f" Telescope images exclude that by {sigs_s} times the error."
                elif ver_p == "NOT TESTABLE":
                    text += " Telescope images cannot tell the two apart, so the odds count this case."
                else:
                    text += " Telescope images do not exclude that, so the odds count this case."
            else:
                for n, k, x, ver_p in pair_hits:
                    text += f" If {label(n)} crossed the companion and not the star, it would hide @{{= 100*{{planet_{n} neighbours[{k}].needs}} .1}} per cent of the companion's light, so it would be far larger than given here. "+{"EXCLUDED": f"The images of the telescope exclude that by @{{planet_{n} neighbours[{k}].sigma .1}} times the error.", "NOT TESTABLE": "The images of the telescope cannot tell the two apart, so the odds count this case."}.get(ver_p, "The images of the telescope do not exclude that, so the odds count this case.")
        results.append(dict(name="The star", text=text))
    seen_wp_sig = set()
    seen_low_snr = False
    for n in signals:
        text = []
        if val(n, "offset") is not None and (val(n, "offset_sigma") or 0) >= 3:    # what is as it should be stands in the table of the rules
            text.append(f"The middle of the lost light lies ${P(n, 'offset', '.1')}$ arcseconds from the star, which is {'too little to tell the two places apart' if (val(n, 'offset_sigma') or 0) < 3 else P(n, 'offset_sigma!', '.1')+' times the error, counted in both directions'}."+(f" One pixel of the telescope is {w[1]} arcseconds wide." if (w := re.search(r'a pixel is ([0-9.]+) arcsec', verdict.check(planets[n], r'the lost light comes from the star')[1])) else ""))
        if (val(n, "odd_even_sigma") or 0) >= 2:
            x = val(n, "odd_even_sigma")
            text.append(f"Odd and even transits are {'equally deep' if x < 2 else 'nearly equally deep, just within our limit of 3' if x < 3 else 'not equally deep'}: they differ by {P(n, 'odd_even_sigma!', '.1')} times the error. In a pair of stars they often differ.")
        if val(n, "odd_even_sigma") is None and (val(n, "transits_used") or 0) >= 3:
            text.append("All transits that were seen are odd ones, or all are even ones, so the two kinds cannot be compared, and the period could be twice as long.")
        chance = val(n, "eclipse_chance")
        if val(n, "period") is not None and chance is not None and chance < .05:
            text.append(f"In the search across allowed phases and lengths, noise alone makes a dip as strong as the strongest in @{{= 100*{{planet_{n} values.eclipse_chance.value}} {'.0' if chance >= .01 else '.2'}}} of 100 cases."+(" That is rare enough to look again when there are new data." if .01 <= chance < .05 else "")
                        +(f" {'One orbit alone makes' if val(n, 'eclipse_carried_by') == 1 else 'Two orbits alone make'} this dip. Without {'it' if val(n, 'eclipse_carried_by') == 1 else 'them'} {P(n, 'eclipse_left_without_'+('one' if val(n, 'eclipse_carried_by') == 1 else 'two')+'!', '.1')} sigma are left in the other @{{= {{planet_{n} values.eclipse_strongest_orbits.value}}-{val(n, 'eclipse_carried_by'):.0f} .0}}, and a second eclipse would come back in each." if val(n, "eclipse_carried_by") else ""))
        half = verdict.half_orbit(planets[n])
        if half and half["flag"]:
            text.append(f"Halfway between transits the TESS SPOC light falls by {P(n, 'eclipse_depth_phase_half_white!', '.1')} parts per million over one transit duration. The dip exceeds a tenth of the transit depth and three times its formal error. This fails the secondary eclipse test using the limits of \\citet{{Collier2026}}. This test alone leaves a candidate.")
        row_ = listed_.get(n) or {}
        if val(n, "period") is None and row_.get("period") and dm_ok(planets[n]):
            text.append(f"Too weak for a fit of its own, it was looked at with the listed period of @{{signals signals[{list(listed_).index(n)}].period .6}} days. The data cover {P(n, 'transits_used', '.0')} of its transits. Together they are ${P(n, 'depth_mean', '.0')}$ parts per million deep"+(f", and the list says @{{signals signals[{list(listed_).index(n)}].depth_ppm .0}}" if row_.get("depth_ppm") else "")+".")
        if signals[n]["verdict"] == "VALIDATED" and (signals[n].get("odds") or {}).get("wrong_period") is not None:
            h_ = ((planets[n] or {}).get("explained") or {}).get("honest")
            wp_key = (bool(h_), (h_ or {}).get("learned", {}).get("wrong"), (h_ or {}).get("learned", {}).get("signals"), (h_ or {}).get("second_opinion"))
            if wp_key not in seen_wp_sig:
                seen_wp_sig.add(wp_key)
                same_wp_n = sum(
                    1 for m in signals
                    if signals[m]["verdict"] == "VALIDATED" and (signals[m].get("odds") or {}).get("wrong_period") is not None
                    and (bool(((planets[m] or {}).get("explained") or {}).get("honest")),
                         (((planets[m] or {}).get("explained") or {}).get("honest") or {}).get("learned", {}).get("wrong"),
                         (((planets[m] or {}).get("explained") or {}).get("honest") or {}).get("learned", {}).get("signals"),
                         (((planets[m] or {}).get("explained") or {}).get("honest") or {}).get("second_opinion")) == wp_key
                )
                each_bit = " for each signal" if same_wp_n > 1 else ""
                exam_note = ""
                if h_ and (record/"data.json").is_file() and (record/"star.json").is_file():
                    import bulk as _bulk
                    cov_e, _ = _bulk.covering_exam(record, number=n, size=val(n, "planet_radius"), check_size=True)
                    if cov_e and cov_e.get('stars_released') is not None:
                        exam_note = f" In a blind test with planted planets ({cov_e['name']}), {cov_e['stars_wrong']} of {cov_e['stars_released']:,} released periods {'was' if cov_e['stars_wrong'] == 1 else 'were'} wrong."
                        cal = (cov_e.get("calibration_1_to_50") or {}).get("C")
                        if cal:
                            direction = cal.get("direction")
                            if direction == "understated":
                                exam_note += " Between 1 and 50 per cent, stated chances of error understate the true error rate on this light."
                            elif direction == "slightly overstated":
                                exam_note += " Between 1 and 50 per cent, stated chances of error slightly overstate the true error rate on this light."
                            elif direction == "fits closely":
                                exam_note += " Between 1 and 50 per cent, stated chances of error fit the true error rate closely on this light."
                text.append("The chance of another period weighs every explanation of the light curve."+(" In a test with planted planets more answers were wrong than these chances say, so it is a lower limit." if not h_ else
                    f" It also uses how often answers were wrong for planted planets: @{{planet_{n} explained.honest.learned.wrong .0}} of @{{planet_{n} explained.honest.learned.signals .0}}, mostly weak ones or false readings of a second planet. It is held against the 1 per cent limit for false alarms \\citep{{Burke2019}}."
                    +("" if h_.get("second_opinion") is None else f" A second program that was told nothing finds the same period{each_bit}." if h_["second_opinion"] else f" A second program that was told nothing does not find this period{each_bit}, and that is counted against it.")+exam_note))
        if signals[n]["verdict"] == "VALIDATED":
            told_ = {}
            for c in follow.get("contradictions", []):
                if label(n) in c.get("sentence", "").replace(who_label(n), label(n)) and (c.get("kind") == "seen when none was due" or c.get("kind") == "time" and any(float(x) >= 120 for x in (c.get("must") or {}).get("numbers", []))):
                    told_.setdefault(c["kind"], c["sentence"])
            if told_:
                text.append("What does not fit: "+" ".join(esc(x) for x in list(told_.values())[:2])+(" Such a dip was" if len(told_) == 1 else " Such dips were")+" no transit of this planet, or none at all.")
        robot = next((h for h in (verdict.read(record/"prior.json") or {}).get("hits", []) if h.get("source") == "nea_koi25" and h.get("what") == "FALSE POSITIVE" and n in (h.get("planets") or [])), None)
        if robot and signals[n]["verdict"] != "FALSE POSITIVE":    # KOI-76.01. The verdict follows the last word of the Kepler project, and the reader has to know both
            parts = "ODDEVEN" in str(robot.get("says")) and val(n, "odd_even_sigma") is not None
            text.append(f"The automatic tests of the last Kepler catalogue (DR25) called it a false positive{', because odd and even transits did not look equally deep' if parts else ''}. The Kepler project itself lists it as a candidate in its final table."+(f" Here odd and even transits differ by {P(n, 'odd_even_sigma!', '.1')} times the error." if parts else ""))
        drift = next((c for c in (planets[n] or {}).get("checks", []) if c["what"] == "the listed period" and c["state"] == "DIFFERS"), None)    # tools/measure says OK too, if list and light agree
        if drift:
            text.insert(0, f"The listed period was wrong: {_clean_drift_why(drift['why'])}.")
        dm = ((planets[n] or {}).get("values", {}).get("depth_mean") or {})
        if signals[n]["verdict"] == "VALIDATED" and dm.get("err_plus") and dm["value"]/dm["err_plus"] < 15:
            if not seen_low_snr:
                seen_low_snr = True
                text.append("With the flicker of the star counted, its signal is less than 15 times the noise. There the authors of the method do not trust the FPP alone \\citep{Giacalone2021}, so it counts only together with the other rules.")
            else:
                text.append("With star flicker counted, its signal is also below 15 times the noise.")
        near = verdict.number(odds[n], "nfpp")
        part = lambda k, n=n: "less than 0.01" if verdict.number(odds[n], k) < 1e-4 else odds_mark(n, {}, f"fpp_{n} values.{k}.value", ".2")
        if signals[n]["verdict"] == "VALIDATED" and near is not None and near >= verdict.NFPP > (verdict.number(odds[n], "nfpp_plain") or 1):
            text.append(f"Known neighbours have {part('nfpp_plain')} per cent of the odds as TRICERATOPS counts them. It gives a faint star too little, and with that mended they have {part('nfpp')} per cent. The limit of 0.1 per cent was found with the first number. The FPP here has the second in it."+(f" Counted as one of several signals, like the FPP, the second is {odds_mark(n, signals[n], f'fpp_{n} values.nfpp.value', '.1' if shared(signals[n], near) >= 1e-3 else '.3')} per cent." if plain_mod.has_multi_factor(signals[n]) and shared(signals[n], near) >= 1e-5 else ""))
        if val(n, "planet_radius") and val(n, "planet_radius") >= verdict.RADIUS and (m_ := verdict.weighed(planets[n], star)[0]):
            ecc_text = (f"An eccentric 80 Jupiter-mass star would need $e \\ge {m_['e_hide']:.2f}$ to hide in these speeds (probability {100*m_['p_hide']:.2g} per cent under \\citealt{{Moe2017}}). " if m_.get("e_hide") is not None else f"No non-contact eccentric 80 Jupiter-mass star ($e \\le {m_['e_max']:.2f}$) hides in these speeds. ")
            if m_["limit"] >= verdict.HEAVY or m_["heavy"] >= verdict.FPP:
                band_text = (
                    rf"The NASA Exoplanet Archive includes companions below {verdict.MOST:.0f} Jupiter masses \citep{{Christiansen2025}}. "
                    rf"The IAU working definition places the brown dwarf boundary at {verdict.HEAVY:.0f} Jupiter masses \citep{{Lecavelier2022}}. "
                    r"The Extrasolar Planets Encyclopaedia first used a provisional ceiling of 25 Jupiter masses \citep{Schneider2011}. "
                    r"It now includes companions up to 60 Jupiter masses based on the mass-density relation \citep{Hatzes2015}. "
                    r"Between 13 and 30 Jupiter masses, catalogues can call the same companion a giant planet or a low-mass brown dwarf. "
                )
            else:
                band_text = (
                    rf"The chance of more than {verdict.HEAVY:.0f} Jupiter masses \citep{{Lecavelier2022}} is {100*m_['heavy']:.2g} per cent. "
                    rf"It would be {100*m_['sixth']:.2g} per cent if brown dwarfs were a sixth as common as planets \citep{{Csizmadia2015}}. "
                )
            import bulk
            coverage, _ = bulk.covering_exam(record, number=n, size=val(n, "planet_radius"), check_size=True)
            if coverage and signals[n]["verdict"] == "VALIDATED":
                text.append(plain_mod.GIANT_TERMS)
                text.append(plain_mod.giant_note(m_).replace("σ", r"$\sigma$"))
                text.append("I used the planet, brown dwarf and binary counts from my open candidate list as prior weights (15, 4 and 65).")
                text.append(rf"I used {m_['speeds']} velocities \citep{{Blomme2026}} and integrated over host mass uncertainty "
                            rf"and companion eccentricities \citep{{Carmichael2023}}. I combined this probability with the photometric false-positive probability. {ecc_text}{band_text}")
                said = " ".join([*text, *(r["text"] for r in results)])    # the exam is told once in the paper
                periods, giants = plain_mod.exam_periods(coverage), plain_mod.giant_exam([coverage])
                if f"({coverage['name']})" not in said and periods not in said:
                    text.append(periods)
                if giants not in said:
                    text.append(giants)
            else:
                text.append(f"A brown dwarf or a small star can be as large as this, so most studies validate nothing of this size without speeds of the star \\citep{{Giacalone2021,Mayo2018}}. A heavy body swings its star. I took the {m_['speeds']} valid single radial velocities of Gaia DR4 \\citep{{Blomme2026}} at the period and the time of the transits, as others did before me \\citep{{Binnenfeld2026,Semedo2026}}. On a circular orbit with the host star's mass at $+1\\sigma$, the velocities leave a $3\\sigma$ upper limit of {m_['limit']:.1f} Jupiter masses (below the {verdict.MOST:.0f} Jupiter-mass ceiling of the NASA Exoplanet Archive \\citealt{{Christiansen2025}}). Integrating over the host star's mass error with the planet, brown-dwarf, and binary shares measured on my open candidate list (15:4:65, own addition) and known companion eccentricities \\citep{{Carmichael2023}}, the chance of more than {verdict.MOST:.0f} Jupiter masses is {100*m_['above_30']:.2g} per cent, which I combine with the photometric false-positive probability. {ecc_text}{band_text}")
        if val(n, "own_times_largest"):
            text.append(f"The transits do not come evenly: they are up to {P(n, 'own_times_largest!', '.0')} minutes early or late. Another planet may pull on this one, which is not shown here.")
        if any(c["what"] == "star and transit in one fit" for c in (planets[n] or {}).get("checks", [])):
            text.append("On a circular orbit the length of the transit asks for another density than this star has. The orbit may be stretched, or the star is not quite what we think. The size of the planet follows from the star as it was measured.")
        two = val(n, "raw_minus_corrected_sigma")
        if two is not None and two > 2.5:
            text.append(f"The depths in the raw and in the corrected light curve differ by {P(n, 'raw_minus_corrected_sigma!', '.1')} times the error.")
        runs = [(k, d) for k, d in enumerate((odds[n] or {}).get("depends_on", [])) if d.get("kind") not in ("without evidence", "against the data") and d.get("fpp") is not None]
        if runs and max(d["fpp"] for _, d in runs) >= verdict.FPP:
            k, top = max(runs, key=lambda x: x[1]["fpp"])
            text.append(f"{COUNT[len(runs)].capitalize() if len(runs) < 9 else len(runs)} other run{' was' if len(runs) == 1 else 's were'} made with changed assumptions. The highest chance of another cause, {odds_mark(n, signals[n], f'fpp_{n} depends_on[{k}].fpp', '.2') if shared(signals[n], top['fpp']) >= tiny else 'still less than 0.01'} per cent, came with this change: {esc(top['what'])}."+(f" Taken alone it is @{{= 100*{{fpp_{n} depends_on[{k}].fpp}} .2}} per cent." if plain_mod.has_multi_factor(signals[n]) else ""))
        t3_n = plain_mod.three_odds(record, n, sv=signals[n])
        if signals[n]["verdict"] == "VALIDATED" and t3_n["orbits_only"]:
            text.append(plain_mod.orbits_sentence_star([label(n)]))
        for em in plain_mod.exominer_low_scores(record, n, period=val(n, "period")):
            text.append(plain_mod.exominer_sentence(label(n), em["score"]))
        alone_ = [falls(r) for x in signals[n].get("switched_off", []) if x["kind"] == "rule" and x["changes"] for r in signals[n]["rules"] if r["rule"] == x["off"]] if signals[n]["verdict"] == "CANDIDATE" else []
        if len(alone_) == 1:
            text.append(f"Only one rule stands between it and a validated planet: {esc(alone_[0])}.")
        for k, d in enumerate((odds[n] or {}).get("depends_on", [])):
            if d.get("kind") == "against the data" and " together" not in d["what"]:
                text.append(f"With {esc(d['what'])} it would be @{{= 100*{{fpp_{n} depends_on[{k}].fpp}} {'.2' if d['fpp'] < .1 else '.0'}}} per cent, but then the light curve fits far worse, so the data rule that out.")
        if text:
            results.append(dict(name=label(n), text=" ".join(text)))
    # ---- what is open
    thin = {n: sum(verdict.number(odds[n], k) or 0 for k in ("share_PTP", "share_DTP")) for n in alive if odds.get(n)}
    left = ["The size and the mass of what passes in front of the star."] if alive and not sized else [f"The {'masses and compositions' if len(alive) > 1 else 'mass and composition'}, which this work did not measure."] if alive else []
    if thin and max(thin.values()) > .03 and sized:
        left.append(f"Light of an unseen star in the same pixels. Up to {100*max(thin.values()):.0f} per cent of the odds are for a planet of this star beside such light, and then {'they are' if len(sized) > 1 else 'it is'} larger than given here.")
    once = {}
    for n in explain_+open_:
        weak_ = val(n, "period") is None
        if weak_:
            once.setdefault("It is too weak for a fit of its shape. So its size, its place among the stars and the chance of another cause were not worked out. More data would allow it.", []).append(n)
        for x in signals[n]["rules"]:
            if x["state"] != verdict.YES and not (weak_ and (x["state"] == verdict.OPEN or x["rule"].startswith(("no neighbour", "the lost light")))):
                more = ""
                if x["rule"].startswith("the star shows"):
                    speeds = [c for c in follow.get("checks", []) if str(c.get("what")).startswith("speeds of") and c.get("state") == "OK"]
                    more = "".join(f" The public {esc(c['what'][10:].split()[0])} spectra give {esc(c['why'])}, which speaks against it." for c in speeds[:2])
                once.setdefault(f"{falls(x).capitalize() if x['state'] == verdict.NO else 'Not tested: '+falls(x)}{reason(x['why'])}{''.join(' '+w for b, w in NEXT.items() if x['rule'].startswith(b))}{more}", []).append(n)
    not_done_by_what = {}
    for n in signals:
        for c in (planets[n] or {}).get("checks", []):
            if c["state"] == "NOT DONE" and val(n, "period") is not None and not re.search(HIDDEN, c["what"]):
                why_ = c["why"].split(",")[0].split(";")[0]
                not_done_by_what.setdefault(c["what"], []).append((n, why_))
    for what_nd, items_nd in not_done_by_what.items():
        merged = None
        if len(items_nd) > 1 and len({w for _, w in items_nd}) > 1:
            parts_nd = [f"{label(n)}: {esc(w)}" if w and len(w) < 70 else label(n) for n, w in items_nd]
            cand = f"Not done: {esc(what_nd)} ({'; '.join(parts_nd)})."
            if len(cand.split()) <= 24:
                merged = cand
        if merged is not None:
            once.setdefault(merged, list(signals))
        else:
            for n, why_ in items_nd:
                once.setdefault(f"Not done: {esc(what_nd)}{f' ({esc(why_)})' if why_ and len(why_) < 70 else ''}.", []).append(n)
    listed = verdict.read(record/"signals.json") or {}
    single = [str(r.get("name") or r["number"]) for r in (listed.get("signals", []) if isinstance(listed, dict) else listed) if r.get("number") and str(r["number"]).zfill(2) not in v["signals"] and not all(r.get(k) for k in ("period", "epoch", "duration_hours", "depth_ppm")) and not numbers]
    odd_orbit = [str(r.get("name") or r["number"]) for r in (listed.get("signals", []) if isinstance(listed, dict) else listed) if r.get("number") and str(r["number"]).zfill(2) not in v["signals"] and all(r.get(k) for k in ("period", "epoch", "duration_hours", "depth_ppm")) and not numbers
                 and not (r["duration_hours"]/24 < .3*r["period"] and r["depth_ppm"] < .36e6)]    # as pipe.sensible has it
    if isinstance(listed, dict) and not numbers:
        rest = {str(r["number"]).zfill(2): r for r in listed.get("signals", []) if r.get("number") and str(r["number"]).zfill(2) not in v["signals"] and r.get("period")}
        for n, (_, words_, papers) in others(record, set(rest), {n: r["period"] for n, r in rest.items()}).items():
            context += f" {label(n)}, also at this star, is already called {words_} by others"+(f" ({listing(paper(*x) for x in papers)})" if papers else "")+" and was not measured again."
    if alive and not any(i.get("contrast_curve") for i in follow.get("images", [])):
        once.setdefault("No sharp image with a stated limit is public; the odds count a possible close companion.", list(alive))
    if odd_orbit:
        once.setdefault(f"{listing(odd_orbit)} {'is' if len(odd_orbit) == 1 else 'are'} listed for this star too, but no body on the listed orbit could make a dip that long or that deep, so {'it was' if len(odd_orbit) == 1 else 'they were'} not measured.", list(signals))
    if single:
        once.setdefault(f"{listing(single)} {'is' if len(single) == 1 else 'are'} listed for this star too, but without a dip whose period and depth are known, so {'it was' if len(single) == 1 else 'they were'} not measured.", list(signals))
    unseen = [str(r.get("name") or r["number"]) for r in (listed.get("signals", []) if isinstance(listed, dict) else listed) if r.get("number") and (verdict.read(record/"steps.json") or {}).get(f"measure {str(r['number']).zfill(2)}", {}).get("state") == "UNSEEN"]
    if unseen and not numbers:
        once.setdefault(f"{listing(unseen)} {'is' if len(unseen) == 1 else 'are'} listed for this star too, but no transit of {'it' if len(unseen) == 1 else 'them'} was observed well enough to be measured.", list(signals))
    late = [n for n in alive if val(n, "own_times_largest")]
    if late:
        once.setdefault("Why the transits come early or late.", list(late))
    if bad:
        once.setdefault("What kind of pair the other star is.", list(bad))
    _, _, _, opt_sent = verdict.silent_optional(verdict.read(record/"prior.json"))
    if opt_sent:
        left.append(opt_sent)
    left += [x if not many or len(some) == len(signals) else f"{listing(map(label, some))}: {x}" for x, some in list(once.items())[:8]]
    if not any("TESS" in x for x in data):
        for i, item in enumerate(left):
            if re.search(r"\bTESS\b", item):
                left[i] = re.sub(r"\bTESS\b", "the Transiting Exoplanet Survey Satellite (TESS)", item, count=1)
                break
    checked = []
    here = [(n, s["elsewhere"]) for n, s in signals.items() if s.get("elsewhere")]
    pc = lambda n, path, x: f"@{{= 100*{{verdict signals.{n}.elsewhere.{path}}} .{0 if x >= .1 else 1 if x >= .01 else 2 if x >= 1e-3 else 3}}}" if x >= 1e-5 else "below 0.001"
    first = [(n, "less than 1" if "<" in x["in_2021"]["fpp"] else f"@{{= 100*{{verdict signals.{n}.elsewhere.in_2021.fpp}} .0}}") for n, x in here if x.get("in_2021")]
    auto = [(n, x) for n, x in here if x.get("ours") is not None]
    names_ = lambda ns: f" ({listing(map(label, ns))})" if many else ""
    if first:
        checked.append(f"Odds of the authors of the method in 2021, with far fewer data: {listing(v for _, v in first)} per cent{names_([n for n, _ in first])} \\citep{{Giacalone2021}}.")
    if auto:
        bare = [x for _, x in auto if not x["with_image"] and x.get("ours_without_images") is not None]
        other = list(dict.fromkeys(x["why"] for _, x in auto if x["why"] and not x["why"].startswith("it had no sharp image")))
        checked.append(f"Odds in the open catalogue auto-fpp (\\url{{https://auto-fpp.com}}): {listing(pc(n, 'fpp', x['fpp']) for n, x in auto)} per cent{names_([n for n, _ in auto])}"+(f", without a sharp image. Without images we get {listing(pc(n, 'ours_without_images', x['ours_without_images']) for n, x in auto)}" if len(bare) == len(auto) else "")+"."+"".join(f" The difference: {esc(w)}." for w in other[:2]))
    figures = []
    drawn = [n for n in signals if (record/f"planet_{n}_fold.csv").is_file()][:4]
    if drawn:
        figures.append(dict(caption=("The transits of each planet on top of each other." if len(drawn) > 1 else "All transits on top of each other.")+" Dots are means with their errors, the line is the fitted model.",
                            spec=dict(file="fig1_transits", columns=min(2, len(drawn)), height=2.0 if len(drawn) > 2 else 2.8, panels=[dict(title=label(n), x="Hours from mid-transit", y="Relative flux (ppm)", marks=[
                                dict(kind="points", x=f"planet_{n}_fold hours", y=f"planet_{n}_fold flux_ppm", err=f"planet_{n}_fold err_ppm", label="Means"), dict(kind="line", x=f"planet_{n}_model hours", y=f"planet_{n}_model flux_ppm", label="Model")]) for n in drawn])))
    chart = switched_chart(signals, label)
    if chart:
        figures.append(chart)
        results.append(dict(name="What it depends on", text=depends(signals, label)))
    noun = lambda some, one: one if len(some) == 1 else one+"s"
    askully_checks = plain_mod.parse_askully_checks(own.settings().get("askully_checks"))
    head = headline(name, label, good, explain_+open_, bad, {n: val(n, "planet_radius") if n not in loose else None for n in signals}, {n: None if n in loose_ else val(n, "period") for n in signals}, {n: None if n in loose_ else val(n, "insolation") for n in signals}, teff, verdict.number(star, "star_logg"), verdict.number(star, "star_distance"))
    page_ = dict(title=head, date=date or datetime.date.today().strftime("%-d %B %Y"), repository=repository or "https://github.com/OWNER/"+name.lower().replace(" ", "-"), context=context, question=question, finding=" ".join(say), evidence=evidence[:5] or ["The tests in the table and below."],
                data=data, method=method(star, planets, list(odds.values()), any((p or {}).get("images") or val(n, "offset") is not None for n, p in planets.items())), table=dict(caption="What was measured, and what the rules say.", head=["", *map(label, signals)], rows=rows), tests=dict(caption=r"The rules. The limits for transits, signal, second dip, odds, size and companions are those of published validations \citep{Giacalone2021,Collier2026,Mistry2023"+(",delSer2022" if any("Kepler and K2" in r["why"] for s in signals.values() for r in s["rules"]) else "")+"}, the others are our own. Bold: does not hold.", head=["", "Limit", *map(label, signals)], rows=tested(signals, planets, odds)), results=results, figures=figures, checked=checked, open=left or ["What else could make such a dip and was not thought of."], caveat="" if alive or not all(any(r["another_cause"] and not r["rule"].startswith(("the chance of", "the part of")) for r in signals[n]["rules"]) for n in bad) else "This rests on where and how the light is lost, and not on odds. The work has not been reviewed by scientists for a journal.", ai=AI, author_checked=[], askully_checks=askully_checks,
                reproduce=[r"\texttt{program/tools/pipe} rebuilds the record from public archives; \texttt{program/tools/again} checks all numbers from the record."])
    if any(plain_mod.GIANT_TERMS in row["text"] for row in results):
        # Only change author prose. Keep names, links, data keys and plot specifications intact.
        page_["context"] = context.replace("we found", "I found").replace("ourselves", "myself")
        page_["finding"] = page_["finding"].replace("we know", "I know").replace("than ours", "than mine")
        page_["evidence"] = [s.replace("than ours", "than mine").replace("our odds", "my odds") for s in page_["evidence"]]
        for row in results:
            row["text"] = row["text"].replace("we think", "I think").replace("our limit", "my limit")
        page_["checked"] = [s.replace("we get", "I get") for s in checked]
        page_["tests"]["caption"] = page_["tests"]["caption"].replace("our own", "my own")
    return page_


def held(words):
    """What a writer may not lose or add: marks, numbers, names of stars, and every no and not."""
    text = " ".join(json.dumps(words[k], ensure_ascii=False) for k in ("context", "question", "finding", "evidence"))
    marks = re.findall(r"@\{(?:[^{}]|\{[^{}]*\})*\}", text)
    bare = re.sub(r"@\{(?:[^{}]|\{[^{}]*\})*\}", " ", text)
    return dict(marks=sorted(marks), numbers=sorted(re.findall(r"(?<![\w.])\d+(?:\.\d+)?", bare)), denials=len(re.findall(r"(?i)\b(?:not|no|never|without|cannot)\b", bare)), cites=sorted(set(re.findall(r"\\cite[pt]?(?:\[[^\]]*\])*\{([^}]*)\}", bare))))


def compare(own, changed):
    """What a writer changed beyond the wording."""
    out = [f"{k} was changed. Only context, question, finding and evidence may be" for k in own if k not in ("context", "question", "finding", "evidence", "title", "author_checked", "askully_checks", "repository", "date") and own[k] != changed.get(k)]
    a, b = held(own), held(changed)
    for k in ("marks", "numbers"):
        out += [f"gone: {x}" for x in sorted(set(a[k])-set(b[k]))]+[f"new and not from the record: {x}" for x in sorted(set(b[k])-set(a[k]))]
    if b["denials"] < a["denials"]:
        out.append(f"{a['denials']-b['denials']} fewer words like not, no and without: a denial may be lost")
    out += [f"new citation: {x}" for x in b["cites"] if x not in a["cites"]]
    return out


def write(record, new):
    """The program's text, and the one that is used. What a writer smoothed stays as long as it still says what the record says. If not, it is put aside and named."""
    first, now, aside = (Path(record)/n for n in ("words.program.json", "words.json", "words.put_aside.json"))
    edited = json.loads(now.read_text()) if now.is_file() and first.is_file() and now.read_text() != first.read_text() else None
    text = json.dumps(new, indent=1, ensure_ascii=False)+"\n"
    first.write_text(text)
    if edited:
        # Only the four fields and what the author checked are a writer's. Everything else follows the record.
        kept = dict(new, **{k: edited[k] for k in ("context", "question", "finding", "evidence", "title", "author_checked", "askully_checks", "repository", "date") if k in edited})
        if not compare(new, kept):
            now.write_text(json.dumps(kept, indent=1, ensure_ascii=False)+"\n")
            return f"{now}: the writer's wording was kept"
        aside.write_text(json.dumps(edited, indent=1, ensure_ascii=False)+"\n")
        now.write_text(text)
        return f"{now}: the record changed, so the writer's wording no longer fits. It is in {aside.name}"
    now.write_text(text)
    return str(now)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("record", type=Path)
    ap.add_argument("numbers", nargs="*")
    ap.add_argument("--repository", default="")
    ap.add_argument("--date")
    ap.add_argument("--check", action="store_true", help="hold a changed words.json against words.program.json")
    a = ap.parse_args()
    try:
        first, now = a.record/"words.program.json", a.record/"words.json"
        if a.check:
            wrong = compare(json.loads(first.read_text()), json.loads(now.read_text()))
            print("ONLY THE WORDING CHANGED" if not wrong else "\n".join(wrong))
            return int(bool(wrong))
        print(write(a.record, compose(a.record, a.numbers, a.repository, a.date)))
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
