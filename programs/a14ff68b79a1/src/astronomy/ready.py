"""What is ready to go out? One table with the state of every planet, from the first odds to the batch it went out with. Only programs write it.

  tools/ready scan QUEUE FOLDER ... [--exams FILE]   reads the folders of tools/many --bulk and asks every gate again. QUEUE/queue.csv is the table
  tools/ready needs QUEUE FILE.md                    the planets that a list calls "CLOSE LOOK before any claim" wait until somebody has looked
  tools/ready look QUEUE SIGNAL yes|no BY WORDS      a look is recorded: who looked, and what was seen
  tools/ready show QUEUE [STATE]

The gates, in this order. A planet is READY only if every one of them is there and says OK; a gate that is missing is a planet that waits, never one that passed.
  odds            the odds were worked out, and every rule that decides holds, asked again now
  second opinion  both programs settle the period, and the corrected chance that it is wrong is below 1 per cent
  earlier work    the search was complete, was made after the last measurement and with this planet's own period, and nobody has settled it
  close look      not on the list, or somebody has looked and said yes. A planet whose listed period was corrected is on the list by itself
  uploads         images must be authorised, other uploads excluded (volume.alone)
  exam            an exam with planted planets that was passed covers this light, this star and this size. exams.json says which (`covers`): a new exam is a new line there
Afterwards: READY, IN REPOSITORY (tools/findings put), IN BATCH N (tools/findings batch), PUBLISHED (its batch has a DOI), WITHDRAWN. These follow from the log of the repository of findings and stand in no second place.
"""
import argparse
import csv
import datetime
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import bulk
import issues
import prior
import starfolder as sf
import verdict
import volume

GATES = ("odds", "second opinion", "earlier work", "close look", "uploads", "exam")
OK, NO, MISSING = "OK", "NO", "MISSING"
LOOKS, TABLE, STATE = "looks.jsonl", "queue.csv", "queue.json"
SAME = .001    # two periods are one if they agree to this part: the search for earlier work compares them so (prior.said_period)
FRESH_HOURS = 24    # default of prior.py: at put, a search older than this is asked again


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_utc(ts):
    if not ts:
        return None
    try:
        return datetime.datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except ValueError:
        return None


def looks(queue):
    """{signal: dict(needs=why, needs_at=..., answer=..., by=..., words=..., at=..., seq=...)}"""
    out, p = {}, Path(queue)/LOOKS
    for seq, line in enumerate(p.read_text().splitlines() if p.is_file() else ()):
        if not line.strip():
            continue
        x = json.loads(line)
        at = x.get("at") or ""
        if x["what"] == "needs":    # asked for once more after a look: the look is out of date
            out[x["signal"]] = dict(needs=x["why"], needs_at=at, at=at, seq=seq)
        else:
            out.setdefault(x["signal"], dict(needs="somebody looked by himself", needs_at="")).update(answer=x["answer"], by=x["by"], words=x["words"], at=at, seq=seq)
    return out


def write_look(queue, **row):
    Path(queue).mkdir(parents=True, exist_ok=True)
    with (Path(queue)/LOOKS).open("a") as f:
        f.write(json.dumps(dict(at=now(), **row), ensure_ascii=False)+"\n")


def named(text):
    """Every signal that a text names. TOI-7698.01-.03 are three."""
    out = []
    for m in re.finditer(r"\b(TOI-|KOI-|TIC |EPIC )(\d+)\.(\d\d)(?:\s?-\s?\.(\d\d))?", text):
        out += [f"{m[1]}{m[2]}.{k:02d}" for k in range(int(m[3]), int(m[4] or m[3])+1)]
    return list(dict.fromkeys(out))


def needs(queue, page):
    """Takes the list from the paragraph of a page that begins with CLOSE LOOK, with the words that stand beside each name."""
    text = Path(page).read_text()
    some = [x for x in re.split(r"\n(?=- |\n|#)", text) if re.search(r"CLOSE LOOK\b", x[:40])]
    need(some, f"no paragraph of {page} begins with CLOSE LOOK")
    have, new = looks(queue), []
    for x in some:
        for s in named(x):
            why = re.search(re.escape(s.split(".")[0])+r"\.[\d.\-]+ \(([^)]*)\)", x)
            if s not in have:
                write_look(queue, what="needs", signal=s, why=why[1] if why else "on the list of close looks")
                new.append(s)
    return new


# ---------------------------------------------------------------- the gates
def covers(exam, kind, line, star, size, tmag, tic=None, record=None, cat=None, identity=None, curves=None, number=None, period=None):
    """Why this exam does not cover the signal, or nothing. Uses the single shared function bulk.exam_cover()."""
    if record is not None:
        if kind in ("K2+TESS", "Kepler+TESS") and exam.get("telescope") in ("Kepler", "K2"):
            state, reason = bulk.alone_exam_status(Path(record).name, number, record=record)
            if state == "WAITS":
                return reason
        return bulk.exam_cover(exam, record, curves=curves, star=star, identity=identity, cat=cat, size=size, period=period, line=line, number=number, check_size=True)
    # Unit-test call without a record folder on disk
    ident = dict(identity or {})
    if tmag is not None and "tess_mag" not in ident:
        ident["tess_mag"] = tmag
    cat_d = dict(cat or {})
    if tic is not None and "tic" not in cat_d:
        cat_d["tic"] = dict(star=tic)
    if curves is None and isinstance(kind, str):
        # Synthetic string-only call: map only exact canonical light labels, no fallback
        if exam.get("state") != "passed":
            return f"{exam['name']} was not passed yet"
        if kind not in (exam.get("light") or ()):
            return f"its light is of the kind {kind}, and {exam['name']} was held on {', '.join(exam.get('light') or ())}"
        return bulk.star_unlike_exam(exam, star=star, identity=ident, cat=cat_d, size=size, period=period, check_size=True)
    return bulk.exam_cover(exam, None, curves=curves, star=star, identity=ident, cat=cat_d, size=size, period=period, line=line, check_size=True)


def _resolve_look(looked, aliases):
    """Pick the most recent look entry across all aliases of a signal by (timestamp, sequence)."""
    found = [looked[a] for a in dict.fromkeys(aliases) if a in looked]
    if not found:
        return None
    latest = max(found, key=lambda v: (v.get("at") or "", v.get("seq", -1)))
    return latest


def _same_signal_period(p_hit, own_p, period_err=None):
    """True when two periods on the same star agree within the relative tolerance or five times the period error."""
    if not p_hit or not own_p or p_hit <= 0 or own_p <= 0:
        return False
    return abs(p_hit-own_p) <= max(SAME*own_p, 5.0*(period_err or 0.0))


def _zenodo_ids(text):
    return set(re.findall(r"(?:zenodo\.|records/)(\d+)", str(text or "")))


def _addresses(own_address):
    """One address or several (a repository that was renamed has its old ones too, findings.addresses)."""
    return [str(u) for u in ([own_address] if isinstance(own_address, str) else own_address or ()) if u]


def _is_repo_own(text, item_id, own_address=None, own_dois=()):
    """True when a URL, DOI or Zenodo record id belongs to this findings repository or its own published log."""
    low = str(text or "").lower()
    if any(u.rstrip("/").lower() in low for u in _addresses(own_address)):
        return True
    dois_l = {str(d).removeprefix("https://doi.org/").strip().lower() for d in (own_dois or ()) if d}
    if dois_l and any(d in low for d in dois_l):
        return True
    own_zids = {z for d in dois_l for z in _zenodo_ids(d)}
    item_zids = _zenodo_ids(text) | ({str(item_id)} if str(item_id or "").isdigit() else _zenodo_ids(item_id))
    return bool(own_zids and (item_zids & own_zids))


def _hit_periods(h):
    out = []
    if isinstance(h.get("period"), (int, float)) and not isinstance(h.get("period"), bool) and h["period"] > 0:
        out.append(float(h["period"]))
    for m in re.findall(r"gives ([\d.]+) days", str(h.get("how") or "")):
        v = float(m)
        if v > 0:
            out.append(v)
    return out


def _own_prior_outside(p, own_p, period_err=None, own_address=None, own_dois=()):
    """(matched, unclear): own earlier publications outside this findings repository.
    matched: same star and same period within errors (stops as not new).
    unclear: names the star and gives no period (holds for a look by a person)."""
    if not p or not own_p:
        return [], []
    hits = p.get("hits") or []
    matched, unclear = [], []
    for e in p.get("own_earlier") or []:
        ref = " ".join(str(e.get(k) or "") for k in ("url", "doi", "id"))
        if _is_repo_own(ref, e.get("id"), own_address, own_dois):
            continue
        periods = [float(q) for q in (e.get("periods") or []) if isinstance(q, (int, float)) and not isinstance(q, bool) and q > 0]
        if isinstance(e.get("period"), (int, float)) and not isinstance(e.get("period"), bool) and e["period"] > 0:
            periods.append(float(e["period"]))
        e_id = str(e.get("id") or "")
        e_title = " ".join(str(e.get("title") or "").lower().split())
        for h in hits:
            if not h.get("own_work"):
                continue
            h_ref = " ".join(str(h.get(k) or "") for k in ("doi", "url", "id", "title"))
            h_title = " ".join(str(h.get("title") or "").lower().split())
            if (e_id and (e_id in _zenodo_ids(h_ref) or e_id == str(h.get("id") or ""))) or (e_title and h_title == e_title):
                periods.extend(_hit_periods(h))
        label_ = e.get("doi") or e.get("title") or e_id or "own deposit"
        if not periods:
            unclear.append(label_)
        elif any(_same_signal_period(q, own_p, period_err) for q in periods):
            matched.append(label_)
    if matched:
        return matched, unclear
    for h in hits:
        if h.get("own_work"):
            ref = " ".join(str(h.get(k) or "") for k in ("url", "doi", "id"))
            if _is_repo_own(ref, h.get("id"), own_address, own_dois):
                continue
            ps = _hit_periods(h)
            label_ = h.get("doi") or h.get("url") or h.get("id") or "own work"
            if not ps:
                unclear.append(label_)
            elif any(_same_signal_period(q, own_p, period_err) for q in ps):
                matched.append(label_)
    return matched, unclear


def _own_works_with_repo(own_address=None, own_dois=()):
    ids, urls = prior.own_works()
    ids, urls = set(ids), set(urls)
    urls.update(u.rstrip("/") for u in _addresses(own_address))
    for d in own_dois or ():
        ds = str(d).removeprefix("https://doi.org/").strip()
        if ds:
            urls.add(ds)
            urls.add("https://doi.org/" + ds)
            ids |= _zenodo_ids(ds)
    return (ids, urls)


def _unread_foreign(p, own_address=None, own_dois=()):
    """Unread works in prior.to_read (rank 0 or 1) that are not our own earlier work or this findings repository."""
    if not p:
        return []
    own_titles = {" ".join(str(e.get("title") or "").lower().split()) for e in p.get("own_earlier") or [] if e.get("title")}
    own_ids = {str(e.get("id") or "") for e in p.get("own_earlier") or [] if e.get("id")}
    own_ids |= {m for h in p.get("hits") or [] if h.get("own_work") for m in _zenodo_ids(" ".join(str(h.get(k) or "") for k in ("doi", "url", "id", "title")))}
    own_urls = {str(h.get("url") or "").lower() for h in p.get("hits") or [] if h.get("own_work") and h.get("url")}
    out = []
    for item in p.get("to_read") or []:
        if item.get("rank") not in (0, 1):
            continue
        title_l = " ".join(str(item.get("title") or "").lower().split())
        url_l = str(item.get("url") or "").lower()
        item_ref = f"{item.get('id') or ''} {item.get('url') or ''} {item.get('title') or ''}"
        if _is_repo_own(item_ref, item.get("id"), own_address, own_dois):
            continue
        item_ids = _zenodo_ids(item_ref)
        if title_l and title_l in own_titles:
            continue
        if item_ids and (item_ids & own_ids or any(abs(int(a)-int(b)) <= 1 for a in item_ids for b in own_ids if a.isdigit() and b.isdigit() and len(a) >= 5 and len(b) >= 5)):
            continue
        if url_l and url_l in own_urls:
            continue
        out.append(item)
    return out


def _same_signal_or_alias(p_hit, own_p, period_err=None):
    """True when two periods agree at P, P/2, or 2P within tolerance."""
    if not p_hit or not own_p or p_hit <= 0 or own_p <= 0:
        return False
    return any(_same_signal_period(p_hit, own_p*r, (period_err or 0.)*r) for r in (1., .5, 2.))


def _claimed_for_signal(priors, own_p, period_err=None, own_address=None, own_dois=()):
    """Foreign CLAIMED findings (validated/confirmed deposits, repos, Skydex pages, papers) matching this signal at P, P/2, or 2P."""
    out = []
    for q in priors:
        for c in q.get("claimed") or []:
            ref = " ".join(str(c.get(k) or "") for k in ("url", "id", "title", "where"))
            if _is_repo_own(ref, c.get("id"), own_address, own_dois):
                continue
            p_hit = c.get("period")
            if p_hit is None or not own_p or _same_signal_or_alias(p_hit, own_p, period_err):
                out.append(c)
    return out


def _unanswered_against(priors, n, own_p, period_err, v_rules):
    """AGAINST findings not answered by a holding rule in verdict.json. Computed from the record alone; nobody ticks anything."""
    rule_states = {r["rule"]: r["state"] for r in (v_rules or [])}
    out = []
    for q in priors:
        for a in q.get("against") or []:
            # On multi-signal stars, skip an AGAINST item that belongs exclusively to a different period/planet
            p_hit = a.get("period")
            if p_hit is not None and own_p and not _same_signal_or_alias(p_hit, own_p, period_err):
                continue
            rules = a.get("answered_rule")
            if isinstance(rules, str):
                rules = [rules]
            if not a.get("answered_by") or not rules:
                why = a.get("unanswered_reason") or "no check in the record answers it"
                where = a.get("where") or [a.get("source_name") or a.get("source") or "source"]
                out.append(f"{a.get('words') or a.get('category')} ({where[0]}) — {why}")
                continue
            bad = [rn for rn in rules if rule_states.get(rn) != verdict.YES]
            if bad:
                where = a.get("where") or [a.get("source_name") or a.get("source") or "source"]
                detail = "; ".join(f"{rn}: {rule_states.get(rn, 'MISSING').lower()}" for rn in bad)
                out.append(f"{a.get('words') or a.get('category')} ({where[0]}) — {detail}")
    return out


def _check_prior(p, who, own, measured):
    """Validate one prior.json dict against who, period and measurement timestamp. Returns (state, why) or None if clean."""
    if not p or not own:
        return MISSING, "no search"
    p_star = p.get("star") or {}
    if not (p_star.get("name") or p_star.get("tic")):
        return MISSING, "the search does not name the star"
    wrong_star = (who.get("tic") and p_star.get("tic") and str(p_star["tic"]) != str(who["tic"])) or (who.get("name") and p_star.get("name") and p_star["name"] != who["name"] and p_star["name"] not in sf.all_names(who))
    if wrong_star:
        return MISSING, f"the search is for {p_star.get('name') or p_star.get('tic')}, not {who.get('name')}"
    if not any(abs(q/own-1) < SAME for q in p_star.get("periods") or [] if q):
        return MISSING, f"the search did not know the period {own:.5f}"
    if not measured or (p.get("made_utc") or "") < measured:
        return MISSING, f"the search of {(p.get('made_utc') or '')[:16]} is older than the measurement"
    if p.get("code") == 3:
        return NO, "somebody has settled it"
    if not p.get("sources") or p.get("code") not in (0, 2):
        return MISSING, "the search has no sources or an unknown state"
    missing_req = verdict.unheard(p)-verdict.SPECTRA
    if missing_req:
        return MISSING, "no full answer from "+", ".join(sorted(missing_req))
    if p.get("code") != 0 and not verdict.searched_sources(p):
        return MISSING, "no full answer from required sources"
    return None


def gates(record, n, line, looked, exams, own_address=None, own_dois=()):
    """({gate: (state, why)}, the record that may go out, the exam that covers it)"""
    record, out = Path(record), {}
    read = verdict.read
    from_, _, alone = volume.basis(record, n) if (record/"verdict.json").is_file() and n in read(record/"verdict.json")["signals"] else (record, None, dict(state="NO VERDICT"))
    planet = read(from_/f"planet_{n}.json")
    odds, odds_why, _ = verdict.odds_record(from_, n)
    who = read(record/"identity.json") or {}
    own = verdict.number(planet, "period")
    p_entry = ((planet or {}).get("values") or {}).get("period") or {}
    period_err = max(p_entry.get("err_plus") or 0., p_entry.get("err_minus") or 0.)
    measured_at = lambda folder: max([x.get("at") or "" for k, x in (read(folder/"steps.json") or {}).items() if k == f"measure {n}"] or [""])
    measured = max(measured_at(record), measured_at(from_))
    fpp_at = max([x.get("at") or "" for k, x in (read(from_/"steps.json") or {}).items() if k == f"fpp {n}"] or [""])
    # ---- odds
    j = None
    if not planet or not odds:
        out["odds"] = MISSING, (odds_why[0] if (planet and odds_why) else "no measurement or no odds")
    elif fpp_at and measured_at(from_) and fpp_at < measured_at(from_):
        out["odds"] = MISSING, f"the odds of {fpp_at[:16]} are older than the measurement"
    else:
        try:
            j = verdict.judge(**verdict.inputs(from_, n))
        except ValueError as exc:    # an input is missing: this star waits, the others are looked at
            out["odds"] = MISSING, str(exc)[:200]
    if j:
        bad = [r for r in j["rules"] if r.get("decides", True) and r["state"] != verdict.YES and not r["rule"].startswith(bulk.LATER)]    # what the search for earlier work can say has a gate of its own
        out["odds"] = (NO if any(r["state"] == verdict.NO for r in bad) else MISSING, "; ".join(f"{r['rule']}: {r['state'].lower()}" for r in bad)[:200]) if bad else (OK, f"FPP {j['odds']['used']:.2g}")
    # ---- second opinion
    s = ((read(record/"settle.json") or {}).get("signals") or {}).get(n)
    if not s or s.get("error") is None or s.get("agreed") is None or s.get("period") is None:
        out["second opinion"] = MISSING, "the light was not asked by both programs" if not s or s.get("state") in ("SETTLED", "CORRECTED") else f"the light says {s['state']}"
    elif s["state"] not in ("SETTLED", "CORRECTED") or not s["agreed"] or s["error"] >= verdict.PERIOD:
        out["second opinion"] = NO, f"{s['state']}, chance of a wrong period {s['error']:.2g}, the second program {'agrees' if s['agreed'] else 'does not settle it'}"
    elif own and abs(s["period"]/own-1) >= SAME:
        out["second opinion"] = MISSING, f"settled period {s['period']:.5f} does not match measured {own:.5f}"
    else:
        out["second opinion"] = OK, f"both programs, chance of a wrong period {s['error']:.2g}"
    # ---- look resolution (needed for both earlier work to_read and close look)
    aliases = [line["signal"], *(f"{a}.{n}" for a in sf.all_names(who)), *(f"{sp}.{n}" for a in sf.all_names(who)[:6] for sp in sf.spellings(a))]
    x = _resolve_look(looked, aliases)
    # ---- earlier work (single whitelist gate: today's bundle/shelf covered, needs_open empty, status 'none' or verified 'doubted')
    p, p_from = read(record/"prior.json"), read(from_/"prior.json") if from_ != record else None
    priors = [q for q in (p, p_from) if q]
    false_alarm = next((r for r in (j or {}).get("rules", []) if r.get("decides", True) and r["rule"].startswith("nobody has shown") and r["state"] == verdict.NO), None)
    other_odds = next((r for r in (j or {}).get("rules", []) if r.get("decides", True) and r["rule"].startswith("others' refereed odds") and r["state"] != verdict.YES), None)
    prior_err = _check_prior(p, who, own, measured) or (from_ != record and _check_prior(p_from, who, own, measured))
    own_pairs = [_own_prior_outside(q, own, period_err, own_address, own_dois) for q in priors]
    mine_earlier = [m for m_list, _ in own_pairs for m in m_list]
    mine_unclear = [u for _, u_list in own_pairs for u in u_list]
    unread = [u for q in priors for u in _unread_foreign(q, own_address, own_dois)]
    claimed = _claimed_for_signal(priors, own, period_err, own_address, own_dois)
    v_disk = ((read(from_/"verdict.json") or {}).get("signals") or {}).get(n)
    v_rules = (j or v_disk or {}).get("rules") or []
    unanswered_ag = _unanswered_against(priors, n, own, period_err, v_rules)
    works = _own_works_with_repo(own_address, own_dois)
    g_state, g_why, _ = prior.earlier_gate(record, n, from_=from_, judged=j, works=works)
    prior_latest = max((q.get("made_utc") or "" for q in priors), default="")
    fresh_yes = bool(x and x.get("answer") == "yes" and (x.get("at") or "") >= prior_latest)
    if prior_err and prior_err[0] == NO:
        out["earlier work"] = prior_err
    elif false_alarm:
        out["earlier work"] = NO, false_alarm["why"]
    elif claimed:
        c0 = claimed[0]
        where = " · ".join(str(v) for v in (c0.get("where"), c0.get("when"), c0.get("url")) if v)
        out["earlier work"] = NO, f"claimed as validated/confirmed ({len(claimed)}): {c0.get('title') or c0.get('words') or 'claim'} [{where}]"[:240]
    elif unanswered_ag:
        out["earlier work"] = NO, f"unanswered word against ({len(unanswered_ag)}): {unanswered_ag[0]}"[:240]
    elif mine_earlier:
        out["earlier work"] = NO, f"published by the person earlier (not new): {', '.join(dict.fromkeys(mine_earlier))[:160]}"
    elif g_state == "STOPPED":
        out["earlier work"] = NO, g_why
    elif prior_err:
        out["earlier work"] = prior_err
    elif mine_unclear and not fresh_yes:
        out["earlier work"] = MISSING, f"own earlier deposit gives no period (needs a look): {', '.join(dict.fromkeys(mine_unclear))[:140]}"
    elif g_state == "WAITS":
        out["earlier work"] = MISSING, g_why
    elif other_odds:
        out["earlier work"] = MISSING, other_odds["why"]
    elif unread and not fresh_yes:
        out["earlier work"] = MISSING, f"unread earlier work ({len(unread)}): {str(unread[0].get('title') or unread[0].get('id') or '')[:120]}"
    elif g_state == "OK":
        out["earlier work"] = OK, f"{len(verdict.searched_sources(p))} sources, {g_why} on {p['made_utc'][:10]}"
    else:
        out["earlier work"] = NO, f"unexpected earlier gate state {g_state!r}"
    # ---- close look (+ tools/todo --stars open issues gate)
    rec_answers = ((read(record/"issues.json") or {}).get("answers") or {}) if from_ != record else {}
    rec_answered = {k for k, v in rec_answers.items() if issues.closed(v)}
    open_iss = [i for i in issues.open_ones(from_) if i["signal"] in (None, n) and not i["kind"].startswith("steps") and i["id"] not in rec_answered]
    if x and x.get("answer") == "yes" and measured and (x.get("at") or "") < measured:
        x = dict(needs=f"a close look of {x['at'][:10]} is older than the measurement ({measured[:10]})")
    if not x and s and s.get("state") == "CORRECTED":
        x = dict(needs=f"the listed period was corrected from {s.get('listed_period') or 'none'} to {s['period']:.6f} days")
    pw = bulk.pixels_word(planet) if planet else None
    if not x and planet and (pw is None or pw.startswith("DIFFERS")):
        x = dict(needs=f"pixel check requires close look: {pw or 'no pixel check in record'}")
    if x and x.get("answer") == "no":
        out["close look"] = NO, f"{x['by']}, {x['at'][:10]}: {x['words']}"
    elif open_iss:
        out["close look"] = MISSING, f"open issue (tools/todo): {open_iss[0]['kind']}: {open_iss[0]['what']}"[:200]
    else:
        out["close look"] = (OK, "not on the list") if not x else (MISSING, x["needs"]) if not x.get("answer") else (OK, f"{x['by']}, {x['at'][:10]}: {x['words']}")
    # ---- uploads
    bad = sf.uploads(from_, [n]) if planet else ["not measured"]
    out["uploads"] = (MISSING, "whether it holds without the uploads of others was not asked") if alone["state"] == "NOT ASKED" else (NO, f"without the uploads of others the rules say {alone['state'].lower()}") if alone["state"] not in volume.FREE else (NO, "; ".join(bad)[:200]) if bad else (OK, "verified images" if (odds or {}).get("image_sources") else alone["state"].lower())
    # ---- exam (single shared positive-table function bulk.exam_cover)
    star = read(from_/"star.json")
    cat = read(record/"catalogues.json") or {}
    exam, exam_why = bulk.covering_exam(record, exams=exams, line=line, number=n, period=own, size=verdict.number(planet, "planet_radius"), check_size=True, star=star, identity=who, cat=cat)
    out["exam"] = (OK, exam["name"]) if exam else (MISSING, exam_why)    # another exam may come
    return out, from_, exam


def state_of(got):
    """The first gate that is not OK gives the state."""
    for g in GATES:
        s, why = got.get(g, (MISSING, "never asked"))
        if s != OK:
            return ("WAITS: " if s == MISSING else "STOPPED: ")+g, why
    return "READY", ""


def in_public(repository):
    """({planet_name: (state, folder)}, {tic_str: [(period_days, state, folder)]}) of logged stars in the findings repository."""
    import findings as fi
    if not repository or not (Path(repository)/fi.LOG).is_file():
        return {}, {}
    book = fi.log(repository)
    logged = {r["star"] for r in book if r.get("what") in ("added", "replaced", "withdrawn")}
    doi = {r["star"] for r in book if r["what"] == "published" and r.get("doi")}
    by_name, by_tic = {}, {}
    for r in fi.everything(repository):
        if Path(r["folder"]).name not in logged:
            continue    # unlogged folder from an interrupted add is not in the repository yet
        val = ("WITHDRAWN" if r["status"] == "withdrawn" else "PUBLISHED" if r["batch"] in doi else f"IN BATCH {int(r['batch'].split('-')[-1])}" if r["batch"] else "IN REPOSITORY", f"stars/{Path(r['folder']).name}")
        by_name[r["planet"]] = val
        if r.get("tic") and r.get("period_days"):
            by_tic.setdefault(str(r["tic"]), []).append((r["period_days"], *val))
    return by_name, by_tic


def scan(queue, folders=(), exams=None, repository=None):
    """The whole table, made anew from the files. folders: added to those that the queue knows."""
    queue = Path(queue)
    queue.mkdir(parents=True, exist_ok=True)
    old = verdict.read(queue/STATE) or {}
    folders = list(dict.fromkeys([*(old.get("folders") or []), *(str(Path(f).resolve()) for f in folders)]))
    repository = str(Path(repository).resolve()) if repository else old.get("repository")
    exams = exams or old.get("exams")
    exams_ = json.loads(Path(exams or HERE/"exams.json").read_text())
    own_address = ()
    own_dois = set()
    if repository:
        import findings as fi
        own_address = fi.addresses(verdict.read(Path(repository)/fi.ABOUT) or {})
        if (Path(repository)/fi.LOG).is_file():
            own_dois = {r["doi"] for r in fi.log(repository) if r.get("what") == "published" and r.get("doi")}
    looked, (there, by_tic), rows, lines = looks(queue), in_public(repository), [], {}
    for f in folders:
        for x in bulk.last_lines(f).values():
            lines[x["signal"]] = f, x    # the last folder that has a signal counts
    for signal, (f, x) in sorted(lines.items(), key=lambda t: volume.natural(t[0])):
        record, n = volume.place(f, x["star"]), x.get("number")
        if not n or x.get("end") in ("ERROR", "WAITS") or (x.get("end") == "STOPPED" and x.get("stage") not in ("earlier",)):    # it never came to the odds cleanly
            continue
        got, from_, exam = gates(record, n, x, looked, exams_, own_address=own_address, own_dois=own_dois) if (record/f"planet_{n}.json").is_file() else ({}, record, None)
        state, why = state_of(got)
        who = verdict.read(record/"identity.json") or {}
        name = f"{who.get('name')}.{n}"
        own_p = verdict.number(verdict.read(from_/f"planet_{n}.json"), "period")
        hit = there.get(name)
        if not hit and who.get("tic") and own_p:
            hit = next(((st, fl) for p_, st, fl in by_tic.get(str(who["tic"]), ()) if p_ and abs(p_/own_p-1) < SAME), None)
        if hit:
            now_, why_ = hit
            why = why_ if state == "READY" or now_ == "WITHDRAWN" else f"{why_}. BUT TODAY {state}: {why}"    # something came to light after it went out
            state = now_
        rows.append(dict(signal=signal, star=x["star"], number=n, state=state, why=why, record=str(record), goes_out_from=str(from_), covered_by=(exam or {}).get("name"), corrected=(((verdict.read(record/"settle.json") or {}).get("signals") or {}).get(n) or {}).get("state") == "CORRECTED", planet=name, **{g.replace(" ", "_"): ": ".join(got.get(g, (MISSING, "never asked"))) for g in GATES}))
    sf.dump(queue/STATE, dict(what_this_is="The state of every planet, made by tools/ready from the records, the looks, exams.json and the log of the repository. Do not edit it: the next scan writes it anew.", at=now(), folders=folders, repository=repository, exams=str(Path(exams).resolve()) if exams else None, signals=rows))
    with (queue/TABLE).open("w", newline="") as f_:
        w = csv.DictWriter(f_, ["signal", "state", "why", *(g.replace(" ", "_") for g in GATES), "record"], lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return rows


def count(rows):
    out = {}
    for r in rows:
        out[r["state"]] = out.get(r["state"], 0)+1
    return sorted(out.items(), key=lambda x: -x[1])


# ---------------------------------------------------------------- into the repository
def versions_of(folder, record):
    """The versions of the programs that made the numbers: the run writes them beside its records (VERSION: one commit in each line, first the one that measured, then, if it was another, the one of the odds), or the record itself says it (done.json)."""
    p = Path(folder)/"VERSION"
    some = p.read_text().split() if p.is_file() else [x for x in [(verdict.read(Path(record)/"done.json") or {}).get("repo")] if x]
    need(some, f"nobody says which version of the programs measured {Path(record).name}: {folder}/VERSION is missing")
    return list(dict.fromkeys(some))


def retry_silent_optional(record, from_, star, call=subprocess.run):
    """Ask prior once more when the star is made ready for release and an optional source was silent.
    Marks release_retried on prior.json so it never asks more than once per record.
    Never reads stale out_dir/prior.json on failure, never downgrades complete code=0 to code=2,
    and forwards period:err and --depth matching pipe.py. Returns True if retried."""
    record, from_ = Path(record), Path(from_)
    prior_p = from_/"prior.json"
    prior_j = verdict.read(prior_p)
    if not prior_j or prior_j.get("release_retried") or not verdict.silent_optional(prior_j)[0]:
        return False
    who = verdict.read(from_/"identity.json") or verdict.read(record/"identity.json") or {}
    label = who.get("name") or (f"TIC {who['tic']}" if who.get("tic") else star)
    # Build period:err and --depth from planet_*.json (matching pipe.py:242-244), plus any extra periods in prior.json
    p_args, depths, seen_p = [], [], []
    for pf in sorted(from_.glob("planet_*.json")):
        if not re.fullmatch(r"planet_\d+\.json", pf.name):
            continue
        pl = verdict.read(pf) or {}
        vals = pl.get("values") or {}
        per = verdict.number(pl, "period")
        if per:
            seen_p.append(per)
            pe = vals.get("period") or {}
            off = max([abs(v) for v in (pe.get("err_plus"), pe.get("err_minus")) if v] or [0])
            p_args.append(f"{per}:{off}" if off else str(per))
        dep = verdict.number(pl, "depth")
        if dep and dep > 0:
            depths.append(dep)
    for p in (prior_j.get("star") or {}).get("periods") or []:
        if p and not any(abs(p - s) < 1e-6 for s in seen_p):
            p_args.append(str(p))
    out_dir = from_/"prior"
    fresh_p = out_dir/"prior.json"
    fresh_p.unlink(missing_ok=True)    # never read a stale prior.json if the retry fails or times out
    cmd = [sys.executable, "-B", str(HERE/"prior.py"), "--out", str(out_dir),
           *(x for p in p_args for x in ("--period", str(p))),
           *(["--depth", str(min(depths))] if depths else []),
           str(label)]
    res = None
    try:
        res = call(cmd, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError):
        res = None
    rc = getattr(res, "returncode", None) if res is not None else None
    cand = verdict.read(fresh_p) if rc in (0, 2, 3) and fresh_p.is_file() else None
    adopt = bool(cand and cand.get("sources") and (
        cand.get("code") == 3
        or cand.get("code") == 0
        or prior_j.get("code") != 0
    ))
    updated = cand if adopt else None
    final = dict(updated or prior_j, release_retried=now())
    sf.dump(prior_p, final)
    if record.resolve() != from_.resolve() and (record/"prior.json").is_file():
        sf.dump(record/"prior.json", final)
    if updated:
        for folder_ in list(dict.fromkeys([from_, record])):
            if (folder_/"verdict.json").is_file():
                verdict.record(folder_)
    return True


def put(queue, repository, commit=False, say=print, fresh_hours=FRESH_HOURS, call=subprocess.run):
    """Every READY planet into the repository, star by star. Each is asked again at this very moment: the table may be a day old. [(star, what became of it)]"""
    import findings as fi
    queue, folder = Path(queue), fi.here(repository)
    known = verdict.read(queue/STATE) or {}
    need(known.get("signals"), "tools/ready scan first")
    rows = scan(queue, repository=folder, exams=known.get("exams"))
    by, out, exams = {}, [], json.loads(Path(known.get("exams") or HERE/"exams.json").read_text())
    for r in rows:
        if r["state"] == "READY":
            by.setdefault((r["star"], r["goes_out_from"]), []).append(r)
    at = fi.in_batch(folder)
    cached, lines_by = {s.name: fi.rows_of(s, at.get(s.name)) for s in fi.stars(folder)}, {}
    flat = lambda: [r for k in sorted(cached) for r in cached[k]]
    now_dt = datetime.datetime.now(datetime.timezone.utc)
    looks_map = None
    own_addr = fi.addresses(verdict.read(folder/fi.ABOUT) or {})
    own_dois = {r["doi"] for r in fi.log(folder) if r.get("what") == "published" and r.get("doi")}
    for (star, from_), some in by.items():
        if fresh_hours is not None:
            prior_folders = list(dict.fromkeys([Path(some[0]["record"]), Path(from_)]))
            stale = any((p_dt := _parse_utc((verdict.read(pf/"prior.json") or {}).get("made_utc"))) is None or (now_dt-p_dt).total_seconds() > fresh_hours*3600 for pf in prior_folders)
            if stale:
                out.append((star, f"LEFT OUT the search for earlier work is older than {fresh_hours} hours: ask again"))
                continue
        if retry_silent_optional(some[0]["record"], from_, star, call=call):
            updated_p = verdict.read(Path(from_)/"prior.json") or {}
            if updated_p.get("code") == 3:
                out.append((star, "LEFT OUT somebody has settled it"))
                continue
            if looks_map is None:
                looks_map = looks(queue)
            rec_p = Path(some[0]["record"])
            base = next((p for p in (rec_p.parent, rec_p.parent.parent) if (p/"bulk.jsonl").is_file()), None)
            lines = lines_by.setdefault(base, bulk.last_lines(base)) if base else {}
            blocked = None
            for x in some:
                line = lines.get(x["signal"])
                if not line:
                    continue
                g, _, _ = gates(rec_p, x["number"], line, looks_map, exams, own_address=own_addr, own_dois=own_dois)
                st, why = state_of(g)
                if st != "READY":
                    blocked = dict(state=st, why=why)
                    break
            if blocked:
                out.append((star, f"LEFT OUT {blocked['why']}"))
                continue
        try:
            title, said = one(folder, some, exams, lines_by=lines_by)
        except ValueError as exc:    # one star that is not ready does not stop the others
            out.append((star, f"LEFT OUT {str(exc)[:300]}"))
            continue
        out.append((star, said))
        if said != "the same":
            cached[title] = fi.rows_of(folder/"stars"/title, at.get(title))
        if commit and said != "the same":
            fi.tables(folder, flat())
            fi.commit(folder, f"{', '.join(r['planet'] for r in some)}: statistically validated planet{'s' if len(some) > 1 else ''} of {title.replace('_', ', ').replace('TIC-', 'TIC ')}",
                      paths=(f"stars/{title}", "programs", "log.jsonl", "JUDGE", "about.json", ".github", ".gitignore", "README.md", "CHANGELOG.md", "CITATION.cff", "LICENSE", "planets.html", "planets*.csv"))
    fi.tables(folder, flat())
    scan(queue)
    return out


def one(folder, some, exams, why=None, lines_by=None):
    import findings as fi
    r, numbers = some[0], [x["number"] for x in some]
    record, from_ = Path(r["record"]), Path(r["goes_out_from"])
    base = next(p for p in (record.parent, record.parent.parent) if (p/"bulk.jsonl").is_file())
    by = {e["name"]: bulk.told(e) for e in exams["covers"]["exams"] if e["state"] == "passed"}
    lines = lines_by.setdefault(base, bulk.last_lines(base)) if lines_by is not None else bulk.last_lines(base)
    signals = {x["number"]: dict(exam=by.get(x["covered_by"]) or dict(name=None, why=x["exam"]), period_by=period_words(lines[x["signal"]], record, x["number"])) for x in some}
    odds = {n: d for n in numbers if (d := verdict.read(from_/f"public_odds_{n}.json"))}
    return fi.add(folder, from_, numbers, signals, versions_of(base, record), whole=record, why=why, tested=tested(exams), odds=odds)


def period_words(line, record, n):
    word = volume.corrected(line, record, n)
    return "settled from the light by two programs that were not told the listed one"+("" if word == "as listed" else f"; {word}")


def tested(exams):
    P, O = exams["place"], exams["odds"]
    return [f"Place of the light: of {P['planets']} planets with a measured mass and {P['false']} signals that observers traced to a neighbour, the programs got {P['planets_right']} and {P['false_right']} right and {P['planets_wrong']} and {P['false_wrong']} wrong, and left the rest open ({P['note']}).",
            f"Odds: of {O['false']} signals that are known to be pairs of stars {O['false_pass']} pass the limits of the odds, and of {O['planets']} planets with a measured mass {O['planets_pass']} do. The odds alone let some false signals through; the other rules have to catch them."]


def correct(queue, repository, star, why):
    """A new version of a star that is public already, from its record as it is now."""
    import findings as fi
    known, folder = verdict.read(Path(queue)/STATE) or {}, fi.here(repository)
    rows = [r for r in scan(queue, repository=folder) if sf.title_of(verdict.read(Path(r["record"])/"identity.json")) == star]
    need(rows, f"the queue has no star {star}")
    exams = json.loads(Path(known.get("exams") or HERE/"exams.json").read_text())
    there = [r for r in rows if r["state"].startswith(("IN ", "PUBLISHED", "WITHDRAWN", "READY"))]
    need(there, f"no public or ready planet of {star}")
    broken = [f"{r['planet']} ({r['why'].split('. BUT TODAY ', 1)[1]})" for r in there if r["state"] != "WITHDRAWN" and ". BUT TODAY " in r["why"]]
    need(not broken, f"gates no longer hold for {', '.join(broken)}; use tools/findings withdraw if it is no planet")
    title, said = one(folder, there, exams, why)
    fi.tables(folder)
    scan(queue)
    return f"{title}: {said}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("what", choices=("scan", "needs", "look", "show"))
    ap.add_argument("queue", type=Path)
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--exams", type=Path)
    ap.add_argument("--repository", type=Path, help="the repository of findings: what it holds is IN REPOSITORY, IN BATCH, PUBLISHED or WITHDRAWN")
    a = ap.parse_args(argv)
    try:
        if a.what == "needs":
            need(len(a.rest) == 1, "which page has the list?")
            new = needs(a.queue, a.rest[0])
            print(f"{len(new)} new on the list of close looks: {', '.join(new)}")
        elif a.what == "look":
            need(len(a.rest) >= 4 and a.rest[1] in ("yes", "no"), "write SIGNAL yes|no BY WORDS")
            write_look(a.queue, what="looked", signal=a.rest[0], answer=a.rest[1], by=a.rest[2], words=" ".join(a.rest[3:]))
        else:
            rows = scan(a.queue, a.rest, a.exams, a.repository) if a.what == "scan" else (verdict.read(a.queue/STATE) or {}).get("signals") or []
            for state, k in count(rows):
                print(f"{k:5}  {state}")
            if a.what == "show" and a.rest:
                for r in rows:
                    if r["state"].startswith(a.rest[0]):
                        print(f"{r['signal']:20} {r['state']}: {r['why']}")
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
