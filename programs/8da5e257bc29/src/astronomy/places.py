"""What stands in Table 2, Eq. (8) or Sec. 3.1 of a source? Read from its LaTeX, numbered as printed.

A table or section gets its number from the printed text, by its caption or title. An equation gets
it from the sentences that point to it: the LaTeX says "Equation \\ref{ab}" where the print says
"Equation 7". Without such a sentence equations are counted, and only trusted when the count ends at
the highest number printed. What cannot be numbered for certain is left out: this feeds proofs, and a
wrong number here would call a true citation false.
"""
import re
import unicodedata

import cited

FLOAT = re.compile(r"\\begin\{((?:side(?:ways)?|long|deluxe|w?rap)?table\*?|deluxetable\*?|longtable\*?|longrotatetable)\}(.*?)\\end\{\1\}", re.S)
MATH = re.compile(r"\\begin\{(equation|eqnarray|align|gather|multline|alignat|flalign)(\*?)\}(.*?)\\end\{\1\2\}|\\\[.*?\\\]", re.S)
SHORT = re.compile(r"\\(?:newcommand|renewcommand|def|providecommand)\*?\s*\{?\\([a-zA-Z]+)\}?\s*\{(\s*\\(?:begin|end)\s*\{(?:equation|eqnarray|align|gather|multline)\*?\}\s*)\}")


def letters(text):
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if c.isalnum() and not unicodedata.combining(c)).casefold()


def braces(text, at):
    """The content of the {...} that opens at this place."""
    depth = 0
    for i in range(at, len(text)):
        if text[i] == "{" and text[i-1:i] != "\\":
            depth += 1
        elif text[i] == "}" and text[i-1:i] != "\\":
            depth -= 1
            if not depth:
                return text[at+1:i]
    return ""


def plain(tex):
    """LaTeX as the reader sees it, roughly: commands go, their arguments stay."""
    tex = re.sub(r"\\(?:label|ref|cite[a-z]*|footnote[a-z]*|tablenotemark)\*?(?:\[[^\]]*\])*\{[^{}]*\}", " ", tex)
    return re.sub(r"[{}$~]|\\[a-zA-Z]+\*?|\\.", " ", tex)


def split(source):
    """The printed texts and the LaTeX of a source file."""
    head, _, rest = source.partition(cited.TYPED)
    latex, _, journal = rest.partition(cited.JOURNAL)
    if not rest:
        head, _, journal = source.partition(cited.JOURNAL)
    return head, latex, journal.partition(cited.BESIDE)[0]


def opened(latex):
    """Authors shorten \\begin{equation} to things like \\be, and \\nonumber to \\nn."""
    for name in re.findall(r"\\(?:newcommand|renewcommand|def|providecommand)\*?\s*\{?\\([a-zA-Z]+)\}?\s*\{\s*\\(?:nonumber|notag)\s*(?:\\\\)?\s*\}", latex):
        latex = re.sub(rf"\\{name}(?![a-zA-Z])", lambda _: r"\nonumber", latex)
    for name in re.findall(r"\\(?:newcommand|renewcommand|def|providecommand)\*?\s*\{?\\([a-zA-Z]+)\}?\s*(?:\[1\]|#1)\s*\{\s*\\label\{#1\}\s*\}", latex):
        latex = re.sub(rf"\\{name}\{{", lambda _: r"\label{", latex)
    for name, what in SHORT.findall(latex):
        latex = re.sub(rf"\\{name}(?![a-zA-Z])", lambda _: what.strip(), re.sub(rf"\\(?:newcommand|renewcommand|def|providecommand)\*?\s*\{{?\\{name}\}}?\s*\{{\s*\\(?:begin|end)\s*\{{[a-z*]+\}}\s*\}}", "", latex))
    return latex


def pointed(printed, latex):
    """The printed number of each label, from the words around every place that points to it. All must agree."""
    streams, found = [letters(re.sub(r"-\n(?=[a-z])", "", t)) for t in printed], {}
    marks = list(re.finditer(r"\\(?:eq)?ref\*?\{([^{}]+)\}", latex))
    for m in marks:
        before = letters(plain(re.sub(r"\\(?:eq)?ref\*?\{[^{}]+\}", "\n", latex[max(0, m.start()-90):m.start()]).split("\n")[-1]))[-20:]
        after = letters(plain(re.sub(r"\\(?:eq)?ref\*?\{[^{}]+\}|\$", "\n", latex[m.end():m.end()+60]).split("\n")[0]))[:7]
        if len(before) < 12 or len(after) < 4 or after[0].isdigit():
            continue
        for s in streams:
            for x in re.finditer(re.escape(before)+r"([a-z]?[0-9]{1,3})"+re.escape(after), s):
                found.setdefault(m[1], []).append(x[1].upper())
    return {k: v[0] for k, v in found.items() if len(set(v)) == 1}


def tables(printed, latex):
    """Number and content of each table, by its caption. Only if the printed versions agree on the number."""
    seen = {}
    for text in printed:
        for m in re.finditer(r"(?i)\btable\s+([A-Z]?\.?[0-9]+)\s*[.:|]?\s", text):
            seen.setdefault(letters(text[m.end():m.end()+140])[:24], set()).add(m[1].upper())
    out, twice = {}, set()
    for m in FLOAT.finditer(latex):
        at = re.search(r"\\(?:table)?caption\*?(?:\[[^\]]*\])?\s*\{", m[2])
        title = letters(plain(braces(m[2], at.end()-1)))[:24] if at else ""
        numbers = seen.get(title, set()) if len(title) > 11 else set()
        if len(numbers) == 1:
            n, = numbers
            twice |= {n} & set(out)
            out[n] = m[2]
    return {n: t for n, t in out.items() if n not in twice}


def equations(printed, latex):
    """Every numbered equation that a sentence points to, and all of them if the count ends where the printed numbers end."""
    body = latex.partition("\\begin{document}")[2] or latex
    end = re.search(r"\\appendix\b|\\begin\{appendix|\\begin\{thebibliography", body)
    body, rows, blocks = body[:end.start()] if end else body, [], []
    for m in MATH.finditer(body):
        if not m[1] or m[2]:
            continue
        lines = [m[3]] if m[1] in ("equation", "multline") else re.split(r"\\\\(?:\[[^\]]*\])?", m[3])
        rows += [x for x in lines if x.strip() and not re.search(r"\\(?:nonumber|notag)\b", x) and re.sub(r"\\label\{[^}]*\}|\s", "", x)]
        blocks.append(m[3])
        if re.search(r"\\tag\b", m[3]):
            rows = rows[:-1]
    if not rows:
        return {}
    names = pointed(printed, latex)
    # A block of lines usually has a number per line, but some journals print one for the block.
    return max((counted(printed, names, x) for x in (rows, blocks)), key=len)


def counted(printed, names, rows):
    named, twice = {}, set()
    for i, x in enumerate(rows):
        for label in re.findall(r"\\label\{([^{}]+)\}", x):
            if label in names:
                twice |= {names[label]} & set(named)
                named[names[label]] = i
    named = {n: i for n, i in named.items() if n not in twice}
    plainly = sorted((int(n), i) for n, i in named.items() if n.isdigit())
    if any(b[1] <= a[1] for a, b in zip(plainly, plainly[1:])):
        return {}    # numbers that do not rise with the text are misread
    out = {n: rows[i] for n, i in named.items()}
    # Between two known ones the rest can be counted too, if the count fits.
    for (n, i), (m, j) in zip(plainly, plainly[1:]):
        if m-n == j-i:
            out.update({str(n+k): rows[i+k] for k in range(1, m-n)})
    if plainly and plainly[0][0] == plainly[0][1]+1:
        out.update({str(k+1): rows[k] for k in range(plainly[0][1])})
    ends = set()
    for text in printed:
        numbers = {int(n) for n in re.findall(r"(?m)(?:^|\s)\(([0-9]{1,3})\)\s*$", text)}
        last = 0
        while last+1 in numbers or last+2 in numbers:    # one can hide in the noise of a PDF
            last += 1
        ends.add(last)
        if last and last == len(rows) and all(named[n] == int(n)-1 for n in named if n.isdigit()):
            return {**out, **{str(n): x for n, x in enumerate(rows, 1)}}
    if plainly and max(ends)-plainly[-1][0] == len(rows)-1-plainly[-1][1]:
        out.update({str(plainly[-1][0]+k): rows[plainly[-1][1]+k] for k in range(1, max(ends)-plainly[-1][0]+1)})
    return out


def sections(printed, latex):
    out, twice = {}, set()
    for m in re.finditer(r"\\((?:sub){0,2}section)(?:\[[^\]]*\])?\s*\{", latex):
        title = braces(latex, m.end()-1)
        name = letters(plain(title))
        if len(name) < 6:
            continue
        found = set()
        for text in printed:
            found |= {x[1].rstrip(".") for x in re.finditer(r"(?m)^\s*((?:[0-9]+|[A-Z])(?:\.[0-9]+)*)\.?\s+(\S.*)$", text) if letters(x[2])[:18] == name[:18]}
        if len(found) == 1:
            n, = found
            twice |= {n} & set(out)
            out[n] = " ".join(plain(title).split())
    return {n: t for n, t in out.items() if n not in twice}


def places(source):
    head, latex, journal = split(source)
    printed, latex = [x for x in (head, journal) if len(x) > 2000], opened(latex)
    if len(latex) < 2000 or not printed:
        return {}
    return {**{("T", n): t for n, t in tables(printed, latex).items()}, **{("E", n): t for n, t in equations(printed, latex).items()},
            **{("S", n): t for n, t in sections(printed, latex).items()}}
