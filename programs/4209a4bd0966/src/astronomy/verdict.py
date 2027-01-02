"""What is this signal? Fixed rules decide, from the record alone. No model takes part, and no word of a paper counts.

  tools/verdict RECORD [NN ...]      writes verdict.json and prints every reason

  VALIDATED        every rule below holds
  CANDIDATE        nothing speaks against a planet, but at least one rule does not hold or could not be tested. The reasons are named
  FALSE POSITIVE   the record shows another cause
  UNDECIDED        a step is missing, or an archive has not answered yet, so nothing can be said. It is asked again

A test that was not done never counts as passed. That is the difference to a list that a person ticks off.
"""
import argparse
import copy
import csv
import datetime
import functools
import hashlib
import json
import math
from pathlib import Path
import random
import re
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
import seal
if __name__ == "__main__":
    seal.off_line()
import answer
from core import need
import beats
import kepler_noise
import rulebook
import companion_numbers
import image_rights
import speeds

# The limits are those of published validations, no stricter and no looser.
# FPP, NFPP, size: Giacalone et al. (2021), Collier et al. (2026). Above 8 Earth radii a brown dwarf or a small star has the same size.
# A size counts if it is more than three times its error (Collier et al.). Signal: Collier et al. (2026) ask for 7. Giacalone et al. (2021) found the FPP less reliable below 15, and validated planets at 5.8 and 11.0 all the same.
# High cadence: 2 minutes worked for Giacalone et al. (2021), 30 minutes did not. Three transits: Mistry et al. (2023). Odd against even, offset, second eclipse: 3 sigma.
# No condition, because no published validation asks for it: a sharp image (Collier et al. validate 12 planets without one), a result that holds under every changed assumption,
# and a neighbour that is excluded by itself, if the odds count it and stay below the limit. All of this is told beside the verdict.
FPP, NFPP, SNR, CADENCE, RADIUS = .015, .001, 7., 600., 8.
# The odds of TRICERATOPS begin with a signal and its period, and ask what makes it. Whether the signal is real and has this period is a question of its own, with the limit that published work has for false alarms of the light (Burke et al. 2019, section 7).
# The two chances are not added, for no published work does.
PERIOD = .01
# The signal over the noise is counted as those who set the limit of 7 count it: the depth over its formal error (Collier et al. 2026, section 4.1.2). A star that flickers can reach that without any transit (TOI-691.02: 25
# that way and 1 with the flicker, measured after Pont et al. 2006). Until 28 December 2026 5 had to be left with the flicker, which nobody published asks. It is told, and what flickers without a clock is stopped by the
# rule on the period. 30 minutes are too slow for TESS, say the authors of the method. For Kepler and K2, which see far more, planets were validated with them (del Ser et al. 2022).
# Who searches a star for years of light tries millions of periods, and the noise of the star makes some of them look good. So a signal that nobody but us has listed needs the 7 with the flicker too, as the
# search of the Kepler mission asked it of its own (7.1, with the noise as measured).
RARE = .0027    # 3 sigma
# Kepler saturation limit: Bryson et al. (2013, PASP 125, 889, section 5) state that stars brighter than Kp ~ 11.5 saturate Kepler pixels and cannot give reliable difference-image centroids.
FULL_KEPLER = 11.5
# Kepler centroid localisation threshold: Kass & Raftery (1995, JASA 90, 773, section 3.2 p. 777 & section 4.1.3 Eq. 9).
# Comparing a fixed Gaia catalogue star H1 (d1 = 0 free parameters) against the unlocalized uniform disk H0 (d0 = 0 free parameters) gives an exact twice-log Bayes factor 2 ln B10 = 2*(max ln L - null_ln) with d1 - d0 = 0; 2 ln B10 < 2 is "not worth more than a bare mention".
KEPLER_MIN_GAIN = 2.0
# Signals of a star that has several are seldom false. Guerrero et al. (2021), the catalogue of the TESS project, count that as a factor of 20 for all signals that SPOC found, and of 54 for those
# below 6 Earth radii. Lissauer et al. (2012) had 25 for two and 50 for three and more, and Dransfield et al. (2022) validated TOI-282 with that. The two of Guerrero et al. are used here, each for its
# own signals: 54 if this one and a sound partner are smaller than 6 Earth radii, 20 for all others.
# Guerrero et al. do not want it for signals that only QLP found, because that search takes in giants and other stars that suit no transit, nor for crowded places like the plane of the Milky Way.
# So here the star has to be no giant, and the signal has to be measured in the light curves of the mission itself, with every rule that asks for a signal. Who saw it first does not matter:
# Dransfield et al. found the third planet of TOI-282 by themselves and validated it with this argument.
# Near the plane they ask for caution, because several false signals can fall into one pixel. How near nobody says: 10 degrees is our choice. There the images have to show for both signals that the light
# is lost at the star and that no neighbour is left, and never more than 20 is taken.
FAMILY, SMALL_FAMILY, SMALL, PLANE = 20., 54., 6., 10.
# One word in one place, worked out by the program and never typed: marks signals failing FPP alone (or also NFPP) that would pass with candidate partner(s).
SEVERAL_CANDIDATES = "several candidates together"
TO_BE_LOOKED_AT = "to be looked at by a person"
FAMILY_RULE_VERSION = "confirmed-only-r8"
DENSITY = 3.    # an orbit with an eccentricity of 0.35 can change the density that a transit asks for by so much
YES, NO, OPEN, EXPLAIN = "HOLDS", "DOES NOT HOLD", "NOT TESTED", "TO BE EXPLAINED"

# Refereed vetting/validation tables whose FPP, NFPP, or equal score is checked against ours (Card 69).
# Each entry: table_id -> (paper citation, method, [(column, kind, limit)]).
# method: "triceratops" (may be answered by our additions); "vespa" or "neural" (a person reads).
# The question is whether others' odds agree with ours, so their number is held against the same limit as ours. A paper's own, stricter
# bar for calling a planet validated (0.01 or 0.001 with vespa) says nothing against a planet that misses it by a little.
# A score is no chance of a false positive. The classifier calls a signal a planet candidate above 0.5, its "standard classification
# threshold" (Valizadegan et al. 2022, arXiv:2111.10009, sections 4 and 6; 2023, arXiv:2305.02470, asks for more than 0.5 as well).
# 0.99 is its bar for validating a planet by the score alone.
REFEREED_ODDS = {
    "J/AJ/161/24/table7": ("Giacalone et al. 2021", "triceratops", [("FPP", "fpp", FPP), ("NFPP", "nfpp", NFPP)]),
    "J/AJ/170/280/table4": ("Kunimoto et al. 2025", "triceratops", [("FPP", "fpp", FPP), ("NFPP", "nfpp", NFPP)]),
    "J/AJ/170/287/table14": ("Valizadegan et al. 2025", "neural", [("EScore", "score", .5)]),
    "J/AJ/170/287/table16": ("Valizadegan et al. 2025", "neural", [("EScore", "score", .5)]),
    "J/ApJ/822/86/table6": ("Morton et al. 2016", "vespa", [("FPP", "fpp", FPP)]),
    "J/AJ/166/28/table9": ("Valizadegan et al. 2023", "neural", [("Score2", "score", .5)]),
    "J/AJ/166/28/table11": ("Valizadegan et al. 2023", "neural", [("Score2", "score", .5)]),
    "J/AJ/166/28/table13": ("Valizadegan et al. 2023", "neural", [("Score2", "score", .5)]),
    "J/ApJS/226/7/table8": ("Crossfield et al. 2016", "vespa", [("FPP", "fpp", FPP)]),
    "J/ApJS/226/7/table9": ("Crossfield et al. 2016", "vespa", [("FPP", "fpp", FPP)]),
    "J/AJ/155/136/Planets": ("Mayo et al. 2018", "vespa", [("FPP", "fpp", FPP)]),
    "J/AJ/156/78/table5": ("Livingston et al. 2018a", "vespa", [("FPP", "fpp", FPP)]),
    "J/AJ/156/78/vespa": ("Livingston et al. 2018a", "vespa", [("FPP", "fpp", FPP)]),
    "J/AJ/156/277/table23": ("Livingston et al. 2018b", "vespa", [("FPP3", "fpp", FPP), ("FPP2", "fpp", FPP)]),
}


def refereed_absence(doc, nn):
    try:
        result = answer.Answer(**doc["absent"][str(nn).zfill(2)])
        if result.state == "NOTHING" and any(
                s["id"] == "viz_odds/index.sqlite" and s.get("signal") == str(nn).zfill(2)
                and s.get("tables") == sorted(REFEREED_ODDS) for s in result.value):
            return result
    except (KeyError, ValueError, TypeError):
        pass
    return answer.UNKNOWN(f"refereed_odds.json: no verified table search for signal {nn}")


def refereed_odds(prior, mine, refereed=None, number_=None):
    """Published FPP, NFPP, or equal scores from refereed vetting tables for this signal.

    Reads both prior.json hits and structured entries in record/refereed_odds.json so
    old (prior_old.json) and new (prior.json) planets use the same rule."""
    seen = {}
    pad = str(number_).zfill(2) if number_ is not None and str(number_).strip() else ""
    if isinstance(refereed, dict):
        for e in refereed.get("entries") or ():
            if not isinstance(e, dict):
                continue
            sig = str(e.get("signal") or "").zfill(2) if e.get("signal") else ""
            if pad and sig and sig != pad:
                continue
            table = str(e.get("table") or "").removesuffix(".tsv")
            if table not in REFEREED_ODDS:
                continue
            paper, method, specs = REFEREED_ODDS[table]
            raw_vals = e.get("values") if isinstance(e.get("values"), dict) else {}
            vals, above_fpp, above_nfpp, parts = {}, False, False, []
            for col, kind, limit in specs:
                rv = raw_vals.get(col)
                if rv is None:
                    continue
                if isinstance(rv, (list, tuple)) and len(rv) >= 2:
                    v, lt = _float(rv[0]), bool(rv[1])
                else:
                    v, lt = _float(rv), False
                if v is None:
                    continue
                vals[col] = (v, lt)
                parts.append(f"{col} {'<' if lt else ''}{v:g} (limit {limit:g})")
                if kind == "fpp" and not lt and v >= limit:
                    above_fpp = True
                elif kind == "nfpp" and not lt and v >= limit:
                    above_nfpp = True
                elif kind == "score" and v < limit:
                    above_fpp = True
            if not parts:
                continue
            entry = dict(
                table=table, paper=paper, method=method, values=vals,
                above=above_fpp or above_nfpp, above_fpp=above_fpp, above_nfpp=above_nfpp,
                date=e.get("date") or "", light=e.get("light") or "",
                text=f"{paper} ({table}) {', '.join(parts)}",
            )
            if table not in seen or (entry["above"] and not seen[table]["above"]):
                seen[table] = entry
    for h in (prior or {}).get("hits") or []:
        if h.get("own_work") or not mine(h):
            continue
        says = str(h.get("says") or "")
        part = str(h.get("part") or "").removesuffix(".tsv")
        hid = str(h.get("id") or "")
        table = next((t for t in REFEREED_ODDS if t in says or t == part or hid.startswith(t)), None)
        if not table:
            continue
        paper, method, specs = REFEREED_ODDS[table]
        data = h.get("data") if isinstance(h.get("data"), dict) else {}
        vals, above_fpp, above_nfpp, parts = {}, False, False, []
        for col, kind, limit in specs:
            raw = data.get(col)
            lt = str(data.get("l_"+col) or "").strip() == "<"
            if raw is None or str(raw).strip() == "":
                m = re.search(rf"(?<![A-Za-z0-9_]){re.escape(col)}\s+(<?)\s*([0-9.eE+-]+)", says)
                if not m:
                    continue
                lt, raw = m[1] == "<", m[2]
            v = _float(raw)
            if v is None:
                continue
            vals[col] = (v, lt)
            parts.append(f"{col} {'<' if lt else ''}{v:g} (limit {limit:g})")
            if kind == "fpp" and not lt and v >= limit:
                above_fpp = True
            elif kind == "nfpp" and not lt and v >= limit:
                above_nfpp = True
            elif kind == "score" and v < limit:
                above_fpp = True
        if not parts:
            continue
        entry = dict(table=table, paper=paper, method=method, values=vals, above=above_fpp or above_nfpp, above_fpp=above_fpp, above_nfpp=above_nfpp, text=f"{paper} ({table}) {', '.join(parts)}")
        if table not in seen or (entry["above"] and not seen[table]["above"]):
            seen[table] = entry
    return list(seen.values())


# Our additions on top of public TRICERATOPS alone: (depends_on key, plain label for paper & rules).
ADDITION_RUNS = (
    ("without what Gaia excludes", "Gaia DR3/DR4 unseen-companion limits"),
    ("all neighbours left in", "pixel-level exclusion of neighbouring stars"),
    ("colours of the original", "band-specific companion colours"),
)


def _explained_by_additions(other, fpp, bare, mean, near, family):
    """Auto-answer TO BE EXPLAINED ONLY when the other number comes from published TRICERATOPS odds (never VESPA or a neural network), AND (a) public TRICERATOPS alone exceeds the limit and (b) our additions bring it below."""
    if other.get("method") != "triceratops" or mean is None or near is None or mean >= FPP or near >= NFPP or not fpp:
        return None, ""
    need_fpp, need_nfpp = bool(other.get("above_fpp")), bool(other.get("above_nfpp"))
    if not (need_fpp or need_nfpp):
        return None, ""
    fpp_hits, nfpp_hits = [], []
    by_what = {d.get("what"): d for d in (fpp.get("depends_on") or []) if isinstance(d, dict)}
    for key, label in ADDITION_RUNS:
        if other.get("method") == "vespa" and key == "all neighbours left in":
            continue
        d = by_what.get(key)
        if not d:
            continue
        df = shared(d["fpp_plain"] if d.get("fpp_plain") is not None else d.get("fpp"), family)
        dn = d["nfpp_plain"] if d.get("nfpp_plain") is not None else d.get("nfpp")
        if df is not None and df >= FPP:
            fpp_hits.append((label, f"FPP {df:.2g}"))
        if dn is not None and dn >= NFPP:
            nfpp_hits.append((label, f"NFPP {dn:.2g}"))
    rv = number(fpp, "fpp_with_a_pair_of_stars")
    if rv is not None and shared(rv, family) >= FPP:
        fpp_hits.append(("Gaia radial-velocity scatter ruling out an eclipsing pair", f"FPP {shared(rv, family):.2g}"))
    if family and family.get("factor") and bare[0] is not None and bare[0] >= FPP:
        fpp_hits.append(("multi-planet multiplicity factor (Guerrero et al. 2021)", f"FPP {bare[0]:.2g}"))
    if (need_fpp and not fpp_hits) or (need_nfpp and not nfpp_hits):
        return None, ""
    chosen = (fpp_hits if need_fpp else [])+(nfpp_hits if need_nfpp else [])
    return list(dict.fromkeys(k for k, _ in chosen)), "; ".join(dict.fromkeys(f"{k} -> {v}" for k, v in chosen))


def explained_odds(folder, n):
    """Settled reasons for differences against others' refereed odds, written into the record by a person or a card (never auto-generated)."""
    folder = Path(folder)
    out = []
    for name in (f"odds_explained_{n}.json", "odds_explained.json"):
        d = read(folder/name)
        items = d if isinstance(d, list) else (d.get("explanations") or [d]) if isinstance(d, dict) else []
        for x in items:
            if isinstance(x, dict) and (not x.get("signal") or str(x["signal"]).zfill(2) == str(n).zfill(2)):
                out.append(x)
    return out


def _is_explained(other, explained):
    """True entry if a person or card settled the difference for this refereed source; never accepts empty or automatic entries."""
    for e in explained or ():
        by, reason = str(e.get("by") or "").strip(), str(e.get("reason") or "").strip()
        if not by or not reason or re.fullmatch(r"(?i)auto|automatic|verdict(?:\.py)?|self|program", by):
            continue
        if e.get("status") == "unexplained":    # refereed.py looked, and the record does not show why
            continue
        src = str(e.get("source") or e.get("table") or e.get("paper") or "").strip()
        if not src or src in (other["table"], other["paper"]) or other["table"].startswith(src) or src in other["paper"]:
            return dict(by=by, reason=reason, status=str(e.get("status") or "explained").strip())
    return None


def read(path):
    return json.loads(seal.using(path).read_text()) if path.is_file() else None


def number(r, name):
    v = (r or {}).get("values", {}).get(name)
    v = v.get("value") if isinstance(v, dict) else v
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v else None


def check(r, pattern):
    """The state of the first check whose name fits, and why."""
    c = next((c for c in (r or {}).get("checks", []) if re.search(pattern, c["what"])), None)
    return (c["state"], c.get("why") or "") if c else (None, "")


def _flux_budget(neighbour):
    """Pure flux-conservation exclusion: a neighbour whose whole light in the aperture is less than the dip takes (Giacalone et al. 2021, section 2.1). Holds without difference-image pixels."""
    return isinstance(neighbour, dict) and neighbour.get("verdict") == "EXCLUDED" and str(neighbour.get("why") or "").startswith("its whole light is less than the signal takes")


def pixel_evidence(planet=None, *, sources=None, best=None, need_best=False, full=None, sectors=None, null_ln=None, min_gain=None, zero_ln=None, neighbour=None, by=None, no_star_there=None):
    """One principle for pixels (asked by where.py, measure.py, verdict.py and fpp.py):
    a neighbour is EXCLUDED only by positive evidence that was measured for that neighbour;
    if the pixel evidence as a whole carries no information (absent, saturated, non-finite,
    equal across stars, equal to the no-signal null within 1e-9, below min_gain, or the best
    place fits no catalogue star), difference-image pixel evidence is NOT DECIDED and cannot
    exclude a neighbour or weight the odds. Pure flux-budget arithmetic ("its whole light is
    less than the signal takes", Giacalone et al. 2021 section 2.1) still holds unless the
    pixels are saturated with no usable sector or quarter. An unsaturated Kepler star with a
    close unresolved companion still carries usable centroid evidence against far neighbours.
    Returns dict(usable=bool, can_exclude=bool, arithmetic=bool, word=str, why=str)."""
    checks = (planet or {}).get("checks") or []
    chk_who = next((c for c in checks if re.search(r"^which star loses the light$", str(c.get("what") or ""))), None)
    chk_place = next((c for c in checks if re.search(r"the lost light comes from the star", str(c.get("what") or ""))), None)
    meas_who = (chk_who.get("measured") or {}) if isinstance(chk_who, dict) and isinstance(chk_who.get("measured"), dict) else {}
    meas_place = (chk_place.get("measured") or {}) if isinstance(chk_place, dict) and isinstance(chk_place.get("measured"), dict) else {}
    word_who = ((chk_who.get("why") or "").split(":")[0]) if chk_who else ""
    who_why = (chk_who.get("why") or "") if chk_who else ""
    place_why = (chk_place.get("why") or "") if chk_place else ""
    srcs = sources if sources is not None else ((planet or {}).get("sources") if planet is not None else None)
    is_full = bool(full) if full is not None else bool(meas_who.get("full") or meas_place.get("full") or "too bright for the chip" in place_why or "fills its pixels" in place_why)
    n_sec = sectors if sectors is not None else meas_who.get("sectors")
    fits_none = (bool(no_star_there) if no_star_there is not None else bool(meas_who.get("no_star_there") or "fits none of them" in who_why)) and word_who != "OTHER STAR"
    usable, why = True, ""
    if is_full and not n_sec:
        usable, why = False, "saturated pixels with no usable sector or quarter"
    elif fits_none:
        usable, why = False, "the place where the light is lost fits no catalogue star"
    elif chk_who and (meas_who.get("usable") is False or (chk_who.get("state") == "NOT DONE" and word_who in ("ON TARGET", "OTHER STAR"))):
        usable, why = False, "pixel evidence is not usable"
    elif chk_place and (meas_place.get("usable") is False or (chk_place.get("state") == "NOT DONE" and is_full)):
        usable, why = False, "pixel place is not usable"
    elif need_best and (not isinstance(best, dict) or not isinstance(best.get("ln_like"), (int, float)) or isinstance(best.get("ln_like"), bool) or not math.isfinite(best["ln_like"])):
        usable, why = False, "no finite best pixel place"
    elif isinstance(srcs, list):
        lns = [r.get("ln_like") for r in srcs]
        if not srcs or not any(r.get("target") for r in srcs):
            usable, why = False, "no target in pixel sources"
        elif any(not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x) for x in lns):
            usable, why = False, "non-finite pixel likelihood"
        elif all(x == 0 for x in lns) or (len(lns) > 1 and max(lns)-min(lns) <= 1e-9):
            usable, why = False, "no difference in pixel likelihood between stars"
        elif zero_ln is not None and math.isfinite(zero_ln) and all(abs(x-zero_ln) <= 1e-9 for x in lns):
            usable, why = False, "pixel likelihood equals the no-signal null"
        elif null_ln is not None and min_gain is not None and 2.*(max(lns)-null_ln) < min_gain:
            usable, why = False, f"localisation gain 2*(max ln - null ln) below {min_gain:.2f}"
    elif chk_who and word_who == "NOT DECIDED" and srcs is None:
        usable, why = False, "pixel evidence as a whole is NOT DECIDED"
    arith = _flux_budget(neighbour)
    if isinstance(neighbour, dict):
        if neighbour.get("verdict") != "EXCLUDED":
            can_exclude = False
        elif arith and not (is_full and not n_sec):
            can_exclude = True
        else:
            can_exclude = usable
    else:
        can_exclude = usable
    word = "NOT DECIDED" if not usable else word_who
    return dict(usable=usable, can_exclude=can_exclude, arithmetic=arith, word=word, why=why)


def measured_times(planet):
    """Hide search-window endpoints from consumers of individual transit times.
    Keep the expected clock, depths and legacy rows without a timing flag."""
    rows = (planet or {}).get("transits") or []
    if not any(t.get("timed") is False for t in rows):
        return planet
    values = dict(planet.get("values") or {})
    clean = []
    for t in rows:
        if t.get("timed") is False:
            prefix = f"transit_{t.get('n')}".replace("-", "minus_")
            for suffix in ("_late", "_time"):
                values.pop(prefix+suffix, None)
            t = {k: v for k, v in t.items() if k != "time_bjd" and not k.startswith("late_")}
        clean.append(t)
    return dict(planet, values=values, transits=clean)


PERIOD_BASIS = "from all the light, also the partly watched dips"


def settled_error(planet, fpp, settlement, number_):
    """Resolve a conflict with the kept transits only for an agreed whole-light clock.
    The fitted period's error is directional. Never substitute a fractional tolerance."""
    if not any((number(r, "periods_left") or 0) > 1 for r in (planet, fpp)):
        return None
    s = ((settlement or {}).get("signals") or {}).get(number_) or {}
    if s.get("state") != "SETTLED" or s.get("agreed") is not True:
        return None
    error, q = _finite(s.get("error")), _finite(s.get("period"))
    p = _finite(number(planet, "period"))
    if error is None or not 0 <= error < PERIOD or not p or p <= 0 or not q or q <= 0:
        return None
    fit = planet["values"]["period"]
    if p == q:
        return error
    width = _finite(fit.get("err_minus" if q < p else "err_plus")) if isinstance(fit, dict) else None
    if width is not None and width >= 0 and p-width <= q <= p+width:
        return error
    return None


def period_answer(planet, fpp, prior=None, number_="", settlement=None):
    """Return the whole-light error if it resolves competing periods, else the old alternatives."""
    error = settled_error(planet, fpp, settlement, number_)
    if error is not None:
        return error, None
    return None, _alternatives(planet, fpp, prior, number_)


def open_period(planet, fpp, prior=None, number_="", settlement=None):
    return period_answer(planet, fpp, prior, number_, settlement)[1]


def _alternatives(planet, fpp, prior, number_):
    """A planet seen in two or three transits, of which several periods fit: how many, the one to name, and where that stands in the record (NN for the number). None if the period is settled. The likeliest is the
    shortest (Kipping 2018), unless others have settled the planet with one of the longer ones: TOI-2443 b goes round in 15.7 days, and our two transits alone would allow half of that. No table and no headline may
    print one of them as if it were known: that of TOI-4185.02 stood there as 36.617833 +- 0.0002 days, and had less than half of the chance."""
    for name, r in (("fpp", fpp), ("planet", planet)):
        n = number(r, "periods_left")
        if n is None:
            continue
        if n < 2:
            return None
        some = [x["period_d"] for x in r.get("periods") or []]
        k = next((k for h in (prior or {}).get("hits", []) if h.get("what") in ("CONFIRMED", "VALIDATED") and h.get("signal") == "this" and (not number_ or not h.get("planets") or number_ in h["planets"]) and not h.get("own_work") and isinstance(h.get("period"), (int, float)) for k, p in enumerate(some) if abs(h["period"]/p-1) < .003), 0)
        return dict(count=int(n), period=some[k] if some else number(r, "period_shortest"), said=k > 0, mark=f"{name}_NN "+(f"periods[{k}].period_d" if some else "values.period_shortest.value"))
    return None


SPECTRA = {"ESO", "DACE", "CADC", "TNG", "SOPHIE", "ELODIE", "Gemini", "Keck Observatory Archive", "NEID"}    # archives of observations. What they lack or hold says nothing about whether somebody has settled a planet
GAIA = 1.5    # arcsec from which on Gaia sees a second star. Such a star is a neighbour, and the images of the telescope have to exclude it


HEAVY = 13.    # Jupiter masses. From here on it burns deuterium, and many call it a brown dwarf. Told, not decided by
MOST = 30.    # Jupiter masses, the largest planet of the NASA Exoplanet Archive (Christiansen et al. 2025, section 2.1.1, and its page on criteria). The owner's order of 28 December 2026: where accepted practice differs, its least strict form
LOST = "the clock of the dips can be off"
NO_MASS_ERR = "the error of the star's mass is not known"
CLOCK = .05    # part of an orbit. From here on three errors of the clock are more than half of the way from no swing to all of it


def swings(planet, star):
    """The swing of the star in Gaia's single speeds on the clock of the dips: ((K, its error, how many speeds, how far the clock can be off) or None, why the speeds speak against a planet, or nothing).
    A planet moves the star little and in step with the dips. What moves it against them or across them is another body or a wrong period, and then these speeds limit no mass. Before 28 December 2026 a star that swings against
    the clock was taken for one that stands still, for the swing was cut off at nothing: the wider it swung, the lower was the limit."""
    period, epoch = number(planet, "period"), number(planet, "epoch")
    rows = (planet or {}).get("speeds") or []
    if not (period and epoch and rows):
        return None, (planet or {}).get("speeds_say_nothing") or ""
    err = lambda k: max((planet["values"].get(k) or {}).get(x) or 0 for x in ("err_plus", "err_minus"))
    off = speeds.off(rows, epoch, period, err("epoch"), err("period"))
    if off > CLOCK:
        return None, f"{LOST} by {off:.2f} of an orbit at the days of Gaia"
    all_ = [x for x in (speeds.swing(rows, period, epoch+k*off*period) for k in (0, -3, -2, -1, 1, 2, 3)) if x]    # the clock can be off by some minutes at the days of Gaia: the swing counts that allows most within three errors
    if not all_:
        return None, "the speeds were all taken at one phase of the orbit"
    k, e, _, n = max(all_, key=lambda x: max(x[0], 0)+3*x[1])
    against, across = [], speeds.across(rows, period, epoch)
    if max(x[0]+3*x[1] for x in all_) < 0:
        against.append(f"the speeds of the star swing against the clock of the dips, by {-k:.1f} km/s")
    wide, twice = speeds.loose(speeds.swing(rows, period, epoch)[2], n-2), speeds.swing(rows, 2*period, epoch)
    if wide > 3:    # five of the six stars that a first test took for the hosts of planets moved a lot, but not on the listed clock
        against.append(f"the speeds of the star scatter more than their errors allow, by {wide:.1f} sigma, so something else moves it or the clock is wrong")
    if twice and abs(twice[0]) > 3*twice[1]:
        against.append(f"the speeds of the star swing by {abs(twice[0]):.1f} km/s in twice the period, as those of a pair with two like eclipses")
    if across and abs(across[0]) > 3*across[1]+6*math.pi*off*abs(k):    # the last part is what three errors of the clock can turn from one into the other
        against.append(f"the speeds of the star swing by {abs(across[0]):.1f} km/s across the clock of the dips")
    return (k, e, n, off), "; ".join(against)


def star_mass_err(star):
    """(err_minus, err_plus) of the host star mass in solar masses, or None if no positive error is stated.
    Never falls back to 0: Tayar et al. (2022, sections 3.3 and 5) define their ~5% mass floor as an additional model-grid systematic to add in quadrature to known observational uncertainties (already applied in star.py), not as a replacement when the observational error is missing; without a stated mass error the giant waits."""
    entry = ((star or {}).get("values") or {}).get("star_mass")
    if not isinstance(entry, dict):
        return None
    ep = abs(float(entry["err_plus"])) if isinstance(entry.get("err_plus"), (int, float)) and math.isfinite(entry["err_plus"]) and entry["err_plus"] != 0 else 0.
    em = abs(float(entry["err_minus"])) if isinstance(entry.get("err_minus"), (int, float)) and math.isfinite(entry["err_minus"]) and entry["err_minus"] != 0 else 0.
    if ep <= 0. and em <= 0.:
        return None
    return em or ep, ep or em


def mass_limit(planet, star):
    """The largest mass in Jupiters that Gaia's single speeds of the star allow, three errors up, on a circular orbit with the times of the transit and the star's mass at +1 sigma. (limit, best value, how many speeds) or None.
    Mayo et al. (2018) validate nothing above 8 Earth radii, 'the only exception' being speeds that rule out a star. Mireles et al. (2023, section 3.3) validated TOI-4600 c, 9.4 Earth radii, with a 3-sigma circular upper mass limit of 9.27 Jupiter masses.
    Christiansen et al. (2025, section 2.1.1): the NASA Exoplanet Archive lists bound companions up to 30 Jupiter masses. Evaluating the 3-sigma limit at star_mass + 1 sigma is our own conservative addition.
    Speeds that observers only posted on ExoFOP are not used: its rules ask that they be contacted first (Data Use and Professional Conduct Policy, 27 March 2023)."""
    found, against = swings(planet, star)
    period, mass, m_err = number(planet, "period"), number(star, "star_mass"), star_mass_err(star)
    if not found or against or not mass or m_err is None:
        return None
    k, err, n, _ = found
    _, m_plus = m_err
    return heavy(max(k, 0)+3*err, period, mass+m_plus), heavy(max(k, 0), period, mass), n


def weighed(planet, star, eccentric=True):
    """Is something as large as a brown dwarf a planet? (the odds of speeds.odds with host star mass error integrated over, the +1 sigma star-mass 3-sigma circular mass limit, and optional eccentric-star hiding bounds, or None; why there are none).
    TRICERATOPS does not ask this: its giant planet can be a brown dwarf, and that is why Giacalone et al. (2021) stop at 8 Earth radii."""
    found, against = swings(planet, star)
    mass = number(star, "star_mass")
    if not found or against or not mass:
        return None, against or "the mass of the star is not known"
    m_err = star_mass_err(star)
    if m_err is None:
        return None, NO_MASS_ERR
    period, epoch = number(planet, "period"), number(planet, "epoch")
    got = speeds.odds(planet["speeds"], period, epoch, mass, pull, found[3], star_err=m_err)
    limit = mass_limit(planet, star)
    out = dict(got, limit=limit[0], best=limit[1], speeds=limit[2])
    if eccentric:
        ecc = speeds.eccentric_hide(planet["speeds"], period, epoch, mass, pull, number(star, "star_radius") or 0., m_err)
        out.update(e_hide=ecc["e_min"], p_hide=ecc["p_hide"], e_max=ecc["e_max"])
    return out, ""


def heavy(swing, period, star):
    """The mass in Jupiters of a body that swings a star of so many solar masses by so many km/s, seen from the side on a circular orbit."""
    low, high = 0., 1e6
    for _ in range(70):
        mid = (low+high)/2
        low, high = (mid, high) if pull(mid, period, star) < swing else (low, mid)
    return low


def pull(mass, period, star):
    """How far a body of so many Jupiter masses swings the star, in km/s."""
    return .0284329*mass*(star+mass/1047.57)**(-2/3)*(period/365.25)**(-1/3)


STAR = 80.    # Jupiter masses: below that nothing burns hydrogen
PAIRS = ("EB", "PEB"), ("EBx2P", "PEBx2P")    # the scenarios of TRICERATOPS in which another star goes round the target itself: in the period of the dips, and a twin in twice the period


DRAWN = 4000    # orbits of a pair: a chance of one in a hundred is then known to a sixth


@functools.lru_cache(maxsize=None)
def quiet(wide, n, lost, swing, period, reach, both=False, groups=None):
    """The chance that a pair of stars on such an orbit shows no more scatter than `wide` in n speeds at random times, after the `lost` ones farthest from the middle were thrown out, as Gaia does for its robust scatter. All scatter is given to the orbit and none to the
    errors, so the chance is rather too large. swing: km/s on a circular orbit seen from the side. reach: the radii of both stars over the size of the orbit. both: twins; where their lines part by less than Gaia resolves, 26 km/s, the speed of the middle is taken, else that of one of
    the two. groups: independent visibility periods across which the n+lost transits are clumped (Gaia scanning law). The orbits are those of TRICERATOPS (sample_ecc, after Moe and Di Stefano 2017): the eccentricity to the power of -.8 up to 10 days and -.4 beyond, counted with the chance that such an orbit shows an eclipse."""
    rng, top, whole, loud = random.Random(20261228), .5, 1., False    # half a case for what was not drawn
    total = n+lost
    k = max(1, min(int(groups), total)) if groups else total
    base, extra = divmod(total, k)
    for _ in range(DRAWN):
        e, w = rng.random()**(1/(.2 if period <= 10 else .6)), 2*math.pi*rng.random()
        if reach >= 1-e:    # they would touch
            continue
        weight, K, speeds = (1-abs(e*math.sin(w)) if both else 1+e*math.sin(w))/(1-e*e), swing/math.sqrt(1-e*e), []
        for j in range(k):
            m = 2*math.pi*rng.random()
            low, high = m-e, m+e    # Kepler's equation, by halving: it cannot run away
            for _ in range(22):
                E = (low+high)/2
                low, high = (E, high) if E-e*math.sin(E) < m else (low, E)
            f = 2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
            v = K*(math.cos(f+w)+e*math.cos(w))
            s = v if not both else 0. if abs(2*v) < 26 else rng.choice((v, -v))
            speeds.extend([s]*(base+(j < extra)))
        middle = statistics.median(speeds)
        kept = sorted(speeds, key=lambda v: abs(v-middle))[:n]
        whole += weight
        if statistics.stdev(kept) <= wide:
            top += weight
        else:
            loud = True
    return top/whole if loud else 1.


def no_pair(catalogues, star, period, planet=None):
    """What the speeds of Gaia say against a pair of stars: ({scenario: how much of it is left}, what is told). A pair that the speeds make impossible keeps nothing, and one that can hide on a long stretched orbit keeps that share. The code of TRICERATOPS has `drop_scenario` for
    what other evidence excludes. TOI-5735.01: 20 per cent for a twin in 4.2 days, which would swing the star by 47 km/s to both sides, and 51 speeds of Gaia scatter by 3.7. Until 28 December 2026 every orbit was taken for a circle and the scenarios were left out as a whole, but a
    star of a tenth of a sun in 20 days with an eccentricity of .75 is quiet most of the time and scatters by half a km/s."""
    if planet and (number(planet, "planet_radius") or 0) >= RADIUS and weighed(planet, star, eccentric=False)[0]:    # a star in front of this one is weighed there, by its speeds on the clock of the dips, and added to the chance. It may not count twice; no eccentric draws per poll
        out, told = no_pair(catalogues, star, period)
        return {**out, **dict.fromkeys(PAIRS[0], 0.)}, "A star in front of the target is weighed with the single speeds of Gaia on the clock of the dips, so it is not counted here again"+(f". {told}" if told else "")
    gaia = (catalogues or {}).get("gaia_dr4") or {}
    g, mass = gaia.get("all_source_rvs") or {}, number(star, "star_mass")
    num = lambda k: float(g[k]) if str(g.get(k) or "").strip() not in ("", "nan") else None
    n, every, wide, vis = num("rv_nb_stat_transits_robust"), num("rv_nb_stat_transits"), num("rv_std_dev_robust"), num("rv_visibility_periods_used")
    if not (mass and period and n and every and wide) or n < 10 or n < .9*every or str(g.get("rv_assumed_sb2")).lower() == "true":
        return {}, ""
    groups = int(min(vis, every)) if vis and vis >= 1 else None
    size = number(star, "star_radius") or 0.
    swing = lambda heavy, days: .0284329*heavy*(mass+heavy/1047.57)**(-2/3)*(days/365.25)**(-1/3)    # km/s, on a circular orbit seen from the side
    reach = lambda heavy, days, other: (size+other)*.0046505/((mass+heavy/1047.57)*(days/365.25)**2)**(1/3)
    light, twin = swing(80., period), swing(mass*1047.57, 2*period)
    left = [quiet(wide, int(n), int(every-n), light, period, reach(80., period, .1), False, groups), quiet(wide, int(n), int(every-n), twin, 2*period, reach(mass*1047.57, 2*period, size), True, groups)]
    if all(x >= 1. for x in left):
        return {}, ""
    out = {k: share for pair, share in zip(PAIRS, left) for k in pair}
    return out, f"Gaia measured the speed of the star {n:.0f} times"+(f" across {groups} visibility periods" if groups and groups < every else "")+f". It scatters by {wide:.1f} km/s. The lightest star in this period would swing it by {light:.0f}, a twin in twice the period by {twin:.0f}, on a round orbit. Stretched orbits can hide: of all that such pairs have, {left[0]:.2g} and {left[1]:.2g} would look as quiet"


HINT = "the velocities of Gaia vary"    # the test of Katz et al. (2023). Published validations ask for RUWE and for companions that were seen (Collier et al. 2026, section 4.7), and not for this


UNREAD = "Its single speeds were not looked at"
ITSELF = "the star itself varies: "


def scatters(record):
    """Does Gaia's summary say that the velocities of this star vary? Then the single speeds are needed too."""
    return any(c["state"] == "DIFFERS" and (c.get("why") or "").startswith(HINT) for c in (read(Path(record)/"star.json") or {}).get("checks", []))


def with_alone(folder, star):
    """The star, with what Gaia's single speeds say about the scatter of its velocities. One wrong speed among many makes no companion: then it stays a hint, and the sentence says so. If the others scatter as well, it is a sign of a companion like a RUWE above 1.4, and the odds have
    to hold with a companion taken for certain (surely_double, as Hadjigeorghiou et al. 2026 do for the RUWE; that the velocities are taken in the same way is our own step)."""
    at = [i for i, c in enumerate((star or {}).get("checks", [])) if c["state"] == "DIFFERS" and (c.get("why") or "").startswith(HINT)]
    if not at:
        return star
    f, checks = Path(folder)/speeds.FILE, list(star["checks"])
    found = speeds.alone(seal.using(f).read_text()) if f.is_file() else None
    for i in at:
        varies, says = speeds.told(found) if found else (False, UNREAD if not f.is_file() else f"Gaia has fewer than {speeds.FEWEST} valid single speeds of it")
        why = checks[i]["why"].rstrip(".")
        checks[i] = dict(checks[i], why=(ITSELF if varies else "")+f"{why}. {says}")
        if varies:
            share = speeds.pair_share((read(Path(folder)/"catalogues.json") or {}).get("gaia_dr4") or {})
            if share:
                checks[i].update(share=share[0], why=checks[i]["why"]+f". {share[1]}")
    return dict(star, checks=checks)


def only_scatter(star):
    """The chance that the star has a companion, if scattering velocities in Gaia are its only sign of one. Else None."""
    signs = [c for c in (star or {}).get("checks", []) if re.search(r"signs? of a companion", c["what"]) and c["state"] == "DIFFERS"]
    return signs[0].get("share") if len(signs) == 1 and (signs[0].get("why") or "").startswith(ITSELF) else None


def companion(star):
    """What the star itself says about a companion: the state, why, and what is only a hint. A star that turns fast has wide lines, and its velocities in Gaia then scatter by more than their errors. TOI-1404:
    lines of 16 km/s, 1.3 times the scatter expected in DR4 and none too much in DR3, and two spectra half an orbit apart that agree to 0.5 km/s. So this is told and does not decide."""
    signs = [c for c in (star or {}).get("checks", []) if re.search(r"signs? of a companion", c["what"])]
    hints = [c for c in signs if c["state"] == "DIFFERS" and (c.get("why") or "").startswith(HINT)]
    rest = [c for c in signs if c not in hints]
    first = next((c for c in rest if c["state"] == "DIFFERS"), dict(state="NOT DONE", why=hints[0]["why"]) if any(UNREAD in c["why"] for c in hints) else rest[0] if rest else dict(state="OK", why="RUWE and what others saw show none") if hints else None)
    if not first:
        return None, "", ""
    why = first.get("why") or ""
    measured = first.get("measured") or {}
    if first["state"] == "OK" and why.startswith("RUWE"):
        value = measured.get("value") if measured.get("unit") == "RUWE" else None
        why = f"RUWE {value:.2f}" if isinstance(value, (int, float)) else ""
    return first["state"], why, hints[0]["why"] if hints else ""


def same_period(a, b):
    """Is an entry without a number about this planet? By its period, if it has one. If nobody can say, it counts."""
    try:
        a = float(a)
    except (TypeError, ValueError):
        return True
    return not b or any(abs(a/b/r-1) < .005 for r in (1, .5, 2))


def separation(c):
    """The distance of a companion that the archive lists, in arcseconds. One without a distance counts as close."""
    found = near(c if isinstance(c, str) else json.dumps(c))
    return min(found) if found else 0.


def unseen(image):
    """A companion in a sharp image that no other test of this record looks at."""
    found = near(image.get("companion"))
    return bool(image.get("companion")) and not (found and min(found) >= GAIA)


def distances(image):
    return near(image.get("companion")) or [0.]


def clears(o):
    """Does this observation from the ground show that the dip is the star's own? The transit has to be seen on it, without a neighbour in the aperture, and about as deep as from space.
    An eclipse of a neighbour that somebody describes in the same words is a hundred times deeper."""
    return o.get("seen") == "on target" and o.get("neighbours_in_aperture") == 0 and .4 < (o.get("depth_ratio") or 0) < 2.5


def near(text):
    """Every distance in arcseconds that a text names."""
    return [float(x) for x in re.findall(r"([0-9.]*[0-9]) ?(?:arcsec|\"|'')", str(text or ""))]


DOUBT = re.compile(r"(?i)\bEB\b|eclips|false|binar|blend|fail")    # what a list can hold against a planet without calling it a false alarm


def rule(out, what, holds, why, kills=False, room=None, value=None):
    """room: how many times farther the limit is than the value. Below 1 the rule does not hold."""
    out.append(dict(rule=what, state=OPEN if holds is None else YES if holds else NO, why=why, another_cause=bool(kills and holds is False), **(dict(room=float(f"{room:.3g}")) if room is not None else {}), **(dict(value=float(f"{value:.4g}")) if value is not None else {})))


SPARE = {"dust_3d", "spectra"}    # the map of all dust on the line of sight answers the first more carefully. Catalogues of spectra only narrow the temperature: most stars have no row in them, and then it comes from the colours (VizieR was down for days in December 2026)
FILES = ("identity", "catalogues", "signals", "data")
WANTED = {"identity", "gaia_dr4", "gaia_dr3", "tic", "bright", "infrared", "dust", "spectra", "exofop", "archive", "data"}    # every question of tools/fetch. A record from the time before one of them was asked lacks an answer too
# The ONE list of every file in a star record that verdict.record() / verdict.inputs() reads (glob patterns relative to the record folder).
# Copy/sync scripts (such as home_prior.py) read this list so strict odds_record() (fpp_*_trials.csv) and Gaia speeds work on copies.
READS = (
    *(f"{name}.json" for name in FILES),
    "own_signals.json", "star.json", "explanation.json", "settle.json", "steps.json",
    "companions.json", "prior.json", "prior_old.json", "followup.json", "followup_*.json",
    "planet_*.json", "planet_*_model.csv", "fpp_*.json", "fpp_*_trials.csv",
    "odds_explained.json", "odds_explained_*.json", "refereed_odds.json",
    "waves_explained.json", "waves_explained_*.json",
    speeds.FILE,
)


def record_files(folder, extra=()):
    """Relative POSIX paths of every existing file in folder that a verdict reads (plus any extra glob patterns)."""
    root, seen = Path(folder), set()
    for pat in (*READS, *extra):
        for p in sorted(root.glob(pat)):
            if p.is_file():
                seen.add(p.relative_to(root).as_posix())
    return sorted(seen)


def rsync_includes(extra=()):
    """Rsync filter flags that copy only what a verdict reads (plus any extra patterns), including needed subdirectories."""
    dirs, out = set(), []
    for pat in (*READS, *extra):
        parts = Path(pat).parts
        for i in range(1, len(parts)):
            d = "/".join(parts[:i]) + "/"
            if d not in dirs:
                dirs.add(d)
                out.append(f"--include=/{d}")
        out.append(f"--include=/{pat}")
    out.append("--exclude=*")
    return out


def open_parts(folder):
    """The questions about this star that no archive has answered yet, each with the reason. A silent archive is not one that knows nothing. None if the record does not say what was asked."""
    out, some = {}, set()
    for name in FILES:
        f = read(Path(folder)/f"{name}.json") or {}
        for part, x in (f.get("parts") or {}).items():
            some.add(part)
            if x["state"] != "OK" and part not in SPARE:
                out[part] = next((c["why"] for c in f.get("checks", []) if c.get("part") == part and c["state"] == "NOT DONE" and (c.get("again") or c["what"].startswith("part "))), "no answer")[:200]
    out.update({part: "not asked yet" for part in sorted(WANTED-some)})
    return out if some else None


def spare_parts(folder):
    """The same for questions that a record can do without. They are asked again each time, and until then it is said that they are missing."""
    out = {}
    for name in FILES:
        f = read(Path(folder)/f"{name}.json") or {}
        out.update({part: next((c["why"] for c in f.get("checks", []) if c.get("part") == part and c["state"] == "NOT DONE"), "no answer")[:200] for part, x in (f.get("parts") or {}).items() if part in SPARE and x["state"] != "OK"})
    return out


def is_prior_old(prior):
    """True when prior is a prior_old.json summary carrying the search from an earlier publication."""
    return isinstance(prior, dict) and prior.get("kind") == "prior_old"


_PO_DOI_RX = re.compile(r"^10\.\d{4,9}/\S+$")
_PO_DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_PO_PRIV_RX = re.compile(r"(?i)(?:/(?:mnt|tmp|var|opt|root)/|\.local/|/scratch/|exoplanet\.md|autolab-cli)")


def _po_iso_date(val):
    if not isinstance(val, str) or not _PO_DATE_RX.fullmatch(val.strip()):
        return None
    try:
        return datetime.date.fromisoformat(val.strip())
    except ValueError:
        return None


def _po_doi_url_ok(doi, url):
    if not isinstance(doi, str) or not _PO_DOI_RX.fullmatch(doi.strip()):
        return False
    if not isinstance(url, str) or not url.startswith("https://"):
        return False
    d = doi.strip()
    if url.strip() == f"https://doi.org/{d}":
        return True
    m = re.fullmatch(r"10\.5281/zenodo\.(\d+)", d)
    if m and url.strip().rstrip("/") == f"https://zenodo.org/records/{m[1]}":
        return True
    return False


def _validate_prior_old(prior, number_="", planet=None, identity=None):
    """Strict integrity validator for prior_old.json. Returns dict(ok, problems, fa, fa_sources, rodds, day, first_pub, doi, n_sources)."""
    problems = []
    if not is_prior_old(prior):
        return dict(ok=False, problems=["not a prior_old.json record"], fa=False, fa_sources=[], rodds=[], day="", first_pub="", doi="", n_sources=0)
    raw_txt = json.dumps(prior, ensure_ascii=False)
    import leaks as _leaks
    if _PO_PRIV_RX.search(raw_txt) or _leaks.in_text(raw_txt, machine=()):
        problems.append("contains a private path or internal identifier")
    if prior.get("evidence_kind") not in ("saved_search", "published_paper"):
        problems.append("missing or invalid evidence_kind")
    po_tic = str(prior.get("tic") or "").strip()
    if not po_tic.isdigit():
        problems.append("missing or non-numeric TIC")
    elif isinstance(identity, dict) and identity.get("tic") and po_tic != str(identity["tic"]).strip():
        problems.append(f"TIC {po_tic} does not match record TIC {identity['tic']}")
    if isinstance(identity, dict) and prior.get("star"):
        norm_s = lambda x: re.sub(r"[^a-z0-9]", "", str(x or "").lower())
        id_names = {norm_s(identity.get("name")), norm_s(f"TIC {identity.get('tic')}")}
        for nm in identity.get("names") or ():
            id_names.add(norm_s(nm["name"] if isinstance(nm, dict) else nm))
        id_names.discard("")
        if id_names and norm_s(prior["star"]) not in id_names:
            problems.append(f"star {prior['star']!r} does not match record identity")
    srcs = prior.get("sources")
    if not isinstance(srcs, list) or not srcs or any(not isinstance(s, str) or not s.strip() for s in srcs):
        problems.append("sources must be a non-empty list of non-blank strings")
        n_sources = 0
    else:
        n_sources = len({s.strip() for s in srcs})
        if n_sources < 3:
            problems.append(f"too few sources ({n_sources})")
    orecs = prior.get("old_records")
    if not isinstance(orecs, list) or not orecs:
        problems.append("missing old_records")
    else:
        for idx, orec in enumerate(orecs):
            if not isinstance(orec, dict):
                problems.append(f"old_records[{idx}] is not a dict")
                continue
            if not _po_doi_url_ok(orec.get("doi"), orec.get("url")):
                problems.append(f"old_records[{idx}] has invalid DOI or URL")
            d_fp = _po_iso_date(orec.get("first_published"))
            d_sd = _po_iso_date(orec.get("search_date") or prior.get("search_date"))
            if not d_fp or not d_sd:
                problems.append(f"old_records[{idx}] has invalid date")
            elif d_sd > d_fp:
                problems.append(f"old_records[{idx}] search_date {d_sd} is after first_published {d_fp}")
    sigs = prior.get("signals")
    po_sig = sigs.get(str(number_)) if isinstance(sigs, dict) else None
    po_day, po_fp, po_doi = "", "", ""
    if not isinstance(po_sig, dict) or not po_sig:
        problems.append(f"signal {number_!r} is missing from prior_old.json")
        po_sig = {}
    else:
        d_fp = _po_iso_date(po_sig.get("first_published"))
        d_sd = _po_iso_date(po_sig.get("search_date") or prior.get("search_date"))
        po_fp = str(po_sig.get("first_published") or "")
        po_day = str(po_sig.get("search_date") or prior.get("search_date") or "")
        po_doi = str(po_sig.get("doi") or "")
        if not d_fp or not d_sd:
            problems.append("signal has invalid search_date or first_published")
        elif d_sd > d_fp:
            problems.append(f"search_date {d_sd} is after first_published {d_fp}")
        if not _po_doi_url_ok(po_sig.get("doi"), po_sig.get("url")):
            problems.append("signal has invalid DOI or mismatched URL")
        if po_sig.get("old_pub_status") not in ("VALIDATED", "CANDIDATE"):
            problems.append(f"invalid old_pub_status {po_sig.get('old_pub_status')!r}")
        op, orad = po_sig.get("old_period_d"), po_sig.get("old_radius_rearth")
        if not isinstance(op, (int, float)) or not math.isfinite(op) or op <= 0:
            problems.append("missing or invalid old_period_d")
        elif planet is not None and number(planet, "period") is not None and not same_period(op, number(planet, "period")):
            problems.append(f"old_period_d {op} does not match signal period {number(planet, 'period')}")
        if not isinstance(orad, (int, float)) or not math.isfinite(orad) or orad <= 0:
            problems.append("missing or invalid old_radius_rearth")
    po_find = prior.get("findings")
    if not isinstance(po_find, dict):
        problems.append("missing findings block")
        po_find = {}
    fa_top = po_find.get("false_alarm")
    fa_sig = po_sig.get("false_alarm")
    if not isinstance(fa_top, bool):
        problems.append("findings.false_alarm must be boolean")
    if fa_sig is not None and not isinstance(fa_sig, bool):
        problems.append("signal false_alarm must be boolean")
    fa_srcs = list(dict.fromkeys([*(po_find.get("false_alarm_sources") or ()), *(po_sig.get("false_alarm_sources") or ())]))
    fa = bool(fa_top is True or fa_sig is True or fa_srcs or (fa_top not in (False, True)) or (fa_sig not in (None, False, True)))
    rodds = [*(po_find.get("refereed_odds") or ()), *(po_sig.get("refereed_odds") or ())]
    return dict(ok=not problems, problems=problems, fa=fa, fa_sources=fa_srcs, rodds=rodds, day=po_day, first_pub=po_fp, doi=po_doi, n_sources=n_sources)


def prior_of(folder, n=None):
    """Read prior_old.json for signals it covers, otherwise prior.json."""
    p_old = read(Path(folder)/"prior_old.json")
    if is_prior_old(p_old) and (n is None or str(n) in (p_old.get("signals") or {})):
        return p_old
    return read(Path(folder)/"prior.json")


def _prior_sources(prior):
    if is_prior_old(prior):
        day = str(prior.get("search_date") or "")
        srcs = prior.get("sources")
        if not isinstance(srcs, list):
            return []
        return [dict(id=s, name=s, group=s, archive=s, must=True, state="NOTHING", asked_utc=day) for s in srcs if isinstance(s, str) and s.strip()]
    return prior if isinstance(prior, list) else ((prior or {}).get("sources") or [])


def source_key(s):
    """Stable identifier for one source entry in prior.json."""
    return str(s.get("id") or s.get("archive") or s.get("name") or "")


def searched_sources(prior):
    """Sources in prior that answered in full (FOUND or NOTHING).
    Complement of silent sources; never includes NOT REACHED, NOT ANSWERED IN FULL, or CANNOT HOLD IT."""
    return [s for s in _prior_sources(prior) if s.get("state") in ("FOUND", "NOTHING")]


def silent_sources(prior):
    """Every source in prior (required or optional) that did not answer in full (NOT REACHED or NOT ANSWERED IN FULL)."""
    return [s for s in _prior_sources(prior) if s.get("state") in ("NOT REACHED", "NOT ANSWERED IN FULL")]


def unheard(prior):
    """The archives that the search for earlier work needs (must=True, or key 'must' absent) and that did not answer in full."""
    return {s.get("archive") or s.get("id") or s.get("name") or "" for s in silent_sources(prior) if s.get("must", True)}


def _join_words(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def _fmt_day(iso_d, iso_dates=False):
    if not iso_d:
        return ""
    if iso_dates:
        return iso_d
    try:
        return datetime.date.fromisoformat(iso_d).strftime("%-d %B %Y")
    except ValueError:
        return iso_d


def silent_optional(prior, made_utc=None, iso_dates=False):
    """Optional sources (must=False) that did not answer in full: (names, iso_day, human_day, sentence).
    A source without the key 'must' counts as required (must=True).
    One date rule: same day -> '<listed> did not answer on <day>.'; different days ->
    '<listed_1> did not answer on <day_1>, <listed_2> not on <day_2>.'. First word capitalized."""
    sources = _prior_sources(prior)
    answered_archives = {s.get("archive") for s in searched_sources(sources)}
    silent = [s for s in silent_sources(sources) if not s.get("must", True)]
    if not silent:
        return [], "", "", ""
    fallback_day = ""
    raw_made = made_utc if made_utc is not None else (prior.get("made_utc") if isinstance(prior, dict) else None)
    if raw_made and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(raw_made)[:10]):
        fallback_day = str(raw_made)[:10]
    by_name = {}
    for s in silent:
        lbl = "some subject catalogues of VizieR" if str(s.get("id") or "").startswith("vizier_") and "VizieR" in answered_archives else (s.get("archive") or s.get("name") or s.get("id") or "an optional source")
        asked = str(s.get("asked_utc") or "")[:10]
        d = asked if re.fullmatch(r"\d{4}-\d{2}-\d{2}", asked) else fallback_day
        if lbl not in by_name or (d and d > by_name[lbl]):
            by_name[lbl] = d
    names = list(by_name)
    unique_days = list(dict.fromkeys(d for d in by_name.values() if d))
    iso_day = max(unique_days) if unique_days else ""
    human_day = _join_words([_fmt_day(d, False) for d in sorted(unique_days)]) if unique_days else ""
    if not unique_days:
        sentence = f"{_join_words(names)} did not answer."
    elif len(unique_days) == 1 and all(by_name[n] == unique_days[0] for n in names):
        sentence = f"{_join_words(names)} did not answer on {_fmt_day(unique_days[0], iso_dates)}."
    else:
        by_day = {}
        for nm in names:
            by_day.setdefault(by_name[nm], []).append(nm)
        clauses = []
        for idx, (d, grp) in enumerate(sorted(by_day.items(), key=lambda kv: kv[0] == "")):
            who = _join_words(grp)
            d_txt = _fmt_day(d, iso_dates)
            if idx == 0:
                clauses.append(f"{who} did not answer on {d_txt}" if d_txt else f"{who} did not answer")
            else:
                clauses.append(f"{who} not on {d_txt}" if d_txt else f"{who} did not answer")
        sentence = ", ".join(clauses) + "."
    sentence = sentence[0].upper() + sentence[1:] if sentence else ""
    return names, iso_day, human_day, sentence


def latitude(ra, dec):
    """Degrees from the plane of the Milky Way."""
    r, d, r0, d0 = map(math.radians, (ra, dec, 192.85948, 27.12825))
    return math.degrees(math.asin(math.sin(d)*math.sin(d0)+math.cos(d)*math.cos(d0)*math.cos(r-r0)))


def shared(p, family):
    """The chance of another cause of a signal whose star has other sound signals: equation 1 of Dransfield et al. (2022), after Lissauer et al. (2012)."""
    return p if p is None or not family or not family.get("factor") else p/(p+family["factor"]*(1-p))


ALIAS_MAX = 16    # seek.PLAN["multiples"][-1]**2 (4*4): furthest ratio two aliases of one clock in seek.py can reach


def _err(planet, name):
    v = (planet or {}).get("values", {}).get(name)
    errs = [v.get(k) for k in ("err_plus", "err_minus") if isinstance(v, dict) and v.get(k) is not None]
    return math.nan if any(_finite(e) is None for e in errs) else max((abs(float(e)) for e in errs), default=0.)


def shared_clock(a, b, span=None, window=None):
    """Could a and b share a clock during our light? Symmetric; no typed-in tolerance.
    Carries each clock with its own period and error (sqrt(st^2+(n*sp)^2)) to the first and last kept event of the observed window
    for coprime (m, n) up to ALIAS_MAX (seek.PLAN["multiples"][-1]**2 = 16, half-beat when m==1 or n==1). Missing/invalid inputs or carried error > room -> True."""
    na, nb = (a or {}).get("number"), (b or {}).get("number")
    if a is b or (na and nb and str(na).zfill(2) == str(nb).zfill(2)):
        return True
    p1, t1, h1, p2, t2, h2 = (number(x, k) for x in (a, b) for k in ("period", "epoch", "duration"))
    sp1, sp2, st1, st2 = _err(a, "period"), _err(b, "period"), _err(a, "epoch"), _err(b, "epoch")
    if not (all(_finite(x) is not None and x > 0 for x in (p1, p2, h1, h2)) and all(_finite(x) is not None for x in (t1, t2, sp1, sp2, st1, st2))):
        return True
    win_of = lambda x: ((min(ts), max(ts)) if len(ts := [u for t in (x or {}).get("transits") or [] if t.get("state", "kept") == "kept" and (u := _finite(t.get("time_bjd") if t.get("timed") is not False and t.get("time_bjd") is not None else t.get("expected_bjd"))) is not None]) > 1 else None)
    if window and len(window) == 2 and all(_finite(w) is not None for w in window) and window[1] > window[0]:
        wins = [(float(window[0]), float(window[1]))]
    elif (wa := win_of(a)) and (wb := win_of(b)):
        wins = [(max(wa[0], wb[0]), min(wa[1], wb[1]))] if min(wa[1], wb[1]) > max(wa[0], wb[0]) else [wa, wb]
    elif wa or (wb := win_of(b)):
        wins = [wa or wb]
    else:
        S = _finite(span) if _finite(span) and span > 0 else min((s for s in (_finite(number(a, "span")), _finite(number(b, "span"))) if s and s > 0), default=None)
        if not S:
            return True
        wins = [(t1, t1+S), (t2, t2+S)]
    room = (h1+h2)/48
    def near(T, b1, sb1, b2, sb2):
        for o1, o2, q1, q2, e1, e2, r1, r2 in ((t1, t2, b1, b2, st1, st2, sb1, sb2), (t2, t1, b2, b1, st2, st1, sb2, sb1)):
            c1 = round((T-o1)/q1); ev1 = o1+c1*q1
            c2 = round((ev1-o2)/q2); ev2 = o2+c2*q2
            err = math.hypot(e1, c1*r1, e2, c2*r2)
            if err > room or abs(ev2-ev1) <= room+3*err:
                return True
        return False
    for m, n in ((m, n) for m in range(1, ALIAS_MAX+1) for n in range(1, ALIAS_MAX+1) if math.gcd(m, n) == 1):
        pc, ep, k = (p1/m+p2/n)/2, math.hypot(sp1/m, sp2/n), (2 if m == 1 or n == 1 else 1)
        b1, sb1, b2, sb2 = p1/(k*m), sp1/(k*m), p2/(k*n), sp2/(k*n)
        for lo, hi in wins:
            if abs(p1/m-p2/n)*((hi-lo)/pc) <= room+3*ep*((hi-lo)/pc) and near(lo, b1, sb1, b2, sb2) and near(hi, b1, sb1, b2, sb2):
                return True
    return False


PLANETS, FALSE = {"CP", "KP", "CONFIRMED", "VALIDATED"}, {"FP", "FA", "FALSE POSITIVE", "FALSE ALARM", "REFUTED", "EB", "NEB"}
EARTHS = 109.08    # radii of the Earth in one of the Sun: IAU 2015 resolution B3


def listed_as(signals, s):
    """What the lists call a signal: "planet" if one of them has it as confirmed or validated, "false" if one calls it a false positive, or nothing. If they disagree it is nothing."""
    said = {str(x.get("says") or "").strip().upper() for x in s.get("listings") or []}
    rows = ((signals.get("archive") or {}).get("rows") or {}).get("ps") or []
    if s.get("period") and any(str(x.get("soltype")).startswith("Published Confirmed") and (p := _float(x.get("pl_orbper"))) and abs(p/s["period"]-1) < .005 for x in rows):
        said.add("CONFIRMED")
    good, bad = bool(said & PLANETS), bool(said & FALSE)
    return "planet" if good and not bad else "false" if bad and not good else None


def _float(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def apart(p, a, q, b, mass):
    """Would two planets on these orbits stay there? Their distance has to be more than 2 sqrt(3) of their common Hill radius, with masses of R^2.06, and of R^3 below the size of the Earth, as Lissauer et al. (2014, equations 11 to 14) ask it. p, q: periods in days; a, b: radii in Earths. Missing inputs return False."""
    if not all((p, q, a, b, mass)):
        return False
    x, y, m = (p/365.25)**(2/3)*mass**(1/3), (q/365.25)**(2/3)*mass**(1/3), sum(r**(2.06 if r > 1 else 3) for r in (a, b))*3.0035e-6/mass
    return abs(x-y) > 2*math.sqrt(3)*(m/3)**(1/3)*(x+y)/2


def _non_transiting(signals, s):
    """True if the archive marks this confirmed planet as non-transiting (tran_flag 0): Lissauer et al. (2012) and Guerrero et al. (2021) count transiting candidates."""
    rows = [x for x in ((signals.get("archive") or {}).get("rows") or {}).get("ps") or [] if str(x.get("soltype")).startswith("Published Confirmed") and s.get("period") and (p := _float(x.get("pl_orbper"))) and abs(p/s["period"]-1) < .005]
    flags = [f for x in rows if (f := _float(x.get("tran_flag"))) is not None]
    return _float(s.get("tran_flag")) == 0 or bool(flags) and all(f == 0 for f in flags)


def _published_clock(signals, s):
    """Published (period, epoch, duration, radius/depth) with both period and epoch from the SAME published confirmed row (NEA ps with tran_flag 1, preferring rows with pl_rade, or confirmed listing matching period within 0.5%). None otherwise."""
    if not s.get("period"):
        return None
    ls = [l for l in s.get("listings") or [] if str(l.get("says") or "").strip().upper() in PLANETS]
    ls_ok = [l for l in ls if not (isinstance(l.get("period"), dict) and (p := _float(l["period"].get("value"))) and abs(p/s["period"]-1) >= .005)]
    dur_l = next((l["duration"]["value"] for l in ls_ok if isinstance(l.get("duration"), dict) and l["duration"].get("value")), None)
    dep_l = next((l["depth"] for l in ls_ok if isinstance(l.get("depth"), dict) and (l["depth"].get("value") or 0) > 0), None)
    rows = [x for x in ((signals.get("archive") or {}).get("rows") or {}).get("ps") or [] if str(x.get("soltype")).startswith("Published Confirmed") and _float(x.get("tran_flag")) == 1 and (p := _float(x.get("pl_orbper"))) and abs(p/s["period"]-1) < .005 and _float(x.get("pl_tranmid")) is not None]
    if rows:
        _pos = lambda val: (fv := _finite(_float(val))) is not None and fv > 0
        r = min(rows, key=lambda x: (not _pos(x.get("pl_rade")), not _pos(x.get("pl_trandur")), _finite(_float(x.get("pl_orbpererr1"))) or math.inf))
        v = lambda k, e1, e2: dict(value=_float(r.get(k)), err_plus=abs(_float(r.get(e1)) or 0), err_minus=abs(_float(r.get(e2)) or 0))
        rad = v("pl_rade", "pl_radeerr1", "pl_radeerr2") if _pos(r.get("pl_rade")) else None
        return dict(values=dict(period=v("pl_orbper", "pl_orbpererr1", "pl_orbpererr2"), epoch=v("pl_tranmid", "pl_tranmiderr1", "pl_tranmiderr2"), duration=dict(value=(_float(r.get("pl_trandur")) if _pos(r.get("pl_trandur")) else None) or dur_l), **({"planet_radius": rad} if rad else {}), **({"depth": dep_l} if dep_l else {})))
    hit = next((l for l in ls if isinstance(l.get("period"), dict) and (p := _float(l["period"].get("value"))) and abs(p/s["period"]-1) < .005 and isinstance(l.get("epoch"), dict) and _float(l["epoch"].get("value")) is not None), None)
    if not hit:
        return None
    dur = (hit.get("duration") or {}).get("value") if isinstance(hit.get("duration"), dict) else None
    dep = hit.get("depth") if isinstance(hit.get("depth"), dict) and (hit["depth"].get("value") or 0) > 0 else dep_l
    return dict(values=dict(period=hit["period"], epoch=hit["epoch"], duration=dict(value=dur or dur_l), **({"depth": dep} if dep else {})))


def confirmed_status(folder, exclude=()):
    """Confirmed transiting partners in signals.json without planet_NN.json, split into (waiting, unseen, failed) by steps.json."""
    folder, d, skip = Path(folder), read(Path(folder)/"signals.json") or {}, {str(x).zfill(2) for x in exclude}
    steps, out = read(folder/"steps.json") or {}, ([], [], [])
    for s in d.get("signals") or []:
        if s.get("number") and (k := str(s["number"]).zfill(2)) not in skip and s.get("period") and listed_as(d, s) == "planet" and not _non_transiting(d, s) and not (folder/f"planet_{k}.json").is_file():
            st = (steps.get(f"measure {k}") or {}).get("state")
            out[1 if st == "UNSEEN" else 2 if st == "FAILED" else 0].append(k)
    return out


def to_measure(folder):
    """Signals of the star that nobody has listed and that two programs settle, told nothing: [dict(signal, period, epoch, hours, depth_ppm, sigma)]."""
    folder = Path(folder)
    d, got, exp = read(folder/"signals.json") or {}, read(folder/"settle.json") or {}, read(folder/"explanation.json") or {}
    all_, span = exp.get("signals") or {}, exp.get("span_days") or got.get("span_days")
    rows = [*(d.get("signals") or []), *((read(folder/"own_signals.json") or {}).get("signals") or [])]
    here = {str(s.get("number")).zfill(2) for s in rows} | {x.get("signal") for x in (got.get("signals") or {}).values()}
    as_ = lambda p, t, h: dict(values=dict(period=dict(value=p), epoch=dict(value=t), duration=dict(value=h)))
    known = [(s.get("number") and read(folder/f"planet_{str(s['number']).zfill(2)}.json")) or as_(s["period"], s.get("epoch"), s.get("duration_hours")) for s in rows if s.get("period")]
    def matches(o, x):
        p1, p2 = number(o, "period"), x["period"]
        if number(o, "epoch") is None:
            return bool(p1 and p2 and abs(p2-p1)/min(p1, p2) < .01)
        o_ = o if number(o, "duration") else dict(o, values=dict(o.get("values") or {}, duration=dict(value=x["hours"])))
        return shared_clock(o_, as_(p2, x["epoch"], x["hours"]), span=span or max(p1 or 0, p2)*3)
    return [dict(signal=k, **{q: x.get(q) for q in ("period", "epoch", "hours", "depth_ppm", "sigma")}) for k, x in all_.items() if k not in here and x.get("end") == "settled" and (x.get("honest") or {}).get("second_opinion") and x["chance_of_error"] < PERIOD and not any(matches(o, x) for o in known)]


def fit_for_kepler(planet):
    """What Lissauer et al. (2014, sections 3 and 7) ask of a signal before the factor of Kepler counts for it. Nothing if it may, else the reason."""
    period, strong, seen, b, k = number(planet, "period"), strength(planet)[1] or strength(planet)[0], number(planet, "transits_used"), planet.get("values", {}).get("impact_parameter") or {}, number(planet, "radius_ratio")
    if not period or period <= 1.6:
        return "its period is not above 1.6 days"
    if (strong or 0) <= (15. if period < 4 else 10.):
        return f"its signal is not above {15 if period < 4 else 10} times the noise"
    if (seen or 0) < 3:
        return "fewer than three transits were seen"
    return "it may only graze the star" if b.get("value") is not None and k and b["value"]+(b.get("err_plus") or 0)+k >= 1 else ""


def needs_family(mean, upper=None):
    """Whether a signal misses the FPP limit (mean or 95% upper end) and therefore asks for a multiplicity factor."""
    return mean is not None and max(mean, upper or 0.) >= FPP


def _row_get(row, key, default=None):
    try:
        return row[key]
    except (KeyError, IndexError, TypeError):
        return default


def _folder_signals(folder):
    """Return (sigs_dict, [(k, sig_dict)]) for signals.json, own_signals.json, and unlisted planet_NN.json in folder."""
    folder = Path(folder)
    sigs, own_sigs = read(folder/"signals.json") or {}, read(folder/"own_signals.json") or {}
    out, seen_k = [], set()
    for s in (*(sigs.get("signals") or []), *(own_sigs.get("signals") or [])):
        if s.get("number") and (k := str(s["number"]).zfill(2)) not in seen_k:
            seen_k.add(k); out.append((k, s))
    star_nm = (read(folder/"identity.json") or {}).get("name") or folder.name
    for p in sorted(folder.glob("planet_*.json")):
        if (m := re.fullmatch(r"planet_(\d+)\.json", p.name)) and m[1] not in seen_k and (pk := read(p)) and number(pk, "period"):
            seen_k.add(m[1])
            out.append((m[1], dict(number=m[1], name=f"{star_nm}.{m[1]}", period=number(pk, "period"), epoch=number(pk, "epoch"), duration_hours=number(pk, "duration"), listed_by="this project")))
    return sigs, out


def star_signals(folders, ledger_rows=()):
    """ONE clock-keyed table of all signals of a star across ALL its record folders and ledger rows, NEVER keyed by signal number.
    Each signal gets ONE state in fixed precedence order: confirmed > fallen > own_validated > candidate."""
    dirs, seen = [], set()
    for f in folders or ():
        if f and (p := Path(f)).is_dir() and (rp := p.resolve()) not in seen:
            seen.add(rp); dirs.append(p)
    entries = []
    near_p = lambda a, b: bool(a and b and abs(a - b) / max(a, b) < .01)
    prefer = lambda old, new: new if new and (not old or (old.startswith("TIC ") and not new.startswith("TIC ")) or (old.isdigit() and not new.isdigit())) else old

    def _clock_of(p_dict, s_dict):
        if p_dict and number(p_dict, "period") and number(p_dict, "epoch") is not None and number(p_dict, "duration"):
            return p_dict
        if s_dict and _float(s_dict.get("period")) and _float(s_dict.get("epoch")) is not None:
            return dict(values=dict(period=dict(value=_float(s_dict.get("period"))), epoch=dict(value=_float(s_dict.get("epoch"))), duration=dict(value=_float(s_dict.get("duration_hours")) or 3.)))
        return None

    def match_entry(periods, p_dict=None, f_res=None, k=None, s_dict=None, span_f=None):
        c2 = _clock_of(p_dict, s_dict)
        for e in entries:
            same_folder = bool(f_res is not None and any(rf == f_res and rk != k for rf, rk in e["refs"]))
            if not any(near_p(p, ep) for p in periods for ep in e["periods"]):
                continue
            if same_folder:
                # Two entries in ONE folder merge iff they share the same physical clock (R6-A1)
                c1 = e.get("clock")
                if c1 is None or c2 is None or not shared_clock(c1, c2, span=span_f):
                    continue
                return e
            if p_dict is not None and e["best_planet"] is not None and p_dict.get("transits") and e["best_planet"].get("transits") and not shared_clock(e["best_planet"], p_dict):
                continue
            return e
        return None

    for f in dirs:
        f_res, (sigs, all_sigs) = f.resolve(), _folder_signals(f)
        star_f, prior_f = read(f/"star.json"), read(f/"prior.json")
        span_f = (read(f/"explanation.json") or {}).get("span_days") or (read(f/"settle.json") or {}).get("span_days")
        for k, s in all_sigs:
            p_k, f_k = read(f/f"planet_{k}.json"), odds_record(f, k, strict=False)[0]
            p_meas = number(p_k, "period")
            all_p = [x for x in (p_meas, _float(s.get("period")), _float(((s.get("from_the_light") or {}).get("was") or {}).get("period")), *(_float((l.get("period") or {}).get("value")) for l in (s.get("listings") or []) if isinstance(l.get("period"), dict))) if x]
            if not all_p:
                continue
            is_listed = s.get("listed_by") != "this project"
            clk = _clock_of(p_k, s)
            e = match_entry(all_p, p_k, f_res, k, s_dict=s, span_f=span_f)
            if e is None:
                e = dict(name=s.get("name") or k, number=k, listed=is_listed, clock=clk, period=all_p[0], periods=set(all_p), refs=set(), is_confirmed=False, confirmed_since=False, is_fallen=False, is_own_validated=False, listed_settled=False, non_transiting=False, published=None, pub_star=None, best_rec=None, best_planet=None, best_score=(-1, -1), planet=None, planet_ok=False, state="candidate")
                entries.append(e)
            else:
                e["periods"].update(all_p)
                if is_listed and not e["listed"]:
                    e["number"], e["name"], e["listed"] = k, s.get("name") or k, True
                elif is_listed or not e["listed"]:
                    e["name"] = prefer(e["name"], s.get("name"))
                if clk and (e["clock"] is None or p_k is not None):
                    e["clock"] = clk
                if p_meas:
                    e["period"] = p_meas
            e["refs"].add((f_res, k))
            la = listed_as(sigs, s)
            if la == "planet":
                e["is_confirmed"] = e["listed_settled"] = True
                if _non_transiting(sigs, s):
                    e["non_transiting"] = True
                elif e["published"] is None and s.get("period") and (pub := _published_clock(sigs, s)):
                    e["published"], e["pub_star"] = pub, star_f
            elif la == "false":
                e["is_fallen"] = e["listed_settled"] = True
            if p_k and number(p_k, "planet_radius"):
                info = beats.period_of(f, k)
                score = (int(not (info and info.get("state") == "NOT FOUND")), int(f_k is not None))
                if score > e["best_score"]:
                    e["best_score"], e["best_rec"], e["best_planet"] = score, (f, k, s, p_k, f_k, star_f, prior_f, info), p_k

    allowed_stop = ("the chance of another cause", "that is sure", *WAITS)
    for row in ledger_rows or ():
        r_ps = [x for x in (_float(_row_get(row, "our_period")), _float(_row_get(row, "listed_period"))) if x]
        if not r_ps or (e := match_entry(r_ps)) is None:
            continue
        st, skind = _row_get(row, "state"), _row_get(row, "settled_kind")
        if st == "SETTLED ELSEWHERE" and skind == "planet":
            e["is_confirmed"] = e["confirmed_since"] = True
            continue
        rfpp = max((x for x in (_float(_row_get(row, "fpp")), _float(_row_get(row, "fpp_plain"))) if x is not None), default=None)
        rnfpp = _float(_row_get(row, "nfpp_plain"))
        rnfpp = _float(_row_get(row, "nfpp")) if rnfpp is None else rnfpp
        raw_frs = _row_get(row, "failed_rules")
        frs = raw_frs if isinstance(raw_frs, list) else (json.loads(raw_frs) if isinstance(raw_frs, str) and raw_frs else ([dict(rule=_row_get(row, "stop_rule"))] if _row_get(row, "stop_rule") else []))
        stopped_bad = st == "STOPPED" and any(not str(fr.get("rule") or "").startswith(allowed_stop) for fr in frs)
        if st in ("CONTRADICTED", "WITHDRAWN") or (st == "SETTLED ELSEWHERE" and skind == "false") or _row_get(row, "verdict") == "FALSE POSITIVE" or (rfpp is not None and rfpp > .5) or (rnfpp is not None and rnfpp >= NFPP) or stopped_bad:
            e["is_fallen"] = True
        elif st in ("VALIDATED", "PUBLISHED PLANET"):
            e["is_own_validated"] = True

    for e in entries:
        if e["best_rec"] is not None:
            f, k, s, p_k, f_k, star_f, prior_f, info = e["best_rec"]
            p_eval = dict(p_k, explained=info["explained"]) if (info and info.get("explained") is not None) else p_k
            if s.get("listed_by") == "this project":
                p_eval = dict(p_eval, only_ours=True)
            e["planet"] = p_eval
            not_found = bool(info and info.get("state") == "NOT FOUND")
            fpp_k = max((x for x in (number(f_k, "fpp"), number(f_k, "fpp_plain")) if x is not None), default=None) if f_k else None
            j_k = judge(p_eval, f_k, star_f, follow=read(f/f"followup_{k}.json") or of_this(read(f/"followup.json"), k), prior=prior_f, number_=k, family=None, settlement=read(f/"settle.json"))
            allowed_no = allowed_stop + (("it is smaller than",) if e["is_confirmed"] else ())
            bad_rule = any(r.get("decides", True) and r["state"] == NO and not r["rule"].startswith(allowed_no) for r in j_k["rules"])
            if e["is_confirmed"]:
                e["planet_ok"] = not not_found and not bad_rule
            else:
                bad = not_found or (fpp_k is not None and fpp_k > .5) or j_k["verdict"] == "FALSE POSITIVE" or bad_rule
                e["planet_ok"] = not bad
                if bad:
                    e["is_fallen"] = True
        e["state"] = "confirmed" if e["is_confirmed"] else "fallen" if e["is_fallen"] else "own_validated" if e["is_own_validated"] else "candidate"
    return entries


def family(folder, n, extra_folders=(), ledger_rows=()):
    """The other confirmed transiting planets of the star, and whether they may count. None for a star with one signal.
    Reads ONE clock-keyed signal table from star_signals() across folder + extra_folders + ledger_rows."""
    folder, n_pad = Path(folder), str(n).zfill(2)
    f_res = folder.resolve()
    table, new = star_signals((folder, *(extra_folders or ())), ledger_rows=ledger_rows), to_measure(folder)
    mine_ = read(folder/f"planet_{n_pad}.json")
    p_mine, r_mine = number(mine_, "period"), number(mine_, "planet_radius")
    mine_e = next((e for e in table if (f_res, n_pad) in e["refs"]), None)
    others = [e for e in table if e is not mine_e]
    if not others and not new and not (mine_e and len(mine_e["refs"]) > 1):
        return None
    who, star = read(folder/"identity.json") or {}, read(folder/"star.json")
    out = dict(factor=None, signals=[], rule_version=FAMILY_RULE_VERSION, self_settled=bool(mine_e and mine_e["listed_settled"]), **(dict(to_measure=new) if new else {}))
    logg, sec_names = number(star, "star_logg"), [s.get("name", "") for s in (mine_ or {}).get("sectors", [])]
    tel = rulebook.telescope(sec_names)
    crowded = (who.get("ra_deg") is None or abs(latitude(who["ra_deg"], who["dec_deg"])) < PLANE) and tel not in ("Kepler", "K2")
    alone_there = lambda p: check(p, r"the lost light comes from the star")[0] == "OK" and number(p, "neighbours_not_excluded") == 0 and not number(p, "neighbours_not_testable")
    kepler = any(str(s.get("name", "")).startswith("Kepler") for s in (mine_ or {}).get("sectors", []))
    size, size_e, mass = number(star, "star_radius"), _err(star, "star_radius"), number(star, "star_mass")
    r_mine_hi = r_mine+3*_err(mine_, "planet_radius") if r_mine else None
    span = (read(folder/"explanation.json") or {}).get("span_days") or (read(folder/"settle.json") or {}).get("span_days")
    more, cand = [], []

    for e in others:
        if e["state"] == "fallen":
            continue
        if e["state"] == "confirmed":
            if e["non_transiting"]:
                continue
            if (pub := e["published"]):
                other, pub_c = e["planet"], dict(pub, values=dict(pub["values"]))
                if not number(pub_c, "duration") and other:
                    pub_c["values"]["duration"] = dict(value=number(other, "duration"))
                if shared_clock(mine_, pub_c, span=span):
                    continue
                s_use = e["pub_star"] or star
                sz, sze = number(s_use, "star_radius") or size, _err(s_use, "star_radius") if number(s_use, "star_radius") else size_e
                cands, hi = [], []
                for src in (other, pub_c):
                    if (r := number(src, "planet_radius")):
                        cands.append(r); hi.append(r+3*_err(src, "planet_radius"))
                if sz and (dep := number(pub_c, "depth")) and dep > 0:
                    cands.append(EARTHS*sz*math.sqrt(dep*1e-6)); hi.append(EARTHS*(sz+3*sze)*math.sqrt((dep+3*_err(pub_c, "depth"))*1e-6))
                if apart(p_mine, r_mine_hi, number(pub_c, "period"), max(hi) if hi else None, mass):
                    more.append(dict(number=e["number"], name=e["name"], period=number(pub_c, "period"), radius=(cands[0] if cands else None) and round(cands[0], 2), why="others have confirmed it"))
                continue
            if not e["confirmed_since"]:
                continue
        p_k = e["planet"] if e["planet_ok"] else None
        if p_k is None or (kepler and fit_for_kepler(p_k)) or (crowded and not alone_there(p_k)) or shared_clock(mine_, p_k, span=span):
            continue
        per_k, rad_k = number(p_k, "period"), number(p_k, "planet_radius")
        if apart(p_mine, r_mine_hi, per_k, rad_k+3*_err(p_k, "planet_radius") if rad_k else None, mass):
            entry = dict(number=e["number"], name=e["name"], period=per_k, radius=rad_k and round(rad_k, 2))
            if e["state"] == "confirmed":
                entry["confirmed_since"] = True
            elif e["state"] == "own_validated":
                entry["validated_since"] = entry["own_validated"] = True
            cand.append(entry)

    small = lambda p: (number(p, "planet_radius") or math.inf) < SMALL
    block_why = ("the star is a giant, and the factor was not found for those" if logg is not None and logg < 3.5 else f"the star lies less than {PLANE:.0f} degrees from the plane of the Milky Way, where stars are crowded, and the images do not exclude every neighbour" if crowded and not alone_there(mine_) else "")
    if cand:
        out["candidate_partners"] = cand
        if block_why:
            out["candidate_factor"], out["candidate_why"] = None, block_why
        elif kepler and (kwhy := fit_for_kepler(mine_)):
            out["candidate_factor"], out["candidate_why"] = None, f"the factor of Kepler does not count for this signal: {kwhy}"
        else:
            all_p = more + cand
            c_lift, c_src = rulebook.family_factor(sec_names, not crowded and small(mine_) and any((x["radius"] or math.inf) < SMALL for x in all_p), 1+len(all_p))
            out["candidate_factor"] = c_lift
            if c_src:
                out["candidate_source"] = c_src
            if not c_lift:
                out["candidate_why"] = "nobody has published how much the other signals of a star help with these light curves"

    if block_why:
        return dict(out, why=block_why)
    out["beside"] = more
    if not more:
        return dict(out, why="no confirmed transiting partner of the star is independent of this signal"+(f". The light has {len(new)} more that nobody has listed and that two programs settle, in {', '.join(f'{x['period']:.5g}' for x in new)} days" if new else ""))
    if kepler and (why := fit_for_kepler(mine_)):
        return dict(out, why=f"the factor of Kepler does not count for this signal: {why}")
    out["signals"] = [x["number"] for x in more]
    lift, source = rulebook.family_factor(sec_names, not crowded and small(mine_) and any((x["radius"] or math.inf) < SMALL for x in more), 1+len(out["signals"]))
    return dict(out, factor=lift, source=source, why="") if lift else dict(out, why="nobody has published how much the other signals of a star help with these light curves")


def confirmed_family_info(fpp_alone, fpp_used, fam):
    """Timeless record of confirmed transiting partner(s) that granted the multiplicity factor, carried by name."""
    if not fam or not fam.get("factor") or not fam.get("signals"):
        return None
    sigs = set(fam["signals"])
    names = [x.get("name") or x["number"] for x in (fam.get("beside") or []) if x.get("number") in sigs] or list(fam["signals"])
    return dict(partners=names, partner_names=names, fpp_alone=None if fpp_alone is None else float(f"{fpp_alone:.6g}"), factor=float(fam["factor"]), fpp_with_factor=None if fpp_used is None else float(f"{fpp_used:.6g}"), rule_version=fam.get("rule_version") or FAMILY_RULE_VERSION)


def candidate_mark(fpp_alone, fpp_upper, fam, kind=None, rules=None, known=False, nfpp_plain=None):
    """Timeless mark for a signal failing FPP alone (and after confirmed partners) that would fall below FPP with candidate partner(s),
    when every other deciding rule holds or waits (NFPP-failing signals are marked and say so); never for FALSE POSITIVE, VALIDATED, KNOWN, or published."""
    if known or kind in ("FALSE POSITIVE", "VALIDATED") or not fam or fpp_alone is None or not needs_family(fpp_alone, fpp_upper) or fpp_alone < FPP:
        return None
    if fam.get("factor") and shared(fpp_alone, fam) < FPP:
        return None
    cand_factor, partners = fam.get("candidate_factor"), fam.get("candidate_partners") or []
    if not cand_factor or not partners or (fpp_with := shared(fpp_alone, dict(factor=cand_factor))) >= FPP:
        return None
    nfpp_fails = nfpp_plain is not None and nfpp_plain >= NFPP
    allowed_fail = ("the chance of another cause", "that is sure", *WAITS) + (("the part of known neighbours", "no neighbour can be the source") if nfpp_fails else ())
    if rules is not None and any(r.get("decides", True) and r["state"] == NO and not r["rule"].startswith(allowed_fail) for r in rules):
        return None
    own_val = [p["name"] for p in partners if p.get("own_validated")]
    out = dict(mark=SEVERAL_CANDIDATES, status=TO_BE_LOOKED_AT, partners=[p["name"] for p in partners], partner_numbers=[p["number"] for p in partners], partner_periods=[p.get("period") for p in partners], factor=float(cand_factor), fpp_alone=float(f"{fpp_alone:.6g}"), fpp_with_factor=float(f"{fpp_with:.6g}"), rule_version=fam.get("rule_version") or FAMILY_RULE_VERSION)
    if own_val:
        out["own_validated_partners"] = own_val
    if nfpp_fails:
        out.update(nfpp_fails=True, nfpp=float(f"{nfpp_plain:.6g}"), note=f"also fails NFPP ({nfpp_plain:.4g} >= {NFPP})")
    if any(p.get("confirmed_since") for p in partners):
        out["partner_confirmed"] = True
    if any(p.get("validated_since") for p in partners):
        out["partner_validated"] = True
    return out


def of_this(follow, n):
    """The observations without those of another signal of the star. tools/followup writes a file for each signal only once two are measured; until then followup.json has all of them: TOI-6258.01 stood there with those of .11 and .12. What names no signal is of the star and stays."""
    other = {o["id"] for o in (follow or {}).get("observations") or [] if o.get("candidate") and o.get("id") and str(o["candidate"]).zfill(2) != str(n).zfill(2)}
    if not other:
        return follow
    keep = lambda key, name: [x for x in follow.get(key) or [] if name(x) not in other]
    return dict(follow, observations=keep("observations", lambda o: o.get("id")), contradictions=keep("contradictions", lambda c: c.get("observation")), checks=keep("checks", lambda c: str(c.get("what")).split(":")[0]))


PLANET_SCENARIOS = ("TP", "PTP", "DTP")
OWN_SCENARIOS = ("TP", "EB", "EBx2P", "PTP", "PEB", "PEBx2P", "STP", "SEB", "SEBx2P", "DTP", "DEB", "DEBx2P", "BTP", "BEB", "BEBx2P")
SHARES = (*OWN_SCENARIOS, "neighbours")
CHANCES = ("fpp", "nfpp", "fpp_plain", "nfpp_plain")
COMPANION = ("companion_chance_planet", "companion_chance_pair")


def _finite(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def _try_float(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def _close(a, b, by=1e-4):
    return abs(a-b) <= by*max(abs(a), abs(b))+1e-12


def left_out(odds):
    """{scenario: the share of it that other evidence leaves}, as the record itself names them. The table of the trials has them whole."""
    why = next((c.get("why") or "" for c in (odds or {}).get("checks", []) if c.get("what") == "a pair of stars ruled out by speeds"), "")
    m = re.search(r"So the scenarios ([\w, ]+) are left out", why)    # a record from before 28 December 2026
    if m:
        return {x.strip(): 0. for x in m[1].split(",")}
    return {k: float(left) for k, left in re.findall(r"(\w+) ([\d.e-]+)(?:, |\. The table)", why.partition("keep this share: ")[2])}


def trial_share(t, key, gone):
    """The chance or scenario share of one trial without these scenarios: the others share the whole, matching fpp.without(). A light curve that hardly anything else fits stays as it is."""
    x = sum(float(t[k])*(1-left) for k, left in gone.items()) if gone else 0.
    nfpp, nfpp_plain = float(t["nfpp"]), float(t.get("nfpp_plain", t["nfpp"]))
    if not gone or max(x, x*(1-nfpp_plain)/max(1-nfpp, 1e-300)) > .9:
        return float(t[key])
    if key in ("fpp_plain", "nfpp_plain"):
        plain = x*(1-nfpp_plain)/(1-nfpp) if nfpp < 1 else 0.
        return max((float(t[key])-(plain if key == "fpp_plain" else 0.))/(1-plain), 0.)
    if key in OWN_SCENARIOS:
        return float(t[key])*gone.get(key, 1.)/(1-x)
    if key == "neighbours":
        return float(t["neighbours"])/(1-x)
    return max((float(t[key])-(x if key == "fpp" else 0.))/(1-x), 0.)


def odds_record(folder, n, strict=True):
    """The ONE function that reads an odds record (fpp_NN.json + fpp_NN_trials.csv, header via csv.reader).
    With strict=True (default), returns (record_dict, [], n_trials) only if the record is whole: every chance and share that this program version
    writes is present, a finite number, and equals what the trials of every run (main and depends_on) give, with no
    blank cell in any row (but the companion chances of a run that is not the main one: they are worked out for the main run alone). Else returns (None, reasons, n_trials).
    With strict=False, returns the parsed fpp_NN.json dict without validating trials (used for local partner screening)."""
    folder = Path(folder)
    jpath, tpath = folder/f"fpp_{n}.json", folder/f"fpp_{n}_trials.csv"
    if not jpath.is_file():
        return None, [f"signal {n}: no odds file"], 0
    r = read(jpath)
    if not isinstance(r, dict) or not isinstance(r.get("values"), dict):
        return None, [f"signal {n}: odds file is malformed"], 0
    try:
        image_rights.validate(folder, r)
    except (KeyError, ValueError, OSError, TypeError, AttributeError) as exc:
        return None, [f"signal {n}: invalid image evidence ({exc}), rerun the odds"], 0
    source = folder/"companions.json"
    listed = r.get("listed_companions") or {}
    if source.is_file() or listed:
        if not isinstance(listed, dict) or not source.is_file() or listed.get("input_sha256") != hashlib.sha256(seal.using(source).read_bytes()).hexdigest():
            return None, [f"signal {n}: listed companions changed or missing, rerun the odds"], 0
        if listed.get("incomplete") or listed.get("missing") or listed.get("velocity_guard"):
            return None, [f"signal {n}: unresolved listed companion inputs"], 0
        radius = _finite(listed.get("radius_earth"))
        factor = _finite(listed.get("radius_factor"))
        original = _finite(listed.get("original_radius_earth"))
        if not (original and original > 0 and factor and factor >= 1 and radius
                and radius == number(r, "planet_radius_diluted") and _close(original*factor, radius)):
            return None, [f"signal {n}: inconsistent listed companion radius"], 0
    if not strict:
        return r, [], 0
    if not tpath.is_file():
        return None, [f"signal {n}: trials file is missing — work the odds out again"], 0
    try:
        with seal.using(tpath).open(newline="") as fh:
            raw = list(csv.reader(fh))
    except OSError as exc:
        return None, [f"signal {n}: cannot read trials ({exc})"], 0
    if len(raw) < 2:
        return None, [f"signal {n}: trials file has no rows"], 0
    header = [c.strip() for c in raw[0]]
    if any(not c for c in header) or len(header) != len(set(header)) or "run" not in header or "seed" not in header:
        return None, [f"signal {n}: malformed trials header"], 0
    wrong, runs, n_trials = [], {}, 0
    for idx, row in enumerate(raw[1:], 2):
        if len(row) != len(header):
            wrong.append(f"signal {n}: row {idx} has {len(row)} cells, header has {len(header)}")
            continue
        blank_cols = [header[i] for i, cell in enumerate(row) if cell.strip() == ""]
        if row[header.index("run")].strip() != "main":    # the companion chances belong to the main run alone: a row of another run has none
            blank_cols = [k for k in blank_cols if k not in COMPANION]
        if blank_cols:
            wrong.append(f"signal {n}: row {idx} has blank cell(s) in {', '.join(blank_cols[:4])}")
            continue
        t = dict(zip(header, row))
        bad_num = [k for k in header if k not in ("run", "seed") and not (k in COMPANION and not t[k].strip()) and _finite(_try_float(t[k])) is None]
        if bad_num:
            wrong.append(f"signal {n}: row {idx} has non-numeric value in {', '.join(bad_num[:4])}")
            continue
        runs.setdefault(t["run"], []).append(t)
        n_trials += 1
        if all(k in t for k in PLANET_SCENARIOS) and "fpp" in t and abs(1-sum(float(t[k]) for k in PLANET_SCENARIOS)-float(t["fpp"])) > 1e-5:
            wrong.append(f"signal {n}, {t['run']}, trial {t['seed']}: its cases do not add up to its chance")
    gone = left_out(r)
    val = lambda k: _finite((r["values"].get(k) or {}).get("value")) if isinstance(r["values"].get(k), dict) else None
    has_comp = any(ck in header for ck in COMPANION) or any(ck in r["values"] and isinstance(r["values"][ck], dict) and r["values"][ck].get("value") is not None for ck in COMPANION)
    if "fpp_plain" not in header or "nfpp_plain" not in header or val("fpp_plain") is None or val("nfpp_plain") is None:
        wrong.append(f"signal {n}: plain chances (fpp_plain, nfpp_plain) missing — work the odds out again")
    for col in (*CHANCES, *SHARES, *(COMPANION if has_comp else ()), *gone):
        if col not in header:
            wrong.append(f"signal {n}: the trials lack the column {col} — work the odds out again")
    if wrong:
        return None, wrong, n_trials
    main_rows = runs.get("main", [])
    if not main_rows:
        return None, [f"signal {n}: no trials of the run 'main'"], n_trials
    for key in CHANCES:
        v = val(key)
        if v is None:
            wrong.append(f"signal {n}, main: the record lacks {key}")
            continue
        m = statistics.fmean(trial_share(t, key, gone) for t in main_rows)
        if not _close(m, v, 1e-4):
            wrong.append(f"signal {n}, main: the trials give {key} {m:.6g}, the record {v:.6g}")
    extra_shares = [k[6:] for k in r["values"] if k.startswith("share_") and k[6:] not in SHARES]
    for s in (*SHARES, *extra_shares):
        if s not in header:
            wrong.append(f"signal {n}, main: the trials lack the column {s}")
            continue
        sv = val(f"share_{s}")
        m = statistics.fmean(trial_share(t, s, gone) for t in main_rows)
        if sv is None:
            wrong.append(f"signal {n}, main: the record lacks share_{s} (trials give {m:.6g})")
        elif not _close(m, sv, 6e-4 if 0 < gone.get(s, 0) < 1 else 1e-4):    # records up to odds-1.0 tell the share left with four digits: up to 5e-4 of it
            wrong.append(f"signal {n}, main: the trials give share_{s} {m:.6g}, the record {sv:.6g}")
    if has_comp:
        for ck in COMPANION:
            cv = val(ck)
            m = statistics.fmean(float(t[ck]) for t in main_rows)
            if cv is None:
                wrong.append(f"signal {n}, main: the record lacks {ck} (trials give {m:.6g})")
            elif not _close(m, cv, 1e-4):
                wrong.append(f"signal {n}, main: the trials give {ck} {m:.6g}, the record {cv:.6g}")
    for dep in r.get("depends_on") or []:
        what = dep.get("what")
        rows_w = runs.get(what, [])
        if not rows_w and all(dep.get(k) is None for k in CHANCES):
            continue
        if not rows_w:
            wrong.append(f"signal {n}: no trials of the run {what!r}")
            continue
        for key in CHANCES:
            v = _finite(dep.get(key))
            if v is None:
                wrong.append(f"signal {n}, {what}: the record lacks {key}")
                continue
            m = statistics.fmean(trial_share(t, key, gone) for t in rows_w)
            if not _close(m, v, 1e-4):
                wrong.append(f"signal {n}, {what}: the trials give {key} {m:.6g}, the record {v:.6g}")
    if wrong:
        return None, wrong, n_trials
    return r, [], n_trials


def with_speeds(folder, planet):
    """Gaia's single speeds of the star, if the record has them, beside the measured planet."""
    f = Path(folder)/speeds.FILE
    if planet and f.is_file():
        planet = dict(planet)
        planet["speeds"] = speeds.read(seal.using(f).read_text())
        planet["speeds_say_nothing"] = speeds.usable(((read(Path(folder)/"catalogues.json") or {}).get("gaia_dr4") or {}).get("all_source_rvs"), planet["speeds"])
        if planet["speeds_say_nothing"]:
            planet["speeds"] = []
    return planet


def record_odds(folder, n):
    """Use a saved match or verified absence, otherwise search the local tables."""
    folder = Path(folder)
    path = folder/"refereed_odds.json"
    doc = answer.required_object(path) if path.exists() or path.is_symlink() else None
    if refereed_absence(doc, n).state == "NOTHING":
        return doc
    if refereed_odds(None, lambda _: False, refereed=doc, number_=n):
        return doc
    import refereed
    result = refereed.lookup_tables(folder, n)
    if result.state == "FOUND":
        return {"entries": result.value}
    return {"absent": {str(n).zfill(2): result.json()}}


def required_odds(folder, n):
    doc = record_odds(folder, n)
    if proof := (doc.get("absent") or {}).get(str(n).zfill(2)):
        answer.Answer(**proof).require()
    return doc


def inputs(folder, n, alone=False):
    """Everything that the rules look at, from the files of a record."""
    here = lambda name: read(Path(folder)/name)
    identity = answer.required_object(Path(folder)/"identity.json")
    planet = answer.required_object(Path(folder)/f"planet_{n}.json")
    signals_doc = here("signals.json") or {}
    mine = next((s for s in signals_doc.get("signals", []) if str(s.get("number")).zfill(2) == str(n)), {})
    if planet:
        info = beats.period_of(folder, n)
        if info and info.get("explained") is not None:
            planet = dict(planet, explained=info["explained"])
        if mine.get("listed_by") == "this project":
            planet = dict(planet, only_ours=True)
        dr25 = kepler_noise.dr25_row(signals_doc, n, period=number(planet, "period"))
        if dr25 is not None:
            planet = dict(planet, kepler_dr25=dr25)
    planet = with_speeds(folder, planet)
    fpp_d, odds_why, _ = odds_record(folder, n)
    sigs = signals_doc.get("signals") or []
    pfiles = sorted(Path(folder).glob("planet_*.json"))
    n_sigs = max(len(sigs), len(pfiles))
    single_sig = n_sigs == 1 if n_sigs else None
    p_chosen = prior_of(folder, n)
    p_extra = here("prior.json") if is_prior_old(p_chosen) else None
    return dict(family=None if alone else family(folder, n), planet=planet, fpp=fpp_d, odds_why=odds_why, star=with_alone(folder, companion_numbers.refresh(folder, here("star.json"))), follow=here(f"followup_{n}.json") or of_this(here("followup.json"), n), prior=p_chosen, number_=n, unanswered=open_parts(folder), spare=spare_parts(folder), explained=explained_odds(folder, n), single_signal=single_sig, identity=identity, prior_new=p_extra, model=read_model(Path(folder)/f"planet_{n}_model.csv"), waves_explained=explained_waves(folder, n), refereed=required_odds(folder, n), settlement=here("settle.json"))


def sourced(out, planet):
    """Every rule gets its source for the telescope of this signal. Without one it is shown and does not decide. For the few rules without which nothing can be validated, a missing source is an open rule."""
    tel = rulebook.telescope([s.get("name") for s in (planet or {}).get("sectors", [])])
    for r in out:
        r["decides"], r["source"], r["not_chosen"], word = rulebook.source_of(r["rule"], tel)
        if r.pop("missing_input", False) and r["state"] == OPEN:
            r["decides"] = True
        elif not r["decides"] and any(r["rule"].startswith(c) for c in rulebook.CORE):
            r.update(decides=True, state=OPEN if r["state"] == YES else r["state"], why=r["why"]+f". For {tel or 'light of several telescopes'} no published limit is known here")
        elif word:
            r["shown_because"] = word


WAITS = ("the search for earlier work was complete", "every archive that was asked", "our answer explains all the light")    # these wait for an answer from outside, and the last one for ours


def settle(out, planet, fpp, star):
    """The verdict from the states of the rules that decide."""
    out = [r for r in out if r.get("decides", True)]
    if any(r["another_cause"] for r in out):
        return "FALSE POSITIVE"
    if planet is None or fpp is None and not strength(planet)[2] is False and not ((star or {}).get("values") and number(star, "star_radius") is None):    # for a signal that is too weak anyway nobody works out odds
        return "UNDECIDED"
    against = [r for r in out if r["state"] != YES]
    if against and any(r["state"] == EXPLAIN for r in against) and all(r["state"] == EXPLAIN or r["rule"].startswith(WAITS) for r in against):
        return EXPLAIN
    if against and all(r["rule"].startswith(WAITS) for r in against):    # a silent archive says nothing against the planet and nothing for it. TOI-6703 b was called a candidate for an evening because VizieR was down
        return "UNDECIDED"
    return "CANDIDATE" if against else "VALIDATED"


LOUD = 3.    # times the noise that single measurements promise: from there on the formal error says nothing, and the light curve is left out where it alone is asked


def formal(planet):
    """The depth over its formal error, from the noise of single measurements alone. None if the record does not have what it takes."""
    rows = [s for s in (planet or {}).get("sectors", []) if s.get("white_ppm") and s.get("cadence_s")]
    rows = [s for s in rows if (s.get("noise_factor") or 1.) <= LOUD] or rows
    white = {s["name"]: (s["white_ppm"], s["cadence_s"]) for s in rows}
    hours, w, dw = number(planet, "duration"), 0., 0.
    for t in (planet or {}).get("transits", []):
        if t.get("state") == "kept" and t.get("sector") in white and t.get("depth_ppm") is not None and (t.get("observed_hours") or hours):
            noise, pace = white[t["sector"]]
            n = (t.get("observed_hours") or hours)*3600/pace/noise**2
            if planet.get("dip_mixture"):
                n *= t.get("dip_weight", 1.)
            w, dw = w+n, dw+t["depth_ppm"]*n
    return dw/math.sqrt(w) if w else None


OWN_SIGNAL = "my record takes this signal from my own search and not from someone else's list"    # that is what only_ours means: listed_by "this project" in signals.json. Others may have listed it all the same, before or after


def only_ours(why):
    """Does the sentence of a saved rule say that? Until 31 December 2026 it said that nobody else has listed the signal."""
    return OWN_SIGNAL in why or "nobody else has listed this signal" in why


def strength(planet):
    """The signal over the noise with the flicker of the star in it, the same with the formal error alone, and whether both are enough."""
    snr, deep, err = number(planet, "signal_to_noise"), number(planet, "depth_mean"), ((planet or {}).get("values", {}).get("depth_mean") or {}).get("err_plus")
    if snr is None and deep and err:
        snr = deep/err
    plain = formal(planet) if snr is not None else None
    return snr, plain, None if snr is None else bool((plain if plain is not None else snr) >= SNR and (snr >= SNR or not (planet or {}).get("only_ours")))


def fast(seconds, names):
    """Are the data fast enough for the method? names: the light curves that were used."""
    return seconds <= 1.01*(1800. if names and all(re.match(r"(?i)k2|kepler", str(x)) for x in names) else CADENCE)    # the clock of the star is not that of the spacecraft: 600.02 s


def fast_transits(planet, mission=None):
    """(fast_count, slow_count) among transits that fpp.fold() uses (state 'kept' or 'half'), optionally restricted to one mission."""
    pace = {s["name"]: float(s["cadence_s"]) for s in (planet or {}).get("sectors") or [] if s.get("name") and s.get("cadence_s")}
    trs = [t for t in (planet or {}).get("transits") or [] if t.get("state") in ("kept", "half") and t.get("sector")
           and (not mission or t["sector"].split()[0].upper() == mission.upper())]
    n_fast = sum(1 for t in trs if t["sector"] in pace and fast(pace[t["sector"]], [t["sector"]]))
    return n_fast, len(trs)-n_fast


def odds_pace(planet, fpp=None, used=None):
    """One truth for the pace of the light in the odds: (slowest cadence in seconds, sector names) from the transits really folded
    (`used` from fpp.py, or fpp's 'light curve and apertures of the same sectors' list), each looked up in `planet['sectors']`.
    The old median `cadence` in fpp_NN.json is never trusted when the used list can be looked up."""
    by_sec = {s["name"]: float(s["cadence_s"]) for s in (planet or {}).get("sectors") or [] if s.get("name") and s.get("cadence_s")}
    names, looked = [], []
    if used is not None:
        for s in used:
            n = s.name if hasattr(s, "name") else str(s)
            names.append(n)
            c = by_sec.get(n)
            if c is None and hasattr(s, "cad") and s.cad:
                c = float(s.cad)*86400
            if c is not None:
                looked.append(c)
    elif fpp:
        sec_why = check(fpp, r"^light curve and apertures of the same sectors$")[1]
        if ":" in sec_why:
            names = [x.strip() for x in sec_why.split(":", 1)[1].split(".", 1)[0].split(",") if x.strip()]
            looked = [by_sec[n] for n in names if n in by_sec]
        if not names:
            mis_why = check(fpp, r"^mission and colours$")[1]
            if ":" in mis_why and mis_why.split(":", 1)[0].strip():
                names = [mis_why.split(":", 1)[0].strip()]
    if looked:
        return max(looked), names
    cad = number(fpp, "cadence")
    if cad is None:
        cad = number(planet, "cadence_seconds") or (max(by_sec.values()) if by_sec else None)
    if not names:
        names = [x.get("name") for x in (planet or {}).get("sectors", []) if x.get("name")]
    return cad, names


def pace_state(planet, fpp=None):
    """One function for the pace rule before and after the odds (always delegates to fast(); no second copy of the limit).
    Before the odds (fpp is None): stops (False) only when no odds with allowed light are possible (<3 fast TESS transits
    and no Kepler/K2 light); otherwise returns (None, 'not tested yet: the odds decide').
    After the odds (fpp is not None): judges the light actually used in the odds, per sector via fast(), so Kepler/K2
    light counts as allowed also in mixed stars (Kepler+TESS, K2+TESS)."""
    by_sec = {s["name"]: float(s["cadence_s"]) for s in (planet or {}).get("sectors") or [] if s.get("name") and s.get("cadence_s")}
    kk_secs = [s for s in (planet or {}).get("sectors") or [] if re.match(r"(?i)k2|kepler", str(s.get("name") or ""))]
    has_kk = any(s.get("cadence_s") is None or fast(float(s["cadence_s"]), [s["name"]]) for s in kk_secs)
    n_fast_tess, _ = fast_transits(planet, "TESS")
    if fpp is None:
        cad, names = odds_pace(planet, None)
        if cad is None:
            return None, "not known"
        all_sec_ok = all(fast(c, [n]) for n, c in by_sec.items()) if by_sec else fast(cad, names)
        if all_sec_ok or has_kk or n_fast_tess >= 3:
            return None, "not tested yet: the odds decide"
        return False, f"one measurement every {cad:.0f} s. The authors of the method could not confidently validate planets with 30-minute data"
    cad, names = odds_pace(planet, fpp)
    if cad is None:
        return None, "not known"
    looked = [(n, by_sec[n]) for n in names if n in by_sec]
    pace_ok = all(fast(c, [n]) for n, c in looked) if looked else fast(cad, names)
    n_fast, _ = fast_transits(planet, names[0].split()[0] if names else None)
    if not pace_ok and (has_kk or n_fast >= 3):
        return None, (f"one measurement every {cad:.0f} s in the old odds. With {n_fast} faster transits in the record, the odds have to be computed again"
                      if n_fast >= 3 else
                      f"one measurement every {cad:.0f} s in the old odds. With Kepler or K2 light in the record, the odds have to be computed again")
    return pace_ok, (
        f"one measurement every {cad:.0f} s"
        + (". With Kepler and K2, planets were validated at this pace" if cad > 1.01*CADENCE and pace_ok else
           ". The authors of the method could not confidently validate planets with 30-minute data" if cad > 1.01*CADENCE else "")
    )


def seen_by_all(planet, n):
    """How many transits were seen, by whichever telescope. The depth comes from one telescope, and transits_used counts its transits alone. tools/measure leaves another one out if it does not see the dip (5 sigma), and
    says so if its dip is of another depth. Two transits of K2-18 b by K2 and two by TESS, 3029 +- 52 and 3065 +- 228 ppm deep, are four. (number, what is told, how many more)"""
    if n is None:
        return n, "", 0
    by, main = {}, None
    for t in planet.get("transits") or []:
        if t.get("state") == "kept" and t.get("sector"):
            by.setdefault(t["sector"].split()[0], set()).add(t.get("n"))
    main = next((m[1] for c in planet.get("checks") or [] if (m := re.match(r"depth in \S+ against (\S+)$", c["what"])) and m[1] in by), None)
    if main is None:
        return n, "", 0
    good = [tel for tel in by if tel != main and check(planet, rf"^depth in {tel} against {main}$")[0] == "OK"]
    more = len(set().union(*(by[t] for t in good))-by[main]) if good else 0
    return n+more, f" by {main}, {more} more by {' and '.join(good)}, as deep" if more else "", more


TOO_SURE = "In an exam with planted planets 9 of 285 settled answers were wrong, far more than such numbers allow, so it is too small"    # an answer from before honest.py, which corrects for that. .local/next.md, 27 December 2026: 8 of 222 and 1 of 63


def corrected(x):
    """The chance that a settled period is wrong, in words."""
    h = x.get("honest")
    if not h:
        return TOO_SURE
    second = {None: "No second program was asked", True: "A second program, blind on the same light, settles the same period", False: "A second program, blind on the same light, does not settle it, and that counts against it"}[h.get("second_opinion")]
    return f"The equation alone says {h['by_the_equation']:.2g}. The rest is what it cannot weigh: of {h['learned']['signals']} periods that it settled for planted planets, {h['learned']['wrong']} were wrong. {second}"


def wrong_period(planet):
    """(the chance that the period is not the one that was measured, in words), as tools/explain has it. (None, words) if it cannot say, and (None, None) if the record is from the time before it said so.
    settled: the corrected chance (honest.py). open: 1 less the chance of the period that was measured, so that the dips came once is in it. Periods that are one within the error of the period are one already in the answer (explain.one_clock)."""
    x, p = (planet or {}).get("explained") or {}, number(planet, "period")
    if "chance" not in x:
        return None, None
    if x["end"] == "not asked" or not p:
        return None, "the period was not asked of the light"
    if x["end"] == "one dip":
        return 1., "only one dip was seen"
    span = (x.get("last") or 0)-(x.get("first") or 0)
    one = [x["period"], *(o["period"] for o in x.get("same_clock") or ())]
    alike = lambda q: abs(math.log(q/p)) <= max(x["hours"]/24/max(span, q), 2e-5)    # the clocks part by less than one length over the light, as everywhere (honest.same_period). An alias, one orbit more in a gap of years, can lie within a thousandth
    if x["end"] == "settled" and (alike(x["period"]) or min(one) <= p <= max(one)) and not x.get("honest"):
        return None, f"tools/explain is from before it corrected its chances. {TOO_SURE}. It has to be asked again"
    if x["end"] == "settled" and (alike(x["period"]) or min(one) <= p <= max(one)):
        return x["chance_of_error"], f"{x['chance_of_error']:.2g} that the period is another one. {corrected(x)}"
    here = next((c["chance"] for c in sorted([x, *x["others"]], key=lambda c: abs(math.log(c["period"]/p))) if alike(c["period"])), 0.)    # the one that was measured, and not another one that is only near to it
    return 1-here, f"{1-here:.2g} that the period is another one, or that the dips came only once: the light leaves it open and gives {p:.5g} days {here:.2g}"+(f". {corrected(x)}" if x.get("honest") else "")


def by_scatter(planet):
    """Odd against even once more, by another way: the mean depth of the transits measured one by one, with the error that their own scatter gives. A noise with a memory is in it, as in the second method of Collier et al. (2026,
    section 4.2.1). (sigma or None, the smaller number of transits on one side)"""
    sides = [[t["depth_ppm"] for t in (planet or {}).get("transits", []) if t.get("state") == "kept" and t.get("depth_ppm") is not None and t.get("n") is not None and t["n"] % 2 == k] for k in (0, 1)]
    few = min(map(len, sides))
    if few < 3:
        return None, few
    mean = [statistics.fmean(x) for x in sides]
    err = math.hypot(*(statistics.stdev(x)/math.sqrt(len(x)) for x in sides))
    return (abs(mean[0]-mean[1])/err if err else math.inf if mean[0] != mean[1] else 0.), few


def odd_even_limit(planet, odd):
    """How far apart odd and even transits may be, in sigma: (limit of the first measurement, the second measurement or None, what is told). K2: 5 sigma (Zink et al. 2021, section 3.4.5). TESS: 3 sigma, if a second measurement that knows the
    noise with a memory says so too, and 10 where that one needs more than there is, fewer than three on one side (Collier et al. 2026, section 4.2.1). Kepler: 3 sigma (Rowe et al. 2014, section 5.5), which they then looked at."""
    names = [x.get("name") for x in (planet or {}).get("sectors", [])]
    tel = str(rulebook.telescope(names))
    if tel == "K2":
        return 5., None, ""
    if tel != "TESS":
        return 3., None, ""
    other, few = by_scatter(planet)
    if odd is None or odd <= 3 or not any(t.get("depth_ppm") is not None for t in (planet or {}).get("transits", [])):    # an old record without its single transits cannot be asked a second way
        return 3., None, ""
    if other is None:
        return 10., None, f". Only {few} on one side, so nobody can measure the noise with a memory, and the limit is 10 then"
    return 3., other, f", and {other:.1f} by the scatter of the single ones. Both have to be above 3"


def surely_double(fpp):
    """The odds if the star has a companion for certain: (FPP, NFPP as TRICERATOPS would print it) or None. So the RAVEN pipeline takes a star with RUWE above 1.4 (Hadjigeorghiou et al. 2026, section 2.7.2): the share of stars with a companion, by which the prior of each scenario with a bound
    companion is multiplied, is set to 1, and nothing else changes: the star is not left out, and pairs behind it and the neighbours keep their weight.
    TRICERATOPS has the same factor in PTP, PEB, STP and SEB: the chance of a companion that nobody would have seen. fpp.bound() tells its mean, and here it is divided out. What is then certain leaves nothing to the twins without a companion, TP and EB. An unseen companion that nobody could have missed
    has a small chance and is certain all the same: then it stands where no image reaches, and its scenarios count for as much more. Until 28 December 2026 PTP/TP stood for that chance, which is right only if a planet fits the light with the companion as well as without."""
    planet_, pair_ = number(fpp, "companion_chance_planet"), number(fpp, "companion_chance_pair")
    if not planet_ or not pair_:
        return None
    share = lambda *names: sum(number(fpp, f"share_{k}{x}") or 0. for k in names for x in ("", "x2P"))
    near = number(fpp, "nfpp") or 0.
    plain = number(fpp, "nfpp_plain") if number(fpp, "nfpp_plain") is not None else near
    good, bad = share("PTP")/planet_+share("DTP"), share("STP")/planet_+share("SEB", "PEB")/pair_+share("DEB", "BTP", "BEB")
    if not good+bad:
        return None
    printed = (good+bad)*(1-plain)/max(1-near, 1e-12)    # the same without the correction for the light of a neighbour
    bad_p = bad*(1-plain)/max(1-near, 1e-12)
    fpp_both = max((bad+near)/(good+bad+near), (bad_p+plain)/(printed+plain) if printed+plain else 0.)
    nfpp_both = max(near/(good+bad+near), plain/(printed+plain) if printed+plain else 0.)
    return fpp_both, nfpp_both


def two_lights(star, planet):
    """Is the companion one whose own light or eclipse Gaia saw, or one on the very orbit of the dips? No published validation takes such a star (Mayo et al. 2018, section 5.2: no composite spectrum). The words, or nothing."""
    p = number(planet, "period")
    for c in (star or {}).get("checks", []):
        why = c.get("why") or ""
        if not re.search(r"signs? of a companion", c["what"]) or c["state"] != "DIFFERS":
            continue
        if re.search(r"solution \w*(?:SB2|Eclipsing)|double lines", why):
            return why
        m = re.search(r"an orbit of ([\d.eE+]+) days", why)
        if m and p and any(abs(float(m[1])*k/p-1) < .01 for k in (.5, 1, 2)):
            return why+", the orbit of the dips"
    return ""


WAVES_SEED, WAVES_FAST, WAVES_DEEP = 145, 2000, 50000
WAVES_LIMIT = RARE/2    # one-sided 3 sigma (0.00135)


def _betacf(a, b, x):
    fpmin, qab, qap, qam = 1e-300, a+b, a+1., a-1.
    c, d = 1., 1.-qab*x/qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1./d
    h = d
    for m in range(1, 201):
        m2 = 2*m
        aa = m*(b-m)*x/((qam+m2)*(a+m2))
        d = 1.+aa*d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.+aa/c
        if abs(c) < fpmin:
            c = fpmin
        d = 1./d
        h *= d*c
        aa = -(a+m)*(qab+m)*x/((a+m2)*(qap+m2))
        d = 1.+aa*d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.+aa/c
        if abs(c) < fpmin:
            c = fpmin
        d = 1./d
        delta = d*c
        h *= delta
        if abs(delta-1.) < 3e-15:
            break
    return h


def _betainc(a, b, x):
    if x <= 0.:
        return 0.
    if x >= 1.:
        return 1.
    bt = math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log(1.-x))
    return bt*_betacf(a, b, x)/a if x < (a+1.)/(a+b+2.) else 1.-bt*_betacf(b, a, 1.-x)/b


def _student_sf(z, dof):
    """Upper-tail Student-t survival function P(T_dof > z) for z >= 0 (standard library only)."""
    return .5 if z <= 0. else .5*_betainc(dof/2., .5, dof/(dof+z*z))


def _norm_isf(p):
    """Inverse upper-tail normal survival function for 0 < p <= 0.5 (standard library only)."""
    if p >= .5:
        return 0.
    if p <= 0.:
        return math.inf
    lo, hi, inv_s2 = 0., max(1., math.sqrt(-2.*math.log(p))+1.), 1./math.sqrt(2.)
    for _ in range(70):
        mid = .5*(lo+hi)
        if .5*math.erfc(mid*inv_s2) > p:
            lo = mid
        else:
            hi = mid
    return .5*(lo+hi)


def _solve3(A, b):
    """Solve 3x3 linear system A x = b and return (x, A^-1), or (None, None) if singular."""
    (a00, a01, a02), (a10, a11, a12), (a20, a21, a22) = A
    c00, c01, c02 = a11*a22-a12*a21, -(a10*a22-a12*a20), a10*a21-a11*a20
    c10, c11, c12 = -(a01*a22-a02*a21), a00*a22-a02*a20, -(a00*a21-a01*a20)
    c20, c21, c22 = a01*a12-a02*a11, -(a00*a12-a02*a10), a00*a11-a01*a10
    det = a00*c00+a01*c01+a02*c02
    if not math.isfinite(det) or abs(det) <= 1e-300:
        return None, None
    inv = ((c00/det, c10/det, c20/det), (c01/det, c11/det, c21/det), (c02/det, c12/det, c22/det))
    return tuple(sum(inv[i][j]*b[j] for j in range(3)) for i in range(3)), inv


def _main_kept(planet):
    """Kept transits belonging to the main telescope of planet_NN.json."""
    kept_all = [t for t in (planet or {}).get("transits") or [] if t.get("state") == "kept"]
    tels = list(dict.fromkeys(t["sector"].split()[0] for t in kept_all if t.get("sector")))
    if len(tels) <= 1:
        return kept_all
    dm = number(planet, "depth_mean")
    if dm is None:
        return kept_all
    best_tel, best_diff = tels[0], math.inf
    for tel in tels:
        sub = [t for t in kept_all if t["sector"].startswith(tel+" ") and _finite(t.get("depth_ppm")) is not None and _finite(t.get("depth_err_ppm")) is not None and t["depth_err_ppm"] > 0]
        if sub:
            w = sum(1./t["depth_err_ppm"]**2 for t in sub)
            m = sum(t["depth_ppm"]/t["depth_err_ppm"]**2 for t in sub)/w
            if abs(m-dm) < best_diff:
                best_diff, best_tel = abs(m-dm), tel
    return [t for t in kept_all if t["sector"].startswith(best_tel+" ")]


def odd_even_times_from_transits(planet):
    """Odd against even transit timing shift worked out from the single times in planet_NN.json (standard library only, matching measure.py:odd_even_times)."""
    kept = _main_kept(planet)
    if len(kept) < 4:
        return None
    n_odd = sum(1 for t in kept if t.get("n") is not None and t["n"] % 2 == 1)
    n_even = sum(1 for t in kept if t.get("n") is not None and t["n"] % 2 == 0)
    if min(n_odd, n_even) < 2:
        return None
    clear = [t for t in kept if t.get("timed") and t.get("n") is not None
             and _finite(t.get("depth_ppm")) is not None and _finite(t.get("depth_err_ppm")) is not None
             and t["depth_err_ppm"] > 0 and t["depth_ppm"] > 5.*t["depth_err_ppm"]
             and _finite(t.get("late_min")) is not None and _finite(t.get("late_from_min")) is not None
             and _finite(t.get("late_to_min")) is not None]
    c_odd = sum(1 for t in clear if t["n"] % 2 == 1)
    if not (len(clear) >= 4 and min(c_odd, len(clear)-c_odd) >= 2 and len(clear) >= .6*len(kept)):
        return None
    ms = [float(t["n"]) for t in clear]
    span = max(ms)-min(ms)
    if span <= 0.:
        return None
    mean_m = statistics.fmean(ms)
    rows_x, ys = [], []
    for t, m in zip(clear, ms):
        w = 1./max((t["late_to_min"]-t["late_from_min"])/2., 1.)
        rows_x.append((w, w*(m-mean_m)/span, w*(.5 if int(m) % 2 == 0 else -.5)))
        ys.append(w*(t["late_min"]+float(t.get("beside_the_beat_min") or 0.)))
    A = [[sum(r[i]*r[j] for r in rows_x) for j in range(3)] for i in range(3)]
    b = [sum(r[i]*y for r, y in zip(rows_x, ys)) for i in range(3)]
    fit_, inv = _solve3(A, b)
    if fit_ is None or inv[2][2] <= 0.:
        return None
    dof = len(clear)-3
    rss = sum((y-sum(r[j]*fit_[j] for j in range(3)))**2 for r, y in zip(rows_x, ys))
    more = max(rss/dof, 1.)
    err = math.sqrt(inv[2][2]*more)
    if err <= 0. or not math.isfinite(err):
        return None
    z = abs(fit_[2])/err
    sig = _norm_isf(_student_sf(z, dof)) if more > 1. else z
    return dict(shift=fit_[2], err=err, sigma=sig, used=len(clear), more=more)


def _light_allows_odd_even_times(planet):
    """True when the light has enough strong odd and even transits (or single-transits measurement failed) to ask odd/even transit times."""
    if check(planet, r"^single transits$")[0] == "NOT DONE":
        return True
    kept = _main_kept(planet)
    if len(kept) < 4 or not any("timed" in t for t in kept):
        return False
    odd = [t for t in kept if t.get("n") is not None and t["n"] % 2 == 1]
    even = [t for t in kept if t.get("n") is not None and t["n"] % 2 == 0]
    if min(len(odd), len(even)) < 2 or any("beside_the_beat_min" in t for t in kept):
        return False
    for side in (odd, even):
        pts = [t for t in side if _finite(t.get("depth_ppm")) is not None and _finite(t.get("depth_err_ppm")) is not None and t["depth_err_ppm"] > 0]
        if not pts:
            return False
        w = sum(1./t["depth_err_ppm"]**2 for t in pts)
        m = sum(t["depth_ppm"]/t["depth_err_ppm"]**2 for t in pts)/w
        if m <= 5.*(w**-.5):
            return False
    return True


def read_model(path):
    """Read planet_NN_model.csv as (tuple(hours), tuple(flux_ppm)), or None if absent."""
    p = Path(path)
    if not p.is_file():
        return None
    xs, ys = [], []
    try:
        with seal.using(p).open(newline="") as fh:
            rdr = csv.reader(fh)
            next(rdr, None)
            for row in rdr:
                if len(row) >= 2:
                    x, y = _try_float(row[0]), _try_float(row[1])
                    if x is not None and y is not None and math.isfinite(x) and math.isfinite(y):
                        xs.append(x)
                        ys.append(y)
    except OSError:
        return None
    return (tuple(xs), tuple(ys)) if len(xs) >= 2 else None


def _interp_sorted(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs)-1
    while hi-lo > 1:
        mid = (lo+hi)//2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    t = (x-xs[lo])/(xs[hi]-xs[lo]) if xs[hi] != xs[lo] else 0.
    return ys[lo]+t*(ys[hi]-ys[lo])


@functools.lru_cache(maxsize=64)
def _waves_perm(t_oot, y_oot, seed=WAVES_SEED, n_fast=WAVES_FAST, n_deep=WAVES_DEEP):
    """Exact one-sided permutation test of within-wing lag-1 serial correlation of folded out-of-transit bins (standard library only, fixed seed)."""
    m = len(y_oot)
    if m < 8:
        return None
    mu_y = sum(y_oot)/m
    zc = [v-mu_y for v in y_oot]
    denom = sum(v*v for v in zc)
    if denom <= 0.:
        return None
    nl = sum(1 for t in t_oot if t < 0.)
    nr = m-nl
    n_pairs = max(0, nl-1)+max(0, nr-1)
    if n_pairs < 2:
        return None
    scale = denom*(n_pairs/m)
    obs_num = sum(zc[i]*zc[i+1] for i in range(max(0, nl-1)))+sum(zc[i]*zc[i+1] for i in range(nl, m-1))
    obs, thr = obs_num/scale, obs_num-1e-12*scale

    def run(k, rng):
        zp, shuffle, ge, s1, s2, nl1, m1 = list(zc), rng.shuffle, 0, 0., 0., max(0, nl-1), m-1
        for _ in range(k):
            shuffle(zp)
            num = 0.
            for i in range(nl1):
                num += zp[i]*zp[i+1]
            for i in range(nl, m1):
                num += zp[i]*zp[i+1]
            if num >= thr:
                ge += 1
            s1 += num
            s2 += num*num
        return ge, s1, s2

    rng = random.Random(seed)
    ge, s1, s2 = run(n_fast, rng)
    total = n_fast
    if (ge+1.)/(total+1.) < .02 and n_deep > n_fast:
        g2, a2, b2 = run(n_deep-n_fast, rng)
        ge, s1, s2, total = ge+g2, s1+a2, s2+b2, n_deep
    p_one = (ge+1.)/(total+1.)
    mu = (s1/total)/scale
    var = max((s2/total)/(scale*scale)-mu*mu, 1e-12)
    return dict(lag1=obs, z=(obs-mu)/math.sqrt(var), p=p_one, n_oot=m, n_perm=total)


def waves_beside_dip(light_curve, model=None, duration=None, seed=WAVES_SEED, n_fast=WAVES_FAST, n_deep=WAVES_DEEP):
    """Test folded points outside the transit for coherent waves beside the dip (Thompson et al. 2018 LPP / Model-Shift idea; card 145 permutation test)."""
    if not isinstance(light_curve, dict):
        return None
    days, flux = light_curve.get("days") or (), light_curve.get("flux_minus_one_ppm") or ()
    if not days or len(days) != len(flux):
        return None
    pts = sorted((float(d)*24., float(y)) for d, y in zip(days, flux) if _finite(d) is not None and _finite(y) is not None)
    if len(pts) < 8:
        return None
    if model and len(model) == 2 and model[0] and model[1]:
        mx, my = model
        depth = -min(my)
        if depth > 0.:
            oot = [(t, y) for t, y in pts if _interp_sorted(mx, my, t) > -1e-3*depth]
        else:
            oot = []
    elif duration and duration > 0.:
        oot = [(t, y) for t, y in pts if abs(t) > .55*duration]
    else:
        return None
    if len(oot) < 8:
        return None
    return _waves_perm(tuple(t for t, _ in oot), tuple(y for _, y in oot), seed, n_fast, n_deep)


def explained_waves(folder, n):
    """Settled explanation for waves beside the dip, written into the record by a person or a card (never auto-generated)."""
    folder, pad = Path(folder), str(n).zfill(2)
    out = []
    for name in (f"waves_explained_{pad}.json", "waves_explained.json"):
        d = read(folder/name)
        items = d if isinstance(d, list) else (d.get("explanations") or [d]) if isinstance(d, dict) else []
        for x in items:
            if isinstance(x, dict) and (not x.get("signal") or str(x["signal"]).zfill(2) == pad):
                out.append(x)
    return out


def _waves_explanation(explained, n=""):
    """Valid settled explanation entry for waves beside the dip; never accepts empty or automatic entries."""
    items = [explained] if isinstance(explained, dict) else list(explained or ())
    pad = str(n).zfill(2) if n else ""
    for e in items:
        if not isinstance(e, dict):
            continue
        if pad and e.get("signal") and str(e["signal"]).zfill(2) != pad:
            continue
        by, reason = str(e.get("by") or "").strip(), str(e.get("reason") or "").strip()
        if not by or not reason or re.fullmatch(r"(?i)auto|automatic|verdict(?:\.py)?|self|program", by):
            continue
        sent = str(e.get("sentence") or "").strip()
        return dict(by=by, reason=reason, sentence=sent)
    return None


def rejected_dips(planet):
    return [t for t in (planet or {}).get("transits") or [] if t.get("state") in ("spoiled", "missing")]


def needs_dip_review(planet, usable):
    bad = rejected_dips(planet)
    gone = number(planet, "parts_without_a_dip") or 0
    return bool(bad or gone) and (usable is None or usable + len({t["n"] for t in bad}) <= 4)


def astray(planet):
    """The single dips that do not read as deep as the others: [(transit, mean depth of the others, times the error)]. The errors alone would do it with a chance below RARE, all dips of the signal counted. Something else lies on such a dip or the dip is not there; both have to be told, and neither is a dip that
    counts. EPIC 246310303.01: 312 +- 156 ppm where the three others give 1368. All pixels around the star had become brighter for two hours, and with that light taken off the dip is there (31 December 2026, .local/experiments/board/206_spoiled_dips). A dip with a time of its own away from the beat reads
    shallow for that reason and is left out here."""
    if rejected_dips(planet) or number(planet, "transits_spoiled") is not None:
        return []  # already screened at measurement, never trim twice
    kept = [t for t in (planet or {}).get("transits") or [] if t.get("state") == "kept" and t.get("depth_err_ppm") and t.get("depth_ppm") is not None]
    if len(kept) < 3:
        return []
    out = []
    for t in kept:
        w = [(1/x["depth_err_ppm"]**2, x["depth_ppm"]) for x in kept if x is not t]
        mean = sum(a*d for a, d in w)/sum(a for a, _ in w)
        far = (t["depth_ppm"]-mean)/math.sqrt(t["depth_err_ppm"]**2+1/sum(a for a, _ in w))
        early = t.get("timed") and t.get("late_from_min") is not None and not t["late_from_min"] <= 0 <= t["late_to_min"]
        if not early and len(kept)*math.erfc(abs(far)/math.sqrt(2)) < RARE:
            out.append((t, mean, far))
    return out


def tess_half_orbit(planet):
    names = (planet or {}).get("eclipse_noise_factors") or [s.get("name") for s in (planet or {}).get("sectors", [])]
    return rulebook.telescope(names) == "TESS"


def old_half_orbit(planet):
    return tess_half_orbit(planet) and (planet.get("half_orbit") or {}).get("method") != "protected_sg_v2"


def half_orbit(planet):
    """Compare both boxes on the same protected light, never the old local fit."""
    if not tess_half_orbit(planet) or old_half_orbit(planet) or planet["half_orbit"].get("status") != "ok":
        return None
    first = number(planet, "eclipse_primary_phase_half_white")
    name = "eclipse_depth_phase_half_white"
    d = number(planet, name)
    row = planet.get("values", {}).get(name)
    err = row.get("err_plus") if isinstance(row, dict) else None
    if d is None or not err or err <= 0 or not first or first <= 0:
        return None
    return dict(depth=d, error=err, sigma=d/err, fraction=d/first,
                flag=d > .1*first and d/err > 3.)  # Collier et al. (2026), section 4.2.2


def eclipse_rule(planet):
    """Keep the shifted search independent of the fixed-phase candidate screen."""
    out = []
    deep = number(planet, "depth_mean")
    chance, size_, orbits = number(planet, "eclipse_chance"), number(planet, "eclipse_strongest_sigma") or 0, number(planet, "eclipse_orbits")
    strongest_orbits, carried = number(planet, "eclipse_strongest_orbits"), number(planet, "eclipse_carried_by") or 0
    few = orbits is not None and orbits < 4    # what comes once or twice cannot be told from noise by its coming back, only by its strength
    second, first = number(planet, "eclipse_strongest_depth") or 0, deep or number(planet, "depth") or 0
    lost = check(planet, r"^joint fit$")[0] == "NOT DONE" or bool(first and second > first)    # a dip at another time that is deeper than the one at the listed times is no second eclipse. Then the listed period is probably wrong
    ok = None if chance is None else True if 0 < second <= .1*first else (True if size_ < 5 else None) if few else chance >= RARE or bool(carried)    # below a tenth of the transit it does not count (Collier et al. 2026, section 4.2.2)
    at_phase = f"{strongest_orbits:.0f} {'orbit' if strongest_orbits == 1 else 'orbits'}" if strongest_orbits is not None else ""
    from_orbits = (f", from {orbits:.0f} orbits" + (f" ({at_phase} at its phase)" if at_phase else "")) if orbits is not None else ""
    why_ec = (
        "not searched" if chance is None else
        f"{orbits:.0f} {'orbit covers' if orbits == 1 else 'orbits cover'} enough of the phase, too few to ask whether a dip comes back, so only its strength counts: the strongest dip outside the transits has {size_:.1f} sigma, the limit is 5" + (f" ({at_phase} at its phase)" if at_phase else "") if few else
        f"noise alone gives the strongest dip outside the transits in {100*chance:.1f} per cent of searches{from_orbits}" +
        (f"; carried by {carried:.0f} {'orbit' if carried == 1 else 'orbits'} alone, while the others lack it" if carried and chance < RARE else "") +
        ("; that dip is deeper than the one at the listed times, so the listed period may be wrong" if chance < .01 and lost and second > first else "")
    )
    lo, hi = number(planet, "eclipse_chance_low"), number(planet, "eclipse_chance_high")
    trials = number(planet, "eclipse_trials")
    undecided = False
    if lo is not None or hi is not None or trials is not None:
        veto = ok is False and size_ > 7 and .1*first < second < first and not lost
        if lo is None or hi is None or not 0 <= lo <= hi <= 1:
            undecided, why_ec = True, "shifted search not decided, incomplete interval"
        else:
            if lo <= RARE <= hi or (veto and lo <= .001 <= hi):
                undecided, why_ec = True, "shifted search not decided"
            why_ec += f". Exact interval {lo:.5g} to {hi:.5g} after {trials or 0:.0f} shifts"
    if undecided:
        ok = None
    half = half_orbit(planet)
    flagged = half and half["flag"]
    if half:
        why_ec += (f". At phase 0.5 the dip in the transit-protected TESS SPOC light is {half['depth']:.1f} ± {half['error']:.1f} ppm"
                   f" ({half['sigma']:.2f} formal sigma, {100*half['fraction']:.2f} per cent of the primary box)"
                   + (". It exceeds both 3 sigma and a tenth of the transit" if flagged else ""))
    elif tess_half_orbit(planet) and not old_half_orbit(planet):
        # Light of the full images has no such errors. The shifted search stands on its own, and the page says that this test is missing.
        why_ec += f". Half orbit not measured: {(planet['half_orbit'].get('status') or 'ok').replace('ok', 'incomplete protected boxes')}"
    # The fixed-phase test can hold a candidate, never label it a false positive.
    rule(out, "no second eclipse", False if flagged else ok, why_ec,
         kills=not flagged and ok is False and chance < .001 and size_ > 7 and .1*first < second < first and not lost)
    if undecided:
        out[0]["missing_input"] = True
    if half:
        out[0]["tested_half_orbit"] = True
    return out[0]


def judge(planet, fpp, star, follow=None, prior=None, number_="", unanswered=None, family=None, spare=None, explained=None, single_signal=None, identity=None, prior_new=None, model=None, waves_explained=None, refereed=None, settlement=None, odds_why=None):
    """Every rule with its state. Then the verdict follows from the states alone."""
    out = []
    # ---- is there a signal, and is it the star's own
    used, deep = number(planet, "transits_used"), number(planet, "depth_mean")
    n = used if number(planet, "transits_watched") is None else max(number(planet, "transits_watched"), used or 0)    # how many were seen. For their times and depths one by one some of them have too few points
    n, both, more_ = seen_by_all(planet, n)
    # Two are enough if they are equally deep: Collier et al. (2026, section 4.7) take out what has fewer than three if the depths clearly differ. Whether the period is known then is asked by the rule on the period, and by nothing else.
    # Until 28 December 2026 the odds had to hold with every period that was left as well. Those runs stay in the record (depends_on) and are told
    error = settled_error(planet, fpp, settlement, number_)
    only = 1 if error is not None else number(fpp, "periods_left")
    pair = n == 2 and (number(planet, "depth_scatter_probability") or 0) >= RARE and (error is not None or wrong_period(planet)[1] is not None or only == 1 and check(fpp, r"^two transits fix the period")[0] == "OK")    # a record from before the light was asked for its period has to say that no other one is left
    off = astray(planet)    # they were seen, and what was seen is not known: if the signal needs them to be three, someone has to look at the light first
    rule(out, "at least three transits were seen, or two that are alike", None if n is None or n >= 3 > n-len(off) else n >= 3 or pair, "the number of transits is not in the record" if n is None else f"{n:.0f} transits "+("used" if n-more_ == used else f"of which at least half was watched, {used or 0:.0f} of them well enough to be measured alone")+(f", {n-more_:.0f}{both}" if both else "")+"".join(f"; number {t['n']} reads {t['depth_ppm']:.0f} +/- {t['depth_err_ppm']:.0f} ppm and the others {m:.0f}, so something lies on it or it is not there" for t, m, _ in off if n-len(off) < 3)+(f". The period is settled {PERIOD_BASIS}, with a {error:.2g} chance of being wrong" if error is not None else f", and {only:.0f} periods fit them" if n in (2, 3) and (only or 0) > 1 else ""),
         room=n and n/(2 if pair else 3), value=n if both or n != used else None)
    for t in rejected_dips(planet):
        out[-1]["why"] += f". Transit {t['n']} is {t['state']} and was excluded"
    if needs_dip_review(planet, n) or (off and n is not None and n <= 4):
        out[-1].update(state=OPEN, missing_input=True)
        out[-1]["why"] += ". Inspect the light before deciding"
    snr, plain, holds = strength(planet)
    if planet and planet.get("dip_mixture") and rulebook.telescope([s["name"] for s in planet["sectors"]]) == "TESS":
        dmm = planet["dip_mixture"]["dmm"]
        rule(out, "mean transit depth over median is at most 1.5", None if dmm is None else dmm <= 1.5,
             "no positive median" if dmm is None else f"{dmm:.4g} from the original single depths", value=dmm)
    rule(out, f"the signal is at least {SNR:.0f} times the noise", holds, "not measured" if snr is None else f"{snr:.1f} times, with the measured noise"+("" if plain is None else f"; {plain:.1f} times with the formal error, as the limit is meant")
         +(f"; {OWN_SIGNAL}, so it needs them with the measured noise" if (planet or {}).get("only_ours") else ""),
         room=snr and min([(plain or snr)/SNR]+([snr/SNR] if (planet or {}).get("only_ours") else [])), value=snr and (plain or snr))
    out[-1]["measured_noise_required"] = bool((planet or {}).get("only_ours"))
    parts, gone = number(planet, "parts_tested"), number(planet, "parts_without_a_dip")
    rule(out, "there is a dip wherever one should be", None if parts is None else gone <= .1*parts if parts >= 2 else True, check(planet, r"^a dip wherever one should be$")[1] or "not looked for")
    whole = check(planet, r"^the answer explains all the light$")
    if whole[0]:    # no limit on the planet: a test of ourselves. TOI-880.02 had a wrong period, two sectors without a dip, and an FPP of 0.0001
        rule(out, "our answer explains all the light", True if whole[0] == "OK" else None, whole[1])
    odd = number(planet, "odd_even_sigma")
    odd_most, other_, said_ = odd_even_limit(planet, odd)
    kept_oe = _main_kept(planet)
    both_sides = any(t.get("n") is not None and t["n"] % 2 == 1 for t in kept_oe) and any(t.get("n") is not None and t["n"] % 2 == 0 for t in kept_oe)
    alone = odd is None and n is not None and n >= 2 and (number(planet, "depth_mean") is not None) and not both_sides and check(planet, r"^single transits$")[0] != "NOT DONE"    # all on one side: 1, 3, 5. A pair of stars at twice the period is counted in the odds (EBx2P)
    rule(out, "odd and even transits are equally deep", True if alone else None if odd is None else odd <= odd_most or other_ is not None and other_ <= 3, "all transits that were seen are odd ones, or all even ones, so this cannot be asked, and the period could be twice as long. The odds count a pair of stars at twice the period" if alone else "not measured" if odd is None else f"{odd:.1f} sigma apart"+said_, kills=odd is not None and odd >= max(5, odd_most) and (other_ is None or other_ >= 5), room=odd and max(odd_most/odd, 3/other_ if other_ else 0))
    beat, shift_ = number(planet, "odd_even_times_sigma"), (planet or {}).get("values", {}).get("odd_even_shift") or {}
    from_single = False
    if beat is None:
        recomp = odd_even_times_from_transits(planet)
        if recomp is not None:
            beat, shift_, from_single = recomp["sigma"], dict(value=recomp["shift"]), True
    if beat is not None and shift_.get("value") is not None:    # a pair of stars at twice the period, on an orbit that is not quite round, has eclipses that do not come halfway
        rule(out, "the times of odd and even transits fit one period", beat < 3, f"the even ones come {abs(shift_['value']):.1f} minutes {'later' if shift_['value'] > 0 else 'earlier'} than halfway between the odd ones, {beat:.1f} sigma"+(" (worked out from the single transit times in the record)" if from_single else ""), room=beat and 3/beat)
    elif _light_allows_odd_even_times(planet):
        why_oet = check(planet, r"^single transits$")[1]
        rule(out, "the times of odd and even transits fit one period", None, "not measured"+(f": {why_oet}" if why_oet else ""))
        out[-1]["missing_input"] = True
    out.append(eclipse_rule(planet))
    lc = (fpp or {}).get("light_curve")
    if isinstance(lc, dict) and lc.get("days") and lc.get("flux_minus_one_ppm"):
        if len(lc["days"]) >= 8:
            w = waves_beside_dip(lc, model=model, duration=number(planet, "duration"))
            if w is None:
                rule(out, "no waves beside the dip", None, "not measured: too few folded points outside the transit")
            elif w["p"] < WAVES_LIMIT:
                exp_w = _waves_explanation(waves_explained, number_)
                if exp_w:
                    rule(out, "no waves beside the dip", True, f"folded points outside the transit show a wave (within-wing lag-1 {w['lag1']:+.2f}, {w['z']:.1f} sigma, permutation p {w['p']:.2g}); explained by {exp_w['by']}: {exp_w['reason']}")
                else:
                    out.append(dict(rule="no waves beside the dip", state=EXPLAIN,
                                    why=f"folded points outside the transit show a wave (within-wing lag-1 {w['lag1']:+.2f}, {w['z']:.1f} sigma, permutation p {w['p']:.2g} over {w['n_perm']} shuffles, {w['n_oot']} points); to be explained by a person or a card", another_cause=False))
            else:
                rule(out, "no waves beside the dip", True, f"folded points outside the transit show no clear wave (within-wing lag-1 {w['lag1']:+.2f}, permutation p {w['p']:.2g} over {w['n_perm']} shuffles, {w['n_oot']} points)")
    elif fpp is not None and model is not None:
        rule(out, "no waves beside the dip", None, "not measured: folded light is missing from the odds record")
    left, unknown = number(planet, "neighbours_not_excluded"), number(planet, "neighbours_not_testable") or 0
    # All stars asked together (where.py). Its word was tested by a plan written beforehand on 120 planets with a measured mass (1 wrong, none after the mend of a sum) and 120 signals that observers traced to a neighbour (none wrong): .local/experiments/where/PLAN2.md, PLAN_G.md. Undecided, each neighbour is asked alone, as before.
    kepler_nb = "Kepler project" if any(n.get("by") == "Kepler project" for n in ((planet or {}).get("neighbours") or [])) else None
    ev_px = pixel_evidence(planet=planet, by=kepler_nb)
    chk_who = next((c for c in (planet or {}).get("checks", []) if re.search(r"^which star loses the light$", c["what"])), None)
    together_ = (chk_who.get("why") or "") if chk_who else ""
    whole = ev_px["word"] if (chk_who or not ev_px["usable"]) else ""
    seen = [x for x in (follow or {}).get("observations", []) if clears(x)]
    # Where the images could not be measured or do not fit any catalogue star, the odds have to do it alone, with every non-arithmetic neighbour left in and no pixel weights (Giacalone et al. 2021, section 4.1; Collier et al. 2026, section 4.7).
    # All odds rules read the same run: if the main run used unusable pixel exclusions or pixel weights, never mix it with another run — a fresh run without them is needed.
    # Both FPP and the part of known neighbours (NFPP) have to hold with the neighbours' light counted right (fpp.correction) and as TRICERATOPS prints them.
    # The same larger of the two NFPP numbers is held against NFPP in all three places (both branches of "no neighbour can be the source", and "the part of known neighbours").
    worse = lambda name: max((x for x in (number(fpp, name), number(fpp, name+"_plain")) if x is not None), default=None)
    fpp_used_pixels = any(
        c.get("what") == "what the pixels say of each neighbour"
        or (str(c.get("what") or "").startswith("neighbour ")
            and "left out, by the images of the mission:" in str(c.get("why") or "")
            and "its whole light is less than the signal takes" not in str(c.get("why") or ""))
        for c in (fpp or {}).get("checks", [])
    )
    stale_odds = bool(fpp is not None and fpp_used_pixels and not ev_px["can_exclude"])
    stale_why = "the odds left out neighbours or weighted them with unusable pixel evidence and have to be run again without pixel exclusions"
    undone = "; ".join(re.sub(r"^signal \S+?: ", "", x) for x in odds_why or ()) or "not worked out"
    all_in = None if stale_odds else worse("nfpp")
    nfpp_corr, nfpp_plain = number(fpp, "nfpp"), number(fpp, "nfpp_plain")
    nfpp_both = (f" ({nfpp_corr:.2g} with the neighbours' light counted right, the larger of the two; {nfpp_plain:.2g} as TRICERATOPS prints it)"
                 if nfpp_corr is not None and nfpp_plain is not None and nfpp_corr > nfpp_plain and not _close(nfpp_corr, nfpp_plain, 1e-2) else
                 f" ({nfpp_plain:.2g} as TRICERATOPS prints it, the larger of the two; {nfpp_corr:.2g} with the neighbours' light counted right)"
                 if nfpp_corr is not None and nfpp_plain is not None and nfpp_plain > nfpp_corr and not _close(nfpp_corr, nfpp_plain, 1e-2) else "")
    trust = all_in is not None and all_in < NFPP
    if whole == "ON TARGET":
        rule(out, "no neighbour can be the source", True, together_)
    elif left is None or not ev_px["can_exclude"]:
        why = ev_px["why"] or check(planet, r"pixels|neighbour|lost light")[1] or "the images were not measured"
        rule(out, "no neighbour can be the source", True if (bool(seen) or trust) else None, why+(f"; {len(seen)} observations from the ground saw the transit on the star itself" if seen else "")+(f". The odds count every non-arithmetic neighbour without pixel weights, and give them {all_in:.2g}{nfpp_both}" if trust else (f"; {stale_why}" if stale_odds else "")))
    else:
        counted = all_in    # a neighbour that nobody could exclude is a possible source in the odds
        rule(out, "no neighbour can be the source", left == 0 and not unknown or bool(seen) or counted is not None and counted < NFPP, f"{number(planet, 'neighbours_excluded') or 0:.0f} neighbours excluded, {left:.0f} not, {unknown:.0f} could not be tested"+(f"; {len(seen)} observations from the ground saw the transit on the star itself" if seen else "")+(f"; the odds count those that are left, and give them {counted:.2g}{nfpp_both}" if (left or unknown) and counted is not None else ""))
    place, why = check(planet, r"the lost light comes from the star")
    if whole in ("ON TARGET", "OTHER STAR"):
        rule(out, "the lost light comes from the star", whole == "ON TARGET", together_, kills=whole == "OTHER STAR")
    else:
        # Giacalone et al. (2021) and Collier et al. (2026) ask no more than the part of the known neighbours in the odds, which is the rule below. An offset alone stops nothing: that is told, and only all stars asked together (where.py) can condemn one
        # But more than 5 sigma, where they were not asked together, is the light itself that speaks against the star
        far = (number(planet, "offset_sigma") or 0) > 5 and place == "DIFFERS" and whole != "NOT DECIDED"
        rule(out, "the lost light comes from the star", not far, (why or "not measured")+(". That is told and does not decide: the odds count every neighbour" if place != "OK" and not far else ""), kills=far)
    said, own = ((planet or {}).get("values", {}).get("stellar_density_from_transit") or {}), number(star, "star_density") or number(planet, "star_density")    # the star as it was measured. A fit may have moved its own towards the transit
    if said.get("value") and own:
        low = number(planet, "stellar_density_from_transit_low") or max(said["value"]-2*(said.get("err_minus") or 0), 1e-6)
        high = number(planet, "stellar_density_from_transit_high") or said["value"]+2*(said.get("err_plus") or 0)
        off = max(own/high, low/own)
        rule(out, "the length of the transit fits this star", off < DENSITY, f"it asks for a star of {low:.2g} to {high:.2g} g/cm3, and this one has {own:.2g}"+("" if off < 1 else ". An orbit that is no circle can explain that" if off < DENSITY else f". That is {off:.0f} times off, more than all but very stretched orbits can explain"), room=DENSITY/off)
    else:
        rule(out, "the length of the transit fits this star", None, "the density of the star or of the transit is not in the record")
    # ---- the numbers of the method
    # Both FPP and NFPP must stay below their limits with the light of neighbours counted right (fpp.correction) AND as TRICERATOPS prints them.
    # A fainter neighbour has a higher corrected NFPP than printed (f_target/f_neighbour > 1); a brighter neighbour in the aperture has a lower corrected NFPP than printed (f_target/f_neighbour < 1).
    # Taking worse() = max(corrected, plain) guarantees that a limit is passed only when BOTH are below it, and a lower corrected number never overrides a higher printed one.
    # To call a signal a false alarm, both ways of counting a neighbour's light still have to say so: the correction is ours, and nobody is condemned by it alone.
    mean, high, near = (None, None, None) if stale_odds else (worse("fpp"), number(fpp, "fpp_upper_95"), all_in)
    bare = mean, high
    # Only a signal that misses the limit by itself is helped, and then all of its numbers are told both ways.
    raw_family = family
    helped = bool(family and family.get("factor") and (family.get("always") or needs_family(mean, high)))
    family = family if helped else dict(family or {}, factor=None)
    mean, high = shared(mean, family), shared(high, family)
    runs = (fpp or {}).get("depends_on") or []
    least = min([shared(d["fpp"], family) for d in runs if d.get("kind") == "assumption" and d.get("fpp") is not None], default=1.)
    # To call it a planet, both ways of counting a neighbour's light have to allow it. To call it a false alarm, both have to say so: the correction is ours, and nobody is condemned by it alone.
    # TOI-4424.02: 0.63 with it and 0.019 as TRICERATOPS prints it.
    kinder = lambda name: min((x for x in (number(fpp, name), number(fpp, name+"_plain")) if x is not None), default=None)
    calm, calm_near = (None, None) if stale_odds else (shared(kinder("fpp"), family), kinder("nfpp"))
    likely = mean is not None and calm > .5 and least > .5 and (n or 0) >= 3    # more likely than all planets together, also when an assumption changes. From one or two transits the odds decide nothing
    diluted = number(fpp, "planet_radius_diluted")
    large = max(number(planet, "planet_radius") or 0, diluted or 0)
    body, why_body = weighed(planet, star, eccentric=True) if large >= RADIUS else (None, "")
    alone_ = mean
    if body and mean is not None:    # no planet: another cause of the dips, or none and what goes round the star is too heavy for one
        mean, high = 1-(1-mean)*(1-body["above_30"]), None if high is None else 1-(1-high)*(1-body["above_30"])
    rule(out, f"the chance of another cause is below {FPP}", None if mean is None else mean < FPP, stale_why if stale_odds else undone if mean is None else f"{mean:.2g}"+(f" ({alone_:.2g} for another source of the dips, {body['above_30']:.2g} for a brown dwarf of more than {MOST:.0f} Jupiter masses or a star in front of this one)" if body else "")+(f", as the star has {len(family['signals'])} other sound signal{'s' if len(family['signals']) > 1 else ''}. Taken alone it is {bare[0]:.2g}" if helped else "")+(f". With a changed assumption it is {least:.2g}, so the odds do not settle it either way" if mean > .5 >= least else ""), kills=likely, room=mean and FPP/mean)
    wrong, told_ = wrong_period(planet)
    if told_:
        # What the exam with planted planets has shown is this: of the periods that are settled and have a corrected chance below the limit, fewer than one in a hundred are wrong. It says nothing of an open one, so an open one does not pass, however likely.
        # Work that holds the odds against every period that is left (Mantovan et al. 2022, appendix B) calls such a signal vetted and not validated
        sure_ = wrong is not None and wrong < PERIOD and planet["explained"]["end"] == "settled"
        rule(out, f"no other period: settled, and the chance is below {PERIOD}", None if wrong is None else sure_, told_, room=PERIOD/wrong if wrong and (sure_ or wrong >= PERIOD) else None, value=wrong)
    if planet and rulebook.telescope([s.get("name") for s in planet.get("sectors", [])]) == "Kepler":
        mult = (1 + len(raw_family["signals"])) if (raw_family and raw_family.get("factor") and raw_family.get("signals")) else 1
        kn = kepler_noise.assess(planet.get("kepler_dr25"), period=number(planet, "period"), ntran=n, multiplicity=mult)
        rule(out, "the dip is not instrumental noise", kn["ok"], kn["why"],
             room=(kepler_noise.LIMIT / kn["prob"]) if kn["prob"] and kn["prob"] > 0 else None, value=kn["prob"])
    rule(out, "that is sure, also at the upper end of its range", None if high is None else high < FPP or mean is not None and mean < FPP, stale_why if stale_odds else "no range" if high is None else f"upper end {high:.2g}"+(". That is above the limit, but published validations ask it of the mean of 20 runs (Collier et al. 2026)" if high >= FPP > (mean or 1) else ""), room=high and FPP/high)
    if near is None:
        near_why = stale_why if stale_odds else undone
    elif nfpp_corr is not None and nfpp_plain is not None and nfpp_corr != nfpp_plain:
        near_why = (f"{near:.2g} with the neighbours' light counted right (the larger of the two; {nfpp_plain:.2g} as TRICERATOPS prints it)"
                    if nfpp_corr > nfpp_plain else
                    f"{near:.2g} as TRICERATOPS prints it (the larger of the two; {nfpp_corr:.2g} with the neighbours' light counted right)")
    else:
        near_why = f"{near:.2g}"
    rule(out, f"the part of known neighbours is below {NFPP}", None if near is None else near < NFPP, near_why, kills=near is not None and calm_near > .1 and likely and not (left == 0 and not unknown))    # the images can clear every neighbour that the odds still suspect
    if check(fpp, r"(?i)first look|odds stopped after the first trials")[0] is not None:
        rule(out, "the odds were worked out in full", None, "only a first look with few trials: run it in full")
    pace_ok, pace_why = pace_state(planet, fpp)
    rule(out, "the data are fast enough for the method", pace_ok, pace_why)
    # ---- the star, and what others found
    size = number(planet, "planet_radius")
    if size and diluted:
        size = max(size, diluted)
    loose = check(planet, r"^convergence of the joint fit$")[0] == "NOT DONE"
    entry = (planet or {}).get("values", {}).get("planet_radius") or {}
    more = entry.get("err_plus") or 0
    bare_ = bool(size) and not more    # a size without an error says nothing of how sure it is
    k_entry = (planet or {}).get("values", {}).get("radius_ratio") or {}
    k_val, k_more = k_entry.get("value"), k_entry.get("err_plus") or k_entry.get("err_minus") or 0
    snr_val, snr_err = (k_val, (k_more+(k_entry.get("err_minus") or k_more))/2) if (k_val and k_more) else (number(planet, "planet_radius"), (more+(entry.get("err_minus") or more))/2)
    vague = bool(snr_val and snr_err) and snr_val/snr_err <= 3    # Collier et al. (2026, section 4.8): Rp/R* SNR must exceed 3
    light, why_ = (body, why_body) if size and size >= RADIUS and not loose and not vague else (None, "")
    no_m_err = bool(size and size >= RADIUS and not loose and not vague and why_ == NO_MASS_ERR)
    fits_ = None if size is None or loose or bare_ or no_m_err else (size < RADIUS or bool(light and light["limit"] < MOST and light["above_30"] < FPP)) and not vague
    ecc_note = ("" if not light else f" An eccentric 80 Jupiter-mass star would need e >= {light['e_hide']:.2f} to hide (probability {100*light['p_hide']:.2g} per cent under Moe & Di Stefano 2017, Eq. 17)." if light.get("e_hide") is not None else f" No non-contact eccentric 80 Jupiter-mass star (e <= {light['e_max']:.2f}) hides in these speeds.")
    band_note = (f" Its mass may lie between {HEAVY:.0f} and {MOST:.0f} Jupiter masses: the NASA Exoplanet Archive lists bound companions up to {MOST:.0f} as planets (Christiansen et al. 2025) and the Extrasolar Planets Encyclopaedia originally used a provisional 25 Jupiter-mass ceiling (Schneider et al. 2011) and now lists companions up to 60 Jupiter masses based on the mass-density relation (Hatzes & Rauer 2015), while the IAU working definition places brown dwarfs from {HEAVY:.0f} on (Lecavelier des Etangs & Lissauer 2022), so published lists call such an object a giant planet (NASA) or a substellar companion / low-mass brown dwarf." if light and (light["limit"] >= HEAVY or light["heavy"] >= FPP) else "")
    rule(out, f"it is smaller than {RADIUS:.0f} Earth radii", fits_, "not measured" if size is None else "the fit did not settle on one size" if loose else f"{size:.2f} Earth radii, and the record has no error for it" if bare_ else f"{size:.2f} Earth radii"+(f", with its error up to {size+more:.1f}" if more else "")+(
        "" if size < RADIUS else ". A brown dwarf or a small star can be this large, and only a mass tells"+(f": {why_}" if why_ else "") if not light else
        f". A brown dwarf or a small star can be this large. By {light['speeds']} single speeds of Gaia on a circular orbit with the star's mass at +1 sigma, the 3-sigma upper limit is {light['limit']:.1f} Jupiter masses (limit below {MOST:.0f}, NASA Exoplanet Archive), and with our list's prior and the star's mass error integrated over, the chance of more than {MOST:.0f} is {light['above_30']:.2g} ({light['heavy']:.2g} for more than {HEAVY:.0f}).{ecc_note}{band_note}"))
    sign, why, hint = companion(star)
    ks = check(star, r"(?i)G against Ks")
    if sign == "OK" and ks[0] == "DIFFERS":
        hint = "; ".join(x for x in (hint, ks[1]) if x)
    fine, double = None if sign in (None, "NOT DONE") else sign == "OK", None if stale_odds else surely_double(fpp)
    certain_companion = False
    if fine is False and (seen_ := two_lights(star, planet)):
        why = f"{seen_}. No published validation takes such a star"
    elif fine is False and double and (share := only_scatter(star)) is not None:    # the odds of both cases, each with its chance. Those without a companion are no larger than the ones worked out for a star of which nothing is known
        both = [share*double[k]+(1-share)*(number(fpp, name) or 0.) for k, name in enumerate(("fpp", "nfpp"))]
        fine = both[0] < FPP and both[1] < NFPP
        why += f". With a companion taken for certain, as the RAVEN pipeline does for a high RUWE, the chance of another cause is {double[0]:.2g}, and both cases together give {both[0]:.2g}"
    elif fine is False and double:
        certain_companion = True
        fine = double[0] < FPP and double[1] < NFPP
        why += f". With a companion taken for certain, as the RAVEN pipeline does then, the chance of another cause is {double[0]:.2g}"
    elif fine is False and (fpp is None or not two_lights(star, planet)):
        fine, why = None, why+". Then the odds have to hold with a companion taken for certain, and "+("they were not worked out" if fpp is None else "tools/fpp has not told the chance of a companion that they count with: it is from before 28 December 2026 and has to be asked again")
    rule(out, "the star shows no sign of a companion", fine, (why or "not looked for")+(f". But {hint}. That is told, and the published limits do not ask for it" if hint and sign == "OK" else ""))
    if certain_companion:
        out[-1]["certain_companion"] = True
    image = (fpp or {}).get("image_sources") or []
    # A star closer than the telescope can separate, called uncertain by those who fitted it, that the images of two later nights and more do not show: that is told and no more. TOI-1659: 0.03 arcsec, once
    nights = {i["date"] for i in image if i.get("date") and not (fpp or {}).get("image_companions", {}).get("matches")}
    doubtful = [c for c in (follow or {}).get("companions") or [] if "uncertain" in str(c) and 0 < separation(c) < .05 and len(nights) > 2]
    # A star that Gaia sees too is one of the neighbours that the odds count, however near it stands. Collier et al. (2026, section 4.7) leave a target out for a companion only if it is not in that field.
    field = [q["arcsec"] for q in (planet or {}).get("neighbours") or [] if q.get("arcsec")] if fpp else []
    counted = lambda sep: sep > .5 and any(abs(sep-a) < .2 for a in field)    # nearer than that Gaia does not separate two stars
    close = [c for c in (follow or {}).get("companions") or [] if (sep := separation(c)) is not None and sep < GAIA and c not in doubtful and not counted(sep)]
    hidden = [i for i in (follow or {}).get("images", []) if unseen(i) and not all(counted(x) for x in distances(i))]
    beside_ = sorted({f"{separation(c):.2f}" for c in (follow or {}).get("companions") or [] if separation(c) < GAIA and counted(separation(c))})
    rule(out, "a sharp image shows no companion", None if follow is None else not close and not hidden,
         "the images were not collected" if follow is None else f"{len(image)} images with a contrast curve"+("" if image else ". There is none, so the odds have to be low enough without")+"".join(f"; {i['companion']}" for i in (follow or {}).get("images", []) if i.get("companion"))+(f"; the star {' and '.join(beside_[:1])} arcsec away is in Gaia too, so the odds count it as a neighbour" if beside_ else "")+"".join(f"; one fit called uncertain has a star {separation(c):.2f} arcsec away, and the images of {len(nights)} nights show none" for c in doubtful)+"".join(f"; the archive lists a star {separation(c):.2f} arcsec away" for c in close))
    against = [c for c in (follow or {}).get("checks", []) if c["state"] == "DIFFERS" and c.get("serious")]
    # An observer can take a star for the source that the images of the telescope exclude by themselves, clearly and over many transits. Then that stands against one partial night. TOI-1692.01: 6.9 sigma
    cleared = {c["sentence"] for c in (follow or {}).get("contradictions", []) if c.get("away") and any(abs(q["arcsec"]-c["away"]) < 1.5 and pixel_evidence(planet=planet, neighbour=q)["can_exclude"] and (q.get("sigma") or 0) > 5 and not q.get("beyond") for q in (planet or {}).get("neighbours") or [])}
    answered = [c for c in against if c["why"] in cleared]
    against = [c for c in against if c not in answered]
    rule(out, "no observation contradicts it", None if follow is None else not against, "the observations were not collected" if follow is None else "; ".join(c["why"] for c in against)[:600] or ("none does" if not answered else "; ".join(c["why"] for c in answered)[:400]+" The images of TESS exclude that star by themselves"))
    known_from_prior = False
    if is_prior_old(prior):
        chk = _validate_prior_old(prior, number_=number_, planet=planet, identity=identity)
        po_day, po_doi = chk["day"], chk["doi"]
        po_ref = f" on {po_day}" + (f" ({po_doi})" if po_doi else "") if po_day else (f" ({po_doi})" if po_doi else "")
        # Cross-check prior.json when both files are present so prior_old.json can never hide a newer refutation or third-party validation
        pn_against, pn_third, pn_unexp = [], [], []
        if isinstance(prior_new, dict) and (prior_new.get("hits") or prior_new.get("sources")):
            pn_star = prior_new.get("star") or {}
            ss_pn = single_signal if single_signal is not None else (len(pn_star.get("periods") or []) == 1 and not (pn_star.get("others") or []) if pn_star.get("periods") is not None else None)
            def _mine_pn(h):
                if h.get("signal") not in ("this", None):
                    return False
                hp = h.get("period") or next(iter(re.findall(r"gives ([0-9.]*[0-9]) days", str(h.get("how")))), None)
                if number_ and h.get("planets") and all(str(x)[:1].isdigit() == number_[0].isdigit() for x in h["planets"]):
                    return number_.lstrip("0") in [str(x).lstrip("0") for x in h["planets"]]
                if hp is not None:
                    return same_period(hp, number(planet, "period"))
                return ss_pn is not False
            rev_pn = any(h.get("source") == "nea_koi" and h.get("signal") == "this" and h.get("what") in ("CANDIDATE", "PLANET", "CONFIRMED", "VALIDATED") and _mine_pn(h) for h in prior_new.get("hits") or ())
            pn_against = sorted({h.get("source_name") or h.get("source") for h in prior_new.get("hits") or () if h.get("what") == "FALSE POSITIVE" and _mine_pn(h) and not (rev_pn and h.get("source") == "nea_koi25")})
            pn_third = sorted({h.get("source_name") or h.get("source") for h in prior_new.get("hits") or () if h.get("what") in ("CONFIRMED", "VALIDATED") and not h.get("own_work") and _mine_pn(h)})
            ours_low_pn = mean is not None and mean < FPP and near is not None and near < NFPP
            for o in refereed_odds(prior_new, _mine_pn, refereed=refereed, number_=number_):
                if o["above"] and ours_low_pn and not _is_explained(o, explained) and not _explained_by_additions(o, fpp, bare, mean, near, family)[0]:
                    pn_unexp.append(o)
        if pn_against or pn_third:
            known_from_prior = True
        fa_all = chk["fa"] or bool(pn_against)
        fa_srcs_all = list(dict.fromkeys([*chk["fa_sources"], *pn_against]))
        rule(out, "nobody has shown that it is a false alarm", not fa_all,
             f"called a false positive in {'; '.join(map(str, fa_srcs_all[:4])) or 'prior record'}" if fa_all else f"no source said so in the search before first publication{po_ref}")
        po_rodds = chk["rodds"]
        # Read refereed tables from record/refereed_odds.json (and prior.json when present) for old planets just like new ones
        others_po = refereed_odds(prior_new, _mine_pn if isinstance(prior_new, dict) and (prior_new.get("hits") or prior_new.get("sources")) else (lambda _: False), refereed=refereed, number_=number_)
        unexp_po_rec = [x for x in po_rodds if isinstance(x, dict) and x.get("above") and not x.get("explained")]
        if others_po:
            reckoned = "; ".join(o["text"] for o in others_po)
            ours_low = mean is not None and mean < FPP and near is not None and near < NFPP
            unexplained_po, settled_po, auto_po = [], [], []
            for o in others_po:
                if not (o["above"] and ours_low):
                    continue
                if (e := _is_explained(o, explained)):
                    settled_po.append((o, e))
                    continue
                adds, details = _explained_by_additions(o, fpp, bare, mean, near, family)
                if adds:
                    auto_po.append((o, adds, details))
                else:
                    unexplained_po.append(o)
            if unexplained_po or unexp_po_rec:
                why_ro = "; ".join([*(str(x.get("text") or x) for x in unexp_po_rec), *(o["text"] for o in unexplained_po)])
                out.append(dict(rule="others' refereed odds agree, or the difference is explained", state=EXPLAIN,
                                why=f"earlier refereed odds above the limit: {why_ro}", another_cause=False))
            elif settled_po or auto_po:
                notes = [f"{e['reason']} ({e['by']})" for _, e in settled_po]+[f"my additions ({', '.join(a)}; without them {det})" for _, a, det in auto_po]
                rule(out, "others' refereed odds agree, or the difference is explained", True, f"others reckoned: {reckoned}. {'; '.join(notes)}")
                if auto_po:
                    out[-1]["explained_by"] = list(dict.fromkeys(x for _, a, _ in auto_po for x in a))
                    out[-1]["explained_papers"] = list(dict.fromkeys(o["paper"] for o, _, _ in auto_po))
            else:
                # Even when my own odds are not below both limits (e.g. withdrawn signal), include recorded explanation if present
                notes = [f"{e['reason']} ({e['by']})" for o in others_po if (e := _is_explained(o, explained))]
                rule(out, "others' refereed odds agree, or the difference is explained", True, f"others reckoned: {reckoned}"+(f". {'; '.join(notes)}" if notes else ""))
        elif unexp_po_rec or pn_unexp:
            why_ro = "; ".join([*(str(x.get("text") or x) for x in unexp_po_rec), *(o["text"] for o in pn_unexp)])
            out.append(dict(rule="others' refereed odds agree, or the difference is explained", state=EXPLAIN,
                            why=f"earlier refereed odds above the limit: {why_ro}", another_cause=False))
        elif po_rodds:
            rule(out, "others' refereed odds agree, or the difference is explained", True,
                 f"earlier refereed odds accounted for before first publication{po_ref}")
        else:
            absent = refereed_absence(refereed, number_)
            known = absent.state == "NOTHING"
            rule(out, "others' refereed odds agree, or the difference is explained", True if known else None,
                 f"no conflicting refereed odds in the search before first publication{po_ref}" if known else absent.value)
        probs = list(chk["problems"])
        if pn_third:
            probs.append(f"contradicted by prior.json: third-party validation/confirmation in {'; '.join(map(str, pn_third[:4]))}")
        po_ok = not probs
        rule(out, "the search for earlier work was complete", po_ok,
             f"earlier work was searched across {chk['n_sources']} sources before the first publication{po_ref}" if po_ok else "prior_old.json invalid: " + "; ".join(probs[:4]))
    else:
        code = (prior or {}).get("code")
        p_star = (prior or {}).get("star") or {}
        if single_signal is None and p_star.get("periods") is not None:
            single_signal = len(p_star.get("periods") or []) == 1 and not (p_star.get("others") or [])
        def mine(h):
            if h.get("signal") not in ("this", None):
                return False
            hp = h.get("period") or next(iter(re.findall(r"gives ([0-9.]*[0-9]) days", str(h.get("how")))), None)
            if number_ and h.get("planets") and all(str(x)[:1].isdigit() == number_[0].isdigit() for x in h["planets"]):
                return number_.lstrip("0") in [str(x).lstrip("0") for x in h["planets"]]
            if hp is not None:
                return same_period(hp, number(planet, "period"))
            return single_signal is not False
        # The table DR25 was made by a program alone. The Kepler project looked again and wrote what it decided into its last table, the cumulative one. KOI-76.01: false positive there, candidate here
        revised = any(h.get("source") == "nea_koi" and h.get("signal") == "this" and h.get("what") in ("CANDIDATE", "PLANET", "CONFIRMED", "VALIDATED") and mine(h) for h in (prior or {}).get("hits", []))
        doubts = sorted({re.sub(r"[(,].*", "", h.get("source_name") or h.get("source") or "a list").strip() for h in (prior or {}).get("hits", []) if h.get("against") and not h.get("own_work") and mine(h) and DOUBT.search(str(h.get("against_words")))})
        doubted = f", but {' and '.join(doubts[:2])} doubt{'s' if len(doubts) == 1 else ''} it without settling it" if doubts else ""
        against = sorted({h.get("source_name") or h.get("source") for h in (prior or {}).get("hits", []) if h.get("what") == "FALSE POSITIVE" and mine(h) and not (revised and h.get("source") == "nea_koi25")})
        rule(out, "nobody has shown that it is a false alarm", None if prior is None else not against, "no search in the record" if prior is None else f"called a false positive in {'; '.join(map(str, against[:4]))}" if against else "no source says so"+doubted)
        others_ = refereed_odds(prior, mine, refereed=refereed, number_=number_) if (prior is not None or refereed is not None) else []
        if prior is None and not others_:
            rule(out, "others' refereed odds agree, or the difference is explained", None, "no search in the record")
        elif not others_:
            absent = refereed_absence(refereed, number_)
            known = absent.state == "NOTHING"
            rule(out, "others' refereed odds agree, or the difference is explained", True if known else None,
                 "no refereed paper gives odds for this signal" if known else absent.value)
        else:
            reckoned = "; ".join(o["text"] for o in others_)
            ours_low = mean is not None and mean < FPP and near is not None and near < NFPP
            unexplained, settled_, auto_ = [], [], []
            for o in others_:
                if not (o["above"] and ours_low):
                    continue
                if (e := _is_explained(o, explained)):
                    settled_.append((o, e))
                    continue
                adds, details = _explained_by_additions(o, fpp, bare, mean, near, family)
                if adds:
                    auto_.append((o, adds, details))
                else:
                    unexplained.append(o)
            if unexplained:
                out.append(dict(rule="others' refereed odds agree, or the difference is explained", state=EXPLAIN,
                                why=f"others reckoned: {reckoned}. Higher than the limit while my odds are below; the reason of the difference is not yet in the record (to be explained by a person or a card)", another_cause=False))
            elif settled_ or auto_:
                notes = [f"{e['reason']} ({e['by']})" for _, e in settled_]+[f"my additions ({', '.join(a)}; without them {det})" for _, a, det in auto_]
                rule(out, "others' refereed odds agree, or the difference is explained", True, f"others reckoned: {reckoned}. {'; '.join(notes)}")
                if auto_:
                    out[-1]["explained_by"] = list(dict.fromkeys(x for _, a, _ in auto_ for x in a))
                    out[-1]["explained_papers"] = list(dict.fromkeys(o["paper"] for o, _, _ in auto_))
            else:
                notes = [f"{e['reason']} ({e['by']})" for o in others_ if (e := _is_explained(o, explained))]
                rule(out, "others' refereed odds agree, or the difference is explained", True, f"others reckoned: {reckoned}"+(f". {'; '.join(notes)}" if notes else ""))
        lost = unheard(prior)
        gone, silent = sorted(lost-SPECTRA), sorted(lost & SPECTRA)
        _, _, _, opt_sent = silent_optional(prior)
        if prior is None:
            prior_ok, prior_why = None, "no search in the record"
        elif code in (0, 3) and not gone or prior.get("sources") and not gone:
            prior_ok = True
            prior_why = "every source that could hold a word on this planet answered"
            if silent:
                prior_why += f". No answer from {', '.join(silent)}, which keep spectra and no words about planets"
            if opt_sent:
                prior_why += f". {opt_sent}"
        else:
            prior_ok = False
            prior_why = (f"{opt_sent} " if opt_sent else "") + "a source that matters did not answer, or not in full"+(f": {', '.join(gone)}" if gone else "")
        rule(out, "the search for earlier work was complete", prior_ok, prior_why)
        known_from_prior = any(
            h.get("what") in ("CONFIRMED", "VALIDATED", "FALSE POSITIVE") and not h.get("own_work") and mine(h)
            for h in (prior or {}).get("hits", [])
        )
    if unanswered is not None:    # what a silent archive would have said is unknown, and an unknown is not a no
        # When the program asks again is its own timetable, not a reason: it stays out of the public rule.
        unanswered, spare = ({k: re.sub(r" \(\d+ fails; retry in [^)]*\)", "", str(why)) for k, why in (d or {}).items()} for d in (unanswered, spare))
        rule(out, "every archive that was asked about the star has answered", None if unanswered else True, "; ".join(f"{k}: {why}" for k, why in unanswered.items())[:400] or "yes"+(f", all that are needed. Without an answer so far: {'; '.join(f'{k}: {why}' for k, why in spare.items())}"[:300] if spare else ""))
    if image and (fpp.get("image_companions") or {}).get("pending"):
        rule(out, "image requests for this star are settled", None, "an image request is still pending")
    sourced(out, planet)
    kind = settle(out, planet, fpp, star)
    cf = confirmed_family_info(bare[0], mean, family) if helped else None
    odds = None if mean is None else dict(
        alone=bare[0], used=mean, upper=high,
        **({"giant_mass": body} if body else {}),
        factor=family["factor"] if helped else None,
        signals=family["signals"] if helped else [],
        why=(raw_family or {}).get("why") or "",
        **({} if cf is None else dict(partners=cf["partners"], partner_names=cf["partner_names"], rule_version=cf["rule_version"])),
        **({} if told_ is None else dict(wrong_period=wrong)),
    )
    known = bool((raw_family or {}).get("self_settled")) or known_from_prior
    wf = candidate_mark(bare[0], bare[1], raw_family, kind=kind, rules=out, known=known, nfpp_plain=near)
    return dict(verdict=kind, odds=odds, rules=out, because=[f"{r['rule']}: {r['state'].lower()}. {r['why']}" for r in out if (r["another_cause"] if kind == "FALSE POSITIVE" else r["state"] != YES) and r["decides"]], telescope=rulebook.telescope([s.get("name") for s in (planet or {}).get("sectors", [])]), **({"waits_for": wf} if wf else {}))


IMAGES, PIXELS, GROUND, OTHERS, FAMILY_ = "the sharp images", "the place of the lost light", "the observations from the ground", "what others wrote", "the other planets of the star"
OF = {IMAGES: r"^a sharp image", PIXELS: r"^(?:no neighbour|the lost light)", GROUND: r"^no observation contradicts", OTHERS: r"^(?:nobody has|others' refereed odds|the search for)"}    # the rules that only ask for this evidence


def switched(given, base):
    """What becomes of the verdict when one piece is taken away or changed, one at a time: each kind of evidence, each assumption, each rule.

    Evidence: the rules that ask for it are not asked, and the odds are those that were worked out without it. So a verdict that stays did not need it. Assumption: the odds are
    those with the assumption. Rule: it is not asked. Collier et al. (2026) did the first of these for the sharp images of 264 candidates."""
    out, runs = [], {d["what"]: d for d in (given["fpp"] or {}).get("depends_on") or []}
    given = dict(given, family=dict(given["family"], always=True) if (base.get("odds") or {}).get("factor") else None)    # with the same argument as the verdict itself

    def with_odds(g, run):
        v = {k: x for k, x in g["fpp"]["values"].items() if not k.startswith(("share_", "companion_chance_"))}    # they belong to the main run
        for k in ("fpp_plain", "nfpp_plain"):
            v.pop(k, None)
            if run.get(k) is not None:
                v[k] = dict(value=run[k])
        v["fpp"], v["nfpp"], v["fpp_upper_95"] = dict(value=run["fpp"]), dict(value=run.get("nfpp")), dict(value=(run.get("range") or [0, run["fpp"]])[1])
        g["fpp"] = dict(g["fpp"], values=v)
        if run["what"] == "without any image":
            g["fpp"].pop("image_sources", None)

    was, base_rules = {r["rule"]: r["state"] for r in base["rules"]}, None

    def look(what, kind, change=None, run=None, drop=r"$^", need_run=False):
        nonlocal base_rules
        if need_run and (run is None or run.get("fpp") is None):
            out.append(dict(off=what, kind=kind, fpp=None, nfpp=None, verdict=None, changes=None, why="the odds without it were not worked out"))
            return
        g = dict(given)
        if change:
            change(g)
        if run:
            with_odds(g, run)
        if not change and not run:
            if base_rules is None:
                base_rules = judge(**g)["rules"]
            all_rules = base_rules
        else:
            all_rules = judge(**g)["rules"]
        rules = [r for r in all_rules if not re.search(drop, r["rule"])]
        kind_ = settle(rules, g["planet"], g["fpp"], g["star"])
        out.append(dict(off=what, kind=kind, fpp=shared(number(g["fpp"], "fpp"), g["family"]), range=[shared(x, g["family"]) for x in run["range"]] if run and run.get("range") else None, nfpp=number(g["fpp"], "nfpp"), verdict=kind_, changes=kind_ != base["verdict"], falls=[r["rule"] for r in rules if r["state"] != YES and was.get(r["rule"]) == YES], holds=[r["rule"] for r in rules if r["state"] == YES and was.get(r["rule"]) != YES]))
    follow, odds = given["follow"] or {}, given["fpp"] is not None
    same = "^it holds when an assumption"
    if (given["fpp"] or {}).get("image_sources"):
        # A discovered image can have verified odds without a follow-up file.
        def without_images(g):
            if g["follow"] is not None:
                g["follow"] = dict(g["follow"], images=[])
        look(IMAGES, "evidence", without_images, runs.get("without any image"), OF[IMAGES]+"|"+same, need_run=odds)
    if number(given["planet"], "offset") is not None:
        def blind(g):
            vals = {k: v for k, v in g["planet"]["values"].items() if not k.startswith(("offset", "neighbours_"))}
            chks = [c for c in g["planet"].get("checks", []) if not re.search(r"lost light|pixels|neighbour", c["what"])]
            g["planet"] = dict(g["planet"], values=vals, checks=chks)
        look(PIXELS, "evidence", blind, runs.get("all neighbours left in"), OF[PIXELS]+"|"+same, need_run=odds and bool(number(given["planet"], "neighbours_excluded")))
    if follow.get("observations"):
        look(GROUND, "evidence", lambda g: g.update(follow=dict(g["follow"], observations=[])), drop=OF[GROUND])
    if given["prior"]:
        look(OTHERS, "evidence", lambda g: g.update(prior=None, refereed=None), drop=OF[OTHERS])
    if (given.get("family") or {}).get("factor"):
        look(FAMILY_, "evidence", lambda g: g.update(family=None))
    for what, run in runs.items():
        if run.get("kind") == "assumption" and run.get("fpp") is not None:
            look(what, "assumption", None, run, same)
    for r in base["rules"]:
        look(r["rule"], "rule", drop="^"+re.escape(r["rule"])+"$")
    return out


def elsewhere(given):
    """The odds that somebody else worked out with the same method: the open catalogue auto-fpp, as the search for earlier work found it. Where the two do not agree
    on which side of the limit the signal lies, the reason is looked for in the numbers. If there is none, that is said."""
    n, mine = given["number_"], number(given["fpp"], "fpp")
    hit = next((h for h in (given["prior"] or {}).get("hits", []) if h.get("source") == "auto_fpp" and n in (h.get("planets") or [])), None)
    try:
        d = json.loads(hit["text"]) if hit else {}
    except ValueError:
        d = {}
    first = next((m for h in (given["prior"] or {}).get("hits", []) if n in (h.get("planets") or []) and "J/AJ/161/24/table7" in str(h.get("says")) and (m := re.search(r"FPP ([<\d.eE+-]+); NFPP ([\d.eE+-]+)", str(h["says"])))), None)
    theirs = d.get("latest_fpp_mean")
    then = dict(in_2021=dict(fpp=first[1], nfpp=float(first[2]), doi="10.3847/1538-3881/abc6af")) if first else {}
    if not isinstance(theirs, (int, float)):
        return then or None
    bare = next((r["fpp"] for r in (given["fpp"] or {}).get("depends_on") or [] if r["what"] == "without any image"), None)
    p, q, why = number(given["planet"], "period"), d.get("period_days"), ""
    out = dict(then, source="auto-fpp", url="https://auto-fpp.com", fpp=theirs, fpp_without_images=d.get("latest_fpp_mean_nocc"), nfpp=d.get("latest_nfpp_mean"), with_image=bool(d.get("has_contrast_curve")), period=q, ours=mine, ours_without_images=bare)
    if p and q and abs(q/p-1) > .002:
        k, seen = q/p, [t["n"] for t in (given["planet"] or {}).get("transits", []) if t.get("state") == "kept"]
        whole = round(k)
        why = f"it used a period of {q:.6g} days, and the transits come every {p:.6g}"
        if whole >= 2 and abs(k/whole-1) < .002 and len({t % whole for t in seen}) > 1:
            why = f"it used a period of {q:.6g} days, which is {whole} times ours. Transits that lie between those are seen, so that period is wrong"
    elif mine is None or (theirs < FPP) == (mine < FPP):
        why = ""
    elif not out["with_image"] and mine < FPP and bare and bare >= FPP:
        near_ = 1/2 < theirs/bare < 2
        why = "it had no sharp image. Without one "+("we get nearly the same" if near_ else "we do not get below the limit either")
    elif (out["nfpp"] or 0) > theirs/2 and mine < FPP and number(given["planet"], "neighbours_not_excluded") == 0:
        why = "most of its chance is a known neighbour, and the images of the telescope exclude every one of them here"
    elif max(theirs, mine) < 5*FPP:
        why = "both lie near the limit"
    else:
        why = "we do not know why"
    out["agree"] = None if mine is None else (theirs < FPP) == (mine < FPP)
    out["why"] = why
    return out


def record(folder, numbers=()):
    folder = Path(folder).resolve()
    numbers = list(numbers) or sorted(m[1] for p in folder.glob("planet_*.json") if (m := re.fullmatch(r"planet_(\d+)\.json", p.name)))
    need(numbers, "no planet_NN.json in this record")
    import public
    commit = public.current()
    out = {}
    with seal.inputs(folder) as hashes:
        for n in numbers:
            given = inputs(folder, n)
            out[n] = judge(**given)
            out[n]["switched_off"] = switched(given, out[n])
            out[n]["elsewhere"] = elsewhere(given)
    doc = dict(what_this_is="Fixed rules, applied to the files of this record by tools/verdict. A test that was not done does not count as passed.",
               commit=commit, inputs=dict(sorted(hashes.items())), signals=out)
    (folder/"verdict.json").write_text(json.dumps(doc, indent=1)+"\n")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("record", type=Path)
    ap.add_argument("numbers", nargs="*")
    a = ap.parse_args()
    try:
        for n, v in record(a.record, a.numbers).items():
            print(f"{n} · {v['verdict']} · {sum(r['state'] == YES for r in v['rules'])} of {len(v['rules'])} rules hold")
            for x in v["because"]:
                print("   "+x[:260])
        return 0
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
