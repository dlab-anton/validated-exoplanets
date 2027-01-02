"""Plain-language rules, unified Use of AI statement, Askully credit, living-text footer,
switched-off evidence summaries from verdict.json, readability gate, and exhaustive
program-checked number tracing for all public pages.

Limits come from external sources where they state one, and from our own choice of style otherwise:
  SKYDEX_WORDS      250..500 words (source: skydex.org/submit.txt & check_finding.py)
  SKYDEX_SHORT      120 chars      (source: skydex.org/submit.txt & scripts/check_finding.py)
  ASKULLY_ABSTRACT  300 words      (source: askully.org/llms.txt)
  ASKULLY_TITLE     200 chars      (source: askully.org/llms.txt)
  ASKULLY_PAGES     5 pages        (source: askully.org/llms.txt)
  ZENODO_WORDS      200 words      (our own choice of style)
  SENTENCE_WORDS    30 words       (our own choice of style)
  STAR_WORDS        900 words, 250 more for each further planet of the star (our own choice of style)
  FRONT_PROSE_WORDS 600 words      (our own choice of style)
  BATCH_README_WORDS 500 words     (our own choice of style)
"""
import csv
import datetime
import html
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
import answer
import companion_numbers
from core import need
import first_lister
import first_evidence
import image_rights
import verdict

# ---- length limits (source-backed vs our own choice of style)
SKYDEX_WORDS = (250, 500)      # source: skydex.org/submit.txt ("~250-500 words") for prose; table rows included up to SKYDEX_MAX_WORDS
SKYDEX_PER_PAGE = 24           # source: skydex.org front page searches the first 24 identifiers
SKYDEX_MAX_WORDS = 900         # source: scripts/check_finding.py advisory limit (len(body.split()) <= 900)
SKYDEX_LIGHT = "folded_light.csv"    # the numbers in the chart of a page, beside its catalog.csv
SKYDEX_COLUMNS = dict(x="hours", y=["light_change_ppm"], line=["fitted_transit_ppm"], err="error_ppm")    # source: scripts/chart.py, recipe()
SKYDEX_SHORT = 120             # source: skydex.org/submit.txt and scripts/check_finding.py
ASKULLY_ABSTRACT = 300         # source: askully.org/llms.txt
ASKULLY_TITLE = 200            # source: askully.org/llms.txt
CATALOG_FIRST_BATCH = 17       # First batch issued under the Turnstone name
CATALOG_NAME = "Turnstone Exoplanet Catalog"
FRONT_TITLE = f"# 🐦 {CATALOG_NAME}"
CATALOG_SUBTITLE = "Statistically validated planets from the public light of TESS, Kepler and K2"
ASKULLY_PAGES = 5              # source: askully.org/llms.txt
BATCH_PAGES = 6                # a batch paper aims at 5 pages too; one more is fine for its light curves (owner, 29 December 2026)
ZENODO_WORDS = 200             # our own choice of style: short summary, not a second paper
SENTENCE_WORDS = 30            # our own choice of style: one idea per sentence
STAR_WORDS_MORE = 250          # for each further planet of the same star: each has its own table line, picture, finder and doubts
STAR_WORDS = 900               # our own choice of style: concise star README (full table in RULES.md)
FRONT_PROSE_WORDS = 600        # our own choice of style: front-page prose outside planet/batch tables
BATCH_README_WORDS = 500       # our own choice of style: batch README prose outside planet table
STYLE_NOTES = []               # what our own choices of style say about the pages of this run


def style_note(text):
    """Our own lengths are a wish, not a rule: said once, and nothing stops (owner, 31 December 2026: no rebuild for a sentence that is too long).
    What others enforce (words of a Skydex page, pages of the paper) and every wrong fact still stops."""
    if text not in STYLE_NOTES:
        STYLE_NOTES.append(text)
        print("style, does not stop: "+text, file=sys.stderr)

# ---- Askully checks & Use of AI
ASKULLY_CHECKS = {
    "ran_code": "I ran the code myself and got the same result",
    "known_answers": "I tested it on examples where I already know the answer",
    "worked_steps": "I worked through each step myself",
    "other_ai": "I asked a different AI model to find mistakes",
    "searched_known": "I searched for whether this is already known",
    "not_checked": "I have not been able to check it yet",
}
# The one place of this sentence for every new page; about.json says it only where it is another one. A page keeps the sentence that it was made with (in record/how.json).
DEFAULT_AI_SYSTEMS = "Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text."
DEFAULT_AI_DECIDED = "Fixed programs with published rules decided every result; no AI model decides on a planet."
ASKULLY_CREDIT = "Written in the format that Askully suggests (askully.org)."
ASKULLY_CREDIT_CORE = "Written in the format that Askully suggests (askully.org)"
ASKULLY_FOOTER_TEXT = "Prepared for sharing on Askully (v3)"

# ---- forbidden patterns
MODEL_VERSION_RE = re.compile(
    r"(?i)\b(?:"
    r"claude\s*(?:[0-9]|opus\s*[0-9]|sonnet\s*[0-9]|haiku\s*[0-9])|"
    r"gemini\s*[0-9]|"
    r"gpt[- ]?[0-9]|"
    r"o[134](?:-mini|-pro)?\b|"
    r"llama[- ]?[0-9]|"
    r"qwen[- ]?[0-9]"
    r")"
)
HYPE_WORKSHOP_RE = re.compile(
    r"(?i)\b(?:"
    r"breakthrough|first\s+ever|revolutionary|groundbreaking|unprecedented|game[- ]changing|"
    r"unboosted|receipts?|hostile|audit(?:ed|s)?|gates?|canonical|immutable|forensic|"
    r"decisively|cleanly|strictly|load[- ]bearing|transparently|honest(?:ly)?|robustly|"
    r"exact(?:ly)?[- ]source|novel"
    r")\b"
)
STIFF_PHRASES_RE = re.compile(
    r"(?i)(?:"
    r"does\s+not\s+constitute\s+dynamical\s+mass\s+confirmation|"
    r"pixel[- ]level\s+localization|pixel\s+localization|"
    r"vetted\s+archival\s+candidates|"
    r"machine[- ]checkable\s+catalog(?:ue)?|"
    r"unvetted\s+against\s+eclipsing\s+stars|"
    r"that\s+was\s+asked|"
    r"thousands\s+of\s+(?:public\s+)?(?:transit\s+|planet\s+|candidate\s+)|"
    r"\bstand(?:s)?\s+in\b|"
    r"carries\s+all\s+numbers|"
    r"weigh(?:ed|s|ing)?\s+(?:eclipsing\s+stars|other\s+causes)|"
    r"fall(?:s)?\s+back\s+to\s+(?:a\s+)?candidates?"
    r")"
)
FIRST_PERSON_PLURAL_RE = re.compile(r"(?i)\b(?:we|our|ours|ourselves)\b")
TITLE_RE = re.compile(r"\[[^\]\n]*\]\(<https?://[^>\n]*>\)")    # the title of someone's work is a quotation
ASKULLY_ENDORSE_RE = re.compile(
    r"(?i)\b(?:"
    r"(?:checked|approved|endorsed|verified|reviewed|certified)\s+by\s+askully|"
    r"askully\s+(?:checked|approved|endorsed|verified|reviewed|certified)"
    r")\b"
)
PEER_REVIEW_RE = re.compile(r"(?i)\bpeer[- ]reviewed\b|\bAI\s+peer\s+review")
OBS_REQUEST_RE = re.compile(
    r"(?i)\b(?:"
    r"requested\s+observations|"
    r"we\s+request\s+(?:new\s+|follow[- ]up\s+)?observations|"
    r"request(?:s|ing)?\s+(?:new\s+|follow[- ]up\s+)?observations|"
    r"observers\s+should\s+(?:observe|collect|measure)"
    r")\b"
)
PROVEN_PLANET_RE = re.compile(
    r"(?i)\b(?:planet(?:s)?\s+(?:is|are)\s+proven|proves?\s+(?:that\s+)?(?:it|this|these|the\s+planet)|proved\s+to\s+be\s+a\s+planet)\b"
)
CONFIRMED_RE = re.compile(r"(?i)\bconfirm(?:ed|s|ing)?\b")
CONFIRMED_OK_CONTEXT = re.compile(
    r"(?i)(?:"
    r"not\s+(?:yet\s+)?confirmed|"
    r"validated,\s*confirmed\s+or\s+(?:refuted|ruled)|"
    r"already\s+confirmed|"
    r"already\s+called\s+(?:a\s+)?confirmed\s+planets?\s+by\s+others|"
    r"independently\s+confirmed|"
    r"confirm\s+or\s+refute|"
    r"neither\s+(?:validated|confirmed)|"
    r"without\s+confirming|"
    r"planets?\s+with\s+a\s+measured\s+mass"
    r")"
)

SKYDEX_PER_PAGE = 24
_ZENODO_CITES = (
    ("10.3847/1538-3881/abc6af", "references", "publication-article"),
    ("10.3847/1538-3881/aea4aa", "references", "publication-article"),
    ("10.3847/1538-3881/aafb79", "references", "publication-article"),
)
_ZENODO_LIGHT = {
    ("TESS-SPOC", "light curve"): "10.17909/t9-wpz1-8s54",
    ("TESS-SPOC", "pixels"): "10.17909/t9-wpz1-8s54",
    ("QLP", "light curve"): "10.17909/t9-r086-e880",
    ("SPOC", "light curve"): "10.17909/t9-nmc8-f686",
    ("SPOC", "pixels"): "10.17909/t9-yk4w-zc73",
    ("Kepler", "light curve"): "10.17909/T98304",
    ("Kepler", "pixels"): "10.17909/T98304",
    ("K2", "light curve"): "10.17909/T9WS3R",
    ("K2", "pixels"): "10.17909/T9K30X",
    ("EVEREST", "light curve"): "10.17909/T9501J",
    ("K2SFF", "light curve"): "10.17909/T9BC75",
}
_ZENODO_LISTS = ("10.26133/NEA13", "10.26134/ExoFOP5")
_LICENCE_ASKULLY = {"CC-BY-4.0": "cc-by", "CC-BY-SA-4.0": "cc-by-sa", "CC-BY-NC-ND-4.0": "cc-by-nc-nd"}

# Abbreviations universally understood across scientific fields and web repositories
UNIVERSAL_ABBR = {
    "AI", "DOI", "DOIS", "ORCID", "URL", "URLS", "PDF", "CSV", "JSON", "ZIP", "UTC",
    "CC", "BY", "SA", "NC", "ND", "ESA", "NASA", "MIT", "K2", "OK", "ID", "IDS",
    "HTML", "SVG", "CLI", "API", "US", "UK", "EU", "UN", "MD5", "SHA", "SHA256",
    "HTTP", "HTTPS", "ISO", "AAS", "PC", "I", "II", "III", "IV", "V", "VI", "VII",
    "VIII", "IX", "X", "WITHDRAWN", "VALIDATED", "CANDIDATE", "FALSE", "POSITIVE",
    "NOT", "NONE", "PASS", "FAIL", "ON", "TARGET", "DRY", "RUN", "TEST", "ONLY",
    "OLD", "RECORDS", "PLANET", "STAR", "README", "CHANGELOG", "RULES", "LICENSE", "NOTICE",
    "JUDGE", "PACKAGE", "LOOKED", "ZENODO", "SKYDEX", "ASKULLY", "VERSION",
}
DOMAIN_JARGON_TOKENS = {
    "FPP", "NFPP", "TESS", "MAST", "SPOC", "QLP", "SAP", "PDCSAP", "RUWE", "BJD",
    "TDB", "TTV", "TTVS", "RV", "RVS", "EB", "EBS", "PRF", "TPF", "DR3", "DR4",
    "DR2", "MCMC", "BLS", "TLS", "SG1", "LCO", "SOAR", "CTOI", "KOI", "TOI", "TIC",
    "KIC", "EPIC", "TSM", "ESM", "SED", "FWHM", "XUV", "SNR", "PPM", "AU", "TEFF",
    "LOGG", "NEA", "VSX", "SIMBAD", "NED", "CADC", "KOA", "NTRS", "HAL", "TRICERATOPS",
    "RAVEN", "EXOFOP", "GALAH", "APOGEE", "LAMOST", "RAVE", "ZTF", "CHEOPS", "TGLC",
}
STAR_ID_PREFIX_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:TOI|KOI|TIC|KIC|EPIC|HD|HIP|GJ|TYC|GSC|UCAC4|APASS|2MASS|WISE|BD|CD|CPD|LHS|LTT|LP|WASP|HAT|SDSS|GALAH|RAVE|AP|DENIS|PPMX|PM|CCDM|CPC|ASCC|GPM|GCRV|AG|CF|GC)[- +]?[A-Z0-9][A-Z0-9.+\-]*(?![A-Za-z0-9])"
)
GAIA_ID_RE = re.compile(r"\bGaia\s+DR[1-4](?:\s+and\s+DR[1-4])?\s+\d{10,20}\b")


def parse_askully_checks(raw):
    """Parse askully_checks whether stored as a comma-separated string or a list/tuple."""
    if not raw:
        return []
    if isinstance(raw, str):
        return [x.strip() for x in raw.split(",") if x.strip()]
    return [str(x).strip() for x in raw if str(x).strip()]


def default_ai_block(settings=None):
    """Build the `ai` dict for about.json from user settings. Never invents what the author checked."""
    s = settings or {}
    checks = parse_askully_checks(s.get("askully_checks"))
    return {
        **{key: s[name].strip() for key, name in (("systems", "ai_systems"), ("decided", "ai_decided")) if s.get(name)},
        "askully_checks": list(checks),
        "checked_by_author": (s.get("checked_by_author") or "").strip(),
        "askully_checks_options": dict(ASKULLY_CHECKS),
    }


def validate_ai(about, require_checked=True):
    """Validate and return the unified Use of AI strings from about.json."""
    ai = (about or {}).get("ai")
    if not isinstance(ai, dict):
        ai = {}
    systems = (ai.get("systems") or DEFAULT_AI_SYSTEMS).strip()
    decided = (ai.get("decided") or DEFAULT_AI_DECIDED).strip()
    checks = parse_askully_checks(ai.get("askully_checks"))
    checked = (ai.get("checked_by_author") or "").strip()
    need(systems, "about.json: ai.systems is empty")
    need(not MODEL_VERSION_RE.search(systems), f"about.json: ai.systems may not name model version numbers: {systems}")
    need(decided, "about.json: ai.decided is empty")
    bad_keys = [k for k in checks if k not in ASKULLY_CHECKS]
    need(not bad_keys, f"about.json: unknown Askully check key(s): {', '.join(bad_keys)}")
    need(not ("not_checked" in checks and len(checks) > 1), "about.json: askully_checks cannot combine not_checked with other checks")
    if require_checked:
        need(checks, "about.json: ai.askully_checks is empty. Record what the author checked in person using Askully's six check keys before building")
        need(checked, "about.json: ai.checked_by_author is empty. State in plain sentences what the author checked in person before building")
        need(not MODEL_VERSION_RE.search(checked), "about.json: ai.checked_by_author may not name model version numbers")
        need(not PEER_REVIEW_RE.search(checked), 'about.json: do not write "peer reviewed" in ai.checked_by_author; write "reviewed by independent AI agents"')
    full = " ".join(part for part in (systems, decided, checked) if part)
    return {
        "systems": systems,
        "decided": decided,
        "askully_checks": list(checks),
        "checked_by_author": checked,
        "full": full,
    }


def page_about(about, hows, page=None):
    """about.json with the statement on AI that a page was made with. A page keeps it when about.json or the program says something else later: a star's page has it in its own record, the page of a batch (give its text) in the records of its stars."""
    said = [h["ai"] for h in hows if isinstance(h.get("ai"), dict) and h["ai"].get("checked_by_author")]
    if page is not None:
        text = _norm_ws(page)
        said = [ai for ai in ((about or {}).get("ai"), *said) if isinstance(ai, dict)
                and all(_norm_ws(x) in text for x in (ai.get("systems") or DEFAULT_AI_SYSTEMS, ai.get("checked_by_author") or ""))]
    return dict(about or {}, ai=said[0]) if said else about


def last_change(event):
    """What the front page says of the newest line of the log."""
    what, star = (event or {}).get("what"), (event or {}).get("star", "")
    if what == "batch":
        return f"froze {event['batch']} ({event.get('planets', 0)} validated)"
    if what == "repairs":
        return "updated earlier records and checks"
    if what == "programs":
        return "updated the program and this page"
    if what == "published":
        return f"recorded DOI {event.get('doi', '')} for {star}".strip()
    if what == "withdrawn":
        return f"withdrew {star}"
    return f"{what} {star}" if what in ("added", "replaced") else "initialized findings repository"


def use_askully_footer(about):
    """Whether PDFs include the Askully (v3) footer and logo. True by default; set askully_footer: false in about.json to remove it."""
    if not isinstance(about, dict):
        return True
    val = about.get("askully_footer")
    return True if val is None else bool(val)


def living_line(version, day, what_changed, where="the repository log"):
    """Standard living-text footer line: version, date of last change, one-line summary, and where older versions stay."""
    what = str(what_changed or "initial release").strip().rstrip(".")
    return f"Version {version}, updated {day}: {what}. Earlier versions remain in {where}."


# ---- record-driven switched_off summaries (NEVER hardcode ablation results)
def percent_digits(x):
    """Keep enough significant digits to tell which side of either limit."""
    import verdict
    value = 100*x
    for digits in range(2, 18):
        shown = format(value, f".{digits}g")
        if all(x == limit or float(shown) != 100*limit for limit in (verdict.FPP, verdict.NFPP)):
            return shown
    return repr(value)


def fmt_pct_words(x):
    if x is None:
        return "not given"
    return "below 0.0001 percent" if x < 1e-6 else f"{percent_digits(x)} percent"


def fmt_pct_cell(x):
    if x is None:
        return "not given"
    return "below 0.0001 %" if x < 1e-6 else f"{percent_digits(x)} %"


def batch_percent(x, event):
    # A sealed batch retains the exact spelling of its edition.
    if event.get("files") and "odds_format" not in event and x >= 1e-6:
        return f"{100*x:.2g} %"
    return fmt_pct_cell(x)


def fmt_pct_num(x):
    if x is None:
        return None
    return "0.0001" if x < 1e-6 else f"{percent_digits(x)}"


def worked_out_switch(sw):
    """Single shared rule: a switched_off entry was worked out ONLY when changes is an explicit bool (not None)
    and verdict is not None. Missing/null values mean 'not worked out' and are never read as False, 'no', 'still', or 'all'."""
    return isinstance(sw, dict) and isinstance(sw.get("changes"), bool) and sw.get("verdict") is not None


def evidence_switches(verdict_signal):
    """Evidence entries in verdict.json switched_off that were actually worked out
    (excluding trivial no-op 'what others wrote' when changes is explicitly False)."""
    out = []
    for sw in (verdict_signal or {}).get("switched_off") or []:
        if not worked_out_switch(sw):
            continue
        if sw.get("kind") != "evidence":
            continue
        if sw.get("off") == "what others wrote" and sw.get("changes") is False:
            continue
        out.append(sw)
    return out


def _checked_signal(path, nn):
    doc = answer.read(path).require().value
    sig = (doc.get("signals") or {}).get(nn)
    if not sig:
        return answer.UNKNOWN(f"{path}: no verdict for {nn}").require()
    return sig


def switched_off_summary(folder, rows):
    """Read verdict.json switched_off across `rows` and return exact per-evidence counts and ranges.
    Entries where changes is None or verdict is None were not worked out and are omitted.
    Returns dict with keys:
      by_off: {off_key: dict(tested=[], fell=[], stayed=[], fell_fpp=[], fell_nfpp_only=[])}
      n_sensitivity: int (planets with at least one worked-out assumption sensitivity check in switched_off)
      n_total: int
    """
    folder = Path(folder)
    by_off = {}
    n_sens = 0
    for r in rows:
        vpath = folder/r["folder"]/"record/verdict.json"
        nn = r["planet"][-2:]
        sv = _checked_signal(vpath, nn)
        sws = sv.get("switched_off") or []
        if any(worked_out_switch(sw) and sw.get("kind") == "assumption" for sw in sws):
            n_sens += 1
        for sw in evidence_switches(sv):
            key = sw["off"]
            slot = by_off.setdefault(key, dict(tested=[], fell=[], stayed=[], fell_fpp=[], fell_nfpp_only=[]))
            rec = dict(planet=r["planet"], fpp=sw.get("fpp"), nfpp=sw.get("nfpp"), verdict=sw.get("verdict"), changes=sw["changes"], falls=list(sw.get("falls") or []))
            slot["tested"].append(rec)
            if rec["changes"] is True:
                slot["fell"].append(rec)
                if any(f.startswith("the chance of") for f in rec["falls"]):
                    slot["fell_fpp"].append(rec)
                elif any(f.startswith("the part of") for f in rec["falls"]):
                    slot["fell_nfpp_only"].append(rec)
            elif rec["changes"] is False:
                slot["stayed"].append(rec)
    return dict(by_off=by_off, n_sensitivity=n_sens, n_total=len(rows))


def _join_names(names):
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def _fmt_val_list(vals):
    """Format a list of FPP/NFPP fractions in plain percent words (range if >= 3, 'a and b' if 2)."""
    xs = [v for v in vals if v is not None]
    if not xs:
        return ""
    if len(xs) == 1:
        return fmt_pct_words(xs[0])
    if len(xs) == 2:
        a, b = fmt_pct_words(xs[0]), fmt_pct_words(xs[1])
        return a if a == b else f"{a} and {b}"
    lo, hi = min(xs), max(xs)
    a, b = fmt_pct_words(lo), fmt_pct_words(hi)
    return a if a == b else f"{a} to {b}"


def _shared_fpp(x, factor):
    if x is None:
        return None
    if not factor:
        return x
    return x / (x + factor * (1.0 - x))


def fmt_odds_cell(v):
    """Format one of the three required odds values for human pages; missing values say 'not computed'."""
    if v is None:
        return "not computed"
    return "below 0.0001 %" if v < 1e-6 else f"{percent_digits(v)} %"


def _rec_of(star_or_rec):
    p = Path(star_or_rec)
    return p / "record" if (p / "record").is_dir() else p


def _num_opt(x):
    if isinstance(x, dict):
        for k in ("fpp", "value"):
            v = x.get(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)):
                return float(v)
        return None
    if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x)):
        return float(x)
    return None


def has_multi_factor(odds_or_factor):
    """Single source of truth for whether a several-planets factor is active (finite, positive, and not 1).
    Accepts a raw factor, a verdict odds dict, a signal dict, or a three_odds dict."""
    raw = odds_or_factor
    if isinstance(raw, dict):
        if "odds" in raw and isinstance(raw["odds"], dict):
            raw = raw["odds"].get("factor")
        else:
            raw = raw.get("factor")
    val = _num_opt(raw)
    return val is not None and val > 0 and abs(val - 1.0) > 1e-9


def three_odds(star_or_rec, nn, sv=None):
    """Read the three required FPP values WITHOUT the several-planets factor, plus the factor beside them:
      1. public:      public TRICERATOPS alone (public_odds_NN.json -> fpp)
      2. gaia:        with Gaia's published limits, without orbits.py
                      (public_odds_NN.json -> with_gaia_limits/with_gaia/gaia_published/without_orbits,
                       or fpp_NN.json -> values.fpp_with_gaia_published/fpp_without_orbits or depends_on)
      3. full:        with all additions, WITHOUT the several-planets factor
                      (verdict.json -> signals[nn].odds.alone, or fpp_NN.json -> values.fpp)
      4. factor:      the several-planets factor (verdict.json -> signals[nn].odds.factor), or None
      5. with_factor: full with the several-planets factor applied, ONLY when has_multi_factor(factor) (else None)
    Non-finite values (NaN, inf) count as missing with NO fallback to another file.
    orbits_only is judged with factor applied ONCE on both sides."""
    rec = _rec_of(star_or_rec)
    if sv is None and (rec / "verdict.json").is_file():
        sv = (json.loads((rec / "verdict.json").read_text()).get("signals") or {}).get(nn) or {}
    odds_v = (sv or {}).get("odds") or {}
    raw_factor_in = odds_v.get("factor")
    bad_factor = raw_factor_in is not None and _num_opt(raw_factor_in) is None
    factor = _num_opt(raw_factor_in)
    if factor is not None and factor <= 0:
        factor = None
        bad_factor = True
    has_factor = has_multi_factor(factor)

    pub_p = rec / f"public_odds_{nn}.json"
    pub = json.loads(pub_p.read_text()) if pub_p.is_file() else {}
    fpp_p = rec / f"fpp_{nn}.json"
    fj = json.loads(fpp_p.read_text()) if fpp_p.is_file() else {}

    pub_fpp = _num_opt(pub.get("fpp"))
    gaia_fpp = None
    gaia_explicit_bad = False
    for k in ("with_gaia_limits", "with_gaia", "gaia_published", "without_orbits", "fpp_with_gaia", "fpp_gaia", "fpp_without_orbits"):
        if k in pub and pub[k] is not None:
            gaia_fpp = _num_opt(pub[k])
            if gaia_fpp is None:
                gaia_explicit_bad = True
            break
    if gaia_fpp is None and not gaia_explicit_bad and fj:
        fvals = fj.get("values") or {}
        for k in ("fpp_with_gaia_published", "fpp_gaia_published", "fpp_without_orbits"):
            if k in fvals and fvals[k] is not None:
                gaia_fpp = _num_opt(fvals[k])
                if gaia_fpp is None:
                    gaia_explicit_bad = True
                break
    if gaia_fpp is None and not gaia_explicit_bad and fj:
        for dep in fj.get("depends_on") or []:
            what = str(dep.get("what") or "").lower()
            if re.search(r"without.*(?:dr4\s*)?orbits|gaia\s+published\s+limits|with\s+gaia\s+limits|without\s+the\s+path|molusc", what):
                if dep.get("fpp") is not None:
                    gaia_fpp = _num_opt(dep.get("fpp"))
                    if gaia_fpp is None:
                        gaia_explicit_bad = True
                    break

    # full MUST be WITHOUT the several-planets factor; non-finite explicit values count as missing
    if "alone" in odds_v and odds_v["alone"] is not None:
        full_fpp = _num_opt(odds_v["alone"])
    elif fj and "fpp" in (fj.get("values") or {}):
        full_fpp = _num_opt((fj.get("values") or {}).get("fpp"))
    elif not has_factor and not bad_factor:
        full_fpp = _num_opt(odds_v.get("used"))
    else:
        full_fpp = None

    with_factor = _shared_fpp(full_fpp, factor) if (has_factor and full_fpp is not None) else None

    missing = []
    if pub_fpp is None:
        missing.append("public TRICERATOPS alone")
    if gaia_fpp is None:
        missing.append("with Gaia published limits")
    if full_fpp is None:
        missing.append("with all additions")
    if bad_factor:
        missing.append("several-planets factor")

    eff_factor = factor if has_factor else None
    gaia_eff = _shared_fpp(gaia_fpp, eff_factor)
    full_eff = _shared_fpp(full_fpp, eff_factor)
    orbits_only = bool(
        not bad_factor
        and full_eff is not None and full_eff < 0.015
        and gaia_eff is not None and gaia_eff >= 0.015
    )
    return dict(
        public=pub_fpp, gaia=gaia_fpp, full=full_fpp, factor=factor,
        with_factor=with_factor, orbits_only=orbits_only, missing=missing,
    )


def orbits_only_star(star_dir, sigs):
    """Return planet names in one star folder that pass below 1.5% ONLY through our unpublished orbits.py step."""
    star_dir = Path(star_dir)
    vpath = _rec_of(star_dir) / "verdict.json"
    v_sigs = (json.loads(vpath.read_text()).get("signals") or {}) if vpath.is_file() else {}
    return [s["name"] for s in sigs if not s.get("status") and three_odds(star_dir, s["number"], v_sigs.get(s["number"]))["orbits_only"]]


def orbits_only_planets(folder, rows):
    """Return validated planet names across `rows` that pass below 1.5% ONLY through our unpublished orbits.py step."""
    folder = Path(folder)
    out = []
    for r in rows:
        if r.get("status") != "validated":
            continue
        if three_odds(folder / r["folder"], r["planet"][-2:])["orbits_only"]:
            out.append(r["planet"])
    return out


def check_three_odds(repo, rows):
    """Release gate: every validated planet must have all three odds (public TRICERATOPS, Gaia published limits, full).
    Returns list of errors (empty = all three odds present)."""
    repo, errs = Path(repo), []
    for r in rows:
        if r.get("status") != "validated":
            continue
        st_dir = repo / r["folder"]
        nn = r["planet"][-2:]
        t3 = three_odds(st_dir, nn)
        if t3["missing"]:
            errs.append(f"{r['planet']}: required three-odds breakdown has 'not computed' ({', '.join(t3['missing'])}); release stopped until computed")
    return errs


def exominer_low_scores(star_or_rec, nn=None, period=None):
    """Return deduplicated low-score (< 0.5) ExoMiner++ entries from record/prior.json for signal `nn` (or all signals).
    Each entry is dict(label='ExoMiner++', score=float, signal=str)."""
    rec = _rec_of(star_or_rec)
    p = rec / "prior.json"
    if not p.is_file():
        return []
    pj = json.loads(p.read_text())
    n_sigs = 0
    if (rec / "verdict.json").is_file():
        n_sigs = len((json.loads((rec / "verdict.json").read_text()).get("signals") or {}))
    elif (rec / "signals.json").is_file():
        n_sigs = len((json.loads((rec / "signals.json").read_text()).get("signals") or []))
    best = {}
    for h in pj.get("hits") or []:
        if h.get("own_work") or h.get("signal") not in ("this", "star"):
            continue
        blob = " ".join(str(h.get(k) or "") for k in ("source", "source_name", "title", "says"))
        if not re.search(r"exominer", blob, re.I):
            continue
        sc = None
        for sk in ("mean_score", "score"):
            v_sc = h.get(sk)
            if isinstance(v_sc, (int, float)) and not isinstance(v_sc, bool) and math.isfinite(float(v_sc)):
                sc = float(v_sc)
                break
        if sc is None:
            m = re.search(r"(?i)(?:mean_score|score)\s*(?:=|:|of)?\s*([01](?:\.\d+)?|\.\d+)", str(h.get("says") or ""))
            if m:
                sc = float(m[1])
        if sc is None or not (0.0 <= sc < 0.5):
            continue
        pls = [str(x).zfill(2) for x in (h.get("planets") or []) if str(x).strip()]
        if h.get("signal") == "star" and not pls and not isinstance(h.get("period"), (int, float)):
            continue
        if nn is not None:
            matched = False
            if pls:
                matched = nn in pls
            elif period is not None and isinstance(h.get("period"), (int, float)):
                matched = abs(float(h["period"]) - float(period)) / max(float(period), 1e-6) < 0.02
            elif n_sigs <= 1:
                matched = True
            if not matched:
                continue
            key = nn
        else:
            key = pls[0] if pls else (f"{float(h['period']):.3f}" if isinstance(h.get("period"), (int, float)) else "01")
        if key not in best or sc < best[key]["score"]:
            best[key] = dict(label="ExoMiner++", score=sc, signal=key)
    return [best[k] for k in sorted(best)]


def orbits_sentence_star(names):
    """One plain sentence naming planet(s) that pass below 1.5% only through the unpublished Gaia epoch-astrometry step."""
    if not names:
        return ""
    if len(names) == 1:
        return f"{names[0]} passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions."
    return f"{_join_names(names)} pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions."


def orbits_sentence_batch(names, n_good):
    """One plain sentence for a batch page naming planet(s) that pass below 1.5% only through the unpublished Gaia epoch-astrometry step."""
    if not names:
        return ""
    if len(names) <= 3:
        return orbits_sentence_star(names)
    return f"{len(names)} of these {n_good} planets pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions."


def exominer_sentence(planet_name, score):
    """One plain sentence naming a low (< 0.5) ExoMiner++ classifier score."""
    return f"ExoMiner++, a published neural-network classifier, gave {planet_name} a low score of {score:.2f} (below 0.5)."


def exominer_sentence_batch(em_items, n_good):
    """One plain sentence for a batch page naming low (< 0.5) ExoMiner++ scores; capped above 3 planets to a count."""
    if not em_items:
        return ""
    if len(em_items) == 1:
        return exominer_sentence(em_items[0][0], em_items[0][1])
    if len(em_items) <= 3:
        named = _join_names([f"{p} ({sc:.2f})" for p, sc in em_items])
        return f"ExoMiner++, a published neural-network classifier, gave low scores (below 0.5) to {named}."
    return f"ExoMiner++, a published neural-network classifier, gave {len(em_items)} of these {n_good} planets low scores (below 0.5); see each star folder."


GIANT_TERMS = "I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary."


GIANT_QUALIFICATION = (
    "Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, "
    "transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular "
    "orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, "
    "within the NASA Exoplanet Archive planetary ceiling, {relation} the 13 Jupiter-mass IAU "
    "deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion."
)


def display_rule(rule, signal):
    """Keep the rule key stable in records. Say which alternative applies to a giant."""
    if rule == "no second eclipse":
        row = next((r for r in signal.get("rules", []) if r.get("rule") == rule), {})
        if row.get("tested_half_orbit"):
            return "no second eclipse in the orbit search or halfway between transits"
    if rule.startswith("it is smaller than") and (signal.get("odds") or {}).get("giant_mass"):
        return rule + " or passes the Gaia mass test"
    return rule


def _mass_values(mass):
    limit, probability = mass["limit"], mass["above_30"]
    need(0 < limit < verdict.MOST and 0 <= probability < verdict.FPP, "giant does not pass the Gaia mass rule")
    shown = f"{limit:.2f}"
    if float(shown) in (0, verdict.HEAVY, verdict.MOST) and float(shown) != limit:
        shown = str(limit)
    return shown, f"{probability:.3g}"


def giant_note(mass):
    """The circular limit and the remaining probability, including eccentric orbits."""
    shown, probability = _mass_values(mass)
    limit = mass["limit"]
    relation = "and below" if limit < verdict.HEAVY else "at" if limit == verdict.HEAVY else "though above"
    return (
        GIANT_QUALIFICATION.format(relation=relation) + " "
        f"The limit is {shown} Jupiter masses. Including eccentric orbits, the probability of at least "
        f"30 Jupiter masses is {probability}."
    )


def _giant_mass(star, name):
    rec = _rec_of(star)
    signal = verdict.read(rec/"verdict.json")["signals"][name[-2:]]
    mass = (signal.get("odds") or {}).get("giant_mass")
    need(mass, f"{name} lacks a Gaia mass limit and probability")
    return mass


def giant_row(star, name):
    return f"{name}. {giant_note(_giant_mass(star, name))}"


def is_giant(row):
    return float(row.get("radius_earth", row.get("radius")) or 0) >= verdict.RADIUS


def giant_rows(folder, rows):
    return [giant_row(Path(folder)/r["folder"], r["planet"]) for r in rows if is_giant(r)]


def giant_cell(folder, row):
    mass = _giant_mass(Path(folder)/row["folder"], row["planet"])
    return row["planet"], *_mass_values(mass)


def giant_cells(folder, rows):
    return [giant_cell(folder, r) for r in rows if is_giant(r)]


GIANT_TEST = (
    "Above 8 Earth radii, giant planets, brown dwarfs and small stars overlap in size. "
    "Transit odds alone cannot separate them. "
    "I use Gaia Data Release 4 epoch radial velocities, circular orbits and host masses at +1σ. "
    "All 3σ upper limits fall below the NASA Exoplanet Archive limit of 30 Jupiter masses. "
    "The International Astronomical Union deuterium burning boundary is 13 Jupiter masses. "
    "Residual chances include eccentric orbits."
)
GIANT_HEAD = ("Planet", "3σ limit (Jupiter masses)", "Chance of 30 or more")
GIANT_FRONT = (
    "Planets above 8 Earth radii also passed a mass test: Gaia velocities keep each of them below 30 Jupiter masses, "
    "the NASA Exoplanet Archive's limit for planets. Each planet's page gives its own limit."
)


GIANT_FRONT_DR4 = GIANT_FRONT.replace("Gaia velocities", "Gaia DR4 velocities")


def revised_front(text):
    """The revised batch 16 page replaced the table with a sentence naming DR4."""
    return hashlib.sha256(text.encode()).hexdigest() == "5e9abdf48021dc450509b07883199381b71de05686356cf7fae71f4f30abb814"


def giant_short(name, limit, chance):
    return (f"{name}. Gaia DR4 circular 3σ limit: {limit} Jupiter masses. "
            f"Chance of at least 30 Jupiter masses including eccentric orbits: {chance}.")


def giant_table(folder, rows):
    cells = giant_cells(folder, rows)
    if not cells:
        return []
    return [GIANT_TEST, "", "| " + " | ".join(GIANT_HEAD) + " |", "|---|---|---|",
            *("| " + " | ".join(row) + " |" for row in cells), ""]


def frozen_index(name, text):
    """Only exact public batch 16 files before the next rebuild."""
    if name == "README.md" and revised_front(text):
        return True
    return hashlib.sha256(text.encode()).hexdigest() == {
        "README.md": "6056c63caa301294452335bd508b87f9d3c61f192fffc8be8629a6c569b4c533",
        "planets.html": "c9d5eecd786cf1b037be1f773744f463346e130cc0b2dd3696ae32371db4c626",
    }.get(name)


def check_giant_table(text, folder, rows, label, errs, *, frozen=False):
    """Compare the whole table, including the qualification, before tracing unrelated numbers."""
    if frozen and "Because giant planets, brown dwarfs" in text and GIANT_HEAD[1] not in text:
        return check_giant_rows(text, giant_rows(folder, rows), label, errs)
    expected = giant_table(folder, rows)
    if expected:
        # Skydex strips blanks around the pipes.
        block = "\n".join(expected[:-1])
        if block not in text:
            block = re.sub(r" *\| *", "|", block)
        lines = text.splitlines()
        if block not in text or any(lines.count(line) != 1 for line in block.splitlines()[4:]):
            errs.append(f"{label}: missing, changed or repeated Gaia mass table")
        else:
            text = text.replace(block, "", 1)
    if GIANT_TEST in text or GIANT_HEAD[1] in text or "Because giant planets, brown dwarfs" in text:
        errs.append(f"{label}: unexpected Gaia mass statement")
    return text


def check_giant_pdf(text, layout, folder, rows, label, errs, *, frozen=False):
    """Check the rendered rows. Plain pdftotext may read a table by columns."""
    if frozen and "Because giant planets, brown dwarfs" in _norm_ws(text) and GIANT_HEAD[1] not in text:
        return check_giant_rows(text, giant_rows(folder, rows), label, errs)
    cells = giant_cells(folder, rows)
    if cells:
        lines = [_norm_ws(line) for line in layout.splitlines() if line.strip()]
        table = [GIANT_HEAD, *cells]
        for row in table:
            if lines.count(" ".join(row)) != 1:
                errs.append(f"{label}: missing, changed or repeated Gaia mass row for {row[0]}")
        def strip_once(words, body):
            pattern = r"\s+".join(map(re.escape, words.split())).replace(r"\-", "[-–]")
            return re.subn(pattern, "", body, count=1)
        text, count = strip_once(GIANT_TEST, text)
        if not count:
            errs.append(f"{label}: missing or changed Gaia mass test")
        # An adjacent figure can interrupt the default extraction between columns.
        text, count = strip_once(" ".join(" ".join(row) for row in table), text)
        if not count:
            for column in zip(*table):
                text, count = strip_once(" ".join(column), text)
                if not count:
                    errs.append(f"{label}: missing or changed Gaia mass column {column[0]}")
    if "giant planets, brown dwarfs" in _norm_ws(text) or GIANT_HEAD[1] in text:
        errs.append(f"{label}: unexpected Gaia mass statement")
    return text


def check_giant_rows(text, notes, label, errs):
    """Check complete, planet-bound statements before tracing the remaining numbers."""
    if not notes and "Because giant planets, brown dwarfs" not in text:
        return text
    normalized = _norm_ws(text)
    for note in notes:
        if normalized.count(note) != 1:
            errs.append(f"{label}: missing, changed or repeated Gaia mass statement for {note.split('. ')[0]}")
        normalized = normalized.replace(note, "")
    if "Because giant planets, brown dwarfs" in normalized:
        errs.append(f"{label}: unexpected Gaia mass statement")
    # Keep all other line breaks (including PDF list and page numbers).
    return re.sub(r"Because giant planets, brown dwarfs,.*?30 Jupiter masses is [0-9.e+-]+\.",
                  lambda m: "" if any(note.endswith(_norm_ws(m[0])) for note in notes) else m[0],
                  text, flags=re.S)


def skydex_chunks(rows, per_page=SKYDEX_PER_PAGE, *, legacy=False):
    """Split rows into star-grouped chunks of at most `per_page` planets so multi-planet stars never split across pages."""
    groups = []
    by_star = {}
    for r in rows:
        key = r.get("folder") or (r["planet"].rsplit(".", 1)[0] if isinstance(r, dict) else str(r).rsplit(".", 1)[0])
        if key not in by_star:
            by_star[key] = []
            groups.append(by_star[key])
        by_star[key].append(r)
    # Batch 16: 4-8 whitespace words per planet and 1-2 more per giant after
    # stripping spaces at pipes. Even 24 giants fit the 400 words left for tables.
    # Keep the old 93-94 word rows' weight for published correction links only.
    per_page = min(per_page, SKYDEX_PER_PAGE)
    def weight(group):
        return sum(6 if is_giant(r) else 1 for r in group) if legacy else len(group)

    chunks, cur = [], []
    for grp in groups:
        if cur and (len(cur) + len(grp) > per_page or weight(cur + grp) > SKYDEX_PER_PAGE):
            chunks.append(cur)
            cur = []
        for row in grp:
            if cur and (len(cur) == per_page or weight(cur + [row]) > SKYDEX_PER_PAGE):
                chunks.append(cur)
                cur = []
            cur.append(row)
    if cur:
        chunks.append(cur)
    return chunks


def _batch_published_pages(repo, batch_name, log_rows):
    """Return {planet_name: (slug, set_of_planets_on_that_page)} for one frozen batch `batch_name`.
    Reads batches/{batch_name}/planets*.csv and keeps ONLY status == 'validated' rows (the exact planets
    published on that batch's Skydex page(s), star-grouped at SKYDEX_PER_PAGE)."""
    repo = Path(repo)
    b_dir = repo / "batches" / batch_name
    old_good = []
    if b_dir.is_dir():
        for cp in sorted(b_dir.glob("planets*.csv")):
            with cp.open(newline="") as fh:
                for crow in csv.DictReader(fh):
                    if crow.get("planet") and crow.get("status") == "validated":
                        old_good.append(crow)
    chunks = skydex_chunks(old_good, legacy=batch_name == "batch-016")
    out = {}
    for idx, ch in enumerate(chunks, 1):
        slug = f"validated-planets-{batch_name}" if len(chunks) <= 1 else f"validated-planets-{batch_name}-part-{idx}"
        pset = {r["planet"] for r in ch}
        for r in ch:
            out[r["planet"]] = (slug, pset)
    return out


def _batch_withdrawn_set(repo, batch_name):
    """Return set of planet names already recorded as withdrawn in frozen batches/{batch_name}/planets*.csv."""
    repo = Path(repo)
    b_dir = repo / "batches" / batch_name
    out = set()
    if b_dir.is_dir():
        for cp in sorted(b_dir.glob("planets*.csv")):
            with cp.open(newline="") as fh:
                for crow in csv.DictReader(fh):
                    if crow.get("planet") and crow.get("status") != "validated":
                        out.add(crow["planet"])
    return out


def expected_skydex_corrections(repo, batch_name, gone_planets, status_by_planet, log_rows):
    """Compute exact required Skydex corrections for `batch_name`.
    For every newly withdrawn planet (withdrawn in `batch_name` and NOT already withdrawn in an earlier batch),
    finds EVERY earlier frozen batch (and exact -part-P slug) where THAT specific signal was published as 'validated'.
    Returns ordered dict {(old_b, slug): dict(page_planets=set, items=[planet_names], remaining=[planet_names])}."""
    repo = Path(repo)
    earlier_batches = []
    for lr in log_rows:
        if lr.get("what") == "batch" and lr.get("batch"):
            if lr["batch"] == batch_name:
                break
            earlier_batches.append(lr["batch"])
    currently_withdrawn = set()
    last_withdrawn_idx = {}
    pages_by_batch = {}
    for idx, ob in enumerate(earlier_batches):
        pub_ob = _batch_published_pages(repo, ob, log_rows)
        pages_by_batch[ob] = pub_ob
        for pl in pub_ob:
            currently_withdrawn.discard(pl)
        for pl in _batch_withdrawn_set(repo, ob):
            currently_withdrawn.add(pl)
            last_withdrawn_idx[pl] = idx

    newly_gone = [pl for pl in gone_planets if pl not in currently_withdrawn]
    by_page = {}
    for pl in newly_gone:
        since_idx = last_withdrawn_idx.get(pl, -1)
        for idx, ob in enumerate(earlier_batches):
            if idx <= since_idx:
                continue
            hit = pages_by_batch[ob].get(pl)
            if not hit:
                continue
            slug, page_planets = hit
            slot = by_page.setdefault((ob, slug), dict(page_planets=page_planets, items=[], remaining=[]))
            if pl not in slot["items"]:
                slot["items"].append(pl)
    for key, slot in by_page.items():
        slot["remaining"] = [p for p in sorted(slot["page_planets"]) if status_by_planet.get(p) == "validated"]
    return dict(sorted(by_page.items()))


def _signal_rests_on_unpublished(star_dir, nn, sv=None):
    """True if signal `nn` in `star_dir` passes validation only because of our unpublished step (orbits.py)
    or an unpublished extension when Gaia-published odds are not separately present."""
    rec = _rec_of(star_dir)
    if sv is None:
        sv = _checked_signal(rec/"verdict.json", nn)
    pub = answer.read(rec/f"public_odds_{nn}.json").require().value
    fj = answer.read(rec/f"fpp_{nn}.json").require().value
    t3 = three_odds(star_dir, nn, sv=sv)
    if t3["gaia"] is not None:
        return t3["orbits_only"]
    factor = ((sv or {}).get("odds") or {}).get("factor")
    ex = pub.get("without_excluded_neighbours") or {}
    pfpp = ex.get("fpp") if ex.get("excluded") else pub.get("fpp")
    pnfpp = ex.get("nfpp") if ex.get("excluded") else pub.get("nfpp")
    if pfpp is not None and _shared_fpp(pfpp, factor) >= 0.015:
        return True
    if pnfpp is not None and pnfpp >= 0.001:
        return True
    for dep in fj.get("depends_on") or []:
        if dep.get("what") == "without what Gaia excludes" and dep.get("fpp") is not None:
            if _shared_fpp(dep["fpp"], factor) >= 0.015:
                return True
    pair_v = ((fj.get("values") or {}).get("fpp_with_a_pair_of_stars") or {}).get("value")
    if pair_v is not None and _shared_fpp(pair_v, factor) >= 0.015:
        return True
    return False


def unpublished_method_star(star_dir, sigs):
    """Return planet names in one star folder whose validation rests on an unpublished extension."""
    star_dir = Path(star_dir)
    vpath = star_dir / "record/verdict.json"
    return [s["name"] for s in sigs if not s.get("status") and _signal_rests_on_unpublished(star_dir, s["number"], _checked_signal(vpath, s["number"]))]


def unpublished_method_planets(folder, rows):
    """Return planet names across `rows` whose validation rests on an unpublished extension."""
    folder = Path(folder)
    out = []
    for r in rows:
        if r.get("status") != "validated":
            continue
        if _signal_rests_on_unpublished(folder / r["folder"], r["planet"][-2:]):
            out.append(r["planet"])
    return out


SCOPE_WHY = "said that a first listing is the first in the lists I searched"
ROWS_WHY = "gave data.json back the pixel files that it had lost"
# What an 'amend' (doubts_only in the log: measurement, rules and verdict stay byte for byte) can say: the start of its reason, and its heading in CHANGELOG.md
AMENDED = (("added earlier doubt", "Notes on earlier doubts added"), (SCOPE_WHY, "First listings said to be the first in the lists I searched"), (ROWS_WHY, "Lost pixel files back in the lists of files"), ("corrected who first listed", "Credit for the first listing corrected"),
           ("says that one test", "Sentence about one test corrected"),
           ("added known planets", "Known planets of the star noted"),
           ("explained waves beside the dip", "Waves beside the dip explained"),
           ("corrected which telescope recorded the dips", "Telescope dip credit corrected"),
           ("noted uncounted listed companion", "Uncounted listed companions noted"),
           ("added Kepler instrumental noise rule", "Kepler instrumental noise rule added"),
           ("named refereed odds", "Refereed odds named and explained"),
           ("misread code", "A misread code in a paper corrected"))


def change_sets(log_rows):
    """The log cut at its batches, newest first: [{batch, day, doi, added, results (a verdict changed), more (another planet of a listed star), again (measured again, same verdict), withdrawn, notes, said, programs}]. Every star event of the log lands in exactly one list.
    A replacement counts as a note only where the log says that measurement and rules stayed byte for byte."""
    doi = {r["star"]: r["doi"] for r in log_rows if r.get("what") == "published" and r.get("doi")}
    fresh = lambda: dict(batch=None, day="", doi=None, planets=None, added=[], results=[], more=[], again=[], withdrawn=[], notes={}, said=[], programs=[])
    out, now, had = [], fresh(), {}
    for r in log_rows:
        what, star, day = r.get("what"), str(r.get("star", "")), str(r.get("at", ""))[:10]
        now["day"] = day
        if what == "batch":
            now.update(batch=r["batch"], planets=r.get("planets"), doi=doi.get(r["batch"]))
            out.append(now)
            now = fresh()
        elif what == "added":
            now["added"].append(star)
        elif what == "replaced" and r.get("doubts_only"):
            why = str(r.get("why", ""))
            heads = [next((h for start, h in AMENDED if part.startswith(start)), None) for part in why.split("; ")]
            for head in dict.fromkeys(filter(None, heads) if any(heads) else ["Text corrected"]):
                now["notes"].setdefault(head, []).append((day, star))
        elif what == "replaced":
            old, new_ = had.get(star, {}), r.get("planets") or {}
            moved = [f"{n} from {old[n].lower()} to {new_.get(n, 'not listed').lower()}" for n in old if new_.get(n) != old[n]]
            more = [f"{n} {v.lower()}" for n, v in new_.items() if n not in old]
            now["results" if moved or not old else "more" if more else "again"].append((day, star, str(r.get("why", "")), moved+more))
        elif what == "withdrawn":
            now["withdrawn"].append((day, star, str(r.get("why", ""))))
        elif what == "programs":
            now["programs"].append((day, str(r.get("version", ""))))
        elif what in ("sent", "answered", "remark"):
            now["said"].append((day, star, what, ", ".join(str(r[k]) for k in ("to", "by", "why", "address") if r.get(k))))
        if what in ("added", "replaced") and r.get("planets"):
            had[star] = dict(r["planets"])
    if any(now[k] for k in ("added", "results", "more", "again", "withdrawn", "notes", "said", "programs")):
        out.append(now)
    return out[::-1]


def changes_sentence(log_rows):
    """For the front page: how often a published result has changed so far."""
    sets = change_sets(log_rows)
    n_gone, n_new, n_again = (sum(len(c[k]) for c in sets) for k in ("withdrawn", "results", "again"))
    gone = "No planet has been withdrawn" if not n_gone else f"{n_gone} {'star has' if n_gone == 1 else 'stars have'} a withdrawn planet"
    redone = f"no {'other ' if n_gone else ''}verdict has changed after publication" if not n_new else f"verdicts of {n_new} {'star' if n_new == 1 else 'stars'} changed after publication"
    return f"{gone}, and {redone}."+(f" {n_again} {'star was' if n_again == 1 else 'stars were'} measured again and kept {'its' if n_again == 1 else 'their'} verdicts." if n_again else "")


def changelog(log_rows, address=None):
    """CHANGELOG.md, written from log.jsonl alone."""
    link = lambda star: f"[{star.split('_')[0].replace('TIC-', 'TIC ').replace('EPIC-', 'EPIC ')}](stars/{star}/README.md)"
    text = ["# Changes", "", "Newest first. Withdrawn planets and changed verdicts stand on top of each batch. Corrections of text and credit, which leave measurement and verdict as they were, are folded below them.", "",
            "For the exact change of one star, open its folder and click History."
            +(f" Each batch is also a [release]({address}/releases)." if address else "")
            +" The full record with checksums is [log.jsonl](log.jsonl).", ""]
    for c in change_sets(log_rows):
        if c["batch"]:
            text += [f"## Batch {int(c['batch'].split('-')[-1])} ({c['day']})", "",
                     f"[{c['planets']} planets](batches/{c['batch']}/README.md) around {len(c['added'])} stars added."+(f" DOI [{c['doi']}](https://doi.org/{c['doi']})." if c["doi"] else ""), ""]
        else:
            text += [f"## Since the last batch ({c['day']})", ""]
            if c["added"]:
                text += [f"New stars: {', '.join(map(link, c['added']))}.", ""]
        if c["withdrawn"]:
            import findings
            totals = dict.fromkeys(m[1] for _, _, why in c["withdrawn"] if (m := findings._SUMMARY.search(why)))
            text += ["**Withdrawn**", ""]
            for total in totals:
                text += [total, ""]
            text += [*(f"- {day}, {link(star)}: {findings.withdrawal_text(why)}"
                       for day, star, why in c["withdrawn"]), ""]
        for key, head in (("results", "Changed verdicts"), ("more", "More planets of listed stars"), ("again", "Measured again, same verdict")):
            if c[key]:
                text += [f"**{head}**", "", *(f"- {day}, {link(star)}: {'; '.join(x for x in ((why if key != 'more' else ''), *told) if x)}" for day, star, why, told in c[key]), ""]
        if c["said"]:
            text += ["**Letters and remarks**", "", *(f"- {day}, {star}: {what}, {said}" for day, star, what, said in c["said"]), ""]
        for head, items in c["notes"].items():
            stars = list(dict.fromkeys(star for _, star in items))
            if head == "Refereed odds named and explained":
                text += [
                    f"Earlier public pages and records for {len(stars)} {'star' if len(stars) == 1 else 'stars'} said no refereed paper gave odds, even though refereed tables held values past the limit. "
                    "The missed tables were Morton et al. (2016), Crossfield et al. (2016), Livingston et al. (2018a), Giacalone et al. (2021), and Valizadegan et al. (2023, 2025). "
                    "I updated each page and record with the paper, value, limit, and the true reason from the record, or stated where the difference remains open.",
                    "",
                ]
            text += [f"<details><summary>{head} ({len(stars)} {'star' if len(stars) == 1 else 'stars'})</summary>", "", ", ".join(map(link, stars)), "", "</details>", ""]
        if c["programs"]:
            text += ["Programs: "+", ".join(f"[{v}](programs/{v}/README.md)" for v in dict.fromkeys(v for _, v in c["programs"]))+".", ""]
    return "\n".join(text)


def clean_listed_by(who):
    """Strip parenthetical clutter and tidy 'NASA Exoplanet Archive, ps: Ref' for clean prose credit."""
    s = re.sub(r"\s*\([^)]*\)", "", str(who or "")).strip()
    s = re.sub(r",\s*ps:\s*(.+)$", r" (\1)", s)
    return s


def switched_off_point_star(sigs, judged, good):
    """Write 1-2 short plain sentences strictly from worked-out verdict.json switched_off entries for one star.
    Entries where changes is None or verdict is None were not worked out and produce nothing."""
    by_off = {}
    for s in sigs:
        n = s["number"]
        for sw in evidence_switches(judged.get(n)):
            by_off.setdefault(sw["off"], []).append((s["name"], sw))
    if not by_off:
        return ""
    sents = []
    past = not good
    pass_v = "passed" if past else "pass"
    if "the place of the lost light" in by_off:
        items = by_off["the place of the lost light"]
        fell = [(nm, sw) for nm, sw in items if sw.get("changes") is True]
        stayed = [(nm, sw) for nm, sw in items if sw.get("changes") is False]
        if fell and not stayed:
            nfpp_only = all(
                not any(f.startswith("the chance of") for f in (sw.get("falls") or []))
                and any(f.startswith("the part of") for f in (sw.get("falls") or []))
                for _, sw in fell
            )
            who_s = f"{fell[0][0]} would not pass validation" if len(fell) == 1 else ("neither signal would pass validation" if len(fell) == 2 and len(sigs) == 2 else f"none of the {len(fell)} signals would pass validation")
            if nfpp_only:
                nvals = _fmt_val_list([sw.get("nfpp") for _, sw in fell])
                to_s = f" to {nvals}" if nvals else ""
                sents.append(f"Without the pixel-image check, nearby stars raise the chance of a nearby false positive{to_s}, so {who_s}.")
            else:
                fvals = _fmt_val_list([sw.get("fpp") for _, sw in fell])
                to_s = f" to {fvals}" if fvals else ""
                sents.append(f"Without the pixel-image check, false-positive probabilities rise{to_s}, so {who_s}.")
        elif stayed and not fell:
            subj = stayed[0][0] if len(stayed) == 1 else ("both signals" if len(stayed) == 2 and len(sigs) == 2 else f"all {len(stayed)} signals")
            fvals = _fmt_val_list([sw.get("fpp") for _, sw in stayed])
            if past:
                if fvals:
                    sents.append(f"Without the pixel-image check, {subj} still had a false-positive probability of {fvals} and passed validation.")
                else:
                    sents.append(f"Without the pixel-image check, {subj} still passed validation.")
            else:
                have_v = "has" if len(stayed) == 1 else "have"
                pass_s = "passes" if len(stayed) == 1 else "pass"
                fpp_w = "a false-positive probability" if len(stayed) == 1 else "false-positive probabilities"
                if fvals:
                    sents.append(f"Without the pixel-image check, {subj} still {have_v} {fpp_w} of {fvals} and {pass_s} validation.")
                else:
                    sents.append(f"Without the pixel-image check, {subj} still {pass_s} validation.")
        elif fell and stayed:
            f_names = _join_names([nm for nm, _ in fell])
            s_names = _join_names([nm for nm, _ in stayed])
            fvals = _fmt_val_list([sw.get("fpp") for _, sw in fell])
            svals = _fmt_val_list([sw.get("fpp") for _, sw in stayed])
            fb = f" ({fvals})" if fvals else ""
            sb = f" ({svals})" if svals else ""
            sents.append(f"Without the pixel-image check, {f_names} would not pass validation{fb}, while {s_names} still {pass_v}{sb}.")
    if "the other planets of the star" in by_off:
        items = by_off["the other planets of the star"]
        fell = [(nm, sw) for nm, sw in items if sw.get("changes") is True]
        other_lbl = "the other planet around this star" if len(sigs) == 2 else "the other planets around this star"
        if fell:
            subj = _join_names([nm for nm, _ in fell])
            fvals = _fmt_val_list([sw.get("fpp") for _, sw in fell])
            fpp_w = "a false-positive probability" if len(fell) == 1 else "false-positive probabilities"
            if fvals:
                sents.append(f"Without {other_lbl}, {subj} would have {fpp_w} of {fvals} and would not pass validation.")
            else:
                sents.append(f"Without {other_lbl}, {subj} would not pass validation.")
    for key, items in by_off.items():
        if key in ("the place of the lost light", "the other planets of the star"):
            continue
        fell = [(nm, sw) for nm, sw in items if sw.get("changes") is True]
        if fell:
            subj = _join_names([nm for nm, _ in fell])
            fvals = _fmt_val_list([sw.get("fpp") for _, sw in fell])
            fb = f" ({fvals})" if fvals else ""
            sents.append(f"Without {key}, {subj} would not pass validation{fb}.")
    return " ".join(sents[:2])


def switched_off_sentence_zenodo(folder, good):
    """Short switched_off sentence for Zenodo description, strictly from verdict.json.
    Only states a batch pixel-check summary when worked out for EVERY planet in the batch."""
    sm = switched_off_summary(folder, good) if good else dict(by_off={})
    bits = []
    if (pix := sm["by_off"].get("the place of the lost light")) and pix["tested"] and len(pix["tested"]) == len(good):
        n_t, n_f = len(pix["tested"]), len(pix["fell"])
        bits.append(f"without pixel checks, {n_f} of {n_t} tested would not pass" if n_f else f"without pixel checks, all {n_t} still pass")
    if (oth := sm["by_off"].get("the other planets of the star")) and oth["fell"]:
        fnames = [x["planet"] for x in oth["fell"]]
        named = _join_names(fnames[:4]) if len(fnames) <= 4 else f"{', '.join(fnames[:3])} and {len(fnames)-3} more"
        bits.append(f"without sibling planets, {named} would not pass")
    if not bits:
        return ""
    joined = "; ".join(bits)
    return joined[0].upper() + joined[1:] + "."


def switched_off_bullets_pdf(folder, good, has_k2=False):
    """Exact plain-text pixel and sibling-planet ablation phrases for PDF Key evidence (without LaTeX escapes)."""
    sm = switched_off_summary(folder, good) if good else dict(by_off={})
    pix_sw = sm["by_off"].get("the place of the lost light")
    k2_bit = " and multi-aperture K2 light curves" if has_k2 else ""
    if pix_sw and pix_sw["tested"] and len(pix_sw["tested"]) == len(good):
        n_t, n_f = len(pix_sw["tested"]), len(pix_sw["fell"])
        if n_f == 0:
            pix_s = f"Telescope pixel images{k2_bit} show that each dip comes from its target star. Without this pixel check, all {n_t} tested {'signal still passes' if n_t == 1 else 'signals still pass'} validation."
        elif n_f == n_t:
            fvals = [x["fpp"] for x in pix_sw["fell"] if x["fpp"] is not None]
            span = f" (FPP {fmt_pct_words(min(fvals))} to {fmt_pct_words(max(fvals))})" if len(fvals) > 1 and fmt_pct_words(min(fvals)) != fmt_pct_words(max(fvals)) else (f" (FPP {fmt_pct_words(fvals[0])})" if fvals else "")
            pix_s = f"Telescope pixel images{k2_bit} show that each dip comes from its target star. Without this pixel check, none of the {n_t} tested {'signal' if n_t == 1 else 'signals'} would pass validation{span}."
        else:
            pix_s = f"Telescope pixel images{k2_bit} show that each dip comes from its target star. Without this pixel check, {n_f} of {n_t} tested signals would exceed the false-positive limit, while {n_t - n_f} would still pass."
    else:
        pix_s = f"Telescope pixel images{k2_bit} show that each dip comes from its target star."
    oth_sw = sm["by_off"].get("the other planets of the star")
    if oth_sw and oth_sw["fell"]:
        fell_names = [x["planet"] for x in oth_sw["fell"]]
        fvals = [x["fpp"] for x in oth_sw["fell"] if x["fpp"] is not None]
        span = f" ({fmt_pct_words(min(fvals))} to {fmt_pct_words(max(fvals))})" if len(fvals) > 1 and fmt_pct_words(min(fvals)) != fmt_pct_words(max(fvals)) else (f" ({fmt_pct_words(fvals[0])})" if fvals else "")
        named = _join_names(fell_names[:4]) if len(fell_names) <= 4 else f"{', '.join(fell_names[:3])} and {len(fell_names)-3} more"
        star_w = "its star" if len({r["folder"] for r in good if r["planet"] in fell_names}) == 1 else "their stars"
        oth_s = f"Without the other planets around {star_w}, {named} would exceed the 1.5 percent FPP limit{span}."
    else:
        oth_s = ""
    return pix_s, oth_s


def switched_off_sentence_batch(folder, rows):
    """One or two plain sentences summarizing what actually changed in verdict.json switched_off across `rows`.
    For sibling planets, names the exact planets that depend on them and says nothing about those that pass alone.
    Returns '' if no evidence piece was switched off in these records."""
    sm = switched_off_summary(folder, rows)
    parts = []
    pix = sm["by_off"].get("the place of the lost light")
    if pix and pix["tested"] and len(pix["tested"]) == len(rows):
        n_t, n_f = len(pix["tested"]), len(pix["fell"])
        if n_f == 0:
            parts.append(f"Without the pixel check, all {n_t} tested {'signal still passes' if n_t == 1 else 'signals still pass'} validation.")
        elif n_f == n_t:
            parts.append(f"Without the pixel check, none of the {n_t} tested {'signal' if n_t == 1 else 'signals'} would pass validation.")
        else:
            parts.append(f"Without the pixel check, {n_f} of {n_t} tested signals would not pass validation, while {n_t - n_f} would still pass.")
    oth = sm["by_off"].get("the other planets of the star")
    if oth and oth["fell"]:
        fell_names = [x["planet"] for x in oth["fell"]]
        fpps = [x["fpp"] for x in oth["fell"] if x["fpp"] is not None]
        span = ""
        if fpps:
            lo, hi = min(fpps), max(fpps)
            span = f" ({fmt_pct_words(lo)})" if len(fpps) == 1 or fmt_pct_words(lo) == fmt_pct_words(hi) else f" ({fmt_pct_words(lo)} to {fmt_pct_words(hi)})"
        named = _join_names(fell_names[:4]) if len(fell_names) <= 4 else f"{', '.join(fell_names[:3])} and {len(fell_names)-3} more"
        fell_stars = {r["folder"] for r in rows if r["planet"] in fell_names}
        star_w = "its star" if len(fell_stars) == 1 else "their stars"
        parts.append(f"Without the other planets around {star_w}, {named} would exceed the 1.5 percent FPP limit{span}.")
    for key, slot in sm["by_off"].items():
        if key in ("the place of the lost light", "the other planets of the star"):
            continue
        if slot["fell"]:
            n_f, n_t = len(slot["fell"]), len(slot["tested"])
            parts.append(f"Without {key}, {n_f} of {n_t} tested {'signal' if n_f == 1 else 'signals'} would not pass validation.")
    return " ".join(parts)


# ---- text stripping & readability checks
def _strip_frontmatter(text):
    if text.startswith("---\n"):
        parts = text.split("\n---\n", 1)
        if len(parts) == 2:
            return parts[1]
    return text


def _strip_latex_non_prose(text):
    """Strip LaTeX preamble, tables, figures, equations, and references, keeping prose paragraphs."""
    if r"\begin{document}" in text:
        text = text.split(r"\begin{document}", 1)[1]
    if r"\end{document}" in text:
        text = text.split(r"\end{document}", 1)[0]
    text = re.sub(r"\\section\{References\}.*", "", text, flags=re.S)
    text = re.sub(r"\\begin\{table\*?\}.*?\\end\{table\*?\}", "\n", text, flags=re.S)
    text = re.sub(r"\\begin\{figure\*?\}.*?\\end\{figure\*?\}", "\n", text, flags=re.S)
    text = re.sub(r"\\begin\{equation\*?\}.*?\\end\{equation\*?\}", " ", text, flags=re.S)
    text = re.sub(r"\\maketitle|\\thispagestyle\{[^}]*\}", "\n", text)
    text = re.sub(r"\\section\*?\{[^}]*\}", "\n", text)
    text = re.sub(r"\\paragraph\{([^}]*)\}", r"\n\1 ", text)
    text = re.sub(r"\\begin\{(?:enumerate|itemize)\}|\\end\{(?:enumerate|itemize)\}", "\n", text)
    text = re.sub(r"\\item\b", "\n", text)
    text = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\(?:url|path)\{[^}]*\}", "link", text)
    text = re.sub(r"\\(?:textbf|textit|emph|texttt)\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\(?:noindent|smallskip|medskip|bigskip|par)\b", " ", text)
    text = re.sub(r"\\cite[pt]?(?:\[[^\]]*\])*\{[^}]*\}", "", text)
    text = re.sub(r"~?\[\d+(?:,\s*\d+)*\]", "", text)
    text = re.sub(r"\$[^$]*\$", "val", text)
    text = re.sub(r"\\%", "%", text)
    text = re.sub(r"\\&", "&", text)
    text = re.sub(r"\\_", "_", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^}]*\})?", " ", text)
    text = re.sub(r"[{}]", "", text)
    return text


def _prose_blocks(text, is_latex=False, is_html=False):
    """Extract clean prose paragraphs (excluding YAML frontmatter, code blocks, tables, headings, images)."""
    text = _strip_frontmatter(text)
    if is_latex:
        text = _strip_latex_non_prose(text)
    if is_html:
        text = re.sub(r"</p>\s*<p>", "\n\n", text)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
    text = re.sub(r"```.*?```", "\n", text, flags=re.S)
    blocks = []
    cur = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            if cur:
                blocks.append(" ".join(cur))
                cur = []
            continue
        if line.startswith(("#", "|", "![", "---", "***", "___")):
            if cur:
                blocks.append(" ".join(cur))
                cur = []
            continue
        if line.startswith(">"):
            line = line.lstrip("> ").strip()
            if cur:
                blocks.append(" ".join(cur))
                cur = []
            if line:
                blocks.append(line)
            continue
        if re.match(r"^(?:[-*+]|\d+\.)\s+", line):
            if cur:
                blocks.append(" ".join(cur))
                cur = []
            line = re.sub(r"^(?:[-*+]|\d+\.)\s+", "", line)
            blocks.append(line)
            continue
        cur.append(line)
    if cur:
        blocks.append(" ".join(cur))
    cleaned = []
    for b in blocks:
        b = re.sub(r"`[^`]+`", "code", b)
        b = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b)
        b = re.sub(r"https?://\S+?(?=[.,;!?]*(?:\s|$))", "link", b)
        b = re.sub(r"\*\*([^*]+)\*\*", r"\1", b)
        b = re.sub(r"\*([^*]+)\*", r"\1", b)
        b = " ".join(b.split())
        if b:
            cleaned.append(b)
    return cleaned


_PROTECT_DOTS = (
    (re.compile(r"\bet al\."), "et al<DOT>"),
    (re.compile(r"\b(e\.g|i\.e|vs|Dr|Mr|Mrs|Ms|Fig|Tab|Sec|Eq|No)\."), r"\1<DOT>"),
    (re.compile(r"(\d)\.(\d)"), r"\1<DOT>\2"),
    (re.compile(r"\b([A-Za-z0-9_-]+)\.(org|com|net|edu|md|csv|json|jsonl|py|pdf|tex|zip|svg|png|txt|cff|html)\b", re.I), r"\1<DOT>\2"),
    (re.compile(r"\b(v?\d+)\.(\d+)\.(\d+)\b"), r"\1<DOT>\2<DOT>\3"),
    (re.compile(r"\b(TOI|KOI|TIC|KIC|EPIC)([- ]?\d+)\.(\d\d)\b"), r"\1\2<DOT>\3"),
)


def sentences(text, is_latex=False, is_html=False):
    """Split prose into individual sentences."""
    out = []
    for block in _prose_blocks(text, is_latex=is_latex, is_html=is_html):
        s = block
        for rx, rep in _PROTECT_DOTS:
            s = rx.sub(rep, s)
            s = rx.sub(rep, s)
        for part in re.split(r"(?<=[.!?])\s+", s):
            p = part.replace("<DOT>", ".").strip()
            if p and re.search(r"[A-Za-z]", p):
                out.append(p)
    return out


def word_count(text, is_latex=False, is_html=False):
    """Count readable words in a page (tables included for Markdown/HTML; YAML frontmatter excluded)."""
    body = _strip_frontmatter(text)
    if is_latex:
        body = _strip_latex_non_prose(body)
    if is_html:
        body = html.unescape(re.sub(r"<[^>]+>", " ", body))
    lines = []
    for ln in body.splitlines():
        if re.fullmatch(r"\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*", ln):
            continue
        lines.append(ln.replace("|", " "))
    flat = " ".join(lines)
    flat = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", flat)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.:/+\-%]*", flat))


def prose_word_count(text, is_latex=False, is_html=False):
    """Count words in prose blocks only (excluding Markdown tables and headings)."""
    return sum(len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.:/+\-%]*", s)) for s in sentences(text, is_latex=is_latex, is_html=is_html))


def non_table_word_count(text):
    """Count all whitespace-separated words outside YAML frontmatter and Markdown table rows."""
    body = _strip_frontmatter(text)
    lines = [ln for ln in body.splitlines() if not ln.lstrip().startswith("|")]
    return len(" ".join(lines).split())


def sentence_words(sentence):
    s = sentence.replace("’", "'").replace("‘", "'")
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.:/+\-%]*", s))


def long_sentences(text, limit=SENTENCE_WORDS, is_latex=False, is_html=False):
    """Return [(word_count, sentence)] for every sentence above limit words."""
    bad = []
    for s in sentences(text, is_latex=is_latex, is_html=is_html):
        n = sentence_words(s)
        # The fixed, separately checked Gaia qualification must stay in one sentence.
        if n > limit:
            qualification = GIANT_QUALIFICATION.split(". ", 1)[1]
            if not any(s.replace(" σ", "σ") == qualification.format(relation=r)
                       for r in ("and below", "at", "though above")):
                bad.append((n, s))
    return bad


_DOUBLED_PHRASE_RE = re.compile(
    r"\b([A-Za-z0-9](?:[A-Za-z0-9.\-]*[A-Za-z0-9])?(?:\s+[A-Za-z0-9](?:[A-Za-z0-9.\-]*[A-Za-z0-9])?){1,6})"
    r"(?:\s*,\s*|\s+(?:and|or)\s+|\s+)\1\b",
    re.I,
)
_UNITS = (
    r"(?:percent|per\s+cent|%|Earth\s+radii|solar\s+radii|solar\s+masses|Jupiter\s+masses|"
    r"days?|hours?|minutes?|seconds?|parsecs?|light\s+years?|arcsec(?:onds?)?|ppm|sigma|K|AU|R_E)"
)
_NUM_UNIT_PHRASE_RE = re.compile(
    r"(?i)^(?:(?:below|under|over|above|about|nearly|less\s+than|more\s+than|at\s+most|at\s+least|up\s+to)\s+)?"
    r"\d+(?:,\d{3})*(?:\.\d+)?(?:\s*[±+\-]\s*\d+(?:\.\d+)?)?\s+"
    + _UNITS + "$"
)
_DOUBLED_WORD_RE = re.compile(r"\b([A-Za-z]{2,})\s+\1\b", re.I)


# A planet or its star: TIC 1234.01, TOI-12, Kepler-7 b, HAT-P-7 b
_PLANET_OR_STAR = r"(?:(?:TIC|EPIC|KIC|HD|HIP|GJ)[ ~]?\d+|[A-Z][A-Za-z0-9]*(?:-[A-Z])?-\d+)(?:\.\d+)?(?:[ ~][b-h]\b)?"
_PLANET_OR_STAR_RE = re.compile(rf"\b{_PLANET_OR_STAR}")
_NUMBER_RE = re.compile(r"(?<![\w.])[+\-±<>]?\s?\d[\d,]*(?:\.\d+)*(?:e[+\-]?\d+)?")
_NUMBER_UNIT_RE = re.compile(rf"(?i)NUMBER(?:\s*(?:±|to)?\s*NUMBER)*\s*{_UNITS}(?!\w)")
# The list of credits under the table names who reported each signal: one line per planet is its form.
_CREDIT_LINE_RE = re.compile(rf"(?m)^(?:\{{\\footnotesize\\raggedright )?{_PLANET_OR_STAR} was (?:also reported|reported earlier) by .*$")
MOST_PLANETS_PER_PATTERN = 2


def repeated_sentences(text, is_latex=False, is_html=False):
    """Return [(count, pattern, first sentence)] for prose that is said anew for more than two planets.
    Pattern: the sentence without its planet and star names, numbers and units. Such facts belong in a table, with the explanation once."""
    text = _CREDIT_LINE_RE.sub("", re.sub(r"\\mbox\{([^{}]*)\}", r"\1", text))
    seen = {}
    for s in sentences(text, is_latex=is_latex, is_html=is_html):
        p = _NUMBER_RE.sub(" NUMBER", _PLANET_OR_STAR_RE.sub("NAME", s))
        p = " ".join(_NUMBER_UNIT_RE.sub("NUMBER UNIT", p).split())
        if re.search(r"[a-z]{2}", p):    # a bare name is no sentence
            seen.setdefault(p, []).append(s)
    return [(len(all_s), p, all_s[0]) for p, all_s in seen.items() if len(all_s) > MOST_PLANETS_PER_PATTERN]


def doubled_phrases(text, is_latex=False, is_html=False):
    """Return [(phrase, sentence)] for doubled multi-word phrases (allowing hyphens) or immediate repeated words inside a sentence.
    Repeated numeric quantities for multiple planets (e.g. '2.00 Earth radii and 2.00 Earth radii') are not flagged."""
    bad = []
    for s in sentences(text, is_latex=is_latex, is_html=is_html):
        clean_s = re.sub(r"https?://\S+", " ", s)
        found = None
        for hit in _DOUBLED_PHRASE_RE.finditer(clean_s):
            ph = hit.group(1)
            if _NUM_UNIT_PHRASE_RE.match(ph):
                continue
            found = ph
            break
        if found is not None:
            bad.append((found, s))
            continue
        w = _DOUBLED_WORD_RE.search(clean_s)
        if w and w.group(1).lower() not in ("that", "had"):
            bad.append((w.group(1), s))
    return bad


def parse_bib_aux(aux_path):
    """Read citation numbers/authors and table/figure labels from a LaTeX .aux file.
    Returns (bib_map, label_map)."""
    bib_map, label_map = {}, {}
    p = Path(aux_path)
    if not p.is_file():
        return bib_map, label_map
    txt = p.read_text(errors="replace")
    # natbib form: \bibcite{Key}{{12}{2021}{{Author et al.}}{{Author et al.}}}
    for m in re.finditer(r"\\bibcite\{([^}]+)\}\{\{(\d+)\}\{([^}]*)\}\{\{([^}]*)\}\}", txt):
        bib_map[m.group(1).strip()] = dict(num=int(m.group(2)), year=m.group(3), author=m.group(4))
    # simple form: \bibcite{Key}{12}
    for m in re.finditer(r"\\bibcite\{([^}]+)\}\{(\d+)\}", txt):
        if m.group(1).strip() not in bib_map:
            bib_map[m.group(1).strip()] = dict(num=int(m.group(2)), year="", author="")
    # \newlabel{tab:results}{{1}{2}...}
    for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]+)\}", txt):
        label_map[m.group(1).strip()] = m.group(2).strip()
    return bib_map, label_map


def _compress_cite_nums(nums):
    """Format sorted unique citation integers like natbib [numbers,sort&compress]: [1, 2], [12-14]."""
    xs = sorted(set(nums))
    if not xs:
        return ""
    out, i = [], 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
            j += 1
        if j - i >= 2:
            out.append(f"{xs[i]}-{xs[j]}")
        elif j == i + 1:
            out.extend((str(xs[i]), str(xs[j])))
        else:
            out.append(str(xs[i]))
        i = j + 1
    return "[" + ", ".join(out) + "]"


def expand_latex_citations(text, bib_map=None):
    """Replace \\citep / \\citet / \\cite macros with the exact text rendered by natbib [numbers,sort&compress]."""
    if bib_map is None:
        bib_map = {}
        next_n = 1
        for m in re.finditer(r"\\cite[pt]?(?:\[[^\]]*\])*\{([^}]*)\}", text):
            for k in (x.strip() for x in m.group(1).split(",") if x.strip()):
                if k not in bib_map:
                    bib_map[k] = dict(num=next_n, year="", author="")
                    next_n += 1

    def _rep(m):
        cmd, keys_s = m.group(1), m.group(2)
        keys = [k.strip() for k in keys_s.split(",") if k.strip()]
        nums = [bib_map[k]["num"] for k in keys if k in bib_map]
        if not nums:
            return ""
        bracket = _compress_cite_nums(nums)
        if cmd == "citet" and len(keys) == 1 and bib_map.get(keys[0], {}).get("author"):
            return f"{bib_map[keys[0]]['author']} {bracket}"
        return bracket

    return re.sub(r"\\(cite[pt]?)(?:\[[^\]]*\])*\{([^}]*)\}", _rep, text)


def _extract_balanced(text, brace_pos):
    """Given the index of '{', return (inner_content, index_after_matching_close) handling nested braces."""
    if brace_pos >= len(text) or text[brace_pos] != "{":
        return None, brace_pos
    depth = 0
    i = brace_pos
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[brace_pos + 1 : i], i + 1
        i += 1
    return None, brace_pos


def _unwrap_macro(text, names, *, prefix=""):
    """Unwrap \\macro{CONTENT} (with arbitrary nested braces) for every macro in `names`."""
    pat = re.compile(r"\\(?:" + "|".join(re.escape(n) for n in names) + r")(?:\[[^\]]*\])?\{")
    for _ in range(8):
        out = []
        pos = 0
        changed = False
        for m in pat.finditer(text):
            if m.start() < pos:
                continue
            inner, end = _extract_balanced(text, m.end() - 1)
            if inner is None:
                continue
            out.append(text[pos : m.start()])
            out.append(prefix + inner)
            pos = end
            changed = True
        if not changed:
            break
        out.append(text[pos:])
        text = "".join(out)
    return text


def _extract_macro_blocks(text, name):
    """Remove every \\name{CONTENT} (with balanced braces) from `text`, returning (stripped_text, [CONTENT, ...])."""
    pat = re.compile(r"\\" + re.escape(name) + r"(?:\[[^\]]*\])?\{")
    out, blocks, pos = [], [], 0
    for m in pat.finditer(text):
        if m.start() < pos:
            continue
        inner, end = _extract_balanced(text, m.end() - 1)
        if inner is None:
            continue
        out.append(text[pos : m.start()])
        blocks.append(inner)
        pos = end
    out.append(text[pos:])
    return "".join(out), blocks


def latex_to_rendered_prose(text, bib_map=None, label_map=None):
    """Convert one LaTeX prose paragraph into the plain text as the PDF renders it (with citations written out,
    preserving \\ensuremath{...} values and \\footnote{...} text)."""
    s = expand_latex_citations(text, bib_map=bib_map)
    lmap = label_map or {}
    s = re.sub(r"\\ref\{([^}]+)\}", lambda m: lmap.get(m.group(1).strip(), "1"), s)
    s = re.sub(r"\\href\{[^}]*\}\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\(?:url|path)\{([^{}]*)\}", r"\1", s)
    # Unwrap formatting/math wrappers with arbitrary nested braces (preserving \ensuremath{...} values!)
    s = _unwrap_macro(s, ("ensuremath", "textbf", "textit", "emph", "texttt", "textrm", "mathrm"))
    s = _unwrap_macro(s, ("footnote",), prefix=" ")
    # Render common math expressions as plain text matching pdftotext
    s = re.sub(r"\^\{\+([^{}]*)\}_\{-([^{}]*)\}", r" +\1 -\2", s)
    s = re.sub(r"\\times\s*10\^\{(-?[0-9]+)\}", r" x 10^\1", s)
    for pat, rep in (
        (r"\\pm\b", " ± "),
        (r"\\sigma\b", " σ "),
        (r"\\ge\b", " >= "),
        (r"\\le\b", " <= "),
        (r"R_\{?\\oplus\}?", "R"),
        (r"M_\{?\\oplus\}?", "M"),
        (r"R_\{?\\odot\}?", "R"),
        (r"M_\{?\\odot\}?", "M"),
        (r"\^\{-1\}", " -1"),
        (r"\\allowbreak\{\}|\\allowbreak\b", ""),
        (r"\\textperiodcentered\b", "·"),
        (r"\\textbackslash\{\}", r"\\"),
        (r"\\textasciitilde\{\}", "~"),
        (r"\\textasciicircum\{\}", "^"),
        (r"\\%", "%"),
        (r"\\&", "&"),
        (r"\\_", "_"),
        (r"\\#", "#"),
        (r"\\\$", "$"),
        (r"\\,|\\;|\\!", " "),
        (r"~", " "),
        (r"``|''", '"'),
        (r"---|--", "-"),
    ):
        s = re.sub(pat, rep, s)
    s = re.sub(r"\\(?:noindent|nopagebreak|par|smallskip|medskip|bigskip|centering)\b", " ", s)
    s = re.sub(r"\\needspace\{[^}]*\}", " ", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^}]*\})?", " ", s)
    s = re.sub(r"[${}]", "", s)
    s = re.sub(r"\s+([.,;:!?)\]])", r"\1", s)
    return " ".join(s.split())


_PROSE_LABEL_ONLY_RE = re.compile(
    r"^(?:Key evidence|Checked|Checked by programs and AI models|Not established|Use of AI)[:.]?$",
    re.I,
)


def extract_tex_paragraphs(tex_text, bib_map=None, label_map=None):
    """Extract the exact body prose paragraphs going INTO LaTeX typesetting (excluding title block,
    table cells, figure graphics, and References, while keeping table/figure captions and footnotes as prose),
    with citations written out as the PDF renders them."""
    body = tex_text
    if r"\begin{document}" in body:
        body = body.split(r"\begin{document}", 1)[1]
    for end_tok in (r"\section{References}", r"\bibliographystyle{", r"\end{document}"):
        if end_tok in body:
            body = body.split(end_tok, 1)[0]
    # Strip LaTeX comments (not escaped \%)
    body = re.sub(r"(?m)(?<!\\)%.*$", "", body)
    # Build citation map in order of first appearance if not supplied from .aux (before stripping environments)
    if bib_map is None:
        bib_map = {}
        next_n = 1
        for m in re.finditer(r"\\cite[pt]?(?:\[[^\]]*\])*\{([^}]*)\}", tex_text):
            for k in (x.strip() for x in m.group(1).split(",") if x.strip()):
                if k not in bib_map:
                    bib_map[k] = dict(num=next_n, year="", author="")
                    next_n += 1
    # Auto-derive table/figure label numbers in order of appearance if label_map was not supplied from .aux
    if label_map is None:
        label_map = {}
        for env in ("table", "figure"):
            idx_e = 0
            for blk in re.findall(rf"\\begin\{{{env}\*?\}}(.*?)\\end\{{{env}\*?\}}", body, flags=re.S):
                if r"\caption{" in blk:
                    idx_e += 1
                    for lm in re.finditer(r"\\label\{([^}]+)\}", blk):
                        label_map[lm.group(1).strip()] = str(idx_e)
    # Replace table/figure environments with ONLY their \caption{...} prose (table cells are NEVER judged as sentences)
    def _only_captions(m):
        _, caps = _extract_macro_blocks(m.group(0), "caption")
        return "\n\n" + "\n\n".join(caps) + "\n\n" if caps else "\n\n"
    body = re.sub(r"\\begin\{table\*?\}.*?\\end\{table\*?\}", _only_captions, body, flags=re.S)
    body = re.sub(r"\\begin\{figure\*?\}.*?\\end\{figure\*?\}", _only_captions, body, flags=re.S)
    body = re.sub(r"\\begin\{center\}.*?\\end\{center\}", "\n\n", body, flags=re.S)
    body = re.sub(r"\\begin\{equation\*?\}.*?\\end\{equation\*?\}", "\n\n", body, flags=re.S)
    body = re.sub(r"\\maketitle|\\thispagestyle\{[^}]*\}|\\label\{[^}]*\}|\\needspace\{[^}]*\}|\\nopagebreak\b", "\n\n", body)
    body = re.sub(r"\\section\*?\{[^}]*\}", "\n\n", body)
    body = re.sub(r"\\paragraph\{([^}]*)\}", r"\n\n\1 ", body)
    body = re.sub(r"\\begin\{(?:itemize|enumerate)\}|\\end\{(?:itemize|enumerate)\}", "\n\n", body)
    body = re.sub(r"\\item(?:\[[^\]]*\])?", "\n\n", body)
    paras = []
    for raw_chunk in re.split(r"\n\s*\n+", body):
        chunk = raw_chunk.strip()
        if not chunk:
            continue
        host, footnotes = _extract_macro_blocks(chunk, "footnote")
        rendered = latex_to_rendered_prose(host, bib_map=bib_map, label_map=label_map)
        if rendered and not _PROSE_LABEL_ONLY_RE.match(rendered):
            paras.append(rendered)
        for fn in footnotes:
            r_fn = latex_to_rendered_prose(fn, bib_map=bib_map, label_map=label_map)
            if r_fn and not _PROSE_LABEL_ONLY_RE.match(r_fn):
                paras.append(r_fn)
    return paras


def _order_tokens(text, *, drop_urls=False):
    """Normalize text into lowercase alphanumeric word tokens for ordered PDF presence matching,
    ignoring line breaks, ligatures, and end-of-line or word-internal hyphens."""
    t = str(text)
    for a, b in (("ﬁ", "fi"), ("ﬂ", "fl"), ("ﬀ", "ff"), ("ﬃ", "ffi"), ("ﬄ", "ffl"), ("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("−", " "), ("–", "-"), ("—", "-")):
        t = t.replace(a, b)
    if drop_urls:
        t = re.sub(r"https?://\S+", " ", t)
        t = re.sub(r"\b(?:[A-Za-z0-9_.\-]+/)+[A-Za-z0-9_.\-]+\b", " ", t)
    # Rejoin words broken across PDF line ends with a hyphen (matching pdftotext joining TOI-\n6558 -> TOI6558 too)
    t = re.sub(r"([A-Za-z0-9])-\s*\n\s*([A-Za-z0-9])", r"\1\2", t)
    # Collapse word-internal hyphens on BOTH sides so line-broken IDs/compounds always match identically
    t = re.sub(r"(?<=[A-Za-z0-9])-(?=[A-Za-z0-9])", "", t)
    return re.findall(r"[a-z0-9]+", t.lower())


def check_paragraphs_in_pdf(paragraphs, pdf_path, limit=SENTENCE_WORDS):
    """Judge sentences where they are made (every input paragraph with rendered citations),
    then verify on the finished PDF that every paragraph's words appear in order (ignoring line breaks
    and hyphens at line ends). Tables are never checked as sentences."""
    errs = []
    for para in paragraphs:
        for n, s in long_sentences(para, limit):
            style_note(f"sentence of {n} words (limit {limit}): {s[:100]}")
        for ph, s in doubled_phrases(para):
            errs.append(f"doubled phrase {ph!r}: {s[:100]}")
    pdf_path = Path(pdf_path)
    if pdf_path.is_file() and shutil.which("pdftotext"):
        raw = subprocess.run(["pdftotext", str(pdf_path), "-"], capture_output=True, text=True, check=True).stdout
        # Strip footers and standalone page numbers before checking paragraph word order
        kept_lines = []
        for page in raw.split("\f"):
            for ln in page.splitlines():
                s = ln.strip()
                if ASKULLY_FOOTER_TEXT in s and "askully.org" in s:
                    continue
                if re.fullmatch(r"\d{1,2}", s):
                    continue
                kept_lines.append(ln)
        pdf_tokens = _order_tokens("\n".join(kept_lines))
        pos = 0
        for para in paragraphs:
            # pdftotext can hoist math superscripts (+a) above the baseline line; check base values & prose in order,
            # and verify any asymmetric +a -b error numbers are present in the PDF.
            err_nums = [m.group(1) for m in re.finditer(r"(?:^|\s)[+\-](\d+(?:\.\d+)?)(?=\s|$)", para)]
            para_order = re.sub(r"(?:^|\s)\+\d+(?:\.\d+)?\s+-\d+(?:\.\d+)?(?=\s|$)", " ", para)
            ptoks = _order_tokens(para_order, drop_urls=True)
            if not ptoks:
                continue
            pdf_tok_set = set(pdf_tokens)
            for en in err_nums:
                for sub_t in re.findall(r"[a-z0-9]+", en.lower()):
                    if sub_t not in pdf_tok_set:
                        errs.append(f"PDF missing error value {en!r} from paragraph: {para[:90]}")
                        break
            cur = pos
            missing_tok = None
            for w in ptoks:
                try:
                    cur = pdf_tokens.index(w, cur) + 1
                except ValueError:
                    missing_tok = w
                    break
            if missing_tok is not None:
                # Retry from start in case LaTeX moved a paragraph block relative to floats; still must appear in order!
                cur2 = 0
                ok2 = True
                for w in ptoks:
                    try:
                        cur2 = pdf_tokens.index(w, cur2) + 1
                    except ValueError:
                        ok2 = False
                        break
                if ok2:
                    pos = cur2
                else:
                    errs.append(f"PDF missing input paragraph (stopped at {missing_tok!r}): {para[:90]}")
            else:
                pos = cur
    return errs


def max_sentence_words(text, is_latex=False, is_html=False):
    sents = sentences(text, is_latex=is_latex, is_html=is_html)
    return max((sentence_words(s) for s in sents), default=0)


def _explained_before(clean_text, abbr, pos):
    """True if abbr is defined at or before character offset pos in clean_text."""
    end = clean_text.find(".", pos)
    window = clean_text[: len(clean_text) if end < 0 else end + 1]
    esc = re.escape(abbr)
    if re.search(rf"\b[A-Za-z][A-Za-z0-9-]+\s+[A-Za-z][A-Za-z0-9-]+\s*\({esc}\)", window):
        return True
    if re.search(rf"\b[A-Za-z0-9-]+\s+[A-Za-z0-9-]+\s*\([^)]*\b{esc}\b[^)]*\)", window):
        return True
    if re.search(rf"\b{esc}\s*\([^)]*[A-Za-z]+\s+[A-Za-z]+[^)]*\)", window):
        return True
    if re.search(rf"\b{esc},\s+(?:a|an|the)\s+[A-Za-z]+", window):
        return True
    return False


def unexplained_abbreviations(text, is_latex=False, is_html=False):
    """Return list of abbreviations used in prose without being explained at first use."""
    if not is_latex and not is_html:
        text = without_their_words(text)    # an abbreviation in a quotation is theirs, its link leads to the explanation
        text = TITLE_RE.sub("their work", text)
    sents = [s for s in sentences(text, is_latex=is_latex, is_html=is_html) if "did not answer" not in s and not re.match(r"^(?:Star identifiers|Alternate spellings):", s.strip())]
    clean = "\n".join(sents)
    clean = GAIA_ID_RE.sub("Gaia star", clean)
    clean = STAR_ID_PREFIX_RE.sub("star-id", clean)
    seen = set()
    bad = []
    rx = re.compile(r"\b([A-Z][A-Z0-9]{1,}|ppm|AU|pc|Teff|logg|ExoFOP|TRICERATOPS|RAVEN|Simbad)\b")
    for m in rx.finditer(clean):
        tok = m.group(1)
        up = tok.upper()
        if up in UNIVERSAL_ABBR or up in seen:
            continue
        if tok.isdigit() or re.fullmatch(r"\d+[A-Z]?", tok):
            continue
        if not (up in DOMAIN_JARGON_TOKENS or (tok.isupper() and len(tok) >= 2 and re.search(r"[A-Z]{2}", tok))):
            continue
        seen.add(up)
        if not _explained_before(clean, tok, m.start()):
            bad.append(tok)
    return bad


def without_their_words(text):
    """Leave out what a source says itself: its linked title, and on that same line the words in “ ”; and why a search put a signal aside."""
    text = re.sub(re.escape(first_evidence.PUT_ASIDE)+r"“[^”]*”", first_evidence.PUT_ASIDE+"their words", text)
    return "\n".join(re.sub(r"“[^”]*”", "their words", TITLE_RE.sub("their work", line)) if TITLE_RE.search(line) else line
                     for line in text.splitlines())


def theirs(words):
    """Words of a source that I would not use myself: a page shows them as a quotation."""
    return bool(FIRST_PERSON_PLURAL_RE.search(words) or CONFIRMED_RE.search(words) and not CONFIRMED_OK_CONTEXT.search(words))


def forbidden_words(text, kind="page", is_latex=False, is_html=False):
    """Return list of disallowed hype/workshop/stiff/overclaim/version/endorsement violations."""
    blocks = _prose_blocks(text, is_latex=is_latex, is_html=is_html)
    clean = "\n".join(blocks)
    out = []
    for m in sorted({x[0].lower() for x in HYPE_WORKSHOP_RE.finditer(clean)}):
        out.append(f"disallowed hype or workshop word: {m}")
    for m in sorted({x[0].lower() for x in STIFF_PHRASES_RE.finditer(clean)}):
        out.append(f"stiff or unsourced phrase (use everyday words): {m}")
    for m in sorted({x[0] for x in MODEL_VERSION_RE.finditer(clean)}):
        out.append(f"model version number not allowed: {m}")
    if ASKULLY_ENDORSE_RE.search(clean):
        out.append("text sounds as if Askully checked or approved the work")
    if PEER_REVIEW_RE.search(clean):
        out.append('do not write "peer reviewed"; write "reviewed by independent AI agents" or "not reviewed by scientists for a journal"')
    if PROVEN_PLANET_RE.search(clean):
        out.append('do not say a planet is "proven"; it is validated by statistics')
    if kind in ("askully_pdf", "askully_abstract", "short_pdf") and OBS_REQUEST_RE.search(clean):
        out.append("Askully paper or abstract must not request follow-up observations")
    if kind in ("skydex", "zenodo", "star", "front", "batch_readme", "askully_pdf", "askully_abstract", "changelog"):
        if FIRST_PERSON_PLURAL_RE.search("\n".join(_prose_blocks(without_their_words(text), is_latex=is_latex, is_html=is_html))):
            out.append('uses first-person plural ("we"/"our"); write first-person singular ("I") for the author')
    for s in sentences(without_their_words(text), is_latex=is_latex, is_html=is_html):
        if CONFIRMED_RE.search(s) and not CONFIRMED_OK_CONTEXT.search(s):
            out.append(f'uses "confirmed" for a statistical validation: {s[:90]}')
    return out


def _decompress_pdf_blob(blob):
    """Safely decompress a PDF Flate stream even when zlib bytes end with 0x0D/0x0A before EOL."""
    for cand in (blob, blob[:-1] if blob.endswith((b"\n", b"\r")) else b"", blob[:-2] if blob.endswith(b"\r\n") else b""):
        if not cand:
            continue
        try:
            return zlib.decompress(cand)
        except Exception:
            pass
    try:
        dec = zlib.decompressobj()
        out = dec.decompress(blob) + dec.flush()
        if out and dec.eof:
            return out
    except Exception:
        pass
    return None


def _pdf_streams_joined(pdf_path):
    """Extract and decompress all PDF streams (including PDF 1.5 /ObjStm) reliably.
    Honors exact integer /Length N so binary bytes (including 0x0D/0x0A at the end of a zlib
    Adler-32 checksum) are never truncated by regex EOL matching."""
    raw = Path(pdf_path).read_bytes()
    chunks = [raw]
    covered = set()
    # 1. Exact /Length N slicing (ignore indirect references like /Length 12 0 R)
    for m in re.finditer(rb"<<((?:(?!<<|>>).)*?)/Length\s+(\d+)\b(?!\s+\d+\s+R\b)((?:(?!<<|>>).)*?)>>\s*stream(?:\r\n|\n)", raw, re.S):
        length = int(m.group(2))
        start = m.end()
        if start + length <= len(raw):
            covered.add(start)
            dec = _decompress_pdf_blob(raw[start : start + length])
            if dec is not None:
                chunks.append(dec)
    # 2. Fallback for indirect /Length (e.g. /Length 12 0 R): do NOT steal \r?\n? in regex
    for m in re.finditer(rb"stream(?:\r\n|\n)", raw):
        start = m.end()
        if start in covered:
            continue
        end = raw.find(b"endstream", start)
        if end < 0:
            continue
        dec = _decompress_pdf_blob(raw[start:end])
        if dec is not None:
            chunks.append(dec)
    return b"\n".join(chunks)


def check_pdf_askully(tex_text, pdf_path, askully_footer=True, paragraphs=None):
    """Verify Askully v3 LaTeX/PDF rules: A4, 11pt, 2.5cm margins, pages <= 6, exact sections,
    paragraph separation in Summary, references cited, logo + link + footer + page number on every page,
    and input-paragraph sentence/doubled-phrase checks + ordered presence in the finished PDF."""
    out = []
    pdf_path = Path(pdf_path)
    need(pdf_path.is_file(), f"PDF missing: {pdf_path}")
    info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True, check=True).stdout
    m_pages = re.search(r"Pages:\s+(\d+)", info)
    pages = int(m_pages[1]) if m_pages else 0
    if pages > BATCH_PAGES:
        out.append(f"PDF has {pages} pages (at most {BATCH_PAGES}, aim at {ASKULLY_PAGES})")
    # A4 paper check (595.28 x 841.89 pts)
    m_size = re.search(r"Page size:\s+([\d.]+)\s*x\s*([\d.]+)\s*pts", info)
    if m_size:
        pw, ph = float(m_size[1]), float(m_size[2])
        if abs(pw - 595.28) > 3 or abs(ph - 841.89) > 3:
            out.append(f"PDF page size {pw:.1f}x{ph:.1f} pts is not A4")
    if "11pt,a4paper" not in tex_text:
        out.append("PDF LaTeX source must keep 11pt,a4paper")
    if "margin=2.5cm" not in tex_text:
        out.append("PDF LaTeX source must keep margin=2.5cm")
    # Exact 7 sections in order
    want_sections = ["Summary", "Data", "Method", "Results", "What was checked", "Reproducing it", "References"]
    got_sections = re.findall(r"\\section\{([^}]+)\}", tex_text)
    if got_sections != want_sections:
        out.append(f"PDF sections {got_sections} do not match Askully v3 order {want_sections}")
    for label in (r"\textbf{Context:}", r"\textbf{Question:}", r"\textbf{Finding:}"):
        if label not in tex_text:
            out.append(f"PDF Summary missing {label}")
    # Each of Question, Finding (and Key evidence, if present) begins its own paragraph (blank line before it)
    for label in (r"\textbf{Question:}", r"\textbf{Finding:}", r"\textbf{Key evidence:}"):
        if label in tex_text and not re.search(r"\n\s*\n\s*(?:\\noindent)?" + re.escape(label), tex_text):
            out.append(f"PDF Summary {label} does not begin its own paragraph")
    if r"\paragraph{Use of AI.}" not in tex_text and r"\textbf{Use of AI.}" not in tex_text:
        out.append("PDF missing Use of AI paragraph in Section 5")
    # Every numbered table/figure has a caption
    for env in ("table", "figure"):
        for blk in re.findall(rf"\\begin\{{{env}\*?\}}(.*?)\\end\{{{env}\*?\}}", tex_text, flags=re.S):
            if r"\caption{" not in blk:
                out.append(f"PDF {env} missing caption")
    # Every reference under References is cited in the text, and every [n] citation exists
    ref_part = tex_text.split(r"\section{References}", 1)[1] if r"\section{References}" in tex_text else ""
    body_part = tex_text.split(r"\section{References}", 1)[0]
    ref_nums = [int(x) for x in re.findall(r"\\item\[\{\[(\d+)\]\}\]", ref_part)]
    cited_nums = set()
    for grp in re.findall(r"\[(\d+(?:,\s*\d+)*)\]", body_part):
        for x in grp.split(","):
            cited_nums.add(int(x.strip()))
    uncited = [n for n in ref_nums if n not in cited_nums]
    undefined = sorted(n for n in cited_nums if n not in ref_nums)
    if uncited:
        out.append(f"PDF reference(s) not cited in text: {uncited}")
    if undefined:
        out.append(f"PDF citation(s) missing from References: {undefined}")
    # Binary inspection: Askully URI link and embedded logo image
    joined = _pdf_streams_joined(pdf_path)
    uris = [u.decode("latin1") for u in re.findall(rb"/URI\s*\(([^)]+)\)", joined)]
    askully_uris = [u for u in uris if u.rstrip("/") == "https://askully.org"]
    has_img = b"/Subtype /Image" in joined or b"/Subtype/Image" in joined
    if askully_footer:
        if len(askully_uris) < pages:
            out.append(f"PDF has {len(askully_uris)} https://askully.org links across {pages} pages")
        if not has_img:
            out.append("PDF missing embedded Askully logo image")
    else:
        if askully_uris:
            out.append("PDF still carries https://askully.org footer link although askully_footer is off")
    # Page-by-page footer and page number check via pdftotext
    if shutil.which("pdftotext") and pages > 0:
        for pno in range(1, pages + 1):
            ptxt = subprocess.run(["pdftotext", "-f", str(pno), "-l", str(pno), str(pdf_path), "-"], capture_output=True, text=True, check=True).stdout
            has_foot = ASKULLY_FOOTER_TEXT in ptxt and "askully.org" in ptxt
            if askully_footer and not has_foot:
                out.append(f"PDF page {pno} missing Askully footer ({ASKULLY_FOOTER_TEXT} / askully.org)")
            if not askully_footer and ASKULLY_FOOTER_TEXT in ptxt:
                out.append(f"PDF page {pno} still shows Askully footer although askully_footer is off")
            tail_tokens = re.findall(r"\b\d+\b", ptxt[-200:])
            if str(pno) not in tail_tokens:
                out.append(f"PDF page {pno} missing page number {pno}")
    # Check input paragraphs (with citations rendered as in PDF) and verify every paragraph's words appear in order in the PDF
    paras = paragraphs if paragraphs is not None else extract_tex_paragraphs(tex_text)
    out.extend(check_paragraphs_in_pdf(paras, pdf_path, limit=SENTENCE_WORDS))
    return pages, out


def check_silent_sources(text, prior_j, label, how=None):
    """Compare the searched-source list and silent-optional note that the page is MADE from
    directly against verdict.searched_sources() and verdict.silent_optional() (no word-matching regex)."""
    errs = []
    expected_searched = verdict.searched_sources(prior_j)
    expected_keys = [verdict.source_key(s) for s in expected_searched]
    names, _, _, sent_human = verdict.silent_optional(prior_j)
    _, _, _, sent_iso = verdict.silent_optional(prior_j, iso_dates=True)
    if how is not None and (prior_j or {}).get("sources"):
        if how.get("searched") is not None and how["searched"] != len(expected_searched):
            errs.append(f"{label}: how.searched ({how['searched']}) != searched_sources ({len(expected_searched)})")
        if "searched_sources" not in how or list(how.get("searched_sources") or []) != expected_keys:
            errs.append(f"{label}: how.searched_sources ({how.get('searched_sources')}) != {expected_keys}")
        if list(how.get("not_answered") or []) != names:
            errs.append(f"{label}: how.not_answered ({how.get('not_answered')}) != {names}")
    if names and sent_iso not in (text or "") and sent_human not in (text or ""):
        errs.append(f"{label}: missing silent-optional note ({sent_iso!r})")
    return errs


def _batch_caption_errors(caption, planets, withdrawn):
    errors = []
    # "Overview of batch 12 planets" gives the batch number, not a planet count.
    for value in re.findall(r"(?<!batch )\b(\d+) (?:validated )?planets?\b", caption, re.I):
        if int(value) != planets:
            errors.append(f"PDF caption counts {value} planets, title counts {planets}")
    for value in re.findall(r"\b(\d+) withdrawn signals?\b", caption, re.I):
        if int(value) != withdrawn:
            errors.append(f"PDF caption counts {value} withdrawn signals, title counts {withdrawn}")
    for value in re.findall(r"panels [\d–-]+ of (\d+)", caption):
        if int(value) != min(planets or withdrawn, MAX_PDF_FIG):
            errors.append("PDF panel caption count differs from the batch title and figure limit")
    return errors


def _batch_tex_errors(tex):
    """Only newly written batch papers. Read the title independently of the row selection."""
    _, titles = _extract_macro_blocks(tex, "title")
    if not titles:
        return []
    title = titles[0].replace("~", " ")
    total = re.search(r"batch \d+: (\d+) (?:earlier |statistically validated )?planets?\b", title, re.I)
    removed = re.search(r"(\d+) (?:withdrawals?|withdrawn signals?|planets? withdrawn)\b", title)
    if not total and not removed:
        return []
    planets = int(total[1]) if total and not title.startswith("WITHDRAWN") else 0
    withdrawn = int(removed[1]) if removed else 0
    errors = []
    for caption in _extract_macro_blocks(tex, "caption")[1]:
        errors.extend(_batch_caption_errors(" ".join(caption.split()), planets, withdrawn))
    if withdrawn:
        table = re.search(r"\\begin\{table\*?\}(.*?)\\end\{table\*?\}", tex, re.S)
        body = table[1] if table else ""
        rows = body.partition(r"\begin{tabular}")[2].partition(r"\bottomrule")[0]
        sections = rows.split(r"\midrule")
        tail = [line.strip() for line in sections[-1].splitlines() if "&" in line]
        names = {line.split("&", 1)[0].strip() for line in tail if re.search(r"&\s*withdrawn\s*\\\\$", line)}
        if (r"\label{tab:results}" not in body or len(sections) < 2
                or len(tail) != withdrawn or len(names) != withdrawn):
            errors.append(f"PDF Table 1 must end with {withdrawn} withdrawn signal rows below a rule")
    return errors


def check_page(text, kind, *, about=None, short_description=None, title=None, withdrawn=False, askully_footer=True, tex_text=None, pdf_path=None, published=False):
    """Run the full plain-page gate on one output page. Returns list of violations (empty = pass)."""
    is_latex = kind == "askully_pdf"
    is_html = kind == "zenodo"
    out = []
    # 1. Word & length limits
    if kind == "skydex":
        body = _strip_frontmatter(text)
        w_real = word_count(body)
        w_prose = prose_word_count(body)
        w_non_table = non_table_word_count(body)
        w_split = len(body.split())
        if w_real < SKYDEX_WORDS[0]:
            out.append(f"Skydex page has {w_real} words (minimum {SKYDEX_WORDS[0]})")
        if w_prose > SKYDEX_WORDS[1]:
            out.append(f"Skydex page prose has {w_prose} words (maximum {SKYDEX_WORDS[1]})")
        if w_non_table > SKYDEX_WORDS[1]:
            out.append(f"Skydex page has {w_non_table} words outside table and frontmatter (maximum {SKYDEX_WORDS[1]})")
        if w_split > SKYDEX_MAX_WORDS:
            out.append(f"Skydex page has {w_split} whitespace words (check_finding.py maximum {SKYDEX_MAX_WORDS})")
        if short_description is not None and len(short_description) > SKYDEX_SHORT:
            out.append(f"Skydex short_description has {len(short_description)} chars (maximum {SKYDEX_SHORT})")
        headings = re.findall(r"(?m)^## (.+)$", body)
        want_h = ["Summary", "Method", "Not established", "Credit", "Reproducing it", "Use of AI"]
        if headings != want_h:
            out.append(f"Skydex sections {headings} must be exactly {want_h}")
        if re.search(r"\bsha[-_ ]?256\b", body, re.I):
            out.append("Skydex body mentions SHA-256 (leave hashes out of narrative)")
    elif kind == "zenodo":
        w = word_count(text, is_html=True)
        if w > ZENODO_WORDS:
            style_note(f"Zenodo description has {w} words (maximum {ZENODO_WORDS}, our choice of style)")
    elif kind == "askully_abstract":
        w = word_count(text)
        if w > ASKULLY_ABSTRACT:
            out.append(f"Askully abstract has {w} words (maximum {ASKULLY_ABSTRACT})")
        if title is not None and len(title) > ASKULLY_TITLE:
            out.append(f"Askully title has {len(title)} chars (maximum {ASKULLY_TITLE})")
    elif kind == "star":
        out.extend(image_rights.page_errors(text))
        w = word_count(text)
        m = re.search(r"^# .*?: (\d+) statistically validated planets", text, re.M)
        most = STAR_WORDS + STAR_WORDS_MORE*(int(m[1])-1 if m else 0)
        if w > most:
            style_note(f"Star README has {w} words (maximum {most}, our choice of style)")
    elif kind == "front":
        w = prose_word_count(text)
        if w > FRONT_PROSE_WORDS:
            style_note(f"Front page prose has {w} words (maximum {FRONT_PROSE_WORDS}, our choice of style)")
    elif kind == "batch_readme":
        w = prose_word_count(text)
        if w > BATCH_README_WORDS:
            style_note(f"Batch README prose has {w} words (maximum {BATCH_README_WORDS}, our choice of style)")
    # 2. Use of AI & author check
    if kind not in ("askully_abstract", "changelog"):
        if about is not None:
            try:
                ai = validate_ai(about, require_checked=True)
                norm = " ".join(html.unescape(text).split())
                if ai["systems"] not in norm:
                    out.append("page missing Use of AI systems statement from about.json")
                if ai["checked_by_author"] not in norm:
                    out.append("page missing author-checked statement from about.json")
            except ValueError as exc:
                out.append(str(exc))
        else:
            if not re.search(r"(?i)use of ai|no AI model decides|fixed programs", html.unescape(text)):
                out.append("missing Use of AI statement")
    # 3. Credit to Askully
    if kind in ("skydex", "zenodo", "star", "front", "batch_readme"):
        if ASKULLY_CREDIT_CORE not in html.unescape(text):
            out.append(f"missing Askully credit line: {ASKULLY_CREDIT}")
    # 4. Version / living-text line (required on living web pages; cut from the Askully batch PDF)
    if kind in ("skydex", "zenodo", "star", "front", "batch_readme"):
        plain_txt = html.unescape(text)
        if not re.search(r"Version\s+[^\s,]+,\s+updated\s+\d{4}-\d{2}-\d{2}:", plain_txt):
            out.append("missing living-text version line (Version X, updated YYYY-MM-DD: ...)")
    elif kind == "askully_pdf":
        if re.search(r"Version\s+[^\s,]+,\s+updated\s+\d{4}-\d{2}-\d{2}:", text):
            out.append("PDF still carries redundant living-text version line at the end")
    # 4b. Trimmed meta-project phrases / internal file names in running prose
    # (published=True: the sealed page of a batch that is out already; its wording was judged when it was made)
    if not published and kind in ("askully_pdf", "skydex", "zenodo", "front", "batch_readme", "askully_abstract"):
        prose_chk = "\n".join(_prose_blocks(text, is_latex=is_latex, is_html=is_html))
        if re.search(r"\borbits\.py\b", prose_chk):
            out.append("running prose names internal file orbits.py")
        if re.search(r"(?i)\bprograms'\s+rules\b", prose_chk):
            out.append('running prose uses meta phrase "programs\' rules"')
        if re.search(r"(?i)earlier\s+versions?[^\n.]*zenodo|zenodo[^\n.]*earlier\s+versions?|earlier\s+versions?\s+keep\s+their\s+dois", prose_chk):
            out.append("page mentions earlier versions on Zenodo (each batch is its own Zenodo record)")
        if kind == "askully_pdf":
            out.extend(_batch_tex_errors(tex_text if tex_text is not None else text))
            for n, pattern, first in repeated_sentences(text, is_latex=True):
                out.append(f"the same sentence {n} times, for one planet after the other (say it once, and give what differs in a table): {first[:140]}")
            if re.search(r"(?i)recording\s+addresses\s+and\s+checksums", prose_chk):
                out.append("PDF Method still mentions recording addresses and checksums")
            if re.search(r"(?i)recalculated\s+every\s+fitted\s+value", prose_chk):
                out.append("PDF What was checked still carries meta Local check bullet")
            if re.search(r"\b(?:SOPHIE|ELODIE)\b", prose_chk):
                out.append("PDF still carries SOPHIE/ELODIE line")
            if re.search(r"(?i)\bexam\s*[23]\b", prose_chk):
                out.append("PDF still uses internal label exam 2/3")
        elif kind == "front":
            if re.search(r"\b(?:SOPHIE|ELODIE)\b", prose_chk):
                out.append("Front page still carries SOPHIE/ELODIE line")
        elif kind == "skydex":
            if re.search(r"(?i)\bexam\s*[23]\b", prose_chk):
                out.append("Skydex page still uses internal label exam 2/3")
    # 5. Withdrawn first line
    if withdrawn:
        if is_latex:
            tm = re.search(r"\\title\{([^}]+)\}", text)
            first_line = tm[1] if tm else ""
        else:
            first_line = _strip_frontmatter(text).lstrip().splitlines()[0] if _strip_frontmatter(text).strip() else ""
        if "WITHDRAWN" not in first_line.upper():
            out.append(f"withdrawn planet must say WITHDRAWN in its first line (got: {first_line[:80]})")
    # 6. Sentence length (<= 30 words) & doubled phrases (for askully_pdf with pdf_path, check_pdf_askully checks input paragraphs directly)
    prose_txt = text
    if kind == "changelog":
        prose_txt = re.sub(r"<details>.*?</details>", "", text, flags=re.S)
        prose_txt = "\n".join(ln for ln in prose_txt.splitlines() if not ln.startswith(("New stars:", "Programs:")))
    if not (kind == "askully_pdf" and tex_text is not None and pdf_path is not None):
        for n, s in long_sentences(prose_txt, SENTENCE_WORDS, is_latex=is_latex, is_html=is_html):
            style_note(f"sentence of {n} words (limit {SENTENCE_WORDS}): {s[:100]}")
        for ph, s in doubled_phrases(prose_txt, is_latex=is_latex, is_html=is_html):
            out.append(f"doubled phrase {ph!r}: {s[:100]}")
    # 7. Unexplained abbreviations
    if kind == "front":    # Check first use in prose, after the title and subtitle.
        for first in (FRONT_TITLE, f"# {CATALOG_NAME}"):
            prose_txt = prose_txt.removeprefix(f"{first}\n\n*{CATALOG_SUBTITLE}*\n")
        prose_txt = prose_txt.replace(f"“{CATALOG_NAME}: {CATALOG_SUBTITLE[0].lower()}{CATALOG_SUBTITLE[1:]}”", CATALOG_NAME)
    if kind == "front" and revised_front(text):
        prose_txt = prose_txt.replace(GIANT_FRONT_DR4, GIANT_FRONT)
    for abbr in unexplained_abbreviations(prose_txt, is_latex=is_latex, is_html=is_html):
        out.append(f"abbreviation not explained at first use: {abbr}")
    if kind == "star" and "does not answer their number" in prose_txt and not withdrawn:
        out.append("refereed odds of others that my record does not answer: an open question, so the planet waits")
    # 8. Forbidden words / stiff phrases / overclaiming
    out.extend(forbidden_words(prose_txt, kind=kind, is_latex=is_latex, is_html=is_html))
    # 9. Askully PDF structure
    if kind == "askully_pdf" and tex_text is not None and pdf_path is not None:
        _, pdf_errs = check_pdf_askully(tex_text, pdf_path, askully_footer=askully_footer)
        out.extend(pdf_errs)
    return out


# ---- exhaustive program-checked number verification against each star's record
_SINGLE_ONE = (
    (r"\bour answer\b", "the answer of the programs", re.I),
    (r"\bour (\w+)", r"the \1 of the programs", re.I),
    (r"\bnobody but us\b", "nobody else", re.I),
    (r"\bourselves\b", "themselves", re.I),
    (r"\bours\b", "that of the programs", re.I),
    (r"\bwe\b", "the programs", re.I),
    (r"\bus\b", "the programs", 0),
)


def _single(text):
    for a, b, flags in _SINGLE_ONE:
        text = re.sub(a, b, text, flags=flags)
    return text


def _pm(d, key, form, unit=""):
    """Exact replica of volume.pm so RULES.md cells are matched character-for-character."""
    vobj = (d.get("values") or {}).get(key) or {}
    v, up, down = vobj.get("value"), vobj.get("err_plus"), vobj.get("err_minus")
    if v is None:
        return "not measured"
    if up is None or down is None:
        return f"{v:{form}}{unit}"
    err = max(up, down, 1e-300)
    n = max(0, 1 - math.floor(math.log10(err)))
    return f"{v:.{n}f} ± {err:.{n}f}{unit}" if abs(up - down) < 0.15 * err else f"{v:.{n}f} +{up:.{n}f} −{down:.{n}f}{unit}"


def _norm_ws(text):
    """Normalize PDF ligatures, typography, wrapped ISO dates, LaTeX hyphenation, and whitespace for exact clause matching."""
    t = str(text)
    for a, b in (("ﬁ", "fi"), ("ﬂ", "fl"), ("ﬀ", "ff"), ("ﬃ", "ffi"), ("ﬄ", "ffl"), ("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-")):
        t = t.replace(a, b)
    t = re.sub(r"(\d{4}-)\s*\n\s*(\d{2}-\d{2})", r"\1\2", t)
    t = re.sub(r"(\d{4}-\d{2}-)\s*\n\s*(\d{2})", r"\1\2", t)
    # Rejoin real compound hyphenated words broken at line end (keep hyphen), then soft LaTeX syllable breaks (drop hyphen)
    t = re.sub(r"\b(false|light|pixel|multi|two|single|prior|star|in|out|out-of|wrong|non|high|follow|mid|re|long|cc|by)-\s*\n\s*([a-z])", r"\1-\2", t, flags=re.I)
    t = re.sub(r"([a-z]{2,})-\n([a-z]{2,})", r"\1\2", t)
    # pdftotext itself drops the hyphen when LaTeX wraps a compound word across lines (e.g. 'falsepositive', 'wrongperiod')
    for joined, hyph in (
        ("falsepositive", "false-positive"),
        ("falseperiod", "false-period"),
        ("wrongperiod", "wrong-period"),
        ("lightcurve", "light-curve"),
        ("pixelimage", "pixel-image"),
        ("multiaperture", "multi-aperture"),
        ("twoprogram", "two-program"),
        ("singlesignal", "single-signal"),
        ("priorwork", "prior-work"),
        ("starcatalogue", "star-catalogue"),
        ("nonplanet", "non-planet"),
        ("highresolution", "high-resolution"),
        ("midtransit", "mid-transit"),
        ("intransit", "in-transit"),
        ("outoftransit", "out-of-transit"),
        ("twowheeled", "two-wheeled"),
        ("longperiod", "long-period"),
    ):
        t = re.sub(rf"\b{joined}\b", hyph, t, flags=re.I)
    return " ".join(t.split())


def _norm_num(s):
    """Normalize a numeric string (strip commas)."""
    return str(s).replace(",", "").strip()


def _add_val(allow, x, fmts=()):
    """Add exact formatted representations of numeric value x to allowlist."""
    if x is None:
        return
    if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x):
        if float(x).is_integer():
            allow.add(str(int(round(x))))
        for f in fmts:
            allow.add(_norm_num(f"{x:{f}}"))
            if x < 0:
                allow.add(_norm_num(f"{abs(x):{f}}"))


def _add_fpp(allow, x):
    if x is None:
        return
    tok = fmt_pct_num(x)
    if tok:
        allow.add(_norm_num(tok))


def _rules_row_cell(rules_md, row_label, planet_name):
    """Extract the cell for (row_label, planet_name) from RULES.md's Full measurements table."""
    lines = rules_md.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("| |") and planet_name in ln:
            cols = [c.strip() for c in ln.strip("|").split("|")]
            if planet_name not in cols:
                continue
            idx = cols.index(planet_name)
            for row_ln in lines[i + 2 : i + 25]:
                if not row_ln.startswith("|"):
                    break
                rc = [c.strip() for c in row_ln.strip("|").split("|")]
                if rc and rc[0] == row_label and idx < len(rc):
                    return rc[idx]
    return ""


def _parse_md_tables(text):
    """Return list of rows (list of stripped cells) from all Markdown tables in text."""
    rows = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s.startswith("|") or re.fullmatch(r"\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?", s):
            continue
        cells = [re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", c.strip()) for c in s.strip("|").split("|")]
        rows.append(cells)
    return rows


def _parse_simple_yaml(text):
    """Stdlib parser for the JSON-valued YAML frontmatter emitted by batch.yaml()."""
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if not lines:
        return {}

    def _indent(ln):
        return len(ln) - len(ln.lstrip(" "))

    def _val(s):
        s = s.strip()
        try:
            return json.loads(s)
        except Exception:
            if s.lower() == "null" or s == "~":
                return None
            if s.lower() == "true":
                return True
            if s.lower() == "false":
                return False
            return s.strip('"').strip("'")

    def _block(idx, base_ind):
        if idx >= len(lines):
            return None, idx
        if lines[idx].lstrip().startswith("- "):
            arr = []
            while idx < len(lines) and _indent(lines[idx]) == base_ind and lines[idx].lstrip().startswith("- "):
                rest = lines[idx][base_ind + 2:]
                if ":" in rest and not rest.lstrip().startswith(("[", "{", '"')):
                    k, _, v = rest.partition(":")
                    k = k.strip()
                    item = {}
                    idx += 1
                    if v.strip():
                        item[k] = _val(v)
                    else:
                        child, idx = _block(idx, base_ind + 4)
                        item[k] = child
                    while idx < len(lines) and _indent(lines[idx]) >= base_ind + 2:
                        sub_ind = _indent(lines[idx])
                        if sub_ind == base_ind + 2 and not lines[idx].lstrip().startswith("- "):
                            sk, _, sv = lines[idx].lstrip().partition(":")
                            sk = sk.strip()
                            idx += 1
                            if sv.strip():
                                item[sk] = _val(sv)
                            else:
                                child, idx = _block(idx, sub_ind + 2)
                                item[sk] = child
                        else:
                            break
                    arr.append(item)
                else:
                    arr.append(_val(rest))
                    idx += 1
            return arr, idx
        obj = {}
        while idx < len(lines) and _indent(lines[idx]) == base_ind and not lines[idx].lstrip().startswith("- "):
            k, _, v = lines[idx].lstrip().partition(":")
            k = k.strip()
            idx += 1
            if v.strip():
                obj[k] = _val(v)
            else:
                if idx < len(lines) and _indent(lines[idx]) > base_ind:
                    child, idx = _block(idx, _indent(lines[idx]))
                    obj[k] = child
                else:
                    obj[k] = None
        return obj, idx

    out, _ = _block(0, _indent(lines[0]))
    return out if isinstance(out, dict) else {}


def _date_variants(iso_day):
    """Return ISO and long-form date strings (e.g. '2026-12-28', '28 December 2026'),
    accepting either ISO 'YYYY-MM-DD' or long-form 'D Month YYYY' (as in exams.json)."""
    out = set()
    if not iso_day:
        return out
    s = str(iso_day).strip()
    dt = None
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            dt = datetime.date.fromisoformat(s)
        except ValueError:
            pass
    else:
        for fmt in ("%d %B %Y", "%B %d, %Y", "%d %b %Y"):
            try:
                dt = datetime.datetime.strptime(s, fmt).date()
                break
            except ValueError:
                pass
    if dt is not None:
        out.add(dt.isoformat())
        out.add(dt.strftime("%-d %B %Y"))
        out.add(dt.strftime("%d %B %Y"))
    return out


def _file_of(name, nn):
    return re.sub(r"[^A-Za-z0-9.+-]+", "-", f"{name}.{nn}")


def _bib_cite_names():
    """Return exact 'Author et al. YYYY' strings from more.bib so RULES.md citations trace cleanly."""
    p = HERE / "more.bib"
    if not p.is_file():
        return set()
    out = set()
    for m in re.finditer(r"@\w+\{([^,]+),", p.read_text()):
        km = re.match(r"(.+?)(\d{4})", m[1].strip())
        if km:
            out.add(f"{km[1]} et al. {km[2]}")
    return out


def _strip_known_non_numbers(text, *, known_ids=(), known_dates=(), known_versions=(), known_sigs=(), known_urls=(), is_html=False, is_pdf=False):
    """Remove ONLY verified record identifiers, dates, versions, known URLs/paths, and exact PDF chrome so
    every remaining numeric or alphanumeric-with-digit token must trace to the record."""
    t = _strip_frontmatter(text)
    if is_html:
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    if is_pdf:
        t = re.split(r"(?m)^\s*7\s+References\b", t, maxsplit=1)[0]
        t = re.sub(r"Prepared for sharing on Askully \(v3\).*", " ", t)
        t = re.sub(r"(?m)^\s*(?:1\s+Summary|2\s+Data|3\s+Method|4\s+Results|5\s+What was checked|6\s+Reproducing it)\b", " ", t)
        t = re.sub(r"(?m)^\s*[1-6]\s*$", " ", t)
        t = re.sub(r"\b(?:Table 1|Figures?\s*[1-4](?:[-–][1-4])?|Section 6)\b", " ", t)
        t = re.sub(r"\[(?:\d{1,2}(?:,\s*\d{1,2})*)\]", " ", t)
        t = re.sub(r"(?m)^\s*[1-7]\.\s+", " ", t)
        t = re.sub(r"((?:19|20)\d{2})-?\s*\n\s*(\d{2})-(\d{2})", r"\1-\2-\3", t)
        t = re.sub(r"((?:19|20)\d{2}-\d{2})-?\s*\n\s*(\d{2})", r"\1-\2", t)
        t = re.sub(r"((?:19|20)\d{2})(\d{2})-(\d{2})", r"\1-\2-\3", t)
        t = re.sub(r"(programs/[0-9a-f]+)\s*\n\s*([0-9a-f/A-Za-z_.-]+)", r"\1\2", t)
        t = re.sub(r"(https?://\S+)\s*\n\s*([0-9a-fA-Za-z_./-]+)", r"\1\2", t)
        t = re.sub(r"\b(TIC|TOI|EPIC|KOI|KIC)\s*\n\s*(\d)", r"\1 \2", t)
        t = re.sub(r"\b(TOI|KOI)-\s*\n\s*(\d)", r"\1-\2", t)
    # Replace Markdown links/images with their visible label/alt text (hiding hrefs only)
    t = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    # Remove ONLY verified known URLs (never blind https?://\S+)
    for url in sorted({str(u) for u in known_urls if u}, key=len, reverse=True):
        t = t.replace(url, " URL ")
    # Remove ONLY verified record identifiers on strict token boundaries in ONE fast regex pass
    ids_sorted = sorted({str(x) for x in known_ids if x}, key=len, reverse=True)
    if ids_sorted:
        id_rx = re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(re.escape(x) for x in ids_sorted) + r")(?![A-Za-z0-9]|\.\d)")
        t = id_rx.sub(" ID ", t)
    t = re.sub(r"\bSHA-256\b", "SHA", t, flags=re.I)
    t = re.sub(r"\bCC[- ]BY(?:[- ][A-Z]+)*[- ]4\.0\b", "CCBY", t)
    t = re.sub(r"\bPython\s+3\.12(?:\+| or later)?", "Python", t)
    t = re.sub(r"\bpython3\b", "python", t)
    t = re.sub(r"\bg/cm3\b", "g/cm", t)
    t = re.sub(r"\bGaia\s+Data\s+Release\s+4\b", "Gaia", t)
    t = re.sub(r"\b(?:K2|DR[34]|v[13]|dss2|ps1|BJD|TDB)\b", "TOK", t)
    t = re.sub(r"\b95th(?=[-\s]+percentile\b)", "95", t)
    # Remove ONLY this page's verified version string(s)
    for ver in sorted((str(v) for v in known_versions if v), key=len, reverse=True):
        t = re.sub(r"\bVersion\s+" + re.escape(ver) + r"\b", "Version", t)
        t = re.sub(r"\bversion\s+" + re.escape(ver) + r"\b", "version", t)
    # Remove ONLY verified record dates (ISO and long form) on non-digit boundaries
    dates_sorted = sorted({str(d) for d in known_dates if d}, key=len, reverse=True)
    if dates_sorted:
        d_rx = re.compile(r"(?<!\d)(?:" + "|".join(re.escape(x) for x in dates_sorted) + r")(?!\d)")
        t = d_rx.sub(" DATE ", t)
    # Remove ONLY verified signal suffix tags for this star (e.g., ".01", ".02")
    sigs_sorted = sorted({str(s) for s in known_sigs if s}, key=len, reverse=True)
    if sigs_sorted:
        s_rx = re.compile(r"(?<![0-9])(?:" + "|".join(re.escape(x) for x in sigs_sorted) + r")(?![0-9])")
        t = s_rx.sub(" SIG ", t)
    return t


def _rule_table_ids(why):
    """Trace a cited table and its exact column label, without accepting bare digits."""
    for address in re.findall(r"\bJ/[\w+.-]+/[\w.-]+/[\w.-]+/table\d+\b", why):
        yield address
        if address in verdict.REFEREED_ODDS:
            for column, _, _ in verdict.REFEREED_ODDS[address][2]:
                label = f"({address}) {column}"
                if label + " " in why:
                    yield label


def _trace_numbers(text, allow, where, errs, *, known_ids=(), known_dates=(), known_versions=(), known_sigs=(), known_urls=(), is_html=False, is_pdf=False):
    """Find every visible number (and every unverified alphanumeric+digit token like K3/DR5/python4/TOI-9999)
    in `text` not traceable to `allow` and append an error for each."""
    cleaned = _strip_known_non_numbers(text, known_ids=known_ids, known_dates=known_dates, known_versions=known_versions, known_sigs=known_sigs, known_urls=known_urls, is_html=is_html, is_pdf=is_pdf)
    norm_allow = {_norm_num(x) for x in allow if x is not None}
    seen_bad = set()
    # 0. Corrupted SHA-NNN (e.g. SHA-257) or CC-BY-X.Y (e.g. CC-BY-4.1) is always an error
    for m in re.finditer(r"(?i)\b(?:SHA-\d+|CC-BY(?:-[A-Z]+)*-\d+(?:\.\d+)?)\b", cleaned):
        tok = m.group(0)
        if tok not in seen_bad:
            seen_bad.add(tok)
            errs.append(f"{where}: untraced label {tok!r}")
    # 1. Check scientific-notation numbers first (e.g. 1.3e-17) against norm_allow, then strip checked ones
    def _check_sci(m):
        tok = m.group(0)
        if tok not in norm_allow and tok not in seen_bad:
            seen_bad.add(tok)
            lo, hi = max(0, m.start() - 25), min(len(cleaned), m.end() + 25)
            errs.append(f"{where}: untraced number {tok!r} in {' '.join(cleaned[lo:hi].split())!r}")
        return " SCI "
    cleaned = re.sub(r"(?<![A-Za-z0-9.])\d+(?:\.\d+)?[eE][+-]?\d+(?![A-Za-z0-9]|\.\d)", _check_sci, cleaned)
    # 2. Any remaining alphanumeric token mixing letters and digits (e.g. K3, DR5, python4, TIC357447278) is ALWAYS untraced!
    for m in re.finditer(r"\b(?:[A-Za-z]+\d+[A-Za-z0-9._-]*|\d+[A-Za-z]+[A-Za-z0-9._-]*)\b", cleaned):
        tok = m.group(0)
        if tok in seen_bad:
            continue
        seen_bad.add(tok)
        lo, hi = max(0, m.start() - 25), min(len(cleaned), m.end() + 25)
        errs.append(f"{where}: untraced token {tok!r} in {' '.join(cleaned[lo:hi].split())!r}")
    # 3. Any remaining pure numeric token (allowing sentence-ending '.' or '.json' after it!) must be in norm_allow
    for m in re.finditer(r"(?<![A-Za-z0-9.])(\d+(?:,\d{3})*(?:\.\d+)?)(?![A-Za-z0-9]|\.\d)", cleaned):
        raw = m.group(1)
        tok = _norm_num(raw)
        if tok in norm_allow or tok in seen_bad:
            continue
        seen_bad.add(tok)
        lo = max(0, m.start() - 25)
        hi = min(len(cleaned), m.end() + 25)
        ctx = " ".join(cleaned[lo:hi].split())
        errs.append(f"{where}: untraced number {raw!r} in {ctx!r}")


def _po_sig_of(star_info, planet_name):
    po_j = (star_info or {}).get("prior_old_j") or {}
    if not verdict.is_prior_old(po_j):
        return None
    nn = str(planet_name).rsplit(".", 1)[-1]
    ps = (po_j.get("signals") or {}).get(nn)
    return ps if isinstance(ps, dict) and ps.get("doi") else None


def _is_remeasured_rows(good, star_infos):
    return bool(good) and all(_po_sig_of(star_infos.get(r["star"]), r["planet"]) is not None for r in good)


def _display_planet_plain(sig_name, po_sig=None):
    old_n = (po_sig or {}).get("old_name") if isinstance(po_sig, dict) else None
    if old_n and str(sig_name).startswith("TIC ") and not re.match(r"^(?:TIC|CTOI)\b", str(old_n)):
        return f"{old_n} ({sig_name})"
    return sig_name


def _canonical_planet_from_cell(cell, by_planet):
    if cell in by_planet:
        return cell
    m = re.search(r"\(([^()]+)\)$", str(cell or "").strip())
    if m and m[1] in by_planet:
        return m[1]
    return None


def _collect_star_record(star_dir):
    """Load all record facts for one star directory."""
    jpath = star_dir / f"{star_dir.name}.json"
    doc = json.loads(jpath.read_text())
    rec = star_dir / "record"
    v_sigs = (json.loads((rec / "verdict.json").read_text()).get("signals") or {}) if (rec / "verdict.json").is_file() else {}
    how = json.loads((rec / "how.json").read_text()) if (rec / "how.json").is_file() else {}
    who = json.loads((rec / "identity.json").read_text()) if (rec / "identity.json").is_file() else {}
    star_j = json.loads((rec / "star.json").read_text()) if (rec / "star.json").is_file() else {}
    dat_j = json.loads((rec / "data.json").read_text()) if (rec / "data.json").is_file() else {}
    cat_j = json.loads((rec / "catalogues.json").read_text()) if (rec / "catalogues.json").is_file() else {}
    prior_new_j = json.loads((rec / "prior.json").read_text()) if (rec / "prior.json").is_file() else {}
    prior_old_j = json.loads((rec / "prior_old.json").read_text()) if (rec / "prior_old.json").is_file() else {}
    prior_j = prior_new_j or prior_old_j
    status_j = json.loads((rec / "status.json").read_text()) if (rec / "status.json").is_file() else {}

    ids = set(doc.get("names") or [])
    for nm in list(ids):
        m = re.fullmatch(r"(TIC|TOI|KOI|EPIC|KIC|HD|HIP)[- ]?(\d+(?:\.\d\d)?)", nm)
        if m:
            ids.update((f"{m[1]} {m[2]}", f"{m[1]}-{m[2]}", f"{m[1]}{m[2]}"))
    if who.get("tic"):
        ids.update((f"TIC {who['tic']}", f"TIC-{who['tic']}", f"TIC{who['tic']}"))
    g3, g4 = who.get("gaia_dr3_source_id"), who.get("gaia_dr4_source_id")
    if g3:
        ids.add(f"Gaia DR3 {g3}")
    if g4:
        ids.add(f"Gaia DR4 {g4}")
    if g3 and g4 and str(g3) == str(g4):
        ids.add(f"Gaia DR3 and DR4 {g4}")
    ids.add(star_dir.name)
    ids.add(f"{star_dir.name}.json")
    ids.add(f"{star_dir.name}_light-curve-files.csv")
    prog_v = (doc.get("programs") or {}).get("folder") or (how.get("programs") or {}).get("folder")
    if prog_v:
        ids.add(f"programs/{prog_v}")
        ids.add(prog_v)
    sig_tags = set()
    dates = set()
    for s in doc.get("signals") or []:
        n = s["number"]
        sig_tags.add(f".{n}")
        ids.add(s["name"])
        ids.add(f"Signal {n}")
        ids.update(s.get("names") or [])
        if who.get("name"):
            fstem = _file_of(who["name"], n)
            ids.update((f"{fstem}_folded-light.csv", f"{fstem}_transit_folded_light.csv", f"{fstem}_transits.csv", f"{fstem}_transit.svg"))
        evidence = how.get("signals", {}).get(s["number"], {}).get("first_evidence")
        if evidence is not None:
            listed = first_evidence.listers(evidence)
            for hit in listed:
                when = str(hit.get("when"))
                if first_evidence.limited(hit):
                    dates.update(_date_variants(hit.get("upper")))
                    dates.add(first_evidence.known_by_day(hit))
                elif re.fullmatch(r"[1-9]\d{3}", when) or (evidence["reason"] and first_evidence.day(when)):
                    dates.add(when[:4])
            if len(listed) > 3:
                ids.add(f"{len(listed)-3} more listed in catalog.csv")
            others = first_evidence.further(evidence)
            if len(others) > 3:
                ids.add(f"{len(others)-3} more in the star's record")
            for hit in others[:3]:
                dates.update(_date_variants(hit.get("when")) if first_evidence.day(hit.get("when")) else [str(hit.get("when"))])
            ids.update(hit["address"] for hit in [*listed, *others] if hit["source"] == "talk_posts")
            if other := evidence.get("namesake"):
                dates.update(_date_variants(other["day"]))
                ids.add(f"{other['days_off']:.1f} days from the nearest transit of this planet")
            ids.update(h["set_aside"] for h in evidence["hits"] if h["kind"] == "detection" and h.get("set_aside"))    # quoted whole
            for hit in first_evidence.representatives(evidence["hits"], evidence.get("preferred", "")):
                label = first_evidence.label(hit)
                ids.add(label)
                # The page writes a short name in full where it stands first.
                ids.update(label.replace(short, full, 1) for short, full in first_evidence.EXPANSIONS.items() if short in label)
                if hit["kind"] == "detection" and hit.get("when") and not first_evidence.limited(hit):
                    ids.add(f"{label} ({str(hit['when'])[:4]})")
                if record_ := re.search(r"Zenodo record (\d+)$", label):    # also behind a name; a line of a PDF may break inside the name
                    ids.update((record_[0], record_[1]))
        lf_who = (s.get("listed_first") or {}).get("who")
        if lf_who:
            clean_lf = clean_listed_by(lf_who)
            ids.add(str(lf_who))
            ids.add(clean_lf)
            if "ExoFOP" in clean_lf:
                ids.add(clean_lf.replace("ExoFOP", "the Exoplanet Follow-up Observing Program (ExoFOP)", 1))
        ename = (s.get("exam") or {}).get("name")
        if ename:
            ids.add(ename)

    for d_src in (how.get("updated"), (prior_j.get("made_utc") or prior_j.get("search_date") or "")[:10]):
        dates.update(_date_variants(d_src))
    for s in prior_j.get("sources") or []:
        if isinstance(s, dict) and s.get("asked_utc"):
            dates.update(_date_variants(str(s["asked_utc"])[:10]))
    if verdict.is_prior_old(prior_old_j):
        dates.update(_date_variants(prior_old_j.get("search_date")))
        for orec in prior_old_j.get("old_records") or []:
            dates.update(_date_variants(orec.get("first_published")))
            dates.update(_date_variants(orec.get("search_date")))
        for ps in (prior_old_j.get("signals") or {}).values():
            dates.update(_date_variants(ps.get("first_published")))
            dates.update(_date_variants(ps.get("search_date")))
    for part in (*(dat_j.get("parts") or {}).values(), *(cat_j.get("parts") or {}).values()):
        if isinstance(part, dict) and part.get("at"):
            dates.update(_date_variants(str(part["at"])[:10]))
    for c in doc.get("changes") or []:
        dates.update(_date_variants(c.get("at")))
    for s in doc.get("signals") or []:
        dates.update(_date_variants((s.get("listed_first") or {}).get("when")))
        dates.update(_date_variants((s.get("exam") or {}).get("date")))
        dates.update(_date_variants((s.get("status") or {}).get("at")))
        dates.update(_date_variants(s.get("earlier_work_searched")))
    if how.get("exam_date"):
        dates.update(_date_variants(how["exam_date"]))

    return dict(doc=doc, v_sigs=v_sigs, how=how, who=who, star_j=star_j, dat_j=dat_j, cat_j=cat_j, prior_j=prior_j, prior_old_j=prior_old_j, status_j=status_j, ids=ids, dates=dates, sig_tags=sig_tags)


def _star_version_info(how, doc):
    ver = str(how.get("version") or (1 + len(doc.get("changes") or []) + sum(1 for s in (doc.get("signals") or []) if s.get("status"))))
    day = how.get("updated") or next((c.get("at") for c in reversed(doc.get("changes") or []) if c.get("at")), None) or next((s["status"].get("at") for s in (doc.get("signals") or []) if s.get("status") and s["status"].get("at")), None) or next((s.get("earlier_work_searched") for s in (doc.get("signals") or []) if s.get("earlier_work_searched")), None) or "unknown"
    what = how.get("what_changed")
    if not what:
        gone = [s for s in (doc.get("signals") or []) if s.get("status")]
        if gone:
            what = f"withdrew {', '.join(s['name'] for s in gone)}"
        elif doc.get("changes"):
            what = _single(doc["changes"][-1]["why"])
        else:
            n_g = len(doc.get("signals") or [])
            what = f"initial statistical validation of {n_g} {'planet' if n_g == 1 else 'planets'}"
    return ver, day, str(what).strip().rstrip(".")


def _star_allowlist(info, star_dir, include_rules_detail=False):
    """Build exact allowlist of numbers traceable to one star's record."""
    allow = set()
    doc, v_sigs, how, who, star_j = info["doc"], info["v_sigs"], info["how"], info["who"], info["star_j"]
    rec = star_dir / "record"
    svals = (doc.get("star") or {}).get("values") or {}
    _add_val(allow, (svals.get("star_distance") or {}).get("value"), (".0f", ".1f"))
    if include_rules_detail:
        allow.add("95")  # "at 95 % confidence" in RULES.md exam bullet
        for k, fmts in (("star_radius", (".2f", ".3f")), ("star_mass", (".2f", ".3f")), ("star_temperature", (".0f",)), ("star_distance", (".0f",))):
            vv = (star_j.get("values") or {}).get(k) or {}
            _add_val(allow, vv.get("value"), fmts)
            _add_val(allow, vv.get("err_plus"), fmts)
            _add_val(allow, vv.get("err_minus"), fmts)
        _add_val(allow, who.get("tess_mag"), (".2f",))
        _add_val(allow, who.get("ra_deg"), (".5f",))
        _add_val(allow, who.get("dec_deg"), (".5f",))
        if who.get("epoch") is not None:
            allow.add(str(who["epoch"]))
    _add_val(allow, how.get("searched"))
    import starfolder as _sf
    if companion := _sf.weighed(rec) if (rec / "verdict.json").is_file() else {}:    # the page tells the chance with the companion, and the limit it is held against
        allow.update(("1.5", *(percent_digits(v) for v in companion.values())))
    if pair := how.get("wide_pair"):
        allow.update((str(pair["year"]), f"{pair['arcsec']:g}"))
    for pair in companion_numbers.wide_pairs(rec):    # its sentence on the page, also where star.json does not repeat it
        allow.update(("2021", f"{pair['arcsec']:.1f}", f"{abs(pair['fainter']):.1f}"))    # 2021: the year of the list
    _add_val(allow, how.get("version"))

    sigs = doc.get("signals") or []
    _add_val(allow, len(sigs))
    _add_val(allow, sum(1 for s in sigs if not s.get("status")))
    _add_val(allow, sum(1 for s in sigs if s.get("status")))

    total_tr = 0.0
    for s in sigs:
        n = s["number"]
        vals = s.get("values") or {}
        pj = json.loads((rec / f"planet_{n}.json").read_text()) if (rec / f"planet_{n}.json").is_file() else {}
        pvals = pj.get("values") or {}
        _add_val(allow, (vals.get("period") or {}).get("value"), (".5f", ".4f", ".2f", ".6f"))
        _add_val(allow, (vals.get("planet_radius") or {}).get("value"), (".2f", ".1f"))
        for count in (dip_counts(pj) or {}).values():
            _add_val(allow, count, (".0f",))
        tr = (vals.get("transits_used") or {}).get("value")
        if tr is not None:
            _add_val(allow, tr, (".0f",))
            total_tr += tr
        odds = s.get("odds") or {}
        for ok in ("fpp", "alone", "nfpp", "nfpp_with_all_light", "fpp_upper"):
            _add_fpp(allow, odds.get(ok))
        pub = s.get("public_triceratops") or {}
        _add_fpp(allow, pub.get("fpp"))
        _add_fpp(allow, pub.get("nfpp"))
        ex = pub.get("without_excluded_neighbours") or {}
        _add_val(allow, ex.get("excluded"))
        _add_fpp(allow, ex.get("fpp"))
        _add_fpp(allow, ex.get("nfpp"))
        t3 = three_odds(star_dir, n, sv=v_sigs.get(n))
        _add_fpp(allow, t3["public"])
        _add_fpp(allow, t3["gaia"])
        _add_fpp(allow, t3["full"])
        _add_fpp(allow, t3["with_factor"])
        if t3["orbits_only"]:
            allow.add("1.5")
        per_v = (vals.get("period") or {}).get("value")
        for em in exominer_low_scores(star_dir, n, period=per_v):
            _add_val(allow, em["score"], (".2f",))
            allow.add("0.5")

        sv = v_sigs.get(n) or {}
        rules = sv.get("rules") or []
        _add_val(allow, len(rules))
        _add_val(allow, sum(1 for r in rules if r.get("state") == "HOLDS"))
        wp = (sv.get("odds") or {}).get("wrong_period")
        _add_fpp(allow, wp)
        # starfolder._why_points prints the probability itself, to two significant digits.
        if wp is not None and (vals.get("period") or {}).get("wrong_period") == wp:
            allow.add(_norm_num(f"{wp:.2g}"))
        for sw in sv.get("switched_off") or []:
            _add_fpp(allow, sw.get("fpp"))
            _add_fpp(allow, sw.get("nfpp"))
        exam = s.get("exam") or {}
        if exam.get("name"):
            _add_val(allow, exam.get("stars"))
            _add_val(allow, exam.get("stars_wrong"))
            _add_val(allow, exam.get("stars_released"))
            if exam.get("most_wrong") is not None:
                mw = 100 * exam["most_wrong"]
                allow.add(f"{mw:.0f}" if mw >= 10 else f"{mw:.2g}")
                _add_fpp(allow, exam.get("most_wrong"))
        # Numbers verbatim in withdrawal reasons or change notes
        if s.get("status") and s["status"].get("why"):
            for m in re.finditer(r"\d+(?:\.\d+)?", str(s["status"]["why"])):
                allow.add(m.group(0))
        if any(r.get("rule") == "the dip is not instrumental noise" for r in rules):
            import kepler_noise as _kn
            sigs_doc = json.loads((rec / "signals.json").read_text()) if (rec / "signals.json").is_file() else {}
            dr25_r = _kn.dr25_row(sigs_doc, n, period=per_v)
            fam = verdict.family(rec, n)
            mult = (1 + len(fam["signals"])) if (fam and fam.get("factor") and fam.get("signals")) else 1
            kn_r = _kn.assess(dr25_r, period=per_v, multiplicity=mult)
            if not s.get("status") and kn_r.get("prob_p95") is not None and kn_r["prob_p95"] >= _kn.LIMIT:
                allow.update({"2019", "95", "1"})
                _add_fpp(allow, kn_r["prob_p95"])
            non_gk = _kn.outside_gk_dwarf(star_j)
            if non_gk:
                allow.update({"2019", "3900", "6000", "3.8"})
                _add_val(allow, non_gk.get("teff"), (".0f",))
                _add_val(allow, non_gk.get("logg"), (".2f",))
        if include_rules_detail:
            for k, vobj in pvals.items():
                if isinstance(vobj, dict):
                    for part in ("value", "err_plus", "err_minus"):
                        xv = vobj.get(part)
                        if isinstance(xv, (int, float)) and not isinstance(xv, bool) and math.isfinite(xv):
                            for f in (".0f", ".1f", ".2f", ".3f", ".4f", ".5f", ".6f", ".7f", ".8f"):
                                allow.add(_norm_num(f"{abs(xv):{f}}"))
            for r in rules:
                for field in (r.get("why"), r.get("rule"), (r.get("source") or {}).get("place"), (r.get("source") or {}).get("paper")):
                    if field:
                        for m in re.finditer(r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", str(field)):
                            allow.add(m.group(0))
            alone_r = [x for x in (sv.get("switched_off") or []) if x.get("kind") == "rule"]
            turn_r = [x for x in alone_r if x.get("changes")]
            _add_val(allow, len(alone_r) - len(turn_r))
            for sw in sv.get("switched_off") or []:
                for field in (sw.get("off"), sw.get("why")):
                    if field:
                        for m in re.finditer(r"\d+(?:\.\d+)?", str(field)):
                            allow.add(m.group(0))
            allow.update(re.findall(r"\d+(?:\.\d+)?", giant_exam([s.get("exam") for s in sigs])))
            for tline in how.get("tested") or []:
                for m in re.finditer(r"\d+(?:\.\d+)?", str(tline)):
                    allow.add(m.group(0))
            if any(r.get("rule") == "the dip is not instrumental noise" for r in rules):
                allow.update({"51", "346", "0.01", "12", "100", "15", "2019"})
            for k, vobj in (star_j.get("values") or {}).items():
                if isinstance(vobj, dict):
                    for part in ("value", "err_plus", "err_minus"):
                        xv = vobj.get(part)
                        if isinstance(xv, (int, float)) and not isinstance(xv, bool) and math.isfinite(xv):
                            for f in (".0f", ".1f", ".2f", ".3f", ".4f"):
                                allow.add(_norm_num(f"{abs(xv):{f}}"))
    for ch in doc.get("changes") or []:
        if ch.get("why"):
            for m in re.finditer(r"\d+(?:\.\d+)?", str(ch["why"])):
                allow.add(m.group(0))
    if total_tr > 0:
        _add_val(allow, total_tr, (".0f",))
    return allow


_CSV_TEXT_COLS = {
    "planet", "object_name", "other_names", "identifiers", "star",
    "exam", "first_listed_by", "first_listing_state", *first_evidence.DETAILS, "status", "batch", "folder", "zenodo_doi",
}


CREDIT_WHY = "corrected who first listed the signal"


def _credit_corrected(star):
    f = Path(star) / "record/status.json"
    # Frozen records used the other word order. Only these explicit
    # corrections let a historical batch retain its original attribution.
    reasons = (CREDIT_WHY, "corrected who listed the signal first")
    return f.is_file() and any(set(str(c.get("why")).split("; ")) & set(reasons) for c in json.loads(f.read_text()).get("changes") or [])


def _own_batch(repo, by_planet, star_to_batch):
    """{planet: its batch}: the last batch of its star; where that batch brought the star another planet, the ones told before keep the batch that told them first."""
    told = {}
    for b in sorted((Path(repo) / "batches").glob("batch-*"), key=lambda b: -int(b.name.split("-")[-1])):
        for f in b.glob("planets*.csv"):
            with f.open(newline="") as fh:
                told.update({x["planet"]: b.name for x in csv.DictReader(fh) if x.get("status") == "validated"})
    since, left = {}, set()    # a star that a batch only takes a planet from gives it no planet
    for line in (Path(repo) / "log.jsonl").read_text().splitlines() if (Path(repo) / "log.jsonl").is_file() else ():
        r = json.loads(line)
        if r.get("what") == "batch":
            for star in r.get("stars") or ():
                (left.add if since.get(star) == {"withdrawn"} else left.discard)(star)
            since = {}
        elif r.get("what") in ("added", "replaced", "withdrawn") and not r.get("doubts_only"):
            since.setdefault(r.get("star"), set()).add(r["what"])
    gains = {ref["star"] for p, ref in by_planet.items() if ref["star"] in star_to_batch and ref["status"] == "validated" and told.get(p, star_to_batch[ref["star"]]) == star_to_batch[ref["star"]]}
    return {p: told.get(p, star_to_batch[ref["star"]]) if (ref["star"] in gains or ref["star"] in left) and ref["status"] == "validated" else star_to_batch[ref["star"]] for p, ref in by_planet.items() if ref["star"] in star_to_batch}


DECIDING = "Deciding FPP and Deciding NFPP were held against the limits: they count a companion that the star may have and the light of each neighbour."


def decided_by_another(rows):
    """Does a number other than the one shown as FPP or NFPP decide for any of these planets, to the digits that the pages print? Only then do their tables need two more columns."""
    return any(r.get(f"{k}_held_against_limit") is not None and fmt_pct_cell(r[f"{k}_held_against_limit"]) != fmt_pct_cell(r[k]) for r in rows for k in ("fpp", "nfpp"))


def _check_held(held_, sv, label, errs):
    """Is the number that a table shows as held against a limit the one in the verdict file? The words of its rules are read here anew, by no code that makes the tables. They leave out the NFPP where a companion is weighed in."""
    words = lambda start: next((r.get("why") or "" for r in sv.get("rules") or [] if r["rule"].startswith(start)), "")
    told = lambda text: [float(x.rstrip(".")) for x in re.findall(r"(?:^|the chance of another cause is |both cases together give )(\d[\d.]*(?:e-?\d+)?)", text)]
    pair = told(words("the star shows no sign of a companion").partition("With a companion taken for certain")[2])[-1:]
    want = dict(fpp=max([*told(words("the chance of another cause is below"))[:1], *pair], default=None), nfpp=None if pair else next(iter(told(words("the part of known neighbours is below"))), None))
    for k, x in want.items():
        if x is not None and (held_.get(k) is None or f"{held_[k]:.2g}" != f"{x:.2g}"):
            errs.append(f"{label}: {k.upper()} {held_.get(k)} is not the number held against the limit in the verdict file ({x:g})")


def _check_csv_against_records(csv_path, by_planet, errs, label, *, expected_planets=None, expected_status=None, expected_batch=None, expected_doi=None, known_batches=()):
    """Verify EVERY column (numeric, identifier, and metadata/text) of catalog.csv or planets*.csv against star records.
    Rejects blank numeric/ID/status/folder cells where the record has a value, wrong .12g floats,
    corrupted text columns (other_names, identifiers, star, exam, first_listed_by, zenodo_doi), or missing/dup rows."""
    col_map = {
        "ra_deg": "ra_deg",
        "dec_deg": "dec_deg",
        "tess_mag": "tess_mag",
        "period_days": "period",
        "period_plus": "period_plus",
        "period_minus": "period_minus",
        "transit_bjd_tdb": "epoch",
        "transit_plus": "epoch_plus",
        "transit_minus": "epoch_minus",
        "duration_hours": "duration",
        "depth_ppm": "depth",
        "radius_earth": "radius",
        "radius_plus": "radius_plus",
        "radius_minus": "radius_minus",
        "temperature_k": "temperature",
        "transits": "transits",
        "distance_pc": "distance",
        "fpp": "fpp",
        "fpp_without_other_planets": "alone",
        "nfpp": "nfpp",
        "fpp_held_against_limit": "fpp_held_against_limit",
        "nfpp_held_against_limit": "nfpp_held_against_limit",
        "fpp_public_triceratops": "pub_fpp",
        "nfpp_public_triceratops": "pub_nfpp",
    }
    id_map = {"tic": "tic", "gaia_dr4": "gaia_dr4"}
    text_map = {
        "other_names": "other_names",
        "identifiers": "identifiers",
        "star": "star_names",
        "exam": "exam_name",
        "first_listed_by": "first_listed_by",
        "first_listing_state": "first_listing_state",
        **{k:k for k in first_evidence.DETAILS},
    }
    seen_planets = set()
    with Path(csv_path).open(newline="") as fh:
        rdr = csv.DictReader(fh)
        cols = rdr.fieldnames or []
        for row in rdr:
            pname = row.get("object_name") or row.get("planet")
            ref = by_planet.get(pname)
            if not ref:
                errs.append(f"{label}: unknown planet {pname!r}")
                continue
            if pname in seen_planets:
                errs.append(f"{label}: duplicate planet row {pname!r}")
            seen_planets.add(pname)
            for col in cols:
                val_s = row.get(col)
                if col in col_map:
                    key = col_map[col]
                    if val_s in ("", None):
                        if ref.get(key) is not None:
                            errs.append(f"{label}: {pname} {col} is blank but record has {ref[key]!r}")
                        continue
                    if ref.get(key) is None:
                        errs.append(f"{label}: {pname} {col} has {val_s!r} but record has None")
                        continue
                    try:
                        got = float(val_s)
                    except ValueError:
                        errs.append(f"{label}: {pname} {col} is non-numeric ({val_s!r})")
                        continue
                    if isinstance(ref[key], float):
                        if val_s != f"{ref[key]:.12g}" and got != ref[key]:
                            errs.append(f"{label}: {pname} {col} {val_s!r} != {ref[key]:.12g}")
                    elif got != ref[key]:
                        errs.append(f"{label}: {pname} {col} {got} != {ref[key]}")
                elif col in id_map:
                    want = "" if ref.get(id_map[col]) is None else str(ref[id_map[col]])
                    if str(val_s or "").strip() != want:
                        errs.append(f"{label}: {pname} {col} {val_s!r} != {want!r}")
                elif col in text_map:
                    want = "" if ref.get(text_map[col]) is None else str(ref[text_map[col]])
                    # the sealed table of a batch keeps what was said on its day; the star's own page tells the correction
                    late_credit = col.startswith("first_list") and isinstance(expected_batch, str) and _credit_corrected(Path(csv_path).parents[2] / ref["folder"])
                    if str(val_s or "") != want and not late_credit:
                        errs.append(f"{label}: {pname} {col} {val_s!r} != {want!r}")
                elif col == "zenodo_doi":
                    if expected_doi is not None:
                        if str(val_s or "") != str(expected_doi):
                            errs.append(f"{label}: {pname} zenodo_doi {val_s!r} != {expected_doi!r}")
                    elif val_s and not re.fullmatch(r"10\.\d{4,9}/[A-Za-z0-9._;()\-/]+", str(val_s)):
                        errs.append(f"{label}: {pname} invalid zenodo_doi {val_s!r}")
                elif col == "status":
                    want_st = expected_status.get(pname, ref["status"]) if expected_status is not None else ref["status"]
                    if str(val_s or "") != want_st:
                        errs.append(f"{label}: {pname} status {val_s!r} != {want_st!r}")
                elif col == "batch":
                    if isinstance(expected_batch, dict) and pname in expected_batch:
                        if str(val_s or "") != expected_batch[pname]:
                            errs.append(f"{label}: {pname} batch {val_s!r} != {expected_batch[pname]!r}")
                    elif isinstance(expected_batch, str):
                        if str(val_s or "") != expected_batch:
                            errs.append(f"{label}: {pname} batch {val_s!r} != {expected_batch!r}")
                    elif val_s and known_batches and val_s not in known_batches:
                        errs.append(f"{label}: {pname} unknown batch {val_s!r}")
                elif col == "folder":
                    if str(val_s or "") != ref["folder"]:
                        errs.append(f"{label}: {pname} folder {val_s!r} != {ref['folder']!r}")
                elif col == "first_doi":
                    if str(val_s or "") != (ref.get("first_doi") or ""):
                        errs.append(f"{label}: {pname} first_doi {val_s!r} != {ref.get('first_doi')!r}")
                elif col not in _CSV_TEXT_COLS:
                    if re.search(r"\d", str(val_s or "")):
                        errs.append(f"{label}: {pname} unverified numeric column {col}={val_s!r}")
    if expected_planets is not None:
        missing = sorted(set(expected_planets) - seen_planets)
        if missing:
            errs.append(f"{label}: missing planet row(s): {', '.join(missing[:5])}")


_SIMBAD_SILENT_RE = re.compile(r"^SIMBAD \(.+\), so names that only SIMBAD knows are missing$")


def _record_star_names(who):
    """Independently compute every star name from record/identity.json, plus whether SIMBAD was silent."""
    who = who or {}
    silent = any(c.get("state") != "OK" and bool(_SIMBAD_SILENT_RE.fullmatch(c.get("why") or "")) for c in who.get("checks") or [])
    first = [f"TIC {who['tic']}"] if who.get("tic") else []
    listed = [str(n["name"] if isinstance(n, dict) else n).strip() for n in who.get("names") or []]
    extra = [
        *([str(who["name"]).strip()] if who.get("name") else []),
        *(f"KIC {x}" for x in (who.get("kic") or []) if x),
        *(f"EPIC {x}" for x in (who.get("epic") or []) if x),
        *([f"Gaia DR3 {who['gaia_dr3_source_id']}"] if who.get("gaia_dr3_source_id") else []),
        *([f"Gaia DR4 {who['gaia_dr4_source_id']}"] if who.get("gaia_dr4_source_id") else []),
    ]
    return list(dict.fromkeys(x for x in (*first, *listed, *extra) if x)), silent


def _record_light_dois(repo, rows, errs, star_infos=None):
    """Independently derive light-curve and pixel DOIs from record/data.json and verify *_light-curve-files.csv agrees."""
    out = []
    seen_folders = {}
    for r in rows:
        seen_folders.setdefault(r["folder"], r.get("star"))
    for folder_rel, star_name in seen_folders.items():
        star_dir = Path(repo) / folder_rel
        dat_j = ((star_infos or {}).get(star_name) or {}).get("dat_j")
        if dat_j is None:
            dp = star_dir / "record/data.json"
            dat_j = json.loads(dp.read_text()) if dp.is_file() else {}
        rec_files = [f for f in (dat_j.get("files") or []) if not f.get("error")]
        rec_rows = [(str(f.get("name") or ""), str(f.get("maker") or ""), str(f.get("what") or "")) for f in rec_files]
        if not rec_rows:
            errs.append(f"zenodo_metadata.json: {folder_rel}/record/data.json has no light files")
        for _, maker, what in rec_rows:
            key = (maker, what)
            if key not in _ZENODO_LIGHT:
                errs.append(f"zenodo_metadata.json: unknown light maker/type {key!r} in {folder_rel}/record/data.json")
            else:
                out.append(_ZENODO_LIGHT[key])
        csv_rows = []
        for csv_p in sorted(star_dir.glob("*_light-curve-files.csv")):
            with csv_p.open(newline="") as fh:
                for row in csv.DictReader(fh):
                    csv_rows.append((row.get("file", ""), row.get("made_by", ""), row.get("what", "")))
        if csv_rows != rec_rows:
            errs.append(f"zenodo_metadata.json: {folder_rel} *_light-curve-files.csv disagrees with record/data.json")
    return sorted(set(out))


def _display_star_names(names, cat=None, who=None):
    """Exact mirror of starfolder.display_names so README.md/RULES.md identifier lines verify verbatim."""
    cat, who = cat or {}, who or {}
    dr3_cat = str(((cat.get("gaia_dr3") or {}).get("star") or {}).get("source_id") or "").strip()
    dr4_cat = str(((cat.get("gaia_dr4") or {}).get("star") or {}).get("source_id") or "").strip()
    has_cat_gaia = bool(dr3_cat or dr4_cat)
    dr3, dr4 = (dr3_cat, dr4_cat) if has_cat_gaia else (str(who.get("gaia_dr3_source_id") or "").strip(), str(who.get("gaia_dr4_source_id") or "").strip())
    out, merged = [], False
    for nm in names:
        if dr3 and dr4 and dr3 == dr4 and nm in (f"Gaia DR3 {dr3}", f"Gaia DR4 {dr4}"):
            if not merged:
                out.append(f"Gaia DR3 and DR4 {dr3}")
                merged = True
            continue
        if has_cat_gaia and ((nm.startswith("Gaia DR3 ") and not dr3) or (nm.startswith("Gaia DR4 ") and not dr4)):
            continue
        out.append(nm)
    return out


def _check_ai_present(text, ai_src, label, errs, *, is_html=False):
    """Verify Use of AI systems and author-checked text (incl. what the author did not do) stand verbatim."""
    if not isinstance(ai_src, dict):
        return
    sys_s = (ai_src.get("systems") or (DEFAULT_AI_SYSTEMS if ai_src.get("checked_by_author") else "")).strip()
    chk_s = (ai_src.get("checked_by_author") or "").strip()
    if not sys_s and not chk_s:
        return
    norm = _norm_ws(html.unescape(re.sub(r"<[^>]+>", " ", text)) if is_html else text)
    if sys_s and _norm_ws(sys_s) not in norm:
        errs.append(f"{label}: Use of AI systems text mismatch")
    if chk_s and _norm_ws(chk_s) not in norm:
        errs.append(f"{label}: author-checked statement mismatch (expected {chk_s[:80]!r})")


def _svg_texts(svg_str):
    """Extract all visible <title> and <text> contents from an SVG string (including every axis tick number)."""
    return [html.unescape(m).strip() for m in re.findall(r"<(?:title|text)\b[^>]*>(.*?)</(?:title|text)>", str(svg_str), re.S)]


MISSIONS = ("TESS", "Kepler", "K2")


def dip_counts(planet):
    """Count usable events by mission. transits_used covers only the primary mission."""
    rows = planet.get("transits")
    if not isinstance(rows, list):
        return None
    counts, off = {}, [t for t, _, _ in verdict.astray(planet)]
    for row in rows:
        if row.get("state") in ("gap", "half", "dropped", "spoiled", "missing") or any(row is t for t in off):
            continue
        mission = (row.get("sector") or "").partition(" ")[0]
        if row.get("state") != "kept" or mission not in MISSIONS:
            return None
        counts[mission] = counts.get(mission, 0) + 1
    return counts


def astray_words(name, planet, counted):
    """The dips that do not read as deep as the others, or nothing."""
    if bad := verdict.rejected_dips(planet):
        return " ".join(f"Dip {t['n']} of {name} is {t['state']} and does not count as usable." for t in bad)
    off = verdict.astray(planet)
    if not off:
        return ""
    # Each is compared with all others, so with several of them the mean of the others is not one number
    kept = [t for t in planet["transits"] if t.get("state") == "kept" and t.get("depth_err_ppm") and not any(t is x for x, _, _ in off)]
    mean = sum(t["depth_ppm"]/t["depth_err_ppm"]**2 for t in kept)/sum(1/t["depth_err_ppm"]**2 for t in kept) if kept else None
    if len(off) == 1 and mean is not None:
        t = off[0][0]
        says = f"One {'more ' if not counted else ''}dip of {name}, on barycentric Julian day {t['expected_bjd']:.2f}, reads {t['depth_ppm']:,.0f} ± {t['depth_err_ppm']:,.0f} parts per million where the others give {mean:,.0f}".replace("reads -", "reads −")
    else:
        says = f"{len(off)} {'more ' if not counted else ''}dips of {name} do not read as deep as the others"
    return says+(". Something else may overlap it, or the dip may be missing." if len(off) == 1 else ", so something else lies on them or they are missing.")+("" if counted else f" I do not count {'it' if len(off) == 1 else 'them'} as usable.")


def burst_words(planets):
    """Plain sentence(s) when K2 cadences were left out for whole-field background bursts."""
    seen = []
    for p in planets.values():
        for c in (p or {}).get("checks") or ():
            if c.get("what") == "background bursts in K2":
                s = ((c.get("measured") or {}).get("sentence") or "").strip()
                if s and s not in seen:
                    seen.append(s)
    return " ".join(seen)


def dip_point(sigs, planets, light):
    """The dips by telescope, and then every dip that is not like the others."""
    looked = [m for m in MISSIONS if m in " ".join(light or ())]
    by = [dip_counts(planets[s["number"]]) for s in sigs]
    counted = bool(looked) and all(c and set(c) == set(looked) for c in by)    # the compact claim gives the number of dips in the fit, these among them
    return " ".join(x for x in (dip_count_point(sigs, planets, light), *(astray_words(s["name"], planets[s["number"]], counted) for s in sigs), burst_words(planets)) if x)


def dip_count_point(sigs, planets, light):
    """Keep the compact shared claim only when every mission contributed to every signal."""
    looked = [m for m in MISSIONS if m in " ".join(light or ())]
    counts = [dip_counts(planets[s["number"]]) for s in sigs]
    periods = [verdict.number(s, "period") for s in sigs]
    if not looked or any(not c or set(c) != set(looked) for c in counts):
        lines = []
        for s, per, by in zip(sigs, periods, counts):
            name = s["name"]
            if by is None:
                lines.append(f"The record does not identify which telescopes recorded usable dips of {name}.")
                continue
            if not by:
                lines.append(f"The record lists no usable dips of {name}.")
                continue
            parts = []
            for m in MISSIONS:
                if m in by:
                    n = by[m]
                    number = {1: "one", 2: "two", 3: "three"}.get(n, str(n))
                    parts.append(f"{m} recorded {number} usable {'dip' if n == 1 else 'dips'}")
            period = f" (period {per:.5f} days)" if per else ""
            # A period need not be the gap between successive *usable* dips.
            off = [t for t, _, _ in verdict.astray(planets[s["number"]])]
            cycles = [t.get("n") for t in planets[s["number"]]["transits"] if t["state"] == "kept" and not any(t is x for x in off)]
            consecutive = len(cycles) > 1 and all(isinstance(k, int) for k in cycles) and all(
                b == a + 1 for a, b in zip(cycles, cycles[1:]))
            if len(sigs) == len(parts) == 1 and consecutive and per:
                lines.append(f"{parts[0]} {per:.4f} days apart.")
            else:
                lines.append(f"{_join_names(parts)} for {name}{period}.")
            missing = [m for m in looked if m not in by]
            if missing:
                pronoun = "its" if sum(by.values()) == 1 else "their"
                lines.append(f"{_join_names(missing)} could not show {pronoun} recurrence.")
        return " ".join(lines)

    prefix = f"Public {_join_names(looked)} light curves show "
    trs = [verdict.number(planets[s["number"]], "transits_used") for s in sigs]
    if len(sigs) == 1:
        name, tr, per = sigs[0]["name"], trs[0], periods[0]
        bits = f"{tr:.0f} repeating dips of {name} every {per:.5f} days" if tr and per else f"repeating dips of {name}"
    elif len(sigs) == 2:
        bits = _join_names([f"{tr:.0f} dips of {s['name']} ({per:.5f} days)" if tr and per else s["name"]
                            for s, tr, per in zip(sigs, trs, periods)])
    else:
        pers = [x for x in periods if x is not None]
        span = f", with periods from {min(pers):.5f} to {max(pers):.5f} days" if pers else ""
        total = f"{sum(trs):.0f} " if None not in trs else ""
        bits = f"{total}repeating dips across {len(sigs)} signals{span}"
    return prefix + bits + "."


def check_dips(text, sigs, planets, light):
    """Bind the whole first Why bullet, including the missions and any negative clauses."""
    want = "- " + dip_point(sigs, planets, light)
    bullet = re.search(r"^## Why [^\n]+\n\n([^\n]+)", text, re.M)
    if not bullet or bullet[1] != want:
        return [f"Why bullet 1: expected telescope and dip evidence {want!r}"]
    other = text[:bullet.start(1)] + text[bullet.end(1):]
    if re.search(r"\b(?:TESS|Kepler|K2)\b[^.\n]*?\b(?:show|recorded|saw)\b[^.\n]*?\bdips?\b", other):
        return ["additional telescope claim outside Why bullet 1"]
    return []


def listed_companion_sentence(note):
    """Render one structured entry from record/listed_companions.json into plain sentences."""
    kind = str((note or {}).get("kind") or "").strip()
    need(kind in ("unconfirmed_report", "identified_with_existing"), f"unknown listed_companions kind: {kind!r}")
    inst = str(note.get("instrument") or "").strip()
    need(inst, "listed_companions entry lacks instrument")
    sep = _num_opt(note.get("sep_arcsec"))
    need(sep is not None and sep > 0, "listed_companions entry lacks positive sep_arcsec")
    nfpp = _num_opt(note.get("if_counted_nfpp"))
    need(nfpp is not None and 0.0 <= nfpp <= 1.0, "listed_companions entry lacks valid if_counted_nfpp")
    holds_s = "and the validation would still hold" if note.get("if_counted_holds") else "and the validation would not hold"
    if kind == "unconfirmed_report":
        dmag = _num_opt(note.get("dmag"))
        band = str(note.get("band") or "").strip()
        need(dmag is not None and band, "unconfirmed_report lacks dmag or band")
        method = str(note.get("method") or "").strip()
        prefix = f"One {method} report" if method else "One report"
        day_raw = str(note.get("date") or "").strip()
        if day_raw:
            dt = datetime.date.fromisoformat(day_raw)
            where = f" ({inst}, {dt.day} {dt:%B %Y})"
        else:
            where = f" ({inst})"
        direction = str(note.get("direction") or "").strip()
        dir_s = f" {direction}" if direction else ""
        sig_s = ", without a stated significance" if note.get("significance_stated") is False else ""
        parts = [f"{prefix}{where} lists a star {sep:.2f} arcsec{dir_s}, {dmag:.1f} mag fainter in {band}{sig_s}."]
        cats = [str(c).strip() for c in (note.get("catalogues_checked") or ()) if str(c).strip()]
        if cats:
            verb = "lists" if len(cats) == 1 else "list"
            other = note.get("other_side_star") or {}
            other_band = str(other.get("band") or "").strip()
            other_mag = _num_opt(other.get("mag"))
            other_s = f", although the catalogue has a fainter one ({other_band} {other_mag:.1f}) on the other side" if (other_band and other_mag is not None) else ""
            parts.append(f"{_join_names(cats)} {verb} no star there{other_s}.")
        parts.append("I did not count it.")
        parts.append(f"If it were real, nearby false-positive probability (NFPP) would be {nfpp:.2g} {holds_s}.")
        return " ".join(parts)
    matched = str(note.get("matched_id") or "").strip()
    need(matched, "identified_with_existing lacks matched_id")
    ex_by = str(note.get("in_odds_and_excluded_by") or "").strip()
    clause = f", which was already in the odds and excluded by the {ex_by}" if ex_by else ", which was already in the odds"
    return (
        f"{inst} lists a star at {sep:.1f} arcsec. "
        f"I identify it with {matched}{clause}. "
        f"If it were a second star, nearby false-positive probability (NFPP) would be {nfpp:.2g} {holds_s}."
    )


def counted_companions(rec, n):
    """The stars that a published image shows and no star catalogue of the odds holds, as the odds of signal n counted them (fpp_NN.json, companions.json)."""
    odds, given = rec/f"fpp_{n}.json", rec/"companions.json"
    if not odds.is_file() or not given.is_file():
        return []
    listed = json.loads(odds.read_text()).get("listed_companions") or {}
    rows = {str(x.get("row")): x for group in json.loads(given.read_text()).get("companions") or () for x in group}
    out = []
    for c in listed.get("components") or ():
        if c.get("catalogued"):
            continue
        known = [rows[r] for r in c.get("rows") or () if r in rows and rows[r].get("source") != "ExoFOP"]
        seen = next((x for x in known if x.get("dmag") is not None), known[0] if known else None)
        need(seen, f"listed companion {c.get('id')} of signal {n} has no published row")    # an upload that nobody published is not shown before its owner was asked
        out.append(dict(sep=float(c["sep_arcsec"]), dmag=None if seen["dmag"] is None else float(seen["dmag"]), band=str(seen["band"]), address=str(seen["address"]),
                        excluded=c.get("excluded"), host=c.get("host_exclusion"), pixel=c.get("pixel"), place=c.get("pixel_reason")))
    return out


def counted_companion_sentences(star_or_rec, good=None):
    """One note for each star that was added to the odds from a published image."""
    rec, out = _rec_of(star_or_rec), []
    numbers = [s["number"] for s in good] if good is not None else sorted(p.stem[4:] for p in rec.glob("fpp_[0-9][0-9].json"))
    for n in numbers:
        for c in counted_companions(rec, n):
            if c["excluded"]:
                how = "Gaia sees no star there, although it should, so I did not count it."
            elif c["host"]:
                how = "The check of the neighbours already excludes it as the source of the dips."
            elif c["pixel"] is not None and c["pixel"] < 1:
                how = f"I added it to the odds as a possible source. The measured place of the lost light argues against it (relative weight {c['pixel']:.2g})."
            else:
                how = "I added it to the odds as a possible source, with full weight."
            faint = "" if c["dmag"] is None else f", {c['dmag']:.1f} mag fainter in {c['band']}"
            sent = f"One list names a star {c['sep']:.2f} arcsec away{faint} ([source]({c['address']})). {how}"
            out.append(f"For .{n}: {sent}" if len(numbers) > 1 else sent)
    return out


def listed_companion_sentences(star_or_rec, good=None):
    """Return rendered plain-language notes from record/listed_companions.json for active signals of a star."""
    rec = _rec_of(star_or_rec)
    p = rec / "listed_companions.json"
    out = [f"{w}." for w in companion_numbers.pair_words(rec)] + counted_companion_sentences(rec, good)
    if not p.is_file():
        return out
    doc = json.loads(p.read_text())
    active = {s["number"] for s in good} if good is not None else None
    many = good is not None and len(good) > 1
    for note in doc.get("companions") or ():
        sig = str(note.get("signal") or "").zfill(2) if note.get("signal") else ""
        if active is not None and sig and sig not in active:
            continue
        sent = listed_companion_sentence(note)
        if many and sig:
            sent = f"For .{sig}: {sent}"
        out.append(sent)
    return out


def check_star_dips(star):
    """Also check older program versions and incremental findings checks."""
    rec = star / "record"
    def read(name):
        return json.loads((rec / name).read_text())
    try:
        name = read("identity.json")["name"]
        planets = {n: read(f"planet_{n}.json") for n in read("verdict.json")["signals"]}
        sigs = [dict(number=n, name=f"{name}.{n}", values=p["values"]) for n, p in planets.items()]
        return check_dips((star / "README.md").read_text(), sigs, planets, read("how.json").get("light"))
    except (KeyError, OSError, ValueError, TypeError, AttributeError) as exc:
        return [f"cannot check telescope and dip evidence: {exc}"]


def _check_star_prose(star, info, readme, rules_md, errs, *, about=None):
    """Fact-bind every visible number, identifier, citation, and href in stars/STAR/README.md and RULES.md."""
    doc, v_sigs, how, who, star_j, cat_j = info["doc"], info["v_sigs"], info["how"], info["who"], info["star_j"], info["cat_j"]
    sigs = doc.get("signals") or []
    good = [s for s in sigs if not s.get("status")]
    gone = [s for s in sigs if s.get("status")]
    ver, day, what_changed = _star_version_info(how, doc)
    v_prog = (doc.get("programs") or {}).get("folder") or (how.get("programs") or {}).get("folder") or ""
    P = {s["number"]: (json.loads((star / "record" / f"planet_{s['number']}.json").read_text()) if (star / "record" / f"planet_{s['number']}.json").is_file() else {}) for s in sigs}
    gv = lambda d_, k, part="value": ((d_.get("values") or {}).get(k) or {}).get(part)
    shown_names = _display_star_names(doc.get("names") or [], cat_j, who)

    # --- README.md structural checks ---
    if readme:
        r_lbl = f"stars/{star.name}/README.md"
        first_ln = readme.splitlines()[0].strip() if readme.splitlines() else ""
        want_title = how.get("title") or doc.get("title") or ""
        if gone and "WITHDRAWN" not in want_title.upper():
            want_title = f"WITHDRAWN ({', '.join(s['name'] for s in gone)}): {want_title}"
        if want_title and first_ln != f"# {want_title}":
            errs.append(f"{r_lbl}: heading {first_ln!r} != '# {want_title}'")
        # Intro counts and distance
        dist_v = gv(star_j, "star_distance")
        if dist_v is not None and f"{dist_v:.0f} parsecs away" not in readme:
            errs.append(f"{r_lbl}: intro missing distance '{dist_v:.0f} parsecs away'")
        if good and not gone and len(good) > 1:
            if f"has {len(good)} statistically validated planets" not in readme:
                errs.append(f"{r_lbl}: intro missing 'has {len(good)} statistically validated planets'")
        elif good and gone:
            want_intro = f"has {len(good)} statistically validated {'planet' if len(good) == 1 else 'planets'} and {len(gone)} withdrawn"
            if want_intro not in readme:
                errs.append(f"{r_lbl}: intro missing {want_intro!r}")
        # Withdrawal / change dates
        for s in gone:
            w_line = f"> **{s['name']} was {s['status']['what']} on {s['status']['at']}.**"
            if w_line not in readme:
                errs.append(f"{r_lbl}: missing withdrawal banner {w_line!r}")
        for c in doc.get("changes") or []:
            want_c = f"> Updated on {c['at']}: {_single(c['why']).rstrip('.')}."
            if want_c not in readme:
                errs.append(f"{r_lbl}: missing update banner {want_c!r}")
        # SVG alt periods & exact image filenames (N13)
        for s in sigs:
            per = gv(s, "period")
            fstem = _file_of(who["name"], s["number"]) if who.get("name") else ""
            if per is not None and fstem:
                want_alt = f"![Folded light and single transits of {s['name']}, period {per:.5f} days]({fstem}_transit.svg)"
                if want_alt not in readme:
                    errs.append(f"{r_lbl}: SVG alt/link mismatch for {s['name']}")
        # Who found it: searched count & date + per-signal listed_first date
        po_j_chk = info.get("prior_old_j") or {}
        pnew_j_chk = json.loads((star / "record/prior.json").read_text()) if (star / "record/prior.json").is_file() else {}
        has_pnew_chk = bool(pnew_j_chk.get("sources"))
        has_pold_chk = verdict.is_prior_old(po_j_chk)
        if has_pold_chk and not has_pnew_chk:
            want_po = "Earlier work was searched on "
            if want_po not in readme:
                errs.append(f"{r_lbl}: missing prior_old sentence {want_po!r}")
        else:
            search_day = (pnew_j_chk.get("made_utc") or "")[:10] or next((s.get("earlier_work_searched") for s in sigs if s.get("earlier_work_searched")), "an unknown day")
            if how.get("searched") is not None:
                want_search = f"A search of {how['searched']} public lists and archives on {search_day}"
                if want_search not in readme:
                    errs.append(f"{r_lbl}: missing prior-search sentence {want_search!r}")
        if any(s.get("previous_publication") for s in good) and not gone:
            if "not a new discovery" not in readme and "nothing here is a new discovery" not in readme:
                errs.append(f"{r_lbl}: remeasured star page missing 'not a new discovery' statement in top lines")
        for s in sigs:
            po_s = s.get("previous_publication")
            if po_s:
                want_prev = f"- {s['name']}: first published on {po_s['first_published']}, [{po_s['doi']}]({po_s['url']}); measured again with the current program."
                if want_prev not in readme:
                    errs.append(f"{r_lbl}: missing first-publication line for {s['name']}")
        fl_doc = json.loads((star / "record/first_lister.json").read_text()) if (star / "record/first_lister.json").is_file() else {}
        for s in sigs:
            lf = s.get("listed_first") or {}
            if "first_evidence" in how["signals"][s["number"]]:
                try:
                    first_evidence.verify(star, s["name"], s["number"], lf)
                except (KeyError, OSError, TypeError, ValueError) as exc:
                    errs.append(f"{r_lbl}: {exc}")
                continue
            lf_state = lf.get("state")
            if lf_state == first_lister.UNKNOWN:
                errs.append(f"{r_lbl}: first lister is UNKNOWN for {s['name']} ({lf.get('question') or lf.get('reason') or 'unresolved'})")
                continue
            who_l = clean_listed_by(lf.get("who"))
            if who_l:
                when = f" on {lf['when']}" if lf.get("when") and str(lf["when"]) not in who_l else ""
                want_lf = f"- {s['name']} was first listed by "
                if want_lf not in first_evidence.unscoped(readme) or (when and f"{when}." not in readme):
                    errs.append(f"{r_lbl}: listed_first mismatch for {s['name']}")
                if lf.get("who") and re.search(r"\d", who_l) and who_l.replace("ExoFOP", "") and (who_l not in readme and who_l.replace("ExoFOP", "the Exoplanet Follow-up Observing Program (ExoFOP)", 1) not in readme):
                    errs.append(f"{r_lbl}: listed_first source mismatch for {s['name']}")
                if f"- {s['name']} was not in any public candidate list I searched." in readme:
                    errs.append(f"{r_lbl}: {s['name']} has listed_first={who_l!r} but page claims it was not in any public candidate list")
            else:
                sig_fl = (fl_doc.get("signals") or {}).get(s["number"]) or {}
                ok_nb, why_nb = first_lister.valid_nobody_proof(sig_fl.get("proof"))
                if lf_state != first_lister.NOBODY or sig_fl.get("state") != first_lister.NOBODY or not ok_nb:
                    errs.append(f"{r_lbl}: {s['name']} is unlisted without state=NOBODY and valid record/first_lister.json proof ({why_nb})")
                elif f"- {s['name']} was not in any public candidate list I searched." not in readme:
                    errs.append(f"{r_lbl}: missing unlisted bullet for {s['name']}")
        dip_errors = check_dips(readme, sigs, P, how.get("light"))
        errs.extend(f"{r_lbl}: {err}" for err in dip_errors)
        if not dip_errors:
            info["verified_dips"] = "- " + dip_point(sigs, P, how.get("light"))
        # Why bullet 2: exact exam counts (accept new clean label or historical sealed format)
        exam = small_exam(sigs)
        if (giants := giant_point(sigs)) and readme.count(f"- {giants}\n") != 1:
            errs.append(f"{r_lbl}: missing or changed line on the exam of giants")
        if exam and exam.get("stars_released") is None:
            if exam_summary(exam) not in readme:
                errs.append(f"{r_lbl}: missing blind test summary")
        elif exam:
            want_ex = exam_periods(exam)
            old_ex = f"In a blind test with planted planets ({exam['name']}), {exam['stars_wrong']} of {exam['stars_released']} recovered periods were wrong."
            if want_ex not in readme and old_ex not in readme:
                errs.append(f"{r_lbl}: Why bullet 2 missing {want_ex!r}")
        # Why bullet 4: exact FPP span and rule count
        fpps = [(v_sigs.get(s["number"]) or {}).get("odds", {}).get("used") for s in sigs]
        fpp_span = _fmt_val_list(fpps)
        rules_lists = [(v_sigs.get(s["number"]) or {}).get("rules") or [] for s in sigs]
        n_rules = len(rules_lists[0]) if rules_lists else 0
        all_hold = bool(rules_lists) and all(r.get("state") == "HOLDS" for rl in rules_lists for r in rl)
        hold_word = "passed before withdrawal" if not good else "pass"
        want_b4 = f"TRICERATOPS (a statistical validation program) estimates a false-positive probability of {fpp_span}."
        if want_b4 not in readme:
            errs.append(f"{r_lbl}: Why bullet 4 missing {want_b4!r}")
        if all_hold and n_rules:
            want_rc = f"All {n_rules} validation rules {hold_word} ([RULES.md](RULES.md))."
            if want_rc not in readme:
                errs.append(f"{r_lbl}: Why bullet 4 missing {want_rc!r}")
        # Why bullet 5: exact switched_off point
        sw_pt = switched_off_point_star(sigs, v_sigs, good)
        if sw_pt and f"- {sw_pt}" not in readme:
            errs.append(f"{r_lbl}: Why bullet 5 missing {sw_pt!r}")
        # orbits.py unpublished-step sentence & ExoMiner++ low-score sentence
        orb_pls = orbits_only_star(star, good)
        if orb_pls:
            want_orb = orbits_sentence_star(orb_pls)
            old_orb = f"{_join_names(orb_pls)} {'passes' if len(orb_pls) == 1 else 'pass'} below 1.5 percent only through an unpublished Gaia astrometry step (orbits.py)."  # as batch 1 was published
            if want_orb not in readme and old_orb not in readme:
                errs.append(f"{r_lbl}: missing orbits.py sentence {want_orb!r}")
        for s in good:
            per_s = gv(s, "period")
            for em in exominer_low_scores(star, s["number"], period=per_s):
                want_em = exominer_sentence(s["name"], em["score"])
                if want_em not in readme:
                    errs.append(f"{r_lbl}: missing ExoMiner++ low-score sentence {want_em!r}")
        import source_sentences
        # A page an older program published names a companion found later in its findings, checked above word for word.
        for lc_sent in () if source_sentences.seal(star/"record") else listed_companion_sentences(star, good):
            if f"- {lc_sent}" not in readme:
                errs.append(f"{r_lbl}: missing listed companion note {lc_sent!r}")
        # Exact Star identifiers line (catches N12: Gaia DR3 and DR4 -> Gaia DR2!)
        if shown_names:
            want_id_line = f"- Star identifiers: {', '.join(shown_names[:5])}."
            if want_id_line not in readme:
                errs.append(f"{r_lbl}: Star identifiers line mismatch (expected {want_id_line!r})")
        # Exact Markdown file link hrefs (catches N13!)
        stem = star.name
        for want_lnk in (
            f"[{stem}.json]({stem}.json)",
            f"[{stem}_light-curve-files.csv]({stem}_light-curve-files.csv)",
            *([f"[basis.json](../../programs/{v_prog}/src/astronomy/basis.json)", f"[again.py](../../programs/{v_prog}/src/astronomy/again.py)", f"[twice](../../programs/{v_prog}/tools/twice)"] if v_prog else []),
        ):
            if want_lnk not in readme:
                errs.append(f"{r_lbl}: missing link {want_lnk!r}")
        if who.get("name"):
            for s in sigs:
                fstem = _file_of(who["name"], s["number"])
                for fn in (f"[{fstem}_folded-light.csv]({fstem}_folded-light.csv)", f"[{fstem}_transits.csv]({fstem}_transits.csv)"):
                    if fn not in readme:
                        errs.append(f"{r_lbl}: missing file link {fn!r}")
        # Version line (full version + date + what_changed)
        if f"Version {ver}, updated {day}: {what_changed}." not in readme:
            errs.append(f"{r_lbl}: missing 'Version {ver}, updated {day}: {what_changed}.'")
        # Author-checked / Use of AI text verbatim against how.json / about.json
        ai_star = how.get("ai") if isinstance(how.get("ai"), dict) and how["ai"].get("checked_by_author") else ((about or {}).get("ai") if isinstance((about or {}).get("ai"), dict) else None)
        _check_ai_present(readme, ai_star, r_lbl, errs)

    # --- RULES.md structural checks ---
    if rules_md:
        ru_lbl = f"stars/{star.name}/RULES.md"
        num = lambda v, form: "not given" if v is None else f"{v:{form}}"
        t3_star = {s["number"]: three_odds(star, s["number"], sv=v_sigs.get(s["number"])) for s in sigs}
        any_factor = any(has_multi_factor(t3_star[s["number"]]) for s in sigs)
        for s in sigs:
            n, pname = s["number"], s["name"]
            pj = P[n]
            sv = v_sigs.get(n) or {}
            pub = s.get("public_triceratops") or {}
            ex = pub.get("without_excluded_neighbours") or {}
            t3 = t3_star[n]
            want_pub = (
                "not computed" if t3["public"] is None else
                f"FPP {fmt_odds_cell(t3['public'])}, NFPP {fmt_pct_cell(pub.get('nfpp'))}"
                + (f"; without {ex['excluded']} pixel-excluded neighbours FPP {fmt_pct_cell(ex.get('fpp'))}, NFPP {fmt_pct_cell(ex.get('nfpp'))}" if ex.get("excluded") else "")
            )
            want_gaia = fmt_odds_cell(t3["gaia"])
            want_full = fmt_odds_cell(t3["full"])
            want_verdict = s["verdict"].lower() + (f", {s['status']['what']}" if s.get("status") else "")
            want_cells = (
                ("Period (days)", _pm(pj, "period", ".6f")),
                ("Middle of a transit (BJD, TDB)", _pm(pj, "epoch", ".4f")),
                ("Length of the transit (hours)", _pm(pj, "duration", ".2f")),
                ("Depth (parts per million)", _pm(pj, "depth", ".0f")),
                ("Radius (Earth radii)", _pm(pj, "planet_radius", ".2f")),
                ("Size of the orbit (AU)", _pm(pj, "orbit_au", ".4f")),
                ("Equilibrium temperature, no reflection (K)", _pm(pj, "temperature", ".0f")),
                ("Transits measured", num(gv(pj, "transits_used"), ".0f")),
                ("Public TRICERATOPS alone (FPP)", want_pub),
                ("With Gaia published limits (FPP)", want_gaia),
                ("With all additions (FPP)", want_full),
                *( (("With the factor for several planets (FPP)", fmt_odds_cell(t3["with_factor"]) if has_multi_factor(t3) else "same"),) if any_factor else () ),
                ("Part of known neighbours in it (NFPP)", fmt_pct_cell((s.get("odds") or {}).get("nfpp"))),
                ("The rules say", want_verdict),
            )
            for rlabel, wcell in want_cells:
                got_c = _rules_row_cell(rules_md, rlabel, pname)
                if got_c != wcell:
                    errs.append(f"{ru_lbl}: {pname} {rlabel} {got_c!r} != {wcell!r}")
            # Switched-off table rows per signal (scoped to Signal NN's own section; only worked-out entries are printed!)
            sw_list = [x for x in (sv.get("switched_off") or []) if worked_out_switch(x)]
            if sw_list:
                sig_hdr = f"**Signal {n}: {sv.get('verdict', '').lower()}**"
                if sig_hdr not in rules_md:
                    errs.append(f"{ru_lbl}: missing switched_off header {sig_hdr!r}")
                sig_sec = rules_md.split(sig_hdr, 1)[1].split("\n**Signal ", 1)[0].split("\n## All rules", 1)[0] if sig_hdr in rules_md else ""
                some_sw = [x for x in sw_list if x.get("kind") != "rule"]
                alone_sw = [x for x in sw_list if x.get("kind") == "rule"]
                say_sw = {"heavier star": "a heavier star", "lighter star": "a lighter star", "larger errors": "larger errors of the light curve", "colours of the original": "the colours that TRICERATOPS itself uses"}
                for x in some_sw:
                    odds_s = "" if x.get("fpp") is None else fmt_pct_cell(x["fpp"])
                    v_s = f"**{x['verdict'].lower()}**" if x.get("changes") is True else "the same"
                    w_row = f"| {'without' if x['kind'] == 'evidence' else 'with'} {say_sw.get(x['off'], x['off'].removeprefix('without '))} | {odds_s} | {v_s} |"
                    if w_row not in sig_sec:
                        errs.append(f"{ru_lbl}: Signal {n} missing switched_off row {w_row!r}")
                turn_sw = [x for x in alone_sw if x.get("changes") is True]
                same_sw = [x for x in alone_sw if x.get("changes") is False]
                if same_sw:
                    w_rest = f"| without any one of the {'other ' if turn_sw else ''}{len(same_sw)} rules | | the same |"
                    if w_rest not in sig_sec:
                        errs.append(f"{ru_lbl}: Signal {n} missing switched_off rule-count row {w_rest!r}")
            # All rules rows per signal (isolated to this signal's own table, checking BOTH paper AND place in col 4 — N9!)
            p_hdr = f"**{pname}: {sv.get('verdict', '').lower()}**"
            if p_hdr not in rules_md:
                errs.append(f"{ru_lbl}: missing All rules header {p_hdr!r}")
            p_sec = rules_md.split(p_hdr, 1)[1].split("\n**", 1)[0].split("\n## How the programs", 1)[0] if p_hdr in rules_md else ""
            cell_f = lambda x: " ".join(str(x).replace("|", "/").split())
            for r in sv.get("rules") or []:
                prefix = f"| {_single(cell_f(display_rule(r['rule'], sv)))} | {r['state'].lower()} | {_single(cell_f(r['why']))} |"
                src_d = r.get("source") or {}
                paper_k = (src_d.get("paper") or "").strip()
                place = (src_d.get("place") or "").strip()
                m_row = next((ln for ln in p_sec.splitlines() if ln.startswith(prefix)), None)
                if not m_row:
                    errs.append(f"{ru_lbl}: Signal {n} rule row mismatch for {r['rule']!r}")
                else:
                    col4 = m_row.strip("|").split("|")[-1].strip()
                    if paper_k:
                        pm_k = re.match(r"(.+?)(\d{4})", paper_k)
                        want_paper = f"{pm_k[1]} et al. {pm_k[2]}" if pm_k else paper_k
                        if want_paper not in col4:
                            errs.append(f"{ru_lbl}: Signal {n} rule source paper mismatch for {r['rule']!r} (expected {want_paper!r}, got {col4!r})")
                    if place and f", {place}" not in col4:
                        errs.append(f"{ru_lbl}: Signal {n} rule source place mismatch for {r['rule']!r} (expected {place!r})")
            # Exam bullet per signal
            e = s.get("exam") or {}
            if e.get("name") and e.get("most_wrong") is None:
                if f"- Period of {pname}: {exam_summary(e)}" not in rules_md:
                    errs.append(f"{ru_lbl}: exam bullet mismatch for {pname}")
            elif e.get("name"):
                mw = 100 * e["most_wrong"]
                mw_s = f"{mw:.0f}" if mw >= 10 else f"{mw:.2g}"
                want_eb = (
                    f"- Period of {pname}: covered by {e['name']} ({e['date']}). "
                    f"Planets were planted into the real light of {e['stars']:,} {'star' if e['stars'] == 1 else 'stars'}, "
                    f"and nobody knew the truth before the programs were frozen. "
                    f"Of {e['stars_released']} periods that passed, {e['stars_wrong']} {'was' if e['stars_wrong'] == 1 else 'were'} wrong (at most {mw_s} % at 95 % confidence)."
                )
                if want_eb not in rules_md:
                    errs.append(f"{ru_lbl}: exam bullet mismatch for {pname}")
        # The star line, Names of this star, Names of the planet(s), and file links
        names = doc.get("names") or []
        if names:
            want_star_line = (
                f"{names[0]}: {_pm(star_j, 'star_radius', '.2f')} solar radii, {_pm(star_j, 'star_mass', '.2f')} solar masses, "
                f"{_pm(star_j, 'star_temperature', '.0f')} K, {_pm(star_j, 'star_distance', '.0f')} parsecs away, "
                f"TESS magnitude {num(who.get('tess_mag'), '.2f')}, right ascension {num(who.get('ra_deg'), '.5f')}, "
                f"declination {num(who.get('dec_deg'), '.5f')} degrees (epoch {who.get('epoch')})."
            )
            if want_star_line not in rules_md:
                errs.append(f"{ru_lbl}: star summary line mismatch")
            if shown_names and f"Names of this star: {', '.join(shown_names)}." not in rules_md:
                errs.append(f"{ru_lbl}: Names of this star mismatch")
            want_pnames = "Names of the " + ("planets" if len(sigs) > 1 else "planet") + ": " + "; ".join(", ".join(s.get("names") or [s["name"]]) for s in sigs) + "."
            if want_pnames not in rules_md:
                errs.append(f"{ru_lbl}: planet names line mismatch")
        if who.get("name"):
            for s in sigs:
                fstem = _file_of(who["name"], s["number"])
                for fn in (f"[{fstem}_folded-light.csv]({fstem}_folded-light.csv)", f"[{fstem}_transits.csv]({fstem}_transits.csv)"):
                    if fn not in rules_md:
                        errs.append(f"{ru_lbl}: missing file link {fn!r}")
        if (giants := giant_exam([s.get("exam") for s in sigs])) and rules_md.count(f"- {giants}\n") != 1:
            errs.append(f"{ru_lbl}: missing or changed passage on the exam of giants")
        for tline in how.get("tested") or []:
            if f"- {tline}" not in rules_md:
                errs.append(f"{ru_lbl}: missing tested line {tline!r}")
        if f"Version {ver}, updated {day}: {what_changed}." not in rules_md:
            errs.append(f"{ru_lbl}: missing 'Version {ver}, updated {day}: {what_changed}.'")


def skydex_points(light):
    """(dots, line) of a folded_light.csv, as Skydex draws them (source: scripts/chart.py of 1 January 2027, simplify() and build()).
    Its checker rebuilds the chart from the file and compares every point: numbers to a 2000th of the span, and of the line only the points that change its shape."""
    rows = list(csv.DictReader(light.splitlines()))
    dots = [[float(r["hours"]), float(r["light_change_ppm"]), abs(float(r["error_ppm"]))] for r in rows if r["light_change_ppm"]]
    line = sorted(([float(r["hours"]), float(r["fitted_transit_ppm"])] for r in rows if r["fitted_transit_ppm"]), key=lambda p: p[0])
    need(dots and line, "folded light without dots or without a fitted line")
    tall = max(y for _, y in line)-min(y for _, y in line) or 1
    keep, todo = {0, len(line)-1}, [(0, len(line)-1)]
    while todo:
        i, j = todo.pop()
        (x0, y0), (x1, y1) = line[i], line[j]
        gap, k = max(((abs(line[k][1]-(y0+(y1-y0)*(line[k][0]-x0)/((x1-x0) or 1))), k) for k in range(i+1, j)), default=(0, 0))
        if gap > tall/2000:
            keep.add(k)
            todo += [(i, k), (k, j)]
    line = [line[k] for k in sorted(keep)]

    def digits(axis):
        v = [p[axis] for p in dots+line]
        return max(0, -math.floor(math.log10((max(v)-min(v) or abs(v[0]) or 1)/2000)))
    across, up = digits(0), digits(1)
    tidy = lambda v, n: int(w) if (w := round(v, n)) == int(w) else w
    return tuple([[tidy(p[0], across), *(tidy(v, up) for v in p[1:])] for p in s] for s in (dots, line))


def _check_skydex_page(sk_md, repo, k, good, star_infos, by_planet, all_ids, all_dates, known_urls, errs, *, expected_doi=None, slug=None, part_idx=None, n_parts=1, expected_commit=None, about=None, judge_v=""):
    """Fact-bind EVERY number, identifier, YAML field, link, and table row in one Skydex page."""
    sk_txt = sk_md.read_text()
    lbl = sk_md.name
    if not (sk_txt.startswith("---\n") and "\n---\n" in sk_txt):
        errs.append(f"{lbl}: missing YAML frontmatter")
        return
    head_raw, body = sk_txt[4:].split("\n---\n", 1)
    head = _parse_simple_yaml(head_raw)
    if not good:
        return
    lead = min(good, key=lambda r: (r["fpp"] if r["fpp"] is not None else 1, r["planet"]))
    n_good = len(good)
    n_stars = len({r["folder"] for r in good})
    p_lo, p_hi = min(r["period"] for r in good), max(r["period"] for r in good)
    r_lo, r_hi = min(r["radius"] for r in good), max(r["radius"] for r in good)
    span_words = f"a planet of {r_lo:.2f} Earth radii on a {p_lo:.2f}-day orbit" if n_good == 1 else f"planets of {r_lo:.2f} to {r_hi:.2f} Earth radii on orbits of {p_lo:.2f} to {p_hi:.2f} days"
    src_sets, prior_days = [], []
    for star_name in sorted({r["star"] for r in good}):
        st_i = star_infos.get(star_name)
        if st_i:
            src_sets.append({s.get("group") or s["name"] for s in verdict.searched_sources(st_i["prior_j"])})
            prior_days.append((st_i["prior_j"].get("made_utc") or st_i["prior_j"].get("search_date") or "")[:10])
    every = sorted(set.intersection(*src_sets)) if src_sets else []
    some = sorted(set().union(*src_sets) - set(every)) if src_sets else []
    prior_span = (min(prior_days), max(prior_days)) if prior_days else ("", "")
    prior_when = f"on {prior_span[0]}" if prior_span[0] and prior_span[0] == prior_span[1] else (f"from {prior_span[0]} to {prior_span[1]}" if prior_span[0] else "on an unknown date")
    exams_sk = [
        s["exam"]
        for r in good
        for s in ((star_infos.get(r["star"]) or {}).get("doc", {}).get("signals") or [])
        if s["number"] == r["planet"][-2:] and (s.get("exam") or {}).get("name")
    ]
    import starfolder as _sf
    sum_fpp, weighed = _sf.expected_false(repo, good), _sf.deciding(repo, good)
    tels = sorted({f.get("mission") for r in good for f in ((star_infos.get(r["star"]) or {}).get("dat_j", {}).get("files") or []) if f.get("what") == "light curve" and not f.get("error") and f.get("mission")}) or ["TESS"]
    tel_list = ", ".join(tels[:-1]) + " and " + tels[-1] if len(tels) > 1 else tels[0]
    has_dr4 = any(r.get("gaia_dr4") for r in good)
    part_tag = f" (part {part_idx} of {n_parts})" if n_parts > 1 else ""

    remeasured_sk = _is_remeasured_rows(good, star_infos)
    # --- YAML frontmatter checks (including N4!) ---
    want_id = slug or f"validated-planets-batch-{k:03d}"
    if head.get("id") != want_id:
        errs.append(f"{lbl}: YAML id {head.get('id')!r} != {want_id!r}")
    if remeasured_sk:
        want_name = f"Batch {k}: {n_good} earlier {'planet' if n_good == 1 else 'planets'} measured again{part_tag}" if n_good > 1 else lead["planet"]
    else:
        want_name = f"{n_good} validated planets from public light{part_tag}" if n_good > 1 else lead["planet"]
    if head.get("name") != want_name:
        errs.append(f"{lbl}: YAML name {head.get('name')!r} != {want_name!r}")
    if n_good > 1 and head.get("batch_count") != n_good:
        errs.append(f"{lbl}: YAML batch_count {head.get('batch_count')!r} != {n_good}")
    sd = str(head.get("short_description") or "")
    if remeasured_sk:
        if not sd.startswith(f"Batch {k}: {n_good} earlier ") or tel_list not in sd:
            errs.append(f"{lbl}: YAML short_description {sd!r} mismatch (expected Batch {k}, {n_good}, {tel_list})")
    else:
        if not sd.startswith(f"{n_good} statistically validated ") or tel_list not in sd:
            errs.append(f"{lbl}: YAML short_description {sd!r} mismatch (expected {n_good}, {tel_list})")
    cl = str(head.get("claim") or "")
    if remeasured_sk:
        for needle in (
            f"I first published these {n_good} ",
            f"around {n_stars} {'star' if n_stars == 1 else 'stars'} one by one in December 2026",
            f"as {span_words}",
            "FPP below 1.5 percent, NFPP below 0.1 percent",
            "nothing here is a new discovery",
        ):
            if needle not in cl:
                errs.append(f"{lbl}: YAML claim missing {needle!r}")
    else:
        for needle in (
            f"I statistically validate {n_good} ",
            f"around {n_stars} {'star' if n_stars == 1 else 'stars'} as {span_words};",
            "false-positive probability below 1.5 percent",
            "nearby false-positive probability below 0.1 percent",
        ):
            if needle not in cl:
                errs.append(f"{lbl}: YAML claim missing {needle!r}")
    # coords & images (exact float round-trip)
    coords = head.get("coords") or {}
    if lead["ra_deg"] is not None:
        ra_v = coords.get("ra_deg")
        if not isinstance(ra_v, (int, float)) or ra_v != lead["ra_deg"]:
            errs.append(f"{lbl}: YAML coords.ra_deg {ra_v!r} != {lead['ra_deg']}")
    if lead["dec_deg"] is not None:
        dec_v = coords.get("dec_deg")
        if not isinstance(dec_v, (int, float)) or dec_v != lead["dec_deg"]:
            errs.append(f"{lbl}: YAML coords.dec_deg {dec_v!r} != {lead['dec_deg']}")
    imgs = head.get("images") or {}
    if imgs.get("fov_arcsec") != 120:
        errs.append(f"{lbl}: YAML images.fov_arcsec {imgs.get('fov_arcsec')!r} != 120")
    want_survey = "dss2" if (lead["dec_deg"] is not None and lead["dec_deg"] < -28) else "auto"
    want_blink = ["dss2", "unwise"] if (lead["dec_deg"] is not None and lead["dec_deg"] < -28) else ["dss2", "ps1", "unwise"]
    if imgs.get("survey") != want_survey:
        errs.append(f"{lbl}: YAML images.survey {imgs.get('survey')!r} != {want_survey!r}")
    if imgs.get("blink_surveys") != want_blink:
        errs.append(f"{lbl}: YAML images.blink_surveys {imgs.get('blink_surveys')!r} != {want_blink!r}")
    # discovered_date & known_check (including result — N4!)
    sk_dates = set(all_dates)
    disc_day = str(head.get("discovered_date") or "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", disc_day):
        errs.append(f"{lbl}: YAML discovered_date {disc_day!r} invalid")
    else:
        sk_dates.update(_date_variants(disc_day))
    kc = head.get("known_check") or {}
    if prior_span[1] and kc.get("date") != prior_span[1]:
        errs.append(f"{lbl}: YAML known_check.date {kc.get('date')!r} != {prior_span[1]!r}")
    if every and kc.get("sources") != every:
        errs.append(f"{lbl}: YAML known_check.sources mismatch against prior.json")
    want_kc_res = "I found no earlier validation or refutation of these signals in these sources"
    if kc.get("result") != want_kc_res:
        errs.append(f"{lbl}: YAML known_check.result {kc.get('result')!r} != {want_kc_res!r}")
    # identifiers: exact expected ordered list (all <= 24 planets of this page first, then TICs, planet aliases, and all star names)
    in_order = [lead, *(r for r in good if r is not lead)]
    want_ids = list(dict.fromkeys([
        *(r["planet"] for r in in_order),
        *(f"TIC {r['tic']}" for r in in_order if r.get("tic")),
        *(x.strip() for r in in_order for x in (r.get("other_names") or "").split(";") if x.strip()),
        *(n for r in in_order for n in _record_star_names((star_infos.get(r["star"]) or {}).get("who"))[0]),
    ]))
    if (head.get("identifiers") or []) != want_ids:
        errs.append(f"{lbl}: YAML identifiers mismatch against batch planets and star names")
    # reproduce.files & reproduce.repo (N4!)
    repro = head.get("reproduce") or {}
    rep_files = [f.get("path") for f in (repro.get("files") or []) if isinstance(f, dict)]
    import starfolder as _sf
    plot = (head.get("viewer_data") or {}).get("plot") or {}
    chart = f"findings/code/{want_id}/{SKYDEX_LIGHT}"
    attached = "made_from" in plot or _sf.has_folded_light(repo / lead["folder"])    # pages from before have no such file
    want_rep_files = [*([chart] if attached else []), f"findings/code/{want_id}/catalog.csv", f"findings/code/{want_id}/prior_sources.csv"]
    if rep_files != want_rep_files:
        errs.append(f"{lbl}: YAML reproduce.files {rep_files!r} != {want_rep_files!r}")
    if about and about.get("address") and expected_commit:
        want_repo = f"{about['address']}/tree/{expected_commit}"
        if repro.get("repo") != want_repo:
            errs.append(f"{lbl}: YAML reproduce.repo {repro.get('repo')!r} != {want_repo!r}")
    # credit & data (including data.release, discoverer, measured_by — N4, R4-26!)
    want_fb = first_evidence.found_by(good)
    if (head.get("credit") or {}).get("found_by") != want_fb:
        errs.append(f"{lbl}: YAML credit.found_by {(head.get('credit') or {}).get('found_by')!r} != {want_fb!r}")
    if about and about.get("author"):
        if (head.get("credit") or {}).get("measured_by") != about["author"]:
            errs.append(f"{lbl}: YAML credit.measured_by {(head.get('credit') or {}).get('measured_by')!r} != {about['author']!r}")
        disc_v = str(head.get("discoverer") or "")
        m_gh = re.match(r"https?://github\.com/([A-Za-z0-9_-]+)/", str(about.get("address") or ""))
        if m_gh and f"(@{m_gh[1]})" in disc_v:
            want_disc = f"{about['author']} (@{m_gh[1]})"
            if disc_v != want_disc:
                errs.append(f"{lbl}: YAML discoverer {disc_v!r} != {want_disc!r}")
        elif disc_v != about["author"]:
            if not (re.fullmatch(re.escape(about["author"]) + r" \(@[A-Za-z0-9_-]+\)", disc_v) and (not m_gh or disc_v.endswith(f"(@{m_gh[1]})"))):
                errs.append(f"{lbl}: YAML discoverer {disc_v!r} does not match author {about['author']!r}")
    want_obs = f"{tel_list} {'missions' if len(tels) > 1 else 'mission'}; Gaia"
    if (head.get("credit") or {}).get("observed_by") != want_obs:
        errs.append(f"{lbl}: YAML credit.observed_by {(head.get('credit') or {}).get('observed_by')!r} != {want_obs!r}")
    data_h = head.get("data") or {}
    want_dsurv = f"{', '.join(tels)} (MAST); {'Gaia DR4' if has_dr4 else 'Gaia'}"
    if data_h.get("survey") != want_dsurv:
        errs.append(f"{lbl}: YAML data.survey {data_h.get('survey')!r} != {want_dsurv!r}")
    if data_h.get("release") != "public":
        errs.append(f"{lbl}: YAML data.release {data_h.get('release')!r} != 'public'")
    # summary_rows: exact 5 entries, no extras
    sr_list = head.get("summary_rows") or []
    sr_map = {item["label"]: item["value"] for item in sr_list if isinstance(item, dict) and "label" in item and "value" in item}
    want_sr = {
        "planets": str(n_good),
        "shown here": lead["planet"],
        "its period": f"{lead['period']:.5f} d",
        "its radius": f"{lead['radius']:.2f} Earth radii",
        "its chance of another cause": fmt_pct_cell(lead["fpp"]),
    }
    if len(sr_list) != len(want_sr):
        errs.append(f"{lbl}: YAML summary_rows count {len(sr_list)} != {len(want_sr)}")
    for s_lbl, wval in want_sr.items():
        if sr_map.get(s_lbl) != wval:
            errs.append(f"{lbl}: YAML summary_rows[{s_lbl!r}] {sr_map.get(s_lbl)!r} != {wval!r}")
    # viewer_data series labels and points against planet_NN_fold.csv and planet_NN_model.csv
    vd_plot = (head.get("viewer_data") or {}).get("plot") or {}
    if vd_plot.get("y_ref") != 0:
        errs.append(f"{lbl}: YAML viewer_data.plot.y_ref {vd_plot.get('y_ref')!r} != 0")
    series = vd_plot.get("series") or []
    rec = repo / lead["folder"] / "record"
    nn = lead["planet"][-2:]
    fold_p, mod_p = rec / f"planet_{nn}_fold.csv", rec / f"planet_{nn}_model.csv"
    if len(series) >= 1:
        want_s0 = f"{lead['planet']}: means of the folded light"
        if series[0].get("label") != want_s0:
            errs.append(f"{lbl}: YAML viewer_data series[0].label {series[0].get('label')!r} != {want_s0!r}")
    if attached:
        light, file = _sf.folded_light(repo / lead["folder"], nn), sk_md.parent / "code" / want_id / SKYDEX_LIGHT
        if plot.get("made_from") != dict(file=chart, **SKYDEX_COLUMNS):
            errs.append(f"{lbl}: YAML viewer_data.plot.made_from {plot.get('made_from')!r} does not name {chart} and its columns")
        if not file.is_file():
            errs.append(f"{want_id}/{SKYDEX_LIGHT}: missing, and the chart of the page is drawn from it")
        elif file.read_text() != light:
            errs.append(f"{want_id}/{SKYDEX_LIGHT}: not the numbers of the picture of {lead['planet']}")
        elif [s.get("points") for s in series] != list(skydex_points(light)):
            errs.append(f"{lbl}: YAML viewer_data points are not those of {SKYDEX_LIGHT}")
    elif fold_p.is_file() and len(series) >= 1:
        want_fold = [[round(float(v), 5) for v in ln.split(",")[:3]] for ln in fold_p.read_text().splitlines()[1:] if ln.strip()]
        if series[0].get("points") != want_fold:
            errs.append(f"{lbl}: YAML viewer_data folded-light points do not match planet_{nn}_fold.csv")
    if not attached and mod_p.is_file() and len(series) >= 2:
        want_mod = [[round(float(v), 5) for v in ln.split(",")[:2]] for ln in mod_p.read_text().splitlines()[1:] if ln.strip()]
        if series[1].get("points") != want_mod:
            errs.append(f"{lbl}: YAML viewer_data model points do not match planet_{nn}_model.csv")
    # Trace numbers across ALL YAML text fields
    sk_urls = set(known_urls)
    sk_ids = set(all_ids)
    rep_to = str(head.get("reported_to") or "")
    m_doi = re.search(r"https://doi\.org/(10\.\d{4,9}/[^\s,;]+)", rep_to)
    if expected_doi and rep_to != "not yet":
        if rep_to != f"Zenodo, https://doi.org/{expected_doi}":
            errs.append(f"{lbl}: YAML reported_to {rep_to!r} != 'Zenodo, https://doi.org/{expected_doi}'")
    if m_doi:
        if not expected_doi or m_doi.group(1) == expected_doi:
            sk_urls.add(m_doi.group(0))
            sk_ids.add(m_doi.group(1))
    yaml_prose = "\n".join(str(x) for x in (
        head.get("name"), head.get("discoverer"), sd, cl,
        repro.get("repo"), repro.get("data_inputs"),
        data_h.get("survey"), data_h.get("release"), data_h.get("usage_rules"),
        kc.get("result"), rep_to,
    ) if x)
    yaml_allow = {str(n_good), str(n_stars), "1.5", "0.1", f"{r_lo:.2f}", f"{r_hi:.2f}", f"{p_lo:.2f}", f"{p_hi:.2f}"}
    if remeasured_sk:
        yaml_allow.update((str(k), "2026"))
        sk_dates.add("December 2026")
    if n_parts > 1:
        yaml_allow.update((str(part_idx), str(n_parts)))
    _trace_numbers(yaml_prose, yaml_allow, f"{lbl} [YAML]", errs, known_ids=sk_ids, known_dates=sk_dates, known_versions={"1.0.0", f"{k}.0.0"}, known_urls=sk_urls)

    # --- Body prose, links & table checks (N5 + Round 4 order) ---
    body_n = _norm_ws(body)
    if remeasured_sk:
        if f"I first published these {n_good} {'exoplanet' if n_good == 1 else 'exoplanets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} one by one in December 2026" not in body_n:
            errs.append(f"{lbl}: Summary remeasured intro mismatch")
        if "nothing here is a new discovery" not in body_n.lower():
            errs.append(f"{lbl}: Summary missing 'nothing here is a new discovery'")
    elif f"I statistically validate {n_good} {'exoplanet' if n_good == 1 else 'exoplanets'} around {n_stars} {'star' if n_stars == 1 else 'stars'}" not in body_n:
        errs.append(f"{lbl}: Summary planet/star count mismatch")
    if exams_sk:
        want_ex = _norm_ws(exam_skydex_sentence(exams_sk, n_good, table="|Wrong periods among those recovered|" in body)
                           + giant_clause(exams_sk, "see RULES.md in each star folder"))
        if want_ex not in body_n:
            errs.append(f"{lbl}: Method exam sentence mismatch (expected {want_ex!r})")
    src_phrase = (f"{len(every)} public archives for every star" + (f" and {len(some)} more for some stars" if some else "")) if every else f"{len(some)} public archives across these stars"
    if f"A search of {src_phrase} {prior_when}" not in body_n:
        errs.append(f"{lbl}: Method prior-archive count/date mismatch (expected {src_phrase!r} {prior_when!r})")
    for lim in ("false-positive probability (FPP) below 1.5 percent", "nearby false-positive probability (NFPP) below 0.1 percent"):
        if lim not in body_n:
            errs.append(f"{lbl}: Summary missing {lim!r}")
    # A page near the word limit leaves out the second half. Its Credit section still points to the table.
    if not any(f"The plot shows {lead['planet']}{end}" in body_n for end in (", and `catalog.csv` lists all values.", ". ", ".\n")):
        errs.append(f"{lbl}: Summary lead-planet mismatch (expected {lead['planet']!r})")
    if f"Summing individual FPP values predicts {sum_fpp:.2f} false positives here." not in body_n:
        errs.append(f"{lbl}: Not established summed FPP mismatch (expected {sum_fpp:.2f})")
    if weighed and _sf.deciding_sentence(repo, good) not in body_n:
        errs.append(f"{lbl}: the number that decided {', '.join(weighed)} is not told")
    # Verify ## Credit names every planet's exact discoverer (or summary counts pointing to catalog.csv when > 4 discoverers or > 8 planets)
    credit_sec = body.split("## Credit", 1)[1].split("\n## ", 1)[0] if "## Credit" in body else ""
    compact_credit = False
    if any(r.get("first_listing_state") for r in good):
        expected = _norm_ws(" ".join(first_evidence.skydex(good)))
        if expected not in _norm_ws(credit_sec):
            errs.append(f"{lbl}: Credit disagrees with listing evidence")
    else:
        c_groups = {}
        c_unlisted = []
        for ref in good:
            who_c = clean_listed_by(ref.get("first_listed_by"))
            if who_c:
                c_groups.setdefault(who_c, []).append(ref["planet"])
            else:
                if ref.get("listed_first_state") != first_lister.NOBODY:
                    errs.append(f"{lbl}: {ref['planet']} marked unlisted in Skydex Credit without state=NOBODY")
                c_unlisted.append(ref["planet"])
        compact_credit = len(c_groups) > 4 or len(good) > 8
        if compact_credit:
            n_c_listed = sum(len(v) for v in c_groups.values())
            if len(c_groups) == 1 and not c_unlisted:
                only_src = next(iter(c_groups))
                want_csum = f"{first_evidence.first_claim(f'all {n_good} planets', only_src, were=True)}; each is named in `catalog.csv`."
            elif n_c_listed == n_good and not c_unlisted:
                want_csum = f"{first_evidence.first_claim(f'all {n_good} planets', f'{len(c_groups)} earlier sources', were=True)}; each is named in `catalog.csv`."
            else:
                src_w = "earlier source" if len(c_groups) == 1 else "earlier sources"
                want_csum = f"{first_evidence.first_claim(f'{n_c_listed} of these {n_good} planets', f'{len(c_groups)} {src_w}', were=True)}; each is named in `catalog.csv`."
            if want_csum not in _norm_ws(credit_sec):
                errs.append(f"{lbl}: Credit summary mismatch (expected {want_csum!r})")
            if c_unlisted and f"My blind search found the remaining {len(c_unlisted)}." not in _norm_ws(credit_sec):
                errs.append(f"{lbl}: Credit missing blind-search count {len(c_unlisted)}")
        else:
            for ref in good:
                who_c = clean_listed_by(ref.get("first_listed_by"))
                if who_c:
                    if not any(ref["planet"] in ln and f"first listed by {who_c}." in ln for ln in credit_sec.splitlines()):
                        errs.append(f"{lbl}: Credit mismatch for {ref['planet']} (expected first listed by {who_c!r})")
                else:
                    if not any(ref["planet"] in ln and "found by my blind search" in ln for ln in credit_sec.splitlines()):
                        errs.append(f"{lbl}: Credit missing blind-search entry for {ref['planet']}")
    if expected_doi and rep_to != "not yet":
        if f"All code, star folders, and input tables are archived at https://doi.org/{expected_doi}." not in body_n:
            errs.append(f"{lbl}: Reproducing it DOI mismatch (expected https://doi.org/{expected_doi})")
    if about and about.get("address") and expected_commit and judge_v:
        want_basis_lnk = f"[basis.json]({about['address']}/blob/{expected_commit}/programs/{judge_v}/src/astronomy/basis.json)"
        if want_basis_lnk not in body:
            errs.append(f"{lbl}: Use of AI basis.json link mismatch")
    _check_ai_present(body, (about or {}).get("ai"), lbl, errs)
    if f"Version 1.0.0, updated {disc_day}: batch {k}: {n_good} validated" not in body_n:
        errs.append(f"{lbl}: Version line mismatch (expected Version 1.0.0, updated {disc_day}: batch {k}: {n_good} validated)")
    # Table rows bound per planet: EVERY planet of this page, NO duplicates, exact order (N5!)
    seen_tbl, show_held = [], decided_by_another(good)
    for cells in _parse_md_tables(body):
        can_p = _canonical_planet_from_cell(cells[0], by_planet) if len(cells) >= 5 else None
        if can_p:
            if can_p in seen_tbl:
                errs.append(f"{lbl}: duplicate planet row {can_p!r} in table")
            seen_tbl.append(can_p)
            ref = by_planet[can_p]
            if ref["period"] is not None and cells[1] != f"{ref['period']:.5f}":
                errs.append(f"{lbl}: {can_p} period {cells[1]!r} != {ref['period']:.5f}")
            if ref["radius"] is not None and cells[2] != f"{ref['radius']:.2f}":
                errs.append(f"{lbl}: {can_p} radius {cells[2]!r} != {ref['radius']:.2f}")
            if ref["fpp"] is not None and cells[3] != fmt_pct_cell(ref["fpp"]):
                errs.append(f"{lbl}: {can_p} FPP {cells[3]!r} != {fmt_pct_cell(ref['fpp'])!r}")
            if ref["nfpp"] is not None and cells[4] != fmt_pct_cell(ref["nfpp"]):
                errs.append(f"{lbl}: {can_p} NFPP {cells[4]!r} != {fmt_pct_cell(ref['nfpp'])!r}")
            if show_held and cells[-2:] != (want_held := [fmt_pct_cell(ref[k]) for k in ("fpp_held_against_limit", "nfpp_held_against_limit")]):
                errs.append(f"{lbl}: {can_p} deciding FPP and NFPP {cells[-2:]!r} != {want_held!r}")
    if show_held and DECIDING not in body_n:
        errs.append(f"{lbl}: what the deciding numbers are is not told")
    want_tbl = [r["planet"] for r in good]
    if seen_tbl != want_tbl:
        errs.append(f"{lbl}: table planets {seen_tbl!r} != expected {want_tbl!r}")
    # Reverse trace on body
    n_pass_pub_sk, gaia_need_sk = gaia_limits_needed_planets(repo, good)
    orb_sk = orbits_only_planets(repo, good)
    unpub_sk = [p for p in unpublished_method_planets(repo, good) if p not in orb_sk]
    if orb_sk:
        want_orb_sk = orbits_sentence_batch(orb_sk, n_good)
        if want_orb_sk not in body_n:
            errs.append(f"{lbl}: missing Gaia epoch-astrometry sentence {want_orb_sk!r}")
    if "orbits.py" in body_n:
        errs.append(f"{lbl}: Skydex body still names orbits.py")
    if "programs' rules" in body_n:
        errs.append(f'{lbl}: Skydex body still uses "programs\' rules"')
    if re.search(r"(?i)\bexam\s*[23]\b", body_n):
        errs.append(f"{lbl}: Skydex body still uses internal label exam 2/3")
    sk_allow = {str(k), str(n_good), str(n_stars), "1.5", "0.1", f"{sum_fpp:.2f}", str(len(every)), str(len(some)), *(f"{percent_digits(v)}" for v in weighed.values())}
    if remeasured_sk:
        sk_allow.add("2026")
        sk_dates.add("December 2026")
        for ref in good:
            po_s = _po_sig_of(star_infos.get(ref["star"]), ref["planet"])
            if po_s:
                if po_s.get("doi"):
                    sk_ids.add(po_s["doi"])
                    sk_urls.add(f"https://doi.org/{po_s['doi']}")
                if po_s.get("url"):
                    sk_urls.add(po_s["url"])
                if po_s.get("old_name"):
                    sk_ids.add(po_s["old_name"])
    if gaia_need_sk:
        sk_allow.update((str(n_pass_pub_sk), str(len(gaia_need_sk)), str(n_good-n_pass_pub_sk-len(gaia_need_sk))))
    if (about or {}).get("total_passed_rules"):
        sk_allow.add(str(about["total_passed_rules"]))
    em_sk = []
    for ref in good:
        for em in exominer_low_scores(repo / ref["folder"], ref["planet"][-2:], period=ref["period"]):
            em_sk.append((ref["planet"], em["score"]))
    if em_sk:
        want_em_sk = exominer_sentence_batch(em_sk, n_good)
        if want_em_sk not in body_n:
            errs.append(f"{lbl}: missing ExoMiner++ low-score sentence {want_em_sk!r}")
        sk_allow.add("0.5")
        if len(em_sk) <= 3:
            for _, sc in em_sk:
                _add_val(sk_allow, sc, (".2f",))
        else:
            sk_allow.add(str(len(em_sk)))
    if compact_credit:
        sk_allow.update((str(len(c_groups)), str(sum(len(v) for v in c_groups.values())), str(len(c_unlisted))))
    elif any(r.get("first_listing_state") for r in good):
        if count := first_evidence.compact_source_count(good):
            sk_allow.add(str(count))
    if len(unpub_sk) > 3:
        sk_allow.add(str(len(unpub_sk)))
    if len(orb_sk) > 3:
        sk_allow.add(str(len(orb_sk)))
    if n_parts > 1:
        sk_allow.update((str(part_idx), str(n_parts)))
    if exams_sk:
        sk_ex_counts = {}
        for ex_i in exams_sk:
            sk_ex_counts[ex_i["name"]] = sk_ex_counts.get(ex_i["name"], 0) + 1
            for m_ex in re.finditer(r"\d+", _exam_label(ex_i.get("name"))):
                sk_allow.add(m_ex.group(0))
            _add_val(sk_allow, ex_i.get("stars"))
            _add_val(sk_allow, ex_i.get("stars_wrong"))
            _add_val(sk_allow, ex_i.get("stars_released"))
        _add_val(sk_allow, len(exams_sk))
        for c_ex in sk_ex_counts.values():
            _add_val(sk_allow, c_ex)
    for ref in good:
        _add_val(sk_allow, ref["period"], (".5f",))
        _add_val(sk_allow, ref["radius"], (".2f",))
        _add_fpp(sk_allow, ref["fpp"])
        _add_fpp(sk_allow, ref["nfpp"])
        for k_ in ("fpp_held_against_limit", "nfpp_held_against_limit") if show_held else ():
            _add_fpp(sk_allow, ref[k_])
    body = check_giant_table(body, repo, good, lbl, errs, frozen=k == 16)
    _trace_numbers(body, sk_allow, lbl, errs, known_ids=sk_ids, known_dates=sk_dates, known_versions={"1.0.0"}, known_urls=sk_urls)


_REF_PLAIN = {
    "Giacalone2021": "Giacalone, S., et al. (2021). Vetting of 384 TESS Objects of Interest with TRICERATOPS and Statistical Validation of 12 Planet Candidates. AJ, 161, 24.",
    "Collier2026": "Collier, M., et al. (2026). Assessing the Impact of High-resolution Imaging on Statistical Validation of TESS Planet Candidates. AJ, 172, 247.",
    "Burke2019": "Burke, C. J., et al. (2019). Re-evaluating Small Long-period Confirmed Planets from Kepler. AJ, 157, 143.",
    "Gaia2026": "Gaia Collaboration (2026). Gaia Data Release 4. Content and Properties. Preprint, arXiv:2612.06191.",
    "Guerrero2021": "Guerrero, N. M., et al. (2021). The TESS Objects of Interest Catalog from the TESS Prime Mission. ApJS, 254, 39.",
    "Vanderburg2014": "Vanderburg, A., & Johnson, J. A. (2014). A Technique for Extracting Highly Precise Photometry for the Two-Wheeled Kepler Mission. PASP, 126, 948-958.",
    "Hsu2019": "Hsu, D. C., et al. (2019). Occurrence Rates of Planets Orbiting FGK Stars: Combining Kepler DR25, Gaia DR2, and Bayesian Inference. AJ, 158, 109.",
    "Claret2017": "Claret, A. (2017). Limb and gravity-darkening coefficients for the TESS satellite at several metallicities, surface gravities, and microturbulent velocities. A&A, 600, A30.",
    "Claret2011": "Claret, A., & Bloemen, S. (2011). Gravity and limb-darkening coefficients for the Kepler, CoRoT, Spitzer, uvby, UBVRIJHK, and Sloan photometric systems. A&A, 529, A75.",
    "Tayar2022": "Tayar, J., et al. (2022). A Guide to Realistic Uncertainties on the Fundamental Properties of Solar-type Exoplanet Host Stars. ApJ, 927, 31.",
    "LedoitWolf2004": "Ledoit, O., & Wolf, M. (2004). A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices. J. Multivar. Anal., 88, 365-411.",
    "Wood2021": "Wood, M. L., Mann, A. W., & Kraus, A. L. (2021). Characterizing Undetected Stellar Companions with Combined Data Sets. AJ, 162, 128.",
    "Moe2017": "Moe, M., & Di Stefano, R. (2017). Mind Your Ps and Qs: The Interrelation between Period (P) and Mass-ratio (Q) Distributions of Binary Stars. ApJS, 230, 15.",
    "Mistry2023": "Mistry, P., et al. (2023). VaTEST. II. Statistical Validation of 11 TESS-detected Exoplanets Orbiting K-type Stars. AJ, 166, 9.",
}


def check_image_rows(text, lines, label, errs):
    """Check the complete signal and its observations, preserving all other PDF lines for number tracing."""
    body = re.split(r"(?m)^\s*7\s+References\b", text, maxsplit=1)[0]
    pattern = r"\s+".join(map(re.escape, " ".join(lines).split()))
    pattern = pattern.replace("'", "['’‘]").replace(r"\-", r"[-–]\s*")
    rest, count = re.subn(pattern, "", body, count=1)
    if not count or "The odds use the contrast curve from " in rest:
        errs.append(f"{label}: missing or changed image evidence or chance without images")
    return rest + text[len(body):]


def _check_pdf_references(ptxt, lbl, errs, image_refs=(), listed_refs=()):
    """Verify every reference in Batch PDF Section 7 against canonical plain-text entries (catches N11!)."""
    parts = re.split(r"(?m)^\s*7\s+References\b", ptxt, maxsplit=1)
    if len(parts) < 2:
        errs.append(f"{lbl}: missing Section 7 References")
        return
    ref_raw = "\n".join(p for i, p in enumerate(parts[1].split("\f"))    # pages of light curves may follow the list
                        if i == 0 or re.search(r"(?m)^\s*\[\d+\]\s", p))
    ref_raw = re.sub(r"Prepared for sharing on Askully \(v3\).*", " ", ref_raw)
    ref_raw = re.sub(r"(?m)^\s*\d+\s*$", " ", ref_raw)
    ref_norm = _norm_ws(ref_raw)
    items = re.findall(r"\[(\d+)\]\s*(.+?)(?=\s*\[\d+\]\s*|$)", ref_norm)
    if not items:
        errs.append(f"{lbl}: Section 7 References has no numbered entries")
        return
    def solid(text):
        return re.sub(r"[\s-]", "", text)    # a long address breaks over lines, and the read-back then has blanks in it or lacks a hyphen
    valid_refs = set(map(solid, (*_REF_PLAIN.values(), *image_refs, *listed_refs)))
    for ref in image_refs:
        if solid(ref) not in (solid(body) for _, body in items):
            errs.append(f"{lbl}: missing image reference {ref}")
    for num_s, body_s in items:
        clean_b = body_s.strip()
        if solid(clean_b) not in valid_refs:
            errs.append(f"{lbl}: Section 7 Reference [{num_s}] does not match canonical bibliography: {clean_b[:90]!r}")


MAX_PDF_TABLE = 24
PDF_FIG_PER_PAGE = 66
MAX_PDF_FIG = 132


def public_kind(star_or_rec, nn):
    """What a planet needs to come below both limits (FPP 1.5 percent, NFPP 0.1 percent): "public" is public
    TRICERATOPS alone, "pixels" the pixel images that exclude neighbouring stars, "gaia" also Gaia's limits on
    unseen companions. None if the odds are not there."""
    p = _rec_of(star_or_rec) / f"public_odds_{nn}.json"
    pub = json.loads(p.read_text()) if p.is_file() else {}
    good = lambda d: _num_opt(d.get("fpp")) is not None and _num_opt(d.get("fpp")) < 0.015 and (_num_opt(d.get("nfpp")) or 0) < 0.001
    if _num_opt(pub.get("fpp")) is None:
        return None
    return "public" if good(pub) else "pixels" if good(pub.get("without_excluded_neighbours") or {}) else "gaia"


def gaia_limits_needed_planets(folder, rows):
    """Validated planets by what they need (public_kind). Returns (number that public TRICERATOPS alone passes, names of those that need Gaia's limits);
    the others pass once the pixel images exclude neighbouring stars."""
    folder = Path(folder)
    n_pass, need_g = 0, []
    for r in rows:
        if r.get("status") != "validated":
            continue
        kind, full = public_kind(folder / r["folder"], r["planet"][-2:]), three_odds(folder / r["folder"], r["planet"][-2:])["full"]
        if kind is None or full is None:
            continue
        if kind == "public":
            n_pass += 1
        elif kind == "gaia" and full < 0.015:
            need_g.append(r["planet"])
    return n_pass, need_g


def gaia_needed_sentence_batch(n_pass_pub, n_need_gaia, n_good, *, short=False, explain=False):
    """How many pass both limits with public TRICERATOPS alone, how many need the pixel images, how many Gaia's limits."""
    if not n_need_gaia or not n_good:
        return ""
    tr = "TRICERATOPS (a statistical validation program)" if explain else ("TRICERATOPS (validation program)" if short else "TRICERATOPS")
    if n_good == 1:
        return f"With public {tr} alone it would not pass; Gaia's limits on unseen companions bring it below 1.5 percent."
    n_pix = n_good - n_pass_pub - n_need_gaia
    if short:
        return f"With public {tr} alone, {n_pass_pub} of {n_good} pass both limits; " + (f"{n_pix} more pass through the pixel images, " if n_pix else "") + f"{n_need_gaia} through Gaia limits on unseen companions."
    return (f"With public {tr} alone, {n_pass_pub} of the {n_good} planets pass both limits."
            + (f" Another {n_pix} {'passes' if n_pix == 1 else 'pass'} once pixel images exclude neighbouring stars." if n_pix else "")
            + f" The other {n_need_gaia} also {'needs' if n_need_gaia == 1 else 'need'} Gaia's limits on unseen companions.")


def gaia_needed_sentence_star(star_or_rec, nn):
    """One plain sentence for a star that public TRICERATOPS alone does not pass: which chance is too high, and what brings it down."""
    pub = json.loads((_rec_of(star_or_rec) / f"public_odds_{nn}.json").read_text())
    f, n = _num_opt(pub.get("fpp")), _num_opt(pub.get("nfpp")) or 0
    what = " and ".join(x for x in (f"{fmt_pct_cell(f)}" if f >= 0.015 else "", f"{fmt_pct_cell(n)} for a neighbouring star" if n >= 0.001 else "") if x)
    by = {"pixels": "pixel images that exclude neighbouring stars bring it down", "gaia": "pixel images and Gaia's limits on unseen companions bring it down" if n >= 0.001 else "Gaia's limits on unseen companions bring it down"}[public_kind(star_or_rec, nn)]
    full = _rec_of(star_or_rec) / f"fpp_{nn}.json"    # without Gaia's speeds a pair of eclipsing stars would still keep it above the limit (TOI-2997.01)
    pair = _num_opt(((json.loads(full.read_text()).get("values") or {}).get("fpp_with_a_pair_of_stars") or {}).get("value")) if full.is_file() else None
    if pair is not None and pair >= 0.015:
        by = by.replace("Gaia's limits on unseen companions", "Gaia's limits on unseen companions, with its radial velocities against a second star on this orbit,")
    return f"With public TRICERATOPS alone it would not pass ({what}); {by}."


def selection_sentence(n_batch, total_passed=None, *, short=False):
    """Truthful batch selection statement in one plain sentence, or '' when no current-build count is given."""
    if total_passed and int(total_passed) > int(n_batch):
        tp = int(total_passed)
        if short:
            return f"This batch includes {n_batch} of {tp} signals that passed all validation rules; others wait or follow later."
        return f"This batch includes {n_batch} of {tp} signals that passed all validation rules; signals with open questions or earlier claims are held back, and the rest follow in later batches."
    return ""


def _exam_label(name):
    """Plain data-set label for a blind period test without internal exam numbers."""
    s = str(name or "").strip()
    m = re.fullmatch(r"(?i)exam\s*\d+\s*\(([^)]+)\)", s)
    if m and m[1].endswith(" giants"):
        return f"giant planets in {m[1].removesuffix(' giants')} light"
    if m:
        return f"{m[1].strip()} light"
    if re.fullmatch(r"(?i)exam\s*2", s):
        return "TESS 2-minute light"
    return re.sub(r"(?i)^exam\s*\d+\s*", "", s).strip() or "real light"


def exam_summary(exam):
    return f"Blind tests with false positives and planted planets passed for {_exam_label(exam['name'])}."


def exam_periods(exam):
    """What the page of a star says of the blind test of the periods."""
    if exam.get("stars_released") is None:
        return exam_summary(exam)
    what = _exam_label(exam["name"])
    return f"In a blind test with planted {what if exam.get('false_positives') else 'planets in '+what}, {exam['stars_wrong']} of {exam['stars_released']} recovered periods {'was' if exam['stars_wrong'] == 1 else 'were'} wrong."


def small_exam(sigs):
    """The exam that the line on the periods names. That of a giant stands in a line of its own."""
    return next((s["exam"] for s in sigs if (s.get("exam") or {}).get("name") and not s["exam"].get("false_positives")), None)


def giant_clause(exams, where):
    """One clause for a page that does not tell the numbers of the exam for giants, or nothing without a giant."""
    return f" In another blind test my rules stopped the false giants, but they stop many real ones too ({where})." if any(e.get("false_positives") for e in exams) else ""


def giant_point(sigs):
    """The line of a star's page on the exam of its giants, or nothing."""
    some = [s for s in sigs if (s.get("exam") or {}).get("false_positives")]
    if not some:
        return ""
    return f"{_join_names([s['name'] for s in some])} {'has the size of a giant planet' if len(some) == 1 else 'have the size of giant planets'}. {exam_periods(some[0]['exam'])}{giant_clause([some[0]['exam']], '[RULES.md](RULES.md)')}"


def giant_exam(exams):
    """How false and real giants fared in their exam, in one passage, or nothing without a giant."""
    f = next((e["false_positives"] for e in exams if (e or {}).get("false_positives")), None)
    if not f:
        return ""
    stopped = _join_names([f"{rule} stopped {n}" for rule, n in f["real_giants_stopped"].items()])
    return (f"Another blind test asked whether false planets with the dip of a giant get through. {f['passed']} of {f['evaluated']} did, so the true rate is below {100*f['most_passed_95']:.2g} percent at 95 percent confidence. "
            f"Another {f['drawn']-f['evaluated']} of the {f['drawn']} drawn could not be evaluated, so this holds only for stars that can be evaluated. "
            f"The test was not built to measure how many real giants pass. It had only {f['real_giants']}, and {f['real_giants_evaluated']} could be evaluated. "
            f"{f['real_giants_passed'] or 'None'} of these passed: {stopped}. In rehearsals, {f['rehearsal_giants_passed']} of {f['rehearsal_giants']} real giants passed before the rules were frozen, and {f['rehearsal_frozen_passed']} passed with the frozen rules. "
            "A giant that is stopped is not called false. My rules miss many real giants.")


def exam_batch_sentence(exams, n_good):
    """Plain-language blind period test sentence(s) for a batch PDF, told as what was done without internal exam labels."""
    if not exams:
        return "Blind period test: two independent searches settled each period without using any target list."
    unreported = {e["name"]: e for e in exams if e.get("stars_released") is None}
    if unreported:
        counted = [e for e in exams if e["name"] not in unreported]
        summary = " ".join(exam_summary(e) for e in unreported.values())
        return summary + (" " + exam_batch_sentence(counted, n_good) if counted else "")
    by_name = {}
    counts = {}
    for e in exams:
        nm = e["name"]
        by_name.setdefault(nm, e)
        counts[nm] = counts.get(nm, 0) + 1
    n_cov = len(exams)
    if len(by_name) == 1:
        e0 = next(iter(by_name.values()))
        cov_note = f" (covers {n_cov} of {n_good} planets)" if n_good and n_cov < n_good else ""
        return f"Blind period test: planets were planted into {e0['stars']:,} real light curves; {e0['stars_wrong']} of {e0['stars_released']:,} recovered periods {'was' if e0['stars_wrong'] == 1 else 'were'} wrong{cov_note}."
    parts = [f"Blind tests with planted planets cover {n_cov} of {n_good} planets."]
    for nm, e in by_name.items():
        c = counts[nm]
        lbl = _exam_label(nm)
        parts.append(f"{lbl[:1].upper()+lbl[1:]}: {e['stars_wrong']} of {e['stars_released']:,} recovered periods wrong in {e['stars']:,} stars ({c} {'planet' if c == 1 else 'planets'}).")
    return " ".join(parts)


def exam_skydex_sentence(exams, n_good, *, table=False):
    """Plain-language blind period test sentence(s) for a Skydex page, without internal exam labels."""
    if not exams:
        return "Two independent searches settled each period without using any target list."
    unreported = {e["name"]: e for e in exams if e.get("stars_released") is None}
    if unreported:
        counted = [e for e in exams if e["name"] not in unreported]
        summary = " ".join(exam_summary(e) for e in unreported.values())
        return summary + (" " + exam_skydex_sentence(counted, n_good) if counted else "")
    by_name = {}
    counts = {}
    for e in exams:
        nm = e["name"]
        by_name.setdefault(nm, e)
        counts[nm] = counts.get(nm, 0) + 1
    n_cov = len(exams)
    if table:
        lines = [f"Blind tests with planted planets cover {n_cov} of {n_good} planets.", "",
                 "|Light|Wrong periods among those recovered|Stars tested|Planets here|", "|---|---|---|---|"]
        for nm, e in by_name.items():
            lines.append(f"|{_exam_label(nm)}|{e['stars_wrong']} of {e['stars_released']:,}|{e['stars']:,}|{counts[nm]}|")
        return "\n\n" + "\n".join(lines) + "\n\n"
    if len(by_name) == 1:
        e0 = next(iter(by_name.values()))
        return f"In a blind test on {e0['stars']:,} {'star' if e0['stars'] == 1 else 'stars'} with planted planets, {e0['stars_wrong']} of {e0['stars_released']:,} recovered periods {'was' if e0['stars_wrong'] == 1 else 'were'} wrong."
    lead = f"Blind tests with planted planets cover {n_cov} of {n_good} planets."
    parts = [lead]
    for nm, e in by_name.items():
        c = counts[nm]
        lbl = _exam_label(nm)
        parts.append(f"{lbl[:1].upper()+lbl[1:]}: {e['stars_wrong']} of {e['stars_released']:,} wrong in {e['stars']:,} stars ({c} {'planet' if c == 1 else 'planets'}).")
    return " ".join(parts)


def _expected_batch_title(k, n_good, n_stars, tel_list, n_gone=0, remeasured=False, *, legacy=False):
    """Independent expected unified title for Zenodo, Askully post, and batch paper (no import of batch.py)."""
    prefix = f"Turnstone Exoplanet Catalog, batch {k}: " if k >= CATALOG_FIRST_BATCH else ""
    if n_good and remeasured:
        pl_w = "Planet" if n_good == 1 else "Planets"
        t = (prefix or f"Batch {k}: ") + f"{n_good} Earlier {pl_w} Measured Again"
        if n_gone:
            t += f" ({n_gone} {'withdrawal' if n_gone == 1 else 'withdrawals'})"
        return t
    if n_good:
        ex_w = "exoplanet" if n_good == 1 else "exoplanets"
        pl_w = "planet" if n_good == 1 else "planets"
        st_w = "star" if n_stars == 1 else "stars"
        if prefix:
            t = f"{prefix}{n_good} statistically validated {pl_w} around {n_stars} {st_w} from {tel_list} light curves"
        else:
            t = f"Statistically validated {ex_w} from {tel_list} light curves, batch {k}: {n_good} {pl_w} around {n_stars} {st_w}"
        if n_gone:
            t += f" ({n_gone} {'withdrawal' if n_gone == 1 else 'withdrawals'})"
    else:
        noun = "signal" if n_gone == 1 else "signals"
        count = f"{n_gone} withdrawn {noun}"
        if legacy:
            count = f"{n_gone} {'planet' if n_gone == 1 else 'planets'} withdrawn"
        if prefix:
            t = f"{prefix}WITHDRAWN: {count} from {tel_list} light curves"
        else:
            t = f"WITHDRAWN: Statistically validated exoplanets from {tel_list} light curves, batch {k}: {count}"
    if len(t) > ASKULLY_TITLE:
        t = t.replace(" light curves", " light")
    return t


def _fmt_pm_plain(val, err_p, err_m, min_dec, max_dec):
    """Independent plain-text formatter matching Table 1 'val ± err' cells."""
    if val is None or not math.isfinite(val):
        return "not given", ()
    errs = [x for x in (err_p, err_m) if x is not None and math.isfinite(x) and x > 0]
    if not errs:
        s = f"{val:.{min_dec}f}"
        return s, (s,)
    err = max(errs)
    dec = max(min_dec, min(max_dec, -math.floor(math.log10(err))))
    sv, se = f"{val:.{dec}f}", f"{err:.{dec}f}"
    return f"{sv} ± {se}", (sv, se)


def _check_pdf_page(z_pdf, repo, k, batch_rows, good, gone, star_infos, all_ids, pdf_dates, known_urls, errs, *, pub_day="", replaced_stars=(), about=None, all_snap=None, legacy=False):
    """Fact-bind EVERY number in Batch PDF: unified title, row-bound Table 1 (with errors, Tmag, Teff, omitted constant cols),
    radius-ordered panel-bound light-curve figure(s), trimmed non-repetitive prose, + reverse trace."""
    lbl = z_pdf.name
    images, image_refs = image_rights.batch_images(repo, good)
    ptxt = subprocess.run(["pdftotext", str(z_pdf), "-"], capture_output=True, text=True, check=True).stdout
    ltxt = subprocess.run(["pdftotext", "-layout", str(z_pdf), "-"], capture_output=True, text=True, check=True).stdout
    kept_ptxt = []
    for pg in ptxt.split("\f"):
        for ln in pg.splitlines():
            s_ln = ln.strip()
            if ASKULLY_FOOTER_TEXT in s_ln and "askully.org" in s_ln:
                continue
            if re.fullmatch(r"\d{1,2}", s_ln):
                continue
            kept_ptxt.append(ln)
    ptxt_n = _norm_ws("\n".join(kept_ptxt))
    llines = ltxt.splitlines()

    n_good = len(good)
    n_stars = len({r["folder"] for r in good})
    n_batch_stars = len({r["folder"] for r in batch_rows})
    import starfolder as _sf
    sum_fpp, weighed = _sf.expected_false(repo, good), _sf.deciding(repo, good)

    tels = sorted({f.get("mission") for r in batch_rows for f in ((star_infos.get(r["star"]) or {}).get("dat_j", {}).get("files") or []) if f.get("what") == "light curve" and not f.get("error") and f.get("mission")}) or ["TESS"]
    tel_list = ", ".join(tels[:-1]) + " and " + tels[-1] if len(tels) > 1 else tels[0]
    has_k2 = "K2" in tels
    remeasured_pdf = _is_remeasured_rows(good, star_infos)
    want_title = _expected_batch_title(k, n_good, n_stars, tel_list, len(gone), remeasured=remeasured_pdf, legacy=legacy)
    if want_title not in ptxt_n:
        errs.append(f"{lbl}: title mismatch (expected {want_title!r})")

    # Keep the old prefix for sealed papers. In new ones only the planet rows are capped.
    prefix = batch_rows[:MAX_PDF_TABLE]
    shown_good = [r for r in prefix if r["status"] == "validated"]
    separate = bool(gone) and not legacy
    tbl_rows = shown_good + gone if separate else prefix
    if not legacy:
        for caption in re.findall(r"(?:Table|Figure) [0-9]+: (.*?\.)", ptxt_n):
            errs.extend(f"{lbl}: {e}" for e in _batch_caption_errors(caption, n_good, len(gone)))
    any_tbl_factor = any(has_multi_factor(r) for r in tbl_rows)
    has_tmag = any(r.get("tess_mag") is not None for r in tbl_rows)
    has_teff = any(r.get("star_teff") is not None for r in tbl_rows)
    has_pm_err = any(
        any(r.get(ek) is not None and math.isfinite(r[ek]) and r[ek] > 0 for ek in ("period_plus", "period_minus", "radius_plus", "radius_minus"))
        for r in tbl_rows
    )
    nfpp_vals = [fmt_pct_cell(r["nfpp"]) for r in tbl_rows]
    status_vals = [r["status"] for r in tbl_rows]
    show_nfpp = len(set(nfpp_vals)) > 1
    show_status = separate or len(set(status_vals)) > 1
    show_held = decided_by_another(tbl_rows)
    if show_held and DECIDING not in ptxt_n:
        errs.append(f"{lbl}: Table 1 caption does not tell what the deciding numbers are")

    tbl_num_tokens = set()
    pdf_extra_ids = set()
    for r in tbl_rows:
        pname = r["planet"]
        po_r = _po_sig_of(star_infos.get(r["star"]), pname) if remeasured_pdf else None
        disp_name = _display_planet_plain(pname, po_r) if remeasured_pdf else pname
        if po_r and po_r.get("old_name"):
            pdf_extra_ids.add(po_r["old_name"])
        if po_r and po_r.get("doi"):
            pdf_extra_ids.add(po_r["doi"])
        p_cell, p_toks = _fmt_pm_plain(r["period"], r.get("period_plus"), r.get("period_minus"), 5, 7)
        r_cell, r_toks = _fmt_pm_plain(r["radius"], r.get("radius_plus"), r.get("radius_minus"), 2, 3)
        tbl_num_tokens.update(p_toks)
        tbl_num_tokens.update(r_toks)
        cells = [disp_name, p_cell, r_cell]
        if has_tmag:
            tm_s = "---" if r.get("tess_mag") is None else f"{r['tess_mag']:.2f}"
            if r.get("tess_mag") is not None:
                tbl_num_tokens.add(tm_s)
            cells.append(tm_s)
        if has_teff:
            te_s = "---" if r.get("star_teff") is None else f"{r['star_teff']:.0f}"
            if r.get("star_teff") is not None:
                tbl_num_tokens.add(te_s)
            cells.append(te_s)
        cells += [
            fmt_odds_cell(r["pub_fpp"]),
            fmt_odds_cell(r["gaia_fpp"]),
            fmt_odds_cell(r["full_alone"]),
        ]
        if any_tbl_factor:
            cells.append(fmt_odds_cell(r["with_factor"]) if has_multi_factor(r) else "same")
        if show_nfpp:
            cells.append(fmt_pct_cell(r["nfpp"]))
        if show_held:
            for k_ in ("fpp_held_against_limit", "nfpp_held_against_limit"):
                cells.append(fmt_pct_cell(r[k_]))
                _add_fpp(tbl_num_tokens, r[k_])
        if remeasured_pdf:
            cells.append(po_r["doi"] if po_r and po_r.get("doi") else "---")
        if show_status:
            cells.append(r["status"])
        cell_rxs = [re.escape(c).replace(r"\ %", r"\s*%").replace(r"\ ±\ ", r"\s*±\s*") for c in cells]
        row_rx = re.compile(r"^\s*" + r"\s+".join(cell_rxs) + r"\s*$")
        if not any(row_rx.match(ln) for ln in llines):
            errs.append(f"{lbl}: Table 1 row mismatch for {pname} (expected {' | '.join(cells)})")

    # 1b. Table 1 caption checks for omitted constant columns
    if not show_status and not show_nfpp and tbl_rows:
        subj = "This planet" if len(tbl_rows) == 1 else "All listed planets"
        be_v, have_v = ("is", "has") if len(tbl_rows) == 1 else ("are", "have")
        want_const = f"{subj} {be_v} {status_vals[0]} and {have_v} NFPP {fmt_pct_words(tbl_rows[0]['nfpp'])}."
        if want_const not in ptxt_n:
            errs.append(f"{lbl}: Table 1 caption missing constant-column summary {want_const!r}")
    elif not show_status and tbl_rows:
        subj = "This planet is" if len(tbl_rows) == 1 else "All listed planets are"
        want_const = f"{subj} {status_vals[0]}."
        if want_const not in ptxt_n:
            errs.append(f"{lbl}: Table 1 caption missing constant Status summary {want_const!r}")
    elif not show_nfpp and tbl_rows:
        subj = "This planet has" if len(tbl_rows) == 1 else "All listed planets have"
        if separate:
            subj = "This signal has" if len(tbl_rows) == 1 else "All listed signals have"
        want_const = f"{subj} NFPP {fmt_pct_words(tbl_rows[0]['nfpp'])}."
        if want_const not in ptxt_n:
            errs.append(f"{lbl}: Table 1 caption missing constant NFPP summary {want_const!r}")

    if separate:
        n_shown = len(shown_good)
        shown = f"{n_shown} of {n_good}" if n_shown < n_good else str(n_good)
        validated = f"{shown} validated {'planet' if n_good == 1 else 'planets'} and " if good else ""
        withdrawn = f"{len(gone)} withdrawn {'signal' if len(gone) == 1 else 'signals'}"
        table_count = validated + withdrawn
        if f"Table 1: Batch {k}: {table_count}." not in ptxt_n:
            errs.append(f"{lbl}: Table 1 caption must count {table_count}")
        if good:
            verb = "is not drawn and appears" if len(gone) == 1 else "are not drawn and appear"
            note = f"The {withdrawn} {verb} at the end of Table 1."
            for figure in re.split(r"Figure \d+: ", ptxt_n)[1:]:
                if figure.startswith("Folded light curves") and note not in figure:
                    errs.append(f"{lbl}: figure caption missing {note!r}")
    else:
        count = f"all {len(batch_rows)}" if len(batch_rows) <= MAX_PDF_TABLE else f"the first {MAX_PDF_TABLE} of {len(batch_rows)}"
        table_count = f"{count} {'planet' if len(batch_rows) == 1 else 'planets'}"

    # 2. Panel-bound light-curve figure(s), independently ordered by planet radius ascending
    fig_rows = [r for r in batch_rows if r["status"] == "validated"] or batch_rows
    shown_fig = sorted(fig_rows, key=lambda r: (r["radius"] if r.get("radius") is not None else float("inf"), r["planet"]))[:MAX_PDF_FIG]
    n_fig = len(shown_fig)
    if n_fig <= 24:
        fig_chunks = [shown_fig] if shown_fig else []
    else:
        n_fp = (n_fig + PDF_FIG_PER_PAGE - 1) // PDF_FIG_PER_PAGE
        per_p = (n_fig + n_fp - 1) // n_fp
        fig_chunks = [shown_fig[i : i + per_p] for i in range(0, n_fig, per_p)]

    def _panel_info(r, compact):
        st_tag = f"  {r['status'].upper()}" if r["status"] != "validated" else ""
        title_s = f"{r['planet']}{st_tag}"
        if compact:
            per_s = "not given" if r["period"] is None else f"{r['period']:.2f}"
            rad_s = "not given" if r["radius"] is None else f"{r['radius']:.2f}"
            sub_s = f"R={rad_s} P={per_s} d FPP {fmt_pct_cell(r['fpp'])}"
        else:
            per_s = "not given" if r["period"] is None else f"{r['period']:.4f}"
            rad_s = "not given" if r["radius"] is None else f"{r['radius']:.2f}"
            sub_s = f"P = {per_s} d, R = {rad_s} R_E, FPP {fmt_pct_cell(r['fpp'])}"
        rec = repo / r["folder"] / "record"
        nn = r["planet"][-2:]
        fold_p, mod_p = rec / f"planet_{nn}_fold.csv", rec / f"planet_{nn}_model.csv"
        axis_s = ""
        if fold_p.is_file():
            fold = [[float(v) for v in ln.split(",")[:3]] for ln in fold_p.read_text().splitlines()[1:] if ln.strip()]
            model = [[float(v) for v in ln.split(",")[:2]] for ln in mod_p.read_text().splitlines()[1:] if ln.strip()] if mod_p.is_file() else []
            if fold:
                low = min([q[1] - q[2] for q in fold] + [q[1] for q in model])
                up = max(q[1] + q[2] for q in fold)
                axis_s = f"{fold[0][0]:.1f}..{fold[-1][0]:.1f} h; {low:.0f}..{up:.0f} ppm" if compact else f"{fold[0][0]:.1f} to {fold[-1][0]:.1f} h from mid-transit; {low:.0f} to {up:.0f} ppm"
        return title_s, sub_s, axis_s

    fig_page_nums = set()
    p_start = 1
    for pno, ch in enumerate(fig_chunks, 1):
        p_end = p_start + len(ch) - 1
        if len(fig_chunks) > 1:
            fig_page_nums.update((str(p_start), str(p_end), str(n_fig)))
            want_p_cap = f"ordered by planet radius (panels {p_start}-{p_end} of {n_fig})."
            if want_p_cap not in ptxt_n:
                errs.append(f"{lbl}: light-curve page {pno} caption missing {want_p_cap!r}")
        p_start = p_end + 1
        n_c = len(ch)
        step = 1 if n_c == 1 else (2 if n_c <= 8 else (4 if n_c <= 24 else (5 if n_c <= 40 else 6)))
        compact = step >= 5
        for idx in range(0, n_c, step):
            pair = ch[idx : idx + step]
            infos = [_panel_info(r, compact) for r in pair]
            tok_re = lambda s: r"\s+".join(re.escape(w) for w in s.split())
            hdr_rx = re.compile(r"^\s*" + r"\s+".join(tok_re(inf[0]) for inf in infos) + r"\s*$")
            t_idx = next((li for li, ln in enumerate(llines) if hdr_rx.match(ln)), None)
            if t_idx is None:
                errs.append(f"{lbl}: light-curve panel header missing or out of radius order for {', '.join(r['planet'] for r in pair)}")
                continue
            non_empty = [ln for ln in llines[t_idx + 1 : t_idx + 25] if ln.strip()]
            if len(non_empty) < 2:
                errs.append(f"{lbl}: light-curve incomplete panel lines for {pair[0]['planet']}")
                continue
            sub_ln, axis_ln = non_empty[0], non_empty[1]
            pos_s, pos_a = 0, 0
            for r_i, inf in zip(pair, infos):
                pos_s = sub_ln.find(inf[1], pos_s)
                if pos_s < 0:
                    errs.append(f"{lbl}: light-curve subtitle mismatch for {r_i['planet']} (expected {inf[1]!r})")
                    break
                pos_s += len(inf[1])
                if inf[2]:
                    pos_a = axis_ln.find(inf[2], pos_a)
                    if pos_a < 0:
                        errs.append(f"{lbl}: light-curve axis mismatch for {r_i['planet']} (expected {inf[2]!r})")
                        break
                    pos_a += len(inf[2])

    # 3. Full PDF prose fact-binding (trimmed, non-repetitive)
    n_sectors = sum(
        sum(1 for f in ((star_infos.get(sn) or {}).get("dat_j", {}).get("files") or []) if f.get("what") == "light curve" and not f.get("error"))
        for sn in sorted({r["star"] for r in batch_rows})
    )
    total_tr = sum(int(round(r["transits"])) for r in batch_rows if r["transits"] is not None)
    src_sets = [
        {s.get("group") or s["name"] for s in verdict.searched_sources((star_infos.get(sn) or {}).get("prior_j"))}
        for sn in sorted({r["star"] for r in (good or batch_rows)})
        if star_infos.get(sn)
    ]
    n_every = len(set.intersection(*src_sets)) if src_sets else 0
    n_some = len(set().union(*src_sets) - set.intersection(*src_sets)) if src_sets else 0
    exams = [
        s["exam"]
        for r in good
        for s in ((star_infos.get(r["star"]) or {}).get("doc", {}).get("signals") or [])
        if s["name"] == r["planet"] and (s.get("exam") or {}).get("name")
    ]
    n_exam_cov = len(exams)
    sw_sum = switched_off_summary(repo, good) if good else dict(by_off={}, n_sensitivity=0, n_total=0)

    mast_days, gaia_days = [], []
    for sn in sorted({r["star"] for r in batch_rows}):
        st_i = star_infos.get(sn)
        if not st_i:
            continue
        for part in ((st_i["dat_j"].get("parts") or {}).values()):
            if isinstance(part, dict) and part.get("at"):
                mast_days.append(str(part["at"])[:10])
        for gk in ("gaia_dr4", "gaia_dr3"):
            part = (st_i["cat_j"].get("parts") or {}).get(gk)
            if isinstance(part, dict) and part.get("at"):
                gaia_days.append(str(part["at"])[:10])
    fmt_acc = lambda ds: f"accessed on {ds[0]}" if ds and min(ds) == max(ds) else (f"accessed from {min(ds)} to {max(ds)}" if ds else "access date not given")
    mast_acc, gaia_acc = fmt_acc(mast_days), fmt_acc(gaia_days)

    # Check cut meta-project / duplicated items are ABSENT in the batch PDF
    for forbidden_s, why_f in (
        ("Key evidence:", "Key evidence repeats Method and must be omitted"),
        ("recording addresses and checksums", "Method must not mention recording addresses and checksums"),
        ("recalculated every fitted value", "What was checked must not carry meta Local check line"),
        ("SOPHIE", "PDF must not carry SOPHIE/ELODIE line"),
        ("ELODIE", "PDF must not carry SOPHIE/ELODIE line"),
        ("orbits.py", "running prose must not name orbits.py"),
        ("programs' rules", 'prose must not say "programs\' rules"'),
        ("Licence: all input data are open", "Data must not repeat Licence line (once in Reproducing is enough)"),
    ):
        if forbidden_s in ptxt_n:
            errs.append(f"{lbl}: {why_f}")
    if re.search(r"Version\s+[^\s,]+,\s+updated\s+\d{4}-\d{2}-\d{2}:", ptxt_n):
        errs.append(f"{lbl}: redundant living-text version line still present at end of PDF")
    if re.search(r"(?i)\bexam\s*[23]\b", ptxt_n):
        errs.append(f"{lbl}: PDF still contains internal label exam 2/3")

    if good:
        p_lo, p_hi = min(r["period"] for r in good), max(r["period"] for r in good)
        r_lo, r_hi = min(r["radius"] for r in good), max(r["radius"] for r in good)
        span_txt = f"with a radius of {r_lo:.2f} Earth radii and an orbital period of {p_lo:.2f} days" if n_good == 1 else f"with radii of {r_lo:.2f} to {r_hi:.2f} Earth radii and orbital periods of {p_lo:.2f} to {p_hi:.2f} days"
        helped = [r for r in good if r["alone"] is not None and r["fpp"] is not None and r["alone"] >= 0.015 and r["fpp"] < 0.015]
        q_star = "its star" if n_good == 1 else ("their star" if n_stars == 1 else "their stars")
        sel_s = selection_sentence(n_good, (about or {}).get("total_passed_rules"))
        cat_list = [
            "the TESS Input Catalog" if "TESS" in tels else "the Transiting Exoplanet Survey Satellite (TESS) Input Catalog",
            *(["the Kepler Input Catalog"] if "Kepler" in tels else []),
            *(["the Ecliptic Plane Input Catalog (EPIC)"] if "K2" in tels else []),
        ]
        cats_s = cat_list[0] if len(cat_list) == 1 else ", ".join(cat_list[:-1]) + " and " + cat_list[-1]
        gaia_cat_s = f"({gaia_acc}) and {cats_s}." if len(cat_list) == 1 else f"({gaia_acc}). Star properties also use {cats_s}."
        must_have = [
            *([
                f"I first published these {n_good} {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} one by one in December 2026",
                "Here I measure them again with one program; nothing here is a new discovery.",
                f"Do these {n_good} earlier planets in batch {k} still pass statistical validation",
                f"All {n_good} earlier {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} pass again, {span_txt}.",
            ] if remeasured_pdf else [
                f"{'Does' if n_good == 1 else 'Do'} {n_good} ",
                f"in batch {k} come from {'a planet' if n_good == 1 else 'planets'} around {q_star}",
                f"I statistically validate {n_good} {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'}, {span_txt}.",
            ]),
            "false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent",
            f"(MAST), {mast_acc}. The batch uses {n_sectors} light-curve {'file' if n_sectors == 1 else 'files'} covering {total_tr} {'transit' if total_tr == 1 else 'transits'} across {n_batch_stars} {'star' if n_batch_stars == 1 else 'stars'}.",
            gaia_cat_s,
            *([f"Selection: {sel_s}"] if sel_s else []),
            "jointly modelling periodic dips, single dips, and stellar baselines with planet occurrence priors",
            "calibrated false-period chance below 1 percent",
            "quadratic limb-darkened transit model",
            "shrunk pixel-noise covariances",
            "weighting unseen bound companions by the chance Gaia would miss them",
            "Require FPP below 1.5 percent, NFPP below 0.1 percent, signal-to-noise at least 7",
            "I require a Gaia mass limit" if any((r["radius"] or 0) >= verdict.RADIUS for r in good) else "radius below 8 Earth radii",
            f"Table 1 lists {table_count} in batch {k}",
            "ordered by planet radius",
            *([] if separate else [f"Table 1: Planets in batch {k}."]),
            f"Across the {n_good} validated {'planet' if n_good == 1 else 'planets'}, summed FPP values predict {sum_fpp:.2f} false positives in this batch.",
            (f"automated searches checked {n_every} public archives for every star" + (f" and {n_some} more for some stars" if n_some else "")) if n_every else f"searches before first publication checked {n_some} public archives across these stars",
            "Statistical validation is not dynamical confirmation.",
            "This work has not been reviewed by referees for a journal.",
            "I used the images listed in this paper" if images else "I used no high-resolution images or spectra from observers " + ("(ExoFOP)." if "Exoplanet Follow-up Observing Program (ExoFOP)" in ptxt_n else "(Exoplanet Follow-up Observing Program, ExoFOP)."),
            "Zenodo archive: version 1.0.0 packaged with this PDF.",
        ]
        if any(r.get("gaia_dr4") for r in batch_rows):
            must_have.append("Gaia Data Release 4 (DR4)")
        if helped:
            hnames = _join_names([r["planet"] for r in helped[:4]]) if len(helped) <= 4 else f"{', '.join(r['planet'] for r in helped[:3])} and {len(helped)-3} more"
            h_star_w = "its star" if len({r["folder"] for r in helped}) == 1 else "their stars"
            must_have.append(f"For {hnames}, counting the other signals of {h_star_w} lowers FPP below 1.5 percent")
        if weighed:
            must_have.append(_sf.deciding_sentence(repo, good))
        if gone:
            must_have.append(withdrawn if separate else f"{len(gone)} earlier {'planet' if len(gone) == 1 else 'planets'}")
        if exams:
            must_have.append(exam_batch_sentence(exams, n_good))
            must_have += [giants] if (giants := giant_exam(exams)) else []
        if sw_sum["n_sensitivity"] > 0:
            sens_who = f"all {n_good} validated planets" if sw_sum["n_sensitivity"] == n_good else f"{sw_sum['n_sensitivity']} of {n_good} validated planets"
            must_have.append(f"Sensitivity checks: {sens_who} were rerun")
        remaining = n_good - len(shown_good) if separate else max(0, len(batch_rows) - MAX_PDF_TABLE)
        if remaining:
            noun = "planet is" if separate and remaining == 1 else "planets are"
            must_have.append(f"The remaining {remaining} {noun} in the batch table")
        if len(fig_rows) > MAX_PDF_FIG:
            must_have.append(f"Remaining {len(fig_rows) - MAX_PDF_FIG} light curves are in the star folders")
        # Each key caveat/fact appears AT MOST ONCE in the batch PDF
        for once_s in (
            "not been reviewed by referees for a journal",
            "Statistical validation is not dynamical confirmation",
            "Exoplanet Follow-up Observing Program",
            "With public TRICERATOPS alone",
            "false positives in this batch",
            "passed all validation rules",
            "unpublished step that checks Gaia epoch positions",
        ):
            cnt = ptxt_n.count(once_s)
            if cnt > 1:
                errs.append(f"{lbl}: repeated {cnt} times (must appear once): {once_s!r}")
    else:
        must_have = [
            f"records the withdrawal of {len(gone)} earlier",
            f"Batch {k} withdraws {len(gone)} previously validated",
            f"The batch uses {n_sectors} light-curve {'file' if n_sectors == 1 else 'files'} covering {total_tr} {'transit' if total_tr == 1 else 'transits'} across {n_batch_stars} {'star' if n_batch_stars == 1 else 'stars'}.",
            f"Table 1 lists {table_count} in batch {k}",
        ]
        if any(r.get("gaia_dr4") for r in batch_rows):
            must_have.append("Gaia Data Release 4 (DR4)")
    for needle in must_have:
        if needle not in ptxt_n:
            errs.append(f"{lbl}: prose mismatch, missing {needle!r}")
    _check_ai_present(ptxt_n, (about or {}).get("ai"), lbl, errs)

    # 4. Exhaustive reverse trace on PDF text (no global _PUBLISHED_LIMITS bypass!)
    orb_pdf = orbits_only_planets(repo, good) if good else []
    unpub_pdf = [p for p in (unpublished_method_planets(repo, good) if good else []) if p not in orb_pdf]
    if orb_pdf:
        want_orb_pdf = orbits_sentence_batch(orb_pdf, n_good)
        if want_orb_pdf not in ptxt_n:
            errs.append(f"{lbl}: missing Gaia epoch-astrometry sentence {want_orb_pdf!r}")
    em_pdf = []
    for r in good:
        for em in exominer_low_scores(repo / r["folder"], r["planet"][-2:], period=r["period"]):
            em_pdf.append((r["planet"], em["score"]))
    if em_pdf:
        want_em_pdf = exominer_sentence_batch(em_pdf, n_good)
        if want_em_pdf not in ptxt_n:
            errs.append(f"{lbl}: missing ExoMiner++ low-score sentence {want_em_pdf!r}")
    pdf_allow = {str(k), "1", "1.5", "0.1", "7", "8"} | tbl_num_tokens | fig_page_nums
    if remeasured_pdf:
        pdf_allow.add("2026")
        pdf_dates = set(pdf_dates) | {"December 2026"}
        all_ids = set(all_ids) | pdf_extra_ids
    if em_pdf:
        pdf_allow.add("0.5")
        if len(em_pdf) <= 3:
            for _, sc in em_pdf:
                _add_val(pdf_allow, sc, (".2f",))
        else:
            _add_val(pdf_allow, len(em_pdf))
    for cnt in (len(batch_rows), n_good, len(gone), n_stars, n_batch_stars, n_sectors, total_tr, n_every, n_some, n_exam_cov, sw_sum["n_sensitivity"], len(unpub_pdf), len(orb_pdf)):
        _add_val(pdf_allow, cnt)
    n_pass_pub_pdf, gaia_need_pdf = gaia_limits_needed_planets(repo, good) if good else (0, [])
    if gaia_need_pdf:
        _add_val(pdf_allow, n_pass_pub_pdf)
        _add_val(pdf_allow, len(gaia_need_pdf))
        _add_val(pdf_allow, n_good-n_pass_pub_pdf-len(gaia_need_pdf))
    if (about or {}).get("total_passed_rules"):
        _add_val(pdf_allow, about["total_passed_rules"])
    if good:
        _add_val(pdf_allow, min(r["period"] for r in good), (".2f", ".4f", ".5f"))
        _add_val(pdf_allow, max(r["period"] for r in good), (".2f", ".4f", ".5f"))
        _add_val(pdf_allow, min(r["radius"] for r in good), (".2f",))
        _add_val(pdf_allow, max(r["radius"] for r in good), (".2f",))
        _add_val(pdf_allow, sum_fpp, (".2f",))
        pdf_allow.update(f"{percent_digits(v)}" for v in weighed.values())
    if separate:
        _add_val(pdf_allow, len(shown_good))
        _add_val(pdf_allow, n_good - len(shown_good))
    elif len(batch_rows) > MAX_PDF_TABLE:
        _add_val(pdf_allow, MAX_PDF_TABLE)
        _add_val(pdf_allow, len(batch_rows) - MAX_PDF_TABLE)
    if len(fig_rows) > MAX_PDF_FIG:
        _add_val(pdf_allow, MAX_PDF_FIG)
        _add_val(pdf_allow, len(fig_rows) - MAX_PDF_FIG)
    exam_counts = {}
    for ex_i in exams:
        exam_counts[ex_i["name"]] = exam_counts.get(ex_i["name"], 0) + 1
        for m_ex in re.finditer(r"\d+", _exam_label(ex_i.get("name"))):
            pdf_allow.add(m_ex.group(0))
        _add_val(pdf_allow, ex_i.get("stars"))
        _add_val(pdf_allow, ex_i.get("stars_wrong"))
        _add_val(pdf_allow, ex_i.get("stars_released"))
    for c_ex in exam_counts.values():
        _add_val(pdf_allow, c_ex)
    pdf_allow.update(re.findall(r"\d+(?:\.\d+)?", giant_exam(exams)))
    for slot in sw_sum["by_off"].values():
        _add_val(pdf_allow, len(slot["tested"]))
        _add_val(pdf_allow, len(slot["fell"]))
        _add_val(pdf_allow, len(slot["stayed"]))
        for rec_s in slot["fell"]:
            _add_fpp(pdf_allow, rec_s["fpp"])
            _add_fpp(pdf_allow, rec_s["nfpp"])
    for r in batch_rows:
        _add_val(pdf_allow, r["period"], (".5f", ".4f", ".2f"))
        _add_val(pdf_allow, r["radius"], (".2f",))
        _add_val(pdf_allow, r["transits"], (".0f",))
        _add_fpp(pdf_allow, r["fpp"])
        _add_fpp(pdf_allow, r["nfpp"])
        _add_fpp(pdf_allow, r["pub_fpp"])
        _add_fpp(pdf_allow, r.get("gaia_fpp"))
        _add_fpp(pdf_allow, r.get("full_alone"))
        _add_fpp(pdf_allow, r.get("with_factor"))
    for r in shown_fig:
        rec = repo / r["folder"] / "record"
        nn = r["planet"][-2:]
        fold_p, mod_p = rec / f"planet_{nn}_fold.csv", rec / f"planet_{nn}_model.csv"
        if fold_p.is_file():
            fold = [[float(v) for v in ln.split(",")[:3]] for ln in fold_p.read_text().splitlines()[1:] if ln.strip()]
            model = [[float(v) for v in ln.split(",")[:2]] for ln in mod_p.read_text().splitlines()[1:] if ln.strip()] if mod_p.is_file() else []
            if fold:
                _add_val(pdf_allow, fold[0][0], (".1f",))
                _add_val(pdf_allow, fold[-1][0], (".1f",))
                low = min([q[1] - q[2] for q in fold] + [q[1] for q in model])
                up = max(q[1] + q[2] for q in fold)
                _add_val(pdf_allow, low, (".0f",))
                _add_val(pdf_allow, up, (".0f",))
    for r in gone:
        st_i = star_infos.get(r["star"])
        if st_i:
            wobj = (st_i["status_j"].get("signals") or {}).get(r["planet"][-2:]) or {}
            for m in re.finditer(r"\d+(?:\.\d+)?", str(wobj.get("why") or "")):
                pdf_allow.add(m.group(0))
    import doubts as _doubts
    b_doubts = _doubts.batch_paper_doubts(repo, batch_rows)
    if b_doubts:
        for n in _doubts.batch_doubt_counts(b_doubts):
            _add_val(pdf_allow, n)
    pdf_ids = set(all_ids)
    pdf_dates_all = set(pdf_dates)
    has_ov_fig = (z_pdf.parent.parent / "fig_overview.pdf").is_file() or (repo / "batches" / f"batch-{k:03d}" / "overview.pdf").is_file()
    known_nea = HERE / "known_planets_nea.csv.gz"
    if has_ov_fig and known_nea.is_file():
        import overview as _ov
        ov_rows = [dict(planet=r["planet"], status=r["status"], period_days=r.get("period"), radius_earth=r.get("radius")) for r in (all_snap or batch_rows)]
        ov_nums, ov_ids, ov_dates = _ov.chart_tokens(ov_rows, known_nea, highlight={r["planet"] for r in good})
        pdf_allow.update(ov_nums)
        pdf_ids.update(ov_ids)
        for d_ov in ov_dates:
            pdf_dates_all.update(_date_variants(d_ov))
    listed_refs = {_norm_ws(first_evidence.reference(h, r["first_evidence"])) for r in batch_rows if r.get("first_evidence") and first_evidence.details(r["first_evidence"])["first_listing_note"]
                   for h in first_evidence.listers(r["first_evidence"])[:3]}
    _check_pdf_references(ptxt, lbl, errs, image_refs.values(), listed_refs)
    if images:
        ptxt = check_image_rows(ptxt, images, lbl, errs)
    ptxt = check_giant_pdf(ptxt, ltxt, repo, good, lbl, errs, frozen=k == 16)
    _trace_numbers(ptxt, pdf_allow, lbl, errs, known_ids=pdf_ids, known_dates=pdf_dates_all, known_versions={"1.0.0"}, known_urls=known_urls, is_pdf=True)


def check_numbers(repo, package=None):
    checks = number_checks(repo)
    errors = next(checks)
    return errors if package is None else checks.send(package)


def number_checks(repo):
    """ONE gate for every visible number across every generated page and table:
      Star README.md, Star RULES.md, Front README.md, Batch READMEs, all planets*.csv,
      Skydex .md (YAML + body), catalog.csv, Zenodo metadata HTML, askully-post.json,
      Batch PDF (row-bound Table 1, panel-bound Figure 1, all prose), and look.html.
    Every number is structurally bound to its planet/fact AND reverse-traced to the record."""
    import source_sentences
    repo, errs = Path(repo), []
    stars_dir = repo / "stars"
    if not stars_dir.is_dir():
        yield errs
        yield errs
        return

    about = json.loads((repo / "about.json").read_text()) if (repo / "about.json").is_file() else {}
    log_rows = [json.loads(x) for x in (repo / "log.jsonl").read_text().splitlines() if x.strip()] if (repo / "log.jsonl").is_file() else []
    judge_v = (repo / "JUDGE").read_text().strip() if (repo / "JUDGE").is_file() else ""

    by_planet = {}
    all_ids = {
        "README.md", "RULES.md", "CHANGELOG.md", "log.jsonl", "basis.json", "again.py", "findings.py",
        "catalog.csv", "prior_sources.csv", "planets.csv", "record/prior.json",
    }
    known_urls = {"https://askully.org", "https://mast.stsci.edu/", "https://gea.esac.esa.int/archive/"}
    if about.get("address"):
        known_urls.add(about["address"])
    if judge_v:
        all_ids.update((judge_v, f"programs/{judge_v}"))
    all_dates = set()
    known_batches = set()
    doi_by_batch = {}
    star_infos = {}

    for lr in log_rows:
        all_dates.update(_date_variants((lr.get("at") or "")[:10]))
        if lr.get("doi"):
            all_ids.add(lr["doi"])
            known_urls.add(f"https://doi.org/{lr['doi']}")
            if lr.get("what") == "published" and lr.get("star"):
                doi_by_batch[lr["star"]] = lr["doi"]
        if lr.get("what") == "batch" and lr.get("batch"):
            known_batches.add(lr["batch"])
            all_ids.add(lr["batch"])
        if lr.get("star"):
            all_ids.add(lr["star"])
        added = re.fullmatch(r"added signal (\d\d(?:, \d\d)*)", lr.get("why") or "")
        if added and set(added[1].split(", ")) <= {p.rsplit(".", 1)[-1] for p in lr.get("planets") or {}}:    # the front page tells the log's reason; the numbers in it are those of planets in the same line
            all_ids.add(lr["why"])
    if about.get("orcid"):
        all_ids.update((about["orcid"], f"ORCID {about['orcid']}"))
        known_urls.add(f"https://orcid.org/{about['orcid']}")

    import starfolder as _sf
    # 1. Per-star checks (README.md + RULES.md)
    bib_names = _bib_cite_names()
    for star in sorted(p for p in stars_dir.iterdir() if p.is_dir()):
        readme = (star / "README.md").read_text() if (star / "README.md").is_file() else ""
        finding_errors = source_sentences.check(star/"record", readme)
        errs.extend(f"{star.name}/README.md: {msg}" for msg in finding_errors)
        jpath = star / f"{star.name}.json"
        if not jpath.is_file():
            continue
        info = _collect_star_record(star)
        star_infos[star.name] = info
        all_ids.update(info["ids"])
        all_dates.update(info["dates"])
        doc, v_sigs, how, who = info["doc"], info["v_sigs"], info["how"], info["who"]
        rules_md = (star / "RULES.md").read_text() if (star / "RULES.md").is_file() else ""
        star_vals = (doc.get("star") or {}).get("values") or {}
        dist = (star_vals.get("star_distance") or {}).get("value")
        star_teff = (star_vals.get("star_temperature") or {}).get("value")
        if star_teff is None:
            star_teff = ((info["star_j"].get("values") or {}).get("star_temperature") or {}).get("value")

        readme_rows = {r[0]: r for r in _parse_md_tables(readme) if len(r) >= 6}
        sigs = doc.get("signals") or []
        t3_star_map = {s["number"]: three_odds(star, s["number"], sv=v_sigs.get(s["number"])) for s in sigs}
        held_map = _sf.held(star/"record")
        any_star_factor = any(has_multi_factor(t3_star_map[s["number"]]) for s in sigs)
        for s in sigs:
            pname, n = s["name"], s["number"]
            vals = s.get("values") or {}
            rec_p = json.loads((star / "record" / f"planet_{n}.json").read_text()) if (star / "record" / f"planet_{n}.json").is_file() else {}
            pvals = rec_p.get("values") or {}
            gv = lambda d_, k, part="value": (d_.get(k) or {}).get(part)
            per, rad = gv(vals, "period"), gv(vals, "planet_radius")
            fpp = (s.get("odds") or {}).get("fpp")
            alone = (s.get("odds") or {}).get("alone")
            nfpp = (s.get("odds") or {}).get("nfpp")
            pub = s.get("public_triceratops") or {}
            st_str = (s.get("status") or {}).get("what") or s.get("verdict", "").lower()
            star_all_names, _ = _record_star_names(who)
            planet_aliases = [x.strip() for x in (s.get("names") or []) if x and x.strip() and x.strip() != pname]
            id_str_p = "; ".join(dict.fromkeys([pname, *planet_aliases, *star_all_names]))
            t3, held_ = t3_star_map[n], held_map.get(n) or {}
            _check_held(held_, v_sigs.get(n) or {}, f"stars/{star.name}: {pname}", errs)
            by_planet[pname] = dict(
                star=star.name, folder=f"stars/{star.name}", planet=pname,
                first_doi=(s.get("previous_publication") or {}).get("doi") or "",
                other_names="; ".join(x for x in (s.get("names") or []) if x != pname),
                identifiers=id_str_p,
                star_names="; ".join((doc.get("names") or [])[:8]),
                exam_name=(s.get("exam") or {}).get("name") or "none for this light",
                tic=who.get("tic"), gaia_dr4=who.get("gaia_dr4_source_id"), tess_mag=who.get("tess_mag"), star_teff=star_teff,
                ra_deg=(doc.get("star") or {}).get("ra_deg"), dec_deg=(doc.get("star") or {}).get("dec_deg"),
                period=per, period_plus=gv(vals, "period", "err_plus"), period_minus=gv(vals, "period", "err_minus"),
                epoch=gv(vals, "epoch"), epoch_plus=gv(vals, "epoch", "err_plus"), epoch_minus=gv(vals, "epoch", "err_minus"),
                duration=gv(vals, "duration"), depth=gv(vals, "depth"),
                radius=rad, radius_plus=gv(vals, "planet_radius", "err_plus"), radius_minus=gv(vals, "planet_radius", "err_minus"),
                orbit_au=gv(pvals, "orbit_au"), temperature=gv(vals, "temperature"),
                transits=gv(vals, "transits_used"), distance=dist,
                fpp=fpp, alone=alone, nfpp=nfpp, fpp_held_against_limit=held_.get("fpp"), nfpp_held_against_limit=held_.get("nfpp"), pub_fpp=t3["public"], gaia_fpp=t3["gaia"], full_alone=t3["full"], factor=t3["factor"], with_factor=t3["with_factor"], pub_nfpp=pub.get("nfpp"),
                first_listed_by=(s.get("listed_first") or {}).get("who"),
                first_evidence=how["signals"][n].get("first_evidence"),
                first_listing_state=(how["signals"][n].get("first_evidence") or {}).get("state"),
                **first_evidence.details(how["signals"][n].get("first_evidence")),
                listed_first_state=(s.get("listed_first") or {}).get("state"),
                listed_first_when=(s.get("listed_first") or {}).get("when"),
                status=st_str,
            )
            # Forward row check on Star README.md table (3 unboosted odds + 4th factor column only if any signal has factor != 1)
            row = readme_rows.get(pname)
            if not row:
                errs.append(f"stars/{star.name}/README.md: missing table row for {pname}")
            else:
                if per is not None and row[1] != f"{per:.5f}":
                    errs.append(f"stars/{star.name}/README.md: {pname} period {row[1]!r} != {per:.5f}")
                if rad is not None and row[2] != f"{rad:.2f}":
                    errs.append(f"stars/{star.name}/README.md: {pname} radius {row[2]!r} != {rad:.2f}")
                if row[3] != fmt_odds_cell(t3["public"]):
                    errs.append(f"stars/{star.name}/README.md: {pname} public FPP {row[3]!r} != {fmt_odds_cell(t3['public'])!r}")
                if row[4] != fmt_odds_cell(t3["gaia"]):
                    errs.append(f"stars/{star.name}/README.md: {pname} Gaia-limits FPP {row[4]!r} != {fmt_odds_cell(t3['gaia'])!r}")
                if row[5] != fmt_odds_cell(t3["full"]):
                    errs.append(f"stars/{star.name}/README.md: {pname} full FPP {row[5]!r} != {fmt_odds_cell(t3['full'])!r}")
                if any_star_factor:
                    want_wf = fmt_odds_cell(t3["with_factor"]) if has_multi_factor(t3) else "same"
                    if len(row) < 8 or row[6] != want_wf:
                        errs.append(f"stars/{star.name}/README.md: {pname} with-factor FPP {row[6] if len(row) >= 7 else ''!r} != {want_wf!r}")
                    if len(row) < 8 or row[7] != st_str:
                        errs.append(f"stars/{star.name}/README.md: {pname} status {row[7] if len(row) >= 8 else ''!r} != {st_str!r}")
                else:
                    if len(row) < 7 or row[6] != st_str:
                        errs.append(f"stars/{star.name}/README.md: {pname} status {row[6] if len(row) >= 7 else ''!r} != {st_str!r}")
        # Structural prose + RULES.md + SVG numeric tick checks
        _check_star_prose(star, info, readme, rules_md, errs, about=about)
        import starfolder as _sf
        if who.get("name"):
            for s in sigs:
                n = s["number"]
                svg_p = star / f"{_file_of(who['name'], n)}_transit.svg"
                if svg_p.is_file() and (star / "record" / f"planet_{n}.json").is_file():
                    want_svg_t = _svg_texts(_sf.picture(star, n))
                    got_svg_t = _svg_texts(svg_p.read_text())
                    if got_svg_t != want_svg_t:
                        errs.append(f"stars/{star.name}/{svg_p.name}: SVG text/tick labels mismatch against record")
        # Exhaustive reverse number trace on Star README.md and RULES.md
        star_ver, _, _ = _star_version_info(how, doc)
        star_ids = set(info["ids"]) | {"README.md", "RULES.md", "basis.json", "again.py", "twice.py", "record/prior.json", "record/prior_old.json"}
        star_allow_rm = _star_allowlist(info, star, False)
        star_dates_rm = set(info["dates"])
        star_urls_rm = set(known_urls)
        po_j = info.get("prior_old_j") or {}
        if verdict.is_prior_old(po_j):
            star_dates_rm.add("December 2026")
            star_allow_rm.add("2026")
            for orec in po_j.get("old_records") or []:
                if orec.get("url"):
                    star_urls_rm.add(orec["url"])
                if orec.get("doi"):
                    star_ids.add(orec["doi"])
                    star_urls_rm.add(f"https://doi.org/{orec['doi']}")
            for ps in (po_j.get("signals") or {}).values():
                if ps.get("old_name"):
                    star_ids.add(ps["old_name"])
                if ps.get("url"):
                    star_urls_rm.add(ps["url"])
                if ps.get("doi"):
                    star_ids.add(ps["doi"])
                    star_urls_rm.add(f"https://doi.org/{ps['doi']}")
                if ps.get("old_period_d") is not None:
                    _add_val(star_allow_rm, float(ps["old_period_d"]))
                    star_allow_rm.add(f"{float(ps['old_period_d']):.5f}")
                if ps.get("old_radius_rearth") is not None:
                    _add_val(star_allow_rm, float(ps["old_radius_rearth"]))
                    star_allow_rm.add(f"{float(ps['old_radius_rearth']):.2f}")
        dp = star / "record/doubts.json"
        if dp.is_file():
            ddoc = json.loads(dp.read_text())
            ecr = ddoc.get("earlier_claims_read") or {}
            if ecr.get("works_read"):
                _add_val(star_allow_rm, int(ecr["works_read"]))
                for x in ecr.get("notable") or []:
                    if x.get("url"):
                        star_urls_rm.add(x["url"])
                    for m in re.finditer(r"\d+(?:\.\d+)?", str(x.get("label") or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9._:-]*\d[A-Za-z0-9._:-]*\b", str(x.get("label") or "")):
                        star_ids.add(m.group(0))
            for d in ddoc.get("doubts") or []:
                # Exact facts have already been checked. Their numbers must
                # not authorize any other statement on the page.
                if "fact" in d and not finding_errors:
                    d = {"our_measurement": d["our_measurement"]}
                who_d = d.get("who") or {}
                if who_d.get("url"):
                    star_urls_rm.add(who_d["url"])
                if who_d.get("date"):
                    star_dates_rm |= _date_variants(who_d["date"])
                for txt in (who_d.get("work"), who_d.get("version"), d.get("meaning"), d.get("exact_text"), (d.get("our_measurement") or {}).get("text"), (d.get("our_measurement") or {}).get("file")):
                    for m in re.finditer(r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", str(txt or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9._-]*\d[A-Za-z0-9._-]*\b", str(txt or "")):
                        star_ids.add(m.group(0))
            for of in ddoc.get("other_fpp") or []:
                if of.get("url"):
                    star_urls_rm.add(of["url"])
                for txt in (of.get("sentence"), of.get("doi"), of.get("row")):
                    for m in re.finditer(r"\d+(?:\.\d+)?", str(txt or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9._:/-]*\d[A-Za-z0-9._:/-]*\b", str(txt or "")):
                        star_ids.add(m.group(0))
        for sig in doc.get("signals") or []:
            we = verdict._waves_explanation(verdict.explained_waves(star / "record", sig["number"]), sig["number"])
            if we:
                for txt in (we.get("sentence"), we.get("reason"), we.get("by")):
                    for m in re.finditer(r"\d+(?:\.\d+)?", str(txt or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9._:/-]*\d[A-Za-z0-9._:/-]*\b", str(txt or "")):
                        star_ids.add(m.group(0))
            for oe in verdict.explained_odds(star / "record", sig["number"]):
                if oe.get("url"):
                    star_urls_rm.add(oe["url"])
                if oe.get("date"):
                    star_dates_rm |= _date_variants(oe["date"])
                if oe.get("date_human"):
                    star_dates_rm.add(str(oe["date_human"]))
                if oe.get("table"):
                    star_ids.add(str(oe["table"]))
                for txt in (oe.get("paper"), oe.get("cite"), oe.get("light"), oe.get("reason"), *(oe.get("page_sentences") or ())):
                    for m in re.finditer(r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", str(txt or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b(?:[A-Za-z][A-Za-z0-9._:/-]*\d[A-Za-z0-9._:/-]*|\d{4}[a-z])\b", str(txt or "")):
                        star_ids.add(m.group(0))
        ro_p = star / "record/refereed_odds.json"
        if ro_p.is_file():
            ro_doc = json.loads(ro_p.read_text())
            for re_e in ro_doc.get("entries") or ():
                if re_e.get("url"):
                    star_urls_rm.add(re_e["url"])
                if re_e.get("doi"):
                    star_ids.add(str(re_e["doi"]))
                    star_urls_rm.add(f"https://doi.org/{re_e['doi']}")
                if re_e.get("date"):
                    star_dates_rm |= _date_variants(re_e["date"])
                if re_e.get("date_human"):
                    star_dates_rm.add(str(re_e["date_human"]))
                for txt in (re_e.get("table"), re_e.get("paper"), re_e.get("cite"), re_e.get("light"), re_e.get("text")):
                    for m in re.finditer(r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", str(txt or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b(?:[A-Za-z][A-Za-z0-9._:/-]*\d[A-Za-z0-9._:/-]*|\d{4}[a-z])\b", str(txt or "")):
                        star_ids.add(m.group(0))
        kp_p = star / "record/known_planets.json"
        if kp_p.is_file():
            kp_doc = json.loads(kp_p.read_text())
            if kp_doc.get("day"):
                star_dates_rm |= _date_variants(kp_doc["day"])
            for kp in kp_doc.get("planets") or []:
                _add_val(star_allow_rm, kp.get("pl_orbper"), (".2f",))
                if kp.get("url"):
                    star_urls_rm.add(kp["url"])
                for txt in (kp.get("pl_name"), kp.get("disc_refname")):
                    for m in re.finditer(r"\d+(?:\.\d+)?", str(txt or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9._:/-]*\d[A-Za-z0-9._:/-]*\b", str(txt or "")):
                        star_ids.add(m.group(0))
        for sv_n in info["v_sigs"]:
            for c in counted_companions(star/"record", sv_n):
                _add_val(star_allow_rm, c["sep"], (".2f",))
                if c["dmag"] is not None:
                    _add_val(star_allow_rm, c["dmag"], (".1f",))
                _add_val(star_allow_rm, c["pixel"], (".2g",))
                for m in re.finditer(r"\d+(?:\.\d+)?", c["band"]+" "+c["address"]):
                    star_allow_rm.add(m.group(0))
                for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9._:/-]*\d[A-Za-z0-9._:/-]*\b", c["band"]+" "+c["address"]):
                    star_ids.add(m.group(0))
        lc_p = star / "record/listed_companions.json"
        if lc_p.is_file():
            lc_doc = json.loads(lc_p.read_text())
            for note in lc_doc.get("companions") or ():
                if note.get("date"):
                    star_dates_rm |= _date_variants(note["date"])
                _add_val(star_allow_rm, note.get("sep_arcsec"), (".2f", ".1f"))
                _add_val(star_allow_rm, note.get("dmag"), (".1f", ".2f"))
                _add_val(star_allow_rm, note.get("if_counted_nfpp"), (".2g", ".3g"))
                other_s = note.get("other_side_star") or {}
                _add_val(star_allow_rm, other_s.get("mag"), (".1f", ".2f"))
                if note.get("matched_id"):
                    star_ids.add(str(note["matched_id"]))
                for txt in (*(note.get("catalogues_checked") or ()), note.get("instrument"), note.get("band"), other_s.get("band")):
                    for m in re.finditer(r"\d+(?:\.\d+)?", str(txt or "")):
                        star_allow_rm.add(m.group(0))
                    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9._:/-]*\d[A-Za-z0-9._:/-]*\b", str(txt or "")):
                        star_ids.add(m.group(0))
        # Neighbours the pixels rule out and leave open, counted again from the record; a page that hides an open one is wrong
        for sv in info["v_sigs"].values():
            for x in sv.get("rules") or []:
                if m := re.match(r"(\d+) neighbours excluded, (\d+) not, (\d+) could not", str(x.get("why") or "")):
                    out_n, open_n = int(m[1]), int(m[2])+int(m[3])
                    star_allow_rm |= {str(out_n), str(out_n+open_n)}
                    if open_n and "pixel images show that" in readme and "comes from this star" in readme:
                        errs.append(f"stars/{star.name}/README.md: says the pixels place the dip on this star, but {open_n} neighbours are open")
                    if open_n and "pixel images rule out" in readme and f"{out_n} of {out_n+open_n}" not in readme:
                        errs.append(f"stars/{star.name}/README.md: the count of neighbours ruled out is not {out_n} of {out_n+open_n}")
        for sig in doc.get("signals") or []:
            ex_nm = (sig.get("exam") or {}).get("name")
            if ex_nm:
                for m_ex in re.finditer(r"\d+", _exam_label(ex_nm)):
                    star_allow_rm.add(m_ex.group(0))
        giants = [s for s in info["doc"]["signals"] if not s.get("status") and (verdict.number(s, "planet_radius") or 0) >= verdict.RADIUS]
        mass_rows = [giant_row(star, s["name"]) for s in giants]
        readme = check_giant_rows(readme, mass_rows, f"stars/{star.name}/README.md", errs)
        # Why a giant needs a limit on its mass: word for word on both pages, and only then its numbers are done with.
        for says in (_sf.giant_size(s["name"], s) for s in giants):
            errs.extend(f"stars/{star.name}/{page}: missing, changed or repeated: {says}" for page, text in (("README.md", readme), ("RULES.md", rules_md)) if text and text.count(says) != 1)
            readme, rules_md = readme.replace(says, "", 1), rules_md.replace(says, "", 1)
        # The first Why bullet was checked in full against the transit rows.
        # Trace every other number without admitting these values elsewhere.
        traced = readme
        if verified := info.get("verified_dips"):
            traced = re.sub(r"(?m)(^## Why [^\n]+\n\n)" + re.escape(verified) + "$", r"\1", readme, count=1)
        if not finding_errors:
            traced = "\n".join(line for line in traced.splitlines()
                               if source_sentences.LINK not in line and source_sentences.REPLIES not in line)
            if source_sentences.seal(star/"record"):
                import doubts as _doubts    # published by an older program and checked above word for word
                traced = traced.replace(source_sentences.section_text(readme, _doubts.HEADING), "", 1)
        # Remove only the complete block verified against the stored observations.
        image_errors = image_rights.page_errors(readme, star/"record")
        errs.extend(f"stars/{star.name}/README.md: {e}" for e in image_errors)
        if not image_errors and (images := image_rights.page_section(star/"record")):
            traced = traced.replace(images, "", 1)
        # The sentence on the star's velocity is worked out again from the record: it stands there word for word, and only then its numbers are done with.
        if moved := _sf.velocity_sentence(star / "record", info["star_j"]):
            if moved not in traced:
                errs.append(f"stars/{star.name}/README.md: the sentence on the varying velocity is not the one of the record")
            traced = traced.replace(moved, "", 1)
        for sig in info["doc"]["signals"]:    # so are the lines on a period that somebody else gives twice as long
            listing = ((info["how"].get("signals") or {}).get(sig["number"]) or {}).get("first_evidence")
            says = _sf.period_passage(star / "record", sig["name"], sig["number"], listing)
            if says not in traced:
                errs.append(f"stars/{star.name}/README.md: the lines on the period of {sig['name']} are not those of the record")
            traced = traced.replace(says, "", 1)
        for says in _sf.other_signals(star / "record", json.loads((star/"record/identity.json").read_text())["name"]):
            if says not in traced:
                errs.append(f"stars/{star.name}/README.md: the lines on another signal of the star are not those of the record")
            traced = traced.replace(says, "", 1)
        _trace_numbers(traced, star_allow_rm, f"stars/{star.name}/README.md", errs, known_ids=star_ids, known_dates=star_dates_rm, known_versions={star_ver}, known_sigs=info["sig_tags"], known_urls=star_urls_rm)
        errs.extend(check_silent_sources(readme, info["prior_j"], f"stars/{star.name}/README.md", how=how))
        if rules_md:
            # Light parts and release labels named by the rules themselves (TESS S40, S1751 = the special week of January 2026, Kepler Q3/DR25, K2 C5)
            parts = {m for sv in info["v_sigs"].values() for x in sv.get("rules") or [] for m in re.findall(r"\b(?:S\d{1,4}|[QC]\d{1,2}|DR\d{1,2})\b", str(x.get("why") or ""))}
            parts.update(label for sv in info["v_sigs"].values() for rule in sv.get("rules") or []
                         for label in _rule_table_ids(str(rule.get("why") or "")))
            rules_md = check_giant_rows(rules_md, mass_rows, f"stars/{star.name}/RULES.md", errs)
            rules_allow = _star_allowlist(info, star, True) | star_allow_rm
            _trace_numbers(rules_md, rules_allow, f"stars/{star.name}/RULES.md", errs, known_ids=star_ids | bib_names | parts, known_dates=info["dates"] | star_dates_rm, known_versions={star_ver}, known_sigs=info["sig_tags"], known_urls=star_urls_rm)

    # 2. Root planets*.csv checks
    star_to_batch = {s: r["batch"] for r in log_rows if r.get("what") == "batch" for s in (r.get("stars") or ())}
    planet_to_batch = _own_batch(repo, by_planet, star_to_batch)
    root_csvs = sorted(repo.glob("planets*.csv"))
    for pcsv in root_csvs:
        all_ids.add(pcsv.name)
        _check_csv_against_records(pcsv, by_planet, errs, pcsv.name, expected_planets=list(by_planet) if len(root_csvs) == 1 else None, expected_batch=planet_to_batch, known_batches=known_batches)

    # 3. Front README.md forward + prose + reverse trace
    front_path = repo / "README.md"
    if front_path.is_file():
        front_txt = front_path.read_text()
        if revised_front(front_txt):
            front_txt = front_txt.replace(GIANT_FRONT_DR4, GIANT_FRONT)
        all_rows_list = list(by_planet.values())
        good_all = [r for r in all_rows_list if r["status"] == "validated"]
        gone_all = [r for r in all_rows_list if r["status"] != "validated"]
        batches = [r for r in log_rows if r.get("what") == "batch"]
        n_good_all, n_stars_all = len(good_all), len({r["folder"] for r in good_all})
        front_ver = f"{int(batches[-1]['batch'].split('-')[-1])}.0.0" if batches else "0.1.0"
        front_day = (log_rows[-1].get("at") or "")[:10] if log_rows else "1970-01-01"
        last_ev = log_rows[-1] if log_rows else {}
        f_what = last_change(last_ev)
        if not re.search(rf"lists {n_good_all} (?:statistically validated )?{'planet' if n_good_all == 1 else 'planets'} around {n_stars_all} {'star' if n_stars_all == 1 else 'stars'}\b", front_txt):
            errs.append(f"README.md: intro count mismatch (expected {n_good_all} planets around {n_stars_all} stars)")
        if f"Version {front_ver}, updated {front_day}: {f_what}." not in front_txt:
            errs.append(f"README.md: version line mismatch (expected Version {front_ver}, updated {front_day}: {f_what}.)")
        _check_ai_present(front_txt, about.get("ai"), "README.md", errs)
        if batches:
            last_bk = int(batches[-1]["batch"].split("-")[-1])
            if f"## Batch {last_bk}" not in front_txt:
                errs.append(f"README.md: missing '## Batch {last_bk}' heading")
        # The front page says how many results changed, and CHANGELOG.md tells the whole log
        if (want_ch := changes_sentence(log_rows)) not in front_txt:
            errs.append(f"README.md: sentence on changes mismatch (expected {want_ch!r})")
        if (repo / "CHANGELOG.md").is_file() and (repo / "CHANGELOG.md").read_text() != changelog(log_rows, about.get("address")):
            errs.append("CHANGELOG.md: differs from what log.jsonl tells")
        # Verify DOI hrefs and program links in Front README.md (catches N14!)
        for bname, bdoi in doi_by_batch.items():
            want_dlnk = f"[{bdoi}](https://doi.org/{bdoi})"
            if want_dlnk not in front_txt:
                errs.append(f"README.md: missing DOI link {want_dlnk!r} for {bname}")
        if judge_v:
            for want_plnk in (
                f"[basis.json](programs/{judge_v}/src/astronomy/basis.json)",
                f"[again.py](programs/{judge_v}/src/astronomy/again.py)",
                f"[findings.py](programs/{judge_v}/src/astronomy/findings.py)",
                f"[twice](programs/{judge_v}/tools/twice)",
            ):
                if want_plnk not in front_txt:
                    errs.append(f"README.md: missing program link {want_plnk!r}")
        batch_by_name = {b["batch"]: b for b in batches}
        seen_front_planets = set()
        for row in _parse_md_tables(front_txt):
            if len(row) in (5, 6) and row[0] in by_planet:
                seen_front_planets.add(row[0])
                ref = by_planet[row[0]]
                off = 1 if len(row) == 6 else 0
                if off:
                    want_tic = f"TIC {ref['tic']}" if ref.get("tic") else ""
                    if row[1] != want_tic:
                        errs.append(f"README.md: {row[0]} TIC {row[1]!r} != {want_tic!r}")
                if ref["period"] is not None and row[1 + off] != f"{ref['period']:.5f}":
                    errs.append(f"README.md: {row[0]} period {row[1 + off]!r} != {ref['period']:.5f}")
                if ref["radius"] is not None and row[2 + off] != f"{ref['radius']:.2f}":
                    errs.append(f"README.md: {row[0]} radius {row[2 + off]!r} != {ref['radius']:.2f}")
                if ref["fpp"] is not None and row[3 + off] != fmt_pct_cell(ref["fpp"]):
                    errs.append(f"README.md: {row[0]} FPP {row[3 + off]!r} != {fmt_pct_cell(ref['fpp'])!r}")
                if row[4 + off] != ref["status"]:
                    errs.append(f"README.md: {row[0]} status {row[4 + off]!r} != {ref['status']!r}")
                if f"[{row[0]}]({ref['folder']}/README.md)" not in front_txt:
                    errs.append(f"README.md: broken star href for {row[0]}")
            elif len(row) == 4 and row[0] in batch_by_name:
                be = batch_by_name[row[0]]
                if row[1] != be["at"][:10]:
                    errs.append(f"README.md: All batches {row[0]} day {row[1]!r} != {be['at'][:10]!r}")
                if row[2] != str(be.get("planets")):
                    errs.append(f"README.md: All batches {row[0]} planets {row[2]!r} != {be.get('planets')!r}")
                want_doi = doi_by_batch.get(row[0], "not yet")
                if row[3] != want_doi:
                    errs.append(f"README.md: All batches {row[0]} DOI {row[3]!r} != {want_doi!r}")
                if f"[{row[0]}](batches/{row[0]}/README.md)" not in front_txt:
                    errs.append(f"README.md: broken batch href for {row[0]}")
        # Ensure all expected planets in New / last Batch / Withdrawn tables are present
        expected_front_p = {r["planet"] for r in all_rows_list if (not planet_to_batch.get(r["planet"])) or (batches and planet_to_batch.get(r["planet"]) == batches[-1]["batch"]) or r["status"] != "validated"}
        missing_fp = sorted(expected_front_p - seen_front_planets)
        if missing_fp:
            errs.append(f"README.md: missing planet row(s): {', '.join(missing_fp[:5])}")
        f_allow = set()
        _add_val(f_allow, n_good_all)
        _add_val(f_allow, n_stars_all)
        _add_val(f_allow, len(gone_all))
        ch_sets = change_sets(log_rows)
        for ch_k in ("withdrawn", "results", "again"):
            ch_n = sum(len(c[ch_k]) for c in ch_sets)
            if ch_n:
                _add_val(f_allow, ch_n)
        if about.get("total_passed_rules"):
            _add_val(f_allow, about["total_passed_rules"])
        arch = about.get("archive") or {}
        if arch.get("listed") and arch.get("compared") == n_good_all and arch.get("in_it") == 0:
            _add_val(f_allow, int(arch["listed"]))
            f_allow.add(f"{100*n_good_all/int(arch['listed']):.1f}")
            if arch.get("day"):
                all_dates |= _date_variants(arch["day"])
            known_urls.add("https://exoplanetarchive.ipac.caltech.edu/")
        if n_good_all > 20:
            f_allow.add("10")
        n_pass_pub_f, gaia_need_f = gaia_limits_needed_planets(repo, good_all) if good_all else (0, [])
        orb_front = orbits_only_planets(repo, good_all) if good_all else []
        unpub_front = [p for p in (unpublished_method_planets(repo, good_all) if good_all else []) if p not in orb_front]
        if gaia_need_f:
            f_allow.update(("1.5", str(n_pass_pub_f), str(len(gaia_need_f)), str(len(good_all)-n_pass_pub_f-len(gaia_need_f))))
        if orb_front:
            f_allow.add("1.5")
        if len(orb_front) > 3:
            _add_val(f_allow, len(orb_front))
        if len(unpub_front) > 3:
            _add_val(f_allow, len(unpub_front))
        _add_val(f_allow, sum(not planet_to_batch.get(p) for p in by_planet))    # new since the last batch: counted, as the page counts them
        for b in batches:
            _add_val(f_allow, int(b["batch"].split("-")[-1]))
            _add_val(f_allow, b.get("planets"))
        for ref in all_rows_list:
            _add_val(f_allow, ref["period"], (".5f",))
            _add_val(f_allow, ref["radius"], (".2f",))
            _add_fpp(f_allow, ref["fpp"])
        for lr in log_rows[-20:]:
            for snum in (lr.get("signals") or ()):
                f_allow.add(str(snum))
            for field in (lr.get("why"), lr.get("to"), lr.get("by")):
                if field:
                    for m in re.finditer(r"\d+(?:\.\d+)?", str(field)):
                        f_allow.add(m.group(0))
        # Also verify planets.html if present (every planet name, TIC, period, radius, FPP, and README href)
        phtml = repo / "planets.html"
        if phtml.is_file():
            htxt = phtml.read_text()
            validated = [r for r in all_rows_list if r["status"] == "validated"]
            if frozen_index("planets.html", htxt):
                check_giant_rows(htxt, giant_rows(repo, validated), "planets.html", errs)
            else:
                summary = "<details><summary>Gaia mass limit</summary>"
                giants = [r for r in validated if is_giant(r)]
                if htxt.count(summary) != len(giants) or "Because giant planets" in htxt:
                    errs.append("planets.html: unexpected Gaia mass statement")
                for r in giants:
                    note = html.escape(giant_short(*giant_cell(repo, r)))
                    link = f"<a href='{html.escape(r['folder'])}/RULES.md'>RULES</a>"
                    if htxt.count(note) != 1 or link + summary + note + "</details>" not in htxt:
                        errs.append(f"planets.html: missing, changed or repeated Gaia mass statement for {r['planet']}")
            for r in all_rows_list:
                pl = r["planet"]
                if pl not in htxt:
                    errs.append(f"planets.html: missing planet {pl}")
                if f"{r['folder']}/README.md" not in htxt:
                    errs.append(f"planets.html: missing README link for {pl}")
                if r.get("tic") and f"TIC {r['tic']}" not in htxt:
                    errs.append(f"planets.html: missing TIC {r['tic']} for {pl}")
                if r.get("period") is not None and f"{r['period']:.5f}" not in htxt:
                    errs.append(f"planets.html: missing period {r['period']:.5f} for {pl}")
                if r.get("radius") is not None and f"{r['radius']:.2f}" not in htxt:
                    errs.append(f"planets.html: missing radius {r['radius']:.2f} for {pl}")
                if r.get("fpp") is not None and fmt_pct_cell(r["fpp"]) not in htxt:
                    errs.append(f"planets.html: missing FPP {fmt_pct_cell(r['fpp'])} for {pl}")
                deciding = "".join(f"<td>{'' if r.get(k) is None else fmt_pct_cell(r[k])}</td>" for k in ("fpp_held_against_limit", "nfpp_held_against_limit"))
                if f"{deciding}<td>{r['status']}</td><td><a href='{r['folder']}/RULES.md'>" not in htxt:
                    errs.append(f"planets.html: the numbers held against the limits are missing for {pl}")
        shown = [r for r in all_rows_list if r["planet"] in seen_front_planets and r["status"] == "validated"]
        if frozen_index("README.md", front_txt):
            front_txt = check_giant_rows(front_txt, giant_rows(repo, shown), "README.md", errs)
        else:
            sentence = GIANT_FRONT.format(judge=judge_v)
            if (front_txt.count(sentence) != int(any(map(is_giant, shown))) or "Because giant planets" in front_txt
                    or GIANT_TEST in front_txt or GIANT_HEAD[1] in front_txt or "| Gaia mass limits |" in front_txt):
                errs.append("README.md: missing, changed or unexpected Gaia mass statement")
            front_txt = front_txt.replace(sentence, "")
        _trace_numbers(front_txt, f_allow, "README.md", errs, known_ids=all_ids, known_dates=all_dates | _date_variants(front_day), known_versions={front_ver}, known_urls=known_urls)

    # 4. Batch READMEs and frozen batch CSVs in repo/batches/ (including N10!)
    if (repo / "batches").is_dir():
        for bdir in sorted((repo / "batches").glob("batch-*")):
            bk = int(bdir.name.split("-")[-1])
            b_ev = next((r for r in log_rows if r.get("what") == "batch" and r.get("batch") == bdir.name), {})
            b_stars = set(b_ev.get("stars") or ())
            b_day = (b_ev.get("at") or "")[:10]
            b_csv_status = {}
            for cp in sorted(bdir.glob("planets*.csv")):
                all_ids.add(cp.name)
                with cp.open(newline="") as fh:
                    for crow in csv.DictReader(fh):
                        if crow.get("planet"):
                            b_csv_status[crow["planet"]] = crow.get("status", "")
                _check_csv_against_records(cp, by_planet, errs, f"batches/{bdir.name}/{cp.name}", expected_status=b_csv_status, expected_batch=bdir.name, known_batches=known_batches)
            bmd = bdir / "README.md"
            if not bmd.is_file():
                continue
            btxt = bmd.read_text()
            b_rows = [dict(r, status=b_csv_status.get(r["planet"], r["status"])) for r in by_planet.values() if r["star"] in b_stars and (not b_csv_status or r["planet"] in b_csv_status)]
            b_good = [r for r in b_rows if r["status"] == "validated"]
            b_gone = [r for r in b_rows if r["status"] != "validated"]
            b_remeas = _is_remeasured_rows(b_good, star_infos)
            first_b = btxt.splitlines()[0].strip() if btxt.splitlines() else ""
            if b_good:
                if b_remeas:
                    want_bh = f"# Batch {bk}, {b_day}: {len(b_good)} Earlier {'Planet' if len(b_good) == 1 else 'Planets'} Measured Again"
                else:
                    want_bh = f"# Batch {bk}, {b_day}: {len(b_good)} statistically validated {'planet' if len(b_good) == 1 else 'planets'}"
            else:
                want_bh = f"# WITHDRAWN (Batch {bk}, {b_day}): {len(b_gone)} withdrawn {'planet' if len(b_gone) == 1 else 'planets'}"
                if "## Withdrawn signals since the last batch" in btxt:
                    want_bh = f"# WITHDRAWN (Batch {bk}, {b_day}): {len(b_gone)} withdrawn {'signal' if len(b_gone) == 1 else 'signals'}"
            if b_day and first_b != want_bh:
                errs.append(f"batches/{bdir.name}/README.md: heading {first_b!r} != {want_bh!r}")
            if b_remeas and "nothing here is a new discovery" not in btxt:
                errs.append(f"batches/{bdir.name}/README.md: missing 'nothing here is a new discovery'")
            if b_day:
                want_bv_new = f"Version 1.0.0, updated {b_day}: batch {bk}:"
                want_bv_old = f"Version {bk}.0.0, updated {b_day}: batch {bk}:"
                if want_bv_new not in btxt and want_bv_old not in btxt:
                    errs.append(f"batches/{bdir.name}/README.md: missing {want_bv_new!r}")
                if b_good and f"{len(b_good)} validated {'planet' if len(b_good) == 1 else 'planets'} added or updated" not in btxt:
                    errs.append(f"batches/{bdir.name}/README.md: version change-line missing '{len(b_good)} validated'")
                if b_gone and f"{len(b_gone)} withdrawn" not in btxt:
                    errs.append(f"batches/{bdir.name}/README.md: version change-line missing '{len(b_gone)} withdrawn'")
            _check_ai_present(btxt, page_about(about, [star_infos[r["star"]]["how"] for r in b_rows if r["star"] in star_infos], btxt).get("ai"), f"batches/{bdir.name}/README.md", errs)
            seen_b_planets = set()
            b_extra_ids, b_extra_urls = set(), set()
            for row in _parse_md_tables(btxt):
                can_p = _canonical_planet_from_cell(row[0], by_planet) if len(row) in (5, 6, 7) else None
                if can_p:
                    if can_p in seen_b_planets:
                        errs.append(f"batches/{bdir.name}/README.md: duplicate planet row {can_p!r}")
                    seen_b_planets.add(can_p)
                    ref = by_planet[can_p]
                    want_st = b_csv_status.get(can_p, ref["status"])
                    off = 1 if len(row) in (6, 7) else 0
                    st_idx = 6 if len(row) == 7 else (4 + off)
                    if off:
                        want_tic = f"TIC {ref['tic']}" if ref.get("tic") else ""
                        if row[1] != want_tic:
                            errs.append(f"batches/{bdir.name}/README.md: {can_p} TIC {row[1]!r} != {want_tic!r}")
                    if ref["period"] is not None and row[1 + off] != f"{ref['period']:.5f}":
                        errs.append(f"batches/{bdir.name}/README.md: {can_p} period {row[1 + off]!r} != {ref['period']:.5f}")
                    if ref["radius"] is not None and row[2 + off] != f"{ref['radius']:.2f}":
                        errs.append(f"batches/{bdir.name}/README.md: {can_p} radius {row[2 + off]!r} != {ref['radius']:.2f}")
                    if ref["fpp"] is not None and row[3 + off] != batch_percent(ref["fpp"], b_ev):
                        errs.append(f"batches/{bdir.name}/README.md: {can_p} FPP {row[3 + off]!r} != {batch_percent(ref['fpp'], b_ev)!r}")
                    if row[st_idx] != want_st:
                        errs.append(f"batches/{bdir.name}/README.md: {can_p} status {row[st_idx]!r} != {want_st!r}")
                    if f"[{row[0]}](../../{ref['folder']}/README.md)" not in btxt:
                        errs.append(f"batches/{bdir.name}/README.md: broken star href for {can_p}")
            missing_bp = sorted({r["planet"] for r in b_rows} - seen_b_planets)
            if missing_bp:
                errs.append(f"batches/{bdir.name}/README.md: missing planet row(s): {', '.join(missing_bp[:5])}")
            b_allow = {str(bk), str(len(b_good)), str(len(b_gone))}
            b_dates = all_dates | _date_variants(b_day)
            if b_remeas:
                b_allow.add("2026")
                b_dates.add("December 2026")
                for ref in b_rows:
                    po_s = _po_sig_of(star_infos.get(ref["star"]), ref["planet"])
                    if po_s:
                        if po_s.get("old_name"):
                            b_extra_ids.add(po_s["old_name"])
                        if po_s.get("doi"):
                            b_extra_ids.add(po_s["doi"])
                            b_extra_urls.add(f"https://doi.org/{po_s['doi']}")
                        if po_s.get("url"):
                            b_extra_urls.add(po_s["url"])
            latest_b = max((lr.get("batch") or "" for lr in log_rows if lr.get("what") == "batch"), default="")
            if b_ev.get("total_passed_rules"):
                b_allow.add(str(b_ev["total_passed_rules"]))
            elif bdir.name != latest_b:
                m_tp = re.search(r"of (\d+) (?:signals )?that passed", btxt)
                if m_tp and int(m_tp[1]) > 0:
                    b_allow.add(m_tp[1])
            if about.get("total_passed_rules"):
                b_allow.add(str(about["total_passed_rules"]))
            if b_ev.get("planets") is not None:
                b_allow.add(str(b_ev["planets"]))
            for ref in b_rows:
                _add_val(b_allow, ref["period"], (".5f",))
                _add_val(b_allow, ref["radius"], (".2f",))
                if ref["fpp"] is not None:
                    b_allow.add(_norm_num(batch_percent(ref["fpp"], b_ev).split()[-2]))
            btxt = check_giant_table(btxt, repo, b_good, f"batches/{bdir.name}/README.md", errs, frozen=bk == 16)
            _trace_numbers(btxt, b_allow, f"batches/{bdir.name}/README.md", errs, known_ids=all_ids | b_extra_ids, known_dates=b_dates, known_versions={"1.0.0", f"{bk}.0.0"}, known_urls=known_urls | b_extra_urls)

    later = []
    errs.extend(check_first_lister(repo, later=later))
    for line in later:    # a correction of its own; it does not hold the planets of this batch
        print(f"to correct on a published page: {line}", file=sys.stderr, flush=True)
    # A freeze may continue here only after verifying the same repository bytes.
    package = yield errs
    # 5. Package checks (catalog.csv, prior_sources.csv, corrections.md, planets.csv, Skydex YAML+body, Zenodo metadata, askully-post.json, Batch PDF, look.html)
    if package is not None:
        pkg = Path(package)
        m_bk = re.search(r"batch-(\d+)", pkg.name)
        bk = int(m_bk[1]) if m_bk else 1
        known_batches.add(pkg.name)
        all_ids.add(pkg.name)
        pkg_urls = set(known_urls)
        pkg_ids = set(all_ids)
        # Extract pinned commit from PACKAGE.txt (if present) or repo HEAD
        pkg_commit = None
        if (pkg / "PACKAGE.txt").is_file():
            mc = re.search(r"commit ([0-9a-f]{7,40})", (pkg / "PACKAGE.txt").read_text().splitlines()[0])
            if mc:
                pkg_commit = mc[1]
        if not pkg_commit and (repo / ".git").exists():
            r_h = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True)
            if r_h.returncode == 0 and r_h.stdout.strip():
                pkg_commit = r_h.stdout.strip()
        if pkg_commit:
            pkg_ids.update((pkg_commit, f"commit {pkg_commit}"))
            if about.get("address"):
                pkg_urls.add(f"{about['address']}/tree/{pkg_commit}")
                if judge_v:
                    pkg_urls.add(f"{about['address']}/blob/{pkg_commit}/programs/{judge_v}/src/astronomy/basis.json")

        b_stars = next((set(r["stars"]) for r in log_rows if r.get("what") == "batch" and r.get("batch") == pkg.name), set())
        # Determine which stars in this batch were replaced (updated) since the previous batch
        replaced_since = []
        seen_prev_b = {}
        for lr in log_rows:
            if lr.get("what") == "batch":
                if lr.get("batch") == pkg.name:
                    break
                seen_prev_b = {}
            elif lr.get("what") in ("added", "replaced", "withdrawn"):
                s_k = lr.get("star")
                seen_prev_b[s_k] = "withdrawn" if lr["what"] == "withdrawn" else (seen_prev_b.get(s_k) if seen_prev_b.get(s_k) == "added" else lr["what"])
        replaced_since = [s_k for s_k, w_k in seen_prev_b.items() if w_k == "replaced"]

        z_csv = next((pkg / "zenodo_upload").glob("*_planets.csv"), None) if (pkg / "zenodo_upload").is_dir() else None
        z_csv_rows = []
        if z_csv:
            with z_csv.open(newline="") as fh:
                z_csv_rows = list(csv.DictReader(fh))
        z_status = {r["planet"]: r["status"] for r in z_csv_rows if r.get("planet")}
        z_names = set(z_status) if z_status else None
        z_star_to_batch = {}
        z_withdrawn = set()    # (star, number) withdrawn before this batch was frozen
        for lr in log_rows:
            if lr.get("what") == "withdrawn":
                z_withdrawn.update((lr.get("star"), str(n_)) for n_ in lr.get("signals") or ())
            elif lr.get("what") in ("added", "replaced"):
                z_withdrawn -= {(lr.get("star"), str(n_)) for n_ in lr.get("signals") or ()}
            if lr.get("what") == "batch" and lr.get("batch"):
                for s_ in lr.get("stars") or ():
                    z_star_to_batch[s_] = lr["batch"]
                if lr["batch"] == pkg.name:
                    break
        z_planet_to_batch = _own_batch(repo, by_planet, z_star_to_batch)
        if z_csv:
            _check_csv_against_records(z_csv, by_planet, errs, z_csv.name, expected_status=z_status, expected_batch=z_planet_to_batch, known_batches=known_batches)
        # a planet that an earlier batch published is not counted again when its star gets another planet
        told_before = {x["planet"] for b in (repo / "batches").glob("batch-*") if int(b.name.split("-")[-1]) < bk for f in b.glob("planets*.csv") for x in csv.DictReader(f.open(newline="")) if x.get("status") == "validated"}
        gains = {ref["star"] for p, ref in by_planet.items() if ref["status"] == "validated" and p not in told_before}
        batch_rows = []
        for pname, ref in by_planet.items():
            if z_names is not None and pname not in z_names:
                continue
            if b_stars and ref["star"] in b_stars and not (ref["status"] == "validated" and pname in told_before and ref["star"] in gains):
                batch_rows.append(dict(ref, status=z_status.get(pname, ref["status"])))
        if not batch_rows:
            batch_rows = [dict(ref, status=z_status.get(p, ref["status"])) for p, ref in by_planet.items() if z_names is None or p in z_names]
        good = [r for r in batch_rows if r["status"] == "validated"]
        gone = [r for r in batch_rows if r["status"] != "validated"]
        # Do not impose new caption checks on published papers. For withdrawals the
        # sealed README distinguishes the two layouts even before a DOI is logged.
        readme = repo / "batches" / pkg.name / "README.md"
        legacy = pkg.name in doi_by_batch
        if gone and readme.is_file():
            legacy = "## Withdrawn since the last batch" in readme.read_text()
        # The whole catalogue as it stood at this batch: for the overview chart and the corrections on earlier pages.
        # The record on Zenodo names only the planets of its own paper (owner, 31 December 2026).
        all_snap = [dict(ref, status=z_status.get(p) or ("withdrawn" if (Path(ref["folder"]).name, p[-2:]) in z_withdrawn else ref["status"])) for p, ref in by_planet.items() if p in z_status or p in z_planet_to_batch]
        z_own = {x["planet"] for f in (repo / "batches" / pkg.name).glob("planets*.csv") for x in csv.DictReader(f.open(newline=""))}
        if z_csv and z_own and set(z_status) != z_own:
            errs.append(f"{z_csv.name}: names {len(set(z_status) - z_own)} planets of other batches and lacks {len(z_own - set(z_status))} of this one: a record lists only its own planets")
        # 5.0 Release gate: every validated planet in the package must have all three odds computed
        errs.extend(check_three_odds(repo, good))

        # 5a. Skydex .md page(s) (single or multi-part for > SKYDEX_PER_PAGE planets) + catalog.csv + prior_sources.csv (N5, N7)
        sk_dir = pkg / "skydex/findings"
        sk_mds = sorted(sk_dir.glob("*.md")) if sk_dir.is_dir() else []
        upd_p = pkg / "skydex/updates.md"
        sk_good_subset = good
        if upd_p.is_file() and good:
            upd_txt = upd_p.read_text()
            upd_planets = {r["planet"] for r in good if r["planet"] in upd_txt}
            check_giant_rows(upd_txt, giant_rows(repo, [r for r in good if r["planet"] in upd_planets]), "updates.md", errs)
            sk_good_subset = [r for r in good if r["planet"] not in upd_planets]
        old_split = bk == 16 and any("Because giant planets, brown dwarfs" in md.read_text() for md in sk_mds)
        chunks = skydex_chunks(sk_good_subset, legacy=old_split)
        if sk_mds and chunks:
            if len(sk_mds) != len(chunks):
                errs.append(f"skydex: found {len(sk_mds)} finding page(s), expected {len(chunks)} for {len(good)} planets")
            for idx, (sk_md, chunk) in enumerate(zip(sk_mds, chunks), 1):
                slug = f"validated-planets-batch-{bk:03d}" if len(chunks) == 1 else f"validated-planets-batch-{bk:03d}-part-{idx}"
                _check_skydex_page(
                    sk_md, repo, bk, chunk, star_infos, by_planet, pkg_ids, all_dates, pkg_urls, errs,
                    expected_doi=doi_by_batch.get(pkg.name), slug=slug, part_idx=idx, n_parts=len(chunks),
                    expected_commit=pkg_commit, about=about, judge_v=judge_v,
                )
                c_dir = sk_dir / "code" / slug
                cat_csv = c_dir / "catalog.csv"
                if cat_csv.is_file():
                    sk_head = _parse_simple_yaml(sk_md.read_text()[4:].split("\n---\n", 1)[0]) if sk_md.read_text().startswith("---\n") else {}
                    rep_to_s = str(sk_head.get("reported_to") or "")
                    want_cat_doi = doi_by_batch.get(pkg.name, "") if rep_to_s != "not yet" else ""
                    _check_csv_against_records(cat_csv, by_planet, errs, f"{slug}/catalog.csv", expected_planets=[r["planet"] for r in chunk], expected_doi=want_cat_doi, known_batches=known_batches)
                # Verify prior_sources.csv against actual star prior.json (N7!)
                ps_csv = c_dir / "prior_sources.csv"
                if ps_csv.is_file():
                    src_sets_c, p_days_c = [], []
                    for sn in sorted({r["star"] for r in chunk}):
                        st_i = star_infos.get(sn)
                        if st_i:
                            src_sets_c.append({s.get("group") or s["name"] for s in verdict.searched_sources(st_i["prior_j"])})
                            p_days_c.append((st_i["prior_j"].get("made_utc") or st_i["prior_j"].get("search_date") or "")[:10])
                    ev_c = sorted(set.intersection(*src_sets_c)) if src_sets_c else []
                    sm_c = sorted(set().union(*src_sets_c) - set(ev_c)) if src_sets_c else []
                    d_lo, d_hi = (min(p_days_c), max(p_days_c)) if p_days_c else ("", "")
                    want_ps = [("all_stars", s, d_lo, d_hi) for s in ev_c] + [("some_stars", s, d_lo, d_hi) for s in sm_c]
                    with ps_csv.open(newline="") as fh:
                        got_ps = [(row.get("scope", ""), row.get("source", ""), row.get("date_from", ""), row.get("date_to", "")) for row in csv.DictReader(fh)]
                    if got_ps != want_ps:
                        errs.append(f"{slug}/prior_sources.csv: source rows mismatch against record/prior.json")

        # 5a2. skydex/corrections.md check (every earlier batch & -part-P page where each newly withdrawn signal stood!)
        corr_p = pkg / "skydex/corrections.md"
        snap_status = {r["planet"]: r["status"] for r in all_snap}
        want_corr = expected_skydex_corrections(repo, pkg.name, [r["planet"] for r in gone], snap_status, log_rows)
        if want_corr and not corr_p.is_file():
            errs.append(f"skydex/corrections.md: missing required corrections for {', '.join(slug for _, slug in want_corr)}")
        if corr_p.is_file():
            ctext = corr_p.read_text()
            if f"({pkg.name}," not in ctext.splitlines()[0]:
                errs.append(f"skydex/corrections.md: heading missing batch {pkg.name!r}")
            c_ids = set(pkg_ids)
            c_allow = {str(bk)}
            got_heads = re.findall(r"(?m)^## Page `findings/([^`]+)\.md`$", ctext)
            want_slugs = [slug for _, slug in want_corr]
            if got_heads != want_slugs:
                errs.append(f"skydex/corrections.md: page headings {got_heads!r} != expected {want_slugs!r}")
            # Split corrections.md into per-page sections to verify each planet stands in EVERY required page (and nowhere else!)
            parts_sec = re.split(r"(?m)^## Page `findings/([^`]+)\.md`\s*$", ctext)
            sec_by_slug = {parts_sec[i]: parts_sec[i + 1] for i in range(1, len(parts_sec) - 1, 2)}
            for (old_b, slug), slot in want_corr.items():
                c_ids.add(f"findings/{slug}.md")
                sec = sec_by_slug.get(slug, "")
                if not sec:
                    errs.append(f"skydex/corrections.md: missing expected page heading '## Page `findings/{slug}.md`'")
                    continue
                has_wtrue = "withdrawn: true" in sec
                if not slot["remaining"] and not has_wtrue:
                    errs.append(f"skydex/corrections.md: {slug} has no remaining validated planets but lacks 'withdrawn: true'")
                elif slot["remaining"] and has_wtrue:
                    errs.append(f"skydex/corrections.md: {slug} still has validated planets ({len(slot['remaining'])}) but carries 'withdrawn: true'")
                for pl in slot["items"]:
                    ref = by_planet.get(pl) or {}
                    st_i = star_infos.get(ref.get("star"))
                    wobj = ((st_i or {}).get("status_j", {}).get("signals") or {}).get(pl[-2:]) or {}
                    w_at = wobj.get("at") or ""
                    w_why = _single(wobj.get("why") or "withdrawn")
                    if f"- {w_at}: **{pl}** withdrawn ({pkg.name})." not in sec:
                        errs.append(f"skydex/corrections.md: missing withdrawal entry for {pl} under {slug} ({w_at})")
                    for m in re.finditer(r"\d+(?:\.\d+)?", w_why):
                        c_allow.add(m.group(0))
                # Reject any stale or unrelated planet entries inside this page section
                listed_in_sec = re.findall(r"\*\*([^*]+)\*\* withdrawn", sec)
                if sorted(listed_in_sec) != sorted(slot["items"]):
                    errs.append(f"skydex/corrections.md: {slug} withdrawn planets {listed_in_sec!r} != expected {slot['items']!r}")
            _trace_numbers(ctext, c_allow, "skydex/corrections.md", errs, known_ids=c_ids, known_dates=all_dates, known_urls=pkg_urls)

        # 5b. Zenodo metadata (version, date, ORCID, license, related_identifiers, HTML prose, hrefs N15 + reverse trace)
        z_meta_p = pkg / "zenodo_upload/zenodo_metadata.json"
        z_pub_day = ""
        if z_meta_p.is_file():
            z_meta = json.loads(z_meta_p.read_text()).get("metadata") or {}
            z_pub_day = str(z_meta.get("publication_date") or "")
            z_dates = set(all_dates) | _date_variants(z_pub_day)
            if str(z_meta.get("version")) != "1.0.0":
                errs.append(f"zenodo_metadata.json: version {z_meta.get('version')!r} != '1.0.0'")
            if about.get("licence") and str(z_meta.get("license") or "").lower() != str(about["licence"]).lower():
                errs.append(f"zenodo_metadata.json: license {z_meta.get('license')!r} != {about['licence'].lower()!r}")
            z_src_rows = batch_rows
            light_ds = _record_light_dois(repo, z_src_rows, errs, star_infos=star_infos)
            hub_z = str(about.get("address") or "")
            prev_b_doi = doi_by_batch.get(f"batch-{bk-1:03d}") if bk > 1 else None
            want_rel = [
                {"identifier": i, "relation": rel, "resource_type": rt}
                for i, rel, rt in (
                    *_ZENODO_CITES,
                    *((d, "isDerivedFrom", "dataset") for d in light_ds),
                    *((d, "references", "dataset") for d in _ZENODO_LISTS),
                    *([(prev_b_doi, "continues", "dataset")] if prev_b_doi else []),
                    *([(hub_z, "isSupplementedBy", "software")] if hub_z else []),
                )
            ]
            if z_meta.get("related_identifiers") != want_rel:
                errs.append("zenodo_metadata.json: related_identifiers mismatch against citations, light DOIs, lists and repository")
            tels_z = sorted({
                f.get("mission")
                for r in z_src_rows
                for f in ((star_infos.get(r["star"]) or {}).get("dat_j", {}).get("files") or [])
                if f.get("what") == "light curve" and not f.get("error") and f.get("mission")
            }) or ["TESS"]
            has_dr4_z = any(r.get("gaia_dr4") for r in z_src_rows)
            want_kw = list(dict.fromkeys([
                "exoplanets", "statistical validation", *tels_z, "transits", "TRICERATOPS",
                *(["Gaia DR4"] if has_dr4_z else ["Gaia"]),
                *(n for r in good for n in [r["planet"], *(x.strip() for x in (r.get("other_names") or "").split(";") if x.strip())]),
            ]))
            if z_meta.get("keywords") != want_kw:
                errs.append("zenodo_metadata.json: keywords mismatch against batch telescopes and validated planet names")
            z_silent = False
            def _want_z_entry(r):
                nonlocal z_silent
                snames, no_simbad = _record_star_names((star_infos.get(r["star"]) or {}).get("who"))
                z_silent = z_silent or no_simbad
                pnames = list(dict.fromkeys([r["planet"], *(x.strip() for x in (r.get("other_names") or "").split(";") if x.strip())]))
                return f"{' = '.join(pnames)} (star: {', '.join(snames)})"
            want_notes_parts = []
            if good:
                want_notes_parts.append(f"Validated planets ({len(good)}) and every name of their stars that I found: " + "; ".join(_want_z_entry(r) for r in good) + ".")
            for r in good:
                if r.get("first_evidence"):
                    want_notes_parts.append(first_evidence.sentence(r["planet"], r["first_evidence"])[2:])
            if gone:
                label = "Withdrawn" if legacy else "Withdrawn signals"
                want_notes_parts.append(f"{label} ({len(gone)}): " + "; ".join(_want_z_entry(r) for r in gone) + ".")
                import findings
                reasons = []
                for row in gone:
                    status = star_infos[row["star"]]["status_j"]["signals"][row["planet"][-2:]]
                    if status.get("why"):
                        reasons.append(f'{row["planet"]}: {findings.withdrawal_text(_single(status["why"]))}')
                if reasons:
                    want_notes_parts.append("\n".join(reasons))
            if z_silent:
                want_notes_parts.append("SIMBAD did not answer when I gathered the names, so names that only SIMBAD lists may be missing.")
            want_notes_parts.append("Licences: results (tables, plots, pages, paper, records) under CC BY 4.0 (cc-by-4.0); bundled programs under the MIT License (mit). Gaia data credit: ESA/Gaia/DPAC.")
            want_notes = " ".join(want_notes_parts)
            if z_meta.get("notes") != want_notes:
                errs.append("zenodo_metadata.json: notes mismatch against planet and star names")
            if about.get("orcid"):
                for cr in z_meta.get("creators") or []:
                    if cr.get("orcid") and cr["orcid"] != about["orcid"]:
                        errs.append(f"zenodo_metadata.json: creator ORCID {cr['orcid']!r} != {about['orcid']!r}")
            tels_b_z = sorted({
                f.get("mission")
                for r in batch_rows
                for f in ((star_infos.get(r["star"]) or {}).get("dat_j", {}).get("files") or [])
                if f.get("what") == "light curve" and not f.get("error") and f.get("mission")
            }) or ["TESS"]
            tel_list_b_z = ", ".join(tels_b_z[:-1]) + " and " + tels_b_z[-1] if len(tels_b_z) > 1 else tels_b_z[0]
            remeasured_pkg = _is_remeasured_rows(good, star_infos)
            want_z_title = _expected_batch_title(bk, len(good), len({r["folder"] for r in good}), tel_list_b_z, len(gone), remeasured=remeasured_pkg, legacy=legacy)
            if z_meta.get("title") != want_z_title:
                errs.append(f"zenodo_metadata.json: title {z_meta.get('title')!r} != {want_z_title!r}")
            z_desc = z_meta.get("description") or ""
            z_plain = _norm_ws(html.unescape(re.sub(r"<[^>]+>", " ", z_desc)))
            if "orbits.py" in z_plain:
                errs.append("zenodo_metadata.json: description still names orbits.py")
            if "programs' rules" in z_plain:
                errs.append('zenodo_metadata.json: description still uses "programs\' rules"')
            n_all_g, n_all_s = len(good), len({r["folder"] for r in good})
            tp_z = about.get("total_passed_rules")
            if tp_z and int(tp_z) > len(good):
                z_sel_chk = f"(batch {bk}, out of {tp_z} that passed all validation rules; others wait or follow in later batches)."
            else:
                z_sel_chk = f"(batch {bk})."
            if remeasured_pkg:
                want_z_sum = f"They go around {n_all_s} {'star' if n_all_s == 1 else 'stars'} {z_sel_chk}"
                if "nothing here is a new discovery" not in z_plain:
                    errs.append("zenodo_metadata.json: remeasured description missing 'nothing here is a new discovery'")
            else:
                want_z_sum = f"I statistically validate {n_all_g} {'planet' if n_all_g == 1 else 'planets'} around {n_all_s} {'star' if n_all_s == 1 else 'stars'} {z_sel_chk}"
            if not good:
                noun = "planet" if legacy else "signal"
                want_z_sum = f"It withdraws {len(gone)} {noun if len(gone) == 1 else noun + 's'} {z_sel_chk}"
            if want_z_sum not in z_plain:
                errs.append(f"zenodo_metadata.json: summary counts mismatch (expected {want_z_sum!r})")
            if f"Version 1.0.0, updated {z_pub_day}: batch {bk}:" not in z_plain:
                errs.append(f"zenodo_metadata.json: version line mismatch (expected Version 1.0.0, updated {z_pub_day}: batch {bk}:)")
            if re.search(r"(?i)earlier\s+versions?", z_plain):
                errs.append("zenodo_metadata.json: description mentions earlier versions (each batch is its own Zenodo record)")
            if good and f"{len(good)} validated {'planet' if len(good) == 1 else 'planets'} added or updated" not in z_plain:
                errs.append(f"zenodo_metadata.json: change summary missing '{len(good)} validated'")
            if gone and f"{len(gone)} withdrawn" not in z_plain:
                errs.append(f"zenodo_metadata.json: change summary missing '{len(gone)} withdrawn'")
            _check_ai_present(z_desc, about.get("ai"), "zenodo_metadata.json", errs, is_html=True)
            # Verify HTML hrefs in Zenodo description (catches N15!)
            if about.get("address") and pkg_commit and judge_v:
                want_z_basis = f'href="{about["address"]}/blob/{pkg_commit}/programs/{judge_v}/src/astronomy/basis.json"'
                if want_z_basis not in z_desc:
                    errs.append(f"zenodo_metadata.json: basis.json href mismatch (expected {want_z_basis!r})")
                if f'href="{about["address"]}"' not in z_desc:
                    errs.append(f"zenodo_metadata.json: repository href mismatch")
            n_pass_pub_z, gaia_need_z = gaia_limits_needed_planets(repo, good) if good else (0, [])
            orb_z = orbits_only_planets(repo, good) if good else []
            unpub_z = [p for p in (unpublished_method_planets(repo, good) if good else []) if p not in orb_z]
            z_allow = {str(bk), str(n_all_g), str(n_all_s), str(len(good)), str(len(gone)), str(len(gone))}
            if remeasured_pkg:
                z_allow.add("2026")
                z_dates.add("December 2026")
            if about.get("total_passed_rules"):
                z_allow.add(str(about["total_passed_rules"]))
            if gaia_need_z:
                z_allow.update(("1.5", str(n_pass_pub_z), str(len(gaia_need_z)), str(len(good)-n_pass_pub_z-len(gaia_need_z))))
            if orb_z:
                z_allow.add("1.5")
            import starfolder as _sf
            if weighed_z := _sf.deciding(repo, good):
                z_allow.update(f"{percent_digits(v)}" for v in weighed_z.values())
                if _sf.deciding_sentence(repo, good, spelled=True) not in z_plain:
                    errs.append(f"zenodo_metadata.json: the number that decided {', '.join(weighed_z)} is not told")
            if len(unpub_z) > 1 or len(orb_z) > 1:
                z_allow.update((str(len(unpub_z)), str(len(orb_z))))
            _trace_numbers(z_desc, z_allow, "zenodo_metadata.json", errs, known_ids=pkg_ids, known_dates=z_dates, known_versions={"1.0.0"}, known_urls=pkg_urls, is_html=True)

        # 5c. askully-post.json (format, checks_done, licence, domain_tag, subcategory, URLs, generation N8 + title + abstract + reverse trace)
        post_p = pkg / "askully-post.json"
        if post_p.is_file():
            post = json.loads(post_p.read_text())
            if post.get("askully_format") != "v1":
                errs.append(f"askully-post.json: askully_format {post.get('askully_format')!r} != 'v1'")
            if post.get("domain_tag") != "physics":
                errs.append(f"askully-post.json: domain_tag {post.get('domain_tag')!r} != 'physics'")
            if post.get("subcategory") != "astro-ph.EP":
                errs.append(f"askully-post.json: subcategory {post.get('subcategory')!r} != 'astro-ph.EP'")
            want_lic = _LICENCE_ASKULLY.get(about.get("licence"), "cc-by")
            if post.get("licence") != want_lic:
                errs.append(f"askully-post.json: licence {post.get('licence')!r} != {want_lic!r}")
            if about.get("address") and post.get("code_url") != about["address"]:
                errs.append(f"askully-post.json: code_url {post.get('code_url')!r} != {about['address']!r}")
            exp_doi = doi_by_batch.get(pkg.name)
            if post.get("data_url"):
                if exp_doi and post["data_url"] != f"https://doi.org/{exp_doi}":
                    errs.append(f"askully-post.json: data_url {post['data_url']!r} != 'https://doi.org/{exp_doi}'")
                elif not re.fullmatch(r"https://doi\.org/10\.\d{4,9}/[A-Za-z0-9._;()\-/]+", str(post["data_url"])):
                    errs.append(f"askully-post.json: invalid data_url {post['data_url']!r}")
            gen_s = str(post.get("generation") or "")
            if about.get("ai"):
                try:
                    ai_ref = validate_ai(about, require_checked=False)
                    if ai_ref["full"] and ai_ref["full"] not in gen_s:
                        errs.append("askully-post.json: generation missing about.json Use of AI text")
                    if ai_ref["askully_checks"] and post.get("checks_done") != ai_ref["askully_checks"]:
                        errs.append(f"askully-post.json: checks_done {post.get('checks_done')!r} != {ai_ref['askully_checks']!r}")
                except ValueError:
                    pass
            _trace_numbers(gen_s, set(), "askully-post.json [generation]", errs, known_ids=pkg_ids, known_dates=all_dates, known_versions={"1.0.0"}, known_urls=pkg_urls)

            ptitle = _norm_ws(post.get("title") or "")
            pabs = _norm_ws(post.get("abstract") or "")
            n_g, n_s = len(good), len({r["folder"] for r in good})
            src_sets = [
                {s.get("group") or s["name"] for s in verdict.searched_sources((star_infos.get(sn) or {}).get("prior_j"))}
                for sn in sorted({r["star"] for r in (good or batch_rows)})
                if star_infos.get(sn)
            ]
            n_ev = len(set.intersection(*src_sets)) if src_sets else 0
            n_sm = len(set().union(*src_sets) - set.intersection(*src_sets)) if src_sets else 0
            n_pass_pub_ap, gaia_need_ap = gaia_limits_needed_planets(repo, good) if good else (0, [])
            orb_ap = orbits_only_planets(repo, good) if good else []
            unpub_ap = [p for p in (unpublished_method_planets(repo, good) if good else []) if p not in orb_ap]
            ap_allow = {str(bk), str(n_g), str(n_s), str(len(gone)), str(n_ev), str(n_sm)}
            if gaia_need_ap:
                ap_allow.update(("1.5", str(n_pass_pub_ap), str(len(gaia_need_ap)), str(len(good)-n_pass_pub_ap-len(gaia_need_ap))))
            if about.get("total_passed_rules"):
                ap_allow.add(str(about["total_passed_rules"]))
            if len(orb_ap) > 3:
                ap_allow.add(str(len(orb_ap)))
            if len(unpub_ap) > 3:
                ap_allow.add(str(len(unpub_ap)))
            tels_ap = sorted({
                f.get("mission")
                for r in (batch_rows or all_snap)
                for f in ((star_infos.get(r["star"]) or {}).get("dat_j", {}).get("files") or [])
                if f.get("what") == "light curve" and not f.get("error") and f.get("mission")
            }) or ["TESS"]
            tel_list_ap = ", ".join(tels_ap[:-1]) + " and " + tels_ap[-1] if len(tels_ap) > 1 else tels_ap[0]
            remeasured_ap = _is_remeasured_rows(good, star_infos)
            want_ap_title = _expected_batch_title(bk, n_g, n_s, tel_list_ap, len(gone), remeasured=remeasured_ap, legacy=legacy)
            if ptitle != want_ap_title:
                errs.append(f"askully-post.json: title {ptitle!r} != {want_ap_title!r}")
            if "orbits.py" in pabs:
                errs.append("askully-post.json: abstract still names orbits.py")
            ap_dates = set(all_dates)
            if good:
                p_lo, p_hi = min(r["period"] for r in good), max(r["period"] for r in good)
                r_lo, r_hi = min(r["radius"] for r in good), max(r["radius"] for r in good)
                ap_allow.update(("1.5", "0.1", f"{r_lo:.2f}", f"{r_hi:.2f}", f"{p_lo:.2f}", f"{p_hi:.2f}"))
                if remeasured_ap:
                    ap_allow.add("2026")
                    ap_dates.add("December 2026")
                abs_span = (
                    f"of {r_lo:.2f} Earth radii on an orbit of {p_lo:.2f} days"
                    if n_g == 1 else
                    f"of {r_lo:.2f} to {r_hi:.2f} Earth radii on orbits of {p_lo:.2f} to {p_hi:.2f} days"
                )
                needles_ap = (
                    (
                        f"I first published these {n_g} {'planet' if n_g == 1 else 'planets'} around {n_s} {'star' if n_s == 1 else 'stars'} one by one in December 2026",
                        "Here I measure them again with one program; nothing here is a new discovery.",
                        f"All {n_g} earlier {'planet' if n_g == 1 else 'planets'} pass again ({abs_span}).",
                    ) if remeasured_ap else (
                        f"whether {n_g} ",
                        f"around {n_s} {'star' if n_s == 1 else 'stars'} {'comes from a planet' if n_g == 1 else 'come from planets'}",
                        f"I statistically validate {n_g} {'planet' if n_g == 1 else 'planets'} {abs_span}.",
                    )
                ) + (
                    "false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent.",
                    (f"Automated searches checked {n_ev} public archives for every star" + (f" and {n_sm} more for some stars" if n_sm else "")) if n_ev else f"Earlier-work searches checked {n_sm} public archives across these stars",
                )
                for needle in needles_ap:
                    if needle not in pabs:
                        errs.append(f"askully-post.json: abstract mismatch, missing {needle!r}")
                if gone:
                    want_g = f"{len(gone)} earlier {'planet' if len(gone) == 1 else 'planets'} ({', '.join(r['planet'] for r in gone)})" if len(gone) <= 3 else f"{len(gone)} earlier planets are withdrawn in this batch"
                    if not legacy:
                        names = f" ({', '.join(r['planet'] for r in gone)})" if len(gone) <= 3 else ""
                        want_g = f"{len(gone)} withdrawn {'signal' if len(gone) == 1 else 'signals'}{names}"
                    if want_g not in pabs:
                        errs.append(f"askully-post.json: abstract missing withdrawn list {want_g!r}")
                sw_ap = switched_off_sentence_batch(repo, good)
                if sw_ap and sw_ap not in pabs:
                    errs.append(f"askully-post.json: abstract switched_off mismatch (expected {sw_ap!r})")
                sm_ap = switched_off_summary(repo, good)
                for slot in sm_ap["by_off"].values():
                    _add_val(ap_allow, len(slot["tested"]))
                    _add_val(ap_allow, len(slot["fell"]))
                    _add_val(ap_allow, len(slot["stayed"]))
                    for rec_s in slot["fell"]:
                        _add_fpp(ap_allow, rec_s["fpp"])
                        _add_fpp(ap_allow, rec_s["nfpp"])
            else:
                if f"Batch {bk} withdraws {len(gone)} previously validated" not in pabs:
                    errs.append("askully-post.json: withdrawn abstract mismatch")
            _trace_numbers(f"{post.get('title', '')}\n{post.get('abstract', '')}", ap_allow, "askully-post.json", errs, known_ids=pkg_ids, known_dates=ap_dates, known_versions={"1.0.0"}, known_urls=pkg_urls)

        # 5d. Batch PDF
        z_pdf = next((pkg / "zenodo_upload").glob("*.pdf"), None) if (pkg / "zenodo_upload").is_dir() else None
        if z_pdf and shutil.which("pdftotext"):
            pdf_dates = set(all_dates) | _date_variants(z_pub_day)
            _check_pdf_page(z_pdf, repo, bk, batch_rows, good, gone, star_infos, pkg_ids, pdf_dates, pkg_urls, errs, pub_day=z_pub_day, replaced_stars=replaced_since, about=about, all_snap=all_snap, legacy=legacy)

        # 5e. look.html (full visible check: title, heading, note counts, TIC, exam, summary lines, SVG text/tick numbers — N3, R4-29!)
        look_p = pkg / "look.html"
        if look_p.is_file():
            import starfolder as _sf
            lhtml = look_p.read_text()
            check_giant_rows(lhtml, giant_rows(repo, good), "look.html", errs)
            n_pl = len(batch_rows)
            pl_w = "planet" if n_pl == 1 else "planets"
            if f"<title>{pkg.name}: {n_pl} {pl_w} to look at</title>" not in lhtml:
                errs.append(f"look.html: <title> count mismatch (expected {n_pl})")
            if f"<h1>{pkg.name}: {n_pl} {pl_w}</h1>" not in lhtml:
                errs.append(f"look.html: heading count mismatch (expected {n_pl})")
            n_look_actual = lhtml.count("class=look>")
            want_nl = f"{n_look_actual} {'has' if n_look_actual == 1 else 'have'} a note on what to look at."
            if want_nl not in lhtml:
                errs.append(f"look.html: note count mismatch (expected {want_nl!r})")
            m_jump = re.search(r"<p class=jump>Jump to notes \((\d+)\):(.*?)</p>", lhtml, re.S)
            if m_jump:
                n_jump_links = len(re.findall(r"<a href=", m_jump.group(2)))
                if int(m_jump.group(1)) != n_jump_links:
                    errs.append(f"look.html: Jump to notes ({m_jump.group(1)}) != {n_jump_links} links")
            for r in batch_rows:
                pname = r["planet"]
                m_sec = re.search(rf"<section\b[^>]*><h2[^>]*>{re.escape(pname)}\s*<small>(.*?)</small></h2>\s*<p>(.*?)</p>(.*?)</section>", lhtml, re.S)
                if not m_sec:
                    errs.append(f"look.html: missing section for {pname}")
                    continue
                small_t = _norm_ws(html.unescape(m_sec.group(1)))
                line_t = _norm_ws(html.unescape(re.sub(r"<[^>]+>", " ", m_sec.group(2))))
                sec_rest = m_sec.group(3)
                want_tic_s = f"TIC {r['tic']}" if r.get("tic") else ""
                if want_tic_s and want_tic_s not in small_t:
                    errs.append(f"look.html: {pname} <small> TIC mismatch (expected {want_tic_s!r}, got {small_t!r})")
                per_s = "not given" if r["period"] is None else f"{r['period']:.5f}"
                rad_s = "not given" if r["radius"] is None else f"{r['radius']:.2f}"
                tr_s = "not given" if r["transits"] is None else f"{r['transits']:.0f}"
                alone_s = f" (alone {fmt_pct_cell(r['alone'])})" if r["alone"] is not None and r["fpp"] is not None and abs(r["alone"] - r["fpp"]) > 1e-6 else ""
                want_p = f"{per_s} days · {rad_s} Earth radii · {tr_s} transits · chance of another cause {fmt_pct_cell(r['fpp'])}{alone_s}, of a neighbour {fmt_pct_cell(r['nfpp'])}"
                if want_p not in line_t:
                    errs.append(f"look.html: {pname} summary line mismatch (expected {want_p!r})")
                want_exam = r.get("exam_name") or "none for this light"
                if f"· {want_exam} ·" not in line_t:
                    errs.append(f"look.html: {pname} exam mismatch (expected {want_exam!r})")
                if r.get("first_evidence"):
                    want = first_evidence.sentence(pname, r["first_evidence"])[2:]
                    if not line_t.endswith(want):
                        errs.append(f"look.html: {pname} credit disagrees with record")
                elif r.get("first_listed_by"):
                    want_lb = f"first listed by {r['first_listed_by']}"
                    if want_lb not in line_t:
                        errs.append(f"look.html: {pname} first_listed_by mismatch (expected {want_lb!r})")
                    if "not in any public list I searched" in line_t:
                        errs.append(f"look.html: {pname} is listed by {r['first_listed_by']!r} but look.html says unlisted")
                else:
                    if r.get("listed_first_state") != first_lister.NOBODY:
                        errs.append(f"look.html: {pname} marked unlisted without state=NOBODY")
                    elif "not in any public list I searched" not in line_t:
                        errs.append(f"look.html: {pname} missing unlisted phrase")
                if r["transits"] is not None:
                    want_svg_t = f"{pname}: {r['transits']:.0f} transits on top of each other"
                    if want_svg_t not in sec_rest:
                        errs.append(f"look.html: {pname} SVG title mismatch (expected {want_svg_t!r})")
                m_svg = re.search(r"<svg\b.*?</svg>", sec_rest, re.S)
                nn = pname[-2:]
                if m_svg and (repo / r["folder"] / "record" / f"planet_{nn}.json").is_file():
                    want_svg_tks = _svg_texts(_sf.picture(repo / r["folder"], nn))
                    got_svg_tks = _svg_texts(m_svg.group(0))
                    if got_svg_tks != want_svg_tks:
                        errs.append(f"look.html: {pname} SVG text/tick numbers mismatch against record")

    yield errs


def check_first_lister(repo, *, shelf=None, index_path=None, lists=None, mirrors=None, check_shelf=True, later=None):
    """Verify every star in `repo/stars/*` against the shelf and record/first_lister.json.

    Catches:
      - any page claiming 'not in any public candidate list' while a shelf list holds the signal,
      - any unlisted planet lacking state=NOBODY + valid record/first_lister.json proof,
      - a legacy UNKNOWN or a missing or disputed credit in a new record,
      - any named lister strictly newer than an older public lister on the shelf.
    `later` takes the credits to add on pages of earlier batches: a list can come to the shelf after a page is out.
    """
    repo = Path(repo)
    errs = []
    tags = [json.loads(line) for line in (repo/"log.jsonl").read_text().splitlines() if '"batch"' in line] if later is not None and (repo/"log.jsonl").is_file() else []
    tags = [t for t in tags if t.get("what") == "batch"]
    # The newest batch is checked in full as long as nothing newer waits for its tag.
    tagged = {star for t in tags for star in t.get("stars") or ()}
    waiting = any(d.is_dir() and not d.name.startswith(".") and d.name not in tagged for d in (repo/"stars").glob("*"))
    earlier = {star for t in (tags if waiting else tags[:-1]) for star in t.get("stars") or ()}
    if not (repo / "stars").is_dir():
        return errs
    for star in sorted((repo / "stars").iterdir()):
        if not star.is_dir() or star.name.startswith('.'):    # the working folder of a withdrawal
            continue
        rec = star / "record"
        how = json.loads((rec / "how.json").read_text()) if (rec / "how.json").is_file() else {}
        fl_doc = json.loads((rec / "first_lister.json").read_text()) if (rec / "first_lister.json").is_file() else {}
        readme = (star / "README.md").read_text() if (star / "README.md").is_file() else ""
        sigs = how.get("signals") or {}
        if not sigs:
            errs.append(f"{rec}/how.json: no signals")
        for nn, sig in sorted(sigs.items()):
            lf = sig.get("listed_first") or {}
            state = lf.get("state")
            who_l = clean_listed_by(lf.get("who"))
            pname = lf.get("as") or f"{star.name}.{nn}"
            lbl = f"stars/{star.name} {nn}"
            if "first_evidence" not in sig and state == first_lister.UNKNOWN:
                errs.append(f"{lbl}: first lister is UNKNOWN ({lf.get('question') or lf.get('reason') or 'unresolved'})")
                continue
            unlisted_in_page = (
                f"- {pname} was not in any public candidate list I searched." in readme
                or ("was not in any public candidate list I searched" in readme and not who_l)
            )
            evidence = sig.get("first_evidence")
            if evidence is not None:
                try:
                    first_evidence.verify(star, pname, nn, lf)
                except (KeyError, OSError, TypeError, ValueError) as exc:
                    errs.append(f"{lbl}: {exc}")
                    continue
                if check_shelf:
                    try:
                        first_evidence.challenge_record(rec, nn, pname, evidence, shelf=shelf,
                                                        index_path=index_path, lists=lists, mirrors=mirrors)
                    except (KeyError, OSError, TypeError, ValueError) as exc:
                        (later if later is not None and star.name in earlier else errs).append(f"{lbl}: {exc}")
                continue
            ids, period, period_err = first_lister.star_ids_from_record(rec, nn)
            fl, note = None, later if star.name in earlier else errs
            if check_shelf:
                fl = first_lister.check_signal(ids, period, period_err, record=rec, shelf=shelf, index_path=index_path, lists=lists, mirrors=mirrors)
            if not who_l or unlisted_in_page:
                sig_fl = (fl_doc.get("signals") or {}).get(nn) or {}
                ok_nb, why_nb = first_lister.valid_nobody_proof(sig_fl.get("proof"), required_lists=lists)
                if state != first_lister.NOBODY or sig_fl.get("state") != first_lister.NOBODY or not ok_nb:
                    errs.append(f"{lbl}: unlisted without NOBODY proof ({why_nb})")
                if fl is not None:
                    if fl["state"] == first_lister.LISTED:
                        ours, _ = first_evidence.publication(rec, nn)
                        if conflict := first_evidence.contradiction(fl, ours):
                            note.append(f"{lbl}: page claims unlisted, but listed by {conflict}")
                    elif fl["state"] == first_lister.UNKNOWN:
                        note.append(f"{lbl}: page claims unlisted, but shelf check is UNKNOWN ({fl.get('question') or fl.get('reason')})")
            else:
                if fl is not None:
                    if missing := first_evidence.missing_joint(lf, fl):
                        note.append(f"{lbl}: missing joint credit for {', '.join(missing)}")
                    older = first_lister.check_older_lister(who_l, lf.get("when"), fl)
                    if older:
                        note.append(f"{lbl}: older lister {older['who']} on {older['when']} at {older['place']} precedes named lister {who_l} ({lf.get('when')})")
    return errs
