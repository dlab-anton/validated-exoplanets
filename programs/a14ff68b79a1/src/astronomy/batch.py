"""One batch: everything that is new in a repository of findings, frozen, with the package for Zenodo, the Askully v3 batch paper and post file, the one page for Skydex, and a page to look through. Nothing is uploaded.

  tools/findings batch FOLDER OUT      FOLDER: the repository. OUT/batch-NNN is made

In the repository   batches/batch-NNN/planets.csv, README.md, SHA256SUMS.txt, and a line in the log with the checksum of every star. Afterwards it is committed, and the package names that commit
OUT/batch-NNN/      look.html                        one line and one picture for each planet: look through it before anything goes out
                    paper.tex                        LaTeX source of the Askully v3 batch paper
                    askully-post.json                Askully post file for the person to review and import (never posted by the program)
                    zenodo_upload/                   the Askully v3 batch paper as PDF (Zenodo shows it), the table of all planets, the repository with the stars of this batch as one ZIP, zenodo_metadata.json
                    skydex/findings/SLUG.md          the page, and findings/code/SLUG/{folded_light.csv,catalog.csv,prior_sources.csv}
                    PACKAGE.txt                      SHA-256 of everything here, the commit, how long each step took, and what a person does next

Each batch is its own Zenodo record (version 1.0.0) with its own paper, never a version of another batch's record; related identifier `continues` links each batch to the DOI of the batch before. The GitHub repository keeps growing as before, and each Zenodo record holds a snapshot of the repository at that batch.
"""
import csv
import datetime
import hashlib
import html
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import zipfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import catalogue
import doubts as _doubts
import findings as fi
import first_lister
import first_evidence
import image_rights
import leaks
import overview
import own
import pipe as pp
import plain
import refereed
import starfolder as sf
import archives
import verdict
import volume

TITLE = "Turnstone Exoplanet Catalog"
CITES = (("10.3847/1538-3881/abc6af", "references", "publication-article"), ("10.3847/1538-3881/aea4aa", "references", "publication-article"), ("10.3847/1538-3881/aafb79", "references", "publication-article"))    # Giacalone et al. 2021 and Collier et al. 2026: the odds and their limits. Burke et al. 2019: the limit for the period
LIGHT = {    # the DOI of every archive collection whose files a star's folder lists (MAST, titles read at api.datacite.org on 29 December 2026)
    ("TESS-SPOC", "light curve"): "10.17909/t9-wpz1-8s54", ("TESS-SPOC", "pixels"): "10.17909/t9-wpz1-8s54",
    ("QLP", "light curve"): "10.17909/t9-r086-e880",
    ("SPOC", "light curve"): "10.17909/t9-nmc8-f686", ("SPOC", "pixels"): "10.17909/t9-yk4w-zc73",
    ("Kepler", "light curve"): "10.17909/T98304", ("Kepler", "pixels"): "10.17909/T98304",
    ("K2", "light curve"): "10.17909/T9WS3R", ("K2", "pixels"): "10.17909/T9K30X",
    ("EVEREST", "light curve"): "10.17909/T9501J", ("K2SFF", "light curve"): "10.17909/T9BC75"}
LISTS = ("10.26133/NEA13", "10.26134/ExoFOP5")    # the tables of known planets and candidates that every star is compared with: Planetary Systems Composite Table (NASA Exoplanet Archive), ExoFOP
CODE = 500*1024    # bytes: the checker of Skydex takes no larger table (scripts/check_finding.py, MAX_FILE_BYTES)
NAMES = 24    # the front page of Skydex searches the first 24 identifiers only (skill skydex-publishing, section 3): the planets stand first
SKYDEX_PER_PAGE = plain.SKYDEX_PER_PAGE    # 24 planets per Skydex page (matches homepage search cap); prose shortened if needed, never the table
SHORT = plain.SKYDEX_SHORT    # 120 signs of the line under the title (skydex.org/submit.txt & check_finding.py)
ASKULLY_LOGO = HERE/"askully-logo.png"
ASKULLY_LOGO_URL = "https://askully.org/static/img/askully-logo.png"

# Verified references (from src/astronomy/more.bib and basis.json)
REF_TEXT = {
    "Giacalone2021": r"Giacalone, S., et al.\ (2021). Vetting of 384 TESS Objects of Interest with TRICERATOPS and Statistical Validation of 12 Planet Candidates. \emph{AJ}, 161, 24.",
    "Collier2026": r"Collier, M., et al.\ (2026). Assessing the Impact of High-resolution Imaging on Statistical Validation of TESS Planet Candidates. \emph{AJ}, 172, 247.",
    "Burke2019": r"Burke, C.\ J., et al.\ (2019). Re-evaluating Small Long-period Confirmed Planets from Kepler. \emph{AJ}, 157, 143.",
    "Gaia2026": r"Gaia Collaboration (2026). Gaia Data Release 4. Content and Properties. Preprint, arXiv:2612.06191.",
    "Guerrero2021": r"Guerrero, N.\ M., et al.\ (2021). The TESS Objects of Interest Catalog from the TESS Prime Mission. \emph{ApJS}, 254, 39.",
    "Vanderburg2014": r"Vanderburg, A., \& Johnson, J.\ A.\ (2014). A Technique for Extracting Highly Precise Photometry for the Two-Wheeled Kepler Mission. \emph{PASP}, 126, 948--958.",
    "Hsu2019": r"Hsu, D.\ C., et al.\ (2019). Occurrence Rates of Planets Orbiting FGK Stars: Combining Kepler DR25, Gaia DR2, and Bayesian Inference. \emph{AJ}, 158, 109.",
    "Claret2017": r"Claret, A.\ (2017). Limb and gravity-darkening coefficients for the TESS satellite at several metallicities, surface gravities, and microturbulent velocities. \emph{A\&A}, 600, A30.",
    "Claret2011": r"Claret, A., \& Bloemen, S.\ (2011). Gravity and limb-darkening coefficients for the Kepler, CoRoT, Spitzer, uvby, UBVRIJHK, and Sloan photometric systems. \emph{A\&A}, 529, A75.",
    "Tayar2022": r"Tayar, J., et al.\ (2022). A Guide to Realistic Uncertainties on the Fundamental Properties of Solar-type Exoplanet Host Stars. \emph{ApJ}, 927, 31.",
    "LedoitWolf2004": r"Ledoit, O., \& Wolf, M.\ (2004). A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices. \emph{J. Multivar. Anal.}, 88, 365--411.",
    "Wood2021": r"Wood, M.\ L., Mann, A.\ W., \& Kraus, A.\ L.\ (2021). Characterizing Undetected Stellar Companions with Combined Data Sets. \emph{AJ}, 162, 128.",
    "Moe2017": r"Moe, M., \& Di Stefano, R.\ (2017). Mind Your Ps and Qs: The Interrelation between Period (P) and Mass-ratio (Q) Distributions of Binary Stars. \emph{ApJS}, 230, 15.",
    "Mistry2023": r"Mistry, P., et al.\ (2023). VaTEST. II. Statistical Validation of 11 TESS-detected Exoplanets Orbiting K-type Stars. \emph{AJ}, 166, 9.",
}
LICENCE_ASKULLY = {"CC-BY-4.0": "cc-by", "CC-BY-SA-4.0": "cc-by-sa", "CC-BY-NC-ND-4.0": "cc-by-nc-nd"}


def _signal_prior_old(folder, row):
    """Return prior_old signal dict for row['planet'], or None."""
    po = sf.read(Path(folder)/row["folder"]/"record/prior_old.json")
    if not verdict.is_prior_old(po):
        return None
    nn = str(row["planet"]).rsplit(".", 1)[-1]
    sig = (po.get("signals") or {}).get(nn)
    return sig if isinstance(sig, dict) and sig.get("doi") else None


def _is_remeasured_batch(folder, good):
    """True when every validated planet in the batch comes from an earlier publication (prior_old.json)."""
    return bool(good) and all(_signal_prior_old(folder, r) is not None for r in good)


def _remeasured_batch_table(folder, rows):
    """Markdown table for a remeasured batch: well-known name first + First DOI column."""
    lines = [
        "| Planet | Also | Period (days) | Earth radii | Chance of another cause | First DOI | Status |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        po = _signal_prior_old(folder, r)
        disp = sf.display_planet(r["planet"], po)
        tic_s = f"TIC {r['tic']}" if r.get("tic") else ""
        per_s = f"{r['period_days']:.5f}" if r.get("period_days") is not None else "not given"
        rad_s = f"{r['radius_earth']:.2f}" if r.get("radius_earth") is not None else "not given"
        fpp_s = percent(r["fpp"])
        doi_s = f"[{po['doi']}]({po['url']})" if po and po.get("doi") else "---"
        lines.append(f"| [{disp}](../../{r['folder']}/README.md) | {tic_s} | {per_s} | {rad_s} | {fpp_s} | {doi_s} | {r['status']} |")
    return lines


def batch_title(k, n_good, n_stars, tel_list, n_gone=0, remeasured=False):
    """Unified title for both Zenodo and the batch paper (carries batch number, count, and missions)."""
    heading = f"{TITLE}, batch {k}" if k >= plain.CATALOG_FIRST_BATCH else f"Batch {k}"
    if n_good and remeasured:
        pl_w = "Planet" if n_good == 1 else "Planets"
        t = f"{heading}: {n_good} Earlier {pl_w} Measured Again"
        if n_gone:
            t += f" ({n_gone} {'withdrawal' if n_gone == 1 else 'withdrawals'})"
        return t
    if n_good:
        ex_w = "exoplanet" if n_good == 1 else "exoplanets"
        pl_w = "planet" if n_good == 1 else "planets"
        st_w = "star" if n_stars == 1 else "stars"
        if k >= plain.CATALOG_FIRST_BATCH:
            t = f"{heading}: {n_good} statistically validated {pl_w} around {n_stars} {st_w} from {tel_list} light curves"
        else:
            t = f"Statistically validated {ex_w} from {tel_list} light curves, batch {k}: {n_good} {pl_w} around {n_stars} {st_w}"
        if n_gone:
            t += f" ({n_gone} {'withdrawal' if n_gone == 1 else 'withdrawals'})"
    elif k >= plain.CATALOG_FIRST_BATCH:
        t = f"{heading}: WITHDRAWN: {_withdrawn_count(n_gone)} from {tel_list} light curves"
    else:
        t = f"WITHDRAWN: Statistically validated exoplanets from {tel_list} light curves, batch {k}: {_withdrawn_count(n_gone)}"
    if len(t) > plain.ASKULLY_TITLE:
        t = t.replace(" light curves", " light")
    return t


def _fmt_pm_tex(val, err_p, err_m, min_dec, max_dec):
    """Format value +/- larger 1-sigma error for LaTeX table cells."""
    if val is None or not math.isfinite(val):
        return "not given"
    errs = [x for x in (err_p, err_m) if x is not None and math.isfinite(x) and x > 0]
    if not errs:
        return f"{val:.{min_dec}f}"
    err = max(errs)
    dec = max(min_dec, min(max_dec, -math.floor(math.log10(err))))
    return f"{val:.{dec}f} \\ensuremath{{\\pm}} {err:.{dec}f}"


def _star_teff(folder, row):
    """Read stellar effective temperature (K) from the star JSON or record/star.json."""
    st_dir = Path(folder)/row["folder"]
    jpath = st_dir/f"{st_dir.name}.json"
    if jpath.is_file():
        v = (((sf.read(jpath).get("star") or {}).get("values") or {}).get("star_temperature") or {}).get("value")
        if isinstance(v, (int, float)) and math.isfinite(v):
            return float(v)
    sj = st_dir/"record/star.json"
    if sj.is_file():
        v = ((sf.read(sj).get("values") or {}).get("star_temperature") or {}).get("value")
        if isinstance(v, (int, float)) and math.isfinite(v):
            return float(v)
    return None


def since_last(folder):
    """The stars that were added, replaced or withdrawn since the last batch (excluding doubts-only public amendments)."""
    out = {}
    for r in fi.log(folder):
        if r["what"] == "batch":
            out = {}
        elif r["what"] in ("added", "replaced", "withdrawn") and not r.get("doubts_only"):
            out[r["star"]] = "withdrawn" if r["what"] == "withdrawn" else out.get(r["star"]) if out.get(r["star"]) == "added" else r["what"]
    return out


def batch_rows(folder, stars, name):
    """The planets of these stars that belong to this batch. A planet that an earlier batch published stays that batch's planet when its star gets another one: its page is updated, and it is not counted twice."""
    k = int(name.split("-")[-1])
    before = set()
    for earlier in (Path(folder)/"batches").glob("batch-*"):
        if int(earlier.name.split("-")[-1]) < k:
            for path in earlier.glob("planets*.csv"):
                with path.open(encoding="utf-8", newline="") as stream:
                    before.update(x["planet"] for x in csv.DictReader(stream) if x.get("status") == "validated")
    rows = [r for r in fi.everything(folder) if Path(r["folder"]).name in stars]
    gained = {r["folder"] for r in rows if r["status"] == "validated" and r["planet"] not in before}
    took = fi.only_took(folder)
    left = took.get(name, took[None])
    return [r for r in rows if not ((r["folder"] in gained or Path(r["folder"]).name in left) and r["planet"] in before and r["status"] == "validated")]


def amended_since_last(folder):
    """Earlier-batch stars whose public pages received doubt amendments since the last batch."""
    out = []
    for r in fi.log(folder):
        if r["what"] == "batch":
            out = []
        elif r["what"] == "replaced" and r.get("doubts_only") and r.get("star") not in out:
            out.append(r["star"])
    return out


def notes(folder, row):
    """What a person should look at. No verdict hangs on it."""
    record, n = Path(folder)/row["folder"]/"record", row["planet"][-2:]
    p, v = sf.read(record/f"planet_{n}.json"), sf.read(record/"verdict.json")["signals"][n]
    val = lambda k: verdict.number(p, k)
    return volume.look_at(p, v, dict(on_target=val("source_target"), neighbours_left=val("neighbours_not_excluded"), odd_even=val("odd_even_sigma"), transits=val("transits_watched") or val("transits_used"), family=v["odds"].get("factor"), fpp_single=v["odds"]["alone"]))


def number(x, form, none="not given"):
    return none if x is None else f"{x:{form}}"


def percent(x):
    return "not given" if x is None else "below 0.0001 %" if x < 1e-6 else f"{plain.percent_digits(x)} %"


def percent_words(x):
    return "not given" if x is None else "below 0.0001 percent" if x < 1e-6 else f"{plain.percent_digits(x)} percent"


def _tex_esc(text):
    s = str(text)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    return s.replace("—", "---").replace("–", "--").replace("“", "``").replace("”", "''").replace("’", "'")


def _missions(folder, rows):
    tels = sorted({f.get("mission") for r in rows for f in (sf.read(Path(folder)/r["folder"]/"record/data.json").get("files") or []) if f.get("what") == "light curve" and not f.get("error") and f.get("mission")}) or ["TESS"]
    tel_list = ", ".join(tels[:-1])+" and "+tels[-1] if len(tels) > 1 else tels[0]
    has_dr4 = any(r.get("gaia_dr4") for r in rows)
    return tels, tel_list, has_dr4


def _date_phrase(days):
    if not days or not days[0]:
        return "on an unknown date"
    return f"on {days[0]}" if days[0] == days[1] else f"from {days[0]} to {days[1]}"


def _access_dates(folder, rows):
    """Read actual archive access dates from record/data.json and record/catalogues.json."""
    mast_days, gaia_days = [], []
    for star_dir in sorted({r["folder"] for r in rows}):
        rec = Path(folder)/star_dir/"record"
        dat = sf.read(rec/"data.json")
        for part in (dat.get("parts") or {}).values():
            if isinstance(part, dict) and part.get("at"):
                mast_days.append(str(part["at"])[:10])
        cat = sf.read(rec/"catalogues.json")
        for key in ("gaia_dr4", "gaia_dr3"):
            part = (cat.get("parts") or {}).get(key)
            if isinstance(part, dict) and part.get("at"):
                gaia_days.append(str(part["at"])[:10])
    fmt = lambda ds: f"accessed {_date_phrase((min(ds), max(ds)))}" if ds else "access date not given"
    return fmt(mast_days), fmt(gaia_days)


def _missions_intro(tels):
    parts = ["the Transiting Exoplanet Survey Satellite (TESS)" if t == "TESS" else t for t in tels]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1])+" and "+parts[-1]


def _reasons_once(told):
    """The sentences of {planet: [sentence]} in their order. What is said of every planet stands once, and the rest names its planet."""
    out = []
    for i in range(max(map(len, told.values()), default=0)):
        for planet, said in told.items():
            if i < len(said) and said[i] not in out:
                shared = all(said[i] in other for other in told.values())
                out.append(said[i] if shared or planet in said[i] else f"For {planet}: {said[i][0].lower()}{said[i][1:]}" if not said[i].startswith("I ") else f"For {planet}: {said[i]}")
    return out


def _withdrawn_count(n):
    return f"{n} withdrawn {'signal' if n == 1 else 'signals'}"


def _batch_change_line(k, new_good, new_gone, replaced_stars=()):
    bits = []
    if new_good:
        bits.append(f"{len(new_good)} validated {'planet' if len(new_good) == 1 else 'planets'} added or updated")
    if new_gone:
        names = f" ({', '.join(r['planet'] for r in new_gone)})" if len(new_gone) <= 2 else ""
        bits.append(_withdrawn_count(len(new_gone)) + names)
    if replaced_stars and not new_gone:
        bits.append(f"updated {', '.join(replaced_stars[:2])}")
    return f"batch {k}: " + ("; ".join(bits) if bits else "no planet changes")


def record_evidence(folder, row):
    path = Path(folder)/row["folder"]/"record/how.json"
    return sf.read(path)["signals"][row["planet"][-2:]].get("first_evidence")


def record_credit(folder, row):
    """Frozen batch CSVs retain the original spelling even after an amendment."""
    path = Path(folder)/row["folder"]/"record/how.json"
    nn = row["planet"][-2:]
    entry = sf.read(path)["signals"][nn]
    credit = entry.get("listed_first")
    need(isinstance(credit, dict) and "who" in credit, f"{path}: no credit for {nn}")
    if "first_evidence" in entry:
        state = first_evidence.verify(path.parent.parent, row["planet"], nn, credit)
        for key, value in first_evidence.details(entry["first_evidence"]).items():
            if key == "first_listing_note" and value and "first_listing_state" in row:
                need(key in row, f"{path}: missing listing note for {nn}")
            if key in row:
                need((row[key] or "") == value, f"{path}: inconsistent {key} for {nn}")
        if "first_listing_state" in row:
            need(row["first_listing_state"] == state, f"{path}: inconsistent listing state for {nn}")
        if "first_listed_by" in row:
            need((row["first_listed_by"] or None) == credit["who"], f"{path}: inconsistent credit for {nn}")
    else:    # with the evidence beside it the page tells what is open, and an open question about the first lister stops no planet
        need(credit.get("state") != first_lister.UNKNOWN, f"{path}: UNKNOWN credit for {nn}")
    return credit


def _has_verified_nobody(folder, r, *, required_lists=None):
    """Return (ok, why) verifying that an unlisted row has state=NOBODY and a valid record/first_lister.json proof."""
    if not folder or not r.get("folder"):
        return False, "no star folder"
    rec = Path(folder)/r["folder"]/"record"
    nn = r["planet"][-2:]
    how = sf.read(rec/"how.json")
    lf = ((how.get("signals") or {}).get(nn) or {}).get("listed_first") or {}
    if lf.get("state") != first_lister.NOBODY:
        return False, f"listed_first.state is {lf.get('state')!r}, not NOBODY"
    fl_doc = sf.read(rec/"first_lister.json")
    sig_fl = (fl_doc.get("signals") or {}).get(nn) or {}
    if sig_fl.get("state") != first_lister.NOBODY:
        return False, "record/first_lister.json missing NOBODY entry"
    return first_lister.valid_nobody_proof(sig_fl.get("proof"), required_lists=required_lists)


def _check_batch_first_listers(folder, rows, *, shelf=None, index_path=None, lists=None, mirrors=None, check_shelf=True):
    """Check the page and challenge it against independent same-signal rows."""
    errs = []
    folder = Path(folder)
    for r in rows:
        if r.get("status") != "validated" or not r.get("folder"):
            continue
        rec = folder/r["folder"]/"record"
        nn = r["planet"][-2:]
        try:
            lf = record_credit(folder, r)
            evidence = record_evidence(folder, r)
            if evidence is not None:
                if check_shelf:
                    first_evidence.challenge_record(rec, nn, r["planet"], evidence, shelf=shelf,
                                                    index_path=index_path, lists=lists, mirrors=mirrors)
                continue
        except (KeyError, OSError, TypeError, ValueError) as exc:
            errs.append(str(exc))
            continue
        # The table can predate an amendment. Compare the actual page with
        # the record, then compare that credit with the dated shelf below.
        try:
            page = (rec.parent/"README.md").read_text()
        except OSError as exc:
            errs.append(f"{r['planet']}: cannot read credit on page ({exc})")
            continue
        page = page.replace("the Exoplanet Follow-up Observing Program (ExoFOP)", "ExoFOP")
        page = page.replace("the Transiting Exoplanet Survey Satellite (TESS)", "TESS")
        by = plain.clean_listed_by(lf["who"])
        day = lf.get("when")
        suffix = f" on {day}" if day and str(day) not in by else ""
        claim = f"first listed by {by}{suffix}" if by else "not in any public candidate list I searched"
        if f"{r['planet']} was {claim}." not in page:
            errs.append(f"{r['planet']}: page disagrees with recorded first lister")
        r = dict(r, first_listed_by=lf["who"])
        state = lf.get("state")
        if state == first_lister.UNKNOWN:
            errs.append(f"{r['planet']}: first lister is UNKNOWN ({lf.get('question') or lf.get('reason') or 'unresolved'})")
            continue
        ids, period, period_err = first_lister.star_ids_from_record(rec, nn)
        fl = None
        if check_shelf:
            fl = first_lister.check_signal(ids, period, period_err, record=rec, shelf=shelf, index_path=index_path, lists=lists, mirrors=mirrors)
        if not r.get("first_listed_by"):
            ok_nb, why_nb = _has_verified_nobody(folder, r, required_lists=lists)
            if not ok_nb:
                errs.append(f"{r['planet']}: unlisted without NOBODY proof ({why_nb})")
            if fl is not None:
                if fl["state"] == first_lister.LISTED:
                    ours, _ = first_evidence.publication(rec, nn)
                    if conflict := first_evidence.contradiction(fl, ours):
                        errs.append(f"{r['planet']}: marked unlisted but listed by {conflict}")
                elif fl["state"] == first_lister.UNKNOWN:
                    errs.append(f"{r['planet']}: marked unlisted but shelf check is UNKNOWN ({fl.get('question') or fl.get('reason')})")
        else:
            if fl is not None:
                if fl["state"] == first_lister.UNKNOWN:
                    errs.append(f"{r['planet']}: UNKNOWN: {fl.get('question') or fl.get('reason')}")
                if missing := first_evidence.missing_joint(lf, fl):
                    errs.append(f"{r['planet']}: missing joint credit for {', '.join(missing)}")
                older = first_lister.check_older_lister(r["first_listed_by"], lf.get("when"), fl)
                if older:
                    errs.append(f"{r['planet']}: older lister {older['who']} on {older['when']} at {older['place']} precedes named lister {r['first_listed_by']} ({lf.get('when')})")
    return errs


# ---------------------------------------------------------------- the page to look through
def look_page(folder, name, rows, out, test=""):
    """test: words that stand above everything in large type, where this is no real batch."""
    parts, nav = [], []
    for idx, r in enumerate(rows, 1):
        svg = (Path(folder)/r["folder"]/f"{sf.file_of(dict(name=r['planet'][:-3]), r['planet'][-2:])}_transit.svg").read_text()
        word = notes(folder, r)
        public = f"public program alone {percent(r['fpp_public_triceratops'])}" if r["fpp_public_triceratops"] is not None else ""
        tic_part = f"TIC {r['tic']}" if r.get("tic") else ""
        alone_part = f" (alone {percent(r['fpp_without_other_planets'])})" if r.get("fpp_without_other_planets") is not None and r.get("fpp") is not None and abs(r["fpp_without_other_planets"]-r["fpp"]) > 1e-6 else ""
        credit = record_credit(folder, r)
        evidence = record_evidence(folder, r)
        if evidence is not None:
            listed_part = html.escape(first_evidence.sentence(r["planet"], evidence)[2:])
        elif listed_by := credit["who"]:
            listed_part = html.escape(first_evidence.first_claim(r["planet"], listed_by))
        else:
            ok_nb, why_nb = _has_verified_nobody(folder, r)
            need(ok_nb, f"{r['planet']}: look_page cannot write 'not in any public list I searched' without NOBODY proof ({why_nb})")
            listed_part = "not in any public list I searched"
        mass = ""
        if r["status"] == "validated" and (r.get("radius_earth") or 0) >= verdict.RADIUS:
            mass = "<p>" + html.escape(plain.giant_row(Path(folder)/r["folder"], r["planet"])) + "</p>"
        anchor = f"p-{idx}"
        if word or r["status"] != "validated":
            nav.append(f'<a href="#{anchor}">{html.escape(r["planet"])}</a>')
        parts.append(f'<section data-name="{html.escape(r["planet"].lower())} {html.escape(tic_part.lower())}" data-fpp="{r["fpp"] if r["fpp"] is not None else 1}" data-period="{r["period_days"] if r["period_days"] is not None else 0}" data-look="{1 if word else 0}"><h2 id="{anchor}">{html.escape(r["planet"])} <small>{tic_part}{" · "+html.escape(r["status"].upper()) if r["status"] != "validated" else ""}</small></h2><p>{number(r["period_days"], ".5f")} days · {number(r["radius_earth"], ".2f")} Earth radii · {number(r["transits"], ".0f")} transits · chance of another cause {percent(r["fpp"])}{alone_part}, of a neighbour {percent(r["nfpp"])}'
                     f'{" · "+public if public else ""} · {html.escape(r["exam"])} · {listed_part}</p>{mass}{f"<p class=look>Look at: {html.escape(word)}</p>" if word else ""}{svg}</section>')
    jump = f'<p class=jump>Jump to notes ({len(nav)}): {" · ".join(nav)}</p>' if nav else ""
    n_look = sum('class=look' in p for p in parts)
    bar = (
        '<div class=bar><input id=q placeholder="Filter by planet, TIC, KIC, or EPIC..." autocomplete=off>'
        '<label><input type=checkbox id=only> Notes only</label>'
        '<select id=srt><option value=orig>Order: default</option><option value=fpp>Sort: highest FPP</option><option value=fpp_asc>Sort: lowest FPP</option><option value=per>Sort: longest period</option></select>'
        f'<span id=shown>{len(parts)}</span> shown</div>'
    )
    script = (
        '<script>(function(){var box=document.getElementById("cards"),q=document.getElementById("q"),only=document.getElementById("only"),srt=document.getElementById("srt"),sh=document.getElementById("shown");'
        'var items=Array.from(box.children).map(function(el,i){el.dataset.orig=i;return el;});'
        'function run(){var s=q.value.trim().toLowerCase(),o=only.checked,k=srt.value,n=0;'
        'var arr=items.slice().sort(function(a,b){if(k==="fpp")return(+b.dataset.fpp)-(+a.dataset.fpp);if(k==="fpp_asc")return(+a.dataset.fpp)-(+b.dataset.fpp);if(k==="per")return(+b.dataset.period)-(+a.dataset.period);return(+a.dataset.orig)-(+b.dataset.orig);});'
        'arr.forEach(function(el){var ok=(!s||el.dataset.name.indexOf(s)>=0)&&(!o||el.dataset.look==="1");el.style.display=ok?"":"none";if(ok)n++;box.appendChild(el);});sh.textContent=n;}'
        'q.addEventListener("input",run);only.addEventListener("change",run);srt.addEventListener("change",run);})();</script>'
    )
    (out/"look.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{name}: {len(rows)} {'planet' if len(rows) == 1 else 'planets'} to look at</title>
<style>:root{{--ink:#22272d;--soft:#5d6b7a;--line:#d5dbe2;--ground:#fff;--mark:#8a4b00}}@media(prefers-color-scheme:dark){{:root{{--ink:#e8ebee;--soft:#a5b0bb;--line:#39424c;--ground:#15191d;--mark:#ffb866}}}}
body{{font:15px/1.45 system-ui,sans-serif;color:var(--ink);background:var(--ground);max-width:800px;margin:0 auto;padding:24px 16px}}h1{{font-size:22px}}h2{{font-size:17px;margin:0}}small,p{{color:var(--soft)}}p{{margin:4px 0 8px}}.look{{color:var(--mark)}}.jump{{font-size:13px}}.jump a{{color:var(--mark)}}.test{{font-size:34px;line-height:1.2;font-weight:700;color:var(--mark);border:3px solid var(--mark);border-radius:6px;padding:14px 18px;margin:0 0 20px}}.bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:12px 0;padding:8px 10px;border:1px solid var(--line);border-radius:6px}}.bar input[type=text],.bar input:not([type]),.bar select{{font:inherit;padding:4px 8px;border:1px solid var(--line);border-radius:4px;background:var(--ground);color:var(--ink)}}section{{border-top:1px solid var(--line);padding:14px 0}}svg{{max-width:100%;height:auto;border-radius:4px}}</style>
{f'<p class="test">{html.escape(test)}</p>' if test else ""}<h1>{name}: {len(rows)} {'planet' if len(rows) == 1 else 'planets'}</h1><p>Nothing of this is public. One line and one picture for each planet. {n_look} {'has' if n_look == 1 else 'have'} a note on what to look at.</p>{jump}{bar}
<div id=cards>{"".join(parts)}</div>{script}</html>""")


# ---------------------------------------------------------------- vector transit grid PDF for Figure 1 (pure Python, deterministic)
def _sort_by_radius(rows):
    """Order light-curve panels from smallest to largest planet radius."""
    return sorted(rows, key=lambda r: (r["radius_earth"] if r.get("radius_earth") is not None else float("inf"), r["planet"]))


def _pictured(rows):
    """The figure shows the planets of the batch. A withdrawn one stands in the table; it is drawn only where nothing else is."""
    return [r for r in rows if r["status"] == "validated"] or list(rows)


def _transit_grid_chunks(rows):
    """Split radius-ordered rows into compact pages fitting up to MAX_PDF_FIG (~120-132) planets cleanly."""
    ordered = _sort_by_radius(_pictured(rows))[:plain.MAX_PDF_FIG]
    if not ordered:
        return []
    n = len(ordered)
    if n <= 24:
        return [ordered]
    n_pages = (n + plain.PDF_FIG_PER_PAGE - 1) // plain.PDF_FIG_PER_PAGE
    per_page = (n + n_pages - 1) // n_pages
    return [ordered[i : i + per_page] for i in range(0, n, per_page)]


def _draw_transit_page(folder, shown, out_pdf):
    """Draw one cropped vector PDF page of folded transit light curves + fitted models."""
    n = len(shown)
    cols = 1 if n == 1 else (2 if n <= 8 else (4 if n <= 24 else (5 if n <= 40 else 6)))
    nrows = (n + cols - 1) // cols
    if cols == 1:
        cell_w, cell_h, gap_x, gap_y, pad = (440, 140, 20, 14, 8)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (9, 7.2, 6.5, 21, 30, 18)
        t_off, ax_off, pt_r, lw_err, lw_mod = (10, 6, 0.8, 0.45, 1.0)
    elif cols == 2:
        cell_w, cell_h, gap_x, gap_y, pad = (235, 96, 22, 8, 6) if nrows >= 4 else (235, 110, 22, 11, 8)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (9, 7.2, 6.5, 21, 30, 18)
        t_off, ax_off, pt_r, lw_err, lw_mod = (10, 6, 0.8, 0.45, 1.0)
    elif cols == 4:
        cell_w, cell_h, gap_x, gap_y, pad = (165, 68, 12, 6, 5)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (7.2, 5.2, 4.8, 15.5, 21, 13)
        t_off, ax_off, pt_r, lw_err, lw_mod = (8, 4, 0.8, 0.45, 1.0)
    elif cols == 5:
        cell_w, cell_h, gap_x, gap_y, pad = (83, 66, 6, 4, 3)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (5.6, 4.4, 4.0, 12.2, 16.5, 9.5)
        t_off, ax_off, pt_r, lw_err, lw_mod = (6.2, 2.5, 0.55, 0.35, 0.8)
    else:
        cell_w, cell_h, gap_x, gap_y, pad = (69, 54, 5, 3.0, 3)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (4.9, 3.8, 3.5, 10.4, 14.0, 8.0)
        t_off, ax_off, pt_r, lw_err, lw_mod = (5.3, 2.0, 0.5, 0.32, 0.75)
    wide = 2 * pad + cols * cell_w + (cols - 1) * gap_x
    high = 2 * pad + nrows * cell_h + (nrows - 1) * gap_y
    esc = lambda s: s.encode("cp1252", "replace").decode("cp1252").replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")
    text = lambda x, y, s, size=8, font="F1": f"BT /{font} {size} Tf {x:.1f} {y:.1f} Td ({esc(s)}) Tj ET"
    ops = []
    for k, r in enumerate(shown):
        col, row_i = k % cols, k // cols
        x0 = pad + col * (cell_w + gap_x)
        top = high - pad - row_i * (cell_h + gap_y)
        nn, record = r["planet"][-2:], Path(folder)/r["folder"]/"record"
        st_tag = f"  {r['status'].upper()}" if r["status"] != "validated" else ""
        ops.append("0.13 0.15 0.18 rg " + text(x0, top - t_off, f"{r['planet']}{st_tag}", f_title, "F2"))
        if cols >= 5:
            sub_txt = f"R={number(r['radius_earth'], '.2f')} P={number(r['period_days'], '.2f')} d FPP {percent(r['fpp'])}"
        else:
            sub_txt = f"P = {number(r['period_days'], '.4f')} d, R = {number(r['radius_earth'], '.2f')} R_E, FPP {percent(r['fpp'])}"
        ops.append("0.36 0.42 0.48 rg " + text(x0, top - y_sub, sub_txt, f_sub))
        table = lambda nm: [[float(v) for v in line.split(",")[:3]] for line in (record/nm).read_text().splitlines()[1:]] if (record/nm).is_file() else []
        fold, model = table(f"planet_{nn}_fold.csv"), table(f"planet_{nn}_model.csv")
        if fold:
            a, b = fold[0][0], fold[-1][0]
            low = min([q[1] - q[2] for q in fold] + [q[1] for q in model])
            up = max(q[1] + q[2] for q in fold)
            y_bot, y_top = top - cell_h + y_bot_off, top - y_top_off
            X = lambda v: x0 + (v - a) / ((b - a) or 1) * cell_w
            Y = lambda v: y_bot + (v - low) / ((up - low) or 1) * (y_top - y_bot)
            ops.append(f"0.84 0.86 0.89 RG 0.4 w {x0:.1f} {Y(0):.1f} m {x0+cell_w:.1f} {Y(0):.1f} l S")
            ops.append(f"0.11 0.23 0.36 RG {lw_err:.2f} w " + " ".join(f"{X(q[0]):.1f} {Y(q[1]-q[2]):.1f} m {X(q[0]):.1f} {Y(q[1]+q[2]):.1f} l S" for q in fold)
                       + " 0.11 0.23 0.36 rg " + " ".join(f"{X(q[0])-pt_r:.1f} {Y(q[1])-pt_r:.1f} {2*pt_r:.1f} {2*pt_r:.1f} re f" for q in fold))
            if model:
                ops.append(f"0.77 0.31 0.12 RG {lw_mod:.2f} w " + " ".join(f"{X(q[0]):.1f} {Y(q[1]):.1f} {'m' if not t else 'l'}" for t, q in enumerate(model)) + " S")
            ax_txt = f"{a:.1f}..{b:.1f} h; {low:.0f}..{up:.0f} ppm" if cols >= 5 else f"{a:.1f} to {b:.1f} h from mid-transit; {low:.0f} to {up:.0f} ppm"
            ops.append("0.36 0.42 0.48 rg " + text(x0, top - cell_h + ax_off, ax_txt, f_axis))
    stream = "\n".join(ops)
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Count 1 /Kids [5 0 R] >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {wide} {high}] /Contents 6 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>",
        f"<< /Length {len(stream.encode('cp1252'))} >>\nstream\n{stream}\nendstream",
    ]
    data, at = b"%PDF-1.4\n", []
    for i, o in enumerate(objects, 1):
        at.append(len(data))
        data += f"{i} 0 obj\n{o}\nendobj\n".encode("cp1252")
    data += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode() + "".join(f"{a:010d} 00000 n \n" for a in at).encode() + f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{len(data)}\n%%EOF\n".encode()
    Path(out_pdf).write_bytes(data)


def transit_grid_pdf(folder, rows, out_pdf):
    """Draw folded transit light curves (ordered by planet radius) into one cropped vector PDF page."""
    chunks = _transit_grid_chunks(rows)
    _draw_transit_page(folder, chunks[0] if chunks else [], out_pdf)


def transit_grid_pdfs(folder, rows, out_dir, stem="fig1_transits"):
    """Draw 1 or more compact radius-ordered transit grid PDF pages (fitting ~120 planets without wasting pages).
    Returns list of (filename, start_idx_1based, end_idx_1based, n_total_shown)."""
    out_dir = Path(out_dir)
    chunks = _transit_grid_chunks(rows)
    total = sum(len(c) for c in chunks)
    made, idx = [], 1
    for pno, ch in enumerate(chunks, 1):
        fname = f"{stem}.pdf" if len(chunks) == 1 else f"{stem}_{pno}.pdf"
        _draw_transit_page(folder, ch, out_dir/fname)
        made.append((fname, idx, idx + len(ch) - 1, total))
        idx += len(ch)
    return made


# ---------------------------------------------------------------- Askully v3 batch paper & askully-post.json
def _tectonic_bin():
    found = shutil.which("tectonic")
    if found:
        return found
    local = Path.home()/".local/bin/tectonic"
    need(local.is_file(), "tectonic is required to compile the Askully v3 batch paper")
    return str(local)


def listing_notes(folder, rows, cite, references):
    """Table notes and matching numbered references for unsettled priority."""
    notes = []
    for row in rows:
        if not row.get("first_listing_note"):
            continue
        result = first_evidence.validate(record_evidence(folder, row))
        need(first_evidence.details(result)["first_listing_note"] == row["first_listing_note"],
             f"{row['planet']}: inconsistent listing note")
        keys = []
        for hit in first_evidence.listers(result)[:3]:
            ref = first_evidence.reference(hit, result)
            references[ref] = _tex_esc(ref).replace("/", r"/\allowbreak{}")
            keys.append(ref)
        text = first_evidence.joint_sentence(row["planet"], result)
        notes.append(r"{\footnotesize\raggedright " + _tex_esc(text[:-1]) + cite(*keys) + r".\par}" + "\n")
    # The notes stand before the list of sources: the first one says what the short name means.
    return re.sub(r"\bExoFOP\b", "the Exoplanet Follow-up Observing Program (ExoFOP)", "".join(notes), count=1)


def table_location(name, rows, gone):
    """Even withdrawals outside the planet sample are printed in the paper."""
    return r"listed at the end of Table~\ref{tab:results}"


def search_scope(unit):
    return (f"I count each archive group once for the stars in this {unit}. "
            "On each star page I count its searches separately.")


def withdrawal_notes(folder, gone):
    notes = []
    for row in gone:
        signals = sf.read(Path(folder)/row["folder"]/"record/status.json").get("signals") or {}
        reason = signals.get(row["planet"][-2:], {}).get("why")
        if reason:
            notes.append(f'{row["planet"]}: {fi.withdrawal_text(sf.single(reason))}')
    return "\n".join(notes)


def batch_paper_and_post(folder, name, rows, everything, commit, out_pdf, out_tex, out_post, doi=None, askully_footer=None, replaced_stars=(), overview_pdf=None):
    """Build the Askully v3 batch paper (LaTeX + compiled PDF, aims at 5 pages, 6 at most) and askully-post.json."""
    folder = Path(folder)
    a = json.loads((folder/fi.ABOUT).read_text())
    ai = plain.validate_ai(a, require_checked=True)
    use_footer = plain.use_askully_footer(a) if askully_footer is None else bool(askully_footer)
    k = int(name.split("-")[-1])
    day = fi.today_utc()
    day_long = datetime.date.fromisoformat(day).strftime("%-d %B %Y")
    good = [r for r in rows if r["status"] == "validated"]
    gone = [r for r in rows if r["status"] != "validated"]
    gone_where = table_location(name, rows, gone)
    withdrawals = _withdrawn_count(len(gone))
    gone_names = f" ({', '.join(r['planet'] for r in gone)})" if len(gone) <= 3 else ""
    tels, tel_list, has_dr4 = _missions(folder, rows or everything)
    missions_intro = _missions_intro(tels)
    n_good, n_stars = len(good), len({r["folder"] for r in good})
    judge = (folder/fi.JUDGE).read_text().strip()
    every_src, some_src, days, _ = asked(folder, good or rows)
    has_k2 = "K2" in tels
    has_tess = "TESS" in tels
    has_kep = any(t in ("Kepler", "K2") for t in tels)
    has_multi = any(plain.has_multi_factor(plain.three_odds(folder/r["folder"], r["planet"][-2:])) for r in good)

    # Dynamic citation registry: every added reference is guaranteed to be cited
    images, image_refs = image_rights.batch_images(folder, good)
    refs = []
    def cite(*keys):
        nums = []
        for key in keys:
            if key not in refs:
                refs.append(key)
            nums.append(str(refs.index(key) + 1))
        return f"~[{', '.join(nums)}]"

    # Gather exam summary, total transits, access dates, and switched_off stats across batch rows
    total_transits = sum(int(round(r["transits"])) for r in rows if r.get("transits") is not None)
    n_sectors = 0
    for star_dir in sorted({r["folder"] for r in rows}):
        dat = sf.read(folder/star_dir/"record/data.json")
        n_sectors += sum(1 for f in dat.get("files") or [] if f.get("what") == "light curve" and not f.get("error"))
    mast_acc, gaia_acc = _access_dates(folder, rows)
    exams = []
    for r in good:
        doc = sf.read(folder/r["folder"]/f"{Path(r['folder']).name}.json")
        sig = next((s for s in doc.get("signals") or [] if s["name"] == r["planet"]), None)
        if sig and (sig.get("exam") or {}).get("name"):
            exams.append(sig["exam"])
    all_listed = bool(good) and all(r.get("first_listed_by") for r in good)
    sig_phrase = "listed transit" if all_listed else "transit"
    sw_sum = plain.switched_off_summary(folder, good) if good else dict(by_off={}, n_sensitivity=0, n_total=0)
    unpub_good = plain.unpublished_method_planets(folder, good) if good else []
    orb_good = plain.orbits_only_planets(folder, good) if good else []

    # Overview figure slot (card 101): use explicit overview_pdf if given, else look beside out_tex or in batches/name
    ov_path = Path(overview_pdf) if overview_pdf else None
    if ov_path is None:
        for cand in (Path(out_tex).with_name("fig_overview.pdf"), folder/"batches"/name/"overview.pdf"):
            if cand.is_file():
                ov_path = cand
                break
    has_overview = bool(ov_path and ov_path.is_file())

    remeasured = _is_remeasured_batch(folder, good)
    # Unified batch title (same pattern as Zenodo metadata)
    paper_title = batch_title(k, n_good, n_stars, tel_list, len(gone), remeasured=remeasured)

    # Build context FIRST so citations appear in clean ascending order [1], [2], [3], ...
    c_ctx = cite(*(["Giacalone2021", "Gaia2026"] if has_dr4 else ["Giacalone2021"]))
    if good and remeasured:
        context_s = (
            f"I first published these {n_good} {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} one by one in December 2026 (DOI per planet in Table~\\ref{{tab:results}} and the batch table). "
            f"Here I measure them again with one program; nothing here is a new discovery. "
            f"Statistical validation weighs non-planet explanations using public light curves from {missions_intro}, pixel images, and Gaia data{c_ctx}."
        )
        question_s = f"Do these {n_good} earlier planets in batch {k} still pass statistical validation when measured again with one program on public light curves and Gaia data alone?"
    else:
        context_s = (
            f"Public light curves from {missions_intro} show repeating dips that can come from planets or from eclipsing stars. "
            f"Statistical validation estimates the chance of non-planet explanations using public light curves, pixel images, and Gaia data{c_ctx}."
            if good else
            f"Public light curves from {missions_intro} are kept in an open catalogue where withdrawn entries stay marked{c_ctx}. "
            f"Batch {k} records the withdrawal of {len(gone)} earlier {'signal' if len(gone) == 1 else 'signals'}."
        )
        q_star = "its star" if n_good == 1 else ("their star" if n_stars == 1 else "their stars")
        question_s = (
            f"{'Does' if n_good == 1 else 'Do'} {n_good} {sig_phrase} {'signal' if n_good == 1 else 'signals'} in batch {k} come from {'a planet' if n_good == 1 else 'planets'} around {q_star}, given public light curves and Gaia data alone?"
            if good else
            f"Which previously validated signals in this catalogue are withdrawn in batch {k}, and why?"
        )

    if good:
        p_lo, p_hi = min(r["period_days"] for r in good), max(r["period_days"] for r in good)
        r_lo, r_hi = min(r["radius_earth"] for r in good), max(r["radius_earth"] for r in good)
        sum_fpp = sf.expected_false(folder, good)
        span_txt = (
            f"with a radius of {r_lo:.2f} Earth radii and an orbital period of {p_lo:.2f} days"
            if n_good == 1 else
            f"with radii of {r_lo:.2f} to {r_hi:.2f} Earth radii and orbital periods of {p_lo:.2f} to {p_hi:.2f} days"
        )
        if remeasured:
            finding_s = (
                f"All {n_good} earlier {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} pass again, {span_txt}. "
                f"Each has a false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent{cite('Giacalone2021', 'Collier2026')}."
            )
        else:
            finding_s = (
                f"I statistically validate {n_good} {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'}, {span_txt}. "
                f"Each has a false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent{cite('Giacalone2021', 'Collier2026')}."
            )
        if gone:
            finding_s += f" The {withdrawals}{gone_names} {'is' if len(gone) == 1 else 'are'} {gone_where}."
    else:
        sum_fpp = 0.0
        gone_list_s = gone_names or f" ({gone_where})"
        finding_s = (
            f"Batch {k} withdraws {len(gone)} previously validated {'signal' if len(gone) == 1 else 'signals'}{gone_list_s}. "
            "No new planets are added in this batch. Earlier records stay archived and marked as withdrawn."
        )

    c_gaia = cite("Gaia2026") if has_dr4 else ""
    c_hsu = cite("Hsu2019")
    c_burke = cite("Burke2019")
    ld_keys = [*(['Claret2017'] if has_tess else []), *(['Claret2011'] if has_kep else [])] or ['Claret2017']
    c_ld = cite(*ld_keys)
    c_tayar = cite("Tayar2022")
    c_lw = cite("LedoitWolf2004")
    c_k2 = cite("Vanderburg2014") if has_k2 else ""
    c_giac = cite("Giacalone2021")
    c_wood = cite("Wood2021")
    c_moe = cite("Moe2017") if orb_good else ""
    c_guerrero = cite("Guerrero2021") if has_multi else ""
    c_coll = cite("Collier2026")
    c_mistry = cite("Mistry2023")

    prior_when = _date_phrase(days)
    cat_list = [
        "the TESS Input Catalog" if "TESS" in tels else "the Transiting Exoplanet Survey Satellite (TESS) Input Catalog",
        *(["the Kepler Input Catalog"] if "Kepler" in tels else []),
        *(["the Ecliptic Plane Input Catalog (EPIC)"] if "K2" in tels else []),
    ]
    cats_s = cat_list[0] if len(cat_list) == 1 else ", ".join(cat_list[:-1]) + " and " + cat_list[-1]
    gaia_cat_s = f"({gaia_acc}) and {cats_s}." if len(cat_list) == 1 else f"({gaia_acc}). Star properties also use {cats_s}."
    sel_s = plain.selection_sentence(n_good, a.get("total_passed_rules"))
    data_items = [
        f"Public light curves and pixel files from {tel_list} come from the Mikulski Archive for Space Telescopes (MAST), {mast_acc}. The batch uses {n_sectors} light-curve {'file' if n_sectors == 1 else 'files'} covering {total_transits} {'transit' if total_transits == 1 else 'transits'} across {len({r['folder'] for r in rows})} {'star' if len({r['folder'] for r in rows}) == 1 else 'stars'}.",
        f"Star positions, distances, brightnesses, and nearby stars come from Gaia {'Data Release 4 (DR4)' if has_dr4 else 'public catalogues'}{c_gaia} {gaia_cat_s}",
        *([f"Selection: {sel_s}"] if sel_s else []),
    ]

    fpp_term = "FPP and NFPP" if good else "false-positive probability (FPP) and nearby false-positive probability (NFPP)"
    mass_notes = plain.giant_cells(folder, good)
    method_items = [
        f"Settle each orbital period blind by jointly modelling periodic dips, single dips, and stellar baselines with planet occurrence priors{c_hsu}, checked by a second likelihood-ratio search. Accept only periods with a calibrated false-period chance below 1 percent{c_burke}.",
        f"Fit a quadratic limb-darkened transit model{c_ld} with per-transit baselines and measured correlated-noise factors by Markov chain sampling, using host-star properties with systematic error floors{c_tayar}.",
        f"Localise each dip on the sky from in-transit minus out-of-transit pixel images using shrunk pixel-noise covariances{c_lw} against nearby stars{' (or multi-aperture K2 light curves' + c_k2 + ')' if has_k2 else ''}.",
        f"Compute {fpp_term} with TRICERATOPS (a statistical validation program){c_giac}, weighting unseen bound companions by the chance Gaia would miss them{c_wood}."
        + (f" An unpublished step also checks Gaia epoch positions against companion orbits{c_moe}." if orb_good else "")
        + (f" Multi-transiting systems include the multiplicity factor{c_guerrero}." if has_multi else ""),
        f"Require FPP below 1.5 percent, NFPP below 0.1 percent, signal-to-noise at least 7{c_coll} before correlated noise, radius below 8 Earth radii{c_mistry}, and no prior validation in public archives.",
    ]

    if mass_notes:
        method_items[-1] = (
            f"Require FPP below 1.5 percent, NFPP below 0.1 percent, signal-to-noise at least 7{c_coll} "
            "before correlated noise, and no prior validation in public archives. "
            f"At 8 Earth radii or more{c_mistry}, I require a Gaia mass limit and include the probability "
            "of a heavier companion in the FPP."
        )

    # Keep exactly the planets that fit in the old prefix. Withdrawals never use that cutoff.
    tbl_good = [r for r in rows[:plain.MAX_PDF_TABLE] if r["status"] == "validated"]
    tbl_rows = tbl_good + gone
    t3_tbl = [plain.three_odds(folder/r["folder"], r["planet"][-2:]) for r in tbl_rows]
    teffs_tbl = [_star_teff(folder, r) for r in tbl_rows]
    any_tbl_factor = any(plain.has_multi_factor(t3) for t3 in t3_tbl)
    has_tmag = any(r.get("tess_mag") is not None for r in tbl_rows)
    has_teff = any(t is not None for t in teffs_tbl)
    has_pm_err = any(
        any(r.get(ek) is not None and math.isfinite(r[ek]) and r[ek] > 0 for ek in ("period_plus", "period_minus", "radius_plus", "radius_minus"))
        for r in tbl_rows
    )
    nfpp_vals = [percent(r["nfpp"]) for r in tbl_rows]
    show_nfpp = len(set(nfpp_vals)) > 1
    show_status = bool(gone)
    show_held = plain.decided_by_another(tbl_rows)

    col_headers = ["Signal" if gone else "Planet", "Period (d)", r"Radius ($R_\oplus$)"]
    if has_tmag:
        col_headers.append("TESS mag")
    if has_teff:
        col_headers.append(r"Star $T$ (K)")
    col_headers += ["Public FPP", "Gaia FPP", "Full FPP"]
    if any_tbl_factor:
        col_headers.append("Multi-planet FPP")
    if show_nfpp:
        col_headers.append("NFPP")
    if show_held:
        col_headers += ["Deciding FPP", "Deciding NFPP"]
    if remeasured:
        col_headers.append("First DOI")
    if show_status:
        col_headers.append("Status")

    t_rows = []
    for r, t3, teff in zip(tbl_rows, t3_tbl, teffs_tbl):
        po_r = _signal_prior_old(folder, r) if remeasured else None
        cells = [
            _tex_esc(sf.display_planet(r["planet"], po_r) if remeasured else r["planet"]),
            _fmt_pm_tex(r["period_days"], r.get("period_plus"), r.get("period_minus"), 5, 7),
            _fmt_pm_tex(r["radius_earth"], r.get("radius_plus"), r.get("radius_minus"), 2, 3),
        ]
        if has_tmag:
            cells.append(number(r.get("tess_mag"), ".2f", none="---"))
        if has_teff:
            cells.append(number(teff, ".0f", none="---"))
        cells += [
            _tex_esc(plain.fmt_odds_cell(t3["public"])),
            _tex_esc(plain.fmt_odds_cell(t3["gaia"])),
            _tex_esc(plain.fmt_odds_cell(t3["full"])),
        ]
        if any_tbl_factor:
            cells.append(_tex_esc(plain.fmt_odds_cell(t3["with_factor"]) if plain.has_multi_factor(t3) else "same"))
        if show_nfpp:
            cells.append(_tex_esc(percent(r["nfpp"])))
        if show_held:
            cells += [_tex_esc(percent(r[k])) for k in fi.HELD]
        if remeasured:
            cells.append(_tex_esc(po_r["doi"] if po_r else "---"))
        if show_status:
            cells.append(_tex_esc(r["status"]))
        if tbl_good and len(t_rows) == len(tbl_good):
            t_rows.append(r"    \midrule")
        t_rows.append("    " + " & ".join(cells) + " \\\\")

    # Pre-plan transit grid pages (radius-ordered, fitting ~120 planets cleanly)
    lc_chunks = _transit_grid_chunks(rows)
    lc_rows = _pictured(rows)
    n_lc_pages = len(lc_chunks)
    n_lc_shown = sum(len(c) for c in lc_chunks)
    remaining = n_good - len(tbl_good)
    more_rows_note = ""
    if remaining:
        where = f"batches/{name}/README.md"
        if gone:
            where = rf"\mbox{{{where}}}"  # Keep the hyphen in the batch ID when extracting PDF text.
        noun = "planet is" if gone and remaining == 1 else "planets are"
        more_rows_note = f" The remaining {remaining} {noun} in the batch table at {where}."
    planet_word = "planet" if n_good == 1 else "planets"
    tbl_who = f"all {n_good}" if not remaining else f"the first {len(tbl_good)} of {n_good}"
    table_count = f"{tbl_who} {planet_word}"
    if gone:
        shown = f"{len(tbl_good)} of {n_good}" if remaining else str(n_good)
        table_count = (f"{shown} validated {planet_word} and " if good else "") + withdrawals
    fig_noun = planet_word
    if gone:
        fig_noun = f"validated {planet_word}" if good else ("withdrawn signal" if len(gone) == 1 else "withdrawn signals")
    if n_lc_pages <= 1:
        lc_ref_s = "Figure~\\ref{fig:transits}"
    else:
        lc_ref_s = f"Figures~\\ref{{fig:transits1}}--\\ref{{fig:transits{n_lc_pages}}}"
    ov_lead = " Figure~\\ref{fig:overview} places this batch within the catalogue." if has_overview else ""
    results_lead = f"Table~\\ref{{tab:results}} lists {table_count} in batch {k}"
    if gone:
        results_lead += f". {lc_ref_s} {'shows' if n_lc_pages <= 1 else 'show'} folded light curves for the {fig_noun} ordered by planet radius."
    else:
        fig_who = "its" if n_good == 1 else ("their" if n_good <= plain.MAX_PDF_FIG else f"the first {plain.MAX_PDF_FIG} of {n_good}")
        results_lead += f", and {lc_ref_s} {'shows' if n_lc_pages <= 1 else 'show'} {fig_who} folded light curves ordered by planet radius."
    results_lead += ov_lead + more_rows_note
    if good:
        results_lead += f" Across the {n_good} validated {'planet' if n_good == 1 else 'planets'}, summed FPP values predict {sum_fpp:.2f} false positives in this batch."
        if weighed := sf.deciding_sentence(folder, good):
            results_lead += " "+_tex_esc(weighed)
    if has_multi:
        helped_rows = [r for r in good if r.get("fpp_without_other_planets") is not None and r.get("fpp") is not None and r["fpp_without_other_planets"] >= 0.015 and r["fpp"] < 0.015]
        if helped_rows:
            helped_names = sf._join_list([r["planet"] for r in helped_rows[:4]]) if len(helped_rows) <= 4 else f"{', '.join(r['planet'] for r in helped_rows[:3])} and {len(helped_rows)-3} more"
            h_star_w = "its star" if len({r["folder"] for r in helped_rows}) == 1 else "their stars"
            results_lead += f" For {_tex_esc(helped_names)}, counting the other signals of {h_star_w} lowers FPP below 1.5 percent; single-signal odds are in each star folder."
    if gone:
        if len(gone) <= 2:
            told = {}
            for r in gone:
                st = (sf.read(folder/r["folder"]/"record/status.json").get("signals") or {}).get(r["planet"][-2:]) or {}
                told[r["planet"]] = re.split(r"(?<=[.])\s+(?=[A-Z])", fi.withdrawal_text(sf.single(st.get("why") or "").strip())) if st.get("why") else []
            results_lead += f" Withdrawn in this batch: {' and '.join(f'{chr(92)}mbox{{{_tex_esc(p)}}}' for p in told)}."
            for s in _reasons_once(told):
                s = _tex_esc(s.rstrip("."))
                for p in map(_tex_esc, told):  # A name is not broken at its hyphen, or the check of the numbers cannot find it.
                    s = re.sub(rf"(?<![\w{{-]){re.escape(p)}(?!\d)", lambda m: f"\\mbox{{{m[0]}}}", s)
                results_lead += f" {s}."
        else:
            results_lead += f" Withdrawn in this batch: {len(gone)} signals (details are in each star folder and the batch table)."

    # Checked items (exact record counts only; no meta-project local-check line or exam labels)
    prog_checked = [
        _tex_esc(plain.exam_batch_sentence(exams, n_good)),
        *([_tex_esc(giants)] if (giants := plain.giant_exam(exams)) else []),
        f"Earlier work: automated searches checked {len(every_src)} public archives for every star{f' and {len(some_src)} more for some stars' if some_src else ''} {prior_when} and found no prior validation. {search_scope('batch')}" if every_src else f"Earlier work: searches before first publication checked {len(some_src)} public archives across these stars {prior_when} (each star folder lists its sources) and found no prior validation.",
    ]
    if sw_sum["n_sensitivity"] > 0:
        sens_who = f"all {n_good} validated planets" if sw_sum["n_sensitivity"] == n_good else f"{sw_sum['n_sensitivity']} of {n_good} validated planets"
        prog_checked.append(f"Sensitivity checks: {sens_who} were rerun with altered noise, star mass, and background stars; full tables are in each star folder.")
    orb_pdf_item = [_tex_esc(plain.orbits_sentence_batch(orb_good, n_good))] if orb_good else []
    unpub_other = [p for p in unpub_good if p not in orb_good]
    unpub_pdf_item = (
        [f"The validation of {_tex_esc(sf._join_list(unpub_other))} relies on an unpublished extension of TRICERATOPS."]
        if 1 <= len(unpub_other) <= 3 else
        [f"{len(unpub_other)} of the {n_good} validated planets rely on an unpublished extension of TRICERATOPS (see the star folders and batch table)."]
        if len(unpub_other) > 3 else []
    )
    em_raw = [
        (r["planet"], em["score"])
        for r in good
        for em in plain.exominer_low_scores(folder/r["folder"], r["planet"][-2:], period=r.get("period_days"))
    ]
    em_pdf_items = [_tex_esc(plain.exominer_sentence_batch(em_raw, n_good))] if em_raw else []
    n_pass_pub_ne, gaia_need_ne = plain.gaia_limits_needed_planets(folder, good) if good else (0, [])
    gaia_pdf_item = [_tex_esc(plain.gaia_needed_sentence_batch(n_pass_pub_ne, len(gaia_need_ne), n_good))] if gaia_need_ne else []
    image_text = ""
    if images:
        image_text = ("\\begin{table}[ht]\\small\\raggedright\n"
                      + "\n\\par ".join(map(_tex_esc, images)) + "\n\\end{table}\n")
    not_est = [
        f"{sf.caveat(n_good > 1)}",
        "This work has not been reviewed by referees for a journal.",
        (("I used the images listed in this paper" + (cite(*image_refs) if image_refs else "") + ".")
         if images else "I used no high-resolution images or spectra from observers (Exoplanet Follow-up Observing Program, ExoFOP).")
        + " An unseen companion star could change a planet's radius or refute a validation.",
        *gaia_pdf_item,
        *orb_pdf_item,
        *unpub_pdf_item,
        *em_pdf_items,
    ]

    batch_doubts = _doubts.batch_paper_doubts(folder, rows)
    if batch_doubts:
        n_d, n_pl, n_ans = _doubts.batch_doubt_counts(batch_doubts)
        prog_checked.append(
            f"Other works raised {n_d} {'doubt' if n_d == 1 else 'doubts'} about {n_pl} of these planets. My measurements answer {n_ans}; each doubt is on the page of its star."
        )
    repo_url = a.get("address") or ""
    doi_url = f"https://doi.org/{doi}" if doi else ""
    repro_items = [
        *(["Repository (pinned commit): \\url{" + repo_url + "/tree/" + commit + "}."] if repo_url else [f"Pinned commit: \\path{{{commit}}}."]),
        *(["Zenodo archive: \\url{" + doi_url + "}."] if doi_url else ["Zenodo archive: version 1.0.0 packaged with this PDF."]),
        "Public data portals: MAST (\\url{https://mast.stsci.edu/}) and European Space Agency (ESA) Gaia Archive (\\url{https://gea.esac.esa.int/archive/}; credit ESA/Gaia Data Processing and Analysis Consortium, DPAC).",
        f"Equations and published sources: \\path{{programs/{judge}/src/astronomy/basis.json}}.",
        f"Local check and repeat: run \\path{{programs/{judge}/src/astronomy/findings.py}} with \\texttt{{check .}} (Python 3.12+ only), or \\path{{programs/{judge}/src/astronomy/twice.py}} with \\texttt{{{{-}}{{-}}odds stars/STAR}}.",
        f"Licences: results (this paper, tables, plots, pages, records) under {a.get('licence') or 'CC-BY-4.0'}; programs under the MIT License.",
    ]

    # Resolve Askully logo cleanly: omitted from redistributed bundles; fetched on demand if absent locally, else text-only footer
    logo_bytes = None
    if use_footer:
        if ASKULLY_LOGO.is_file():
            logo_bytes = ASKULLY_LOGO.read_bytes()
        else:
            try:
                logo_bytes = archives.load(ASKULLY_LOGO_URL, timeout=8, tries=1)
            except OSError:
                logo_bytes = None
    references = dict(REF_TEXT, **{doi: _tex_esc(ref) for doi, ref in image_refs.items()})
    listing_text = listing_notes(folder, tbl_rows, cite, references)
    if "(ExoFOP)" in listing_text:    # said in full once, where it comes first
        not_est = [x.replace("(Exoplanet Follow-up Observing Program, ExoFOP)", "(ExoFOP)") for x in not_est]
    ref_lines = [f"  \\item[{{[{idx}]}}] {references[key]}" for idx, key in enumerate(refs, 1)]
    if use_footer:
        logo_tex = r"\IfFileExists{askully-logo.png}{\raisebox{-0.25\height}{\includegraphics[height=1.1em]{askully-logo.png}}\ }{}" if logo_bytes else ""
        footer_tex = (
            r"\newcommand{\askullyfooter}{\footnotesize" + logo_tex +
            r"Prepared for sharing on Askully (v3) \textperiodcentered\ \href{https://askully.org}{askully.org}}" + "\n"
            r"\pagestyle{fancy}" + "\n"
            r"\fancyhf{}" + "\n"
            r"\renewcommand{\headrulewidth}{0pt}" + "\n"
            r"\fancyfoot[C]{\askullyfooter}" + "\n"
            r"\fancyfoot[R]{\footnotesize\thepage}" + "\n"
            r"\fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\askullyfooter}\fancyfoot[R]{\footnotesize\thepage}}"
        )
    else:
        footer_tex = (
            r"\pagestyle{fancy}" + "\n"
            r"\fancyhf{}" + "\n"
            r"\renewcommand{\headrulewidth}{0pt}" + "\n"
            r"\fancyfoot[R]{\footnotesize\thepage}" + "\n"
            r"\fancypagestyle{plain}{\fancyhf{}\fancyfoot[R]{\footnotesize\thepage}}"
        )

    # Build figure blocks (optional Card 101 overview figure + 1 or more radius-ordered light-curve grid pages)
    fig_blocks = []
    omission = ""
    if good and gone:
        verb = "is not drawn and appears" if len(gone) == 1 else "are not drawn and appear"
        omission = f" The {withdrawals} {verb} at the end of Table~\\ref{{tab:results}}."
    if has_overview:
        overview_note = ""
        if good and gone:
            # The catalogue plot marks withdrawals with crosses, unlike the transit panels.
            verb = "is" if len(gone) == 1 else "are"
            overview_note = f" Crosses mark withdrawals. The {withdrawals} {verb} {gone_where}."
        ov_opt = "width=0.72\\textwidth,height=0.20\\textheight,keepaspectratio" if (remeasured and n_lc_pages >= 2) else ("width=0.78\\textwidth,height=0.26\\textheight,keepaspectratio" if n_lc_pages >= 2 else "width=0.74\\textwidth,height=0.34\\textheight,keepaspectratio")
        fig_blocks.append(
            "\\begin{figure}[htbp]\n"
            "  \\centering\n"
            f"  \\includegraphics[{ov_opt}]{{fig_overview.pdf}}\n"
            f"  \\caption{{Overview of batch {k} planets in the catalogue.{overview_note}}}\n"
            "  \\label{fig:overview}\n"
            "\\end{figure}"
        )
    if n_lc_pages <= 1:
        fig_cap = (
            f"Folded light curves (points with errors) and fitted transit models (curves) for "
            f"{'all ' + str(len(lc_rows)) if len(lc_rows) <= plain.MAX_PDF_FIG else 'the first ' + str(plain.MAX_PDF_FIG) + ' of ' + str(len(lc_rows))} "
            f"{fig_noun} in batch {k}, ordered by planet radius."
            + (f" Remaining {len(lc_rows) - plain.MAX_PDF_FIG} light curves are in the star folders (Section~6)." if len(lc_rows) > plain.MAX_PDF_FIG else "")
        )
        fig_blocks.append(
            "\\begin{figure}[htbp]\n"
            "  \\centering\n"
            f"  \\includegraphics[width={'0.98' if len(lc_rows) > 8 else '0.82'}\\textwidth]{{fig1_transits.pdf}}\n"
            f"  \\caption{{{fig_cap}{omission}}}\n"
            "  \\label{fig:transits}\n"
            "\\end{figure}"
        )
    else:
        p_idx = 1
        for pno, ch in enumerate(lc_chunks, 1):
            p_end = p_idx + len(ch) - 1
            tail = f" Remaining {len(lc_rows) - n_lc_shown} light curves are in the star folders (Section~6)." if (pno == n_lc_pages and len(lc_rows) > n_lc_shown) else ""
            cap_p = (
                f"Folded light curves (points with errors) and fitted transit models (curves) for batch {k}, "
                f"ordered by planet radius (panels {p_idx}--{p_end} of {n_lc_shown}).{tail}"
            )
            fig_blocks.append(
                "\\begin{figure}[p]\n"
                "  \\centering\n"
                f"  \\includegraphics[width=0.98\\textwidth]{{fig1_transits_{pno}.pdf}}\n"
                f"  \\caption{{{cap_p}{omission}}}\n"
                f"  \\label{{fig:transits{pno}}}\n"
                "\\end{figure}"
            )
            p_idx = p_end + 1

    tab_cap_parts = [f"Batch {k}: {table_count}." if gone else f"Planets in batch {k}."]
    if has_pm_err:
        tab_cap_parts.append("Period and radius errors are the larger of the upper and lower 1-sigma bounds.")
    if has_tmag and has_teff:
        tab_cap_parts.append("TESS magnitude and stellar effective temperature come from the star records.")
    elif has_tmag:
        tab_cap_parts.append("TESS magnitude comes from the star records.")
    elif has_teff:
        tab_cap_parts.append("Stellar effective temperature comes from the star records.")
    tab_cap_parts.append(
        "Public FPP is public TRICERATOPS alone, Gaia FPP adds Gaia published limits, "
        "and Full FPP adds all steps without the several-planets factor."
    )
    if any_tbl_factor:
        tab_cap_parts.append("Multi-planet FPP adds the factor for several planets where it applies.")
    if show_held:
        tab_cap_parts.append(plain.DECIDING)
    if not show_status and not show_nfpp and tbl_rows:
        subj = "This planet" if len(tbl_rows) == 1 else "All listed planets"
        be_v, have_v = ("is", "has") if len(tbl_rows) == 1 else ("are", "have")
        tab_cap_parts.append(f"{subj} {be_v} validated and {have_v} NFPP {percent_words(tbl_rows[0]['nfpp'])}.")
    elif not show_status and tbl_rows:
        subj = "This planet is" if len(tbl_rows) == 1 else "All listed planets are"
        tab_cap_parts.append(f"{subj} validated.")
    elif not show_nfpp and tbl_rows:
        subj = "This signal has" if len(tbl_rows) == 1 else "All listed signals have"
        tab_cap_parts.append(f"{subj} NFPP {percent_words(tbl_rows[0]['nfpp'])}.")
    tab_cap = " ".join(tab_cap_parts)

    mass_rows = ""
    if mass_notes:
        mass_rows = (plain.GIANT_TEST + "\n\n"
                     + r"\begin{table}[!ht]\small\centering\caption{Gaia mass limits for giant planets.}\begin{tabular}{lrr}\toprule" + "\n"
                     + "".join(" & ".join(map(_tex_esc, row)) + r" \\" + "\n" for row in [plain.GIANT_HEAD, *mass_notes])
                     + r"\bottomrule\end{tabular}\end{table}" + "\n\n").replace("σ", r"$\sigma$")
    tab_cols = "l" + "c" * (len(col_headers) - 1)
    tab_head = "    " + " & ".join(col_headers) + " \\\\"
    use_resize = len(col_headers) >= 8 or any_tbl_factor
    tab_open = "  \\resizebox{\\linewidth}{!}{%\n  \\begin{tabular}{" + tab_cols + "}\n" if use_resize else "  \\begin{tabular}{" + tab_cols + "}\n"
    tab_close = "  \\end{tabular}}%\n" if use_resize else "  \\end{tabular}\n"
    tex_text = (
        "% Askully PDF format v3 (askully.org).\n"
        "\\documentclass[11pt,a4paper]{article}\n"
        "\\usepackage[T1]{fontenc}\n"
        "\\usepackage[margin=2.5cm]{geometry}\n"
        "\\usepackage{graphicx}\n"
        "\\usepackage{amsmath}\n"
        "\\usepackage{booktabs}\n"
        "\\usepackage[skip=5pt]{caption}\n"
        "\\usepackage{enumitem}\n"
        "\\usepackage{fancyhdr}\n"
        "\\usepackage{needspace}\n"
        "\\usepackage{xurl}\n"
        "\\usepackage[hidelinks]{hyperref}\n"
        "\\setlength{\\parindent}{0pt}\n"
        "\\setlength{\\parskip}{3pt}\n"
        "\\setlength{\\textfloatsep}{7pt}\n"
        "\\setlength{\\floatsep}{6pt}\n"
        "\\setlength{\\intextsep}{6pt}\n"
        "\\setlist{itemsep=0.5pt,parsep=0pt,topsep=1pt}\n"
        "\\renewcommand{\\topfraction}{0.92}\n"
        "\\renewcommand{\\bottomfraction}{0.92}\n"
        "\\renewcommand{\\textfraction}{0.05}\n"
        "\\renewcommand{\\floatpagefraction}{0.85}\n"
        "\\setcounter{totalnumber}{4}\n"
        "\\makeatletter\n"
        "\\renewcommand{\\@maketitle}{\\begin{center}{\\LARGE\\@title\\par}\\vskip 0.6em{\\large\\@author\\par}\\vskip 0.3em{\\normalsize\\@date\\par}\\end{center}\\vskip 0.4em}\n"
        "\\makeatother\n\n"
        + footer_tex + "\n\n"
        f"\\title{{{_tex_esc(paper_title).replace(f'batch {k}:', f'batch~{k}:')}}}\n"
        f"\\author{{{_tex_esc(a['author'])}}}\n"
        f"\\date{{{_tex_esc(day_long)}}}\n\n"
        "\\begin{document}\n"
        "\\maketitle\n"
        "\\thispagestyle{plain}\n\n"
        "\\section{Summary}\n"
        f"\\textbf{{Context:}} {context_s}\n\n"
        f"\\textbf{{Question:}} {question_s}\n\n"
        f"\\textbf{{Finding:}} {finding_s}\n\n"
        "\\section{Data}\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in data_items) + "\n"
        "\\end{itemize}\n\n"
        "\\section{Method}\n"
        + ("I ran the steps below with Turnstone, the open validation software of this catalog.\n" if k >= plain.CATALOG_FIRST_BATCH else "")
        + "\\begin{enumerate}\n"
        + "\n".join(f"  \\item {x}" for x in method_items) + "\n"
        "\\end{enumerate}\n\n"
        "\\section{Results}\n"
        f"{results_lead}\n\n"
        "\\begin{table}[htbp]\n"
        + ("  \\centering\\scriptsize\n  \\renewcommand{\\arraystretch}{0.85}\n" if n_lc_pages >= 2 else ("  \\centering\\footnotesize\n  \\renewcommand{\\arraystretch}{0.88}\n" if len(tbl_rows) >= 18 else "  \\centering\\footnotesize\n"))
        + f"  \\caption{{{tab_cap}}}\n"
        "  \\label{tab:results}\n"
        "  \\setlength{\\tabcolsep}{3.0pt}\n"
        + tab_open +
        "    \\toprule\n"
        + tab_head + "\n"
        "    \\midrule\n"
        + "\n".join(t_rows) + "\n"
        "    \\bottomrule\n"
        + tab_close +
        "\\end{table}\n\n"
        + listing_text
        + mass_rows
        + "\n\n".join(fig_blocks) + "\n\n"
        "\\par\\needspace{8\\baselineskip}\n"
        + image_text
        + "\\section{What was checked}\n"
        "\\textbf{Checked:}\\nopagebreak\n"
        "\\begin{itemize}\\interlinepenalty\\maxdimen\n"    # a figure page can stand between two pages of text: an item stays whole
        + "\n".join(f"  \\item {x}" for x in prog_checked) + "\n"
        "\\end{itemize}\n\n"
        "\\par\\needspace{6\\baselineskip}\n"
        "\\textbf{Not established:}\\nopagebreak\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in not_est) + "\n"
        "\\end{itemize}\n\n"
        "\\par\\needspace{5\\baselineskip}\n"
        f"\\paragraph{{Use of AI.}} {_tex_esc(ai['full'])} Equations and published sources are in the bundled file \\texttt{{basis.json}} (Section~6).\n\n"
        "\\section{Reproducing it}\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in repro_items) + "\n"
        "\\end{itemize}\n\n"
        "\\section{References}\n"
        + ("{\\scriptsize\\raggedright\\hyphenpenalty=10000\\exhyphenpenalty=10000\n\\begin{enumerate}[itemsep=0pt,parsep=0pt,topsep=1pt]\n" if (remeasured and n_lc_pages >= 2) else "{\\footnotesize\n\\begin{enumerate}[itemsep=0.5pt,topsep=1pt]\n")
        + "\n".join(ref_lines) + "\n"
        "\\end{enumerate}}\n\n"
        "\\end{document}\n"
    )

    with TemporaryDirectory() as d:
        work = Path(d)
        if use_footer and logo_bytes:
            (work/"askully-logo.png").write_bytes(logo_bytes)
        if has_overview:
            shutil.copyfile(ov_path, work/"fig_overview.pdf")
        transit_grid_pdfs(folder, rows, work)
        (work/"paper.tex").write_text(tex_text)
        tect = _tectonic_bin()
        env = {"PATH": f"{Path(tect).parent}:/usr/bin:/bin", "HOME": str(Path.home()), "SOURCE_DATE_EPOCH": "1798000000"}
        done = subprocess.run([tect, "--outdir", str(work), "paper.tex"], cwd=work, capture_output=True, text=True, timeout=300, env=env)
        errs = " | ".join(x for x in done.stderr.splitlines() if "error" in x.lower())[:400]
        made = done.returncode == 0
        gate("batch paper failed to compile", [] if made else [pp.ended_why(done.returncode, errs or done.stderr)], "paper.tex")
        if made:
            shutil.copyfile(work/"paper.pdf", out_pdf)
    Path(out_tex).write_text(tex_text)
    transit_grid_pdfs(folder, rows, Path(out_tex).parent)    # the source can only be set again with its figure(s) beside it
    if has_overview and ov_path.resolve() != Path(out_tex).with_name("fig_overview.pdf").resolve():
        shutil.copyfile(ov_path, Path(out_tex).with_name("fig_overview.pdf"))

    # Gate on compiled Askully v3 PDF
    pdf_bad = plain.check_page(tex_text, "askully_pdf", about=a, withdrawn=(not good), askully_footer=use_footer, tex_text=tex_text, pdf_path=out_pdf if made else None)
    gate("batch paper gate failed", pdf_bad, "paper.tex")

    # Build askully-post.json (<= 300 words abstract, <= 200 char title; person posts it, never the program)
    if good:
        sw_abs = plain.switched_off_sentence_batch(folder, good)
        gone_abs = f" The {withdrawals}{gone_names} {'is' if len(gone) == 1 else 'are'} at the end of Table 1." if gone else ""
        unpub_parts = []
        if orb_good:
            unpub_parts.append(plain.orbits_sentence_batch(orb_good, n_good))
        if 1 <= len(unpub_other) <= 3:
            unpub_parts.append(f"The validation of {sf._join_list(unpub_other)} relies on an unpublished extension of TRICERATOPS.")
        elif len(unpub_other) > 3:
            unpub_parts.append(f"{len(unpub_other)} of these {n_good} planets rely on an unpublished extension of TRICERATOPS (see the star folders).")
        unpub_abs = (" " + " ".join(unpub_parts)) if unpub_parts else ""
        abs_span = (
            f"of {r_lo:.2f} Earth radii on an orbit of {p_lo:.2f} days"
            if n_good == 1 else
            f"of {r_lo:.2f} to {r_hi:.2f} Earth radii on orbits of {p_lo:.2f} to {p_hi:.2f} days"
        )
        if remeasured:
            abs_text = (
                f"I first published these {n_good} {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} one by one in December 2026 (DOI per planet in the batch table). "
                f"Here I measure them again with one program; nothing here is a new discovery. "
                f"All {n_good} earlier {'planet' if n_good == 1 else 'planets'} pass again ({abs_span}).{gone_abs}"
                + (f" {sel_s}" if sel_s else "") + " "
                "Each passed blind period modelling, quadratic limb-darkened transit fits, pixel-image localisation, and TRICERATOPS (a statistical validation program) with Gaia companion limits. "
                "Every planet has a false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent."
                + (f" {sw_abs}" if sw_abs else "") + unpub_abs + " "
                + (f"Automated searches checked {len(every_src)} public archives for every star{f' and {len(some_src)} more for some stars' if some_src else ''}. " if every_src else f"Earlier-work searches checked {len(some_src)} public archives across these stars (each star folder lists its sources). ")
                + f"{sf.caveat(n_good > 1)} This work has not been reviewed by referees for a journal"
                + (". I used the images listed in the paper." if images else ", and I used no high-resolution images or spectra from observers via the Exoplanet Follow-up Observing Program (ExoFOP).")
            )
        else:
            abs_text = (
                f"Public light curves from {missions_intro} show repeating dips that can come from planets or from eclipsing stars. "
                f"I test whether {n_good} {sig_phrase} {'signal' if n_good == 1 else 'signals'} around {n_stars} {'star' if n_stars == 1 else 'stars'} {'comes from a planet' if n_good == 1 else 'come from planets'} using public light curves and Gaia data alone. "
                f"I statistically validate {n_good} {'planet' if n_good == 1 else 'planets'} {abs_span}.{gone_abs}"
                + (f" {sel_s}" if sel_s else "") + " "
                "Each passed blind period modelling, quadratic limb-darkened transit fits, pixel-image localisation, and TRICERATOPS (a statistical validation program) with Gaia companion limits. "
                "Every planet has a false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent."
                + (f" {sw_abs}" if sw_abs else "") + unpub_abs + " "
                + (f"Automated searches checked {len(every_src)} public archives for every star{f' and {len(some_src)} more for some stars' if some_src else ''}. " if every_src else f"Earlier-work searches checked {len(some_src)} public archives across these stars (each star folder lists its sources). ")
                + f"{sf.caveat(n_good > 1)} This work has not been reviewed by referees for a journal"
                + (". I used the images listed in the paper." if images else ", and I used no high-resolution images or spectra from observers via the Exoplanet Follow-up Observing Program (ExoFOP).")
            )
    else:
        gone_abs_only = gone_names or " (see Table 1)"
        abs_text = (
            f"Batch {k} withdraws {len(gone)} previously validated {'signal' if len(gone) == 1 else 'signals'}{gone_abs_only}. "
            "Earlier records stay archived and marked as withdrawn so no later reader relies on them. "
            "This work has not been reviewed by referees for a journal."
        )
    abs_bad = plain.check_page(abs_text, "askully_abstract", title=paper_title[:plain.ASKULLY_TITLE])
    gate("askully-post.json abstract gate failed", abs_bad, "askully-post.json")
    basis_ref = f"{repo_url}/blob/{commit}/programs/{judge}/src/astronomy/basis.json" if repo_url else f"programs/{judge}/src/astronomy/basis.json"
    post = {
        "askully_format": "v1",
        "title": paper_title[:plain.ASKULLY_TITLE],
        "abstract": abs_text,
        "domain_tag": "physics",
        "subcategory": "astro-ph.EP",
        "generation": f"{ai['full']} Derivations and sources: {basis_ref}.",
        "checks_done": ai["askully_checks"],
        "licence": LICENCE_ASKULLY.get(a.get("licence"), "cc-by"),
    }
    if repo_url and repo_url.startswith(("http://", "https://")) and len(repo_url) <= 200:
        post["code_url"] = repo_url
    if doi_url and len(doi_url) <= 200:
        post["data_url"] = doi_url
    post["also_posted_urls"] = []
    sf.dump(out_post, post)
    return out_pdf, out_tex, out_post


# ---------------------------------------------------------------- Zenodo
def packed(folder, to, stars, commit):
    """The repository as one ZIP, without its history and with the folders of these stars only: every other star lies in the ZIP of its own batch. PART.txt says so inside. Always the same bytes for the same files."""
    stars, folder = sorted(stars), Path(folder)
    told = fi.PART_SAYS.format(commit=commit)+"".join(f"stars/{s}\n" for s in stars)
    here = {n: p.read_bytes() for n, p in fi.files(folder).items() if not n.startswith("stars/") or n.split("/")[1] in stars}
    need({n.split("/")[1] for n in here if n.startswith("stars/")} == set(stars), "a star of this batch has no folder")
    with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, data in sorted({**here, fi.PART: told.encode()}.items()):
            i = zipfile.ZipInfo(f"{folder.name}/{name}", (1980, 1, 1, 0, 0, 0))
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, (0o755 if name.split("/")[2:3] == ["tools"] or name.endswith("/autolab") else 0o644) << 16
            z.writestr(i, data)


def zenodo(folder, name, rows, everything, commit, out, askully_footer=None, replaced_stars=()):
    """The files of one version of the record, and its concise (<= 200 words) description.
    Names, keywords, counts, light and table are those of this batch alone (owner, 31 December 2026: "just the one included on that paper")."""
    a, k = json.loads((Path(folder)/fi.ABOUT).read_text()), int(name.split("-")[-1])
    ai = plain.validate_ai(a, require_checked=True)
    good = new_good = [r for r in rows if r["status"] == "validated"]
    new_gone = [r for r in rows if r["status"] != "validated"]
    given, family = (a["author"].rsplit(" ", 1)+[""])[:2]
    gone = new_gone
    day = fi.today_utc()
    tels, tel_list, has_dr4 = _missions(folder, rows)
    missions_intro = _missions_intro(tels)
    new_stars = len({r["folder"] for r in new_good})
    remeasured_z = _is_remeasured_batch(folder, new_good)
    title = batch_title(k, len(new_good), new_stars, tel_list, len(new_gone), remeasured=remeasured_z)
    n_stars = len({r["folder"] for r in good})

    # Concise Zenodo description (<= 200 words): built from sentences in order of weight so lower-weight lines
    # drop cleanly instead of crashing when combined caveats or long author notes approach the limit.
    judge = (Path(folder)/fi.JUDGE).read_text().strip()
    orb_z = plain.orbits_only_planets(folder, good) if good else []
    unpub_z = [p for p in (plain.unpublished_method_planets(folder, good) if good else []) if p not in orb_z]
    mass_w = "a mass" if len(good) == 1 else "planet masses"
    tp_z = a.get("total_passed_rules")
    if tp_z and int(tp_z) > len(new_good):
        z_sel = f"(batch {k}, out of {int(tp_z)} that passed all validation rules; others wait or follow in later batches)."
    else:
        z_sel = f"(batch {k})."
    if not good:
        p_summary = f"This batch validates no new planet. It withdraws {len(gone)} {'signal' if len(gone) == 1 else 'signals'} {z_sel}"
    elif remeasured_z:
        p_summary = (
            f"I first published these {len(new_good)} planets one by one in December 2026; here I measure them again with one program (nothing here is a new discovery). "
            f"They go around {n_stars} {'star' if n_stars == 1 else 'stars'} {z_sel} "
            f"I did not measure {mass_w}; this is statistical validation, not dynamical confirmation or refereed work."
        )
    else:
        p_summary = (
            f"Public light curves from {missions_intro} show repeating dips. "
            f"I statistically validate {len(good)} {'planet' if len(good) == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} {z_sel} "
            f"I did not measure {mass_w}; this is statistical validation, not dynamical confirmation or refereed work."
        )
    basis_url = f"{a['address']}/blob/{commit}/programs/{judge}/src/astronomy/basis.json" if a.get("address") else ""
    basis_html = f'<a href="{html.escape(basis_url)}">basis.json</a>' if basis_url else f"<code>programs/{html.escape(judge)}/src/astronomy/basis.json</code>"
    p_ai_html = f"{html.escape(ai['full'])} Derivations and sources: {basis_html}."
    change_summary = _batch_change_line(k, new_good, new_gone)
    code_label = "Turnstone" if k >= plain.CATALOG_FIRST_BATCH else "Code"
    addr_html = f' {code_label}: <a href="{html.escape(a["address"])}">{html.escape(a["address"])}</a>.' if a.get("address") else ""

    n_pass_pub_z, gaia_need_z = plain.gaia_limits_needed_planets(folder, good) if good else (0, [])
    optional = []
    if gaia_need_z:
        optional.append(("ev", plain.gaia_needed_sentence_batch(n_pass_pub_z, len(gaia_need_z), len(good), short=True)))
    if len(orb_z) == 1:
        optional.append(("ev", f"{orb_z[0]} passes below 1.5 percent only through an unpublished step checking Gaia epoch positions for unseen companion orbits."))
    elif len(orb_z) > 1:
        optional.append(("ev", f"{len(orb_z)} planets pass below 1.5 percent only through an unpublished step checking Gaia epoch positions for unseen companion orbits."))
    if len(unpub_z) == 1:
        optional.append(("ev", f"{unpub_z[0]} relies on an unpublished extension of TRICERATOPS (validation program)."))
    elif len(unpub_z) > 1:
        optional.append(("ev", f"{len(unpub_z)} planets rely on an unpublished extension of TRICERATOPS (validation program)."))
    optional.append(("ev", "Checks use the images cited in the paper." if image_rights.batch_images(folder, good)[0]
                     else "Checks use pixel images and Gaia limits, with no observer uploads."))
    optional.append(("ev", "Each star folder shows how individual checks affect the odds."))

    def _render_zenodo(kept):
        ev_s = " ".join(s for slot, s in kept if slot == "ev")
        ver_opt = " ".join(s for slot, s in kept if slot == "ver")
        ver_tail = f" {html.escape(ver_opt)}" if ver_opt else ""
        p_ver = (
            f"Version 1.0.0, updated {html.escape(day)}: {html.escape(change_summary)}, commit {html.escape(commit)}."
            f"{addr_html}{ver_tail} {html.escape(plain.ASKULLY_CREDIT)}"
        )
        paras = [f"<p>{html.escape(p_summary)}</p>"]
        if ev_s:
            paras.append(f"<p>{html.escape(ev_s)}</p>")
        paras += [f"<p>{p_ai_html}</p>", f"<p>{p_ver}</p>"]
        return "\n".join(paras)

    kept_opt = [("ev", x) for x in [sf.deciding_sentence(folder, good, spelled=True)] if x]    # never left out for its length
    for item in optional:
        cand = _render_zenodo([*kept_opt, item])
        if plain.word_count(cand, is_html=True) <= plain.ZENODO_WORDS:
            kept_opt.append(item)
    desc_html = _render_zenodo(kept_opt)
    z_bad = plain.check_page(desc_html, "zenodo", about=a)
    gate("Zenodo description gate failed", z_bad, "zenodo_upload/zenodo_metadata.json")

    z_dir = Path(out)/"zenodo_upload"
    z_dir.mkdir(parents=True)
    stem = f"validated_exoplanets_batch_{k:03d}"
    whole("the batch paper", "paper.tex", batch_paper_and_post, folder, name, rows, everything, commit, z_dir/f"{stem}_overview.pdf", Path(out)/"paper.tex", Path(out)/"askully-post.json", askully_footer=askully_footer, replaced_stars=replaced_stars)
    (z_dir/f"{stem}_planets.csv").write_text(fi.as_csv(rows))
    packed(folder, z_dir/f"{stem}_repository.zip", {Path(r["folder"]).name for r in rows}, commit)
    keywords = list(dict.fromkeys([
        "exoplanets", "statistical validation", *tels, "transits", "TRICERATOPS", *(["Gaia DR4"] if has_dr4 else ["Gaia"]),
        *(n for r in good for n in [r["planet"], *(x.strip() for x in (r.get("other_names") or "").split(";") if x.strip())]),
    ]))
    silent = False
    def _z_entry(r):
        nonlocal silent
        names, no_simbad = star_names(folder, r)
        silent = silent or no_simbad
        planet = list(dict.fromkeys([r["planet"], *(x.strip() for x in (r.get("other_names") or "").split(";") if x.strip())]))
        return f"{' = '.join(planet)} (star: {', '.join(names)})"
    z_notes_parts = []
    if good:
        z_notes_parts.append(f"Validated planets ({len(good)}) and every name of their stars that I found: " + "; ".join(_z_entry(r) for r in good) + ".")
    for r in good:
        evidence = record_evidence(folder, r)
        if evidence is not None:
            z_notes_parts.append(first_evidence.sentence(r["planet"], evidence)[2:])
    if gone:
        z_notes_parts.append(f"Withdrawn signals ({len(gone)}): " + "; ".join(_z_entry(r) for r in gone) + ".")
        if notes := withdrawal_notes(folder, gone):
            z_notes_parts.append(notes)
    if silent:
        z_notes_parts.append("SIMBAD did not answer when I gathered the names, so names that only SIMBAD lists may be missing.")
    z_notes_parts.append("Licences: results (tables, plots, pages, paper, records) under CC BY 4.0 (cc-by-4.0); bundled programs under the MIT License (mit). Gaia data credit: ESA/Gaia/DPAC.")
    z_notes = " ".join(z_notes_parts)
    hub_z = a.get("address") or ""
    prev_doi = None
    if k > 1:
        prev_name = f"batch-{k-1:03d}"
        prev_doi = next((r["doi"] for r in reversed(fi.log(folder)) if r.get("what") == "published" and r.get("star") == prev_name and r.get("doi")), None)
    meta = dict(title=title, upload_type="dataset", publication_date=day, creators=[dict(name=f"{family}, {given}" if family else given, affiliation=a["affiliation"], **({"orcid": a["orcid"]} if a.get("orcid") else {}))],
                description=desc_html, notes=z_notes, keywords=keywords, license=a["licence"].lower(), access_right="open", language="eng", version="1.0.0",
                related_identifiers=[dict(identifier=i, relation=r, resource_type=t) for i, r, t in (*CITES, *((d, "isDerivedFrom", "dataset") for d in light_dois(folder, rows)), *((d, "references", "dataset") for d in LISTS), *([(prev_doi, "continues", "dataset")] if prev_doi else []), *([(hub_z, "isSupplementedBy", "software")] if hub_z else []))])
    sf.dump(z_dir/"zenodo_metadata.json", dict(metadata=meta))
    return z_dir


SIMBAD_SILENT_RE = re.compile(r"^SIMBAD \(.+\), so names that only SIMBAD knows are missing$")    # prior.py:3517 (error/timeout only, not "does not know" or "no host entry")


def star_names(folder, r):
    """Every name of the star that its record holds, and whether SIMBAD was silent when the names were gathered."""
    who = json.loads((Path(folder)/r["folder"]/"record/identity.json").read_text())
    silent = any(c.get("state") != "OK" and bool(SIMBAD_SILENT_RE.fullmatch(c.get("why") or "")) for c in who.get("checks") or [])
    names = [str(n["name"] if isinstance(n, dict) else n).strip() for n in who.get("names") or []]
    first = [f"TIC {r['tic']}"] if r.get("tic") else []
    extra = [
        *([str(who["name"]).strip()] if who.get("name") else []),
        *([f"TIC {who['tic']}"] if who.get("tic") else []),
        *(f"KIC {x}" for x in (who.get("kic") or []) if x),
        *(f"EPIC {x}" for x in (who.get("epic") or []) if x),
        *([f"Gaia DR3 {who['gaia_dr3_source_id']}"] if who.get("gaia_dr3_source_id") else []),
        *([f"Gaia DR4 {who['gaia_dr4_source_id']}"] if who.get("gaia_dr4_source_id") else []),
    ]
    return list(dict.fromkeys(x for x in (*first, *names, *extra) if x)), silent


def light_dois(folder, rows):
    """The DOIs of the public light that the rows rest on, read from the list of files in every star's folder."""
    out = []
    for f in dict.fromkeys(r["folder"] for r in rows):
        star_out = []
        for t in sorted((Path(folder)/f).glob("*_light-curve-files.csv")):
            with open(t, newline="") as h:
                for x in csv.DictReader(h):
                    key = (x["made_by"], x["what"])
                    need(key in LIGHT, f"no DOI is known for {key[1]} by {key[0]} ({t.name}): add it to LIGHT in batch.py")
                    star_out.append(LIGHT[key])
        need(star_out, f"{f}: folder does not list the light it rests on")
        out.extend(star_out)
    need(out, "no star's folder lists the light it rests on")
    return sorted(set(out))


# ---------------------------------------------------------------- Skydex
def yaml(x, level=0):
    """The few forms that the page needs. Every text stands in quotation marks as JSON writes it, which YAML reads too."""
    pad = "  "*level
    if isinstance(x, dict):
        return "".join(f"{pad}{k}:"+(f"\n{yaml(v, level+1)}" if isinstance(v, (dict, list)) and v and not flat(v) else f" {json.dumps(v, ensure_ascii=False)}\n") for k, v in x.items())
    return "".join(f"{pad}- "+(yaml(v, level+1).lstrip() if isinstance(v, dict) else json.dumps(v, ensure_ascii=False)+"\n") for v in x)


def flat(v):
    return isinstance(v, list) and all(not isinstance(q, dict) for q in v)


def asked(folder, rows):
    """Which sources were asked for every star of the batch, which only for some, when, and which names were asked."""
    sets, days, searched_names = [], [], []
    for star in sorted({r["folder"] for r in rows}):
        p = sf.read(Path(folder)/star/"record/prior.json") or sf.read(Path(folder)/star/"record/prior_old.json")
        sets.append({s.get("group") or s["name"] for s in verdict.searched_sources(p)})
        days.append((p.get("made_utc") or p.get("search_date") or "")[:10])
        ps = p.get("star") or {}
        if isinstance(ps, dict):
            for nm in [ps.get("name"), *(ps.get("names") or [])][:4]:
                if nm and nm not in searched_names:
                    searched_names.append(nm)
        elif isinstance(ps, str) and ps not in searched_names:
            searched_names.append(ps)
    all_ = set.intersection(*sets) if sets else set()
    return sorted(all_), sorted(set().union(*sets)-all_), (min(days), max(days)) if days else ("", ""), searched_names[:16]


def _credit_lines(rows, tel_list, n_tels, *, folder=None):
    """Build crisp, plain credit bullets naming who first listed each candidate (or a compact count + catalog.csv pointer when > 4 discoverers)."""
    out = [f"Public data come from the {tel_list} {'missions' if n_tels > 1 else 'mission'} and Gaia."]
    if any(r.get("first_listing_state") for r in rows):
        if folder:
            rows = [dict(r, first_evidence=record_evidence(folder, r)) for r in rows]
        return "\n".join([*out, *first_evidence.skydex(rows)])
    groups = {}
    unlisted = []
    for r in rows:
        who = plain.clean_listed_by(record_credit(folder, r)["who"] if folder else r.get("first_listed_by"))
        if who:
            groups.setdefault(who, []).append(r["planet"])
        else:
            need(folder is not None, "cannot verify NOBODY without a record")
            if folder is not None:
                ok_nb, why_nb = _has_verified_nobody(folder, r)
                need(ok_nb, f"{r['planet']}: Skydex Credit cannot mark planet unlisted without NOBODY proof ({why_nb})")
            unlisted.append(r["planet"])
    if len(groups) > 4 or len(rows) > 8:
        n_listed = sum(len(pls) for pls in groups.values())
        if len(groups) == 1 and not unlisted:
            out.append(f"{first_evidence.first_claim(f'all {len(rows)} planets', next(iter(groups)), were=True)}; each is named in `catalog.csv`.")
        elif n_listed == len(rows) and not unlisted:
            out.append(f"{first_evidence.first_claim(f'all {len(rows)} planets', f'{len(groups)} earlier sources', were=True)}; each is named in `catalog.csv`.")
        else:
            src_w = "earlier source" if len(groups) == 1 else "earlier sources"
            out.append(f"{first_evidence.first_claim(f'{n_listed} of these {len(rows)} planets', f'{len(groups)} {src_w}', were=True)}; each is named in `catalog.csv`.")
        if unlisted:
            out.append(f"My blind search found the remaining {len(unlisted)}.")
        return "\n".join(out)
    for who, pls in groups.items():
        # Chunk planet names (<= 5 per bullet) so no bullet exceeds 25 words even on 20-planet pages
        for i in range(0, len(pls), 5):
            sub = pls[i:i+5]
            out.append(f"- {first_evidence.first_claim(', '.join(sub), who, were=len(sub) > 1)}.")
    if unlisted:
        for i in range(0, len(unlisted), 5):
            sub = unlisted[i:i+5]
            out.append(f"- {', '.join(sub)}: found by my blind search (not in any public candidate list I searched).")
    return "\n".join(out)


def claim_type(*, remeasured):
    return "measurement" if remeasured else "confirmation"


def _write_skydex_page(folder, k, good, commit, out_sk, *, slug, part_idx=None, n_parts=1, doi=None):
    """Write one Skydex finding page (<= 24 planets, ALL planets in the table, Askully headings & order)."""
    a = json.loads((Path(folder)/fi.ABOUT).read_text())
    ai = plain.validate_ai(a, require_checked=True)
    hub, day = own.settings().get("github") or (re.match(r"https://github\.com/([\w-]+)/", (a.get("address") or "")+"/") or ["", ""])[1], fi.today_utc()    # without the account on the page we could not correct our own page later
    lead = min(good, key=lambda r: (r["fpp"] if r["fpp"] is not None else 1, r["planet"]))
    images, _ = image_rights.batch_images(folder, good)
    image_note = ("I used the images cited in the star folders." if images else
                  "I used no high-resolution images or spectra from observers (Exoplanet Follow-up Observing Program, ExoFOP).")
    light = sf.folded_light(Path(folder)/lead["folder"], lead["planet"][-2:])    # the same bytes as beside the picture in the star folder
    need(light, f"no folded light for {lead['planet']}")
    fold, model = plain.skydex_points(light)
    need(len(fold) >= 20, f"plot for {lead['planet']} has only {len(fold)} points (at least 20 needed)")
    chart = f"findings/code/{slug}/{plain.SKYDEX_LIGHT}"
    # Put EVERY planet of this page first in identifiers so all <= 24 planets are searchable on Skydex's front page
    in_order = [lead, *(r for r in good if r is not lead)]
    ids = [
        *(r["planet"] for r in in_order),
        *(f"TIC {r['tic']}" for r in in_order if r.get("tic")),
        *(x.strip() for r in in_order for x in (r.get("other_names") or "").split(";") if x.strip()),
        *(n for r in in_order for n in star_names(folder, r)[0]),
    ]
    ids = list(dict.fromkeys(ids))    # after the planets: every name of their stars, for the search inside Skydex and for agents
    every, some, days, searched_names = asked(folder, good)
    exams_sk = [
        s["exam"]
        for r in good
        for s in (sf.read(Path(folder)/r["folder"]/f"{Path(r['folder']).name}.json").get("signals") or [])
        if s["number"] == r["planet"][-2:] and (s.get("exam") or {}).get("name")
    ]
    size = lambda r: r["radius_earth"]
    tels, tel_list, has_dr4 = _missions(folder, good)
    missions_intro = _missions_intro(tels)
    where = f"https://doi.org/{doi}" if doi else None
    remeasured_sk = _is_remeasured_batch(folder, good)
    part_tag = f" (part {part_idx} of {n_parts})" if n_parts > 1 else ""
    if remeasured_sk:
        short_ = f"Batch {k}: {len(good)} earlier {'planet' if len(good) == 1 else 'planets'} measured again from public {tel_list} light{part_tag}"[:SHORT]
    else:
        short_ = f"{len(good)} statistically validated {'exoplanet' if len(good) == 1 else 'exoplanets'} from public {tel_list} light curves{part_tag}"[:SHORT]
    n_stars = len({r["folder"] for r in good})
    p_lo, p_hi = min(r["period_days"] for r in good), max(r["period_days"] for r in good)
    r_lo, r_hi = min(map(size, good)), max(map(size, good))
    span_words = f"a planet of {r_lo:.2f} Earth radii on a {p_lo:.2f}-day orbit" if len(good) == 1 else f"planets of {r_lo:.2f} to {r_hi:.2f} Earth radii on orbits of {p_lo:.2f} to {p_hi:.2f} days"
    all_listed = all(r.get("first_listed_by") for r in good)
    sig_phrase = "listed transit" if all_listed else "transit"
    disc = f"{a['author']} (@{hub})" if hub else a["author"]
    if remeasured_sk:
        page_name = f"Batch {k}: {len(good)} earlier {'planet' if len(good) == 1 else 'planets'} measured again{part_tag}" if len(good) > 1 else lead["planet"]
        claim_sk = f"I first published these {len(good)} {'planet' if len(good) == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} one by one in December 2026 (DOIs in catalog.csv); here I measure them again with one program as {span_words} (FPP below 1.5 percent, NFPP below 0.1 percent); nothing here is a new discovery."
    else:
        page_name = f"{len(good)} validated planets from public light{part_tag}" if len(good) > 1 else lead["planet"]
        claim_sk = f"I statistically validate {len(good)} {sig_phrase} {'signal' if len(good) == 1 else 'signals'} around {n_stars} {'star' if n_stars == 1 else 'stars'} as {span_words}; each has a false-positive probability below 1.5 percent and a nearby false-positive probability below 0.1 percent."
    head = dict(id=slug, name=page_name, **({"batch_count": len(good)} if len(good) > 1 else {}), short_description=short_,
                claim=claim_sk,
                claim_type=claim_type(remeasured=remeasured_sk), kind="exoplanet", uat=["Exoplanets", "Transit photometry"], moving=False, discoverer=disc, discovered_date=day, viewer="data-plot",
                images=dict(cutout=None, fov_arcsec=120, survey="dss2" if lead["dec_deg"] < -28 else "auto", blink_surveys=["dss2", "unwise"] if lead["dec_deg"] < -28 else ["dss2", "ps1", "unwise"]), coords=dict(ra_deg=lead["ra_deg"], dec_deg=lead["dec_deg"]), identifiers=ids,
                summary_rows=[dict(label="planets", value=str(len(good))), dict(label="shown here", value=lead["planet"]), dict(label="its period", value=f"{lead['period_days']:.5f} d"), dict(label="its radius", value=f"{lead['radius_earth']:.2f} Earth radii"), dict(label="its chance of another cause", value=percent(lead["fpp"]))],
                viewer_data=dict(plot=dict(made_from=dict(file=chart, **plain.SKYDEX_COLUMNS), mode="phase", x_label="hours from the middle of the transit", y_label="change of the light (ppm)", y_ref=0, series=[dict(label=f"{lead['planet']}: means of the folded light", style="points", points=fold), dict(label="fitted transit", style="line", points=model)])),
                reproduce=dict(command=None, files=[dict(path=chart, label="The numbers in the chart"), dict(path=f"findings/code/{slug}/catalog.csv", label="All planets on this page"), dict(path=f"findings/code/{slug}/prior_sources.csv", label="All prior-work archives searched")], repo=f"{a['address']}/tree/{commit}" if a.get("address") else None, data_inputs=f"Public light curves of {tel_list} at MAST; each star folder lists file checksums"),
                credit=dict(observed_by=f"{tel_list} {'missions' if len(tels) > 1 else 'mission'}; Gaia", measured_by=a["author"], found_by=first_evidence.found_by(good)), data=dict(survey=f"{', '.join(tels)} (MAST); {'Gaia DR4' if has_dr4 else 'Gaia'}", release="public", usage_rules="See the image citations in each star folder." if images else "public data; nothing that observers uploaded to ExoFOP was used"),
                known_check=dict(date=days[1], sources=every or some, result="I found no earlier validation or refutation of these signals in these sources"), reported_to=f"Zenodo, {where}" if where else "not yet")

    if remeasured_sk:
        def row_md(r):
            po_r = _signal_prior_old(folder, r)
            disp = sf.display_planet(r["planet"], po_r)
            doi_c = f"[{po_r['doi']}]({po_r['url']})" if po_r and po_r.get("doi") else "---"
            return f"| {disp} | {r['period_days']:.5f} | {r['radius_earth']:.2f} | {percent(r['fpp'])} | {percent(r['nfpp'])} | {doi_c} |"
        tbl_hdr = "| Planet | Period (days) | Radius (Earth radii) | FPP | NFPP | First DOI |\n|---|---|---|---|---|---|"
    else:
        row_md = lambda r: f"| {r['planet']} | {r['period_days']:.5f} | {r['radius_earth']:.2f} | {percent(r['fpp'])} | {percent(r['nfpp'])} |"
        tbl_hdr = "| Planet | Period (days) | Radius (Earth radii) | FPP | NFPP |\n|---|---|---|---|---|"
    if plain.decided_by_another(good):
        as_listed, head_, line_ = row_md, *tbl_hdr.split("\n")
        row_md = lambda r: f"{as_listed(r)} {' | '.join(percent(r[k]) for k in fi.HELD)} |"
        tbl_hdr = f"{plain.DECIDING}\n\n{head_} Deciding FPP | Deciding NFPP |\n{line_}---|---|"
    mass_table = plain.giant_table(folder, good)
    mass_rows = "\n\n" + "\n".join(mass_table) if mass_table else ""
    exam_s = plain.exam_skydex_sentence(exams_sk, len(good))+plain.giant_clause(exams_sk, "see RULES.md in each star folder")
    sum_fpp = sf.expected_false(folder, good)
    weighed_sk = sf.deciding_sentence(folder, good)
    change_line = f"Version 1.0.0, updated {day}: {_batch_change_line(k, good, [])}. Each batch has its own Zenodo record; full history is in the repository log."
    archive_s = f"All code, star folders, and input tables are archived at {where}." if where else "All code, star folders, and input tables are in the linked repository."
    if k >= plain.CATALOG_FIRST_BATCH:
        repo = head["reproduce"]["repo"]
        archive_s += f" [{TITLE}]({repo})." if repo else f" See the {TITLE}."
    prior_when = _date_phrase(days)
    src_phrase = (f"{len(every)} public archives for every star" + (f" and {len(some)} more for some stars" if some else "")) if every else f"{len(some)} public archives across these stars"
    judge = (Path(folder)/fi.JUDGE).read_text().strip()
    basis_sk = f"[basis.json]({a['address']}/blob/{commit}/programs/{judge}/src/astronomy/basis.json)" if a.get("address") else "`basis.json`"
    n_pass_pub_sk, gaia_need_sk = plain.gaia_limits_needed_planets(folder, good)
    gaia_sk_line = (" " + plain.gaia_needed_sentence_batch(n_pass_pub_sk, len(gaia_need_sk), len(good))) if gaia_need_sk else ""
    orb_sk = plain.orbits_only_planets(folder, good)
    unpub_sk = [p for p in plain.unpublished_method_planets(folder, good) if p not in orb_sk]
    orb_line = (" " + plain.orbits_sentence_batch(orb_sk, len(good))) if orb_sk else ""
    if 1 <= len(unpub_sk) <= 3:
        unpub_line = f" The validation of {sf._join_list(unpub_sk)} relies on an unpublished extension of TRICERATOPS."
    elif len(unpub_sk) > 3:
        unpub_line = f" {len(unpub_sk)} of these {len(good)} planets rely on an unpublished extension of TRICERATOPS (see each star folder)."
    else:
        unpub_line = ""
    em_sk_raw = [
        (r["planet"], em["score"])
        for r in good
        for em in plain.exominer_low_scores(folder/r["folder"], r["planet"][-2:], period=r.get("period_days"))
    ]
    em_line = (" " + plain.exominer_sentence_batch(em_sk_raw, len(good))) if em_sk_raw else ""
    credit_block = _credit_lines(good, tel_list, len(tels), folder=folder)
    batch_word = f"batch {k} (part {part_idx} of {n_parts})" if n_parts > 1 else "this batch"
    missions_sk = missions_intro.removeprefix("the ")

    sel_sk = plain.selection_sentence(len(good), a.get("total_passed_rules"))
    sel_sk_bit = f" {sel_sk}" if sel_sk else ""
    if remeasured_sk:
        sum_para = (
            f"I first published these {len(good)} {'exoplanet' if len(good) == 1 else 'exoplanets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} one by one in December 2026 (DOI per planet below). "
            f"Here I measure them again with one program on public light curves from {missions_intro} and Gaia data. "
            f"Nothing here is a new discovery.{sel_sk_bit} "
            f"Each has false-positive probability (FPP) below 1.5 percent and nearby false-positive probability (NFPP) below 0.1 percent. The plot shows {lead['planet']}, and `catalog.csv` lists all values."
        )
    else:
        sum_para = f"I statistically validate {len(good)} {'exoplanet' if len(good) == 1 else 'exoplanets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} using public light curves from {missions_intro}, together with Gaia data.{sel_sk_bit} Each has false-positive probability (FPP) below 1.5 percent and nearby false-positive probability (NFPP) below 0.1 percent. The plot shows {lead['planet']}, and `catalog.csv` lists all values."
    body = f"""
## Summary
{sum_para}

{tbl_hdr}
{chr(10).join(row_md(r) for r in good)}{mass_rows}

## Method
Periods were settled blind by jointly modelling periodic dips, single dips, and stellar baselines, checked by a second likelihood-ratio search. {exam_s} I fitted quadratic limb-darkened transits, localized each dip on pixel images, and ran TRICERATOPS (a statistical validation program) with Gaia limits on unseen companions. A search of {src_phrase} {prior_when} found no prior validation (`prior_sources.csv`). {search_scope("page")}

## Not established
{sf.caveat(len(good) > 1)} This work is not journal-refereed. {image_note} An unseen companion star could change a planet's radius or refute a validation. Summing individual FPP values predicts {sum_fpp:.2f} false positives here.{' '+weighed_sk if weighed_sk else ''}{gaia_sk_line}{orb_line}{unpub_line}{em_line}

## Credit
{credit_block} Gaia data: European Space Agency Gaia Data Processing and Analysis Consortium. Licence: CC BY 4.0 (results); MIT (code).

## Reproducing it
{archive_s} The linked GitHub commit holds the code, star folders, and `catalog.csv`.

## Use of AI
{ai['full']} Equations and sources: {basis_sk}.

{plain.ASKULLY_CREDIT}

{change_line}
"""

    # Skydex counts words by their blanks, so a bar with blanks around it is a word. Without them 24 rows keep to the limit.
    body = re.sub(r"(?m)^\|.*", lambda line: re.sub(r" *\| *", "|", line[0]), body)
    # If the page or its prose comes near its limit, shorten prose — NEVER the table
    if len(body.split()) > plain.SKYDEX_MAX_WORDS - 20 or plain.non_table_word_count(body) > plain.SKYDEX_WORDS[1] - 20:
        body = body.replace(" Every signal passing all checks enters " + batch_word + " without selection.", "")
        body = body.replace(" Star folders list all three odds and switched-off checks.", "")
        body = body.replace(" An unseen companion star could change a radius or refute a validation.", "")
        body = body.replace(" The linked GitHub commit holds the code, star folders, and `catalog.csv`.", "")
        body = body.replace(" Each batch has its own Zenodo record; full history is in the repository log.", "")
        body = body.replace(f"The plot shows {lead['planet']}, and `catalog.csv` lists all values.", f"The plot shows {lead['planet']}.")
        # On crowded giant pages put the blind test counts in columns, retaining every result.
        if mass_table and max(plain.non_table_word_count(body), plain.prose_word_count(body)) > plain.SKYDEX_WORDS[1]:
            body = body.replace(" " + exam_s + " ", plain.exam_skydex_sentence(exams_sk, len(good), table=True)
                                + plain.giant_clause(exams_sk, "see RULES.md in each star folder").lstrip() + " ")

        # Each of these only while the page is still too long: what stands in the star folders too, the least needed first
        for long, short in ((" by jointly modelling periodic dips, single dips, and stellar baselines, checked by", " and checked by"),
                            (" An unseen companion star could change a planet's radius or refute a validation.", ""),
                            (" "+search_scope("page"), ""), (" The planet pages distinguish detections from candidate listings.", "")):
            if len(body.split()) > plain.SKYDEX_MAX_WORDS - 2 or plain.non_table_word_count(body) > plain.SKYDEX_WORDS[1] - 2:
                body = body.replace(long, short)

    code_dir = out_sk/f"findings/code/{slug}"
    code_dir.mkdir(parents=True, exist_ok=True)
    text = "---\n"+yaml(head)+"---\n"+re.sub(r"\n{3,}", "\n\n", body)
    sk_bad = plain.check_page(text, "skydex", about=a, short_description=short_)
    gate("Skydex page gate failed", sk_bad, f"skydex/findings/{slug}.md")
    (out_sk/f"findings/{slug}.md").write_text(text)

    # Write folded_light.csv, catalog.csv and prior_sources.csv
    (code_dir/plain.SKYDEX_LIGHT).write_text(light)
    id_str = lambda r: "; ".join(dict.fromkeys([r["planet"], *(x.strip() for x in (r.get("other_names") or "").split(";") if x.strip()), *star_names(folder, r)[0]]))
    table = [dict(object_name=r["planet"], identifiers=id_str(r), **{c: r[c] for c in ("ra_deg", "dec_deg", "period_days", "period_plus", "transit_bjd_tdb", "transit_plus", "duration_hours", "depth_ppm", "radius_earth", "radius_plus", "radius_minus", "fpp", "nfpp", *fi.HELD, "fpp_public_triceratops", "first_listed_by")}, **({"first_doi": (_signal_prior_old(folder, r) or {}).get("doi") or ""} if remeasured_sk else {}), zenodo_doi=doi or "") for r in good]
    if any(r.get("first_listing_state") for r in good):
        columns = fi.columns_for(good)
        for entry, row in zip(table, good):
            entry["first_listing_state"] = row.get("first_listing_state")
            entry.update({k: row.get(k) for k in first_evidence.DETAILS if k in columns})
    csv_ = fi.as_csv(table, list(table[0]))
    need(len(csv_.encode()) <= CODE, f"the catalogue has {len(csv_.encode())/1024:.0f} KB, and Skydex takes {CODE//1024}")
    (code_dir/"catalog.csv").write_text(csv_)

    src_rows = [dict(scope="all_stars", source=s, date_from=days[0], date_to=days[1], searched_names="; ".join(searched_names)) for s in every]
    src_rows += [dict(scope="some_stars", source=s, date_from=days[0], date_to=days[1], searched_names="; ".join(searched_names)) for s in some]
    (code_dir/"prior_sources.csv").write_text(fi.as_csv(src_rows, ("scope", "source", "date_from", "date_to", "searched_names")))


def skydex_updates(folder, name, already, existing_skydex, commit, out):
    """Prepare in-place update lines (only for own pages) or follow-up notes for planets already on Skydex."""
    a = json.loads((Path(folder)/fi.ABOUT).read_text())
    day = fi.today_utc()
    repo_url = a.get("address") or ""
    by_slug = {}
    for r in already:
        ms = existing_skydex.get(r["planet"]) or []
        # Prefer standalone own page over own batch page
        own_sa = [m for m in ms if m.get("own") and not m.get("batch_count")]
        own_ba = [m for m in ms if m.get("own") and m.get("batch_count")]
        chosen = (own_sa or own_ba or ms)[0]
        by_slug.setdefault((chosen["slug"], chosen.get("discoverer") or "", bool(chosen.get("own"))), []).append(r)
    lines = [
        f"# Skydex updates for {name} ({day}, commit {commit})",
        "",
        f"These {len(already)} planets already have Skydex pages and are omitted from new finding pages to avoid duplicates.",
        "",
        "Skydex rules quoted from `report-astro-discovery.md` (line 212) and `scripts/check_pr_policy.py` (lines 7--9):",
        "> Give each finding one entry, and update that entry instead of adding a new one.",
        "> Strict authorship ownership: contributors may add new findings and edit/update their OWN existing findings (matching `@handle` in `discoverer:` / `github:` on the base branch), but may NOT modify another author's finding, assets, or code.",
        "",
    ]
    for (slug, disc, is_own), items in sorted(by_slug.items()):
        action = "Edit existing page (`## Corrections`)" if is_own else "Open follow-up under `findings/followups/` (not authored by me)"
        lines += [f"## Page `findings/{slug}.md`", f"- Discoverer: {disc}", f"- Action: {action}", ""]
        for r in items:
            po = _signal_prior_old(folder, r) or {}
            disp = sf.display_planet(r["planet"], po)
            old_p = f"{float(po['old_period_d']):.5f}" if po.get("old_period_d") is not None else "unknown"
            old_r = f"{float(po['old_radius_rearth']):.2f}" if po.get("old_radius_rearth") is not None else "unknown"
            doi_s = po.get("doi") or ""
            star_ref = f"{repo_url}/tree/{commit}/{r['folder']}" if repo_url else r["folder"]
            lines.append(
                f"- {day}: **{disp}** measured again in {name} (first published {po.get('first_published') or 'December 2026'}, {doi_s}). "
                f"Period {old_p} d then, {r['period_days']:.5f} d now; radius {old_r} Earth radii then, {r['radius_earth']:.2f} Earth radii now; "
                f"FPP {percent(r['fpp'])}, NFPP {percent(r['nfpp'])}. Record: {star_ref}"
            )
            if (r.get("radius_earth") or 0) >= verdict.RADIUS:
                lines.append(plain.giant_row(folder/r["folder"], r["planet"]))
        lines.append("")
    sk = Path(out)/"skydex"
    sk.mkdir(parents=True, exist_ok=True)
    (sk/"updates.md").write_text("\n".join(lines))
    return sk/"updates.md"


def skydex(folder, name, rows, commit, out, doi=None, existing_skydex=None):
    """Skydex page(s) of the batch: every planet in the table (at most 24 per page, star-grouped).
    When existing_skydex is provided, only planets without an existing Skydex page get a new page,
    and existing ones get prepared in-place updates in skydex/updates.md."""
    k = int(name.split("-")[-1])
    good = [r for r in rows if r["status"] == "validated"]
    need(good, "no planet of this batch is validated")
    out_sk = Path(out)/"skydex"
    if existing_skydex is not None:
        new_only = [r for r in good if not existing_skydex.get(r["planet"])]
        already = [r for r in good if existing_skydex.get(r["planet"])]
        if already:
            skydex_updates(folder, name, already, existing_skydex, commit, out)
        good = new_only
    chunks = plain.skydex_chunks(good, SKYDEX_PER_PAGE) if good else []
    for idx, chunk in enumerate(chunks, 1):
        slug = f"validated-planets-batch-{k:03d}" if len(chunks) == 1 else f"validated-planets-batch-{k:03d}-part-{idx}"
        whole("a page for Skydex", f"skydex/findings/{slug}.md", _write_skydex_page, folder, k, chunk, commit, out_sk, slug=slug, part_idx=idx, n_parts=len(chunks), doi=doi)
    return out_sk


def _batch_skydex_pages(folder, old_b, all_rows, book):
    """Return {planet_name: (slug, set_of_planets_on_that_page)} for an earlier batch, matching star-grouped -part-P splitting."""
    b_dir = Path(folder)/"batches"/old_b
    old_good = []
    if b_dir.is_dir():
        for cp in sorted(b_dir.glob("planets*.csv")):
            with cp.open(newline="") as fh:
                for crow in csv.DictReader(fh):
                    if crow.get("planet") and crow.get("status") == "validated":
                        old_good.append(crow)
    if not old_good:
        old_stars = next((set(r["stars"]) for r in book if r.get("what") == "batch" and r.get("batch") == old_b), set())
        old_good = [r for r in all_rows if Path(r["folder"]).name in old_stars]
    chunks = plain.skydex_chunks(old_good, legacy=old_b == "batch-016")
    out = {}
    for idx, ch in enumerate(chunks, 1):
        slug = f"validated-planets-{old_b}" if len(chunks) <= 1 else f"validated-planets-{old_b}-part-{idx}"
        pset = {r["planet"] for r in ch}
        for r in ch:
            out[r["planet"]] = (slug, pset)
    return out


def skydex_corrections(folder, name, gone, out):
    """Lines for ## Corrections of EVERY earlier Skydex page (including -part-P split pages)
    where each newly withdrawn signal was published as validated."""
    day = fi.today_utc()
    book = fi.log(folder)
    all_rows = fi.everything(folder)
    status_by_planet = {r["planet"]: r["status"] for r in all_rows}
    folder_by_planet = {r["planet"]: r["folder"] for r in all_rows}
    want_corr = plain.expected_skydex_corrections(folder, name, [r["planet"] for r in gone], status_by_planet, book)
    if not want_corr:
        return None
    lines = [f"# Corrections for earlier Skydex pages ({name}, {day})", ""]
    for (old_b, slug), slot in want_corr.items():
        lines += [f"## Page `findings/{slug}.md`", ""]
        if not slot["remaining"]:
            lines += ["All planets on that page are now withdrawn; set in the front matter:", "", "```yaml", "withdrawn: true", "```", ""]
        lines += ["Add under `## Corrections`:", ""]
        for pl in slot["items"]:
            st = (sf.read(Path(folder)/folder_by_planet[pl]/"record/status.json").get("signals") or {}).get(pl[-2:]) or {}
            when = st.get("at") or day
            why = fi.withdrawal_text(sf.single(st.get("why") or "withdrawn"))
            lines.append(f"- {when}: **{pl}** withdrawn ({name}). {why}")
        lines.append("")
    sk = Path(out)/"skydex"
    sk.mkdir(parents=True, exist_ok=True)
    (sk/"corrections.md").write_text("\n".join(lines))
    return sk/"corrections.md"


def with_doi(package, doi, repository=None):
    """Regenerate the Skydex page, catalog.csv, and askully-post.json data_url of a frozen package with its published Zenodo DOI, always reading from its own frozen ZIP and updating PACKAGE.txt hashes for skydex/ and askully-post.json only."""
    package = Path(package).resolve()
    doi = doi.removeprefix("https://doi.org/").strip()
    need(re.fullmatch(r"10\.\d{4,9}/[A-Za-z0-9._;()\-]+(?:/[A-Za-z0-9._;()\-]+)*", doi), f"not a DOI: {doi}")
    pkg_txt = (package/"PACKAGE.txt").read_text()
    m = re.search(r"^(batch-\d{3,}), frozen at .+, commit ([0-9a-f]{7,40}|not committed)$", pkg_txt.splitlines()[0])
    need(m, "cannot read batch name and commit from PACKAGE.txt")
    name, commit = m[1], m[2]
    sk_md = next((package/"skydex/findings").glob("*.md"), None)
    need(sk_md is not None, "this package has no Skydex finding page (withdrawal-only batch)")
    zpath = next((package/"zenodo_upload").glob("*_repository.zip"), None)
    need(zpath is not None, f"frozen repository ZIP is missing from {package}/zenodo_upload")
    with TemporaryDirectory() as d:
        unpacked_dir, staged = Path(d)/"repo", Path(d)/"staged"
        with zipfile.ZipFile(zpath) as z:
            z.extractall(unpacked_dir)
        repo = next(p for p in unpacked_dir.iterdir() if p.is_dir())
        new_stars = next((set(r["stars"]) for r in fi.log(repo) if r.get("what") == "batch" and r.get("batch") == name), None)
        need(new_stars is not None, f"{name} is not in the frozen repository archive")
        rows = batch_rows(repo, new_stars, name)
        old_csv = package/f"skydex/findings/code/validated-planets-{name}/catalog.csv"
        if (package/"skydex/updates.md").is_file():  # planets that have a page there already get a line on that page, never a second page
            with open(old_csv, newline="") as fh:
                here = {r["object_name"] for r in csv.DictReader(fh)}
            rows = [r for r in rows if r["planet"] in here]
        skydex(repo, name, rows, commit, staged, doi=doi)
        a = json.loads((repo/fi.ABOUT).read_text())
        bad = leaks.look(staged/"skydex", [a["author"], *([a["orcid"]] if a.get("orcid") else [])], lambda n: True)
        need(not bad, f"private: {bad[:3]}")
        shutil.copytree(staged/"skydex", package/"skydex", dirs_exist_ok=True)
    post_p = package/"askully-post.json"
    if post_p.is_file():
        post = json.loads(post_p.read_text())
        post["data_url"] = f"https://doi.org/{doi}"
        sf.dump(post_p, post)
    # Refresh skydex/* and askully-post.json hashes in PACKAGE.txt (zenodo_upload/* stays untouched)
    out_lines = []
    told = set(re.findall(r"(?m)^[0-9a-f]{64} +\d+  (.+)$", pkg_txt))
    for p in sorted((package/"skydex").rglob("*")):    # a package that an older program froze does not name the table of the chart yet
        if p.is_file() and (new := str(p.relative_to(package))) not in told:
            pkg_txt = re.sub(r"(?m)^(?=[0-9a-f]{64} +\d+  skydex/)", lambda _: f"{'0'*64}  {0:>12}  {new}\n", pkg_txt, count=1)
    for line in pkg_txt.splitlines():
        hm = re.fullmatch(r"([0-9a-f]{64}) +(\d+)  (.+)", line)
        if hm and (hm[3].startswith("skydex/") or hm[3] == "askully-post.json"):
            fp = package/hm[3]
            if fp.is_file():
                b = fp.read_bytes()
                out_lines.append(f"{fi.sha(b)}  {len(b):>12}  {hm[3]}")
                continue
        out_lines.append(line)
    (package/"PACKAGE.txt").write_text("\n".join(out_lines)+"\n")
    return sk_md


def pick_for_twice(name, stars, commit):
    """Draw one star of the batch deterministically by lot for an independent repeat via tools/twice."""
    some = sorted(stars)
    if not some:
        return None
    h = int(hashlib.sha256(f"{name}:{commit}".encode()).hexdigest()[:16], 16)
    return some[h % len(some)]


# ---------------------------------------------------------------- freezing
class GateErrors(ValueError):
    """Every failure of every gate, as dict(gate, file, error), even when the console shows only the first few."""
    def __init__(self, failures):
        self.failures = list(failures)
        by_gate = {}
        for x in self.failures:
            by_gate.setdefault(x["gate"], []).append(x["error"])
        super().__init__(" | ".join(f"{name}: {'; '.join(errors[:5])}" + (f" (and {len(errors)-5} more)" if len(errors) > 5 else "") for name, errors in by_gate.items()))


FAILED = None    # the failures of the package that is being frozen, None when no package is


def gate(name, bad, file=""):
    """While a package is frozen a failure is written down and the next gate runs. Nothing is frozen when one is written down. Everywhere else it stops at once."""
    failures = [dict(gate=name, file=file, error=str(x)) for x in bad]
    if failures and FAILED is None:
        raise GateErrors(failures)
    if failures:
        FAILED.extend(failures)


def whole(what, file, make, *args, **more):
    """A text that cannot be made is one failure, and the other texts are made and looked at all the same."""
    try:
        return make(*args, **more)
    except (ValueError, LookupError, TypeError, AttributeError, OSError, subprocess.SubprocessError) as exc:
        if FAILED is None:
            raise
        gate(f"{what} could not be made", [str(exc) if type(exc) is ValueError else f"{type(exc).__name__}: {exc}"], file)


def repository_bytes(folder):
    return {name: fi.sha(path.read_bytes()) for name, path in fi.files(folder).items()}


def check_package_numbers(folder, to, checks, checked_bytes):
    # A commit changes Git metadata and packaging writes outside the repository.
    # Reuse only the repository phase, and only on identical names and bytes.
    if checked_bytes == repository_bytes(folder):
        return checks.send(to)
    return plain.check_numbers(folder, to)


def freeze(folder, out, say=print, commit=True, test="", askully_footer=None, existing_skydex=None, passed=None):
    """The package, or GateErrors with what every gate says: none of them hides what the next one would have found.
    passed: the gates that passed before on the same bytes and program (parallel_checks.Passed), which need not run again."""
    global FAILED
    need(FAILED is None, "another package is being frozen")
    FAILED = []
    try:
        return _freeze(folder, out, say, commit, test, askully_footer, existing_skydex, passed)
    except Exception as exc:
        if isinstance(exc, GateErrors) or not FAILED:
            raise
        raise GateErrors([*FAILED, dict(gate="the package could not be finished", file="", error=f"{type(exc).__name__}: {exc}")]) from exc
    finally:
        FAILED = None


def _freeze(folder, out, say, commit, test, askully_footer, existing_skydex, passed):
    folder, times, start = fi.here(folder), {}, time.time()

    def took(what):
        nonlocal start
        times[what] = round(time.time()-start, 1)
        start = time.time()
    with fi.locked(folder):
        a = json.loads((folder/fi.ABOUT).read_text())
        ai = plain.validate_ai(a, require_checked=True)
        new = since_last(folder)
        need(new, "nothing is new since the last batch")
        if not (passed and passed.has("findings", passed.repository(folder))):
            wrong = fi.check(folder, say=lambda *_: None)
            gate("things are wrong", [f"{x}: {y}" for x, y in wrong])
            if passed and not wrong:
                passed.add("findings", passed.repository(folder))
        took("every number worked out again and every file looked at")
        k = 1+max([int(r["batch"].split("-")[-1]) for r in fi.log(folder) if r["what"] == "batch"] or [0])
        name = f"batch-{k:03d}"
        to = Path(out).resolve()/name
        need(not to.exists(), f"{to} is there already")
        need(folder not in to.parents, "the package may not lie inside of the repository")
        rows = batch_rows(folder, new, name)
        fl_bad = _check_batch_first_listers(folder, rows)
        gate("cannot freeze release batch (first-lister check)", fl_bad)
        t3_bad = plain.check_three_odds(folder, [r for r in rows if r["status"] == "validated"])
        gate("cannot freeze release batch (three odds)", t3_bad)
        ro_bad = refereed.check_batch_refereed_odds(folder, sorted({Path(r["folder"]).name for r in rows}))
        gate("cannot freeze release batch (refereed odds)", ro_bad)
        b = folder/"batches"/name
        prev_head = subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() if (commit and (folder/".git").exists()) else None
        # Snapshot pre-existing root files so ANY failure (before OR after commit) leaves nothing behind
        snap_files = {p.name: p.read_bytes() for p in (folder/"log.jsonl", folder/"README.md", folder/"CHANGELOG.md", folder/"CITATION.cff", folder/"LICENSE", folder/"planets.html", folder/"overview.svg", *folder.glob("planets*.csv")) if p.is_file()}
        head = prev_head
        try:
            b.mkdir(parents=True)
            csv_parts = fi.split([dict(r, batch=name) for r in rows])
            for csv_name, csv_text in csv_parts.items():
                (b/csv_name).write_text(csv_text)
            day = fi.today_utc()
            good, gone = [r for r in rows if r["status"] == "validated"], [r for r in rows if r["status"] != "validated"]
            again_ = list(dict.fromkeys([*(s for s, w in new.items() if w == "replaced"), *amended_since_last(folder)]))
            known_nea = HERE/"known_planets_nea.csv.gz"
            if known_nea.is_file():
                all_now = fi.everything(folder)
                all_good_now = [r for r in all_now if r["status"] == "validated"]
                if all_good_now:
                    overview.draw_batch_figure(folder, all_now, known_nea, out_pdf=None, out_svg=folder/"overview.svg", batch_label=f"Validated here ({len(all_good_now)} {'planet' if len(all_good_now) == 1 else 'planets'})", svg_scale=3)
                if good:
                    overview.draw_batch_figure(folder, all_now, known_nea, out_pdf=b/"overview.pdf", highlight={r["planet"] for r in good}, highlight_label=f"Batch {k} ({len(good)})")
            judge_b = (folder/fi.JUDGE).read_text().strip()
            csv_note = f"{', '.join(f'[`{c}`]({c})' for c in csv_parts)} {'lists' if len(csv_parts) == 1 else 'list'} all values."
            remeasured_b = _is_remeasured_batch(folder, good)
            b_title = (
                f"# WITHDRAWN (Batch {k}, {day}): {_withdrawn_count(len(gone))}"
                if not good else
                (f"# Batch {k}, {day}: {len(good)} Earlier {'Planet' if len(good) == 1 else 'Planets'} Measured Again"
                 if remeasured_b else
                 f"# Batch {k}, {day}: {len(good)} statistically validated {'planet' if len(good) == 1 else 'planets'}")
            )
            b_lead = (
                f"I first published these {len(good)} {'planet' if len(good) == 1 else 'planets'} one by one in December 2026 (DOI per planet in the table below). Here I measure them again with one program; nothing here is a new discovery. By {a['author']}. {sf.caveat(len(good) > 1)} This work has not been reviewed by referees for a journal."
                if remeasured_b else
                f"By {a['author']}. {sf.caveat(len(good) > 1)} This work has not been reviewed by referees for a journal."
            )
            b_tbl_lines = _remeasured_batch_table(folder, good) if remeasured_b else [x.replace("](stars/", "](../../stars/") for x in fi.planets_table(good)]
            b_md = "\n".join([
                b_title, "",
                b_lead, "",
                *([plain.selection_sentence(len(good), a.get("total_passed_rules")), ""] if good and a.get("total_passed_rules") and int(a["total_passed_rules"]) > len(good) else []),
                *([*b_tbl_lines, ""] if good else []),
                *plain.giant_table(folder, good),
                *(["## Withdrawn signals since the last batch", "", *(x.replace("](stars/", "](../../stars/") for x in fi.planets_table(gone)), ""] if gone else []),
                *([(f"Updated stars that were public already: {', '.join(f'[{s}](../../stars/{s}/README.md)' for s in again_)}." if len(again_) < 6 else
                    "I also updated pages of stars that were public already. The file [log.jsonl](../../log.jsonl) names them.") + " Each says in its last lines what changed.", ""] if again_ else []),
                csv_note, "",
                "## Use of AI", "", ai["full"], "",
                f"The equations and published sources behind the rules are in [basis.json](../../programs/{judge_b}/src/astronomy/basis.json).", "",
                plain.ASKULLY_CREDIT, "",
                f"Version 1.0.0, updated {day}: {_batch_change_line(k, good, gone, again_)}. Each batch has its own Zenodo record; full history is in [log.jsonl](../../log.jsonl).", "",
            ])
            b_bad = plain.check_page(b_md, "batch_readme", about=a, withdrawn=(not good))
            gate("batch README gate failed", b_bad, f"batches/{name}/README.md")
            (b/"README.md").write_text(b_md)
            catalogue.seal(b)
            fi.write_down(folder, "batch", batch=name, odds_format="limits", planets=len(good), stars=sorted(new), sums={s: fi.sha((folder/"stars"/s/"SHA256SUMS.txt").read_bytes()) for s in sorted(new)}, files=fi.sha((b/"SHA256SUMS.txt").read_bytes()), **({"total_passed_rules": a["total_passed_rules"]} if a.get("total_passed_rules") else {}))
            fi.tables(folder)
            front_bad = plain.check_page((folder/"README.md").read_text(), "front", about=a)
            gate("front page gate failed", front_bad, "README.md")
            ch_bad = plain.check_page((folder/"CHANGELOG.md").read_text(), "changelog", about=a)
            gate("CHANGELOG.md gate failed", ch_bad, "CHANGELOG.md")
            checked_bytes = repository_bytes(folder)
            checks = plain.number_checks(folder)
            repo_num_bad = list(whole("the number check of the repository", "", next, checks) or [])    # a copy: the second half adds to the same list
            gate("repository number verification failed before commit", repo_num_bad)
            commit_msg = (f"Batch {k}: {len(good)} Earlier {'Planet' if len(good) == 1 else 'Planets'} Measured Again" if remeasured_b else f"Batch {k}: {len(good)} statistically validated {'planet' if len(good) == 1 else 'planets'}") + (f", {len(gone)} withdrawn" if gone else "")
            head = fi.commit(folder, commit_msg) if commit else "not committed"
            took("frozen in the repository")
            to.mkdir(parents=True)
            rows = batch_rows(folder, new, name)
            whole("the page to look through", "look.html", look_page, folder, name, rows, to, test)
            took("the page to look through")
            whole("the package for Zenodo", "zenodo_upload", zenodo, folder, name, rows, fi.everything(folder), head, to, askully_footer=askully_footer, replaced_stars=again_)
            took("the package for Zenodo")
            if good:
                whole("the page for Skydex", "skydex", skydex, folder, name, rows, head, to, existing_skydex=existing_skydex)
                took("the page for Skydex")
            if gone:
                whole("the correction lines for Skydex", "skydex/corrections.md", skydex_corrections, folder, name, gone, to)
                took("the correction lines for Skydex")
            num_bad = whole("the number check of the package", "", check_package_numbers, folder, to, checks, checked_bytes) or []
            gate("number verification failed", [x for x in num_bad if x not in repo_num_bad])
            took("verified all numbers against star JSONs")
            bad = leaks.look(to, [a["author"], *([a["orcid"]] if a.get("orcid") else [])], lambda n: True)
            gate("private", [f"{x[0]}: {x[-1]}" for x in bad])
            if FAILED:    # every gate has run now, and nothing of this is kept
                raise GateErrors(FAILED)
            took("looked for anything private")
            lot_star = pick_for_twice(name, [Path(r["folder"]).name for r in good], head)
            judge = (folder/fi.JUDGE).read_text().strip()
            twice_note = f"Independent repeat by lot: programs/{judge}/tools/twice stars/{lot_star}" if lot_star else "Withdrawal-only batch: no new planet for tools/twice"
            size = {p: p.stat().st_size for p in sorted(to.rglob("*")) if p.is_file()}
            (to/"PACKAGE.txt").write_text("\n".join([f"{name}, frozen at {fi.log(folder)[-1]['at']}, commit {head}", f"{len(good)} {'planet' if len(good) == 1 else 'planets'}, {len(gone)} withdrawn, {len(new)} {'star' if len(new) == 1 else 'stars'}; the whole repository has {len(fi.files(folder))} files with {sum(p.stat().st_size for p in fi.files(folder).values())/1e6:.0f} MB", twice_note, "", *(f"{fi.sha(p.read_bytes())}  {n:>12}  {p.relative_to(to)}" for p, n in size.items()), "",
                                                     *(f"{t:8.1f} s  {w}" for w, t in times.items()), f"{sum(times.values()):8.1f} s  together", "", "Next, each step only with a yes of the person: look.html; tools/findings publish; tools/zenodo draft; a second look at the draft; tools/zenodo publish; tools/findings skydex-doi; the page to Skydex; import askully-post.json and attach the PDF on Askully yourself. skills/autolab-publish says how.", ""]))
        except Exception:
            shutil.rmtree(to, ignore_errors=True)
            shutil.rmtree(b, ignore_errors=True)
            if (folder/"batches").is_dir() and not any((folder/"batches").iterdir()):
                (folder/"batches").rmdir()
            if prev_head and head != prev_head:
                subprocess.run(["git", "-C", str(folder), "reset", "-q", prev_head], check=False)
            for p in (*list(folder.glob("planets*.csv")), folder/"planets.html", folder/"overview.svg", folder/"CHANGELOG.md"):
                if p.name not in snap_files:
                    p.unlink(missing_ok=True)
            for fn, raw in snap_files.items():
                (folder/fn).write_bytes(raw)
            raise
        say(f"{to}: {len(good)} planets in {sum(times.values()):.0f} s, slowest: {max(times, key=times.get)}. Nothing was uploaded")
        return to
