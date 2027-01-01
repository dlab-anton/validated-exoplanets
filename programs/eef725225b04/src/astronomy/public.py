"""The programs as others get them: the whole way from a star to a result, with everything that it loads, the tests, and nothing personal.

  tools/public FOLDER [--laws FOLDER] [--version COMMIT]     makes it new each time from a commit, looks for anything private in it, and runs its quick tests there

It is made from a list of what goes out: the tools in TOOLS and what they load, the data files that these programs name, the tests of them, the skills and the pages for people. There is no history in it, no archive/, no
.local and no notes. `laws.json` in FOLDER --laws names the scripts and data behind the measured numbers; they go to laws/. What is private is looked for with leaks.py, and one find stops it.
A repository of findings gets the same files without the tests (findings.programs). Nothing is uploaded.
"""
import argparse
import ast
import functools
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import catalogue
import leaks
import own
import short

TOOLS = "issues archives ledger raw away setup pipe fetch prior star explain settle measure followup fpp verdict words short again twice todo ask many pick together catalogue findings ready volume public public_odds zenodo afar basis search listed".split()
SLOW = {"test_explain", "test_decide", "test_waved", "test_fast", "test_measure", "test_fpp", "test_seek", "test_honest", "test_second"}    # they need another Python


@functools.lru_cache(maxsize=None)
def loads(path, _):
    """The names of everything that a program loads."""
    out = []
    for node in ast.walk(ast.parse(Path(path).read_text())):
        out += [a.name.split(".")[0] for a in node.names] if isinstance(node, ast.Import) else [(node.module or "").split(".")[0]] if isinstance(node, ast.ImportFrom) else []
    return out


def modules(have, names):
    """These and everything they load."""
    todo, done = [n for n in names if n in have], set()
    while todo:
        n = todo.pop()
        if n in done:
            continue
        done.add(n)
        todo += [x for x in loads(str(have[n]), have[n].stat().st_mtime_ns) if x in have]
    return done


def untouched():
    """Is this itself a public copy, as it was made? Then it has no history that knows its version, but MADE_WITH.json names it and SHA256SUMS.txt proves it. A copy that somebody has changed is a version of its own and needs a commit."""
    import findings
    made, sums = ROOT/"MADE_WITH.json", ROOT/"SHA256SUMS.txt"
    if not (made.is_file() and sums.is_file()):
        return None
    names = dict(reversed(x.split("  ", 1)) for x in sums.read_text().splitlines())
    return json.loads(made.read_text())["commit"] if all((ROOT/n).is_file() and findings.sha((ROOT/n).read_bytes()) == s for n, s in names.items()) else None


def tree(commit, to):
    """The files of one commit, in an empty folder."""
    if commit == untouched():
        for line in (ROOT/"SHA256SUMS.txt").read_text().splitlines():
            n = line.split("  ", 1)[1]
            (Path(to)/n).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT/n, Path(to)/n)
        return Path(to)
    got = subprocess.run(["git", "-C", str(ROOT), "archive", "--format=tar", commit], capture_output=True)
    need(got.returncode == 0, f"no version {commit} here")
    with tarfile.open(fileobj=io.BytesIO(got.stdout)) as t:
        t.extractall(to, filter="data")
    return Path(to)


def version(commit="HEAD"):
    mine = untouched()
    if mine and (commit == "HEAD" or mine.startswith(commit)):
        return mine
    # A changed distribution may sit inside an unrelated checkout.
    need((ROOT/".git").exists(), "These programs were changed and have no history: git init, and commit them, then each result can name its version")
    got = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "-q", f"{commit}^{{commit}}"], capture_output=True, text=True)
    need(got.returncode == 0, f"no version {commit} here")
    return got.stdout.strip()


@functools.cache
def current():
    """Pin the program once, before a queue can move to another revision."""
    revision = version()
    need(re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", revision), "need the full program commit")
    return revision


def copy(out, commit, tests=True):
    """The public files of one commit. (its full name, the programs, the tests)"""
    out, commit = Path(out), version(commit)
    with TemporaryDirectory() as d:
        root = tree(commit, d)
        astro = root/"src/astronomy"
        have = {p.stem: p for f in ("autolab", "astronomy") for p in sorted((root/"src"/f).glob("*.py"))}
        tools = [t for t in TOOLS if (root/"tools"/t).is_file()]    # an older version has fewer
        begin = [m for t in tools for m in re.findall(r"(\w+)\.py", (root/"tools"/t).read_text())]
        names = modules(have, [*begin, *(s for s in short.STEPS if s in have)])
        text = "".join(have[n].read_text() for n in names)+"python-measure.txt python-fpp.txt"
        data = [p for p in sorted(astro.iterdir()) if p.is_file() and p.suffix != ".py" and p.name != "askully-logo.png" and p.name in text]    # what a program names, it reads (askully-logo.png omitted: third-party logo without redistribution licence, fetched on demand)
        files = [have[n] for n in sorted(names)]+data+[root/"tools"/t for t in tools]+[p for p in (root/n for n in ("RECORD.md", "autolab", "LICENSE", "NOTICE.md", "CITATION.cff")) if p.is_file()]
        some = []
        if tests:
            every = {q.stem: q for q in (root/"tests").glob("test_*.py")}
            some = [p for p in sorted(every.values()) if modules({**have, **every}, [p.stem])-set(every) <= names]
            some = [p for p in some if any(n in names for n in re.findall(r"(?m)^import (\w+)", p.read_text()))]
            files += some+[root/".gitignore"]+sorted((root/"skills").rglob("*.md"))
        for p in files:
            to = out/p.relative_to(root)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(p, to)
        if (page := next((root/n for n in ("PUBLIC.md", "README.md") if (root/n).is_file()), None)) and ((root/"PUBLIC.md").is_file() or (root/"PUBLIC").is_file()):    # a public copy has it as README.md already
            shutil.copy(page, out/"README.md")
        kept = [p.stem for p in some]
    tag_out = subprocess.run(["git", "-C", str(ROOT), "describe", "--tags", "--always", commit], capture_output=True, text=True).stdout.strip() if (ROOT/".git").exists() else commit[:12]
    (out/"MADE_WITH.json").write_text(json.dumps(dict(what_this_is="The version of the programs. Its number is that of the commit in the author's own history, which is not public. SHA256SUMS.txt says which files belong to it.", commit=commit, release=tag_out, licence="MIT"), indent=1)+"\n")
    return commit, names, kept


def laws(folder, out):
    """The scripts and data behind the measured numbers, as laws.json names them: {"law": {"what": ..., "runnable": ..., "files": {"public/name": "path in FOLDER"}}}. What is not there yet is said and not passed over."""
    folder, lacks = Path(folder).resolve(), []
    dest_root = (Path(out)/"laws").resolve()
    book = json.loads((folder/"laws.json").read_text())
    lines = ["# Where the measured numbers come from", "", "Each number in these files was learned from data with known answers. Not every folder here can be re-run from the bundled files alone: some carry the scripts, frozen plans and recorded results, while the raw archive data or private training sets stay outside. Each section below states whether it can be run here or carries its result only.", ""]
    for name, x in book.items():
        runnable = x.get("runnable")
        status = f"Can be run here: {runnable}" if isinstance(runnable, str) and runnable.strip() else ("Can be run here from the bundled files." if runnable is True else "Carries its scripts, plan and result only (needs raw archive data or inputs not bundled here to re-run).")
        lines += [f"## {name}", "", x["what"], "", f"**Re-running:** {status}", ""]
        for to, source in x["files"].items():
            p = (folder/source).resolve()
            need(p == folder or folder in p.parents, f"{name}: source escapes {folder}: {source}")
            dst = (dest_root/to).resolve()
            need(dest_root in dst.parents, f"{name}: destination escapes laws/: {to}")
            if not p.is_file():
                lacks.append(f"{name}: {source}")
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dst)
            lines.append(f"- [{to}]({to})")
        lines.append("")
    dest_root.mkdir(parents=True, exist_ok=True)
    (dest_root/"README.md").write_text("\n".join(lines))
    return lacks


def make(out, say=print, commit="HEAD", laws_=None):
    out = Path(out).resolve()
    need(not out.exists() or (out/"PUBLIC").is_file(), f"{out} holds something else")
    need(ROOT not in out.parents or ".local" in out.parts, "not inside of this repository")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    commit, names, tests = copy(out, commit)
    (out/"PUBLIC").write_text(commit+"\n")
    lacks = laws(laws_, out) if laws_ else ["laws.json was not named, so laws/ is missing"]
    catalogue.seal(out)
    # nothing of this person and of this computer
    s = own.settings()
    words = [w for w in (s.get("name"), s.get("orcid"), s.get("github"), *(s.get("name") or "").split()[-1:]) if w and len(w) > 3]
    found = leaks.look(out, words)
    need(not found, f"private: {'; '.join(f'{a}: {b}' for a, b in found[:12])}{f' and {len(found)-12} more' if len(found) > 12 else ''}")
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    say(f"{out}: version {commit[:12]}, {len(names)} programs, {len(tests)} tests, {size/1e6:.1f} MB, nothing private found. Nothing was uploaded")
    for x in lacks:
        say(f"  still missing: {x}")
    return out, [out/"tests"/f"{t}.py" for t in tests]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--no-tests", action="store_true")
    ap.add_argument("--laws", type=Path, help="a folder with laws.json: the scripts and data behind the measured numbers")
    ap.add_argument("--version", default="HEAD", help="the commit, if not the last one")
    a = ap.parse_args()
    try:
        out, tests = make(a.folder, commit=a.version, laws_=a.laws)
        bad = 0
        with TemporaryDirectory() as d:    # in a copy with a history, because some tests ask for the version
            home = Path(d)/"autolab"
            shutil.copytree(out, home)
            for c in (["init", "-q", "-b", "main"], ["add", "-A"], ["-c", "user.name=x", "-c", "user.email=x@example.org", "commit", "-qm", "x"]):
                subprocess.run(["git", "-C", str(home), *c], check=True)
            for t in [] if a.no_tests else tests:
                if t.stem in SLOW:
                    continue
                got = subprocess.run([sys.executable, "-IBS", str(home/"tests"/t.name)], capture_output=True, text=True, cwd=home)
                if got.returncode:
                    bad += 1
                    print(f"  {t.name}: "+" | ".join(dict.fromkeys(x[:160] for x in got.stderr.splitlines() if re.match(r"\w*(?:Error|Exception)\b", x)))[:500])
        if not a.no_tests:
            print("all quick tests pass there" if not bad else f"{bad} tests fail there")
        return int(bool(bad))
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
