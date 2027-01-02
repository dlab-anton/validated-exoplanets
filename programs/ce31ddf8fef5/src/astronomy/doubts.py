"""Doubts raised by other works and what our measurements show about them.

Per signal, one structured record:
  who             work, version, date, address (url)
  exact_text      their exact words or table row
  meaning         what the doubt means in plain words
  our_measurement program, file, number with sigma (read from our record; never typed by hand)
  outcome         answered | stands | cannot be settled with our data

Sources:
  - Card 89 answers.csv files (`against` rows and those `note` rows that speak against the signal)
  - Card 90 doubts.csv (when supplied; overrides/enriches measurements and outcomes)
"""
import csv
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
import verdict
import source_sentences

OUTCOMES = ("answered", "stands", "cannot be settled with our data")

# Deterministic filter for Card 89 `note` rows that speak against a signal
_SPEAKS_AGAINST_RE = re.compile(
    r"(?i)(?:"
    r"likely false alarm|false positive|fp risk|tier[- ]?3[ab]?|off[- ]?target|"
    r"centroid\s+(?:offset|shift|strike)|offset(?:_arcsec|_mean|_qual)?\s*=\s*(?:[1-9]\d|\d\.\d)|"
    r"n_fail\s*=\s*[1-9]|checks_failed|withhold(?:s|ing)?\s+validation|not\s+yet\s+consider\s+it\s+validated|"
    r"ambiguous_period|period_unsure|excluded\.csv|duration_err_exceeds|possibly\s+noise|"
    r"prob_positional\s*<\s*0\.7|low\s+on-target\s+score|p_on_cal\s*=\s*0\.[0-5]|p_on_rank_v5\s*=\s*0\.[0-5]|"
    r"correlated[- ]?noise|raw_sap_check\s*=\s*caution|pointing/quality\s+census\s+failed|"
    r"blend\s+census\s+inconclusive|pixel\s+strike|"
    r"exominer\+\+.*?(?:0\.[0-4]\d\d)|score\s*(?:=|of)?\s*0\.[0-4]\d|"
    r"single\s+transits\s+reach\s+only\s+[0-5]\d%"
    r")"
)

_POS_PROB_RE = re.compile(r"(?i)prob_positional\s*=\s*([01]?\.\d+)")
_EXOMINER_SCORE_RE = re.compile(r"(?i)(?:exominer\+\+.*?(?:score|mean_score)\s*(?:=|of)?\s*|mean_score\s*=\s*)([01]?\.\d+)")


def work_url(work, version="", file_ref=""):
    """Turn a Card 89 work/version identifier into a clickable public URL."""
    w = str(work or "").strip()
    v = str(version or "").strip()
    f = str(file_ref or "").strip()
    if f.startswith(("http://", "https://")):
        return f
    if w.startswith(("http://", "https://")):
        return w
    if w.startswith("zenodo:"):
        rec_id = v.split(":", 1)[1] if v.startswith("zenodo:") else w.split(":", 1)[1]
        return f"https://zenodo.org/records/{rec_id}"
    if w.startswith("github:"):
        repo = w.split(":", 1)[1]
        if v and re.fullmatch(r"[0-9a-f]{7,40}", v):
            return f"https://github.com/{repo}/tree/{v}"
        return f"https://github.com/{repo}"
    if w.startswith("arxiv:"):
        return f"https://arxiv.org/abs/{w.split(':', 1)[1]}"
    if w.startswith("doi:"):
        return f"https://doi.org/{w.split(':', 1)[1]}"
    return w


def note_speaks_against(row):
    """True when a Card 89 `note` row speaks against the signal (rather than being neutral/supportive)."""
    ans = (row.get("answer") or "").strip().lower()
    if ans == "against":
        return True
    if ans != "note":
        return False
    blob = f"{row.get('reason') or ''} {row.get('exact_text') or ''}"
    # Low positional probability in RAVEN
    m_pos = _POS_PROB_RE.search(blob)
    if m_pos and float(m_pos[1]) < 0.70:
        return True
    # ExoMiner++ low score (< 0.5)
    if "exominer" in blob.lower():
        m_em = _EXOMINER_SCORE_RE.search(blob)
        if m_em:
            return float(m_em[1]) < 0.50
    return bool(_SPEAKS_AGAINST_RE.search(blob))


def _norm_sig(sig):
    """Normalize signal identifier like 'TOI-6276.03', 'toi6276.03', 'TIC 117648031.01' -> lowercase key."""
    s = str(sig or "").strip().lower()
    s = re.sub(r"^(toi|tic|koi|epic|kic)[\s-]+", r"\1", s)
    return s


def _measure_answer(record, nn, blob):
    """Read our own record (planet_NN.json, fpp_NN.json, verdict.json) to answer a specific doubt category.
    Returns dict(program, file, number, sigma, text) with ZERO hand-typed numbers."""
    rec = Path(record)
    p = verdict.read(rec / f"planet_{nn}.json") or {}
    fj = verdict.read(rec / f"fpp_{nn}.json") or {}
    vj = (verdict.read(rec / "verdict.json") or {}).get("signals", {}).get(nn) or {}
    low = blob.lower()

    # 1. Pixel / off-target / centroid / neighbour doubt
    if any(k in low for k in ("off-target", "off target", "offset", "centroid", "positional", "tier-3", "gaiavar", "blend", "pixel")):
        src_t = verdict.number(p, "source_target")
        off_arc = verdict.number(p, "offset_arcsec")
        off_sig = verdict.number(p, "offset_sigma")
        nfpp = verdict.number(fj, "nfpp_plain")
        if nfpp is None:
            nfpp = verdict.number(fj, "nfpp")
        if src_t is not None or off_arc is not None:
            bits = []
            if src_t is not None:
                bits.append(f"on-target probability {src_t:.4f}")
            if off_arc is not None and off_sig is not None:
                bits.append(f"centroid offset {off_arc:.2f} arcsec ({off_sig:.1f} sigma)")
            elif off_arc is not None:
                bits.append(f"centroid offset {off_arc:.2f} arcsec")
            if nfpp is not None:
                bits.append(f"nearby false-positive probability {nfpp:.2g}")
            return dict(
                program="measure.py",
                file=f"planet_{nn}.json",
                number=round(off_arc, 3) if off_arc is not None else round(src_t, 5),
                sigma=round(off_sig, 2) if off_sig is not None else None,
                text=", ".join(bits),
            )

    # 2. Weak signal / SNR / false alarm / V-shape / depth / single transits / BIC / duration
    if any(k in low for k in ("snr", "weak", "false alarm", "v-shape", "bic", "noise", "duration", "inconsistent", "single transit")):
        snr = verdict.number(fj, "signal_to_noise") or verdict.number(p, "signal_to_noise")
        dep = verdict.number(p, "depth")
        n_tr = verdict.number(p, "transits_used")
        fpp_v = (vj.get("odds") or {}).get("used")
        bits = []
        if n_tr is not None:
            bits.append(f"{n_tr:.0f} transits")
        if dep is not None:
            bits.append(f"depth {dep:.0f} parts per million")
        if snr is not None:
            bits.append(f"signal-to-noise {snr:.1f} sigma")
        if fpp_v is not None:
            bits.append(f"false-positive probability {100*fpp_v:.2g} percent")
        if bits:
            return dict(
                program="measure.py",
                file=f"planet_{nn}.json",
                number=round(dep, 1) if dep is not None else (round(snr, 2) if snr is not None else None),
                sigma=round(snr, 2) if snr is not None else None,
                text=", ".join(bits),
            )

    # 3. Period ambiguity
    if any(k in low for k in ("period", "alias")):
        per = verdict.number(p, "period")
        wp = (vj.get("odds") or {}).get("wrong_period")
        bits = []
        if per is not None:
            bits.append(f"period {per:.5f} days")
        if wp is not None:
            bits.append(f"wrong-period chance {100*wp:.2g} percent")
        if bits:
            return dict(
                program="explain.py",
                file="verdict.json",
                number=round(per, 6) if per is not None else None,
                sigma=None,
                text=", ".join(bits),
            )

    # 4. General FPP / classifier / vetting doubt
    fpp_v = (vj.get("odds") or {}).get("used")
    nfpp = verdict.number(fj, "nfpp_plain")
    if nfpp is None:
        nfpp = verdict.number(fj, "nfpp")
    snr = verdict.number(fj, "signal_to_noise")
    if fpp_v is not None:
        bits = [f"false-positive probability {100*fpp_v:.2g} percent"]
        if nfpp is not None:
            bits.append(f"nearby false-positive probability {100*nfpp:.2g} percent")
        if snr is not None:
            bits.append(f"signal-to-noise {snr:.1f} sigma")
        return dict(
            program="fpp.py",
            file=f"fpp_{nn}.json",
            number=round(fpp_v, 6),
            sigma=round(snr, 2) if snr is not None else None,
            text=", ".join(bits),
        )
    return dict(program="", file="", number=None, sigma=None, text="no measurement recorded")


def _default_outcome(answer_kind, blob, record, nn):
    """Determine outcome strictly from record rules when Card 90 has not supplied an explicit verdict.
    Never guesses an `against` row away if the record does not explicitly pass the relevant check."""
    rec = Path(record)
    vj = (verdict.read(rec / "verdict.json") or {}).get("signals", {}).get(nn) or {}
    rules = {r["rule"]: r.get("state") for r in (vj.get("rules") or []) if isinstance(r, dict)}
    low = blob.lower()
    if answer_kind == "against":
        # Without Card 90's explicit settlement, an `against` flag stands unless a Card 90 row settles it
        return "stands"
    # For notes speaking against the signal: check if our record's own rule directly answers it
    if any(k in low for k in ("exominer", "classifier", "tabnet")):
        return "cannot be settled with our data"
    if any(k in low for k in ("off-target", "off target", "offset", "centroid", "positional", "tier-3", "blend", "pixel")):
        if rules.get("the lost light comes from the star") == verdict.YES and rules.get("no neighbour can be the source") == verdict.YES:
            return "answered"
        return "stands"
    if any(k in low for k in ("period", "alias")):
        if rules.get("no other period fits") == verdict.YES:
            return "answered"
        return "stands"
    if any(k in low for k in ("snr", "weak", "false alarm", "noise", "inconsistent", "duration", "withhold", "caution", "single transit")):
        if rules.get("the signal is at least 7 times the noise") == verdict.YES and rules.get("the chance of another cause is below 0.015") == verdict.YES:
            return "answered"
        return "stands"
    return "cannot be settled with our data"


def load_answers_csv(paths):
    """Load Card 89 (and first24) answers.csv rows.
    Returns (doubts_by_signal, open_by_signal, claimed_by_signal, all_by_signal).
    Truncated .mrt rows from 89c are never quoted."""
    by_sig = {}
    open_by_sig = {}
    claimed_by_sig = {}
    all_by_sig = {}
    for p in paths:
        p = Path(p)
        if not p.is_file():
            continue
        with p.open(newline="", encoding="utf-8", errors="replace") as f:
            for row in csv.DictReader(f):
                sig = _norm_sig(row.get("signal"))
                if not sig:
                    continue
                row = dict(row)
                if str(row.get("file") or "").lower().endswith(".mrt"):
                    row["exact_text"] = ""  # 89c truncated .mrt rows are never quoted on any page
                all_by_sig.setdefault(sig, []).append(row)
                ans = (row.get("answer") or "").strip().lower()
                if ans == "open":
                    open_by_sig.setdefault(sig, []).append(row)
                elif ans == "claimed":
                    claimed_by_sig.setdefault(sig, []).append(row)
                if note_speaks_against(row):
                    by_sig.setdefault(sig, []).append(row)
    return by_sig, open_by_sig, claimed_by_sig, all_by_sig


def readers_summary(all_rows):
    """Summarize how many distinct earlier works readers inspected for a signal and name any notable work."""
    works = sorted({(r.get("work") or "").strip() for r in (all_rows or ()) if (r.get("work") or "").strip()})
    notable = []
    seen_n = set()
    for r in (all_rows or ()):
        w = (r.get("work") or "").strip()
        ans = (r.get("answer") or "").strip().lower()
        if w and ans in ("note", "against") and w not in seen_n:
            seen_n.add(w)
            lbl = "Lafarga et al. 2026 (zenodo:19661442)" if w == "zenodo:19661442" else w
            notable.append(dict(work=w, label=lbl, url=work_url(w, r.get("version") or "", r.get("file") or "")))
    return dict(works_read=len(works), works=works, notable=notable)


def load_card90_csv(path):
    """Load Card 90 doubts.csv if present. Returns {norm_signal: [rows]}."""
    out = {}
    if not path:
        return out
    p = Path(path)
    if not p.is_file():
        return out
    with p.open(newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            sig = _norm_sig(row.get("signal") or row.get("planet"))
            if sig:
                out.setdefault(sig, []).append(row)
    return out


def build_signal_doubts(signal_key, planet_name, record, nn, answers_rows, card90_rows=()):
    """Build structured doubt records for one signal from Card 89 and optional Card 90 inputs."""
    out = []
    seen = set()
    # 1. Card 90 explicit rows take priority if present
    for r in card90_rows or ():
        work = (r.get("work") or r.get("who") or "").strip()
        ver = (r.get("version") or "").strip()
        date = (r.get("date") or r.get("version_date") or "").strip()
        url = (r.get("url") or r.get("address") or work_url(work, ver, r.get("file") or "")).strip()
        key = (work.lower(), ver.lower())
        if key in seen:
            continue
        seen.add(key)
        exact = (r.get("exact_text") or r.get("exact") or r.get("quote") or "").strip()
        meaning = (r.get("meaning") or r.get("reason") or "").strip()
        outcome = (r.get("outcome") or "").strip().lower()
        if outcome not in OUTCOMES:
            outcome = "cannot be settled with our data"
        meas = _measure_answer(record, nn, f"{meaning} {exact}")
        if r.get("our_measurement"):
            meas["text"] = r["our_measurement"].strip()
        if r.get("our_program"):
            meas["program"] = r["our_program"].strip()
        if r.get("our_file"):
            meas["file"] = r["our_file"].strip()
        out.append(dict(
            signal=nn,
            planet=planet_name,
            who=dict(work=work, version=ver, date=date, url=url),
            answer_kind=(r.get("answer") or "against").strip().lower(),
            exact_text=exact[:500],
            meaning=meaning[:300],
            our_measurement=meas,
            outcome=outcome,
            source="card90",
        ))

    # 2. Card 89 rows (deduplicated per work + version so CSV/MRT/ZIP mirrors of one catalog produce one clean entry)
    for r in answers_rows or ():
        work = (r.get("work") or "").strip()
        ver = (r.get("version") or "").strip()
        date = (r.get("version_date") or r.get("date") or "").strip()
        url = work_url(work, ver, r.get("file") or "")
        key = (work.lower(), ver.lower())
        if key in seen:
            continue
        seen.add(key)
        ans_kind = (r.get("answer") or "note").strip().lower()
        exact = (r.get("exact_text") or "").strip()
        meaning = (r.get("reason") or "").strip()
        meas = _measure_answer(record, nn, f"{meaning} {exact}")
        outcome = _default_outcome(ans_kind, f"{meaning} {exact}", record, nn)
        out.append(dict(
            signal=nn,
            planet=planet_name,
            who=dict(work=work, version=ver, date=date, url=url),
            answer_kind=ans_kind,
            exact_text=exact[:500],
            meaning=meaning[:300],
            our_measurement=meas,
            outcome=outcome,
            source="card89",
        ))
    return out


def _short_clause(text, limit=140):
    s = " ".join(str(text or "").split()).rstrip(".")
    if len(s) <= limit:
        return s
    cut = s[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(",;:")


def _rules_named(items):
    """The rules of ours that weigh what these doubts name, in plain words."""
    said = " ".join(d["meaning"] for d in items).lower()
    named = [w for keys, w in ((("odd and even",), "odd and even transits"), (("second dip",), "a second dip"), (("star", "centre of the light", "neighbour"), "the source of the light"), (("weak", "noise", "uneven", "search"), "the strength of the signal"),
                               (("period",), "the period"), (("score", "odds"), "the odds"), (("shape",), "the shape of the transit"), (("velocity",), "a heavy companion")) if any(k in said for k in keys)]
    named = named or ["the odds"]
    return named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1]


def _works_named(who):
    """One link per work. A work that stands in several places under the same name is named once, its other places as further records."""
    places = {}
    for w in who:
        urls = places.setdefault(w["work"], [])
        if w.get("url") and w["url"] not in urls:
            urls.append(w["url"])
    return [(f"[{name}]({urls[0]})" if urls else name) + (" (" + ", ".join(f"[another record]({u})" for u in urls[1:]) + ")" if urls[1:] else "") for name, urls in places.items()]


def _of_the_odds(meaning):
    """Does this doubt speak of the odds or the score of a paper?"""
    return any(w in str(meaning or "").lower() for w in ("score", "odds", "chance", "false alarm", "false-positive"))


HEADING = "## What others doubted, and what I found"


def speed_reply(record, planet, *, exception_only=False):
    """Keep the single-bad-speed test separate from the fit on the dip clock."""
    import speeds
    from statistics import median
    file = record/speeds.FILE
    text = file.read_text() if file.is_file() else ""
    rows = speeds.read(text)
    found = speeds.alone(text) if len(rows) >= speeds.FEWEST else None
    exception = ""
    if found and not speeds.told(found)[0]:
        if found["all"] > speeds.VARIES:
            v, _, off = found["one"]
            exception = (f"the scatter test sets aside {v:.4g} kilometres per second as probably wrong "
                         f"({abs(off):.4g} kilometres per second from the rest)")
        elif found["invalid"]:
            exception = f"Gaia marked {found['invalid'][0]:.4g} kilometres per second invalid"
    if exception_only and not exception:
        return []
    if not rows:
        return ["no individual speeds in the record"]
    summary = f"{len(rows)} Gaia speeds with a median of {median(v for _, v, _ in rows):.4g} kilometres per second"
    if exception:
        summary += ". " + exception[0].upper() + exception[1:]
    fit, against = verdict.swings(verdict.with_speeds(record, planet), None)
    if not fit:
        motion = "a swing in step with the dips cannot be tested"
    else:
        k, err, _, _ = fit
        motion = ("no clear swing in step with the dips" if against else
                  "the speeds are consistent with the timing of the dips")
        motion += f" (fitted swing {k:.4g} ± {err:.4g} kilometres per second)"
    return [summary + ". " + motion[0].upper() + motion[1:]]


def motion_reply(pair):
    old, new = pair
    return (f"The third data release of Gaia gave a motion error of {old:.2f}; "
            f"the longer data of the fourth give {new:.2f}, as for a single star")


def answers(record, signal, topics, judged=None, *, specific=False):
    """Answer from measurements, even when rebuilding a saved page offline."""
    import rulebook
    planet = verdict.read(record/f"planet_{signal}.json") or {}
    odds = verdict.read(record/f"fpp_{signal}.json") or {}
    if judged is None:
        judged = (verdict.read(record/"verdict.json") or {}).get("signals", {}).get(signal, {})
    parts = []
    def add(label, value, unit="", fmt=".4g", limit=None):
        if value is None:
            parts.append(f"{label} not measured")
            return
        result = f"{label} {value:{fmt}}{unit}"
        if limit is not None:
            side = "below" if value < limit else "above" if value > limit else "at"
            if value != limit and float(format(value, fmt)) == limit:
                side = "just " + side
            result += f", {side} my limit of {limit:g}{unit}"
        parts.append(result)

    if "odds" in topics or ("position" in topics and not specific):
        fpp = (judged.get("odds") or {}).get("used")
        add("chance of another cause", 100*fpp if fpp is not None else None, "%", limit=100*verdict.FPP)
    if "nearby" in topics or (topics & {"odds", "position"} and not specific):
        # The verdict uses the larger of the two neighbourhood estimates.
        nearby = max((v for k in ("nfpp", "nfpp_plain")
                      if (v := verdict.number(odds, k)) is not None), default=None)
        if nearby is not None or "nearby" in topics:
            add("chance of a nearby source", 100*nearby if nearby is not None else None, "%", limit=100*verdict.NFPP)
    if "odds" in topics and "companion" not in topics:
        # A single suspect speed can mimic a stellar companion.
        parts.extend(speed_reply(record, planet, exception_only=True))
    if "position" in topics:
        offset = verdict.number(planet, "offset")
        if offset is None:
            offset = verdict.number(planet, "offset_arcsec")
        add("shift in the pixel image", offset, " arcseconds")
        if (target := verdict.number(planet, "source_target")) is not None:
            import math
            limit = 1 - 1/(1+math.exp(rulebook.PIXEL_SURE/2))
            add("chance the dip is on this star", target)
            side = "above" if target > limit else "below" if target < limit else "at"
            parts[-1] += f", {side} the threshold for a clear location (about {limit:.4g})"
    if "companion" in topics:
        cn = verdict.companion_numbers
        rows = list(cn.gaia_rows(verdict.read(record/"identity.json") or {},
                                 verdict.read(record/"catalogues.json") or {}))
        if pair := cn.older_ruwe(rows):
            parts.append(motion_reply(pair))
        else:
            ruwe = next((r["value"] for r in reversed(rows)
                         if r["metric"].endswith(".ruwe") and r["value"] is not None), None)
            if ruwe is None:
                star = verdict.read(record/"star.json") or {}
                ruwe = next(((r.get("measured") or {}).get("value") for r in star.get("checks", [])
                             if (r.get("measured") or {}).get("unit") == "RUWE"), None)
            add("Gaia motion error for one star", float(ruwe) if ruwe is not None else None, limit=rulebook.RUWE)
        parts.extend(speed_reply(record, planet))
    if "eclipse" in topics:
        odd = verdict.number(planet, "odd_even_sigma")
        limit, other, _ = verdict.odd_even_limit(planet, odd)
        add("difference between odd and even dips", odd, " sigma", limit=limit)
        if other is not None:
            add("by the scatter of single dips", other, " sigma", limit=limit)
        add("strongest second dip", verdict.number(planet, "eclipse_strongest_sigma"), " sigma")
    if "period" in topics:
        add("time between dips", verdict.number(planet, "period"), " days", ".7g")
    if "waves" in topics:
        rule = next((r for r in judged.get("rules", []) if r["rule"] == "no waves beside the dip"), {})
        p = re.search(r"permutation p ([0-9.+eE-]+)", rule.get("why", ""))
        add("wave test probability", float(p[1]) if p else rule.get("value"))
    if "snr" in topics:
        add("signal above the noise", verdict.number(planet, "signal_to_noise") or verdict.number(odds, "signal_to_noise"), " sigma", limit=verdict.SNR)
    if "v_shape" in topics:
        add("star density from the dip", verdict.number(planet, "stellar_density_from_transit"), " g/cm³")
        add("star density from the record", verdict.number(planet, "star_density"), " g/cm³")
    return parts or ["no corresponding measurement in the record"]


def findings_lines(record, rows, per_source=False):
    planet, signal = rows[0]["planet"], rows[0]["signal"]
    groups, listings = source_sentences.groups(rows, per_source)
    lines = []
    shown = set()
    by_topic = {}
    for group in groups:
        by_topic.setdefault(tuple(group[0]["fact"]["topics"]), []).append(group)
    for topics, related in by_topic.items():
        lines.extend(source_sentences.bullet(group) for group in related)
        bits = (answers(record, signal, set(topics)) if record is not None else
                [related[0][0]["our_measurement"]["text"]])
        chunks = []
        for bit in bits:
            if bit in shown:
                continue
            shown.add(bit)
            if not chunks or len(chunks[-1]) + len(bit) + len(planet) > 310:
                chunks.append(bit)
            else:
                chunks[-1] += ". " + bit[:1].upper() + bit[1:]
        lines.extend(f"- What I measure for {planet}: {part}. ({source_sentences.LINK})" for part in chunks)
    if listings:
        topics = {t for r in listings for t in r["fact"]["reply_topics"]}
        bits = []
        if topics:
            bits = (answers(record, signal, topics, specific=True) if record is not None else
                    list(dict.fromkeys(r["our_measurement"]["text"] for r in listings
                                       if r["fact"]["reply_topics"])))
        lines.extend(["", source_sentences.closing(planet, listings, topics,
                                                    [b for b in bits if b not in shown])])
    return lines


def failed_rules(record):
    """{signal: failed rules} of a record: those that decide, and those that are shown and do not decide."""
    judged = (verdict.read(record/"verdict.json") or {}).get("signals") or {}
    failing, aside = {}, {}
    for n, signal in judged.items():
        for rule in signal.get("rules") or ():
            if rule.get("state") == verdict.NO:
                group = failing if rule.get("decides", True) else aside
                group.setdefault(n, []).append(rule["rule"])
    return failing, aside


def record_section(record, doc, numbers):
    """Rebuild the complete section, including the independent odds and our reply."""
    import refereed
    ref = []
    for bullet in refereed.star_bullets(record, numbers):
        # Keep the separately verified explanation verbatim. Give a long
        # reply its own paragraph beneath the claim.
        if len(source_sentences.visible(bullet)) > 350:
            split = re.search(r"(?<=\.) (?=[A-Z])", bullet)
            if split and split.start() <= 350:
                ref.extend([bullet[:split.start()], "", bullet[split.end():], ""])
            else:
                ref.extend([bullet.removeprefix("- "), ""])
        else:
            ref.append(bullet)
    failing, aside = failed_rules(record)
    lines = star_section(doc, failing=failing, record=record, aside=aside)
    if ref:
        return [HEADING, "", *ref, *(lines[2:] or [""])]
    return lines


def star_section(doubts_doc, told=(), failing=None, record=None, *, aside=None):
    """Render the doubts and replies for a star README.
    told = {(number, work)}: papers whose odds the page has told already for this signal; their one-line doubt about the odds is not said twice.
    failing and aside map signal numbers to failed rules that decide and do not decide, respectively.
    Returns [] when there are no doubts."""
    items = (doubts_doc or {}).get("doubts") or []
    if not items:
        return []
    only_listings = all(d.get("answer_kind") == "listing" and "fact" in d for d in items)
    lines = ["## Other listings" if only_listings else HEADING, ""]
    mine = [d for d in items if d.get("source") == "earlier_gate"]
    for planet in dict.fromkeys(d["planet"] for d in mine):
        its = [d for d in mine if d["planet"] == planet]
        signal = its[0].get("signal")
        no = (failing or {}).get(signal)
        extra = (aside or {}).get(signal, [])
        m = its[0].get("our_measurement") or {}
        shown = m.get("shown_not_met")
        if extra and (not shown or len(extra) > 1):
            shown = ", ".join(f'"{rule}"' for rule in extra) + (" does" if len(extra) == 1 else " do") + " not hold (see [RULES.md](RULES.md))"
        note = ""
        if shown:
            label = "These tests are shown and do not decide" if len(extra) > 1 else "One more test is shown and does not decide"
            note = f"{label}: {shown}."
        # The odds paragraph may refer to this work too. It cannot replace a finding.
        if all("fact" in d for d in its):
            lines.extend(findings_lines(record, its, doubts_doc.get("one_line_per_source")))
            if no:
                lines.append(f"- Some rules for {planet} fail. See [RULES.md](RULES.md).")
            if note:
                lines.append(f"- {planet} — {note}")
            continue
        legacy = [d for d in its if "fact" not in d]
        for says in dict.fromkeys(d["meaning"] for d in legacy if not ((d.get("signal"), d["who"].get("work")) in told and _of_the_odds(d["meaning"]))):
            who = [d["who"] for d in legacy if d["meaning"] == says]
            lines.append(f"- {planet}, " + ", ".join(_works_named(who)) + f": {says}.")
        reply = f"- What I measure for {planet}: {m['text']} (`{m['file']}`)."
        if no:
            reply += " Not all rules hold: " + ", ".join(f'"{rule}"' for rule in no) + (" does" if len(no) == 1 else " do") + " not (see [RULES.md](RULES.md))."
        else:
            reply += " All rules " + ("that decide " if shown else "") + "hold, also those for " + _rules_named(its) + "."
        if note:
            reply += " " + note
        if record is not None and any("motion error" in d["meaning"] for d in legacy):
            cn = verdict.companion_numbers
            if pair := cn.older_ruwe(cn.measure(record)):
                reply += " " + motion_reply(pair) + "."
        lines.append(reply)
    for d in (d for d in items if d.get("source") != "earlier_gate"):
        who = d.get("who") or {}
        w_lbl = who.get("work") or "an earlier work"
        w_date = f" ({who['date']})" if who.get("date") else ""
        w_link = f"[{w_lbl}]({who['url']}){w_date}" if who.get("url", "").startswith(("http://", "https://")) else f"{w_lbl}{w_date}"
        planet = d.get("planet") or f"signal {d.get('signal', '')}"
        meaning = _short_clause(d.get("meaning") or d.get("exact_text") or "flagged this signal", 130)
        meas = d.get("our_measurement") or {}
        m_txt = meas.get("text") or "no direct test is in this record"
        m_file = meas.get("file") or "record"
        outcome = (d.get("outcome") or "cannot be settled with these data").replace("our data", "these data")
        s1 = f"For {planet}, {w_link} noted: {meaning}."
        if d.get("source") == "public_doubts":
            s2 = f"{m_txt.rstrip('.')}."
        else:
            end = {"answered": "This answers it", "stands": "The doubt stands"}.get(outcome, "These data cannot settle it")
            s2 = f"I measure {m_txt} (`{m_file}`). {end}."
        lines.append(f"- {s1} {s2}")
    lines.append("")
    return lines


def batch_paper_doubts(folder, rows):
    """Collect structured doubt entries across validated planets in `rows` for the Batch PDF."""
    folder = Path(folder)
    out = []
    for r in rows:
        if r.get("status") != "validated":
            continue
        dp = folder / r["folder"] / "record/doubts.json"
        if not dp.is_file():
            continue
        doc = json.loads(dp.read_text())
        nn = r["planet"][-2:]
        for d in doc.get("doubts") or []:
            if d.get("answer_kind") != "listing" and (d.get("signal") == nn or d.get("planet") == r["planet"]):
                out.append(d)
    return out


def batch_doubt_counts(items):
    """(doubts, planets with a doubt, doubts that our measurements answer)."""
    return len(items), len({d.get("planet") for d in items}), sum(d.get("outcome") == "answered" for d in items)


def write_book(entries, out_csv, out_md):
    """Write the book of all stars (including signals held back) with doubts and outcomes."""
    cols = ("signal", "planet", "tic", "status", "reason_out", "doubts_count", "doubts_outcomes", "doubts_works", "our_measurements")
    with Path(out_csv).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        for e in entries:
            w.writerow({k: e.get(k, "") for k in cols})
    lines = [
        "# Book of all stars and doubts of others",
        "",
        "Every signal evaluated for this release, including signals held back, with every doubt raised by other works and its outcome.",
        "",
        "| Signal | Planet | TIC | Status | Reason held back | Doubts | Outcome |",
        "|---|---|---|---|---|---:|---|",
    ]
    for e in entries:
        lines.append(
            f"| {e.get('signal','')} | {e.get('planet','')} | {e.get('tic','')} | {e.get('status','')} | {e.get('reason_out','')} | {e.get('doubts_count',0)} | {e.get('doubts_outcomes','')} |"
        )
    Path(out_md).write_text("\n".join(lines) + "\n", encoding="utf-8")
