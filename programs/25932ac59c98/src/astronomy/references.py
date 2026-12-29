"""Is every reference real, and does it carry what its live record says? No model takes part.

Each entry of references.bib is held field by field against the record behind its DOI, at CrossRef or DataCite: title,
first author, number of authors, year, volume, first page. A record is kept for a few days, because most papers cite
the same ones.

  OK        everything that can be compared is the same
  DIFFERS   a field is not what the record says. Either can be wrong, so look at the paper itself before you file it
  LOOK      only the year is one later than in the record, which may be the year of the volume, or a data set
            goes by another name
  NOT FOUND there is no record behind the DOI
  NO DOI    nothing to look up. A person or an agent has to find it
  UNCITED   in the list, but never cited
"""
import argparse
import collections
import datetime
from difflib import SequenceMatcher
import html
import json
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.parse

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import cited

KEPT = HERE.parents[1]/".local/references"
FRESH, PAUSE = 7, .25
DATACITE = re.compile(r"(?i)10\.(?:5281|17909|48550|26134|26133|26131|5270|13097|25574)/")
DATASET = re.compile(r"(?i)10\.(?:17909|26134|26133|26131)/")
LETTERS = {r"\i": "i", r"\j": "j", r"\ss": "ss", r"\o": "o", r"\O": "O", r"\l": "l", r"\L": "L", r"\ae": "ae", r"\AE": "AE", r"\oe": "oe", r"\aa": "a", r"\AA": "A"}


def flat(text):
    """Letters and digits, without accents, commands and markup."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(text or "")))
    text = re.sub(r"\\(?:textit|textbf|textsc|texttt|emph|mathrm|mathit|text|rm|it|bf|em)(?![A-Za-z])", " ", text)
    for a, b in LETTERS.items():
        text = re.sub(re.escape(a)+r"(?![A-Za-z])\s*", b, text)
    text = re.sub(r"\\['`^\"~=.uvHtcdbrk](?=\W|[a-zA-Z]\b|\{)", "", text)
    for a, b in (("ø", "o"), ("Ø", "O"), ("ł", "l"), ("Ł", "L"), ("ß", "ss"), ("æ", "ae"), ("đ", "d"), ("ı", "i"), ("⊕", " earth "), (r"\oplus", " earth "), ("σ", " sigma "), ("≤", " "), ("–", "-")):
        text = text.replace(a, b)
    return cited.plain(text.replace("{", "").replace("}", ""))


def fields(bib):
    out = {}
    for m in re.finditer(r"@(\w+)\{([^,\s]+),(.*?)\n\}", bib, re.S):
        out[m[2]] = dict({k.lower(): " ".join(v.split()) for k, v in re.findall(r"\n\s*(\w+)\s*=\s*\{(.*?)\},?\s*(?=\n\s*\w+\s*=|\n?$)", m[3]+"\n", re.S)}, kind=m[1].lower())
    return out


def record(doi, fetch=cited.get, today=None):
    """What the registry of DOIs says, in one form for both. None if it has nothing."""
    today = today or datetime.date.today()
    path = KEPT/(re.sub(r"[^a-z0-9]+", "_", doi.casefold())+".json")
    if path.is_file():
        kept = json.loads(path.read_text())
        # Records kept before given names were compared are fetched once more.
        if (today-datetime.date.fromisoformat(kept["day"])).days <= FRESH and (kept["record"] is None or "given" in kept["record"]):
            return kept["record"]
    time.sleep(PAUSE)
    data = DATACITE.match(doi)
    url = ("https://api.datacite.org/dois/" if data else "https://api.crossref.org/works/")+urllib.parse.quote(doi)
    out, last = None, None
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            raw = json.loads(fetch(url))
            break
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raw = None
                break
            last = exc
        except (OSError, ValueError) as exc:
            last = exc
    else:
        raise OSError(f"the record of {doi} could not be read: {last}")
    if raw and data:
        a = raw["data"]["attributes"]
        out = dict(title=[t["title"] for t in a.get("titles") or [] if t.get("title")], authors=[(c.get("familyName") or c.get("name") or "").split(",")[0] for c in a.get("creators") or []],
                   given=[c.get("givenName") or ((c.get("name") or "").split(",")+[""])[1].strip() for c in a.get("creators") or []], years=[a.get("publicationYear")]+[int(str(d["date"])[:4]) for d in a.get("dates") or [] if re.match(r"[0-9]{4}", str(d.get("date")))], volume=None, pages=None, journal=a.get("publisher") if isinstance(a.get("publisher"), str) else None)
    elif raw:
        a = raw["message"]
        years = [p[0][0] for src, k in ((a, "issued"), (a, "published-print"), (a, "published-online"), (a, "published"), (a, "posted"), (a.get("journal-issue") or {}, "published-print")) for p in [(src.get(k) or {}).get("date-parts")] if p and p[0] and p[0][0]]
        titles = (a.get("title") or [])+[f"{t}: {s}" for t in a.get("title") or [] for s in a.get("subtitle") or []]+(a.get("original-title") or [])
        out = dict(title=titles, authors=[c.get("family") or c.get("name") or "" for c in a.get("author") or []], given=[c.get("given") or "" for c in a.get("author") or []], years=years, print=bool(((a.get("journal-issue") or {}).get("published-print") or a.get("published-print") or {}).get("date-parts")), volume=a.get("volume"), pages=a.get("page") or a.get("article-number"), number=a.get("article-number"),
                   journal=(a.get("container-title") or [None])[0], updated=[u.get("type") for u in a.get("update-to") or []], retracted=any("retract" in str(u.get("type")).lower() for u in a.get("updated-by") or []))
    KEPT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dict(day=today.isoformat(), record=out)))
    return out


def compare(entry, r):
    """The fields that are not the same, with both values."""
    out = []
    mine = flat(entry.get("title"))
    if r["title"]:
        joined = lambda t: t.replace(" ", "")
        def same(t):
            # A title may be cut at its colon. Otherwise every word counts, but not where a space or a sign stands.
            if joined(mine) == joined(t) or len(mine) > 20 and (t.startswith(mine) or mine.startswith(t) and len(t) > 20):
                return True
            # A sign such as the one of the Earth is a word in one of them.
            a, b = [collections.Counter(w for w in x.split() if len(w) > 3 and w not in ("earth", "masses", "radii", "mass", "radius")) for x in (mine, t)]
            odd = [w for w in (a-b)+(b-a)]
            # The same letters in another cut: "sub-Neptune" and "subNeptune", or a formula that each writes its own way.
            return SequenceMatcher(None, joined(mine), joined(t)).ratio() > .9 and all(w in joined(t) and w in joined(mine) or not w.isalpha() for w in odd)
        if not any(same(flat(t)) for t in r["title"]+[re.sub(r"\([^)]*\)", "", t) for t in r["title"]]) and not any(joined(flat(re.sub(r"\([^)]*\)", "", entry.get("title", "")))) == joined(flat(t)) for t in r["title"]):
            # Show the nearest of its titles, the one with the subtitle for most.
            near = max(r["title"], key=lambda t: SequenceMatcher(None, joined(mine), joined(flat(t))).ratio())
            # An archive names its data sets loosely, and so do the papers.
            out.append(("title, perhaps in short" if DATASET.match(entry.get("doi", "")) else "title", entry.get("title"), " ".join(html.unescape(html.unescape(re.sub(r"<[^>]+>", "", near))).split())))
    names = [n.strip() for n in re.split(r"\s+and\s+", entry.get("author", "")) if n.strip()]
    more = bool(names) and flat(names[-1]) == "others"
    names = names[:-1] if more else names
    if r["authors"] and names:
        family = flat(re.sub(r"^\{(.*)\}$", r"\1", names[0]).split(",")[0])
        real = flat(r["authors"][0])
        # Some records put the collaboration first, some papers its first member.
        team = re.search(r"collaboration|team|consortium", real+" "+family) and any(flat(a).split()[-1:] == family.split()[-1:] for a in r["authors"][1:4])
        if not team and family != real and family.split()[-1:] != real.split()[-1:] and not (family and (family in real or real in family)):
            out.append(("first author", names[0], r["authors"][0]))
        else:
            # The others in their order. One left out or changed moves all behind it.
            for i, (a, b) in enumerate(zip(names[1:], r["authors"][1:]), 2):
                a, b = flat(re.sub(r"^\{(.*)\}$", r"\1", a).split(",")[0]), flat(b)
                if not team and a and b and a.split()[-1] != b.split()[-1] and a not in b and b not in a and SequenceMatcher(None, a, b).ratio() < .8:
                    out.append((f"author {i}", names[i-1], r["authors"][i-1]))
                    break
        # First names can be made up while everything else is right. Only whole names on both sides are compared, letter by letter only their first.
        for i, (a, b, g) in enumerate(zip(names, r["authors"], r.get("given") or []), 1):
            family, _, mine_ = re.sub(r"^\{(.*)\}$", r"\1", a).partition(",")
            x, y = [[w for w in flat(t).split() if len(w) > 2] for t in (mine_, g)]
            if not team and x and y and flat(family).split()[-1:] == flat(b).split()[-1:] and not any(u.startswith(v) or v.startswith(u) or SequenceMatcher(None, u, v).ratio() > .7 for u in x for v in y):
                out.append(("given name" if x[0][0] != y[0][0] else "given name, perhaps a short form", a, f"{b}, {g}"))
        if not more and len(names) != len(r["authors"]) and len(names) > 1:
            out.append(("number of authors", len(names), len(r["authors"])))
        if more and len(names) >= len(r["authors"]):
            out.append(("number of authors", f"{len(names)} and others", len(r["authors"])))
    year = re.search(r"[0-9]{4}", entry.get("year", ""))
    if year and r["years"] and int(year[0]) not in r["years"]:
        # Online first means that the volume may carry the next year, and some records only have the first date.
        out.append(("year, perhaps that of the volume" if int(year[0])-1 in r["years"] else "year", year[0], "/".join(map(str, sorted(set(r["years"]))))))
    clean = lambda v: re.sub(r"[^A-Za-z0-9]", "", str(v or "")).lstrip("0").casefold()
    if entry.get("volume") and r.get("volume") and clean(entry["volume"]) != clean(r["volume"]):
        out.append(("volume", entry["volume"], r["volume"]))
    first = lambda v: clean(re.split(r"-|–|,", str(v or "").strip())[0])
    # "1-10" counts the pages of one article. It is no page of the volume.
    inner = not r.get("number") and (re.match(r"1-[0-9]{1,2}$", str(r.get("pages") or "")) or re.match(r"[0-9]{1,2}$", str(r.get("pages") or "")) and len(first(entry.get("pages"))) > 4)
    if entry.get("pages") and not inner and (r.get("pages") or r.get("number")) and first(entry["pages"]) not in {first(r.get("pages")), first(r.get("number"))}:
        out.append(("first page", entry["pages"], r.get("pages") or r.get("number")))
    if r.get("retracted"):
        out.append(("status", "cited as valid", "RETRACTED"))
    return out


def appeared(entry, r, fetch=cited.get, today=None):
    """The journal's record of a work that is only cited as a preprint, or None. Same title word for word and same first author, or it does not count."""
    today = today or datetime.date.today()
    path = KEPT/("journal_"+re.sub(r"[^a-z0-9]+", "_", (entry.get("doi") or "").casefold())+".json")
    if path.is_file():
        kept = json.loads(path.read_text())
        if (today-datetime.date.fromisoformat(kept["day"])).days <= FRESH:
            return kept["found"]
    title, family = flat(entry.get("title")), flat((r["authors"] or [""])[0])
    time.sleep(PAUSE)
    try:
        items = json.loads(fetch("https://api.crossref.org/works?"+urllib.parse.urlencode({"query.title": title, "query.author": family, "rows": 3})))["message"]["items"]
    except (OSError, ValueError, KeyError):
        return None    # a search that failed says nothing, and it is tried again next time
    found = None
    for x in items:
        if x.get("type") == "journal-article" and x.get("volume") and flat((x.get("title") or [""])[0]).replace(" ", "") == title.replace(" ", "") and flat(((x.get("author") or [{}])[0]).get("family")) == family:
            found = f"{(x.get('container-title') or ['?'])[0]} {x['volume']}, {x.get('article-number') or x.get('page') or '?'}, doi {x['DOI']}"
            break
    KEPT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dict(day=today.isoformat(), found=found)))
    return found


def check(bundle, fetch=cited.get):
    bundle = Path(bundle)
    tex, = bundle.glob("*.tex")
    known, rows = fields((bundle/"references.bib").read_text(errors="replace")), []
    text = re.sub(r"(?<!\\)%.*", "", tex.read_text(errors="replace"))
    used = {k.strip() for m in cited.CITE.finditer(text) for k in m[2].split(",")}
    need(known, "no entries in references.bib")
    keys = re.findall(r"@\w+\{([^,\s]+),", (bundle/"references.bib").read_text(errors="replace"))
    twice = {k for k, n in collections.Counter(keys).items() if n > 1}
    dois = collections.Counter((e.get("doi") or "").casefold() for e in known.values() if e.get("doi"))
    for key in sorted(used-set(known)):
        rows.append(dict(key=key, state="NOT FOUND", why="cited, but not in references.bib", differs=[]))
    for key, entry in known.items():
        if key not in used:
            rows.append(dict(key=key, state="UNCITED", why="", differs=[]))
            continue
        doi = (entry.get("doi") or "").strip()
        if not doi:
            rows.append(dict(key=key, state="NO DOI", why=entry.get("title", "")[:90], differs=[]))
            continue
        r = record(doi, fetch)
        why = "two entries carry this key" if key in twice else "two entries carry this DOI" if dois[doi.casefold()] > 1 else ""
        if r is None:
            rows.append(dict(key=key, state="NOT FOUND", why=doi, differs=[]))
        else:
            bad = compare(entry, r)
            if re.match(r"(?i)10\.48550/", doi) and not bad:
                journal = appeared(entry, r, fetch)
                bad += [("only the preprint, perhaps it is out by now", entry.get("journal") or "arXiv", journal)] if journal else []
            rows.append(dict(key=key, doi=doi, state="DIFFERS" if any("perhaps" not in f for f, _, _ in bad) else "LOOK" if bad else "OK", why=why, differs=bad))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("bundle", nargs="+")
    ap.add_argument("--json", action="store_true")
    args, bad = ap.parse_args(), 0
    for b in args.bundle:
        try:
            rows = check(b)
        except (ValueError, OSError) as exc:
            print(Path(b).name, "· HOLD", exc)
            bad = 2
            continue
        count = collections.Counter(r["state"] for r in rows)
        bad = max(bad, int(bool(count["DIFFERS"] or count["NOT FOUND"])))
        if args.json:
            print(json.dumps(dict(bundle=str(b), references=rows), ensure_ascii=False))
            continue
        print(Path(b).name, "·", " · ".join(f"{count[s]} {s}" for s in ("OK", "DIFFERS", "LOOK", "NOT FOUND", "NO DOI", "UNCITED")))
        for r in rows:
            if r["state"] not in ("OK", "UNCITED") or r["why"] and r["state"] == "OK":
                print(f"  {r['state']} {r['key']} {r['why']}".rstrip()+"".join(f"\n      {f}: here {str(a)[:110]} · record {str(z)[:110]}" for f, a, z in r["differs"]))
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
