"""Character offsets at which an excerpt may be divided, never guessed inside a cell."""
from bisect import bisect_left, bisect_right
import csv
import io
import json
import re
from xml.parsers import expat


def _json_ends(text, start):
    decoder = json.JSONDecoder()
    pos = start
    if text[pos] == '{':  # one object, or a JSON-lines stream
        while pos < len(text):
            _, end = decoder.raw_decode(text, pos)
            pos = re.compile(r'\s*').match(text, end).end()
            if pos < len(text) and (text[pos] != '{' or '\n' not in text[end:pos]):
                raise ValueError
            yield pos
        return
    pos += 1
    while True:
        pos = re.compile(r'\s*').match(text, pos).end()
        if text[pos] == ']':
            break
        _, end = decoder.raw_decode(text, pos)
        pos = re.compile(r'\s*').match(text, end).end()
        if text[pos] == ']':
            break
        if text[pos] != ',':
            raise ValueError
        pos += 1
        yield pos
    if text[pos+1:].strip():
        raise ValueError


def _xml_ends(body):
    # Element offsets are bytes, while all prompt offsets count characters.
    parser = expat.ParserCreate()
    boundaries = []
    depth = 0
    single = False

    def reject(*args):
        raise ValueError

    def begin(tag, attrs):
        nonlocal depth, single
        if depth == 0:
            single = tag.split(':')[-1] in ('system', 'planet', 'star', 'entry', 'record')
        if depth == 1 and not single:
            boundaries.append(parser.CurrentByteIndex)
        depth += 1

    def finish(tag):
        nonlocal depth
        depth -= 1

    parser.StartElementHandler, parser.EndElementHandler = begin, finish
    parser.StartDoctypeDeclHandler = reject
    parser.Parse(body, True)
    raw, prev, offset = body.encode(), 0, 0
    for end in boundaries[1:]:
        offset += len(raw[prev:end].decode())
        yield offset
        prev = end


def tex_cells(row):
    """Only a complete TeX row. An absent last cell is not an explicit blank."""
    parts, depth, start = [], 0, 0
    for m in re.finditer(r'\\.|[{}&%]', row):
        token = m[0]
        if token == '%':
            return []
        if token in ('{', '}'):
            depth += 1 if token == '{' else -1
            if depth < 0:
                return []
        if depth or token not in ('&', r'\\'):
            continue
        parts.append(' '.join(row[start:m.start()].split()))
        if token == r'\\':
            return parts if not row[m.end():].strip() else []
        start = m.end()
    return []


def small(text):
    """A text in small letters, each at its old place. Words in small letters are found in it where (?i) finds them in the text itself, eight times as fast."""
    return text.replace("\u0130", "i").replace("\u0131", "i").replace("\u017f", "s").lower()    # the three letters that only (?i) takes for i and s


def boundaries(text):
    """None for ordinary prose. Unreadable structured input stays in one piece."""
    start = re.match(r'\ufeff?\s*', text).end()
    if start == len(text):
        return None
    second = text.find('\n', start) + 1
    if second and text[start] not in '<[{' and text[second:].lstrip().startswith(('<', '[', '{')):
        start = re.compile(r'\s*').match(text, second).end()
    body = text[start:]
    try:
        if body.startswith(('{', '[')) and not body.startswith('[Page '):
            return [0, *_json_ends(text, start), len(text)]
        if re.match(r'<(?:\?xml|[a-zA-Z])', body):
            return [0, *(start+n for n in _xml_ends(body)), len(text)]
        if '&' in body and r'\\' in body:
            # Only split after a row terminator, never at an embedded newline.
            depth, ends = 0, [0]
            header = text.find(r'\startdata')
            for m in re.finditer(r'(?m)\\.|[{}]|%[^\n]*', text):
                token = m[0]
                if token in ('{', '}'):
                    depth += 1 if token == '{' else -1
                if depth == 0 and m.start() > header and token == r'\\':
                    ends.append(m.end())
            return [*ends, len(text)]
        stream = io.StringIO(text, newline='')
        for line in stream:
            if line.strip() and not line.lstrip().startswith(('#', 'Table:', '--- ')):
                if not any(d in line for d in ',;\t|') and stream.tell() == second:
                    continue
                break
        else:
            return None
        delim = max(('\t', '|', ',', ';'), key=line.count)
        if delim not in line:
            return None
        stream.seek(stream.tell()-len(line))
        reader = csv.reader(stream, delimiter=delim, strict=True)
        header = next(reader)
        ends = [0, stream.tell()]
        for row in reader:
            if row and len(row) != len(header):
                return [0, len(text)] if delim in '\t|' or '"' in text else None
            ends.append(stream.tell())
        return ends if len(ends) > 2 else None
    except (IndexError, ValueError, RecursionError, expat.ExpatError, csv.Error, StopIteration):
        return [0, len(text)]


def expand(cuts, a, b):
    return cuts[bisect_right(cuts, a)-1], cuts[bisect_left(cuts, b)]


def passage_cells(passage):
    """One delimited row with its own printed header. Preserve empty fields."""
    if not isinstance(passage, dict):
        return []
    head, body = passage.get('header'), passage.get('passage')
    if not isinstance(head, str) or not isinstance(body, str) or not head or not body:
        return []
    if '\\' in head or '\n' in head.strip():
        return []
    delim = max(('\t', ',', ';', '|'), key=head.count)
    if delim not in head:
        return []
    try:
        reader = csv.reader(io.StringIO(head.rstrip('\r\n')+'\n'+body, newline=''),
                            delimiter=delim, strict=True)
        cols, values = next(reader), next(reader)
        if next(reader, None) is not None or len(cols) != len(values):
            return []
        cols = [c.strip() for c in cols]
        if len(cols) < 2 or not all(cols) or len(set(cols)) != len(cols):
            return []
        return list(zip(cols, (v.strip() for v in values)))
    except (csv.Error, StopIteration):
        return []
