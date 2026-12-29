"""One batch: everything that is new in a repository of findings, frozen, with the package for Zenodo, the Askully v3 batch paper and post file, the one page for Skydex, and a page to look through. Nothing is uploaded.

  tools/findings batch FOLDER OUT      FOLDER: the repository. OUT/batch-NNN is made

In the repository   batches/batch-NNN/planets.csv, README.md, SHA256SUMS.txt, and a line in the log with the checksum of every star. Afterwards it is committed, and the package names that commit
OUT/batch-NNN/      look.html                        one line and one picture for each planet: look through it before anything goes out
                    paper.tex                        LaTeX source of the Askully v3 batch paper
                    askully-post.json                Askully post file for the person to review and import (never posted by the program)
                    zenodo_upload/                   the Askully v3 batch paper as PDF (Zenodo shows it), the table, the whole repository as one ZIP, zenodo_metadata.json
                    skydex/findings/SLUG.md          the page, and findings/code/SLUG/{catalog.csv,prior_sources.csv}
                    PACKAGE.txt                      SHA-256 of everything here, the commit, how long each step took, and what a person does next

Zenodo gets one record that grows: each batch is a new version of it. The DOI of the record always leads to the newest state, that of a version to this batch for ever (support.zenodo.org, What is DOI versioning). So each version holds the whole repository, and a correction reaches everybody who follows the first DOI.
"""
import csv
import datetime
import hashlib
import html
import json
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
import leaks
import own
import pipe as pp
import plain
import starfolder as sf
import urllib.request
import verdict
import volume

TITLE = "Statistically validated exoplanets from the public light of TESS, Kepler and K2"
CITES = (("10.3847/1538-3881/abc6af", "references", "publication-article"), ("10.3847/1538-3881/aea4aa", "references", "publication-article"), ("10.3847/1538-3881/aafb79", "references", "publication-article"))    # Giacalone et al. 2021 and Collier et al. 2026: the odds and their limits. Burke et al. 2019: the limit for the period
CODE = 500*1024    # bytes: the checker of Skydex takes no larger table (scripts/check_finding.py, MAX_FILE_BYTES)
NAMES = 24    # the front page of Skydex searches the first 24 identifiers only (skill skydex-publishing, section 3)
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
}
LICENCE_ASKULLY = {"CC-BY-4.0": "cc-by", "CC-BY-SA-4.0": "cc-by-sa", "CC-BY-NC-ND-4.0": "cc-by-nc-nd"}


def since_last(folder):
    """The stars that were added, replaced or withdrawn since the last batch, in the order of the log."""
    out = {}
    for r in fi.log(folder):
        if r["what"] == "batch":
            out = {}
        elif r["what"] in ("added", "replaced", "withdrawn"):
            out[r["star"]] = "withdrawn" if r["what"] == "withdrawn" else out.get(r["star"]) if out.get(r["star"]) == "added" else r["what"]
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
    return "not given" if x is None else "below 0.0001 %" if x < 1e-6 else f"{100*x:.2g} %"


def percent_words(x):
    return "not given" if x is None else "below 0.0001 percent" if x < 1e-6 else f"{100*x:.2g} percent"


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


def _batch_change_line(k, new_good, new_gone, replaced_stars=()):
    bits = []
    if new_good:
        bits.append(f"{len(new_good)} validated {'planet' if len(new_good) == 1 else 'planets'} added or updated")
    if new_gone:
        bits.append(f"{len(new_gone)} withdrawn ({', '.join(r['planet'] for r in new_gone)})" if len(new_gone) <= 2 else f"{len(new_gone)} withdrawn")
    if replaced_stars and not new_gone:
        bits.append(f"updated {', '.join(replaced_stars[:2])}")
    return f"batch {k}: " + ("; ".join(bits) if bits else "no planet changes")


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
        listed_by = str(r["first_listed_by"]) if r.get("first_listed_by") else "not in any public list I searched"
        listed_part = f"first listed by {html.escape(listed_by)}" if r.get("first_listed_by") else html.escape(listed_by)
        anchor = f"p-{idx}"
        if word or r["status"] != "validated":
            nav.append(f'<a href="#{anchor}">{html.escape(r["planet"])}</a>')
        parts.append(f'<section data-name="{html.escape(r["planet"].lower())} {html.escape(tic_part.lower())}" data-fpp="{r["fpp"] if r["fpp"] is not None else 1}" data-period="{r["period_days"] if r["period_days"] is not None else 0}" data-look="{1 if word else 0}"><h2 id="{anchor}">{html.escape(r["planet"])} <small>{tic_part}{" · "+html.escape(r["status"].upper()) if r["status"] != "validated" else ""}</small></h2><p>{number(r["period_days"], ".5f")} days · {number(r["radius_earth"], ".2f")} Earth radii · {number(r["transits"], ".0f")} transits · chance of another cause {percent(r["fpp"])}{alone_part}, of a neighbour {percent(r["nfpp"])}'
                     f'{" · "+public if public else ""} · {html.escape(r["exam"])} · {listed_part}</p>{f"<p class=look>Look at: {html.escape(word)}</p>" if word else ""}{svg}</section>')
    jump = f'<p class=jump>Jump to notes ({len(nav)}): {" · ".join(nav)}</p>' if nav else ""
    n_look = sum('class=look' in p for p in parts)
    bar = (
        '<div class=bar><input id=q placeholder="Filter by TOI or TIC..." autocomplete=off>'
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
def transit_grid_pdf(folder, rows, out_pdf):
    """Draw up to 24 folded transit light curves + fitted models into a single cropped vector PDF page."""
    shown = rows[:plain.MAX_PDF_FIG]
    cols = 1 if len(shown) == 1 else (4 if len(shown) > 8 else 2)
    nrows = (len(shown) + cols - 1) // cols
    if cols == 1:
        cell_w, cell_h, gap_x, gap_y, pad = (440, 140, 20, 14, 8)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (9, 7.2, 6.5, 21, 30, 18)
    elif cols == 2:
        cell_w, cell_h, gap_x, gap_y, pad = (235, 96, 22, 8, 6) if nrows >= 4 else (235, 110, 22, 11, 8)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (9, 7.2, 6.5, 21, 30, 18)
    else:
        cell_w, cell_h, gap_x, gap_y, pad = (165, 68, 12, 6, 5)
        f_title, f_sub, f_axis, y_sub, y_top_off, y_bot_off = (7.2, 5.2, 4.8, 15.5, 21, 13)
    wide = 2 * pad + cols * cell_w + (cols - 1) * gap_x
    high = 2 * pad + nrows * cell_h + (nrows - 1) * gap_y
    esc = lambda s: s.encode("cp1252", "replace").decode("cp1252").replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")
    text = lambda x, y, s, size=8, font="F1": f"BT /{font} {size} Tf {x:.1f} {y:.1f} Td ({esc(s)}) Tj ET"
    ops = []
    for k, r in enumerate(shown):
        col, row_i = k % cols, k // cols
        x0 = pad + col * (cell_w + gap_x)
        top = high - pad - row_i * (cell_h + gap_y)
        n, record = r["planet"][-2:], Path(folder)/r["folder"]/"record"
        st_tag = f"  {r['status'].upper()}" if r["status"] != "validated" else ""
        ops.append("0.13 0.15 0.18 rg " + text(x0, top - (8 if cols == 4 else 10), f"{r['planet']}{st_tag}", f_title, "F2"))
        ops.append("0.36 0.42 0.48 rg " + text(x0, top - y_sub, f"P = {number(r['period_days'], '.4f')} d, R = {number(r['radius_earth'], '.2f')} R_E, FPP {percent(r['fpp'])}", f_sub))
        table = lambda nm: [[float(v) for v in line.split(",")[:3]] for line in (record/nm).read_text().splitlines()[1:]] if (record/nm).is_file() else []
        fold, model = table(f"planet_{n}_fold.csv"), table(f"planet_{n}_model.csv")
        if fold:
            a, b = fold[0][0], fold[-1][0]
            low = min([q[1] - q[2] for q in fold] + [q[1] for q in model])
            up = max(q[1] + q[2] for q in fold)
            y_bot, y_top = top - cell_h + y_bot_off, top - y_top_off
            X = lambda v: x0 + (v - a) / ((b - a) or 1) * cell_w
            Y = lambda v: y_bot + (v - low) / ((up - low) or 1) * (y_top - y_bot)
            ops.append(f"0.84 0.86 0.89 RG 0.5 w {x0:.1f} {Y(0):.1f} m {x0+cell_w:.1f} {Y(0):.1f} l S")
            ops.append("0.11 0.23 0.36 RG 0.45 w " + " ".join(f"{X(q[0]):.1f} {Y(q[1]-q[2]):.1f} m {X(q[0]):.1f} {Y(q[1]+q[2]):.1f} l S" for q in fold)
                       + " 0.11 0.23 0.36 rg " + " ".join(f"{X(q[0])-0.8:.1f} {Y(q[1])-0.8:.1f} 1.6 1.6 re f" for q in fold))
            if model:
                ops.append("0.77 0.31 0.12 RG 1.0 w " + " ".join(f"{X(q[0]):.1f} {Y(q[1]):.1f} {'m' if not t else 'l'}" for t, q in enumerate(model)) + " S")
            ops.append("0.36 0.42 0.48 rg " + text(x0, top - cell_h + (4 if cols == 4 else 6), f"{a:.1f} to {b:.1f} h from mid-transit; {low:.0f} to {up:.0f} ppm", f_axis))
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


# ---------------------------------------------------------------- Askully v3 batch paper & askully-post.json
def _tectonic_bin():
    found = shutil.which("tectonic")
    if found:
        return found
    local = Path.home()/".local/bin/tectonic"
    need(local.is_file(), "tectonic is required to compile the Askully v3 batch paper")
    return str(local)


def batch_paper_and_post(folder, name, rows, everything, commit, out_pdf, out_tex, out_post, doi=None, askully_footer=None, replaced_stars=()):
    """Build the Askully v3 batch paper (LaTeX + compiled PDF, <= 5 pages) and askully-post.json."""
    folder = Path(folder)
    a = json.loads((folder/fi.ABOUT).read_text())
    ai = plain.validate_ai(a, require_checked=True)
    use_footer = plain.use_askully_footer(a) if askully_footer is None else bool(askully_footer)
    k = int(name.split("-")[-1])
    day = fi.today_utc()
    day_long = datetime.date.fromisoformat(day).strftime("%-d %B %Y")
    good = [r for r in rows if r["status"] == "validated"]
    gone = [r for r in rows if r["status"] != "validated"]
    all_good = [r for r in everything if r["status"] == "validated"]
    all_gone = [r for r in everything if r["status"] != "validated"]
    tels, tel_list, has_dr4 = _missions(folder, rows or everything)
    missions_intro = _missions_intro(tels)
    n_good, n_stars = len(good), len({r["folder"] for r in good})
    judge = (folder/fi.JUDGE).read_text().strip()
    every_src, some_src, days, _ = asked(folder, good or rows)
    n_sources = len(every_src) + len(some_src)
    has_k2 = "K2" in tels
    has_multi = any(plain.has_multi_factor(plain.three_odds(folder/r["folder"], r["planet"][-2:])) for r in good)

    # Dynamic citation registry: every added reference is guaranteed to be cited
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
    exam0 = exams[0] if exams else None
    n_exam_cov = len(exams)
    all_listed = bool(good) and all(r.get("first_listed_by") for r in good)
    sig_phrase = "listed transit" if all_listed else "transit"
    sw_sum = plain.switched_off_summary(folder, good) if good else dict(by_off={}, n_sensitivity=0, n_total=0)
    unpub_good = plain.unpublished_method_planets(folder, good) if good else []

    # Build context FIRST so citations appear in clean ascending order [1], [2], [3], ...
    c_ctx = cite(*(["Giacalone2021", "Gaia2026"] if has_dr4 else ["Giacalone2021"]))
    add_verb = "adds or updates" if replaced_stars else "adds"
    context_s = (
        f"Public light curves from {missions_intro} show repeating dips that can come from planets or from eclipsing stars. "
        f"Statistical validation estimates the chance of non-planet explanations using public light curves, pixel images, and Gaia data{c_ctx}. "
        f"Batch {k} {add_verb} {n_good} validated {'planet' if n_good == 1 else 'planets'} in an open catalogue, with no observer uploads."
        if good else
        f"Public light curves from {missions_intro} are kept in an open catalogue where withdrawn entries stay marked{c_ctx}. "
        f"Batch {k} records the withdrawal of {len(gone)} earlier {'planet' if len(gone) == 1 else 'planets'}."
    )
    q_star = "its star" if n_good == 1 else ("their star" if n_stars == 1 else "their stars")
    question_s = (
        f"{'Does' if n_good == 1 else 'Do'} {n_good} {sig_phrase} {'signal' if n_good == 1 else 'signals'} in batch {k} come from {'a planet' if n_good == 1 else 'planets'} around {q_star}, given public light curves and Gaia data alone?"
        if good else
        f"Which previously validated planets in this catalogue are withdrawn in batch {k}, and why?"
    )

    if good:
        p_lo, p_hi = min(r["period_days"] for r in good), max(r["period_days"] for r in good)
        r_lo, r_hi = min(r["radius_earth"] for r in good), max(r["radius_earth"] for r in good)
        sum_fpp = sum(r["fpp"] or 0.0 for r in good)
        paper_title = (
            f"Batch {k}: statistical validation of {n_good} {'exoplanet' if n_good == 1 else 'exoplanets'} "
            f"around {n_stars} {'star' if n_stars == 1 else 'stars'} from public {tel_list} light curves"
        )
        if gone:
            paper_title += f" (with {len(gone)} {'withdrawal' if len(gone) == 1 else 'withdrawals'})"
        if len(paper_title) > plain.ASKULLY_TITLE:
            paper_title = paper_title.replace(" light curves", " light")
        span_txt = (
            f"with a radius of {r_lo:.2f} Earth radii and an orbital period of {p_lo:.2f} days"
            if n_good == 1 else
            f"with radii of {r_lo:.2f} to {r_hi:.2f} Earth radii and orbital periods of {p_lo:.2f} to {p_hi:.2f} days"
        )
        n_pass_pub_p, gaia_need_p = plain.gaia_limits_needed_planets(folder, good)
        gaia_need_sent_p = plain.gaia_needed_sentence_batch(n_pass_pub_p, len(gaia_need_p), n_good, explain=True)
        orb_good_s = plain.orbits_only_planets(folder, good)
        orb_sent_p = plain.orbits_sentence_batch(orb_good_s, n_good) if orb_good_s else ""
        sel_p = plain.selection_sentence(n_good, a.get("total_passed_rules"))
        finding_s = (
            f"I statistically validate {n_good} {'planet' if n_good == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'}, {span_txt}. "
            f"{sel_p} "
            f"Each has a false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent{cite('Giacalone2021', 'Collier2026')}. "
            + (f"{_tex_esc(gaia_need_sent_p)} " if gaia_need_sent_p else "")
            + (f"{_tex_esc(orb_sent_p)} " if orb_sent_p else "")
            + f"{sf.caveat(n_good > 1)} This work has not been reviewed by referees for a journal."
        )
        if gone:
            if len(gone) <= 3:
                finding_s += f" {len(gone)} earlier {'planet' if len(gone) == 1 else 'planets'} ({', '.join(r['planet'] for r in gone)}) {'is' if len(gone) == 1 else 'are'} withdrawn in this batch."
            else:
                finding_s += f" {len(gone)} earlier planets are withdrawn in this batch (listed in Table~\\ref{{tab:results}})."
    else:
        paper_title = f"WITHDRAWN (Batch {k}): withdrawal of {len(gone)} previously validated {'planet' if len(gone) == 1 else 'planets'}"
        sum_fpp = 0.0
        gone_list_s = f" ({', '.join(r['planet'] for r in gone)})" if len(gone) <= 3 else " (listed in Table~\\ref{tab:results})"
        finding_s = (
            f"Batch {k} withdraws {len(gone)} previously validated {'planet' if len(gone) == 1 else 'planets'}{gone_list_s}. "
            "No new planets are added in this batch. Earlier records stay archived and marked as withdrawn."
        )

    c_giac = cite("Giacalone2021")
    c_gaia = cite("Gaia2026") if has_dr4 else ""
    c_burke = cite("Burke2019")
    c_k2 = cite("Vanderburg2014") if has_k2 else ""
    c_guerrero = cite("Guerrero2021") if has_multi else ""
    c_coll = cite("Collier2026")

    # Key evidence: strictly grounded in actual records & verdict.json switched_off
    pix_ev, oth_ev = plain.switched_off_bullets_pdf(folder, good, has_k2=has_k2)
    ev_items = [
        "Folded transit light curves and blind period fits from two independent programs (Figure~\\ref{fig:transits}).",
        _tex_esc(pix_ev),
        f"TRICERATOPS (a statistical validation program) with Gaia limits (Table~\\ref{{tab:results}}){c_giac}."
        + (f" {_tex_esc(oth_ev)}" if oth_ev else ""),
    ]

    prior_when = _date_phrase(days)
    tic_cat = "the TESS Input Catalog" if "TESS" in tels else "the Transiting Exoplanet Survey Satellite (TESS) Input Catalog"
    data_items = [
        f"Public light curves and pixel files from {tel_list} come from the Mikulski Archive for Space Telescopes (MAST), {mast_acc}. The batch uses {n_sectors} light-curve {'file' if n_sectors == 1 else 'files'} covering {total_transits} {'transit' if total_transits == 1 else 'transits'} across {len({r['folder'] for r in rows})} {'star' if len({r['folder'] for r in rows}) == 1 else 'stars'}.",
        f"Star positions, distances, brightnesses, and nearby stars come from Gaia {'Data Release 4 (DR4)' if has_dr4 else 'public catalogues'}{c_gaia} ({gaia_acc}) and {tic_cat}.",
        f"Selection: I used only public archive data and included no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP). {plain.selection_sentence(n_good, a.get('total_passed_rules'))} Prior-work searches ran {prior_when}.",
        "Licence: all input data are open public archive releases. Links are in Section~6.",
    ]

    fpp_term = "FPP and NFPP" if good else "false-positive probability (FPP) and nearby false-positive probability (NFPP)"
    method_items = [
        "Download public light curves, pixel files, and star-catalogue rows, recording addresses and checksums while excluding observer uploads.",
        f"Find each orbital period with two independent blind programs; accept only periods with a false-period chance below 1 percent{c_burke}.",
        "Fit a transit model to the light curves to measure period, depth, duration, and planet radius from the host star properties.",
        f"Check where each dip occurs on the sky using in-transit minus out-of-transit pixel images{' (or multi-aperture light curves for K2' + c_k2 + ')' if has_k2 else ''} against nearby stars.",
        f"Compute {fpp_term} with TRICERATOPS{c_giac}, accounting for unseen companions that Gaia would detect{f' and other validated signals around the same star{c_guerrero}' if has_multi else ''}.",
        f"Apply fixed validation rules with published limits{c_coll}: FPP below 1.5 percent, NFPP below 0.1 percent, radius below 8 Earth radii, and a complete search for earlier work.",
        "The SOPHIE (spectrograph at Observatoire de Haute-Provence) and ELODIE (its predecessor) archives refuse automated queries, so programs do not ask them.",
    ]

    # Table 1 rows (up to MAX_PDF_TABLE inline to guarantee <= 5 pages), showing all three unboosted odds (+ 4th multi-planet factor column only when has_multi_factor)
    max_table = plain.MAX_PDF_TABLE
    t3_tbl = [plain.three_odds(folder/r["folder"], r["planet"][-2:]) for r in rows[:max_table]]
    any_tbl_factor = any(plain.has_multi_factor(t3) for t3 in t3_tbl)
    t_rows = []
    for r, t3 in zip(rows[:max_table], t3_tbl):
        st_lbl = r["status"]
        wf_cell = f" & {_tex_esc(plain.fmt_odds_cell(t3['with_factor']) if plain.has_multi_factor(t3) else 'same')}" if any_tbl_factor else ""
        t_rows.append(
            f"    {_tex_esc(r['planet'])} & {number(r['period_days'], '.5f')} & {number(r['radius_earth'], '.2f')} & "
            f"{_tex_esc(plain.fmt_odds_cell(t3['public']))} & {_tex_esc(plain.fmt_odds_cell(t3['gaia']))} & "
            f"{_tex_esc(plain.fmt_odds_cell(t3['full']))}{wf_cell} & {_tex_esc(percent(r['nfpp']))} & {_tex_esc(st_lbl)} \\\\"
        )
    more_rows_note = f" The remaining {len(rows) - max_table} planets are in the batch table (Section~6)." if len(rows) > max_table else ""
    tbl_who = f"all {len(rows)}" if len(rows) <= max_table else f"the first {max_table} of {len(rows)}"
    fig_who = "its" if len(rows) == 1 else ("their" if len(rows) <= plain.MAX_PDF_FIG else f"the first {plain.MAX_PDF_FIG} of {len(rows)}")
    results_lead = (
        f"Table~\\ref{{tab:results}} lists {tbl_who} {'planet' if len(rows) == 1 else 'planets'} in batch {k}, "
        f"and Figure~\\ref{{fig:transits}} shows {fig_who} folded light curves.{more_rows_note}"
    )
    if good:
        results_lead += f" Across the {n_good} validated {'planet' if n_good == 1 else 'planets'}, summed FPP values predict {sum_fpp:.2f} false positives in this batch."
    if has_multi:
        helped_rows = [r for r in good if r.get("fpp_without_other_planets") is not None and r.get("fpp") is not None and r["fpp_without_other_planets"] >= 0.015 and r["fpp"] < 0.015]
        if helped_rows:
            helped_names = sf._join_list([r["planet"] for r in helped_rows[:4]]) if len(helped_rows) <= 4 else f"{', '.join(r['planet'] for r in helped_rows[:3])} and {len(helped_rows)-3} more"
            h_star_w = "its star" if len({r["folder"] for r in helped_rows}) == 1 else "their stars"
            results_lead += f" For {_tex_esc(helped_names)}, counting the other signals of {h_star_w} lowers FPP below 1.5 percent; single-signal odds are in each star folder."
    if gone:
        if len(gone) <= 2:
            w_bits = []
            for r in gone:
                st = (sf.read(folder/r["folder"]/"record/status.json").get("signals") or {}).get(r["planet"][-2:]) or {}
                w_bits.append(f"{_tex_esc(r['planet'])} ({_tex_esc(sf.single(st.get('why') or 'withdrawn').rstrip('.'))})")
            results_lead += f" Withdrawn in this batch: {'; '.join(w_bits)}."
        else:
            results_lead += f" Withdrawn in this batch: {len(gone)} planets (details are in each star folder and the batch table)."

    # Checked items (programs/AI separated from author-in-person; exact record counts only!)
    prog_checked = [
        _tex_esc(plain.exam_batch_sentence(exams, n_good)),
        f"Earlier work: automated searches checked {len(every_src)} public archives for every star{f' and {len(some_src)} more for some stars' if some_src else ''} {prior_when} and found no prior validation.",
        "Local check: the bundled program recalculated every fitted value, trial mean, rule outcome, picture, and page from saved files.",
    ]
    if sw_sum["n_sensitivity"] > 0:
        sens_who = f"all {n_good} validated planets" if sw_sum["n_sensitivity"] == n_good else f"{sw_sum['n_sensitivity']} of {n_good} validated planets"
        prog_checked.append(f"Sensitivity checks: {sens_who} were rerun with altered noise, star mass, and background stars; full tables are in each star's RULES.md.")
    orb_good = plain.orbits_only_planets(folder, good) if good else []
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
    not_est = [
        f"{sf.caveat(n_good > 1)}",
        "This work has not been reviewed by referees for a journal.",
        "I used no observer uploads from ExoFOP (such as high-resolution images or spectra); an unseen companion star could change planet radii or refute a validation.",
        *([f"The statistical threshold allows up to 1.5 percent FPP per planet ({sum_fpp:.2f} false positives expected across this batch)."] if good else []),
        *gaia_pdf_item,
        *orb_pdf_item,
        *unpub_pdf_item,
        *em_pdf_items,
    ]

    batch_doubts = _doubts.batch_paper_doubts(folder, rows)
    if batch_doubts:
        d_bits = []
        for d in batch_doubts[:6]:
            pl = d.get("planet") or ""
            w = (d.get("who") or {}).get("work") or "earlier work"
            out_s = d.get("outcome") or "noted"
            d_bits.append(f"{pl} ({w}: {out_s})")
        extra = f" and {len(batch_doubts) - 6} more" if len(batch_doubts) > 6 else ""
        prog_checked.append(
            f"Doubts raised by other works: {len(batch_doubts)} {'note' if len(batch_doubts) == 1 else 'notes'} checked against our measurements ({_tex_esc(', '.join(d_bits))}{extra}); full records stand in each star folder."
        )
    repo_url = a.get("address") or ""
    doi_url = f"https://doi.org/{doi}" if doi else ""
    change_summary = _batch_change_line(k, good, gone)
    version_line = plain.living_line(f"{k}.0.0", day, change_summary)
    repro_items = [
        *(["Repository (pinned commit): \\url{" + repo_url + "/tree/" + commit + "}."] if repo_url else [f"Pinned commit: \\path{{{commit}}}."]),
        *(["Zenodo archive: \\url{" + doi_url + "}."] if doi_url else ["Zenodo archive: version " + f"{k}.0.0" + " packaged with this PDF."]),
        "Public data portals: MAST (\\url{https://mast.stsci.edu/}) and European Space Agency (ESA) Gaia Archive (\\url{https://gea.esac.esa.int/archive/}; credit ESA/Gaia Data Processing and Analysis Consortium, DPAC).",
        f"Fixed limits and derivations: FPP $<$ 0.015, NFPP $<$ 0.001, radius $<$ 8 Earth radii, wrong-period chance $<$ 0.01. Equations and published sources are in \\path{{programs/{judge}/src/astronomy/basis.json}}.",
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
                req = urllib.request.Request(ASKULLY_LOGO_URL, headers={"User-Agent": "autolab/1.0"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    logo_bytes = resp.read()
            except OSError:
                logo_bytes = None
    ref_lines = [f"  \\item[{{[{idx}]}}] {REF_TEXT[key]}" for idx, key in enumerate(refs, 1)]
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

    fig_cap = (
        f"Folded light curves (points with errors) and fitted transit models (curves) for "
        f"{'all ' + str(len(rows)) if len(rows) <= plain.MAX_PDF_FIG else 'the first ' + str(plain.MAX_PDF_FIG) + ' of ' + str(len(rows))} "
        f"{'planet' if len(rows) == 1 else 'planets'} in batch {k}."
        + (f" Remaining {len(rows) - plain.MAX_PDF_FIG} light curves are in the star folders (Section~6)." if len(rows) > plain.MAX_PDF_FIG else "")
    )

    tab_cap = (
        f"Planets in batch {k}. Public FPP is public TRICERATOPS alone, Gaia FPP adds Gaia published limits, "
        f"and Full FPP adds all steps without the several-planets factor."
        + (" Multi-planet FPP adds the factor for several planets where it applies." if any_tbl_factor else "")
        + " Missing values say not computed."
    )
    tab_cols = "lcccccccc" if any_tbl_factor else "lccccccc"
    tab_head = (
        "    Planet & Period (d) & Radius ($R_\\oplus$) & Public FPP & Gaia FPP & Full FPP & Multi-planet FPP & NFPP & Status \\\\"
        if any_tbl_factor else
        "    Planet & Period (d) & Radius ($R_\\oplus$) & Public FPP & Gaia FPP & Full FPP & NFPP & Status \\\\"
    )
    tab_open = "  \\resizebox{\\linewidth}{!}{%\n  \\begin{tabular}{" + tab_cols + "}\n" if any_tbl_factor else "  \\begin{tabular}{" + tab_cols + "}\n"
    tab_close = "  \\end{tabular}}%\n" if any_tbl_factor else "  \\end{tabular}\n"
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
        "\\setlength{\\parskip}{4pt}\n"
        "\\setlist{itemsep=1pt,topsep=2pt}\n"
        "\\makeatletter\n"
        "\\renewcommand{\\@maketitle}{\\begin{center}{\\LARGE\\@title\\par}\\vskip 0.6em{\\large\\@author\\par}\\vskip 0.3em{\\normalsize\\@date\\par}\\end{center}\\vskip 0.4em}\n"
        "\\makeatother\n\n"
        + footer_tex + "\n\n"
        f"\\title{{{_tex_esc(paper_title)}}}\n"
        f"\\author{{{_tex_esc(a['author'])}}}\n"
        f"\\date{{{_tex_esc(day_long)}}}\n\n"
        "\\begin{document}\n"
        "\\maketitle\n"
        "\\thispagestyle{plain}\n\n"
        "\\section{Summary}\n"
        f"\\textbf{{Context:}} {context_s}\n\n"
        f"\\textbf{{Question:}} {question_s}\n\n"
        f"\\textbf{{Finding:}} {finding_s}\n\n"
        "\\textbf{Key evidence:}\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in ev_items) + "\n"
        "\\end{itemize}\n\n"
        "\\section{Data}\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in data_items) + "\n"
        "\\end{itemize}\n\n"
        "\\section{Method}\n"
        "\\begin{enumerate}\n"
        + "\n".join(f"  \\item {x}" for x in method_items) + "\n"
        "\\end{enumerate}\n\n"
        "\\section{Results}\n"
        f"{results_lead}\n\n"
        "\\begin{table}[htbp]\n"
        "  \\centering\\footnotesize\n"
        f"  \\caption{{{tab_cap}}}\n"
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
        "\\begin{figure}[htbp]\n"
        "  \\centering\n"
        + (f"  \\includegraphics[width={'0.98' if len(rows) > 8 else '0.82'}\\textwidth]{{fig1_transits.pdf}}\n")
        + f"  \\caption{{{fig_cap}}}\n"
        "  \\label{fig:transits}\n"
        "\\end{figure}\n\n"
        "\\section{What was checked}\n"
        "\\textbf{Checked by programs and AI models:}\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in prog_checked) + "\n"
        "\\end{itemize}\n\n"
        "\\par\\needspace{6\\baselineskip}\n"
        "\\textbf{Not established:}\\nopagebreak\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in not_est) + "\n"
        "\\end{itemize}\n\n"
        f"\\paragraph{{Use of AI.}} {_tex_esc(ai['full'])} Equations and published sources are in the bundled file \\texttt{{basis.json}} (Section~6).\n\n"
        "\\section{Reproducing it}\n"
        "\\begin{itemize}\n"
        + "\n".join(f"  \\item {x}" for x in repro_items) + "\n"
        "\\end{itemize}\n\n"
        f"{_tex_esc(version_line)}\n\n"
        "\\section{References}\n"
        "\\begin{enumerate}\n"
        + "\n".join(ref_lines) + "\n"
        "\\end{enumerate}\n\n"
        "\\end{document}\n"
    )

    with TemporaryDirectory() as d:
        work = Path(d)
        if use_footer and logo_bytes:
            (work/"askully-logo.png").write_bytes(logo_bytes)
        transit_grid_pdf(folder, rows, work/"fig1_transits.pdf")
        (work/"paper.tex").write_text(tex_text)
        tect = _tectonic_bin()
        env = {"PATH": f"{Path(tect).parent}:/usr/bin:/bin", "HOME": str(Path.home()), "SOURCE_DATE_EPOCH": "1798000000"}
        done = subprocess.run([tect, "--outdir", str(work), "paper.tex"], cwd=work, capture_output=True, text=True, timeout=300, env=env)
        errs = " | ".join(x for x in done.stderr.splitlines() if "error" in x.lower())[:400]
        need(done.returncode == 0, "batch paper failed to compile: " + pp.ended_why(done.returncode, errs or done.stderr))
        shutil.copyfile(work/"paper.pdf", out_pdf)
    Path(out_tex).write_text(tex_text)
    transit_grid_pdf(folder, rows, Path(out_tex).with_name("fig1_transits.pdf"))    # the source can only be set again with its figure beside it

    # Gate on compiled Askully v3 PDF
    pdf_bad = plain.check_page(tex_text, "askully_pdf", about=a, withdrawn=(not good), askully_footer=use_footer, tex_text=tex_text, pdf_path=out_pdf)
    need(not pdf_bad, f"batch paper gate failed: {'; '.join(pdf_bad[:5])}")

    # Build askully-post.json (<= 300 words abstract, <= 200 char title; person posts it, never the program)
    if good:
        sw_abs = plain.switched_off_sentence_batch(folder, good)
        if not gone:
            gone_abs = ""
        elif len(gone) <= 3:
            gone_abs = f" {len(gone)} earlier {'planet' if len(gone) == 1 else 'planets'} ({', '.join(r['planet'] for r in gone)}) {'is' if len(gone) == 1 else 'are'} withdrawn in this batch."
        else:
            gone_abs = f" {len(gone)} earlier planets are withdrawn in this batch (see the batch table)."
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
        abs_text = (
            f"Public light curves from {missions_intro} show repeating dips that can come from planets or from eclipsing stars. "
            f"I test whether {n_good} {sig_phrase} {'signal' if n_good == 1 else 'signals'} around {n_stars} {'star' if n_stars == 1 else 'stars'} {'comes from a planet' if n_good == 1 else 'come from planets'} using public light curves and Gaia data alone. "
            f"I statistically validate {n_good} {'planet' if n_good == 1 else 'planets'} {abs_span}.{gone_abs} "
            f"{plain.selection_sentence(n_good, a.get('total_passed_rules'))} "
            "Each passed blind two-program period checks, pixel images, and TRICERATOPS (a statistical validation program) with Gaia limits. "
            "Every planet has a false-positive probability (FPP) below 1.5 percent and a nearby false-positive probability (NFPP) below 0.1 percent."
            + (f" {sw_abs}" if sw_abs else "") + unpub_abs + " "
            f"Fixed programs checked {len(every_src)} public archives for every star{f' and {len(some_src)} more for some stars' if some_src else ''} and rechecked every file. "
            f"{sf.caveat(n_good > 1)} This work has not been reviewed by referees for a journal, and I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP)."
        )
    else:
        gone_abs_only = f" ({', '.join(r['planet'] for r in gone)})" if len(gone) <= 3 else " (see the batch table)"
        abs_text = (
            f"Batch {k} withdraws {len(gone)} previously validated {'planet' if len(gone) == 1 else 'planets'}{gone_abs_only}. "
            "Earlier records stay archived and marked as withdrawn so no later reader relies on them. "
            "Fixed programs rechecked the updated log and checksums. "
            "This work has not been reviewed by referees for a journal."
        )
    abs_bad = plain.check_page(abs_text, "askully_abstract", title=paper_title[:plain.ASKULLY_TITLE])
    need(not abs_bad, f"askully-post.json abstract gate failed: {'; '.join(abs_bad[:5])}")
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
def packed(folder, to):
    """The whole repository as one ZIP, without its history. Always the same bytes for the same files."""
    with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, p in sorted(fi.files(folder).items()):
            i = zipfile.ZipInfo(f"{Path(folder).name}/{name}", (1980, 1, 1, 0, 0, 0))
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, (0o755 if name.split("/")[2:3] == ["tools"] or name.endswith("/autolab") else 0o644) << 16
            z.writestr(i, p.read_bytes())


def zenodo(folder, name, rows, everything, commit, out, askully_footer=None, replaced_stars=()):
    """The files of one version of the record, and its concise (<= 200 words) description."""
    a, k = json.loads((Path(folder)/fi.ABOUT).read_text()), int(name.split("-")[-1])
    ai = plain.validate_ai(a, require_checked=True)
    good = [r for r in everything if r["status"] == "validated"]
    new_good = [r for r in rows if r["status"] == "validated"]
    new_gone = [r for r in rows if r["status"] != "validated"]
    given, family = (a["author"].rsplit(" ", 1)+[""])[:2]
    gone = [r for r in everything if r["status"] != "validated"]
    day = fi.today_utc()
    tels, tel_list, has_dr4 = _missions(folder, everything or rows)
    missions_intro = _missions_intro(tels)
    title = f"Statistically validated exoplanets from the public light of {tel_list}"
    n_stars = len({r["folder"] for r in good})

    # Concise Zenodo description (<= 200 words): built from sentences in order of weight so lower-weight lines
    # drop cleanly instead of crashing when combined caveats or long author notes approach the limit.
    judge = (Path(folder)/fi.JUDGE).read_text().strip()
    orb_z = plain.orbits_only_planets(folder, good) if good else []
    unpub_z = [p for p in (plain.unpublished_method_planets(folder, good) if good else []) if p not in orb_z]
    mass_w = "a mass" if len(good) == 1 else "planet masses"
    tp_z = a.get("total_passed_rules")
    if tp_z and int(tp_z) > len(new_good):
        z_sel = f"({len(new_good)} in batch {k}, out of {int(tp_z)} that passed the rules; others wait or follow in later batches)."
    else:
        z_sel = f"({len(new_good)} in batch {k}), including every signal that passed all checks."
    p_summary = (
        f"Public light curves from {missions_intro} show repeating dips. "
        f"I statistically validate {len(good)} {'planet' if len(good) == 1 else 'planets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} {z_sel} "
        f"I did not measure {mass_w}; this is statistical validation, not dynamical confirmation or refereed work."
    )
    basis_url = f"{a['address']}/blob/{commit}/programs/{judge}/src/astronomy/basis.json" if a.get("address") else ""
    basis_html = f'<a href="{html.escape(basis_url)}">basis.json</a>' if basis_url else f"<code>programs/{html.escape(judge)}/src/astronomy/basis.json</code>"
    p_ai_html = f"{html.escape(ai['full'])} Derivations and sources: {basis_html}."
    change_summary = _batch_change_line(k, new_good, new_gone)
    if not gone:
        gone_txt = ""
    elif len(gone) <= 2:
        gone_txt = f" Withdrawn so far: {', '.join(r['planet'] for r in gone)}."
    else:
        gone_txt = f" Withdrawn so far: {len(gone)} planets (see the table)."
    addr_html = f' Code: <a href="{html.escape(a["address"])}">{html.escape(a["address"])}</a>.' if a.get("address") else ""

    n_pass_pub_z, gaia_need_z = plain.gaia_limits_needed_planets(folder, good) if good else (0, [])
    optional = []
    if gaia_need_z:
        optional.append(("ev", plain.gaia_needed_sentence_batch(n_pass_pub_z, len(gaia_need_z), len(good), short=True)))
    if len(orb_z) == 1:
        optional.append(("ev", f"{orb_z[0]} passes below 1.5 percent only through an unpublished Gaia astrometry step (orbits.py)."))
    elif len(orb_z) > 1:
        optional.append(("ev", f"{len(orb_z)} planets pass below 1.5 percent only through an unpublished Gaia astrometry step (orbits.py)."))
    if len(unpub_z) == 1:
        optional.append(("ev", f"{unpub_z[0]} relies on an unpublished extension of TRICERATOPS (validation program)."))
    elif len(unpub_z) > 1:
        optional.append(("ev", f"{len(unpub_z)} planets rely on an unpublished extension of TRICERATOPS (validation program)."))
    optional.append(("ev", "Checks use pixel images and Gaia limits, with no observer uploads."))
    optional.append(("ver", "Earlier versions keep their DOIs."))
    optional.append(("ev", "Each star folder shows how individual checks affect the odds."))

    def _render_zenodo(kept):
        ev_s = " ".join(s for slot, s in kept if slot == "ev")
        ver_opt = " ".join(s for slot, s in kept if slot == "ver")
        ver_tail = f" {html.escape(ver_opt)}" if ver_opt else ""
        p_ver = (
            f"Version {k}.0.0, updated {html.escape(day)}: {html.escape(change_summary)}, commit {html.escape(commit)}."
            f"{html.escape(gone_txt)}{addr_html}{ver_tail} {html.escape(plain.ASKULLY_CREDIT)}"
        )
        paras = [f"<p>{html.escape(p_summary)}</p>"]
        if ev_s:
            paras.append(f"<p>{html.escape(ev_s)}</p>")
        paras += [f"<p>{p_ai_html}</p>", f"<p>{p_ver}</p>"]
        return "\n".join(paras)

    kept_opt = []
    for item in optional:
        cand = _render_zenodo([*kept_opt, item])
        if plain.word_count(cand, is_html=True) <= plain.ZENODO_WORDS:
            kept_opt.append(item)
    desc_html = _render_zenodo(kept_opt)
    z_bad = plain.check_page(desc_html, "zenodo", about=a)
    need(not z_bad, f"Zenodo description gate failed: {'; '.join(z_bad[:5])}")

    z_dir = Path(out)/"zenodo_upload"
    z_dir.mkdir(parents=True)
    stem = f"validated_exoplanets_batch_{k:03d}"
    batch_paper_and_post(folder, name, rows, everything, commit, z_dir/f"{stem}_overview.pdf", Path(out)/"paper.tex", Path(out)/"askully-post.json", askully_footer=askully_footer, replaced_stars=replaced_stars)
    (z_dir/f"{stem}_planets.csv").write_text(fi.as_csv(everything))
    packed(folder, z_dir/f"{stem}_repository.zip")
    keywords = ["exoplanets", "statistical validation", *tels, "transits", "TRICERATOPS", *(["Gaia DR4"] if has_dr4 else ["Gaia"])]
    def _z_entry(r):
        p = r["planet"]
        tic = f"TIC {r['tic']}" if r.get("tic") else ""
        return f"{p} ({tic})" if tic and p != tic else p
    z_notes_parts = []
    if good:
        z_notes_parts.append(f"Validated planets ({len(good)}): " + "; ".join(_z_entry(r) for r in good) + ".")
    if gone:
        z_notes_parts.append(f"Withdrawn ({len(gone)}): " + "; ".join(_z_entry(r) for r in gone) + ".")
    z_notes_parts.append("Licences: results (tables, plots, pages, paper, records) under CC BY 4.0 (cc-by-4.0); bundled programs under the MIT License (mit). Gaia data credit: ESA/Gaia/DPAC.")
    z_notes = " ".join(z_notes_parts)
    meta = dict(title=title, upload_type="dataset", publication_date=day, creators=[dict(name=f"{family}, {given}" if family else given, affiliation=a["affiliation"], **({"orcid": a["orcid"]} if a.get("orcid") else {}))],
                description=desc_html, notes=z_notes, keywords=keywords, license=a["licence"].lower(), access_right="open", language="eng", version=f"{k}.0.0",
                related_identifiers=[dict(identifier=i, relation=r, resource_type=t) for i, r, t in CITES])
    sf.dump(z_dir/"zenodo_metadata.json", dict(metadata=meta))
    return z_dir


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
        p = sf.read(Path(folder)/star/"record/prior.json")
        sets.append({s.get("group") or s["name"] for s in verdict.searched_sources(p)})
        days.append((p.get("made_utc") or "")[:10])
        ps = p.get("star") or {}
        for nm in [ps.get("name"), *(ps.get("names") or [])][:4]:
            if nm and nm not in searched_names:
                searched_names.append(nm)
    all_ = set.intersection(*sets) if sets else set()
    return sorted(all_), sorted(set().union(*sets)-all_), (min(days), max(days)) if days else ("", ""), searched_names[:16]


def _credit_lines(rows, tel_list, n_tels):
    """Build crisp, plain credit bullets naming who first listed each candidate (or a compact count + catalog.csv pointer when > 4 discoverers)."""
    out = [f"Public data come from the {tel_list} {'missions' if n_tels > 1 else 'mission'} and Gaia."]
    groups = {}
    unlisted = []
    for r in rows:
        who = plain.clean_listed_by(r.get("first_listed_by"))
        if who:
            groups.setdefault(who, []).append(r["planet"])
        else:
            unlisted.append(r["planet"])
    if len(groups) > 4 or len(rows) > 8:
        n_listed = sum(len(pls) for pls in groups.values())
        if len(groups) == 1 and not unlisted:
            out.append(f"All {len(rows)} planets were first listed by {next(iter(groups))}; each is named in `catalog.csv`.")
        elif n_listed == len(rows) and not unlisted:
            out.append(f"All {len(rows)} planets were first listed by {len(groups)} earlier sources; each is named in `catalog.csv`.")
        else:
            src_w = "earlier source" if len(groups) == 1 else "earlier sources"
            out.append(f"{n_listed} of these {len(rows)} planets were first listed by {len(groups)} {src_w}; each is named in `catalog.csv`.")
        if unlisted:
            out.append(f"My blind search found the remaining {len(unlisted)}.")
        return "\n".join(out)
    for who, pls in groups.items():
        # Chunk planet names (<= 5 per bullet) so no bullet exceeds 25 words even on 20-planet pages
        for i in range(0, len(pls), 5):
            sub = pls[i:i+5]
            out.append(f"- {', '.join(sub)}: first listed by {who}.")
    if unlisted:
        for i in range(0, len(unlisted), 5):
            sub = unlisted[i:i+5]
            out.append(f"- {', '.join(sub)}: found by my blind search (not in any public candidate list I searched).")
    return "\n".join(out)


def _write_skydex_page(folder, k, good, commit, out_sk, *, slug, part_idx=None, n_parts=1, doi=None):
    """Write one Skydex finding page (<= 24 planets, ALL planets in the table, Askully headings & order)."""
    a = json.loads((Path(folder)/fi.ABOUT).read_text())
    ai = plain.validate_ai(a, require_checked=True)
    hub, day = own.settings().get("github") or "", fi.today_utc()
    lead = min(good, key=lambda r: (r["fpp"] if r["fpp"] is not None else 1, r["planet"]))
    record, n = Path(folder)/lead["folder"]/"record", lead["planet"][-2:]
    fold = [[round(float(v), 5) for v in line.split(",")[:3]] for line in (record/f"planet_{n}_fold.csv").read_text().splitlines()[1:]]
    need(len(fold) >= 20, f"plot for {lead['planet']} has only {len(fold)} points (at least 20 needed)")
    model = [[round(float(v), 5) for v in line.split(",")[:2]] for line in (record/f"planet_{n}_model.csv").read_text().splitlines()[1:]]
    # Put EVERY planet of this page first in identifiers so all <= 24 planets are searchable on Skydex's front page
    ids = [lead["planet"], *(r["planet"] for r in good if r is not lead), *(f"TIC {r['tic']}" for r in [lead, *(r for r in good if r is not lead)] if r.get("tic"))]
    every, some, days, searched_names = asked(folder, good)
    exams_sk = [
        s["exam"]
        for r in good
        for s in (sf.read(Path(folder)/r["folder"]/f"{Path(r['folder']).name}.json").get("signals") or [])
        if s["number"] == r["planet"][-2:] and (s.get("exam") or {}).get("name")
    ]
    size = lambda r: r["radius_earth"]
    listed = sorted({str(r["first_listed_by"]).split(" (")[0] for r in good if r["first_listed_by"]})
    tels, tel_list, has_dr4 = _missions(folder, good)
    missions_intro = _missions_intro(tels)
    where = f"https://doi.org/{doi}" if doi else None
    part_tag = f" (part {part_idx} of {n_parts})" if n_parts > 1 else ""
    short_ = f"{len(good)} statistically validated {'exoplanet' if len(good) == 1 else 'exoplanets'} from public {tel_list} light curves{part_tag}"[:SHORT]
    n_stars = len({r["folder"] for r in good})
    p_lo, p_hi = min(r["period_days"] for r in good), max(r["period_days"] for r in good)
    r_lo, r_hi = min(map(size, good)), max(map(size, good))
    span_words = f"a planet of {r_lo:.2f} Earth radii on a {p_lo:.2f}-day orbit" if len(good) == 1 else f"planets of {r_lo:.2f} to {r_hi:.2f} Earth radii on orbits of {p_lo:.2f} to {p_hi:.2f} days"
    all_listed = all(r.get("first_listed_by") for r in good)
    sig_phrase = "listed transit" if all_listed else "transit"
    disc = f"{a['author']} (@{hub})" if hub else a["author"]
    page_name = f"{len(good)} validated planets from public light{part_tag}" if len(good) > 1 else lead["planet"]
    head = dict(id=slug, name=page_name, **({"batch_count": len(good)} if len(good) > 1 else {}), short_description=short_,
                claim=f"I statistically validate {len(good)} {sig_phrase} {'signal' if len(good) == 1 else 'signals'} around {n_stars} {'star' if n_stars == 1 else 'stars'} as {span_words}; each has a false-positive probability below 1.5 percent and a nearby false-positive probability below 0.1 percent.",
                claim_type="confirmation", kind="exoplanet", uat=["Exoplanets", "Transit photometry"], moving=False, discoverer=disc, discovered_date=day, viewer="data-plot",
                images=dict(cutout=None, fov_arcsec=120, survey="dss2" if lead["dec_deg"] < -28 else "auto", blink_surveys=["dss2", "unwise"] if lead["dec_deg"] < -28 else ["dss2", "ps1", "unwise"]), coords=dict(ra_deg=lead["ra_deg"], dec_deg=lead["dec_deg"]), identifiers=list(dict.fromkeys(ids))[:NAMES],
                summary_rows=[dict(label="planets", value=str(len(good))), dict(label="shown here", value=lead["planet"]), dict(label="its period", value=f"{lead['period_days']:.5f} d"), dict(label="its radius", value=f"{lead['radius_earth']:.2f} Earth radii"), dict(label="its chance of another cause", value=percent(lead["fpp"]))],
                viewer_data=dict(plot=dict(mode="phase", x_label="hours from the middle of the transit", y_label="change of the light (ppm)", y_ref=0, series=[dict(label=f"{lead['planet']}: means of the folded light", points=fold), dict(label="fitted transit", points=model)])),
                reproduce=dict(command=None, files=[dict(path=f"findings/code/{slug}/catalog.csv", label="All planets on this page"), dict(path=f"findings/code/{slug}/prior_sources.csv", label="All prior-work archives searched")], repo=f"{a['address']}/tree/{commit}" if a.get("address") else None, data_inputs=f"Public light curves of {tel_list} at MAST; each star folder lists file checksums"),
                credit=dict(observed_by=f"{tel_list} {'missions' if len(tels) > 1 else 'mission'}; Gaia", measured_by=a["author"], found_by="; ".join(listed)[:300] or "the lists named in the catalogue"), data=dict(survey=f"{', '.join(tels)} (MAST); {'Gaia DR4' if has_dr4 else 'Gaia'}", release="public", usage_rules="public data; nothing that observers uploaded to ExoFOP was used"),
                known_check=dict(date=days[1], sources=every, result="nobody has validated, confirmed or refuted these signals as far as these sources know"), reported_to=f"Zenodo, {where}" if where else "not yet")

    row_md = lambda r: f"| {r['planet']} | {r['period_days']:.5f} | {r['radius_earth']:.2f} | {percent(r['fpp'])} | {percent(r['nfpp'])} |"
    exam_s = plain.exam_skydex_sentence(exams_sk, len(good))
    sum_fpp = sum(r["fpp"] or 0.0 for r in good)
    change_line = plain.living_line(f"{k}.0.0", day, _batch_change_line(k, good, []))
    archive_s = f"All code, star folders, and input tables are archived at {where}." if where else "All code, star folders, and input tables are in the linked repository."
    prior_when = _date_phrase(days)
    src_phrase = f"{len(every)} public archives for every star" + (f" and {len(some)} more for some stars" if some else "")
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
    credit_block = _credit_lines(good, tel_list, len(tels))
    batch_word = f"batch {k} (part {part_idx} of {n_parts})" if n_parts > 1 else "this batch"
    missions_sk = missions_intro.removeprefix("the ")

    body = f"""
## Summary
I statistically validate {len(good)} {'exoplanet' if len(good) == 1 else 'exoplanets'} around {n_stars} {'star' if n_stars == 1 else 'stars'} using public light curves from {missions_intro}, together with Gaia data. {plain.selection_sentence(len(good), a.get('total_passed_rules'))} Each has false-positive probability (FPP) below 1.5 percent and nearby false-positive probability (NFPP) below 0.1 percent. The plot shows {lead['planet']}, and `catalog.csv` lists all values.

| Planet | Period (days) | Radius (Earth radii) | FPP | NFPP |
|---|---|---|---|---|
{chr(10).join(row_md(r) for r in good)}

## Method
Two independent programs found each period blindly. {exam_s} I fitted transits, checked pixel images to place each dip on target, and ran TRICERATOPS (a statistical validation program) with Gaia limits. A search of {src_phrase} {prior_when} found no prior validation (`prior_sources.csv`). Star folders list all three odds and switched-off checks.

## Not established
{sf.caveat(len(good) > 1)} This work is not journal-refereed. I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP). An unseen companion star could change a radius or refute a validation. Summing individual FPP values predicts {sum_fpp:.2f} false positives here.{gaia_sk_line}{orb_line}{unpub_line}{em_line}

## Credit
{credit_block} Gaia data: European Space Agency Gaia Data Processing and Analysis Consortium. Licence: CC BY 4.0 (results); MIT (code).

## Reproducing it
{archive_s} The linked GitHub commit holds the code, star folders, and `catalog.csv`.

## Use of AI
{ai['full']} Equations and sources: {basis_sk}.

{plain.ASKULLY_CREDIT}

{change_line}
"""

    # If a 24-planet table pushes total body words near Skydex's limit, shorten prose — NEVER the table
    if len(body.split()) > plain.SKYDEX_MAX_WORDS - 20:
        body = body.replace(" Every signal passing all checks enters " + batch_word + " without selection.", "")
        body = body.replace(" Star folders list all three odds and switched-off checks.", "")
        body = body.replace(" An unseen companion star could change a radius or refute a validation.", "")
        body = body.replace(" The linked GitHub commit holds the code, star folders, and `catalog.csv`.", "")

    code_dir = out_sk/f"findings/code/{slug}"
    code_dir.mkdir(parents=True, exist_ok=True)
    text = "---\n"+yaml(head)+"---\n"+re.sub(r"\n{3,}", "\n\n", body)
    sk_bad = plain.check_page(text, "skydex", about=a, short_description=short_)
    need(not sk_bad, f"Skydex page gate failed: {'; '.join(sk_bad[:5])}")
    (out_sk/f"findings/{slug}.md").write_text(text)

    # Write catalog.csv and prior_sources.csv
    id_str = lambda r: "; ".join(x for x in (r["planet"], f"TIC {r['tic']}" if r.get("tic") else "", f"Gaia DR4 {r['gaia_dr4']}" if r.get("gaia_dr4") else "") if x)
    table = [dict(object_name=r["planet"], identifiers=id_str(r), **{c: r[c] for c in ("ra_deg", "dec_deg", "period_days", "period_plus", "transit_bjd_tdb", "transit_plus", "duration_hours", "depth_ppm", "radius_earth", "radius_plus", "radius_minus", "fpp", "nfpp", "fpp_public_triceratops", "first_listed_by")}, zenodo_doi=doi or "") for r in good]
    csv_ = fi.as_csv(table, list(table[0]))
    need(len(csv_.encode()) <= CODE, f"the catalogue has {len(csv_.encode())/1024:.0f} KB, and Skydex takes {CODE//1024}")
    (code_dir/"catalog.csv").write_text(csv_)

    src_rows = [dict(scope="all_stars", source=s, date_from=days[0], date_to=days[1], searched_names="; ".join(searched_names)) for s in every]
    src_rows += [dict(scope="some_stars", source=s, date_from=days[0], date_to=days[1], searched_names="; ".join(searched_names)) for s in some]
    (code_dir/"prior_sources.csv").write_text(fi.as_csv(src_rows, ("scope", "source", "date_from", "date_to", "searched_names")))


def skydex(folder, name, rows, commit, out, doi=None):
    """Skydex page(s) of the batch: every planet in the table (at most 24 per page, star-grouped)."""
    k = int(name.split("-")[-1])
    good = [r for r in rows if r["status"] == "validated"]
    need(good, "no planet of this batch is validated")
    out_sk = Path(out)/"skydex"
    chunks = plain.skydex_chunks(good, SKYDEX_PER_PAGE)
    for idx, chunk in enumerate(chunks, 1):
        slug = f"validated-planets-batch-{k:03d}" if len(chunks) == 1 else f"validated-planets-batch-{k:03d}-part-{idx}"
        _write_skydex_page(folder, k, chunk, commit, out_sk, slug=slug, part_idx=idx, n_parts=len(chunks), doi=doi)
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
    chunks = plain.skydex_chunks(old_good, SKYDEX_PER_PAGE)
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
            why = sf.single(st.get("why") or "withdrawn")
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
        rows = [r for r in fi.everything(repo) if Path(r["folder"]).name in new_stars]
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
def freeze(folder, out, say=print, commit=True, test="", askully_footer=None):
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
        wrong = fi.check(folder, say=lambda *_: None)
        need(not wrong, f"{len(wrong)} things are wrong: {'; '.join(f'{x}: {y}' for x, y in wrong[:3])[:400]}")
        took("every number worked out again and every file looked at")
        k = 1+max([int(r["batch"].split("-")[-1]) for r in fi.log(folder) if r["what"] == "batch"] or [0])
        name = f"batch-{k:03d}"
        to = Path(out).resolve()/name
        need(not to.exists(), f"{to} is there already")
        need(folder not in to.parents, "the package may not lie inside of the repository")
        rows = [r for r in fi.everything(folder) if Path(r["folder"]).name in new]
        t3_bad = plain.check_three_odds(folder, [r for r in rows if r["status"] == "validated"])
        need(not t3_bad, f"cannot freeze release batch: {'; '.join(t3_bad[:3])}")
        b = folder/"batches"/name
        prev_head = subprocess.run(["git", "-C", str(folder), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() if (commit and (folder/".git").exists()) else None
        # Snapshot pre-existing root files so ANY failure (before OR after commit) leaves nothing behind
        snap_files = {p.name: p.read_bytes() for p in (folder/"log.jsonl", folder/"README.md", folder/"CITATION.cff", folder/"LICENSE", folder/"planets.html", *folder.glob("planets*.csv")) if p.is_file()}
        head = prev_head
        try:
            b.mkdir(parents=True)
            csv_parts = fi.split([dict(r, batch=name) for r in rows])
            for csv_name, csv_text in csv_parts.items():
                (b/csv_name).write_text(csv_text)
            day = fi.today_utc()
            good, gone = [r for r in rows if r["status"] == "validated"], [r for r in rows if r["status"] != "validated"]
            again_ = [s for s, w in new.items() if w == "replaced"]
            judge_b = (folder/fi.JUDGE).read_text().strip()
            csv_note = f"{', '.join(f'[`{c}`]({c})' for c in csv_parts)} {'lists' if len(csv_parts) == 1 else 'list'} all values."
            b_title = (
                f"# WITHDRAWN (Batch {k}, {day}): {len(gone)} withdrawn {'planet' if len(gone) == 1 else 'planets'}"
                if not good else
                f"# Batch {k}, {day}: {len(good)} statistically validated {'planet' if len(good) == 1 else 'planets'}"
            )
            b_md = "\n".join([
                b_title, "",
                f"By {a['author']}. {sf.caveat(len(good) > 1)} This work has not been reviewed by referees for a journal.", "",
                *([plain.selection_sentence(len(good), a.get("total_passed_rules")), ""] if good and a.get("total_passed_rules") and int(a["total_passed_rules"]) > len(good) else []),
                *([*(x.replace("](stars/", "](../../stars/") for x in fi.planets_table(good)), ""] if good else []),
                *(["## Withdrawn since the last batch", "", *(x.replace("](stars/", "](../../stars/") for x in fi.planets_table(gone)), ""] if gone else []),
                *([f"Updated stars that were public already: {', '.join(f'[{s}](../../stars/{s}/README.md)' for s in again_)}. Each says in its first lines what changed.", ""] if again_ else []),
                csv_note, "",
                "## Use of AI", "", ai["full"], "",
                f"The equations and published sources behind the rules are in [basis.json](../../programs/{judge_b}/src/astronomy/basis.json).", "",
                plain.ASKULLY_CREDIT, "",
                plain.living_line(f"{k}.0.0", day, _batch_change_line(k, good, gone, again_)), "",
            ])
            b_bad = plain.check_page(b_md, "batch_readme", about=a, withdrawn=(not good))
            need(not b_bad, f"batch README gate failed: {'; '.join(b_bad[:4])}")
            (b/"README.md").write_text(b_md)
            catalogue.seal(b)
            fi.write_down(folder, "batch", batch=name, planets=len(good), stars=sorted(new), sums={s: fi.sha((folder/"stars"/s/"SHA256SUMS.txt").read_bytes()) for s in sorted(new)}, files=fi.sha((b/"SHA256SUMS.txt").read_bytes()))
            fi.tables(folder)
            front_bad = plain.check_page((folder/"README.md").read_text(), "front", about=a)
            need(not front_bad, f"front page gate failed: {'; '.join(front_bad[:4])}")
            repo_num_bad = plain.check_numbers(folder)
            need(not repo_num_bad, f"repository number verification failed before commit: {'; '.join(repo_num_bad[:5])}")
            head = fi.commit(folder, f"Batch {k}: {len(good)} statistically validated {'planet' if len(good) == 1 else 'planets'}"+(f", {len(gone)} withdrawn" if gone else "")) if commit else "not committed"
            took("frozen in the repository")
            to.mkdir(parents=True)
            rows = [r for r in fi.everything(folder) if Path(r["folder"]).name in new]
            look_page(folder, name, rows, to, test)
            took("the page to look through")
            zenodo(folder, name, rows, fi.everything(folder), head, to, askully_footer=askully_footer, replaced_stars=again_)
            took("the package for Zenodo")
            if good:
                skydex(folder, name, rows, head, to)
                took("the page for Skydex")
            if gone:
                skydex_corrections(folder, name, gone, to)
                took("the correction lines for Skydex")
            num_bad = plain.check_numbers(folder, to)
            need(not num_bad, f"number verification failed: {'; '.join(num_bad[:5])}")
            took("verified all numbers against star JSONs")
            bad = leaks.look(to, [a["author"], *([a["orcid"]] if a.get("orcid") else [])], lambda n: True)
            need(not bad, f"private: {bad[:3]}")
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
                subprocess.run(["git", "-C", str(folder), "reset", "--hard", "-q", prev_head], check=False)
            for p in (*list(folder.glob("planets*.csv")), folder/"planets.html"):
                if p.name not in snap_files:
                    p.unlink(missing_ok=True)
            for fn, raw in snap_files.items():
                (folder/fn).write_bytes(raw)
            raise
        say(f"{to}: {len(good)} planets in {sum(times.values()):.0f} s, slowest: {max(times, key=times.get)}. Nothing was uploaded")
        return to
