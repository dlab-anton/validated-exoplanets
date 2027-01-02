"""Reader history and evidence supplements. No changes to the saved search or answers."""
import hashlib
import json
import re


def _page(hit):
    # Different catalogues supply different citation lines for the same PDF.
    # Compare the WHOLE numbered passage, including page labels and row order.
    if "paper" not in hit.get("sources", []):
        return None
    body = hit["excerpt"].partition("\n")[2]
    body = re.sub(r"^\[Part \d+/\d+\]\n", "", body)
    if len(body) >= 500 and re.match(r"\[Page \d+\]", body):
        return " ".join(body.split()).replace(" )", ")")


def _same(a, b):
    if not a.get("source") or not a.get("id"):
        return False
    if (a["source"], a["id"]) != (b.get("source"), b.get("id")):
        return False
    # A paper ID or a table identifier alone covers many distinct rows.
    if a["source"] in ("paper", "papers_arxiv", "papers_vizier") or a["id"].startswith("J/"):
        return False
    return all(a.get(k) == b.get(k) for k in ("part", "url", "version"))


def replacements(old, current):
    page = _page(old)
    if page:
        matches = [h for h in current if _page(h) == page]
        return matches if len(matches) == 1 else []
    if old.get("sources") == ["paper"]:
        # Deposits rendered as papers can have several different parts at one DOI.
        body = old["excerpt"].partition("\n")[2]
        if not body.startswith("[Part "):
            return []
        ids = {a["id"] for a in old["addresses"] if a.get("id")}
        matches = [h for h in current if "paper" in h["sources"]
                   and any(a.get("id") in ids for a in h["addresses"])
                   and h["excerpt"].partition("\n")[2] == body]
        return matches if len(matches) == 1 else []
    return [h for h in current if any(_same(a, b) for a in old.get("addresses", [])
                                     for b in h.get("addresses", []))]


def reconcile(bundle, answers, pending, homes, digest):
    """Return a copy with lost hits restored, plus old -> already read hashes."""
    current = bundle.get("hits") or []
    missing = pending.keys() - {h["hash"] for h in current}
    slug = bundle.get("slug") or ""
    tic = (bundle.get("star") or {}).get("tic")
    if not missing or not tic or not re.fullmatch(r"[a-z0-9_-]+", slug):
        return bundle, {}
    read = {k for a in answers for k in a.get("hits_read") or ()}
    # The answer that asked carries the text it asked about. The shelf holds those of older answers.
    asked = {}
    for a in answers:
        for x in a.get("needs_open") or ():
            h = x.get("hit") if isinstance(x, dict) else None
            if (isinstance(h, dict) and x.get("hash") in missing and h.get("hash") == x["hash"] and h.get("addresses")
                    and isinstance(h.get("excerpt"), str) and digest(h["excerpt"]) == h["hash"]):
                asked[h["hash"]] = h
    history = {}
    for home in homes:
        path = home/"questions"/(slug+".json")
        if not path.is_file():
            continue
        try:
            past = json.loads(path.read_bytes())
            if past["slug"] != slug or str(past["star"]["tic"]) != str(tic):
                continue
            for h in past["hits"]:
                k = h["hash"]
                if k in missing and h.get("addresses") and digest(h["excerpt"]) == k:
                    if k in history and history[k] != h:
                        history[k] = None
                    else:
                        history[k] = h
        except (OSError, ValueError, TypeError, KeyError):
            return bundle, {}
    history.update(asked)
    restored, moved = [], {}
    for k, old in history.items():
        if not old:
            continue
        matches = replacements(old, current)
        if matches and all(h["hash"] in read and digest(h["excerpt"]) == h["hash"] for h in matches):
            moved[k] = sorted(h["hash"] for h in matches)
        else:
            restored.append(old)
    if restored:
        bundle = dict(bundle, hits=current+restored, hit_count=len(current)+len(restored))
    return bundle, moved


def key(hit, tic=None):
    """A title-only hash can be common to many stars and deposits."""
    obj = [tic, hit["hash"], hit["addresses"]]
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MAX_ENTRY_CHARS = 60000


def _valid_legend(data):
    val = data.get("value")
    srcs = data.get("sources")
    if not isinstance(val, str) or not val.strip() or EMAIL_RE.search(val) or not isinstance(srcs, list) or not srcs:
        return False
    for s in srcs:
        if not isinstance(s, dict):
            return False
        f, sha, lines, q = s.get("file"), s.get("sha256"), s.get("lines"), s.get("quote")
        if not (isinstance(f, str) and f.strip()
                and isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha)
                and isinstance(lines, list) and len(lines) == 2
                and all(isinstance(n, int) and not isinstance(n, bool) and n >= 1 for n in lines)
                and lines[0] <= lines[1]
                and isinstance(q, str) and q.strip() and q in val):
            return False
    return True


def _valid_entry(data):
    val = data.get("value")
    if not isinstance(val, dict) or not val:
        return False
    encoded = json.dumps(val, ensure_ascii=False)
    if len(encoded) > MAX_ENTRY_CHARS or EMAIL_RE.search(encoded):
        return False
    if "passages" in val or val.get("source") == "passages":
        ps = val.get("passages")
        if val.get("source") != "passages" or not isinstance(ps, list) or not ps:
            return False
        for p in ps:
            if not isinstance(p, dict):
                return False
            if not (isinstance(p.get("part"), str) and p["part"].strip()
                    and isinstance(p.get("sha256"), str) and re.fullmatch(r"[0-9a-f]{64}", p["sha256"])
                    and isinstance(p.get("passage"), str) and p["passage"].strip()):
                return False
    return True


def supplement(hit, homes, digest, tic=None):
    if not hit or not hit.get("addresses") or digest(hit.get("excerpt")) != hit.get("hash"):
        return
    folder = "entries" if tic else "legends"
    for home in homes:
        path = home/folder/(key(hit, tic)+".json")
        if path.is_file():
            try:
                data = json.loads(path.read_bytes())
                if data["addresses"] == hit["addresses"] and data["hash"] == hit["hash"] and data["tic"] == tic:
                    if tic is None:
                        if _valid_legend(data):
                            return data["value"]
                    elif _valid_entry(data):
                        return data["value"]
            except (OSError, ValueError, KeyError, TypeError):
                continue
