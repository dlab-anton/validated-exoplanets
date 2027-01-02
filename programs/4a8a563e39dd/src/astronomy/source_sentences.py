"""Reproducible quotations from saved reading hits. No model or private shelf at replay."""
import csv
import columns
from functools import lru_cache
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext
import hashlib
import html
import io
import json
import math
import re

FILE = "finding_sources.json"
LINK = f"[source](record/{FILE})"
REPLIES = "[record](record/doubts.json)"


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def absent_quote(hit, finding, place):
    name = " ".join(filter(None, (finding.get("id"), finding.get("key"))))
    return ValueError(f"quote absent from source hit {hit['hash']} for finding {name} in {place}")


def save_hit(hit, finding, work, url):
    """Bind a finding to the actual input, never to a reader's explanation of it."""
    text = hit.get("excerpt") or ""
    key = digest(" ".join(text.split()))[:16]
    if not text.strip() or key != hit.get("hash") or key != finding.get("hash"):
        raise ValueError("missing or changed source hit")
    a = next((a for a in hit.get("addresses") or () if a.get("url") == url), None)
    if not a:
        raise ValueError("missing source address")
    place = a.get("id") or a.get("part") or url
    quote = (finding.get("exact_text") or finding.get("quote") or "").strip()
    # Whitespace in the reader's locator may differ. Save the original slice.
    start, end = 0, len(text)
    structured = hit.get("kind") == "table" or table(text, False) is not None
    if quote:
        locator = r"\s+".join(map(re.escape, quote.split()))
        if quote[0].isalnum():
            locator = r"(?<!\w)" + locator
        if quote[-1].isalnum():
            locator += r"(?!\w)"
        match = re.search(locator, text)
        if match:
            start, end = match.span()
        elif not structured:
            raise absent_quote(hit, finding, place)
    if not work or not re.fullmatch(r"https?://[^/\s?#<>]+(?:[/?#][^\s<>]*)?", url):
        raise ValueError("missing work or address")
    # Never copy a paper into the record. Preserve the parent fingerprint and
    # exact offsets, alongside the independently hashed public passage.
    parent = digest(text)
    if not structured:
        if not quote:
            raise ValueError("no quotation located in prose")
        text = text[start:end]
    return dict(work=work, url=url, file=place, part=a.get("part") or "",
                parent_sha256=parent, sliced=not structured,
                version=a.get("version") or "", key=finding.get("key"), hit=key,
                sha256=digest(text), excerpt=text, span=[start, end],
                table=hit.get("kind") == "table")


def save_row(row, work, url, key):
    """A judge may have preserved the complete archived row and file version."""
    names, values = row["columns"], row["values"]
    if not names or not all(names) or len(names) != len(values) or len(set(names)) != len(names):
        raise ValueError("ambiguous saved row")
    if not row.get("version") or not row.get("place"):
        raise ValueError("unversioned saved row")
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerows([names, values])
    text = out.getvalue()
    h = digest(" ".join(text.split()))[:16]
    hit = dict(hash=h, excerpt=text, kind="table", addresses=[dict(
        url=url, id=row["place"], part=row.get("part"), version=row["version"])])
    saved = save_hit(hit, dict(hash=h, key=key), work, url)
    saved.update(legend_file=columns.legend_file(row), csv_row=True)
    return saved


def saved_cells(text):
    """Read what save_row wrote. Its separator is known, so a table of one column reads as well."""
    stream = io.StringIO(text, newline="")
    try:
        names = next(csv.reader(stream, strict=True))
        body = stream.read()
        rows = list(csv.reader(io.StringIO(body, newline=""), strict=True))
    except (csv.Error, StopIteration):
        rows = []
    if len(rows) != 1 or len(rows[0]) != len(names):
        raise ValueError("invalid logical row")
    return [(name.strip(), value.strip()) for name, value in zip(names, rows[0])], body


def json_cells(line):
    # Keep original spellings (in particular scientific notation and trailing zeroes).
    decoder = json.JSONDecoder()
    i = 1
    cells = []
    while i < len(line):
        i = re.compile(r"\s*").match(line, i).end()
        name, i = decoder.raw_decode(line, i)
        i = re.compile(r"\s*:\s*").match(line, i).end()
        _, end = decoder.raw_decode(line, i)
        cells.append((name, line[i:end]))
        i = re.compile(r"\s*").match(line, end).end()
        if line[i] == "}":
            return cells
        i += 1
    return []


def table(text, is_table):
    """Only split a complete, unambiguous row. Otherwise retain the passage as a quote."""
    lines = text.splitlines()
    if text.strip().startswith("{") and "\n" in text.strip():
        try:
            obj = json.loads(text)
            if isinstance(obj, dict) and obj:
                return 1, json_cells(text.strip()), {}
        except ValueError:
            return None
    if lines and lines[-1].strip().startswith("{"):
        line = lines[-1].strip()
        try:
            obj = json.loads(line)
        except ValueError:
            return None
        if isinstance(obj, dict) and obj:
            return len(lines), json_cells(line), {}
    if not is_table or len(lines) < 2:
        return None
    head, row = lines[-2:]
    for sep in sorted((" | ", "\t", ","), key=head.count, reverse=True):
        if sep not in head:
            continue
        if sep == " | " and row.endswith(" |"):
            row += " "
        if sep == ",":
            try:
                keys, values = csv.reader([head, row], strict=True)
            except csv.Error:
                return None
        else:
            keys, values = head.split(sep), row.split(sep)
        keys = [k.strip() for k in keys]
        if len(keys) == len(values) and all(keys) and len(set(keys)) == len(keys):
            return len(lines), list(zip(keys, values)), columns.inline_definitions(lines[:-2])
        return None


def facts(source):
    text = source["excerpt"]
    if digest(text) != source["sha256"] or (not source["sliced"] and (
            digest(text) != source["parent_sha256"] or digest(" ".join(text.split()))[:16] != source["hit"])):
        raise ValueError("changed finding source")
    start, end = source["span"]
    if source["sliced"]:
        if start < 0 or end-start != len(text):
            raise ValueError("invalid source offsets")
        start, end = 0, len(text)
    if not 0 <= start < end <= len(text):
        raise ValueError("empty or invalid quote")
    if source.get("csv_row"):
        cells, body = saved_cells(text)
        parsed = 2, cells, {}
    else:
        parsed = None if source["sliced"] else table(text, source["table"])
    if parsed:
        row, cells, legend = parsed
        if source.get("csv_row"):
            quote = body.removesuffix("\r\n")
        elif row == 1 and text.strip().startswith("{"):
            quote = text.strip()
        else:
            quote = text.splitlines()[row-1]
        for column, (name, value) in enumerate(cells, 1):
            if value.strip():
                definition = legend.get(name) or columns.cited_definition(source.get("legend_file"), name, value)
                note = source.get("descriptions", {}).get(name)
                if note and not definition:
                    if note["value"] != value.strip():
                        raise ValueError("description attached to a different code")
                    quote_text = note["quote"]
                    meaning = quote_text.split('" [', 1)[0].lstrip('"')
                    # Some legends give all codes on one line. Keep only the
                    # clause for this code, while preserving the full source.
                    cases = re.findall(r"(?:^|[:;]\s*)"+re.escape(value.strip())+r"---([^;]+)", meaning)
                    if len(cases) == 1:
                        meaning = cases[0]
                    definition = dict(meaning=meaning, quote=quote_text, code=value, unit="", limit=None)
                yield dict(row=row, column=column, name=name, value=value,
                           comparison=comparison(name, definition),
                           definition=definition, quote=quote)
        if any(v.strip() for _, v in cells):
            return
    yield dict(row=text.count("\n", 0, start)+1, column=None, name=None,
               value=text[start:end], definition=None, quote=text[start:end])


# Reader tokens locate cells. Only the source can supply a concern.
NUMBER = re.compile(r"(?<![\w.+-])[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?(?!\w|\.\d)")
LABEL = re.compile(r"(?:.*[_ ])?(?:disp(?:osition)?|label|class|prediction|flag|status|classification|cls|result|verdict)$", re.I)
OTHER = re.compile(r"note|comment|reason|remark|warning|flag|caveat", re.I)


def value_of(f):
    v = f["value"].strip()
    if v.startswith('"') and v.endswith('"'):
        try:
            return json.loads(v)
        except ValueError:
            pass
    return v


def point_to(source, answers):
    """Save only attested tokens, without publishing private reader reasoning."""
    tokens = {}
    for answer in answers:
        if not answer:
            continue
        for match in NUMBER.finditer(answer):
            try:
                tokens.setdefault(Decimal(match[0]), match[0])
            except InvalidOperation:
                continue
    matches = {}
    for f in facts(source):
        if not f["column"]:
            continue
        value = value_of(f)
        if NUMBER.fullmatch(value):
            try:
                token = tokens.get(Decimal(value))
            except InvalidOperation:
                continue
        elif value and value[0] not in "[{" and len(value) <= 240:
            token = next((m[0] for a in answers if a and
                          (m := re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", a, re.I))), None)
        else:
            continue
        if token is not None:
            matches[str(f["column"])] = token
    source["matches"] = matches


def comparison(name, definition):
    """Keep a program comparison separate from the publisher's definition."""
    import rulebook
    import verdict
    note = definition or {}
    if note.get("code") not in (None, "*"):
        return None
    topic, direction = "odds", "higher"
    field = name.strip().casefold().replace(" ", "_")
    meaning = re.sub(r" \(limit [^()]+\)$", "", note.get("meaning", "")).strip(" .").casefold().replace("-", " ")
    if field in ("nfpp", "nfpp_mean", "nfpp_max") or meaning == "nearby false positive probability":
        topic, label, limit = "nearby", "chance of a nearby source", verdict.NFPP
    elif field in ("fpp", "fpp_mean", "false_positive_probability") or meaning == "false positive probability":
        label, limit = "chance of another cause", verdict.FPP
    elif field in ("ruwe", "gaia_ruwe") or meaning in ("renormalised unit weight error", "renormalized unit weight error"):
        topic, label, limit = "companion", "Gaia fit to one star", rulebook.RUWE
    elif field in ("p_target", "cs_p_target", "target_probability", "source_target") or meaning == "probability that the target is the source":
        # where.answer requires the combined probability of all other
        # stars to be below 1/(1+exp(SURE/2)) for ON TARGET.
        topic, direction = "position", "lower"
        label, limit = "chance the dip is on this star", 1 - 1/(1+math.exp(rulebook.PIXEL_SURE/2))
    else:
        return None
    if note.get("limit") is not None:
        return dict(topic=topic, direction=note.get("direction") or direction,
                    limit=note["limit"], program=False)
    unit = note.get("unit", "").casefold()
    if unit in ("%", "percent") and topic != "companion":
        limit *= 100
    elif unit not in ("", "1", "---"):
        return None
    if field.endswith(("_mean", "_max")):
        label = ("mean " if field.endswith("_mean") else "maximum ") + label
    return dict(topic=topic, direction=direction, limit=str(limit), program=True, label=label)


def relation(f):
    note = f.get("comparison") or f["definition"] or {}
    if note.get("limit") is None:
        return
    try:
        x, boundary = Decimal(value_of(f)), Decimal(note["limit"])
    except InvalidOperation:
        return
    if x.is_finite() and boundary.is_finite():
        return "above" if x > boundary else "below" if x < boundary else "equal to"


# A reference to a test, a bare code, or a reader's class is not a finding.
# A code can speak through the publisher's saved explanation of that value.
CONCERN = re.compile(
    r"\b(?:false[ -](?:positive|alarm)(?! (?:probability|rate|test))|uncertain|rejected|"
    r"secondary eclipse|eclipsing binary|likely EB|possible EB|not a planet|"
    r"(?:planet(?:ary)?(?: candidate)? or |possible |likely )binary|"
    r"(?:obvious|ambiguous) detection of (?:SB2|a companion)|ambiguous|"
    r"(?:companion|blend) (?:found|detected)|possible companion|off[ -]target|shifted centroid|unexplained offset|"
    r"(?:offset|centroid) (?:in \w+ )?(?:is )?unexplained|"
    r"(?:RV|radial.velocity) (?:variable|statistics disagree)|"
    r"(?:another|different) period|waves detected)\b|\bRUWE\s*>\s*\d", re.I)
NEGATED = re.compile(
    r"\b(?:no|not|never|without|exclude[ds]?|ruled? out|no evidence (?:for|of))\b"
    r"(?:\s+(?:an?|the|any|possible|likely|significant|detected|of|for|detection))*\s*$", re.I)


def concern_topics(text):
    matches = [m[0] for m in CONCERN.finditer(text)
               if not NEGATED.search(text[:m.start()]) and
               not re.match(r"\s+(?:(?:is|was) )?(?:ruled out|excluded|not detected|test\b|search\b)", text[m.end():], re.I)]
    if not matches:
        return []
    topics = [kind for kind, pattern in (
        ("eclipse", r"eclips|\bEB\b"), ("position", r"centroid|offset|off[ -]target|blend"),
        ("companion", r"companion|radial.velocity|\bRV\b|RUWE|SB2|binary"),
        ("waves", r"waves"), ("period", r"period"), ("odds", r"false[ -]"))
        if re.search(pattern, " ".join(matches), re.I)]
    return topics or ["odds"]  # an explicitly ambiguous or rejected classification


def cell_topics(cell):
    note = cell["definition"] or {}
    name = cell["name"]
    test = cell.get("comparison") or note
    if test.get("limit") is not None:
        rel, direction = relation(cell), test.get("direction")
        if rel and direction in ("higher", "lower"):
            # Published '<' and '>' are strict. An inline 'limit' alone
            # tells us nothing about equality.
            if (rel == "equal to" and "address" in note or
                    rel == {"higher": "above", "lower": "below"}[direction]):
                if test.get("topic"):
                    return [test["topic"]]
                if re.search(r"nfpp|offset|centroid|p_target", name, re.I):
                    return ["position"]
                if re.search(r"ruwe|radial_velocity|rv_scatter", name, re.I):
                    return ["companion"]
                return ["odds"]
        return []
    if note.get("code") not in (None, "*"):
        return concern_topics(note["meaning"])
    if LABEL.fullmatch(name) or OTHER.search(name):
        return concern_topics(value_of(cell))
    return []


def selected(source, cells):
    concerns, context = [], []
    for f in cells:
        value = value_of(f)
        if not value or value.startswith(("[", "{")):
            continue
        token = source.get("matches", {}).get(str(f["column"]))
        if token is not None and token.casefold() != value.casefold() and not (
                NUMBER.fullmatch(value) and NUMBER.fullmatch(token) and Decimal(token) == Decimal(value)):
            raise ValueError("answer and cell differ")
        if topics := cell_topics(f):
            concerns.append((f, topics))
        elif token is not None and not (f["definition"] or {}).get("limit"):
            context.append(f)
    if not concerns:
        return [], []
    # A label must not hide an adverse measurement in another column.
    if any(f.get("comparison") for f, _ in concerns):
        concerns.sort(key=lambda pair: not pair[0].get("comparison"))
        chosen = [f for f, _ in concerns[:4]]
        topics = list(dict.fromkeys(t for _, kinds in concerns[:4] for t in kinds))
        if any(f["name"].lower() == "fpp" for f in chosen):
            error = next((f for f in cells if f["name"].lower() == "e_fpp"
                          and NUMBER.fullmatch(value_of(f))), None)
            if error:
                chosen.append(error)
    else:
        _, topics = concerns[0]
        chosen = [f for f, kinds in concerns if kinds == topics]
    # Context must answer the same question. Never fill spare slots from
    # an unrelated score, flag, identifier or reader match.
    for f in context:
        if any(re.fullmatch(pattern, f["name"], re.I) for kind, pattern in (
                ("position", r"(?:centroid_)?offset(?:_arcsec|_mean)?|nearest_capable_arcsec|p_target|centroid_z"),
                ("companion", r"ruwe|radial_velocity(?:_error)?|rv_scatter"),
                ("period", r"period(?:_err)?|p_d"), ("eclipse", r"secondary_depth|odd_even_sigma"))
               if kind in topics):
            chosen.append(f)
    return chosen[:4], topics


def clause(text):
    """Keep complete clauses only. Never trim a source to a character budget."""
    parts = []
    start = 0
    # A semicolon inside parentheses does not end a clause.
    for m in re.finditer(r"(?<=[.!?;])\s+|\s+—\s+", text):
        part = text[start:m.start()]
        if part.count("(") == part.count(")"):
            parts.append(part.strip())
            start = m.end()
    parts.append(text[start:].strip())
    if embedded := re.search(r"\(([^();]+);\s*https?://", text):
        parts.insert(0, embedded[1])
    short = [p for p in parts if 0 < len(p) <= 240]
    return next((p for p in short if concern_topics(p)), next(iter(short), ""))


def plain_text(text):
    # Preserve intra-word underscores. Do not let a citation create new links.
    text = html.escape(" ".join(html.unescape(text).split()), quote=False)
    return re.sub(r"[\\`*\[\]|~]|(?<!\w)_|_(?!\w)", lambda m: f"&#{ord(m[0])};", text)


def code(text):
    text = " ".join(html.unescape(text).split())    # a cell of a source may come escaped, and in a code span nothing is
    fence = "`" * (1 + max(map(len, re.findall(r"`+", text)), default=0))
    return f"{fence} {text} {fence}" if "`" in text else f"{fence}{text}{fence}"


def display_value(f):
    raw = value_of(f)
    if not NUMBER.fullmatch(raw) or re.fullmatch(r"[+-]?\d+", raw):
        return raw
    if re.search(r"(?:^|[ _])(?:id|tic|kic|epic|koi|toi|date|b?jd|mjd|epoch|period|p_d|period_err)(?:$|[ _])", f["name"], re.I):
        return raw
    number = Decimal(raw)
    if len(number.as_tuple().digits) <= 4:
        return raw
    # Work from the source spelling. A binary float moves decimal ties.
    with localcontext() as ctx:
        ctx.rounding = ROUND_HALF_EVEN
        return format(number, ".4g")


def raven_location(source, cells):
    """An answer about location is context, never a new finding against a planet."""
    if (source.get("reading") or {}).get("rule") not in ("nfpp", "neighbour", "low_positional"):
        return
    # Lafarga et al. (2026), Tables 1 and 2. The Planet-NSFP score
    # concerns non-simulated false positives. Only the positional column
    # gives the probability of the target rather than a nearby source.
    if not re.fullmatch(r"19661443/(?:vet|val|val_rp8)_table[.]csv", source.get("legend_file") or ""):
        return
    position = next((f for f in cells if f["name"] == "prob_positional"), None)
    if not position or not NUMBER.fullmatch(value_of(position)) or not 0 <= Decimal(value_of(position)) <= 1:
        raise ValueError("missing or invalid RAVEN positional probability")
    return dict(position, raven_position=True)


def cell_text(f):
    import plain
    if f.get("raven_position"):
        # Subtract before rounding, especially for probabilities near one.
        percent = (1 - Decimal(value_of(f))) * 100
        return f"their positional estimate gives a {percent:.4g} per cent chance that the light is lost on a nearby star"
    note = f["definition"] or {}
    unit = " " + plain_text(note["unit"]) if note.get("unit") else ""
    shown = display_value(f)
    # A word in a cell is copied from the source, not a sentence of mine. Set it like the column name.
    shown = code(shown) if re.search(r"[A-Za-z]{2}", shown) else plain_text(shown)
    text = f'{code(f["name"])} = {shown}{unit}'
    if note:
        desc = re.sub(r" \(limit [^()]+\)$", "", note["meaning"]).rstrip(".")
        for tex, symbol in ((r"\Delta ", "Δ"), (r"\lesssim", "≲"), (r"\gtrsim", "≳"),
                            (r"\kms", "km/s"), ("~", " "), ("$", "")):
            desc = desc.replace(tex, symbol)
        desc = plain_text(desc)
        text += f" (“{desc}”)" if plain.theirs(desc) else f" ({desc})"    # "our list" is theirs, not mine
    test = f.get("comparison") or note
    if not note and test.get("label"):
        text += f' ({test["label"]})'
    if not note and f["name"].lower() == "e_fpp":
        text += " (its uncertainty)"
    if rel := relation(f):
        if test.get("program"):
            limit = test["limit"]
            if test["topic"] == "position":
                limit = f'about {float(limit):.4g}'
            text += f', {rel} my limit of {limit}{unit}'
        else:
            text += f', {rel} the stated limit of {test["limit"]}{unit}'
    return text


def location(source, number):
    name = source["file"]
    match = re.search(r"(?::|@|, row )(\d+)$", name)
    if match:
        name, number = name[:match.start()], match[1]
    if ", passage " in name or name.startswith("10."):
        return f"row {number} of {code(name)}"
    name = name.rsplit("/", 1)[-1].strip(":")
    return f"row {number} of {code(name)}" if name else f"row {number}"


def looks_like_row(text, file):
    """Headerless rows and formula tables cannot stand in for prose."""
    if re.search(r"\.(csv|tsv)\b", file, re.I) or re.match(r"^\s*(?:\{|\[\s*[\d{])", text):
        return True
    if any(text.count(sep) >= 2 for sep in (" & ", "|", "\t")) or text.count("; ") >= 4:
        return True
    if re.search(r"(?:^|,)\s*[+-]?[\d.]+,\s*[^,]+,", text):
        return True
    return len(re.findall(r"\b\d+\.?\d*\b", text)) >= 5 and not re.search(r"[a-z]{4}", text)


TOPIC_NAMES = {
    "odds": "the chance of another cause", "position": "the place of the dip",
    "nearby": "neighbouring stars", "companion": "a companion",
    "eclipse": "the shape of the dip", "v_shape": "the shape of the dip",
    "snr": "the strength of the signal",
}


def closing_topic(reading):
    # The reader can mark a question open and the judge can then answer it.
    # Only the judge's exact less-information verdict permits the second count.
    import prior
    word = reading.get("judge")
    if word == prior.JUDGE_WORD_LESS_INFO:
        return None
    if word and word != prior.JUDGE_WORD_ANSWERED:
        raise ValueError("unresolved finding judgment")
    if reading.get("companion"):
        return "companion"
    rule = reading.get("rule") or ""
    # Without a specific rule use only the overall chance of another cause.
    return {"centroid": "position", "neighbour": "nearby", "nfpp": "nearby", "rv": "companion",
            "odd_even": "eclipse", "odd_even_time": "eclipse", "secondary": "eclipse",
            "all_light": "snr"}.get(rule, rule if rule in TOPIC_NAMES else "odds")


def render(source):
    reading = source.get("reading") or {}
    topic = closing_topic(reading)
    items = list(facts(source))
    first = items[0]
    cells = items if first["column"] else []
    raw = first["quote"]
    tabular = bool(cells or source["table"] or looks_like_row(raw, source["file"]))
    prose = "" if tabular else clause(raw)
    chosen, topics = selected(source, cells)
    if prose:
        topics = concern_topics(prose)
    place = location(source, first["row"]) if tabular else plain_text(source["file"])
    answer_kind = "against" if topics else "answered" if topic else "listing"
    if not chosen and topic and (position := raven_location(source, cells)):
        chosen, topics = [position], ["nearby"]
    if chosen:
        meaning = ", ".join(map(cell_text, chosen))
    elif prose:
        meaning = f'“{plain_text(prose)}” ({place})'
    else:
        meaning = ("lists this signal in " if tabular else "mentions this signal in ") + place
    who = dict(work=source["work"], version=source["version"], date="", url=source["url"])
    fact = dict(cells=[{k:v for k,v in f.items() if k != "quote"} for f in chosen],
                place=place, prose=prose, topics=topics,
                reply_topics=topics or ([topic] if topic else []))
    yield dict(signal=source["signal"], planet=source["planet"], who=who,
               finding_key=source.get("key"), judge_verdict=reading.get("judge"),
               source="earlier_gate", source_sha256=source["sha256"], fact=fact,
               exact_text=prose, meaning=meaning,
               answer_kind=answer_kind)


def groups(rows, per_source=False):
    """The rows that share a line. per_source (pages made from 2 January 2027): the same words of the same saved source are one finding, under whatever titles the lists name it."""
    by_work, same = {}, {}
    listings = []
    for row in rows:
        topics = row["fact"]["topics"]
        if not topics:
            listings.append(row)
            continue
        work = row["who"]["work"]
        repo = re.match(r"https://github\.com/([^/]+/[^/?#]+)", row["who"]["url"])
        key = (repo[1].casefold() if repo else work, tuple(topics))
        if per_source:
            words = json.dumps([row["who"]["version"] or row["who"]["url"], row["fact"], row["meaning"]], sort_keys=True)
            key = same.setdefault(words, key)
        by_work.setdefault(key, []).append(row)
    found = list(by_work.values())
    if per_source:    # the line shows its first row: the one that names its authors
        found = [sorted(g, key=lambda r: not re.search(r" \(\d{4}\)$", r["who"]["work"])) for g in found]
    return found, listings


def visible(line):
    return html.unescape(re.sub(r"\[([^]]*)\]\((?:<[^>]+>|[^)]*)\)", r"\1", line))


# Keep field names and source spellings in the evidence. Translate them
# only in the visible sentence, after replay has verified the row.
FIELD_LABELS = {
    "cs_p_target": "chance the dip is on this star",
    "centroid_offset_arcsec": "shift in the image",
    "nearest_capable_arcsec": "distance to the nearest possible source",
    "l7_status": "classification", "prediction": "prediction",
    "fpp": "chance of another cause", "e_fpp": "reported uncertainty",
    "false_positive_probability": "chance of another cause",
    "fpp_mean": "mean chance of another cause",
    "nfpp_mean": "mean chance of a nearby source",
    "nfpp_max": "largest chance of a nearby source",
}


def reader_cell(cell):
    key = cell["name"].casefold()
    if key not in FIELD_LABELS:
        return cell_text(cell)
    value = display_value(cell)
    if NUMBER.fullmatch(value):
        number = Decimal(value)
        if number.is_zero() or -4 <= number.adjusted() <= 4:
            value = format(number.normalize(), "f") if number else "0"
    else:
        value = code(value)
    note = cell.get("definition") or {}
    unit = "arcseconds" if key.endswith("_arcsec") else note.get("unit", "")
    text = f"{FIELD_LABELS[key]} {value}" + (f" {plain_text(unit)}" if unit else "")
    if rel := relation(cell):
        # Keep the same comparison and provenance as the saved cell.
        text += f", {rel} " + cell_text(cell).rsplit(f", {rel} ", 1)[1]
    return text


def bullet(group):
    """One representative row, with its own link. Never mix models' cells."""
    def priority(row):
        fact = row["fact"]
        return (bool(fact["cells"]), any(relation(c) for c in fact["cells"]),
                bool(fact["prose"]), len(fact["cells"]))
    row = max(group, key=priority)
    who, fact = row["who"], row["fact"]
    work = plain_text(who["work"])
    if "confirmed" in work.casefold() and (record := re.fullmatch(r"https://zenodo.org/records/(\d+)/?", who["url"])):
        work = f"Zenodo record {record[1]}"
    if len(work) > 93:
        work = work[:91].rsplit(" ", 1)[0] + "…"
    def label(title):
        prefix = f'- {row["planet"]}, [{title}](<{who["url"]}>)'
        if len(group) > 1:
            prefix += f" ({len(group)} findings, one shown)"
        return prefix
    prefix = label(work)
    suffix = f" ({LINK})"
    if any(c["definition"] for c in fact["cells"]):
        suffix += " ([definition](record/doubts.json))"
    parts = [reader_cell(c) for c in fact["cells"]] or [row["meaning"]]
    while len(parts) > 1 and len(visible(prefix + ", ".join(parts) + suffix)) > 346:
        parts.pop()
    body = parts[0] + "".join(". " + p[:1].upper() + p[1:] for p in parts[1:])
    if len(visible(prefix + body + suffix)) > 346:
        room = 345 - len(visible(label("") + body + suffix))
        prefix = label(work[:room].rsplit(" ", 1)[0] + "…" if room > 8 else "work")
    if (note := (fact["cells"] or [{}])[0].get("definition")) and len(visible(prefix + body + suffix)) > 346:
        # A publisher may explain all values of a column at once. Keep the sentences on this value, the link has them all.
        cell = fact["cells"][0]
        on = [x for x in re.split(r"(?<=[.;]) ", note["meaning"])
              if re.search(rf"(?<!\w){re.escape(display_value(cell))}(?!\w)", x)]
        body = reader_cell(dict(cell, definition=dict(note, meaning=" ".join(on)) if on else None))
    if fact["prose"] and len(visible(prefix + body + suffix)) > 346:
        body = f'“{plain_text(fact["prose"])}”'
    if len(visible(prefix + body + suffix)) > 346:
        raise ValueError("no short, faithful citation")
    stop = "" if body.endswith(".") else "."
    return f"{prefix}: {body}{stop}{suffix}"


def closing(planet, rows, topics, measurements):
    answered = [r for r in rows if r["answer_kind"] != "listing"]
    n, m = len(answered), len(rows) - len(answered)
    parts = [f"{planet} —"]
    if n:
        works = len({r["who"]["work"] for r in answered})
        names = list(dict.fromkeys(label for key, label in TOPIC_NAMES.items() if key in topics))
        subject = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
        parts.append(f"{n} more finding{'s' if n != 1 else ''} ({works} work{'s' if works != 1 else ''}) "
                     f"could count against it: {subject}. My own measurements answer "
                     + ("each one." if n > 1 else "it."))
        if measurements:
            values = ". ".join(m[:1].upper()+m[1:] for m in measurements)
            parts.append(values[0].upper() + values[1:] + ".")
    if m:
        verbs = "lists it or says" if m == 1 else "list it or say"
        if n:
            parts.append(f"{m} more {verbs} less than my own data.")
        else:
            parts.append(f"I found {m} other {'entry' if m == 1 else 'entries'}. None raises a further objection.")
    return " ".join(parts + [f"({REPLIES})"])


def inventory(sources):
    return {"format": "finding-sources-v3", "sources": sources,
            "sha256": digest(json.dumps(sources, sort_keys=True))}


def unpack(doc):
    if doc.get("format") != "finding-sources-v3" or not isinstance(doc.get("sources"), list):
        raise ValueError("missing or invalid finding source inventory")
    if doc.get("sha256") != digest(json.dumps(doc["sources"], sort_keys=True)):
        raise ValueError("changed finding source inventory")
    return doc["sources"]


def replay(rows, doc):
    expected = []
    definitions_seen = {}
    for src in unpack(doc):
        # Listings and hidden columns still participate in consistency checks.
        for fact in facts(src):
            definition = fact["definition"]
            if not definition:
                continue
            key = (src["url"], src["part"] or re.sub(r":\d+$", "", src["file"]), fact["name"], definition.get("code"))
            if definitions_seen.setdefault(key, definition["quote"]) != definition["quote"]:
                raise ValueError("conflicting catalogue column definitions")
        expected.extend(render(src))
    if len(expected) != len(rows) or any(
            any(row.get(k) != v for k, v in item.items())
            for row, item in zip(rows, expected)):
        raise ValueError("finding facts differ from saved sources")
    return expected


def closing_counts(sources, rows, judgments=None):
    """Count by original verdict, independently of grouping and topic selection.

    The batch has the judge file. Offline replay has only the exact word
    saved for each key in the checksummed inventory.
    """
    import prior
    counts = {}
    for src, row in zip(sources, rows, strict=True):
        word = (src.get("reading") or {}).get("judge")
        if judgments is not None:
            original = judgments.get(src.get("key"), {}).get("verdict")
            if original != word:
                raise ValueError("finding differs from judge file")
        if word and word not in prior.JUDGE_WORDS_OUR_SIDE:
            raise ValueError("unresolved finding judgment")
        if row["fact"]["topics"]:
            continue
        less = word == prior.JUDGE_WORD_LESS_INFO
        if less != (row["answer_kind"] == "listing"):
            raise ValueError("finding moved between closing counts")
        count = counts.setdefault(src["planet"], [0, 0, set()])
        count[int(less)] += 1
        if not less:
            count[2].add(src["work"])
    return {name: (n, m, len(works)) for name, (n, m, works) in counts.items()}


def check(record, page):
    """Inventory precedes extraction, so omitting a fact from both outputs still fails."""
    try:
        if old := seal(record):
            stored = record/"doubts.json"
            doc = json.loads(stored.read_text()) if stored.exists() else {}
            if doc.get("pair_sources"):
                import doubts
                numbers = list(json.loads((record/"how.json").read_text())["signals"])
                section = historical_section(record, old, doc, numbers)
                old = dict(old, section_sha256=digest("\n".join(section)+"\n"))
            how = json.loads((record/"how.json").read_text()) if (record/"how.json").exists() else {}
            if how.get("supplementary_odds") or "earlier_why" in how:
                import starfolder
                generated = starfolder.page(record.parent)
            if how.get("supplementary_odds"):
                heading = "## Later comparison with published odds"
                if section_text(page, heading) != section_text(generated, heading):
                    return ["changed supplementary odds"]
            if old["why_sha256"] and "earlier_why" in how:
                # Only the two generated bullets about the exam and the rule
                # count may be refreshed. The cited comparison stays verbatim.
                heading = old["why_heading"]
                earlier = how["earlier_why"]
                current = section_text(page, heading)
                if current != section_text(generated, heading):
                    return ["changed explanation for the validation"]
                if not current or not earlier:
                    return ["missing historical comparison"]
                before, now = earlier.splitlines(keepends=True), current.splitlines(keepends=True)
                generated_points = ("- Two independent programs found ", "- TRICERATOPS (a statistical validation program) estimates ")
                for a, b in zip(before, now, strict=True):
                    if a != b and not any(a.startswith(prefix) and b.startswith(prefix) for prefix in generated_points):
                        return ["changed historical comparison"]
                page = page.replace(current, earlier, 1)
            return check_seal(page, old)
        doc = record/"doubts.json"
        stored = json.loads(doc.read_text()) if doc.exists() else {}
        rows = stored.get("doubts") or []
        if stored.get("other_fpp"):
            return ["prior FPP prose needs saved finding sources"]
        path = record/FILE
        if not path.exists() and not rows and LINK not in page and REPLIES not in page and "## What others doubted" not in page:
            return []
        if not path.exists() and rows:
            return ["missing saved finding sources"]
        sources = json.loads(path.read_text()) if path.exists() else inventory([])
        expected = replay(rows, sources)
        counts = closing_counts(sources["sources"], rows)
        import doubts
        # Count independently of the page formatter, including repeated
        # rows of one catalogue. Recheck the saved reply against the record.
        replies = {}
        for item, saved in zip(expected, rows):
            topics = tuple(item["fact"]["reply_topics"])
            specific = not item["fact"]["topics"]
            key = item["signal"], topics, specific
            if key not in replies:
                parts = doubts.answers(record, item["signal"], set(topics), specific=specific) if topics else []
                replies[key] = ", ".join(parts)
            if (saved.get("our_measurement") or {}).get("text") != replies[key]:
                return ["finding answer differs from measurements"]
        how = record/"how.json"
        numbers = list(json.loads(how.read_text()).get("signals", {})) if how.is_file() else []
        section = doubts.record_section(record, stored, numbers)
        lines = page.splitlines()
        counted = 0
        for line in lines:
            if REPLIES in line:
                name = line.partition(" — ")[0]
                first = re.search(r"(\d+) more findings? \((\d+) works?\) could count against it", line)
                second = re.search(r"(\d+) more lists? it or says? less than my own data", line)
                if not second:
                    second = re.search(r"I found (\d+) other entr(?:y|ies)", line)
                n, works = map(int, first.groups()) if first else (0, 0)
                m = int(second[1]) if second else 0
                if counts.pop(name, None) != (n, m, works):
                    return ["finding sentences disagree with judge closing counts"]
                counted += n + m
            elif LINK in line and line.startswith("- ") and not line.startswith("- What I measure"):
                grouped = re.search(r"\((\d+) findings, one shown\): ", line)
                counted += int(grouped[1]) if grouped else 1
        if counts or counted != len(expected):
            return ["finding sentences do not account for all saved sources"]
        if [line for line in lines if LINK in line] != [line for line in section if LINK in line]:
            return ["finding sentences or count differ from saved sources"]
        if not section or lines.count(section[0]) != 1:
            return ["unexpected or missing findings section"]
        start = lines.index(section[0])
        end = next((i for i in range(start+1, len(lines)) if lines[i].startswith("## ")), len(lines))
        if "\n".join(lines[start:end]).rstrip("\n") != "\n".join(section).rstrip("\n"):
            return ["findings section differs from saved sources"]
    except (ValueError, KeyError, TypeError, OSError, AttributeError, IndexError) as exc:
        return [f"invalid finding sources: {exc}"]
    return []


def section_text(page, heading):
    """Include the original line breaks and any repeated heading in the seal."""
    return "".join(m[0] for m in re.finditer(
        r"^"+re.escape(heading)+r"(?=\n|\Z).*?(?=^## |\Z)", page, re.M | re.S))


@lru_cache(maxsize=1)
def historical():
    with Path(__file__).with_name("finding_seals.csv").open(newline="", encoding="utf8") as stream:
        return {(r["star"], r["version"]): r for r in csv.DictReader(stream)}


def seal(record):
    """Only a recorded historical edition, including a reprint of its sealed findings."""
    version = record.parent/"VERSION"
    if version.is_file() and not (record/FILE).exists():
        how = record/"how.json"
        edition = json.loads(how.read_text()).get("findings_edition") if how.exists() else None
        return historical().get((record.parent.name, edition or version.read_text().strip()))


def historical_section(record, edition, doc, numbers):
    """For an amendment, verify the entire original challenge before a correction."""
    import doubts
    how = json.loads((record/"how.json").read_text()) if (record/"how.json").exists() else {}
    extra = how.get("supplementary_odds", [])
    lines = _original_section(record, edition, doc, [n for n in numbers if n not in extra])
    if extra:
        comparison = doubts.record_section(record, {}, extra)
        if not comparison:
            raise ValueError("missing supplementary odds")
        lines += ["## Later comparison with published odds", *comparison[1:]]
    return lines


def _original_section(record, edition, doc, numbers):
    import doubts
    import public_repairs
    lines = doubts.record_section(record, doc, numbers)
    if digest("\n".join(lines) + ("\n" if lines else "")) != edition["section_sha256"]:
        # Older editions printed long replies in one paragraph.
        import refereed
        ref = refereed.star_bullets(record, numbers)
        told = {(str(e["signal"]).zfill(2), e.get("cite")) for e in
                json.loads((record/"refereed_odds.json").read_text())["entries"]
                if e.get("above")} if ref else set()
        for known in ({}, dict(failing=doubts.failed_rules(record)[0])):    # the page of a withdrawn planet also names the rule that fails
            section = doubts.star_section(doc, told, **known)
            lines = [doubts.HEADING, "", *ref, *(section[2:] or [""])] if ref else section
            if digest("\n".join(lines) + ("\n" if lines else "")) == edition["section_sha256"]:
                break
        else:
            raise ValueError("cannot reproduce the sealed findings section")
    if not doc.get("pair_sources"):
        return lines
    return doubts.record_section(record, public_repairs.corrected_doubts(doc), numbers)


def check_seal(page, old):
    import doubts
    if (LINK in page or REPLIES in page or digest(section_text(page, doubts.HEADING)) != old["section_sha256"]
            or old["why_sha256"] and digest(section_text(page, old["why_heading"])) != old["why_sha256"]):
        return ["sealed findings section changed"]
    return []
