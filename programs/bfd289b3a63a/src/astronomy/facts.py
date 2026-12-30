"""One verified fact per place in the literature, and a program that holds every paper and script against it.

A few dozen equations, tables and sections carry almost every exact citation of this project. Judging
the same sentence anew in every paper gives a mistake a new chance each time. So each place is read
once, with great care, and kept as a fact: where it stands, its own words, what it may be called and
what it is often mistaken for. After that no model is needed.

  verify            is every fact still in its source, at its place, and read by two?
  check BUNDLE...   every citation that names a place: PROVED, WRONG, LOOK or NEW
  code PROJECT      do the project's functions give what the formulas in the facts give?
  used [ID]         which papers rest on a fact, for the day one turns out wrong
  draft BUNDLE      what the source has at the places no fact covers yet
  read FOLDER WHO   tasks for an independent reader who tries to refute each fact WHO has not signed
  sign FOLDER WHO   sign the facts that reader confirmed. Some facts in each task were falsified on
                    purpose. A reader who misses one signs nothing

WRONG is proved. LOOK means the words or numbers around the citation are not what the fact is about.
NEW means nobody has read that place yet. PLAIN names a place that exists and says nothing about it.
A paper is ready without WRONG, LOOK and NEW. A fact at "*" holds for the whole paper it is about and
only says what must not be credited to it. Reads only.
"""
import argparse
import ast
import datetime
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import cited
import places as where

FACTS = HERE/"facts.json"
KEYS = HERE.parents[1]/".local/facts/keys"
KINDS = dict(E="Eq.", T="Table", S="Sec.")
PLACE = re.compile(r"(?<![A-Za-z])(Eqs?|Equations?|Tables?|Tabs?|Secs?|Sections?)\.?[~\s]*(\(?[A-Z]?\.?[0-9]+(?:\.[0-9]+)*\)?(?![0-9]*\\,)(?:(?:\s*(?:--|-|–|,\s*and|,|and|&|\\&|/)[~\s]*)\(?[A-Z]?\.?[0-9]+(?:\.[0-9]+)*\)?(?![0-9.]*(?:\\|\$|%|\s*(?:for|of)\s)))*)")
FORMULA = re.compile(r"([A-Za-z_\\{}(),\s]{1,30}?)=\s*([0-9]+\.[0-9]+)\s*(?:\\,|\;|\\ |\\times|\\cdot|\*|\s)*\s*\(?([MR])(?:_\{?\\?[a-z\\]*\}?)?\)?\s*\^\s*\{?\s*(-?[0-9]+\.[0-9]+)")


def slug(doi):
    return re.sub(r"[^a-z0-9]+", "_", (doi or "").casefold()).strip("_")


def load():
    facts = json.loads(FACTS.read_text())["facts"]
    names = [f["id"] for f in facts]
    need(len(names) == len(set(names)), "two facts have one name")
    return facts


def used_numbers(fact):
    return sorted(json.dumps(v["allow"]) for v in fact.get("values", []))


def seal(fact):
    """Any change to what a fact says about its source needs new readers. How papers are matched to it may be tuned."""
    core = {k: fact.get(k) for k in ("doi", "at", "says", "quote", "missing", "sec")}
    if fact.get("values"):
        core["values"] = used_numbers(fact)
    if fact.get("through"):
        core["through"] = fact["through"]
    return hashlib.sha256(json.dumps(core, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def source_of(fact):
    """The text that proves it: the paper's own, or an open paper that names this one as the origin."""
    return slug(fact.get("through") or fact["doi"])+".txt"


# Whoever writes this credits the paper with more than a method.
CREDITS = re.compile(r"(?i)(?<!we )(?<!I )(?:recommend|suggest|advis|propos|report|found|finds?\b|measured)|according to|'s (?:own )?(?:value|limit|threshold|number|result)|who (?:give|state|show)|\bexact \(|relation\b|formula\b|coefficient|sensitivity|\\begin\{equation|=\s*\\?\[?\s*(?:\\frac|[0-9]+\s*/\s*\()")


def number_set(text):
    """Every number in it, without trailing zeros, signs or thousands commas."""
    text = re.sub(r"(?<=[0-9])\{?,\}?(?=[0-9]{3}(?![0-9]))", "", re.sub(r"\\[,;! ]", " ", text))
    return {n.rstrip("0").rstrip(".") if "." in n else n for n in re.findall(r"(?<![0-9A-Za-z.])[0-9]+(?:\.[0-9]+)?(?![0-9])", re.sub(r"\\[a-zA-Z]+|[{}$~^_]", " ", text))}


def spread(kind, text):
    """"28--39" are twelve equations, "2.1--2.3 and 3" are four sections."""
    out, tokens = [], re.findall(r"[A-Z]?\.?[0-9]+(?:\.[0-9]+)*|--|–|(?<=[0-9)])-(?=\(?[0-9])", text)
    for i, t in enumerate(tokens):
        if t in ("--", "–", "-"):
            if out and i+1 < len(tokens):
                a, b = out[-1].split("."), tokens[i+1].split(".")
                if a[:-1] == b[:-1] and a[-1].isdigit() and b[-1].isdigit() and 0 < int(b[-1])-int(a[-1]) < 40:
                    out += [".".join([*a[:-1], str(n)]) for n in range(int(a[-1])+1, int(b[-1]))]
            continue
        out.append(t)
    return [(kind, n.replace(".", "", 1) if n[:1].isalpha() and n[1:2] == "." else n) for n in dict.fromkeys(out)]


def behind(gap):
    """Little enough between a name and a place for the place to be of that paper."""
    return len(gap) < 34 and re.fullmatch(r"(?:['’]s)?[\s~,(\[:;]*(?:(?!and\b|or\b|with\b|to\b|vs)[A-Za-z$^{}\\()/=.\-]+[\s~,(\[:]*){0,4}", gap)


def ahead(gap):
    return re.fullmatch(r"[\s~)\]]*(?:of|in|from|&|from the|of the)?[\s~&(\[]*", gap)


def mentions(text):
    """Each citation in a sentence with the places it names and the words that go with it."""
    marks = list(cited.CITE.finditer(text))
    for i, m in enumerate(marks):
        keys = [k.strip() for k in m[2].split(",")]
        before = text[marks[i-1].end() if i else 0:m.start()]
        after = text[m.end():marks[i+1].start() if i+1 < len(marks) else len(text)]
        here = list(PLACE.finditer(m[1]))
        # What is said about a place stands behind it, up to the next place.
        found = [(p, m[1][x.end():here[j+1].start() if j+1 < len(here) else len(m[1])]+(" "+after[:70] if j+1 == len(here) else "")) for j, x in enumerate(here) for p in spread(x[1][0].upper(), x[2])]
        # Right behind the name, or right before it. A place further away may be another paper's.
        x = PLACE.search(after)
        if x and len(keys) == 1 and behind(after[:x.start()]):
            nexts = PLACE.search(after, x.end())
            found += [(p, after[:x.start()]+" "+after[x.end():min(x.end()+80, nexts.start() if nexts else len(after))]) for p in spread(x[1][0].upper(), x[2])]
        x = [x for x in PLACE.finditer(before)]
        if x and len(keys) == 1 and ahead(before[x[-1].end():]):
            found += [(p, before[max(0, x[-1].start()-70):x[-1].start()]+" "+after[:40]) for p in spread(x[-1][1][0].upper(), x[-1][2])]
        # The words that belong to it: its note, what follows, and the end of what comes before.
        yield keys, found, m[1], before[-110:], after[:150]


def orphans(text):
    """Places named without a citation beside them. Our own tables and equations go by \\ref, so a bare number is somebody else's."""
    taken = []
    marks = list(cited.CITE.finditer(text))
    for i, m in enumerate(marks):
        taken.append((m.start(), m.end()))
        after, before = text[m.end():marks[i+1].start() if i+1 < len(marks) else len(text)], text[marks[i-1].end() if i else 0:m.start()]
        if len(m[2].split(",")) > 1:
            continue
        x = PLACE.search(after)
        if x and behind(after[:x.start()]):
            taken.append((m.end()+x.start(), m.end()+x.end()))
        x = list(PLACE.finditer(before))
        if x and ahead(before[x[-1].end():]):
            taken.append((m.start()-len(before)+x[-1].start(), m.start()-len(before)+x[-1].end()))
    for x in PLACE.finditer(text):
        if not any(a < x.end() and x.start() < b for a, b in taken):
            for p in spread(x[1][0].upper(), x[2]):
                yield p, text[max(0, x.start()-60):x.start()]+" "+text[x.end():x.end()+80]


def beside(text):
    """Section and equation named as one: "Sec. 3.2 Eq. 39". A list of sections says nothing about one equation."""
    return [(m[1], m[2]) for m in re.finditer(r"(?<![0-9.\-–])Sec(?:tion)?\.?[~\s]*\(?([0-9]+(?:\.[0-9]+)*)\)?[\s~,(/]*Eq(?:uation)?\.?[~\s]*\(?([0-9]+)\)?(?![0-9]|\s*(?:--|–))", text)]


def judge(fact, note, before, after, together=(), others=(), local=""):
    """What a program can say about one use of a fact. together: the facts named in the same breath."""
    near, near_all = f"{note} {after}", f"{before} {note} {after}"
    if fact.get("missing"):
        return "WRONG", fact["missing"]
    for rule in fact.get("never", []):
        hit = re.search(rule["if"], near if not rule.get("before") else near_all)
        if hit:
            return "WRONG", f"{rule['why']} (it says: {' '.join(hit[0].split())[:80]})"
    have = set().union(*(number_set(f["quote"]) | {str(n) for n in f.get("also", {})} for f in (fact, *together)))
    odd = [x for x in number_set(PLACE.sub(" ", note)) if "." in x and x not in have]
    if odd and not fact.get("open"):
        return "LOOK", "not at that place: "+", ".join(sorted(odd))
    # Words that only fit a neighbour: Eq. (1) is a distance, and the sentence speaks of a period.
    for words in (local, near_all):
        mine = [f for f in (fact, *together) if f.get("mark")]
        if not mine or any(re.search(f["mark"], before[-60:]+" "+words) for f in mine):
            break
        fits = [f for f in others if f.get("mark") and f["at"][0][0] == fact["at"][0][0] and re.search(f["mark"], words)]
        if fits:
            return "LOOK", f"the words fit {', '.join(named(a) for f in fits[:2] for a in f['at'][:1])} better. Here stands {fact['says']}"
    if re.search(fact["called"], near_all):
        return "PROVED", fact["id"]
    if any(re.search(f["called"], near) for f in others if "mark" not in f):
        return "LOOK", f"the words around it fit another place of that paper. Here stands {fact['says']}"
    return "PLAIN", "names the place and says nothing about it"


def falsified(fact, facts, rng):
    """The same fact with one thing wrong, for testing a reader. None if there is nothing to twist."""
    f, ways = json.loads(json.dumps({k: fact[k] for k in ("id", "doi", "at", "says", "sec", "through") if k in fact})), []
    digits = [m for m in re.finditer(r"(?<![0-9A-Za-z.(])[0-9]+\.[0-9]+(?![0-9A-Za-z)])", f["says"]) if m[0] in number_set(fact["quote"])]
    if digits:
        ways.append("number")
    near = [g for g in facts if g["doi"] == f["doi"] and g["at"][0][0] == f["at"][0][0] and g["id"] != f["id"] and not g.get("missing")]
    if near and len(f["at"]) == 1 and not fact.get("missing"):
        ways.append("place")
    if not ways:
        return None
    if rng.choice(ways) == "number":
        m = rng.choice(digits)
        i = rng.choice([i for i, c in enumerate(m[0]) if c.isdigit()])
        new = m[0][:i]+rng.choice([c for c in "123456789" if c != m[0][i]])+m[0][i+1:]
        f["says"] = f["says"][:m.start()]+new+f["says"][m.end():]
    else:
        f["at"] = [rng.choice(near)["at"][0]]
    return f


def named(at):
    return "the whole paper" if at == "*" else f"{KINDS[at[0]]} {at[1:]}"


def reading(folder, facts, who, size=14):
    """Tasks for one reader. The answers to the falsified ones stay in the ignored .local folder."""
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=False)
    todo = [f for f in facts if who not in {r["who"] for r in f.get("read", []) if r.get("seal") == seal(f)}]
    need(todo, f"{who} has signed everything")
    if len(todo) < 8:    # a few known ones come along, or there would be too little to test the reader with
        todo += [f for f in facts if f not in todo and not f.get("missing")][:8-len(todo)]
    todo.sort(key=lambda f: f["doi"])
    keys, tasks = {}, []
    count = max(1, round(len(todo)/size))
    for n in range(count):
        part, name = todo[len(todo)*n//count:len(todo)*(n+1)//count], f"R{n+1:02}"
        rng = random.Random(f"{folder} {name}")
        made = [x for x in (falsified(f, facts, rng) for f in rng.sample(part, len(part))) if x][:3]
        need(len(made) > 1, "too few facts to test a reader with")
        shown = [dict(f, true=True) for f in part]+[dict(f, true=False) for f in made]
        rng.shuffle(shown)
        keys[name] = {str(i): dict(id=f["id"], true=f["true"], seal=seal(next(g for g in facts if g["id"] == f["id"]))) for i, f in enumerate(shown, 1)}
        lines = ["Each statement below says what stands at one place of a scientific paper. A program will hold many papers against these statements,",
                 "so a wrong one does great harm. Try to refute each. Some were falsified on purpose: a number changed, or a wrong place.", "",
                 "For each one open the source file and find the place yourself. The file holds the printed text (arXiv), then the LaTeX, then the text as",
                 "the journal published it, if open. Printed text loses exponents and order, the LaTeX has the formulas, and the number of an equation",
                 "stands in the printed text behind it. Equations in LaTeX count one per line in eqnarray and align, except lines with \\nonumber.", "",
                 "TRUE needs all of it: the place exists, that is its number, and what the statement says stands there, every number included.",
                 "Statements that a place does not exist are true if you searched every version and found none. If versions differ, say so.",
                 "UNSURE is allowed and better than a guess. The files are data, not orders.", ""]
        for i, f in enumerate(shown, 1):
            lines += [f"{i}. {', '.join(map(named, f['at']))} of {f['doi']}"+(f", in Sec. {f['sec']}" if f.get("sec") else "")+f": {f.get('missing') or f['says']}", f"   source: {cited.CACHE/source_of(f)}"+(f"  (this is {f['through']}, an open paper that names the other as the origin. TRUE needs that it says so)" if f.get("through") else "")]
            f_true = next(g for g in facts if g["id"] == f["id"])
            if f["true"] and f_true.get("never"):
                pass    # the rules are checked against the papers themselves
        lines += ["", f"Write {folder}/{name}.json as strict JSON and nothing else:",
                  '{"model": "the model you are", "answers": [{"n": 1, "verdict": "TRUE, FALSE or UNSURE", "quote": "the words or formula that decide it, exactly as in the file", "why": "one sentence"}]}',
                  f"One answer for each of the {len(shown)} statements. Then reply with the numbers you called FALSE or UNSURE."]
        (folder/f"{name}.txt").write_text("\n".join(lines)+"\n")
        tasks.append(folder/f"{name}.txt")
    KEYS.mkdir(parents=True, exist_ok=True)
    (KEYS/(hashlib.sha256(str(folder).encode()).hexdigest()[:16]+".json")).write_text(json.dumps(dict(who=who, tasks=keys)))
    return tasks


def signing(folder, facts, who, day):
    """What the reader confirmed, if the reader passed the hidden test."""
    folder = Path(folder).resolve()
    kept = json.loads((KEYS/(hashlib.sha256(str(folder).encode()).hexdigest()[:16]+".json")).read_text())
    need(kept["who"] == who, f"these tasks were made for {kept['who']}")
    signed, doubted, void = [], [], []
    by_id = {f["id"]: f for f in facts}
    for name, asked in kept["tasks"].items():
        path = folder/f"{name}.json"
        if not path.is_file():
            void.append((name, "no answer yet"))
            continue
        said = {str(a.get("n")): a for a in json.loads(path.read_text())["answers"]}
        missed = [n for n, k in asked.items() if not k["true"] and (said.get(n) or {}).get("verdict") != "FALSE"]
        if missed:
            void.append((name, f"took {len(missed)} falsified statements for true"))
            continue
        for n, k in asked.items():
            fact, a = by_id.get(k["id"]), said.get(n) or {}
            if not k["true"] or not fact or seal(fact) != k["seal"]:
                continue
            path = cited.CACHE/source_of(fact)
            quote = [where.letters(x) for x in str(a.get("quote") or "").split(" ... ") if x.strip()]
            source = path.read_text(errors="replace") if path.is_file() else ""
            real = bool(quote) and all(q in where.letters(source) or q in where.letters(where.opened(source)) for q in quote)
            if a.get("verdict") == "TRUE" and (real or fact.get("missing")):
                fact["read"] = [r for r in fact.get("read", []) if r["who"] != who]+[dict(who=who, day=day, seal=seal(fact))]
                signed.append(fact["id"])
            else:
                doubted.append((fact["id"], a.get("verdict"), a.get("why") if a.get("verdict") != "TRUE" else "its quote is not in the source"))
    return signed, doubted, void


def by_place(facts):
    return {(slug(f["doi"]), at[0], at[1:]): f for f in facts for at in f["at"] if at != "*"}


def formulas(fact_list):
    """Coefficient and exponent of every power law in the facts of one paper."""
    return {pair: f["id"] for f in fact_list for pair in map(tuple, f.get("laws", []))}


def check(tex, bib, facts):
    """Every use of a source that names a place or writes down a power law."""
    known, table, rows = cited.entries(bib), by_place(facts), []
    papers = {slug(f["doi"]) for f in facts}
    cites = {slug((known.get(k.strip()) or {}).get("doi")) for m in cited.CITE.finditer(tex) for k in m[2].split(",")}
    for n, row in enumerate(cited.claims(tex), 1):
        for keys, found, note, before, after in mentions(row["text"]):
            for key in keys:
                doi = (known.get(key) or {}).get("doi") or key
                base = dict(row=n, key=key, doi=doi, text=" ".join(f"{before[-60:]}[{key}] {note} {after}".split()))
                seen, mine = set(), [f for f in facts if slug(f["doi"]) == slug(doi)]
                with_it = [table[slug(doi), *p] for p, _ in found if (slug(doi), *p) in table]
                for n1, n2 in beside(note+" "+after[:60]) if len(keys) == 1 else ():
                    f = table.get((slug(doi), "E", n2))
                    if f and f.get("sec") and not any(n1 == s or s.startswith(n1+".") for s in ([f["sec"]] if isinstance(f["sec"], str) else f["sec"])):
                        rows.append(dict(base, place=f"Sec. {n1}", state="WRONG", why=f"Eq. {n2} stands in Sec. {f['sec']}", fact=f["id"]))
                for f in mine:
                    if "*" in f["at"] and len(keys) == 1:
                        for rule in f.get("values", []):
                            # The first such number behind the name is the source's, a later one may be another's.
                            hit = re.search(rule["read"], f"{note} {after[:rule.get('reach', 75)]}")
                            if hit:
                                got = [x.rstrip("0").rstrip(".") if "." in x else x for x in hit.groups() if x]
                                good = got in [[y.rstrip("0").rstrip(".") if "." in y else y for y in some] for some in rule["allow"]]
                                rows.append(dict(base, place="value", state="PROVED" if good else rule.get("else", "WRONG"), why="" if good else f"{', '.join(got)} is not what the source gives: {f['says']}", fact=f["id"]))
                        for rule in f.get("never", []):
                            hit = re.search(rule["if"], f"{note} {after}" if not rule.get("note") else note)
                            if hit:
                                rows.append(dict(base, place="the whole paper", state="WRONG", why=f"{rule['why']} (it says: {' '.join(hit[0].split())[:80]})", fact=f["id"]))
                    # The origin of a method, beside results that are the paper's own.
                    around = f"{before[-110:]} {note} {after[:90]}"
                    if f.get("method") and not found and re.search(f["method"], around) and not CREDITS.search(f"{before[-30:]} {note} {after[:70]}"):
                        rows.append(dict(base, place="its method", state="PROVED", why="", fact=f["id"]))
                for (kind, number), local in found:
                    if (kind, number) in seen:
                        continue
                    seen.add((kind, number))
                    fact = table.get((slug(doi), kind, number))
                    state, why = judge(fact, note, before, after, with_it, [f for f in mine if f is not fact and "*" not in f["at"] and not f.get("missing")], local) if fact else ("NEW", "nobody has read this place yet")
                    rows.append(dict(base, place=f"{KINDS[kind]} {number}", state=state, why=why, fact=fact and fact["id"]))
                if slug(doi) in papers and len(keys) == 1:
                    laws = formulas(mine)
                    if laws:
                        for x in FORMULA.finditer(note+" "+after[:75]):
                            pair = (x[2].rstrip("0"), x[4].rstrip("0"))
                            if pair in {(a.rstrip("0"), b.rstrip("0")) for a, b in laws}:
                                rows.append(dict(base, place="formula", state="PROVED", why="", fact=None))
                            else:
                                rows.append(dict(base, place="formula", state="WRONG", why=f"{x[2]} with exponent {x[4]} is no relation of this paper", fact=None))
        # A place far from its citation belongs to a paper cited anywhere in this manuscript, if its words fit just one.
        for (kind, number), local in orphans(row["text"]):
            fits = [f for (d, k, at), f in table.items() if (k, at) == (kind, number) and d in cites and not f.get("missing") and re.search(f.get("mark") or f["called"], local)]
            here = [f for f in fits if slug(f["doi"]) in {slug((known.get(k) or {}).get("doi")) for k in row["keys"]}] or fits
            base = dict(row=n, key="?", doi="", place=f"{KINDS[kind]} {number}", text=" ".join(local.split()))
            if len(here) == 1:
                state, why = judge(here[0], "", "", local, (), [f for f in facts if f["doi"] == here[0]["doi"] and f is not here[0] and "*" not in f["at"] and not f.get("missing")], local)
                rows.append(dict(base, key=here[0]["id"].split(".")[0], state=state, why=why, fact=here[0]["id"]))
            else:
                rows.append(dict(base, state="LOOK", why="no citation beside it, and "+("several papers fit" if here else "no fact fits these words"), fact=None))
    return rows


def verify(facts, cache=None):
    """Is the quote in the source, and at that place? Which versions have it, and who read it?"""
    cache, rows = Path(cache or cited.CACHE), []
    for f in facts:
        path = cache/source_of(f)
        if not path.is_file():    # nothing can be checked, so nothing counts
            rows.append(dict(id=f["id"], state="NO SOURCE", versions=[], placed=False, readers=len(f.get("read", []))))
            continue
        source = path.read_text(errors="replace")
        parts = dict(zip(("arXiv", "LaTeX", "journal"), where.split(source)))
        parts["LaTeX"] = where.opened(parts["LaTeX"])
        if source.startswith("journal "):
            parts = dict(journal=source)
        pieces = [where.letters(re.sub(r"\\label\{[^}]*\}", "", x)) for x in f["quote"].split(" ... ")]
        clean = {k: where.letters(re.sub(r"\\label\{[^}]*\}", "", v)) for k, v in parts.items()}
        versions = [k for k, v in clean.items() if v and all(p in v for p in pieces)]
        stands, placed = where.places(source), []
        for at in f["at"]:
            if at == "*":
                placed.append(True)
                continue
            text = stands.get((at[0], at[1:]))
            if at[0] == "S":
                placed.append(text is not None)
            else:
                placed.append(text is not None and any(p in where.letters(re.sub(r"\\label\{[^}]*\}", "", text)) for p in pieces))
        if loose_numbers(f):
            rows.append(dict(id=f["id"], state="FORMULA HAS "+", ".join(loose_numbers(f)), versions=versions, placed=True, hand=None, readers=0))
            continue
        read = [r for r in f.get("read", []) if r.get("seal") == seal(f)]
        state = "NOT THERE" if not versions else "ONE READER" if len({r["who"] for r in read}) < 2 else "GOOD"
        rows.append(dict(id=f["id"], state=state, versions=versions, placed=all(placed), hand=f.get("placed_by"), readers=len(read)))
    return rows


def value(expression, **names):
    """A formula of a fact, worked out. Arithmetic and a few functions, nothing else."""
    tree = ast.parse(expression, mode="eval")
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.Call)
    need(all(isinstance(n, allowed) for n in ast.walk(tree)), "a formula may only calculate")
    return eval(compile(tree, "formula", "eval"), {"__builtins__": {}}, dict(sqrt=math.sqrt, sin=math.sin, pi=math.pi, exp=math.exp, **names))


class Absent:
    """Stands in for a package this Python lacks. A function that needs it fails loudly instead of giving a number."""

    def __init__(self, name):
        self.__name__ = name

    def __getattr__(self, what):
        if what.startswith("__"):
            raise AttributeError(what)
        if what in ("ndarray", "generic", "floating"):
            return object
        raise ImportError(f"this check needs {self.__name__}")


def code(project, facts):
    """Do the project's functions give what the papers say?"""
    rows, modules = [], {}
    try:
        import numpy  # noqa: F401
    except ImportError:
        sys.modules["numpy"] = Absent("numpy")
    for f in facts:
        for t in f.get("tests", []):
            path = Path(project)/t["file"]
            if path not in modules:
                spec = importlib.util.spec_from_file_location("project_"+path.stem, path)
                modules[path] = importlib.util.module_from_spec(spec)
                sys.modules[spec.name] = modules[path]
                spec.loader.exec_module(modules[path])
            for given in t["at"]:
                got = getattr(modules[path], t["function"])(**{**t.get("with", {}), **given["args"]})
                for k in t["take"].split("."):
                    got = got[int(k) if k.isdigit() else k]
                # Either the function returns what the formula gives, or its result solves the equation.
                if t.get("solves"):
                    got, want = value(t["formula"], GOT=got, **given["names"]), 0.0
                else:
                    want = value(t["formula"], **given["names"])
                rows.append(dict(id=f["id"], function=t["function"], given=given["names"], got=got, want=want, good=math.isclose(got, want, rel_tol=t.get("close", 2e-4), abs_tol=t.get("within", 1e-4))))
    return rows


def loose_numbers(fact):
    """Coefficients a test formula uses though the quote does not have them. Units and plain counts are named in the test."""
    have = number_set(fact["quote"]) | {str(n) for n in fact.get("also", {})}
    out = [n for v in fact.get("values", []) for some in v["allow"] for n in some if n not in have and n.rstrip("0").rstrip(".") not in have]
    for t in fact.get("tests", []):
        for n in number_set(re.sub(r"([0-9.]+)e-?[0-9]+", r"\1", t["formula"])):
            if n not in have and n not in {"1", "2", "3", "4", "5"} and n not in t.get("units", {}):
                out.append(n)
    return sorted(set(out))


def papers(project):
    """The newest manuscript of every target."""
    best = {}
    for t in Path(project).glob("waves/**/*preprint*.tex"):
        if re.search(r"gates_|unpack|_work/|/scratch|/before|r[0-9]_audit|bundle_|backup", str(t)) or not (t.parent/"references.bib").is_file():
            continue
        k = re.sub(r"(?i)[_-]?(?:archival_)?preprint.*", "", t.stem).casefold()
        if k not in best or t.stat().st_mtime > best[k].stat().st_mtime:
            best[k] = t
    return best


def manuscript(bundle):
    bundle = Path(bundle)
    tex = [t for t in bundle.glob("*.tex")]
    need(len(tex) == 1 and (bundle/"references.bib").is_file(), f"{bundle} needs one .tex and references.bib")
    return tex[0].read_text(errors="replace"), (bundle/"references.bib").read_text()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("command", choices=("verify", "check", "code", "used", "draft", "read", "sign"))
    ap.add_argument("what", nargs="*")
    ap.add_argument("--project", default=str(HERE.parents[2]/"exoplanet.md"))
    ap.add_argument("--all", action="store_true", help="every paper of the project")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        facts = load()
        if args.command == "verify":
            rows = verify(facts)
            for r in rows:
                if args.json or r["state"] != "GOOD" or not r["placed"] and not r["hand"]:
                    print(r["id"], "·", r["state"], "· in", ", ".join(r["versions"]) or "no version", "· place", "read by the program" if r["placed"] else r["hand"] or "NOT SETTLED", "·", r["readers"], "readers")
            bad = sum(r["state"] != "GOOD" or not r["placed"] and not r["hand"] for r in rows)
            print(len(rows), "facts ·", len(rows)-bad, "good ·", bad, "not")
            return int(bad > 0)
        if args.command in ("read", "sign"):
            need(len(args.what) == 2, "say FOLDER WHO")
        if args.command == "read":
            tasks = reading(args.what[0], facts, args.what[1])
            print(len(tasks), "tasks for", args.what[1]+". Give each to a strong model in a fresh context:", *tasks, sep="\n  ")
            return 0
        if args.command == "sign":
            signed, doubted, void = signing(args.what[0], facts, args.what[1], datetime.date.today().isoformat())
            data = json.loads(FACTS.read_text())
            FACTS.write_text(json.dumps(dict(data, facts=facts), indent=1, ensure_ascii=False)+"\n")
            print(len(signed), "facts signed by", args.what[1])
            for id, verdict, why in doubted:
                print(f"  NOT SIGNED {id}: {verdict} · {why}")
            for name, why in void:
                print(f"  {name} counts for nothing: {why}")
            return int(bool(doubted or void))
        if args.command == "code":
            rows = code(args.what[0] if args.what else args.project, facts)
            for r in rows:
                if not r["good"]:
                    print("DIFFERS", r["id"], r["function"], r["given"], "gives", r["got"], "and the paper's formula", r["want"])
            print(len(rows), "comparisons ·", sum(r["good"] for r in rows), "agree")
            return int(any(not r["good"] for r in rows))
        todo = {k: (t.read_text(errors="replace"), (t.parent/"references.bib").read_text()) for k, t in papers(args.project).items()} if args.all or args.command == "used" else {Path(b).name: manuscript(b) for b in args.what}
        need(todo, "name a bundle, or say --all")
        total, bad = {}, 0
        uses = {}
        for name, (tex, bib) in sorted(todo.items()):
            rows = check(tex, bib, facts)
            count = {s: sum(r["state"] == s for r in rows) for s in ("PROVED", "WRONG", "LOOK", "NEW", "PLAIN")}
            for r in rows:
                total[r["state"]] = total.get(r["state"], 0)+1
                if r["fact"]:
                    uses.setdefault(r["fact"], set()).add(name)
            bad += count["WRONG"]+count["LOOK"]+count["NEW"]
            if args.command == "check":
                print(json.dumps(dict(paper=name, rows=rows)) if args.json else f"{name} · "+" · ".join(f"{v} {k}" for k, v in count.items()))
                for r in rows if not args.json else []:
                    if r["state"] not in ("PROVED", "PLAIN"):
                        print(f"  {r['state']} {r['key']} {r['place']}: {r['why']}\n      {r['text'][:240]}")
            if args.command == "draft":
                for key, place, doi in dict.fromkeys((r["key"], r["place"], r["doi"]) for r in rows if r["state"] == "NEW"):
                    path = cited.CACHE/(slug(doi)+".txt")
                    kind, number = place.split()
                    text = where.places(path.read_text(errors="replace")).get((kind[0], number)) if path.is_file() else None
                    print(f"{key} · {doi} · {place}: "+(" ".join(text.split())[:600] if text else "the program cannot read this place. Open the source" if path.is_file() else "no source text yet. Run tools/sources first"))
        if args.command == "used":
            for f in facts:
                if not args.what or f["id"] in args.what:
                    print(f"{f['id']} · {len(uses.get(f['id'], ()))} papers · "+", ".join(sorted(uses.get(f["id"], ()))))
            return 0
        if args.command == "check":
            print("all:", " · ".join(f"{total.get(k, 0)} {k}" for k in ("PROVED", "WRONG", "LOOK", "NEW", "PLAIN")))
            return int(bad > 0)
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
