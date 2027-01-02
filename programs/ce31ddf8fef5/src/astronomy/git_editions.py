"""The record a finding was written from, in the edition of a git list that held it. The lists are edited every few days, and the
newest search knows only their present edition. The whole history of each list stands in its local mirror."""
import functools
import json
import re
import subprocess
from typing import NamedTuple

import columns
import first_lister
import listing_dates
import passage_files
import prior
import repo_words
import table_words
import zenodo_files


class Record(NamedTuple):
    place: str
    header: str
    line: str     # as the search prints it
    rest: str     # the nested fields of a JSON entry, which the search leaves out
    empty: str    # and the names of those without a value
    period: float | None


def _entry(whole, place):
    """The JSON entry at a place such as .rows.266. A name may hold a dot itself."""
    if not place:
        yield whole
    for k, v in whole.items() if isinstance(whole, dict) else enumerate(whole) if isinstance(whole, list) else ():
        if place == f".{k}" or place.startswith(f".{k}."):
            yield from _entry(v, place[len(str(k))+1:])


@functools.lru_cache(maxsize=512)
def _records(repo, blob, path, keys):
    """Every record of the star in one edition of the file, each one whole."""
    raw = first_lister._git_ro(repo, "cat-file", "blob", blob)
    rows = [r for r in prior.rows_of(path, raw) if r[3] & keys]
    whole = None
    if rows and re.search(r"\.jsonl?$", path, re.I):
        text = raw.decode("utf-8-sig", errors="replace")
        whole = [json.loads(x) for x in text.splitlines() if x.strip()] if path.lower().endswith("l") else json.loads(text)
    out = []
    for place, header, line, _, _, _, period in rows:
        place, rest, empty = place.removeprefix(path+":"), "", ""
        if whole is not None and header == "json":
            found = [x for x in _entry(whole, place) if isinstance(x, dict)]
            if len(found) != 1:
                raise ValueError(f"{path}:{place} names {len(found)} entries")
            left = {k: v for k, v in found[0].items() if isinstance(v, (dict, list))}
            rest, empty = json.dumps(left, ensure_ascii=False) if left else "", ", ".join(k for k, v in found[0].items() if v is None)
        out.append(Record(place, "" if header in (None, "json") else str(header), line, rest, empty, period))
    return tuple(out)


def _forms(record):
    """A JSON entry was printed with its field names once, and with bars now."""
    yield record.line
    try:
        own = json.loads(record.line)
    except ValueError:
        return
    if isinstance(own, dict):
        yield " | ".join(str(v) for v in own.values())


def _show(record, source, path, url):
    lines = [x for x in (record.header, record.line, record.rest and f"Its nested fields: {record.rest}",
                          record.empty and f"Its fields without a value: {record.empty}") if x]
    hit = dict(hash="", kind="table", sources=[source], title="", addresses=[dict(source=source, part=path, url=url)],
               excerpt=prior.strip_emails("\n".join(lines)))
    with repo_words.without():
        return hit, "\n".join(x for x in (hit["excerpt"], columns.format_column_meanings(hit), table_words.format_decoded_row(hit)) if x)


def _file(where):
    """(source, name on GitHub, mirror, path) of a place such as `git_aclaybrook data/candidates.json`."""
    for source, (label, folder) in first_lister.GIT_REPOS.items():
        for name in (source, label):
            if where.startswith(name+" "):
                return source, label, first_lister.DEFAULT_ZEN/folder, where[len(name):].strip()


def cited(f, quote, star):
    """(its records as hits, the text for the judge) of a finding whose row left the newest edition of a git list, or None.
    The cited words have to stand in one record only of this star in each edition."""
    import source_context
    at, keys = _file(" ".join(str(f.get("where") or "").split())), frozenset(star.get("keys") or ())
    holds = source_context.holds(quote)
    if not at or not keys or not holds:
        return None
    source, label, repo, path = at
    head = first_lister._git_head(repo)
    editions = first_lister._versions(repo, head, path) if head and path else ()
    if not editions:
        return None
    form = lambda r: r._replace(place="", empty="")    # a row moves when others come and go, and a new column without a value says nothing
    try:
        then = {}    # every form in which the record held the words, and the edition that brought it
        for day, commit, blob in editions:
            found = [r for r in _records(repo, blob, path, keys) if any(holds(x) for x in _forms(r))]
            if len(found) > 1:
                return None
            for r in found:
                then.setdefault(form(r), (day, commit, r))
        if not then:
            return None
        period = next(iter(then)).period
        if not all(listing_dates.same_period(r.period, period) if period else not r.period for r in then):
            return None    # the same words about another signal

        def same_signal(blob):
            return [form(r) for r in _records(repo, blob, path, keys) if (listing_dates.same_period(r.period, period) if period else not r.period)]
        here = bool(first_lister._git_ro(repo, "ls-tree", head, "--", path).strip())
        now = same_signal(editions[-1][2]) if here else []
        since = editions[-1][:2]
        for d, c, b in reversed(editions):    # named by the commit that wrote it, so a later change elsewhere in the file changes no word here
            if same_signal(b) != now:
                break
            since = d, c
    except (subprocess.SubprocessError, OSError, EOFError, ValueError, RecursionError):
        return None
    url = lambda c: f"https://github.com/{label}/blob/{c}/{path}"
    lines, hits = [f"The newest search no longer shows the cited words in this form. The history of {label} has them in {path}:"], []
    for day, commit, r in then.values():
        hit, shown = _show(r, source, path, url(commit))
        hits.append(hit)
        lines += [f"Commit {commit} of {day}{', ' if r.place else ''}{r.place}:", shown]
    signal = "this star and this period" if period else "this star without a period"
    if not here:
        lines.append("Today the repository no longer has this file.")
    elif not now:
        lines.append(f"Today's edition of the file has no record of {signal}.")
    elif len(now) == 1 and now[0] in then:
        lines.append(f"Today's edition of the file has the record of {signal} with the same values as in commit {then[now[0]][1]}.")
    else:
        lines.append(f"Today's edition of the file says of {signal}, in these words since commit {since[1]} of {since[0]}:")
        lines += [_show(r, source, path, url(since[1]))[1] for r in now]
    text = "\n".join(lines)
    return (hits, text) if len(text) <= zenodo_files.MAX_PASSAGE else None
