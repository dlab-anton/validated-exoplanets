"""Number complete pieces of evidence. Offsets are half-open byte offsets in
the saved UTF-8 source field, never offsets in the decorated prompt."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import re

import logical_rows


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cut(saved, digest, place):
    """Read a file or its already loaded bytes. No clipping or negative offsets."""
    raw = saved if isinstance(saved, bytes) else Path(saved).read_bytes()
    a, b = place["byte_start"], place["byte_end"]
    if not (type(a) is type(b) is int and 0 <= a < b <= len(raw) and sha(raw) == digest):
        raise ValueError("source edition or bounds changed")
    return raw[a:b]


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def edition(hit):
    return sha((hit.get("excerpt") or "").encode())


def attribution(hit):
    """Identify the field we can actually credit. Never infer an author from prose."""
    for field in ("authors", "author", "title", "sources"):
        value = hit.get(field)
        if not value:
            continue
        data = (", ".join(map(str,value)) if isinstance(value,list) else str(value)).encode()
        place = dict(file=field, sha256=sha(data), byte_start=0, byte_end=len(data))
        return cut(data,place["sha256"],place).decode().strip(), place
    return "", None


def actor(hit):
    return attribution(hit)[0]


def _keys(text):
    # One digit after TIC, KIC or EPIC is an edition or a column ("TIC 8", "KIC2 5294945"), never a star.
    return {(m[1].upper(), m[2]) for m in re.finditer(
        r"(?i)\b(TIC|TOI|KOI|KIC|EPIC|HIP|HD|Kepler|K2)[ _-]*0*(\d+)\b", text)
        if len(m[2]) > 1 or m[1].upper() not in ("TIC","KIC","EPIC")}


def target(star, text, record=False):
    names = [star.get("name"), *(star.get("names") or ())]
    keys = _keys(" ".join(str(n) for n in names))
    if star.get("tic"):
        keys.add(("TIC", str(star["tic"])))
    # Running text about our star may name others beside it.
    # In a table the row identifier, not a coincidental mention, must match.
    ids = _keys(text)
    if ids & keys and not record:
        return True
    return not any(k not in keys and any(n == k[0] for n, _ in keys) for k in ids)


def filed(star, hit):
    """An observing note that stands on the page of this star's TIC number is about this star, whatever other names it uses."""
    return bool(star.get("tic")) and hit.get("kind") != "table" and any(
        a.get("source") == "exofop_notes" and re.search(rf"[?&]id=0*{star['tic']}(?!\d)", a.get("url") or "")
        for a in hit.get("addresses") or () if isinstance(a, dict))


# The title and the marks of the program above a page of a paper. "[Part 1/3]" is no JSON list.
_MARK = re.compile(r"(?:[^\n]*\n)?(?:\[(?:Part|Page|LaTeX)\b[^\]\n]*\][ \t]*\n)+")


def _units(text):
    """Keep multiline structured records intact. Bind delimited rows to headers."""
    mark = _MARK.match(text)
    at = mark.end() if mark else 0
    # A linked table has a display caption. Parse its header with the data.
    if text.startswith("Table: Search for TIC "):
        at = text.find("\n") + 1
    body = text[at:]
    bounds = logical_rows.boundaries(body)
    if at and bounds and len(set(bounds)) == 2 and body.lstrip()[:1] not in "<[{":
        bounds = None    # a page cut out of a paper, whose rows cannot be told apart: its lines
    if bounds:
        rows = [body[a:b] for a,b in zip(bounds,bounds[1:]) if b > a]
    else:
        rows = body.splitlines(keepends=True)
    for row in text[:at].splitlines(keepends=True):
        yield row, ()
    header = None
    first = True
    for row in rows:
        columns = ()
        if not row.strip() or row.startswith("Table:"):
            yield row, columns
            continue
        if not first and not header:
            yield row, columns
            continue
        first = False
        for sep in ("|", "\t", ",", ";"):
            if sep not in row:
                continue
            try:
                cells = next(csv.reader([row.strip()], delimiter=sep, strict=True))
            except (csv.Error, StopIteration):
                continue
            cells = tuple(c.strip() for c in cells)
            if header and sep != header[0]:
                continue
            if header:
                if len(cells) != len(header[1]):
                    break
                columns = tuple(zip(header[1], cells))
                break
            if len(cells)>1 and all(re.fullmatch(r"[A-Za-z_][\w .()/+-]*", c) for c in cells):
                header = sep, cells
                break
        yield row, columns


def references(hit, star):
    """Pin local reference editions by stable name, without accepting paths
    from a reply. The selected row or passage has its own independent digest."""
    import columns
    import prior
    import questions
    import table_words

    files = [columns.NOTES_PATH, table_words.WORDS_PATH]
    refs = {p.name: sha(p.read_bytes()) for p in files if p.is_file()}
    if hit.get("addresses"):
        for folder,tic in (("legends",None),("entries",star.get("tic"))):
            if folder == "entries" and not tic:
                continue
            name = folder+"/"+questions.key(hit,tic)+".json"
            for home in prior.shelves():
                path = home/name
                if path.is_file():
                    refs[name] = sha(path.read_bytes())
                    break
    return refs


def _seal(p):
    return sha(json.dumps(p, sort_keys=True).encode())


class View:
    """A local numbering for one hit or finding. Only the program creates places."""
    def __init__(self, star, hit):
        self.star, self.hit = star, hit
        self.places = {}
        self.refs = None

    def show(self, text, field="excerpt", original=None):
        if original is None:
            original = text
        raw = original.encode()
        digest = sha(raw)
        result, labels, pos = [], {}, 0
        # Resolve pages by complete logical rows. Substrings at a page edge
        # and repeated rows with no unique source location have no number.
        locations = defaultdict(list)
        if text != original:
            offset = 0
            for src, cols in _units(original):
                locations[src.rstrip("\r\n")].append((offset, cols))
                offset += len(src.encode())
        for row, columns in _units(text):
            line = row.rstrip("\r\n")
            if not line.strip():
                result.append(row)
                pos += len(row.encode())
                continue
            data = line.encode()
            a = pos
            pos += len(row.encode())
            place = (field, raw, digest, a, a+len(data))
            if text != original:
                if len(locations[line]) == 1:
                    a, columns = locations[line][0]
                    place = (field, raw, digest, a, a+len(data))
                else:    # part of a row, or a row that stands there twice: keep the words that were shown
                    place = ("shown", data, sha(data), 0, len(data))
            if columns and len(dict(columns)) != len(columns):
                columns = ()
            n = len(self.places)+1
            for k in range(max(1, sum(1 for x in line.splitlines() if x.strip()))):    # any line of a record points to the whole record
                self.places[n+k] = (*place, columns)
            labels[len(result)] = (n,len(columns))
            result.append(row)
        # Ranges count nonblank lines. No range crosses an unselectable
        # record, a change of table width, or a multiline record.
        dense = len(labels) > 25 and len(text) < len(labels)*500
        runs = []
        for i,(n,width) in labels.items():
            if (dense and runs and n-runs[-1][1] < 64 and width == runs[-1][2]
                    and len(result[i].splitlines()) == len(result[runs[-1][3]].splitlines()) == 1
                    and all(not s.strip() for s in result[runs[-1][3]+1:i])):
                runs[-1][3] = i
            else:
                runs.append([i,n,width,i])
        for i,first,width,end in runs:
            last = labels[end][0] + (sum(1 for x in result[i].splitlines() if x.strip())-1 if end == i else 0)
            mark = f"[{first}-{last}]" if last > first else f"[{first}]"
            if width:
                mark += f"[1-{width}]"
            result[i] = mark+result[i]
        return "".join(result)

    def resolve(self, n, column=None):
        if type(n) is not int or n not in self.places:
            raise ValueError("unshown place")
        field, raw, digest, a, b, columns = self.places[n]
        p = dict(file=field, sha256=digest, byte_start=a, byte_end=b,
                 star=self.star.get("name"), hit=self.hit["hash"], edition=edition(self.hit))
        quote = cut(raw, digest, p).decode()
        p["attribution"] = attribution(self.hit)[1]
        if columns or field != "excerpt" or self.hit.get("kind") == "table":
            if self.refs is None:
                self.refs = references(self.hit,self.star)
            p["references"] = self.refs
        if columns:
            p["record"] = True
        title = (self.hit.get("title") or "")+"\n"
        if quote.startswith(title) and not target(self.star, title) and quote[len(title):].strip():
            # the title of a deposit that names other stars, glued to its first record: point to the record alone
            p["byte_start"] += len(title.encode())
            quote = quote[len(title):]
        if not target(self.star, quote, bool(columns)) and not filed(self.star, self.hit):
            raise ValueError("different or ambiguous star")
        for key, value in columns:
            if key.lower() in ("tic", "tic_id", "tic id", "ticid") and self.star.get("tic"):
                # Some catalogues put the literal prefix in the TIC column.
                if (value.strip() != str(self.star["tic"]) and
                        value.strip().removeprefix("TIC ") not in self.star.get("duplicate_tics", ())):
                    raise ValueError("wrong TIC")
        if field != "excerpt":
            p["snapshot"] = raw.decode()
        if column is not None:
            if type(column) is not int or not 1 <= column <= len(columns):
                raise ValueError("unshown column")
            name, value = columns[column-1]
            if not value:
                raise ValueError("empty cell")
            p.update(column=column, header=name, value=value)
        p["seal"] = _seal(p)
        return dict(pointer=p, quote=quote, quote_stands=True)


def verify(item, star, hit):
    """Legacy items have no pointer. Never fall back to substring tests on a new one."""
    if "pointer" not in item:
        return item.get("protocol") != "point-v1"
    try:
        p = dict(item["pointer"])
        if not isinstance(star,dict) or not isinstance(hit,dict):
            return False
        if p.pop("seal") != _seal(p) or p["star"] != star.get("name") or p["hit"] != hit["hash"]:
            return False
        if edition(hit) != p["edition"]:
            return False
        raw = (hit["excerpt"] if p["file"] == "excerpt" else p["snapshot"]).encode()
        text = cut(raw, p["sha256"], p).decode()
        if "attribution" in p and p["attribution"] != attribution(hit)[1]:
            return False
        if "references" in p:
            current = references(hit,star)
            if any(current.get(k) != v for k,v in p["references"].items()):
                return False
        if "column" in p:
            offset = 0
            for line,columns in _units(raw.decode()):
                if offset == p["byte_start"]:
                    i = p["column"]-1
                    if not (0 <= i < len(columns) and columns[i] == (p["header"],p["value"])):
                        return False
                    break
                offset += len(line.encode())
            else:
                return False
        if "by_whom" in item and item["by_whom"] != actor(hit):
            return False
        return (text == item["quote"] and (target(star, text, p.get("record", False)) or filed(star, hit))
                and ("source_digest" not in item or p["sha256"] == item["source_digest"]))
    except (TypeError, KeyError, AttributeError, ValueError, OSError):
        return False


def whole_text(item, star, name):
    """True for a vote on the whole text of a piece that the newest search has no more. Its hash is the hash of that text: the text of this name cannot have changed."""
    try:
        p = dict(item["pointer"])
        return p.pop("seal") == _seal(p) and p["star"] == star.get("name") and p["hit"] == name and p["file"] == "excerpt" and len(name) >= 16 and p["sha256"].startswith(name)
    except (TypeError, KeyError, AttributeError, ValueError):
        return False


def exact(star, hit, quote, extra=None):
    """Backfill only. Do not normalize, strip, or choose between matches."""
    data = quote.encode()
    matches = []
    sources = {"excerpt": hit.get("excerpt") or "", **(extra or {})}
    seen = set()
    for field, text in sources.items():
        if not text or text in seen:
            continue
        seen.add(text)
        raw = text.encode()
        a = raw.find(data)
        if a < 0:
            continue
        if raw.find(data, a+1) >= 0:
            return dict(problem="multiple")
        matches.append((field,raw,a))
    if len(matches) != 1:
        return dict(problem="multiple" if matches else "absent" if seen else "unavailable")
    field, raw, a = matches[0]
    if not target(star, quote):
        return dict(problem="different target")
    p = dict(file=field, sha256=sha(raw), byte_start=a, byte_end=a+len(data),
             star=star.get("name"), hit=hit["hash"], edition=edition(hit))
    if field != "excerpt":
        p["snapshot"] = raw.decode()
    if cut(raw, p["sha256"], p) != data:
        raise ValueError("source changed")
    p["seal"] = _seal(p)
    return dict(pointer=p)


def backfill(bundle, path, judge=None):
    """Index quotes, including nested rounds and dissent. Leave old files alone."""
    path = Path(path)
    raw = path.read_bytes()
    doc = json.loads(raw)
    if not bundle.get("slug"):
        raise ValueError("missing star")
    for record in doc if isinstance(doc,list) else [doc]:
        if isinstance(record,dict) and record.get("slug") and record["slug"] != bundle["slug"]:
            raise ValueError("record belongs to another star")
    star = bundle["star"]
    by_hash = {}
    for h in bundle.get("hits", ()):
        key = h["hash"]
        by_hash[key] = None if key in by_hash else h
    if judge is None:
        judge = doc if isinstance(doc,dict) else {}
    if judge.get("slug") and judge["slug"] != bundle["slug"]:
        raise ValueError("judge belongs to another star")
    findings = {f["key"]:f for f in judge.get("findings",()) if f.get("key")}
    out = []

    def walk(obj, loc, key=None, hsh=None):
        if isinstance(obj, list):
            for i, x in enumerate(obj):
                walk(x, [*loc,i], key, hsh)
        if not isinstance(obj, dict):
            return
        key = obj.get("key",key)
        f = findings.get(key,{})
        hsh = obj.get("hash") or f.get("hash") or hsh
        if "quote" in obj:
            h = by_hash.get(hsh)
            q = obj["quote"]
            if not isinstance(q,str) or not q.strip():
                result = dict(problem="empty")
            elif not h or (f.get("hash") and f["hash"] != hsh):
                result = dict(problem="unavailable")
            else:
                extra = {}
                for field in ("source_data","source_context"):
                    v = f.get(field)
                    if v:
                        extra[field] = v if isinstance(v,str) else compact(v)
                result = exact(star,h,q,extra)
            out.append(dict(path=loc, **result))
        for k, v in obj.items():
            if isinstance(v, (dict,list)) and k not in ("source_data","hit","opened","pointer"):
                walk(v,[*loc,k],k if k in findings else key,k if k in by_hash else hsh)

    walk(doc, [])
    side = path.with_name(path.name+".pointers.json")
    side.write_text(compact(dict(file=path.name, sha256=sha(raw), entries=out))+"\n")
    return out


if __name__ == "__main__":
    import argparse
    from collections import Counter
    parser = argparse.ArgumentParser(description=backfill.__doc__)
    parser.add_argument("bundle",type=Path)
    parser.add_argument("records",nargs="+",type=Path)
    parser.add_argument("--judge",type=Path)
    args = parser.parse_args()
    bundle = json.loads(args.bundle.read_bytes())
    judge = json.loads(args.judge.read_bytes()) if args.judge else None
    for path in args.records:
        print(path.name, dict(Counter(x.get("problem","mapped") for x in backfill(bundle,path,judge))))
