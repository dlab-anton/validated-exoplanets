"""Additional source material for display only. Never a vote or an input to a rule."""
import csv
import io
import json
from pathlib import Path
import re

from xml.parsers import expat

import code_files
import columns
import finding_facts
import prior
import repo_words
import table_words
import zenodo_files

SOURCE_ERRORS = zenodo_files.ERRORS + (expat.ExpatError,)


def _delimited(text, span, delimiter):
    """A search fragment may name more than one row. Keep them all or none."""
    stream = io.StringIO(text, newline='')
    reader = csv.reader(stream, delimiter=delimiter, strict=True)
    header = next(reader)
    if (len(header) < 2 or not all(header) or len(header) != len(set(header))
            or not any(re.search('[a-zA-Z]', c) for c in header)):
        return
    entries = []
    while stream.tell() < span[1]:
        line = reader.line_num+1
        cells = next(reader)
        if stream.tell() <= span[0]:
            continue
        if len(header) != len(cells):
            return
        entries.append(dict(line=line, values=cells))
    if entries:
        return dict(columns=header, entries=entries)


def pinned(hit, star, home):
    """Larger whole objects may exceed the compact reader's 6k limit."""
    addresses = hit.get('addresses') or []
    if not addresses:
        return
    a = addresses[0]
    key = code_files.pin(a, hit.get('sources') or [])
    if not key:
        return
    ext = Path(key.path).suffix.lower()
    if ext not in ('.csv', '.tsv', '.json', '.xml'):
        return
    text, sha = code_files.verified(home, key, a)
    for other in addresses[1:]:
        pin = code_files.pin(other, hit.get('sources') or [])
        if (not pin or pin.parts[1:] != key.parts[1:] or
                code_files.verified(home, pin, other)[1] != sha):
            return
    names = set(star.get('keys') or ())
    found = []

    def targets(fragment):
        for name, _, left, right in prior.names_in(fragment):
            if name in names:
                found.append(name)
                yield left, right

    span = code_files.locate(text, hit, targets)
    if not span or not found:
        return
    if ext in ('.csv', '.tsv'):
        data = _delimited(text, span, ',' if ext == '.csv' else '\t')
    else:
        bounds = (code_files._json(text, *span, False) if ext == '.json'
                  else code_files._xml(text, *span))
        if not bounds or bounds[1]-bounds[0] > zenodo_files.MAX_PASSAGE:
            return
        data = dict(text=text[slice(*bounds)], line=1+text.count('\n', 0, bounds[0]))
    if data:
        return dict(source='code', url=key.url, part=key.path, version=sha, **data)


def continuation(hit, home):
    """Rejoin only a unique overlap of the pinned paper, through a sentence end."""
    addresses = hit.get('addresses') or []
    if len(addresses) != 1 or addresses[0].get('source') != 'papers_arxiv':
        return
    a = addresses[0]
    body = hit.get('excerpt', '').strip().split('\n', 1)[-1]
    if len(body) < 80 or not a.get('version') or not a.get('part'):
        return
    with zenodo_files.index(home, 'papers_arxiv') as db:
        if db is None:
            return
        rows = db.execute("""SELECT r.place,r.text FROM row r JOIN part p ON r.part=p.id
            WHERE p.name=? AND p.sha=? AND (instr(r.text,?) OR instr(r.text,?)) LIMIT 4""",
            (a['part'], a['version'], body[:80], body[-80:])).fetchall()
    if sum(s.strip() == body for _, s in rows) != 1:
        return
    before, after = [], []
    for loc, text in rows:
        if text.strip() == body:
            continue
        for anchor, result in ((body[:80], before), (body[-80:], after)):
            if anchor not in text:
                continue
            if text.count(anchor) != 1:
                return
            left, right = text.split(anchor)
            if result is after and body.endswith(left+anchor) and right.strip():
                m = re.match(r'\s+.*?[.!?](?=\s|$)', right, re.S)
                if m:
                    after.append((loc, anchor+m[0]))
            if result is before and body.startswith((anchor+right).rstrip()) and left.strip():
                # Preserve the beginning of the paragraph, including other claims.
                parts = re.split(r'\n\s*\n|•', left)
                if len(parts) > 1:
                    paragraph = (parts[-1]+body.split('•')[0]).strip()
                    if paragraph.endswith(('.', '!', '?')):
                        before.append((loc, paragraph))
    if len(before) <= 1 and len(after) <= 1 and (before or after):
        return dict(part=a['part'], version=a['version'], preceding=before, following=after)


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':'))


def expanded(hit, star, home=None):
    """Fallback only for a complete, byte-verified entry or an identified paper table."""
    if prior.is_deposit(hit):
        return deposit_rows(hit, star, prior.shelves(home))
    for root in prior.shelves(home):
        try:
            data = pinned(hit, star, root)
        except SOURCE_ERRORS:
            continue
        if data:
            value = compact(data)
            if len(value) <= zenodo_files.MAX_PASSAGE and not prior.EMAIL_RE.search(value):
                return data
    if set(hit.get('sources') or ()) & {'paper', 'papers_arxiv'}:
        rows = list(finding_facts.paper_rows(hit, star, {}))
        if rows and len(compact(rows)) <= zenodo_files.MAX_PASSAGE:
            return dict(source='passages', passages=rows)


def headed_document(hit, row, star, home):
    """Line matches can leave out the body of a short one-host report."""
    if row.get("source") != "code" or not row.get("part", "").lower().endswith(".md"):
        return
    addresses = hit.get("addresses") or []
    if len(addresses) != 1:
        return
    key = code_files.pin(addresses[0], hit.get("sources") or [])
    if not key or key.url != row.get("url"):
        return
    text, sha = code_files.verified(home, key, addresses[0])
    if sha != row.get("sha256") or len(text) > zenodo_files.MAX_PASSAGE or prior.EMAIL_RE.search(text):
        return
    if len(re.findall(r"^# ", text, re.M)) != 1 or not text.startswith("# "):
        return
    if not any(name in (star.get("keys") or ()) for name,*_ in prior.names_in(text.splitlines()[0])):
        return
    if text.strip() != row.get("text", "").strip():
        return f"{key.url} SHA256 {sha}\n{text.rstrip()}"


def additional(hit, star, source_data, shelf_home=None):
    row = source_data if isinstance(source_data, dict) else {}
    if isinstance(row.get('row'), dict):
        row = row['row']
    lines = columns.extra_legends(row)
    passages = [p for p in row.get('passages') or [] if isinstance(p, dict)
                and p.get('source') == 'published_table']
    for data in passages or finding_facts.paper_rows(hit, star, row):
        if not passages:
            lines.append(compact(data))
        lines.extend(columns.extra_legends(data))
    if row.get('source') == 'passages' and prior.is_deposit(hit) and not any(
            p.get('source') == 'zenodo_files' for p in row['passages'] if isinstance(p, dict)):
        multiple = deposit_rows(hit, star, prior.shelves(shelf_home))
        if multiple:
            lines.append(compact(multiple))
    for home in prior.shelves(shelf_home):
        try:
            if document := headed_document(hit, row, star, home):
                lines.append(document)
                break
            linked = list(linked_rows(hit, star, home))
        except zenodo_files.ERRORS:
            continue
        if linked:
            for item in linked:
                lines.append(compact(item))
                lines.extend(columns.extra_legends(item))
            break
    if not row or passages:
        for home in prior.shelves(shelf_home):
            try:
                data = continuation(hit, home)
            except zenodo_files.ERRORS:
                continue
            if data and not prior.EMAIL_RE.search(compact(data)):
                lines.append(compact(data))
                break
    return '\n'.join(dict.fromkeys(lines))


def for_close(hit, star, home):
    """Produce exactly the same source bytes for display and later digest checking."""
    opened = prior.open_evidence(hit, home, star=star)
    if not opened:
        opened = expanded(hit, star or {}, home)
        # A related paper table can inform a judge even if the clipped passage
        # cannot itself be located. That alone cannot close the open passage.
        if opened and opened.get('source') == 'passages' and not prior.is_deposit(hit):
            body = hit.get('excerpt', '')
            if not any(re.search(r'(?<!\w)'+re.escape(p['values'][0])+r'(?![\w.])', body)
                       for p in opened['passages']):
                return None
    if not prior.supplies_context(hit, opened, home):
        return None
    legend = prior.source_legend(hit, opened, home)
    if legend:
        opened = dict(opened, legend=legend)
    notes = columns.describe_hit_columns(hit, opened, shelf_home=home)
    with repo_words.without():    # a saved close carries the digest of this text
        decoded = table_words.format_decoded_row(hit, opened, skip_cols=[c for c, _, _ in notes])
    context = '\n'.join(filter(None, (
        columns.format_column_meanings(hit, opened, shelf_home=home), decoded,
        additional(hit, star or {}, opened, home),
    )))
    if context:
        opened = dict(opened, context=context)
    return opened


def deposit_rows(hit, star, homes):
    """An old projection may collapse several rows to the same identifier."""
    addresses = hit.get('addresses') or []
    if len(addresses) < 2:
        return
    key = zenodo_files.pin(addresses[0])
    if not key or not key.part.endswith(('.csv', '.tsv')):
        return
    rows = []
    for a in addresses:
        if zenodo_files.pin(a) != key:
            return
        row = prior.deposit_entry(dict(hit, addresses=[a]), homes, star)
        if not row or not row.get('columns') or not row.get('values'):
            return
        if row not in rows:
            rows.append(row)
    if rows and len(compact(rows)) <= zenodo_files.MAX_PASSAGE:
        return dict(source='passages', passages=rows)


# Separate machine-readable tables of these papers. Verify the publication,
# table, host in two namespaces and complete column alignment before use.
VIZIER = {
    '10.3847/1538-3881/aa80de': ('J/AJ/154/107/stars.tsv', 'Name'),
    '10.1088/0004-637x/736/1/19': ('J/ApJ/736/19/table2.tsv', 'KOI'),
}


def linked_rows(hit, star, home):
    ids = {(a.get('part') or a.get('id') or '').removeprefix('text/').removeprefix('arXiv:').removesuffix('.txt')
           for a in hit.get('addresses', []) if a.get('source') in ('paper','papers_arxiv')}
    if '1102.0541' in ids:
        ids.add('10.1088/0004-637x/736/1/19')
    if len(ids & VIZIER.keys()) != 1:
        return
    doi, = ids & VIZIER.keys()
    part, col = VIZIER[doi]
    names = star.get('names') or []
    kics = {n[4:] for n in names if re.fullmatch(r'KIC \d+', n)}
    kois = {int(n[4:]) for n in names if re.fullmatch(r'KOI-\d+', n)}
    if len(kics) != 1 or len(kois) != 1:
        return
    kic, koi = kics.pop(), kois.pop()
    with zenodo_files.index(home, 'papers_vizier') as db:
        if db is None:
            return
        sql = """SELECT p.title,p.sha,r.place,r.head,r.text FROM part p JOIN row r ON r.part=p.id
                 WHERE p.name=? AND instr(r.text,?) ORDER BY r.place"""
        for title, sha, place, head, text in db.execute(sql, (part,kic)):
            if not re.fullmatch('[a-f0-9]{64}', sha) or json.loads(title).get('doi') != doi:
                continue
            row = zenodo_files.row(head[1:], text, '\t') if head and head.startswith('\t') else None
            if not row or prior.EMAIL_RE.search(text):
                continue
            cells = dict(zip(row['columns'], (v.strip() for v in row['values'])))
            m = re.fullmatch(r'(?:KOI-)?(\d+)(?:\.\d+)?', cells.get(col, ''))
            if m and int(m[1]) == koi and cells.get('KIC') == kic:
                yield dict(source='papers_vizier', part=part, version=sha, place=place, **row)


def _printed(text):
    """The words of a text whichever way a table row is printed: bars and empty cells are left out."""
    lines = []
    for line in str(text or "").splitlines():
        cells = [" ".join(c.split()) for c in line.split("|")]
        lines.append(" ".join(c for c in cells if c.lower() not in table_words._BLANK_CELLS))
    return " ".join(x for x in lines if x)


def returned(f, quote, bundle):
    """Hits of the newest search with the very words of a finding whose own hit is gone from it. The program changed how a row is
    printed, and archives edit their rows, so the same row comes back under another name. It has to be the same work,
    and the words may stand in one place only of each source."""
    quote, where = _printed(quote), " ".join(str(f.get("where") or "").split())
    if not quote:
        return []
    stands = re.compile(r"(?<![\w.])"+re.escape(quote)+r"(?!\w|\.\d)")
    found, seen = [], set()
    for h in bundle.get("hits") or ():
        names = {" ".join(str(x or "").split()) for x in (h.get("title"), *(a.get("part") for a in h.get("addresses") or ()))}-{""}
        if h["hash"] == f["hash"] or f["says"] != "open" and not any(n in where for n in names) or not stands.search(_printed(h.get("excerpt"))):
            continue
        if seen & set(h.get("sources") or ()) or len(h["excerpt"]) > zenodo_files.MAX_PASSAGE:
            return []
        seen.update(h.get("sources") or ())
        found.append(h)
    return found


def returned_text(hits):
    """The gate writes the same text again from the bundle, so it holds nothing that changes from day to day."""
    lines = []
    for h in hits:
        part = ((h.get("addresses") or [{}])[0].get("part")) or h.get("title") or ""
        lines += [f"The newest search shows the cited words in hit {h['hash']} ({', '.join(h.get('sources') or [])}, {part}):", h["excerpt"]]
        with repo_words.without():
            lines += [columns.format_column_meanings(h), table_words.format_decoded_row(h)]
    return "\n".join(x for x in lines if x)
