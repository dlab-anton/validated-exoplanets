"""One record, and everything that people read is drawn from it. No model takes part.

  tools/short RECORD WORDS.json FOLDER     RECORD: the folder with the data files of a finished analysis

WORDS.json holds a few plain sentences and the names of the values (the marks of tools/draft, such as @{S3 run_a.rp .2}). From them come
  paper.pdf, paper.tex    at most five pages, in the form that Askully asks for
  README.md               the first page of the repository on GitHub, the same words
  askully-post.json       the post, for the author to read, correct and send. Nothing is sent from here
  for_the_author.md       what you can check yourself in a quarter of an hour, and where to write it down
  repository/             the record with README, CITATION.cff and checksums, ready for a repository of its own
The build stops at what makes a paper hard to read: too long, long sentences, words of the workshop, a missing word on the use of AI.
"""
import argparse
import ast
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import cited
import draft
import own
import pipe as pp
import plain
import prior
import verdict

PAGES, ABSTRACT, SENTENCE, FIGURES = plain.ASKULLY_PAGES, plain.ASKULLY_ABSTRACT, plain.SENTENCE_WORDS, 3
AUTHOR = own.author()    # of the person who uses this program, from tools/setup
CAVEAT = "This is a statistical argument: no mass was measured here, and the work has not been reviewed by scientists for a journal."
ASKULLY_LOGO = HERE/"askully-logo.png"
WORKSHOP = r"(?i)\b(?:unboosted|receipts?|hostile|audit(?:ed|s)?|gates?|canonical|immutable|forensic|decisively|cleanly|strictly|load-bearing|transparently|honest(?:ly)?|exact(?:ly)?-?source|breakthrough|revolutionary|first ever|novel|robustly)\b"
HEAD = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.5cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb,graphicx,booktabs,tabularx,microtype,enumitem,caption,fancyhdr,needspace,float}
\usepackage[numbers,sort&compress]{natbib}
\usepackage[hyphens]{url}
\usepackage[hidelinks,pdftitle={PLAINTITLE},pdfauthor={AUTHOR}]{hyperref}
\emergencystretch=4em
\setlist{itemsep=1pt,topsep=2pt,leftmargin=1.4em}\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\emergencystretch}{2em}
\captionsetup{font=small,labelfont=bf}\setlength{\bibsep}{0.5pt}\renewcommand{\bibfont}{\footnotesize}\renewcommand{\bibsection}{\section{References}}
\newcommand{\aj}{AJ}\newcommand{\apj}{ApJ}\newcommand{\apjl}{ApJL}\newcommand{\apjs}{ApJS}\newcommand{\aap}{A\&A}\newcommand{\mnras}{MNRAS}\newcommand{\pasp}{PASP}\newcommand{\nat}{Nature}\newcommand{\araa}{ARA\&A}
FOOTER_SETUP
\begin{document}
\begin{center}{\Large TITLE\par}\vspace{8pt}{\large AUTHOR}\par\vspace{3pt}DATE\end{center}
\thispagestyle{plain}
"""


def listing(rows, kind="itemize"):
    return f"\\begin{{{kind}}}\n"+"\n".join("\\item "+r for r in rows)+f"\n\\end{{{kind}}}\n"


def table(t, name="main"):
    head = " & ".join(t["head"])
    return ("\\begin{table}[H]\\centering\\small\\renewcommand{\\arraystretch}{1.15}\\caption{"+t["caption"]+"}\\label{tab:"+name+"}\n\\setlength{\\tabcolsep}{4.5pt}\\sbox0{\\begin{tabular}{l"+"c"*(len(t["head"])-1)+"}\\toprule\n"+head+"\\\\\\midrule\n"
            +"\n".join(" & ".join(r)+"\\\\" for r in t["rows"])+"\n\\bottomrule\\end{tabular}}%\n\\ifdim\\wd0>\\linewidth\\resizebox{\\linewidth}{!}{\\usebox0}\\else\\usebox0\\fi\\end{table}\n")    # a table of many planets shrinks to the page


def simple(tex):
    """The same words for a page of text: no LaTeX, errors as (+a/-b)."""
    x = re.sub(r"\\citep?t?(?:\[[^\]]*\])*\{[^}]*\}", "", tex)
    x = re.sub(r"\^\{\+([^{}]*)\}_\{-([^{}]*)\}", r" (+\1/-\2)", x)
    x = re.sub(r"\\times\s*10\^\{(-?[0-9]+)\}", r" x 10^\1", x)
    for a, b in ((r"\\pm", " ± "), (r"\\textbf\{([^{}]*)\}", r"**\1**"), (r"\\(?:url|texttt|textit|emph)\{([^{}]*)\}", r"\1"), (r"\\href\{([^{}]*)\}\{([^{}]*)\}", r"[\2](\1)"), (r"R_\{?\\oplus\}?|R_\\oplus", "Earth radii"), (r"M_\{?\\oplus\}?", "Earth masses"),
                 (r"R_\{?\\odot\}?", "solar radii"), (r"M_\{?\\odot\}?", "solar masses"), (r"\\ensuremath|\\mathrm|\\[,]|\\[;]", " "), (r"\\sigma", "σ"), (r"\^\{-1\}", "⁻¹"), (r"\\%", "%"), (r"\\&", "&"), (r"~", " "), (r"``|''", '"'), (r"--", "–"), (r"[{}$]", "")):
        x = re.sub(a, b, x)
    return re.sub(r"\s+([.,;:)])", r"\1", " ".join(x.split()))


def _reader_signals(record, status):
    rec = Path(record)
    who = json.loads((rec/"identity.json").read_text()) if (rec/"identity.json").is_file() else {}
    p_star = (json.loads((rec/"prior.json").read_text()).get("star") or {}) if (rec/"prior.json").is_file() else {}
    aliases = list(dict.fromkeys(
        str(x) for x in [
            who.get("name"),
            f"TIC {who['tic']}" if who.get("tic") else "",
            *(n["name"] for n in (who.get("names") or ()) if isinstance(n, dict) and n.get("name")),
            p_star.get("name"),
            f"TIC {p_star['tic']}" if p_star.get("tic") else "",
            *(p_star.get("names") or ()),
            rec.name,
        ] if x
    ))
    slug = prior.star_slug(who.get("name") or p_star.get("name") or rec.name)
    answers = prior.load_answers(rec, slug, aliases=aliases)
    jdoc = prior.load_judge(rec, slug, aliases=aliases)
    sig_nums = sorted({prior.signal_num(k) for a in answers for k in (a.get("signals") or {}) if prior.signal_num(k)})
    out, seen_dedup = [], set()
    for n in sig_nums:
        if status == "doubted" and jdoc is not None:
            # Print ONLY doubts that earlier_gate() actually accepted (never unverified judge claims!)
            _, _, info = prior.earlier_gate(rec, n, shelf=False, judge=jdoc)
            for acc in info.get("accepted_doubts") or ():
                src_head = str(acc.get("where") or acc.get("by_whom") or "").split()[0].lower()
                dkey = (n, src_head, prior._norm_quote(acc.get("quote") or acc.get("note") or "")[:100])
                if dkey in seen_dedup:
                    continue
                seen_dedup.add(dkey)
                it_out = dict(acc, answered_value=acc.get("our_value") or "")
                out.append((n, it_out, acc.get("by") or "reader"))
            continue
        sf = prior.signal_findings(answers, n)
        items = sf["doubts"] if status == "doubted" else sf["claimed"] if status == "claimed" else sf["refuted"] if status == "refuted" else []
        for it in items:
            src_head = str(it.get("where") or it.get("by_whom") or "").split()[0].lower()
            dkey = (n, src_head, prior._norm_quote(it.get("quote") or it.get("note") or "")[:100])
            if status == "doubted" and dkey in seen_dedup:
                continue
            seen_dedup.add(dkey)
            out.append((n, dict(it), it.get("by") or sf.get("by") or "reader"))
    return out


def earlier(record):
    """What the search for earlier work says, in three short sentences from its own record."""
    p = Path(record)/"prior.json"
    if not p.is_file():
        return None
    r = json.loads(p.read_text())
    done = verdict.searched_sources(r)
    gone = sorted(verdict.unheard(r))
    _, _, _, opt_sent = verdict.silent_optional(r)
    day = max((s.get("asked_utc") or "")[:10] for s in done) if done else ""
    found = re.split(r"(?<=\.) (?=The other|The star also|Observations)", r.get("sentences", {}).get("found", ""))[0]
    against = r.get("sentences", {}).get("against") or ""
    doubted = [
        f"Reader noted doubt on signal {n} ({sv.get('where') or '-'}): {sv.get('quote') or sv.get('note') or ''}"
        + (f" (answered by our value: {sv['answered_value']})" if sv.get("answered_value") else "") + "."
        for n, sv, _ in _reader_signals(record, "doubted")
    ]
    parts = [f"Earlier work: a program searched {len(done)} sources on {day}. {found}", *([against] if against else []), *doubted]
    if gone:
        parts.append(f"Not reached: {', '.join(gone)}.")
    if opt_sent:
        parts.append(opt_sent)
    parts.append("The full record of the search is in the repository.")
    return " ".join(parts)


NAMES = {"Gemini": "the archive of the Gemini Observatory"}    # Gemini is also the name of a model that wrote programs here
COUNT = dict(enumerate(("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")))
LEVELS = (("CONFIRMED", "a confirmed planet"), ("VALIDATED", "a validated planet"), ("FALSE POSITIVE", "a false positive"), ("CANDIDATE", "a candidate"))


def words_of(names, most=4):
    names = [*names[:most], *([f"{len(names)-most} more"] if len(names) > most else [])]
    return names[0] if len(names) == 1 else ", ".join(names[:-1])+" and "+names[-1]


def earlier_brief(record):
    """The same for five pages: how many sources, what they call the signal, what speaks against it, and who did not answer."""
    p = Path(record)/"prior.json"
    if not p.is_file():
        return None
    r = json.loads(p.read_text())
    done = verdict.searched_sources(r)
    done_ids = {s.get("id") for s in done}
    day = max(((s.get("asked_utc") or "")[:10] for s in done), default="")
    archive, by = {s.get("id"): s["archive"] for s in r["sources"]}, {}
    for h in r.get("hits", []):
        if h.get("source") in done_ids and h.get("signal") == "this" and not h.get("own_work"):
            for planet in h.get("planets") or [""]:
                by.setdefault((planet, h["what"]), {})[archive.get(h.get("source"), h.get("source_name"))] = 1
    planets = sorted({n for n, _ in by if n.isdigit()}) or sorted({n for n, _ in by})    # some lists name the star alone, or a letter
    out, same = [], {}
    for n in planets:
        said = [x for x in LEVELS if (n, x[0]) in by]
        for level, words in [x for x in said if x[0] != "CANDIDATE"] or said:    # who has settled it is told, and not who still lists it as open
            same.setdefault((level, words), []).append((n, words_of(list(by[n, level]), 3)))
    for (level, words), some in same.items():
        who = "The signal" if len(planets) == 1 and len(((json.loads(q.read_text()) if (q := Path(record)/"signals.json").is_file() else {}).get("signals") or [0])) < 2 else f"Signal {some[0][0]}" if len(some) == 1 else "Both signals" if len(some) == 2 == len(planets) else "Signals "+" and ".join([", ".join(n for n, _ in some[:-1]), some[-1][0]])
        out.append(f"{who} {'is' if len(some) == 1 else 'are'} {'listed as '+(words if len(some) == 1 else 'candidates') if level == 'CANDIDATE' else 'called '+(words if len(some) == 1 else words.split(' ', 1)[1]+'s')+' in '+some[0][1]}.")
    if not any(level in ("CONFIRMED", "VALIDATED", "FALSE POSITIVE") for _, level in by):
        out.append(f"Nobody {'else ' if r.get('own_earlier') else ''}is known to have validated, confirmed or ruled {'it' if len(planets) < 2 else 'them'} out.")
    against = [h for h in r.get("hits", []) if h.get("against") and not h.get("own_work") and re.search(r"(?i)\bEB\b|eclips|false|binar|blend|fail", str(h.get("against_words")))]
    if against:
        listed = next((h for h in against if "stands in a catalogue of eclipsing" in str(h["against_words"])), None)
        plain = next((h for h in against if h is not listed and "stands in a catalogue of eclipsing" not in str(h["against_words"])), None)
        if plain:
            said = re.sub(r"^\S+: ", "", str(plain.get("against_words") or "").split(";")[0])
            who = [x for x in plain.get("planets") or [] if str(x).isdigit()]
            out.append(f"Against a planet{' at signal '+', '.join(who) if who and len(planets) > 1 else ''} speaks {re.sub(r'[(,].*', '', plain.get('source_name') or 'one source').strip()}: ``{said[:120]}''.")
            v = (json.loads(q.read_text())["values"] if who and (q := Path(record)/f"planet_{who[0]}.json").is_file() else {})
            if re.search(r"(?i)odd", said) and all((v.get(k) or {}).get("value") is not None for k in ("depth_odd", "depth_even", "odd_even_sigma")):
                out.append(f"In our measurement the odd ones are {v['depth_odd']['value']:.0f} and the even ones {v['depth_even']['value']:.0f} parts per million deep, {v['odd_even_sigma']['value']:.1f} times the error apart{', too little to tell them apart' if v['odd_even_sigma']['value'] < 2 else ''}.")
        if listed:
            out.append("It also stands in a catalogue of eclipsing binaries, which holds planets too.")
    for n, sv, _ in _reader_signals(record, "doubted"):
        ans_bit = f" Answered by our value: {sv['answered_value']}." if sv.get("answered_value") else ""
        out.append(f"Against a planet at signal {n} speaks {sv.get('where') or sv.get('by_whom') or 'one source'}: ``{str(sv.get('quote') or sv.get('note') or '')[:120]}''.{ans_bit}")
    raven_by_sig = {}
    for h in r.get("hits", []):
        if h.get("source") == "raven" and h.get("signal") == "this" and (m := re.search(r"RAVEN probability ([01]\.\d+)", str(h.get("says")))):
            prob = float(m[1])
            per = h.get("period") if isinstance(h.get("period"), (int, float)) else None
            pls = tuple(sorted(str(x) for x in (h.get("planets") or []) if str(x).strip()))
            sig_key = pls or (f"{per:.3f}" if per is not None else "0")
            # Deduplicate repeated RAVEN tables (e.g. val_table.csv + vet_table.csv) per signal
            prev = raven_by_sig.get(sig_key)
            if prev is None or prob > prev[0] or (prob == prev[0] and h.get("what") == "VALIDATED"):
                raven_by_sig[sig_key] = (prob, per)
    if raven_by_sig:
        items = list(raven_by_sig.values())
        if len(items) == 1:
            prob, per = items[0]
            who_r = f"the {per:.4g}-day signal" if per is not None else "it"
            out.append(f"RAVEN, a program of others, gives {who_r} a probability of {prob:.3f} to be a planet (Lafarga et al. 2026).")
        else:
            bits = [f"{prob:.3f} ({per:.4g} d)" if per is not None else f"{prob:.3f}" for prob, per in items[:4]]
            out.append(f"RAVEN, a program of others, gives planet probabilities of {words_of(bits, 4)} (Lafarga et al. 2026).")
    opt_names, _, _, opt_sent = verdict.silent_optional(r)
    if opt_sent:
        plural = len(opt_names) > 1 or any("catalogues" in n.lower() for n in opt_names)
        out.append(f"{opt_sent} The rules do not need {'them' if plural else 'it'}.")
    req_lost = verdict.unheard(r)
    req_spec = sorted({NAMES.get(a, a) for a in req_lost & verdict.SPECTRA})
    if req_spec:
        out.append(f"{words_of(req_spec, 4)} did not answer; the rules do not need spectra.")
    lost = sorted({NAMES.get(a, a) for a in req_lost - verdict.SPECTRA})
    if lost:    # only what the rules need. The rest stands in the file
        out.append(f"The search is not complete: no full answer came from {words_of(lost, 4)}.")
    return f"Earlier work ({len(done)} lists and searches, {day}): "+" ".join(out)+" All sources and answers: record/EARLIER_WORK.md."


SIGNS = {"σ": r"$\sigma$", "≥": r"$\ge$", "≤": r"$\le$", "—": "---", "–": "--", "±": r"$\pm$", "×": r"$\times$", "µ": r"$\mu$", "“": "``", "”": "''", "’": "'", "°": r"$^\circ$", "≈": r"$\approx$", "~": r"$\sim$", "<": r"$<$", ">": r"$>$"}


def tex(text):
    """Words of somebody else, safe for LaTeX."""
    text = re.sub(r"([%&_#$])", r"\\\1", text)
    text = "".join(SIGNS.get(c, c) for c in text)
    return "".join(c for c in text if ord(c) < 0x250)


CLERICAL = ("date", "limit", "aperture", "note against itself", "other candidate", "no neighbour cleared")


SAID = {"CONFIRMED": "called a confirmed planet", "VALIDATED": "called a validated planet", "FALSE POSITIVE": "called a false positive", "CANDIDATE": "listed as a candidate", "OTHER PLANET": "about another planet of the star", "MENTION": "the star is mentioned", "OBSERVED": "observed"}
STATE = {"FOUND": "found", "NOTHING": "asked, no entry", "NOT REACHED": "**no answer**", "NOT ANSWERED IN FULL": "**answered in part**", "CANNOT HOLD IT": "cannot hold this star"}


def search_page(record):
    """The whole search for earlier work, for people: every source, when it was asked, what it said, and how we know that a silence means nothing is there. prior.json has the same with every single question."""
    p = Path(record)/"prior.json"
    if not p.is_file():
        return None
    r = json.loads(p.read_text())
    cell = lambda x: " ".join(str(x or "").replace("|", "/").split())
    names, hits, sources = {s["id"]: s["name"] for s in r["sources"]}, r.get("hits", []), r["sources"]
    asked = verdict.searched_sources(r)
    lost = verdict.silent_sources(r)
    _, _, _, opt_sent = verdict.silent_optional(r)
    out = [f"# Earlier work on {r['star']['name']}: what was searched, and what it said", "",
           f"A program asked {len(sources)} lists and searches at {len({s['archive'] for s in sources})} archives on {r['made_utc'][:10]}. {len(asked)} answered"+(f", {k} did not" if (k := sum(s["state"] == "NOT REACHED" for s in lost)) else "")+(f", {k} answered in part" if (k := sum(s["state"] == "NOT ANSWERED IN FULL" for s in lost)) else "")+(f", {k} cannot hold this star" if (k := sum(s["state"] == "CANNOT HOLD IT" for s in sources)) else "")+"."+(f" {opt_sent}" if opt_sent else "")+" No model decided anything here.", "",
           f"Names that were searched: {', '.join(r['star'].get('names') or r['star'].get('keys') or [])}.", "",
           "How a silence is proved: a source without an entry counts as asked only if the same question, asked at the same time for another star that it must hold, brings that star back. That control star stands in the last column. A source that did not answer is never read as one that holds nothing.", ""]
    groups = {}
    for h in hits:
        if h.get("signal") == "this" and h["what"] in SAID and h["what"] not in ("MENTION", "OBSERVED"):
            groups.setdefault((bool(h.get("own_work")), h["what"], names.get(h["source"], h["source"]), cell(h.get("title")) or cell(h.get("says"))[:90], str(h.get("url"))), set()).update(h.get("planets") or ["the star"])
    for own, title in ((False, "## What others say about these signals"), (True, "## Our own earlier work, which counts for nothing here")):
        some = sorted((k, v) for k, v in groups.items() if k[0] is own)
        if some:
            order = list(SAID)
            out += [title, "", "| Signal | | Source | Entry |", "|---|---|---|---|", *(f"| {', '.join(sorted(v))} | {SAID[k[1]]} | {cell(k[2])} | [{k[3][:110] or 'entry'}]({k[4].split(' ')[0]}) |" for k, v in sorted(some, key=lambda x: (order.index(x[0][1]), x[0][2:])))][:4+80]+[""]
        elif not own:
            out += [title, "", "Nobody lists them.", ""]
    against = [h for h in hits if h.get("against") and not h.get("own_work")]
    read_doubted = _reader_signals(record, "doubted")
    if against or read_doubted:
        out += ["## What speaks against a planet without settling it", "", *(f"- {cell(names.get(h['source'], h['source']))}: {cell(h.get('against_words'))[:200]}" for h in list({str(h.get('against_words')): h for h in against}.values())[:20]), *(f"- {cell(sv.get('where') or sv.get('by_whom') or 'reader')} (signal {cell(n)}): {cell(sv.get('quote') or sv.get('note'))[:200]}" for n, sv, _ in read_doubted), ""]
    if lost:
        out += ["## What did not answer, or only in part", "", *(f"- {cell(s['name'])} ({cell(s['archive'])}): {cell(s['reason'])[:220]}. {'The rules require this source.' if s.get('must', True) and s['archive'] not in verdict.SPECTRA else 'The rules do not require it.'}" for s in lost), ""]
    papers = [x for x in r.get("papers", []) if x.get("title")]
    if papers:
        out += [f"## Papers that name the star ({len(papers)})", "", "| Paper | Year | How it was read |", "|---|---|---|", *(f"| [{cell(x['title'])[:140]}]({str(x.get('url') or '').split(' ')[0]}) | {cell(x.get('year'))} | {cell(x.get('read'))} |" for x in papers[:120]), ""]
    out += ["## Every source", "", "| Source | Archive | State | Entries | Asked (UTC) | List of | Control star |", "|---|---|---|---|---|---|---|",
            *(f"| {cell(s['name'])} | {cell(s['archive'])} | {STATE.get(s['state'], s['state'].lower())} | {s['hits']} | {cell(s.get('asked_utc'))[:16].replace('T', ' ')} | {cell(s.get('as_of'))[:10]} | {(cell(s['control']['star'])+(' came back' if s['control'].get('came_back') else ' did not come back')) if s.get('control') else ''} |" for s in sources), ""]
    return "\n".join(out)


def ground(record):
    """What others saw from the ground: one sentence for the paper with the largest contradiction in it, and all contradictions for the repository."""
    files = sorted(Path(record).glob("followup_*.json")) or [p for p in [Path(record)/"followup.json"] if p.is_file()]
    if not files:
        return None, []
    data = [json.loads(p.read_text()) for p in files]
    seen = {o["id"]: o for d in data for o in d["observations"]}
    odd = list({c["sentence"]: c for d in data for c in d["contradictions"]}.values())
    if not seen:
        return "Nobody has tried to see the transits from the ground, as far as the archive knows.", [c["sentence"] for c in odd]
    once = [o for o in seen.values() if not o.get("same_night_as") and o.get("candidate", "x") != ""]    # the same night, measured a second time, is no second observation
    n = lambda *kinds: sum(o["seen"] in kinds for o in once)
    # The same night looked at again and found as deep as in space: then the first look goes to the repository and not into five pages.
    settled = {(o.get("day"), o.get("candidate")) for o in seen.values() if .75 < (o.get("depth_ratio") or 0) < 1.33}
    again = lambda c: (seen.get(c.get("observation"), {}).get("day"), seen.get(c.get("observation"), {}).get("candidate")) in settled
    deep = [c for c in odd if not again(c) and seen.get(c.get("observation"), {}).get("seen") != "on a neighbour" and c.get("demand") and c["must"]["numbers"] and "depth" in c["sentence"]]
    if not once:
        return "No observation of a transit from the ground says for which planet it was made.", [c["sentence"] for c in odd]
    hit, beside, none = n("on target"), n("on a neighbour"), n("not seen")
    count = lambda k: COUNT.get(k, k)
    said = [f"{count(hit)} saw the transit on the star itself"] if hit else []
    said += [f"{count(beside)} saw it on another star"] if beside else []
    said += [f"{count(none)} covered it and saw nothing"] if none else []
    rest = len(once)-hit-beside-none
    said += [f"{count(rest)} {'are' if rest > 1 else 'is'} inconclusive"] if rest else []
    cands = sorted({o.get("candidate") for o in once if o.get("candidate")})
    def of(c):
        mine = [o for o in once if o.get("candidate") == c]
        k = lambda *kinds: sum(o["seen"] in kinds for o in mine)
        got = [f"{count(k('on target'))} on the star itself"]*bool(k("on target"))+[f"{count(k('on a neighbour'))} on another star"]*bool(k("on a neighbour"))+[f"{count(k('not seen'))} saw nothing in a whole transit"]*bool(k("not seen"))
        rest_ = len(mine)-k("on target", "on a neighbour", "not seen")
        return f"{next(o.get('candidate_name') or c for o in mine)}: "+", ".join(got+[f"{count(rest_)} unclear"]*bool(rest_))
    whole = Path(record)/"followup.json"    # an observation that names no planet stands only there
    space = sorted({o["day"] for o in [*seen.values(), *(json.loads(whole.read_text())["observations"] if whole.is_file() else [])] if "CHEOPS" in str(o.get("telescope")) and o.get("day")})
    cheops = f" {words_of(space, 4)}: CHEOPS looked as well, and its light curve{'s were' if len(space) > 1 else ' was'} not used here." if space else ""
    text = f"Transits seen by others, planet by planet. {'; '.join(map(of, cands))}." if len(cands) > 1 else f"From the ground: {'both' if len(once) == 2 else 'all '+str(count(len(once)))} public observations {said[0].split(' ', 1)[1]}." if len(once) > 1 and len(said) == 1 else f"From the ground: of {count(len(once))} public observations, {words_of(said, 9)}." if len(once) > 1 else f"From the ground there is one public observation: it {said[0].split(' ', 1)[1]}."
    odd = [c for c in odd if c.get("kind") not in CLERICAL]+[c for c in odd if c.get("kind") in CLERICAL]    # wrong dates and the like stand last
    much = [m for c in deep[:2] if (m := re.search(r"([\d.]+) times the", c["sentence"]))]
    return text+cheops+(f" {'Two depths are' if len(much) > 1 else 'One depth is'} {' and '.join(m[1] for m in much)} times that in space." if much else "")+(f" {str(count(len(odd))).capitalize()} point{'s' if len(odd) > 1 else ''} in these records {'do' if len(odd) > 1 else 'does'} not fit (see README.md)." if odd else ""), [c["sentence"] for c in odd]


def rule_table(record):
    """Every rule, what became of it, and why. The paper gives the count, this page gives all of it."""
    p = Path(record)/"verdict.json"
    if not p.is_file():
        return []
    signals = json.loads(p.read_text())["signals"]
    flat = lambda x: " ".join(str(x).replace("|", "/").split()).replace("with our list's prior", "with my list's prior")
    out = ["## The rules", "", "Fixed rules decide, and no model takes part. A test that was not done does not count as passed.", ""]
    for n, s in signals.items():
        v_str = (s.get("verdict") or "not worked out").lower()
        rules = [r for r in (s.get("rules") or []) if isinstance(r, dict)]
        out += [f"**Signal {n}: {v_str}**", "", "| Rule | | Why |", "|---|---|---|", *(f"| {flat(plain.display_rule(r.get('rule') or '', s))} | {(r.get('state') or 'not worked out').lower()} | {flat(r.get('why') or '')} |" for r in rules), ""]
    return out


def switch_table(record):
    """What becomes of the verdict when one piece is taken away or changed. Only worked-out entries (changes is a bool, verdict is not None) are printed."""
    p = Path(record)/"verdict.json"
    signals = {n: s for n, s in (json.loads(p.read_text()).get("signals") or {} if p.is_file() else {}).items() if any(plain.worked_out_switch(x) for x in (s.get("switched_off") or []))}
    if not signals:
        return []
    out = ["## One piece switched off at a time", "", "Each line is a new judgement by the same rules. For evidence, the rules that ask for it are dropped and the odds are worked out without it. For an assumption, the odds are those with the assumption. `verdict.json` in the record holds all of it for programs.", ""]
    for n, s in signals.items():
        worked = [x for x in (s.get("switched_off") or []) if plain.worked_out_switch(x)]
        some = [x for x in worked if x.get("kind") != "rule"]
        alone = [x for x in worked if x.get("kind") == "rule"]
        odds = lambda x: "" if x.get("fpp") is None else f"{100*x['fpp']:.2g} %" if x["fpp"] >= 1e-6 else "below 0.0001 %"
        v_str = (s.get("verdict") or "not worked out").lower()
        out += [f"**Signal {n}: {v_str}**", "", "| Without, or with | Chance of another cause | Verdict then |", "|---|---|---|"]
        say = {"heavier star": "a heavier star", "lighter star": "a lighter star", "larger errors": "larger errors of the light curve", "colours of the original": "the colours that TRICERATOPS itself uses"}
        out += [f"| {'without' if x['kind'] == 'evidence' else 'with'} {say.get(x['off'], x['off'].removeprefix('without '))} | {odds(x)} | {'**'+x['verdict'].lower()+'**' if x['changes'] is True else 'the same'} |" for x in some]
        turn = [x for x in alone if x["changes"] is True]
        same = [x for x in alone if x["changes"] is False]
        out += [f"| without the rule “{x['off']}” | {odds(x)} | **{x['verdict'].lower()}** |" for x in turn]
        if same:
            out += [f"| without any one of the {'other ' if turn else ''}{len(same)} rules | | the same |"]
        out.append("")
    return out


STEPS = ("pipe", "fetch", "prior", "star", "explain", "measure", "seek", "observers", "fpp", "verdict", "words", "short", "again", "plots")
WRAPPERS = ("pipe", "fetch", "prior", "star", "explain", "measure", "search", "followup", "fpp", "verdict", "words", "short", "again")


def wrapper(n):
    """How a program of the repository is started. Written anew, because ours name places on this computer."""
    python = {**dict.fromkeys(("explain", "measure", "search"), '"${MEASURE_PYTHON:-python3}" -IB'), "fpp": '"${FPP_PYTHON:-python3}" -IB'}.get(n, "python3 -IBS")
    return f'#!/bin/bash\nexec {python} "$(dirname -- "$(realpath -- "$0")")/../src/astronomy/{dict(followup="observers", search="seek").get(n, n)}.py" "$@"\n'


def committed(root, commit, path):
    """A file as it stands in a commit of the CLI, or None."""
    got = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{path}"], capture_output=True)
    return got.stdout if got.returncode == 0 else None


def programs(out, more=()):
    """The programs that made the record, with everything they load, so that the repository can do it again by itself."""
    root = HERE.parent
    have = {p.stem: p for folder in ("autolab", "astronomy") for p in sorted((root/folder).glob("*.py"))}
    todo, done = [*STEPS, *more], set()
    while todo:
        name = todo.pop()
        if name in done:
            continue
        done.add(name)
        for node in ast.walk(ast.parse(have[name].read_text())):
            loads = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            todo += [x.split(".")[0] for x in loads if x.split(".")[0] in have]
    text = "".join(have[n].read_text() for n in done)
    built = [p for p in sorted(HERE.iterdir()) if (p.suffix in (".c", ".csv") or p.name in ("period_law.json", "pairs_kepler.json", "companions.json")) and p.name in text]    # what a program compiles, and the tables that it reads
    for p in [*(have[n] for n in sorted(done)), *built, *(p for p in (HERE/"more.bib", HERE/"prior_known.json", HERE/"limb.json", HERE/"exams.json", HERE/"basis.json", HERE/"askully-logo.png", root.parent/"RECORD.md") if p.is_file())]:
        to = out/p.relative_to(root.parent)
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(p, to)
    # Which committed version of the CLI this is. tools/again holds every file against that commit, so nobody can loosen a limit here and call it the rules.
    head = subprocess.run(["git", "-C", str(root.parent), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or None
    mine = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    (out/"MADE_WITH.json").write_text(json.dumps(dict(what_this_is="The commit of the CLI whose programs these are, and the files that were not committed when this was made. A release has none of those.",
                                                      commit=head, not_committed=[n for n in mine if committed(root.parent, head, n) != (out/n).read_bytes()]), indent=1)+"\n")
    (out/"tools").mkdir(exist_ok=True)
    for n in (*WRAPPERS, *more):
        (out/"tools"/n).write_text(wrapper(n))
        (out/"tools"/n).chmod(0o755)
    (out/"README.md").write_text("""# The programs

`tools/pipe STAR FOLDER` makes the record again from the public archives. Each step can also be started by itself, and `-h` or the first lines of each file say how.

Python 3.12 or later. `tools/explain`, `tools/measure` and `tools/search` need NumPy, SciPy and Astropy; name that Python in `MEASURE_PYTHON`. `tools/explain` uses gcc at first use to compile two files into `~/.cache/autolab`. With no compiler or no AVX2 and FMA it can run slowly in NumPy. `tools/fpp` needs TRICERATOPS 1.1.0 with NumPy 1.26; name that Python in `FPP_PYTHON`. The paper is set with tectonic, in `~/.local/bin`. Everything else uses only what Python brings along.
""")
    return sorted(done)


def unreadable(words, pages, seen):
    """What makes it hard to read. Each is a reason to stop."""
    out = []
    if pages > PAGES:
        out.append(f"{pages} pages. {PAGES} are allowed: move something to the record")
    n = len(words["abstract"].split())
    most = ABSTRACT+70*max(0, len((words.get("table") or {}).get("head") or [0, 0])-2)    # each further planet needs its own two sentences
    if n > most:
        out.append(f"the summary has {n} words, {most} are allowed")
    for count, s in plain.long_sentences(seen, SENTENCE):
        plain.style_note(f"a sentence of {count} words: {s[:90]} …")
    for ph, s in plain.doubled_phrases(seen):
        out.append(f"a doubled phrase ({ph}): {s[:90]} …")
    out += [f"a word of the workshop or of advertising: {m}" for m in sorted({m[0].lower() for m in re.finditer(WORKSHOP, seen)})]
    for abbr in plain.unexplained_abbreviations(seen):
        out.append(f"abbreviation not explained at first use: {abbr}")
    for msg in plain.forbidden_words(seen, kind="short_pdf"):
        if "disallowed hype or workshop word" not in msg:
            out.append(msg)
    if len(words.get("figures", [])) > FIGURES:
        out.append(f"{len(words['figures'])} figures, {FIGURES} are allowed")
    if not words.get("ai"):
        out.append("no word on the use of AI")
    return out


def build(record, words, folder, project=draft.PROJECT, askully_footer=True):
    record, folder = Path(record).resolve(), Path(folder).resolve()
    w, values, wrong, look = json.loads(Path(words).read_text()), draft.Values(record), [], []
    folder.mkdir(parents=True, exist_ok=True)

    def fill(x, where=""):
        if isinstance(x, str):
            return draft.together(draft.resolve(x, values, wrong, where))
        if isinstance(x, list):
            return [fill(v, where) for v in x]
        return {k: v if k == "spec" else fill(v, f"{where} {k}".strip()) for k, v in x.items()} if isinstance(x, dict) else x
    f = fill(w)
    caveat = f.get("caveat") or CAVEAT
    f["abstract"] = simple(" ".join([f["context"], f["question"], f["finding"], *f["evidence"], caveat]))
    # ---- figures
    shutil.rmtree(folder/"figures", ignore_errors=True)
    (folder/"figures").mkdir()
    if w.get("figures"):
        spec = draft.figure_data([x["spec"] for x in w["figures"]], values, wrong)
        (folder/"figures.data.json").write_text(json.dumps(spec))
        done = subprocess.run([str(draft.plotter()), "-B", str(HERE/"plots.py"), str(folder/"figures.data.json"), str(folder/"figures")], capture_output=True, text=True, timeout=900)
        (folder/"figures.data.json").unlink()
        look += [x[6:] for x in done.stdout.splitlines() if x.startswith("look: ")]
        wrong += [x for x in done.stdout.splitlines() if x.strip() and not x.startswith("look: ")]+([pp.ended_why(done.returncode, done.stderr)] if done.returncode else [])
    pictures = [f"\\begin{{figure}}[!ht]\\centering\\includegraphics[width={x.get('width', '0.95')}\\textwidth]{{figures/{x['spec']['file']}.pdf}}\\caption{{{x['caption']}}}\\end{{figure}}\n" for x in f.get("figures", [])]
    # ---- the paper
    search, repo = earlier(record), w["repository"]
    eb_str = tex(earlier_brief(record)).replace(r"record/EARLIER\_WORK.md", r"record/\allowbreak{}EARLIER\_\allowbreak{}WORK.md") if search else ""
    if eb_str:
        gloss = [g for tok, g in (("BLS", "Box Least Squares (BLS)"), ("EB", "eclipsing binary (EB)"), ("TCE", "threshold-crossing event (TCE)")) if re.search(rf"\b{tok}\b", eb_str)]
        if gloss:
            eb_str = f"External notes use {words_of(gloss, 5)}. " + eb_str
    checked = f["checked"]+([eb_str] if eb_str else [])
    seen_, odd = ground(record)
    if seen_:
        checked.append(draft.together(tex(seen_)))
    own_s = own.settings()
    own_checked = f.get("author_checked") or ([c] if (c := (own_s.get("checked_by_author") or "").strip()) else [])
    if not own_checked:
        look.append("author_checked is empty: only the author can say what they checked themselves, and the paper says now that this is open")
    if own_checked:
        cleaned = [x.strip() for x in own_checked if str(x).strip()]
        if len(cleaned) == 1 and re.match(r"^(?:The author|I\b)", cleaned[0]):
            person = cleaned[0].rstrip(".") + "."
        else:
            person = "The author checked: " + "; ".join(x.rstrip(".") for x in cleaned) + "."
    else:
        person = "What the author checked in person has not been written down yet."
    body = ["\\section{Summary}", "\\textbf{Context:} "+f["context"], "\n\\textbf{Question:} "+f["question"], "\n\\textbf{Finding:} "+f["finding"]+" "+caveat, "\n\\textbf{Key evidence:}", listing(f["evidence"]),
            "\\section{Data}", listing(f["data"]), "\\section{Method}", listing(f["method"], "enumerate"), "\\section{Results}", table(f["table"]), *sum(([f"\\textbf{{{r['name']}.}} {r['text']}\n", *([pictures[k]] if k < len(pictures) else [])] for k, r in enumerate(f["results"])), []),
            *pictures[len(f["results"]):], "\\section{What was checked}", *([table(f["tests"], "tests")] if f.get("tests") else []), listing(checked), "\\par\\needspace{6\\baselineskip}\n\\textbf{Not established}\\nopagebreak", listing(f["open"]), "\\textbf{Use of AI.} "+f["ai"]+" "+person+" Equations and published sources are in \\texttt{basis.json}.",
            "\\section{Reproducing it}", listing([f"Repository (data, results, scripts): \\url{{{repo}}}.", *f["reproduce"]])]
    title = f["title"]
    if "/OWNER/" in repo:
        look.append("the repository has no owner yet: put its real address into words.json before anybody reads the paper")
    use_foot = askully_footer and w.get("askully_footer", True)
    if use_foot and ASKULLY_LOGO.is_file():
        shutil.copyfile(ASKULLY_LOGO, folder/"askully-logo.png")
    if use_foot:
        logo_part = r"\raisebox{-0.25\height}{\includegraphics[height=1.1em]{askully-logo.png}}\ " if (folder/"askully-logo.png").is_file() else ""
        footer_setup = (
            r"\newcommand{\askullyfooter}{\footnotesize " + logo_part + r"Prepared for sharing on Askully (v3) \textperiodcentered\ \href{https://askully.org}{askully.org}}" + "\n"
            r"\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}\fancyfoot[C]{\askullyfooter}\fancyfoot[R]{\footnotesize\thepage}" + "\n"
            r"\fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\askullyfooter}\fancyfoot[R]{\footnotesize\thepage}}"
        )
    else:
        footer_setup = r"\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}\fancyfoot[R]{\footnotesize\thepage}\fancypagestyle{plain}{\fancyhf{}\fancyfoot[R]{\footnotesize\thepage}}"
    text = HEAD
    for a, b in (("FOOTER_SETUP", footer_setup), ("PLAINTITLE", simple(title)), ("TITLE", title), ("AUTHOR", AUTHOR["name"]), ("DATE", w["date"])):
        text = text.replace(a, b)
    text += "\n".join(body)+"\n\\bibliographystyle{unsrtnat}\n\\bibliography{references}\n\\end{document}\n"
    store = draft.bibs(project)
    if (record/"references.bib").is_file():
        store.update({m[1]: m[0] for m in re.finditer(r"(?ms)^@\w+\{([^,\s]+),.*?^\}", (record/"references.bib").read_text())})
    keys = sorted({k.strip() for m in cited.CITE.finditer(text) for k in m[2].split(",")})
    wrong += [f"no entry for {k}" for k in keys if k not in store]
    (folder/"references.bib").write_text("\n\n".join(store[k] for k in keys if k in store)+"\n")
    wide = []
    bib_map, label_map = {}, {}
    def press(text):
        (folder/"paper.tex").write_text(text)
        done = subprocess.run([str(draft.TECTONIC), "--keep-intermediates", "--outdir", str(folder), "paper.tex"], cwd=folder, capture_output=True, text=True, timeout=900, env={"PATH": "/usr/bin:/bin", "HOME": str(Path.home()), "SOURCE_DATE_EPOCH": "1798000000"})
        if done.returncode:
            for ext in (".aux", ".bbl", ".blg", ".out", ".log"):
                (folder/f"paper{ext}").unlink(missing_ok=True)
            errs = " · ".join(x for x in done.stderr.splitlines() if "error" in x.lower())[:500]
            return None, "it does not compile: "+pp.ended_why(done.returncode, errs or done.stderr)
        bm, lm = plain.parse_bib_aux(folder/"paper.aux")
        bib_map.clear()
        bib_map.update(bm)
        label_map.clear()
        label_map.update(lm)
        for ext in (".aux", ".bbl", ".blg", ".out", ".log"):
            (folder/f"paper{ext}").unlink(missing_ok=True)
        wide[:] = [f"something sticks out of the page by {float(m[1]):.0f} pt: {m[0][:120]}" for m in re.finditer(r"[^\n]*Overfull \\hbox \(([0-9.]+)pt[^\n]*", done.stderr) if float(m[1]) > 3]
        return int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(folder/"paper.pdf")], capture_output=True, text=True, check=True).stdout)[1]), None
    pages, bad = press(text)
    if bad:
        return wrong+[bad], look
    wrong += wide
    seen = simple(" ".join([f["context"], f["question"], f["finding"], *f["evidence"], *f["data"], *f["method"], *(r["text"] for r in f["results"]), *checked, *f["open"], f["ai"]]))
    wrong += [f"a doubled backslash, so a command is printed as text: … {m[0]} …" for m in re.finditer(r".{0,30}\\\\(?:[a-zA-Z,;]).{0,20}", "\n".join([f["finding"], *f["evidence"], *f["method"], *(r["text"] for r in f["results"]), *checked, *f["open"]]))]
    wrong += unreadable(dict(f, abstract=f["abstract"]), pages, seen)
    input_paras = plain.extract_tex_paragraphs(text, bib_map=bib_map or None, label_map=label_map or None)
    for err in plain.check_paragraphs_in_pdf(input_paras, folder/"paper.pdf", limit=SENTENCE):
        if err not in wrong:
            wrong.append(err)
    import rules
    wrong += [f"it says that {name} has nothing, but {why}: … {where} …" for where, name, why in rules.search_claims(record, seen)]
    # ---- the first page of the repository, the same words
    t = f["table"]
    grid = ["| "+" | ".join(map(simple, r))+" |" for r in [t["head"], *t["rows"]]]
    day_iso = w.get("date_iso")
    if not day_iso:
        try:
            day_iso = datetime.datetime.strptime(str(w.get("date") or ""), "%d %B %Y").date().isoformat()
        except ValueError:
            day_iso = datetime.date.today().isoformat()
    checks_done = plain.parse_askully_checks(w.get("askully_checks")) or plain.parse_askully_checks(own_s.get("askully_checks"))
    if checks_done:
        bad_k = [k for k in checks_done if k not in plain.ASKULLY_CHECKS]
        if bad_k:
            wrong.append(f"unknown askully_checks key(s): {', '.join(bad_k)}")
        if "not_checked" in checks_done and len(checks_done) > 1:
            wrong.append("askully_checks cannot combine not_checked with other checks")
    else:
        wrong.append("askully_checks is empty in words.json and own.settings(): record what the author checked in person using Askully's six check keys")
    page = [f"# {simple(title)}", "", f"{AUTHOR['name']} · {w['date']} · [paper (PDF, {pages} pages)](paper/paper.pdf)", "", f"**Question.** {simple(f['question'])}", "", f"**Finding.** {simple(f['finding'])} {caveat}", "", "**It depends on:**", *(f"- {simple(x)}" for x in f["evidence"]), "",
            grid[0], "|"+"---|"*len(t["head"]), *grid[1:], "", "## Not established", *(f"- {simple(x)}" for x in f["open"]), "", "## How it was done", *(f"{n}. {simple(x)}" for n, x in enumerate(f["method"], 1)), "",
            "## What was checked", *(f"- {simple(x)}" for x in f["checked"]), *([f"- {search}"] if search else []), *([f"- {seen_}"] if seen_ else []), *(["", "## What does not fit", *(f"- {x}" for x in odd)] if odd else []), "", *switch_table(record), *rule_table(record), "## What is where", "- `result.json`: the outcome in one small file, for programs", "- `record/`: every measurement, every run and every reason. `record/README.md` says what each file holds", "- `record/EARLIER_WORK.md`: the search for earlier work, source by source: what was asked, when, what it said, and what did not answer", "- `paper/`: the short paper and its source", "- `program/`: the programs that made all of it", "- Light curves, and what other observers wrote, are not copied. `record/data.json` and `record/followup/not_copied.csv` give their addresses and checksums", "", "## Checking it", "`program/tools/again .` in this folder works out again, from these files alone, every fitted value, every chance, every rule and every number of the text, and says what differs. It needs Python and nothing else, and takes a second.", "", "## Doing it again", *(f"- {simple(x)}" for x in f["reproduce"]), "", "## Use of AI", f"{simple(f['ai'])} {person}", "", "Equations and published sources are in [basis.json](program/src/astronomy/basis.json).", "", plain.ASKULLY_CREDIT, "", plain.living_line("1.0.0", day_iso, "initial single-star package"), ""]
    for result_row in f["results"]:
        if plain.GIANT_TERMS in result_row["text"]:
            at = page.index("## Not established")
            page[at:at] = [
                f"**{simple(result_row['name'])}.** {simple(result_row['text'])}", ""]
    (folder/"README.md").write_text("\n".join(page))
    (folder/"askully-post.json").write_text(json.dumps(dict(askully_format="v1", title=simple(title)[:200], abstract=f["abstract"], domain_tag="physics", subcategory="astro-ph.EP", generation=f"{simple(f['ai'])} {person} Derivations and sources are in program/src/astronomy/basis.json.", checks_done=list(checks_done or []), code_url=repo, licence="cc-by"), indent=1, ensure_ascii=False)+"\n")
    (folder/"for_the_author.md").write_text(for_the_author(record, f, t))
    return wrong, look+[f"{pages} pages, summary of {len(f['abstract'].split())} words, {len(keys)} works cited"]


def for_the_author(record, w, table_):
    """One page for the person whose name stands on the paper. A paper needs somebody who has looked, and this says at what."""
    record = Path(record)
    who = json.loads((record/"identity.json").read_text()) if (record/"identity.json").is_file() else {}
    tic, prior = who.get("tic"), json.loads((record/"prior.json").read_text()) if (record/"prior.json").is_file() else {}
    _, odd = ground(record)
    signals = json.loads((record/"verdict.json").read_text())["signals"] if (record/"verdict.json").is_file() else {}
    open_ = [f"{n}: {r['rule']}" for n, v in signals.items() for r in v["rules"] if r["state"] != "HOLDS"]
    out = [f"# {simple(w['title'])}: what you can check yourself", "", "Your name stands on this. Do what you can, and write down only what you really did.", ""]
    out += ["1. **Read the paper once from start to end.** Is there a sentence you could not explain to somebody? Write it down, and ask."]
    if tic:
        out += [f"2. **Open the public page of the star:** https://exofop.ipac.caltech.edu/tess/target.php?id={tic}. Are the same planets listed there, with the same periods? Ours are: {'; '.join(' · '.join(map(simple, r[1:])) for r in table_['rows'] if r[0].startswith('Period'))}."]
    out += ["3. **Look at the figure.** Do the dots follow the line? Is the bottom of the dip clearly below the rest?"]
    out += ["4. **Read what does not fit** and say whether the paper is fair about it:", *(f"   - {x}" for x in odd[:8])] if odd else ["4. **What does not fit:** the program found no contradiction in the observations of others."]
    out += ["5. **These rules do not hold, or were not tested.** Does the paper say so?", *(f"   - {x}" for x in open_[:10])] if open_ else []
    read_ = prior.get("to_read", [])
    if read_:
        out += ["6. **Earlier work that only a person can judge.** Is one of these about the same planet?", *(f"   - {x.get('title') or x.get('id')}: {x.get('url') or x.get('id') or ''}"+"".join(f"\n     - {m.get('title') or m.get('id') or m}: {m.get('url') or m.get('id') or ''}" if isinstance(m, dict) else f"\n     - {m}" for m in (x.get("members") or [])[:8]) for x in read_[:9])]
    out += ["", "Then write what you did into `author_checked` in `words.json`, one short sentence each, and build again. For Askully, `askully_checks` takes these words: `ran_code`, `known_answers`, `worked_steps`, `other_ai`, `searched_known`, `not_checked`.", ""]
    return "\n".join(out)


TELL = ("period", "epoch", "planet_radius", "radius_ratio", "depth", "duration", "orbit_over_star", "impact_parameter", "temperature", "insolation", "transits_used")
TELL_STAR = ("star_distance", "star_temperature", "star_radius", "star_mass", "star_luminosity", "star_density")


def result(record, title, repo):
    """The whole outcome in one small file for a program that reads many of these repositories. Every number is copied from the record, and each says where it stands there."""
    record = Path(record)
    read = lambda n: json.loads((record/n).read_text()) if (record/n).is_file() else {}
    take = lambda f, names: {k: {**{a: v.get(a) for a in ("value", "err_plus", "err_minus", "unit")}, "in": f"record/{f}"} for k in names if isinstance(v := read(f).get("values", {}).get(k), dict) and v.get("value") is not None}
    who = read("identity.json")
    out = dict(what_this_is="The outcome of this repository in one file. README.md says the same in words, and record/README.md says what every file holds.", format="1", title=title, repository=repo, peer_reviewed=False,
               star=dict(name=who.get("name"), tic=who.get("tic"), kic=who.get("kic") or None, epic=who.get("epic") or None, gaia_dr4=who.get("gaia_dr4_source_id"), ra_deg=who.get("ra_deg"), dec_deg=who.get("dec_deg"), epoch_of_place=who.get("epoch"), values=take("star.json", TELL_STAR)), signals=[])
    for n, s in read("verdict.json").get("signals", {}).items():
        values = {**take(f"planet_{n}.json", TELL), **take(f"fpp_{n}.json", ("fpp", "fpp_upper_95", "nfpp"))}
        error, several = verdict.period_answer(read(f"planet_{n}.json"), read(f"fpp_{n}.json"),
                                                read("prior.json"), n, read("settle.json")) if "period" in values else (None, None)
        if error is not None:
            values["period"].update(wrong_period=error, how=verdict.PERIOD_BASIS,
                                    error_in=f"record/settle.json signals.{n}.error")
        if several:    # a program that reads this must not take one of 19 periods for the period, nor the orbit that was fitted with another one
            fitted, (file, place) = values["period"]["value"], several["mark"].replace("NN", n).split(" ")
            values["period"] = dict(value=several["period"], err_plus=None, err_minus=None, unit="d", one_of=several["count"], **{"in": f"record/{file}.json", "place": place})
            for k in ("orbit_over_star", "impact_parameter", "temperature", "insolation"):
                if k in values:
                    values[k]["if_the_period_is_d"] = fitted
        out["signals"].append(dict(number=n, name=f"{who.get('name')}.{n}", verdict=s.get("verdict"), values=values, rules={r["rule"]: r.get("state") for r in (s.get("rules") or [])}, switched_off=[{k: x[k] for k in ("off", "kind", "fpp", "verdict", "changes")} for x in (s.get("switched_off") or []) if plain.worked_out_switch(x) and (x.get("kind") != "rule" or x.get("changes") is True)], reasons=s.get("because") or []))
    prior_j = read("prior.json")
    code = prior_j.get("code")
    out["earlier_work"] = {0: "searched, nothing that settles it", 2: "searched, but not every source answered", 3: "somebody has already settled it"}.get(code, "not searched")
    opt_names, opt_iso, _, _ = verdict.silent_optional(prior_j)
    if opt_names:
        out["not_answered"] = opt_names
        if opt_iso:
            out["not_answered_on"] = opt_iso
    return out


def repository(record, folder):
    """The record as a repository of its own: what people read first, then our files as they are, and their checksums. What others wrote is named with its address and not copied: it is theirs."""
    record, folder = Path(record).resolve(), Path(folder).resolve()
    out = folder/"repository"
    shutil.rmtree(out, ignore_errors=True)
    usual = shutil.ignore_patterns("*.zip", "*.pdf", "*preprint.tex", "__pycache__", "*.pyc", "*.fits*", "measured_*", "*.part", "words.put_aside.json", "again.json")

    def leave(where, names):
        """The light curves stay where they came from (data.json names them), and the paper may lie inside of the record."""
        return usual(where, names) | {n for n in names if (Path(where)/n).resolve() == folder or Path(where).resolve() == record and n in ("data", "logs", "prior", "star", "answers") or Path(where).resolve() == record/"followup" and not n.startswith("curve_") and n != Path(verdict.speeds.FILE).name}
    shutil.copytree(record, out/"record", ignore=leave)
    (out/"paper").mkdir()
    for n in ("paper.pdf", "paper.tex", "references.bib"):
        shutil.copyfile(folder/n, out/"paper"/n)
    shutil.copytree(folder/"figures", out/"paper/figures")
    shutil.copyfile(folder/"README.md", out/"README.md")
    programs(out/"program")
    theirs = [p for p in sorted((record/"followup").glob("*")) if p.is_file() and not p.name.startswith("curve_") and re.match(r"\d+_", p.name)] if (record/"followup").is_dir() else []
    if theirs:
        (out/"record/followup").mkdir(exist_ok=True)
        with (out/"record/followup/not_copied.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["file", "bytes", "sha256", "address"])
            w.writerows([p.name, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest(), f"https://exofop.ipac.caltech.edu/tess/get_file.php?id={p.name.split('_')[0]}"] for p in theirs)
    if (HERE.parents[1]/"RECORD.md").is_file():
        shutil.copyfile(HERE.parents[1]/"RECORD.md", out/"record/README.md")
    searched = search_page(record)
    if searched:
        (out/"record/EARLIER_WORK.md").write_text(searched)
    title = (folder/"README.md").read_text().splitlines()[0][2:]
    words = json.loads((record/"words.json").read_text()) if (record/"words.json").is_file() else {}
    (out/"result.json").write_text(json.dumps(result(record, title, words.get("repository")), indent=1, ensure_ascii=False)+"\n")
    given, family = AUTHOR["name"].rsplit(" ", 1)
    (out/"CITATION.cff").write_text(f"cff-version: 1.2.0\nmessage: If you use this, please cite it.\ntitle: {json.dumps(title, ensure_ascii=False)}\nauthors:\n  - family-names: {family}\n    given-names: {given}\n    orcid: https://orcid.org/{AUTHOR['orcid']}\nlicense: CC-BY-4.0\n")
    files = sorted(p for p in out.rglob("*") if p.is_file())
    for p in files:
        need(p.stat().st_size < 100_000_000, f"{p.name} is larger than GitHub takes")
    (out/"SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out)}\n" for p in files))
    return out, len(files), sum(p.stat().st_size for p in files)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("record", type=Path)
    ap.add_argument("words", type=Path)
    ap.add_argument("folder", type=Path)
    a = ap.parse_args()
    try:
        wrong, look = build(a.record, a.words, a.folder)
        print(f"{len(wrong)} THINGS TO MEND" if wrong else "CLEAN")
        for x in dict.fromkeys(wrong):
            print("  "+x[:300])
        for x in look:
            print("  look: "+x[:300])
        if wrong:    # an older repository would say something else than the record now does
            shutil.rmtree(a.folder/"repository", ignore_errors=True)
        else:
            out, n, size = repository(a.record, a.folder)
            print(f"  {out}: {n} files, {size/1e6:.0f} MB. Nothing was uploaded")
        return int(bool(wrong))
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
