"""What are our numbers based on? Each limit and each formula names a paper, and here the paper itself is asked.

  tools/basis fetch      brings the papers that basis.json names into .local/library: the PDF as it came, its text, address, day and checksum
  tools/basis check      does every number of our programs stand in the paper it names, and every quoted passage? Exit 1 if not
  tools/basis find WORDS     where do these words stand in the papers?

basis.json holds the claims. A claim about numbers has to hold in both places: the program has to use the number, and the paper has to print it. The papers themselves
are not part of the repository, because they belong to their publishers. What a check cannot see, for example whether a formula is used for the right kind of star, is for a reader.
"""
import argparse
import ast
import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import time
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import archives

SHELF = HERE.parents[1]/".local/library"
HOLDS, BROKEN, OPEN = "HOLDS", "BROKEN", "NOT CHECKED"


def works():
    return json.loads((HERE/"basis.json").read_text())


def bring(url):
    return archives.load(url, 120)


def words_of(pdf):
    """The text of a PDF twice: as it runs, and as it is laid out. Tables of two columns come out whole only in one of them."""
    return "\n\f\n".join(subprocess.run(["pdftotext", *how, str(pdf), "-"], capture_output=True, text=True, check=True).stdout for how in ([], ["-layout"]))


def fetch(shelf=SHELF, get=bring, text=words_of, say=print, sleep=time.sleep):
    shelf = Path(shelf)
    shelf.mkdir(parents=True, exist_ok=True)
    for key, w in works()["works"].items():
        if w.get("tables"):    # only its tables are used, and they were held against the archive
            continue
        pdf, about = shelf/f"{key}.pdf", shelf/f"{key}.json"
        if pdf.is_file() and about.is_file() and hashlib.sha256(pdf.read_bytes()).hexdigest() == json.loads(about.read_text())["sha256"]:
            continue
        url = w.get("url") or f"https://arxiv.org/pdf/{w['arxiv']}"
        try:
            body = get(url)
            need(body[:5] == b"%PDF-", "the answer is no PDF")
            pdf.write_bytes(body)
            (shelf/f"{key}.txt").write_text(text(pdf))
        except Exception as exc:    # noqa: one paper that does not come leaves its claims open, and the others go on
            pdf.unlink(missing_ok=True)
            say(f"  {key}: {type(exc).__name__}: {str(exc)[:120]}")
            continue
        about.write_text(json.dumps(dict(url=url, at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), sha256=hashlib.sha256(body).hexdigest(), bytes=len(body)), indent=1)+"\n")
        say(f"  {key}: {len(body)/1e6:.1f} MB")
        sleep(3)


def flat(text):
    """Letters, digits and signs only, so that line breaks, hyphens and the many kinds of minus do not matter."""
    text = unicodedata.normalize("NFKC", text).lower().replace("−", "-").replace("–", "-").replace("≤", "<=").replace("≥", ">=")
    return re.sub(r"[^a-z0-9<>=.%]", "", re.sub(r"-\s*\n\s*", "", text))


def literals(program):
    """Every number that stands in a program, without its sign."""
    return {abs(float(n.value)) for n in ast.walk(ast.parse((HERE/program).read_text())) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)}


def places(x, text):
    """Where does this number stand in the text? 6.731e-5 may be printed as 6.731 with a power of ten beside it, .4284 as 0.4284, and .029 as 2.9 per cent."""
    forms = {f"{x:.10g}", f"{x:.9e}".split("e")[0].rstrip("0").rstrip("."), f"{100*x:.10g}", f"{1000*x:.10g}"}
    one = "|".join(sorted({r"0*"+re.escape(f.lstrip("0") or "0")+r"0*" for f in forms}, key=len, reverse=True))
    return [m.start() for m in re.finditer(r"(?<![\d.])(?:"+one+r")(?!\d)(?!\.\d)", text)]


def printed(x, text):
    return bool(places(x, text))


ROOM = 6000    # signs, about a page. The numbers of one formula or table stand that close together, and a number that only happens to be somewhere else is no proof


def together(numbers, text):
    """The shortest piece of the text that has all of these numbers, or None."""
    where = sorted((at, k) for k, x in enumerate(numbers) for at in places(x, text))
    have, best, left = {}, None, 0
    for at, k in where:
        have[k] = have.get(k, 0)+1
        while len(have) == len(numbers):
            first, j = where[left]
            best = min(best if best is not None else math.inf, at-first)
            have[j] -= 1
            if not have[j]:
                del have[j]
            left += 1
    return best


def check(shelf=SHELF, book=None):
    """[(state, claim, why)]."""
    book, out, texts, used = book or works(), [], {}, {}
    for key in book["works"]:
        p = Path(shelf)/f"{key}.txt"
        texts[key] = p.read_text() if p.is_file() else None
    for c in book["claims"]:
        what, text = f"{c['program']}: {c['what']}", texts.get(c["work"])
        need(c["work"] in book["works"], f"{c['work']} is not among the works")
        if text is None:
            out.append((OPEN, what, f"{c['work']} is not in the library: tools/basis fetch"))
            continue
        used.setdefault(c["program"], literals(c["program"]))
        wrong = [f"the program does not use {x}" for x in c.get("numbers", []) if not any(math.isclose(abs(x), y, rel_tol=1e-9) for y in used[c["program"]])]
        wrong += [f"{c['work']} does not print {x}" for x in c.get("numbers", []) if x and not c.get("in_words") and not printed(abs(x), text)]
        real = sorted({abs(x) for x in c.get("numbers", []) if x}) if not c.get("in_words") else []
        if not wrong and len(real) > 2:
            span = together(real, text)
            if span is None or span > c.get("room", ROOM):
                wrong.append(f"{c['work']} has these numbers, but not in one place ({span} signs apart)")
        wrong += [f"{c['work']} does not say \"{q}\"" for q in c.get("says", []) if flat(q) not in flat(text)]
        need(c.get("numbers") or c.get("says"), f"{what}: a claim without a number or a passage")
        out.append((BROKEN if wrong else HOLDS, what, "; ".join(wrong) or f"{c['work']}, {c['place']}"))
    return out


def cited():
    """Every work that the text can cite and that carries a number or a method of ours has to be in the library."""
    text = (HERE/"words.py").read_text()
    return sorted(set(re.findall(r"[A-Z][a-zA-Z]+(?:19|20)\d\d", " ".join(re.findall(r"citep\{+([^}]*)\}", text))+" "+" ".join(re.findall(r'"([A-Z][a-zA-Z]+(?:19|20)\d\d)"', text)))))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("what", choices=("fetch", "check", "find"))
    ap.add_argument("words", nargs="*")
    a = ap.parse_args()
    try:
        if a.what == "fetch":
            fetch()
            return 0
        if a.what == "find":
            want = re.compile(r"\s+".join(map(re.escape, " ".join(a.words).split())), re.I)
            for p in sorted(SHELF.glob("*.txt")):
                for m in list(want.finditer(p.read_text()))[:4]:
                    t = p.read_text()
                    print(f"{p.stem}: … {' '.join(t[max(0, m.start()-90):m.end()+90].split())} …")
            return 0
        rows = check()
        for state, what, why in rows:
            print(f"{state:12} {what:58} {why[:200]}")
        lost = [k for k in cited() if k not in works()["works"]]
        for k in lost:
            print(f"{OPEN:12} {'the text cites '+k:58} it is not in basis.json")
        print(f"{sum(s == HOLDS for s, _, _ in rows)} of {len(rows)} claims hold")
        return 1 if any(s != HOLDS for s, _, _ in rows) or lost else 0
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
