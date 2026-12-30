"""Makes this computer ready, once, and says what is still missing.

  tools/setup                                          what is there and what is missing
  tools/setup --name "Ada Example" --orcid 0000-... --findings https://github.com/ada/findings
  tools/setup --new-findings FOLDER                    makes your own repository of findings there, on this computer. Nothing is uploaded
  tools/setup --pythons                                makes the two Pythons that the numbers were tested with (some 2 GB, below ~/.local/share/autolab)

The settings go to ~/.config/autolab/settings.json and never into this repository. A key is never asked for and never printed: --keys names the file that holds it.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import own

PYTHON = "python3.12"
ROOM = Path.home()/".local/share/autolab"
KINDS = {"python_measure": ("measure", ("numpy", "scipy", "astropy")), "python_fpp": ("fpp", ("triceratops", "numpy", "scipy", "pytransit", "pandas", "astropy"))}
OTHERS = {"git": "names the version of the programs in each result", "gcc": "compiles the parts of tools/explain in C, and without them no star gets an answer", "tectonic": "builds the papers (https://tectonic-typesetting.github.io)", "pdftotext": "reads papers and checks our own (package poppler-utils)", "pdftoppm": "looks at the pages of our own papers (package poppler-utils)"}


def wanted(kind):
    """The packages with the versions that the numbers were tested with."""
    return dict(line.strip().split("==") for line in (HERE/f"python-{kind}.txt").read_text().splitlines() if "==" in line)


def has(python, packages):
    """The versions of these packages in this Python, or None."""
    code = "import importlib.metadata as m,json,sys\nprint(json.dumps({p: m.version(p) for p in sys.argv[1:]}))"
    try:
        got = subprocess.run([str(python), "-I", "-c", code, *packages], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return json.loads(got.stdout) if got.returncode == 0 else None


def make(kind, say):
    """A Python of its own, so that nothing of this computer is changed."""
    folder = ROOM/kind
    req = str(HERE/f"python-{kind}.txt")
    if not (folder/"bin/python3").exists():
        folder.parent.mkdir(parents=True, exist_ok=True)
        say(f"making {folder}")
        base = shutil.which(PYTHON)    # the packages were tested with this one, and NumPy 1.26 has no files for a newer one (its page on PyPI names 3.9 to 3.12). A stranger with 3.14 got no further here (28 December 2026)
        need(base, f"{PYTHON} is not on this computer, and the packages need it")
        done = subprocess.run([base, "-m", "venv", str(folder)], capture_output=True, text=True)
        if done.returncode:
            shutil.rmtree(folder, ignore_errors=True)
            if uv := shutil.which("uv"):
                done = subprocess.run([uv, "venv", "--python", base, str(folder)], capture_output=True, text=True)
            elif ve := shutil.which("virtualenv"):
                done = subprocess.run([ve, "-p", base, str(folder)], capture_output=True, text=True)
            else:
                done = subprocess.run([base, "-m", "venv", "--without-pip", str(folder)], capture_output=True, text=True)
        if done.returncode:
            shutil.rmtree(folder, ignore_errors=True)    # half a folder would be taken for a whole one the next time
        need(done.returncode == 0, f"{PYTHON} cannot make another one. On Debian and Ubuntu install {PYTHON}-venv, uv, or virtualenv")
    py = str(folder/"bin/python3")
    if subprocess.run([py, "-m", "pip", "--version"], capture_output=True).returncode == 0:
        install = subprocess.run([py, "-m", "pip", "install", "--quiet", "--no-deps", "-r", req])
    elif uv := shutil.which("uv"):
        install = subprocess.run([uv, "pip", "install", "--quiet", "--no-deps", "--python", py, "-r", req])
    elif pip := (shutil.which("pip3") or shutil.which("pip")):
        install = subprocess.run([pip, "install", "--quiet", "--no-deps", "--python", py, "-r", req])
    else:
        need(False, f"{folder} has no pip (install {PYTHON}-venv, pip3, or uv so packages can be installed)")
    need(install.returncode == 0, f"the packages of {kind} could not be installed")
    return folder/"bin/python3"


def state(s):
    """[(ready, what, why)]"""
    out = [(bool(s.get("name")), "name on the papers", s.get("name") or "tools/setup --name NAME --orcid NUMBER"), (bool(s.get("findings")), "repository for the findings", s.get("findings") or "tools/setup --findings ADDRESS. Without it papers can be made, but they name no address")]
    for field, (kind, packages) in KINDS.items():
        have, must = has(s[field], packages) if s.get(field) else None, wanted(kind)
        other = [f"{p} {v} instead of {must[p]}" for p, v in (have or {}).items() if must.get(p) and v != must[p]]
        out.append((bool(have), f"Python for tools/{kind}", (f"{s[field]}"+(f" ({', '.join(other)}: numbers can differ in the last digits)" if other else "")) if have else "tools/setup --pythons makes it, or --python-"+kind+" names one"))
    out += [(bool(shutil.which(n)), n, shutil.which(n) or f"it {why}") for n, why in OTHERS.items()]
    keys = Path(s["keys"]).expanduser() if s.get("keys") else None
    out.append((bool(keys and keys.is_file()), "file with keys", str(keys) if keys else "can stay away. With OPENALEX_API_KEY in it the search for earlier work reads more: tools/setup --keys FILE"))
    return out


def main(argv=None, say=print):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    for f, what in own.FIELDS.items():
        ap.add_argument("--"+f.replace("_", "-"), help=what)
    ap.add_argument("--new-findings", type=Path, metavar="FOLDER", help="make a repository for your own findings in this folder. It goes to GitHub only when you say so (tools/findings create)")
    ap.add_argument("--pythons", action="store_true", help="make the two Pythons")
    args = ap.parse_args(argv)
    try:
        s = own.settings()
        new = {f: v for f in own.FIELDS if (v := getattr(args, f)) is not None}
        for f, (kind, packages) in KINDS.items():
            if f in new:
                need(has(new[f], packages) is not None, f"{new[f]} does not have {', '.join(packages)}")
        if args.pythons:
            new.update({f: str(make(kind, say)) for f, (kind, _) in KINDS.items() if f not in new})
        for f in ("publish_planets", "publish_batches", "askully_footer"):
            need(new.get(f) in (None, "yes", "no"), f"--{f.replace('_', '-')} takes yes or no")
        if "askully_checks" in new:
            import plain
            keys = [x.strip() for x in new["askully_checks"].split(",") if x.strip()]
            bad = [k for k in keys if k not in plain.ASKULLY_CHECKS]
            need(not bad, f"--askully-checks: unknown key(s): {', '.join(bad)}")
            need(not ("not_checked" in keys and len(keys) > 1), "--askully-checks cannot combine not_checked with other keys")
            new["askully_checks"] = keys
        if args.new_findings:
            name = new.get("name") or s.get("name")
            need(name, "whose findings? tools/setup --name NAME first")
            new["findings_folder"] = str(args.new_findings.resolve())
            if not (new.get("findings") or s.get("findings")) and (hub := new.get("github") or s.get("github")):
                new["findings"] = f"https://github.com/{hub}/{args.new_findings.resolve().name}"
        if new:
            p = own.place()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({**s, **new}, indent=1, ensure_ascii=False)+"\n")
            p.chmod(0o600)
        if args.new_findings:
            import findings
            say(f"{findings.new(args.new_findings)} is your repository of findings. Nothing was uploaded")
        rows = state(own.settings())
        for ok, what, why in rows:
            say(f"{'ready  ' if ok else 'OPTION ' if what == 'file with keys' else 'MISSING'} {what}: {why}")
        return 0 if all(ok for ok, what, _ in rows if what != "file with keys") else 1
    except (ValueError, OSError) as exc:
        say(f"HOLD {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
