"""Takes what users uploaded to ExoFOP out of a record before the star is worked out, so that no claim rests on it and the record itself shows it. ExoFOP asks that whoever uploaded data is contacted before they are used (policy of 27 March 2023).

What is taken out goes to FOLDER_uploads/STAR, beside the folder and never into a record: tools/star reads everything below its record. A record is stripped if its page or its remarks or any opened file is a user's (volume.stripped, remarks with a line in them, files of the site in followup/). done.json there is
written last: a record without it is stripped again from the start, and the originals that lie there already are never written over. Every third star has another density without the uploads (28 December 2026: 217 of 550), so this comes before tools/explain and not after it.
"""
import hashlib
import json
from pathlib import Path
import shutil

import pipe as pp
import volume


def remarks_in(folder):
    return sum(max(len(p.read_text().strip().splitlines())-1, 0) for p in Path(folder).rglob("*_remarks.csv"))


def left(record):
    """What of users is still below this record: words, or nothing."""
    out = []
    for p in sorted(Path(record).rglob("*")):
        if p.is_dir() or p.is_symlink() and "data" in p.parts: continue
        if p.suffix == ".json" and p.name.startswith("exofop") or p.name == "page.json":
            _, gone = volume.stripped(json.loads(p.read_text()))
            if gone: out.append(f"{p.relative_to(record)}: {gone}")
        elif p.name.startswith("exofop") and p.name.endswith("_remarks.csv"):
            if remarks_in(p.parent): out.append(f"{p.relative_to(record)}: remarks")
    book = Path(record)/"followup/requests.json"
    for u, x in (json.loads(book.read_text()) if book.is_file() else {}).items():
        if "exofop" in u and "target.php" not in u and x.get("file") and not x["file"].endswith("_remarks.csv"): out.append(f"followup: {u}")
    return out


def strip(record, away):
    """One record. True if something was taken out."""
    from observers import PAGE, REMARKS
    import prior
    r, a = Path(record), Path(away)
    if (a/"done.json").is_file() and not left(r): return json.loads((a/"done.json").read_text())["taken_out"]
    if (r/"uploads").is_dir():    # where the first version of this program had put them
        for p in (r/"uploads").iterdir():
            if not (a/p.name).exists(): a.mkdir(parents=True, exist_ok=True); shutil.move(p, a/p.name)
        shutil.rmtree(r/"uploads")
    old, page = volume.page_of(r); a.mkdir(parents=True, exist_ok=True)
    original = json.loads((a/"page.json").read_text()) if (a/"page.json").is_file() else page
    clean, gone = volume.stripped(original); gone = dict(gone, **({"remarks": n} if (n := remarks_in(r/"followup")+(remarks_in(a/"followup") if (a/"followup").is_dir() else 0)) else {}))
    for p in sorted(r.glob("exofop_*.json")):    # a star under two catalogue numbers has a page for each of them
        if p == old: continue
        if not (a/p.name).is_file(): shutil.copyfile(p, a/p.name)
        other, more = volume.stripped(json.loads((a/p.name).read_text()))
        if more: p.write_text(json.dumps(other)); gone[p.name] = more
    if old and (gone or left(r)):
        if not (a/"page.json").is_file(): shutil.copyfile(old, a/"page.json")
        if (r/"followup").is_dir() and not (a/"followup").is_dir(): shutil.copytree(r/"followup", a/"followup.new"); (a/"followup.new").rename(a/"followup")
        body = json.dumps(clean); (r/old.name).write_text(body); shutil.rmtree(r/"followup", ignore_errors=True); (r/"followup").mkdir(); tic, book = str(original["basic_info"]["tic_id"]), {}
        for form, what, name, text in ((PAGE, "page of the star on ExoFOP, without uploads", f"exofop_{tic}.json", body), (REMARKS, "remarks on the star, all left out", f"exofop_{tic}_remarks.csv", "ID,TIC ID,Username,Groupname,TAG ID,Lastmod,notes\n")):
            (r/"followup"/name).write_text(text); url = prior.question(form, id=tic)["url"]
            book[url] = dict(what=what, url=url, at=pp.now(), status=200, tries=0, bytes=len(text), sha256=None, error=None, file=f"followup/{name}", sha256_here=hashlib.sha256(text.encode()).hexdigest())
        (r/"followup/requests.json").write_text(json.dumps(book, indent=1)+"\n")
    if gone or (r/"star").is_dir() and not (a/"done.json").is_file():    # the values of the star are worked out anew in any case the first time: an earlier look may have had uploads in hand
        e = pp.state(r).get("explain") or {}    # of star.json the search for the periods reads the density alone: noted, so that it is asked again only for another one
        if not e.get("used") and pp.fresh(r, "explain", None, e): pp.note(r, "explain", **{k: v for k, v in e.items() if k != "at"}, used=pp.digest(r, "explain", used=True))
        for p in [r/"star.json", *r.glob("followup*.json")]: p.unlink(missing_ok=True)
        shutil.rmtree(r/"star", ignore_errors=True); s = pp.state(r); (r/"steps.json").write_text(json.dumps({k: v for k, v in s.items() if k.split()[0] not in ("star", "followup")}, indent=1, sort_keys=True)+"\n")
    if not left(r): (a/"done.json").write_text(json.dumps(dict(taken_out=gone, at=pp.now())))
    return gone
