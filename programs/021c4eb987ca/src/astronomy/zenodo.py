"""A frozen batch on Zenodo: one record that grows, a new version for each batch. In two steps, and each needs the person.

  tools/zenodo look PACKAGE                                         checks the package here. No network
  tools/zenodo draft PACKAGE [--after RECORD] [--repository REPO]   uploads it as a draft that nobody else sees. --after: the number of the last published version of the same record (the first batch has none)
  tools/zenodo publish PACKAGE --yes [--repository REPO]            makes the draft public. It cannot be taken back: a published version stays, and its files stay as they are
  tools/zenodo live PACKAGE                                         checks the public record without a key

PACKAGE is OUT/batch-NNN of tools/findings batch. Both upload steps ask for tools/setup --publish-batches yes; publishing also asks for --yes for this one batch.
What has proved itself in the scripts of 2026 and is kept: the draft first and the publishing as a step of its own; the PDF first, so that Zenodo shows it; every file held against its size and MD5 after the upload, again before publishing, and once more on the public page, asked without a key;
a record that is published already is never touched; the key is read from a file that only its owner can read, goes out only in the header, and is never printed; a receipt without any secret (ZENODO.json).
The keys: ~/.config/zenodo/token for drafts (deposit:write) and ~/.config/zenodo/publish_token for new versions and publishing (deposit:actions); tools/setup --zenodo-token and --zenodo-publish-token name others.
"""
import argparse
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import leaks
import own

API = "https://zenodo.org/api"
SANDBOX_API = "https://sandbox.zenodo.org/api"
KEYS = dict(draft=("zenodo_token", "~/.config/zenodo/token"), publish=("zenodo_publish_token", "~/.config/zenodo/publish_token"))
FILES, SIZE = 100, 50_000_000_000    # files and bytes of one record (developers.zenodo.org, Quickstart: 50 GB in up to 100 files; read on 28 December 2026)
ORDER = (".pdf", ".csv", ".zip")
RETRY_CODES = {429, 500, 502, 503, 504}
WAITS = (2, 5, 15, 30)
UPLOAD_TYPES = {"publication", "poster", "presentation", "dataset", "image", "video", "software", "lesson", "physicalobject", "other"}
ACCESS_RIGHTS = {"open", "embargoed", "restricted", "closed"}


def key(which):
    field, usual = KEYS[which]
    p = Path(own.settings().get(field) or usual).expanduser()
    need(p.is_file(), f"no key for this step: {field}")
    need(not p.stat().st_mode & 0o077, f"others on this computer can read the key of {field}: chmod 600")
    k = p.read_text().strip()
    need(k and not re.search(r"\s", k), f"the file of {field} holds no key")
    return k


def is_zenodo(url, sandbox=False):
    p = urllib.parse.urlsplit(url)
    hosts = ("sandbox.zenodo.org",) if sandbox else ("zenodo.org", "www.zenodo.org")
    if p.scheme != "https" or p.hostname not in hosts or p.port not in (None, 443):
        return False
    if p.username is not None or p.password is not None:
        return False
    if "access_token" in urllib.parse.parse_qs(p.query):
        return False
    return True


def _opener(sandbox=False):
    class _StayOnZenodo(urllib.request.HTTPRedirectHandler):
        """Never forward a Bearer token or request to another host, non-443 port, or plain HTTP."""
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            need(is_zenodo(newurl, sandbox), f"refused redirect away from Zenodo: {newurl[:60]}")
            return super().redirect_request(req, fp, code, msg, headers, newurl)
    return urllib.request.build_opener(_StayOnZenodo)


def send(method, url, token=None, data=None, kind="application/json"):
    """(status, answer). data: bytes, a path that is sent as it lies there, or something for JSON."""
    sandbox = urllib.parse.urlsplit(url).hostname == "sandbox.zenodo.org"
    need(is_zenodo(url, sandbox), f"not an address of Zenodo: {url[:60]}")
    body, head, fh = data, {"Accept": "application/json", "User-Agent": "autolab-cli"}, None
    if isinstance(data, Path):
        fh = data.open("rb")
        body, kind = fh, "application/octet-stream"
        head["Content-Length"] = str(data.stat().st_size)
    elif data is not None and not isinstance(data, bytes):
        body = json.dumps(data, allow_nan=False).encode()
    if data is not None:
        head["Content-Type"] = kind
    if token:
        head["Authorization"] = f"Bearer {token}"
    try:
        with _opener(sandbox).open(urllib.request.Request(url, data=body, headers=head, method=method), timeout=600) as r:
            text = r.read()
            return r.status, json.loads(text) if text.strip() else {}
    except urllib.error.HTTPError as exc:
        return exc.code, dict(message=exc.read(500).decode(errors="replace"))
    finally:
        if fh is not None:
            fh.close()


def _ask(send_fn, method, url, token=None, data=None, sleep=time.sleep, retry_codes=RETRY_CODES):
    """Retry transient Zenodo errors and network blips with backoff."""
    last = None
    for wait in (0, *WAITS):
        if wait:
            sleep(wait)
        try:
            ans = send_fn(method, url, token, data) if data is not None else send_fn(method, url, token)
        except (OSError, urllib.error.URLError) as exc:
            last = (0, dict(message=str(exc)))
            continue
        if ans[0] not in retry_codes:
            return ans
        last = ans
    return last


def files(package):
    """The files of the version, the PDF first: {name: (path, bytes, MD5)}"""
    folder = Path(package)/"zenodo_upload"
    some = sorted((p for p in folder.iterdir() if p.name != "zenodo_metadata.json"), key=lambda p: (ORDER.index(p.suffix) if p.suffix in ORDER else 9, p.name))
    need(all(p.suffix in ORDER for p in some) and some and some[0].suffix == ".pdf", "the package has another file than a PDF, tables and a ZIP, or no PDF")
    need(all(p.stat().st_size > 0 for p in some), "a file in zenodo_upload is empty (0 bytes)")
    return {p.name: (p, p.stat().st_size, hashlib.md5(p.read_bytes()).hexdigest()) for p in some}


def look(package):
    """Is the package what was frozen, whole and without anything private? (its files, its metadata)"""
    package = Path(package).resolve()
    told = {m[2]: m[1] for m in re.finditer(r"(?m)^([0-9a-f]{64}) +\d+  (.+)$", (package/"PACKAGE.txt").read_text())}
    here = {str(p.relative_to(package)): p for p in package.rglob("*") if p.is_file() and p.name not in ("PACKAGE.txt", "ZENODO.json", "LOOKED.txt")}
    wrong = [n for n in sorted(set(told) | set(here)) if n not in here or n not in told or hashlib.sha256(here[n].read_bytes()).hexdigest() != told[n]]
    need(not wrong, f"this is not the package that was frozen: {', '.join(wrong[:5])}")
    some, meta = files(package), json.loads((package/"zenodo_upload/zenodo_metadata.json").read_text())["metadata"]
    need(len(some) <= FILES and sum(n for _, n, _ in some.values()) <= SIZE, "more than Zenodo takes in one record")
    lacks = [k for k in ("title", "upload_type", "publication_date", "creators", "description", "keywords", "license", "access_right", "version") if not meta.get(k)]
    need(not lacks, f"the metadata lack {', '.join(lacks)}")
    need(meta["upload_type"] in UPLOAD_TYPES, f"unknown upload_type: {meta['upload_type']}")
    need(meta["access_right"] in ACCESS_RIGHTS, f"unknown access_right: {meta['access_right']}")
    need(not (meta["upload_type"] == "dataset" and "publication_type" in meta), "dataset metadata must not include publication_type")
    need(re.fullmatch(r"\d+\.\d+\.\d+", str(meta["version"])), f"version must be 3-part (X.Y.Z): {meta['version']}")
    need(re.search(r"did not measure (?:a mass|planet masses)", meta["description"], re.I) or "does not constitute dynamical mass confirmation" in meta["description"], "the description does not say that no mass was measured")
    for c in meta["creators"]:
        need(orcid(c.get("orcid")), f"the ORCID {c.get('orcid')} has a wrong check digit")
    bad = leaks.look(package/"zenodo_upload", meant_for=lambda n: True)
    need(not bad, f"private: {bad[:3]}")
    return some, meta


def check_looked(package):
    """LOOKED.txt must hold the exact line 'yes BATCH-NAME' (case and outer blanks do not matter)."""
    package = Path(package).resolve()
    p = package/"LOOKED.txt"
    want = f"yes {package.name}"
    need(p.is_file(), f"nobody has looked through look.html yet. Write '{want}' into {package}/LOOKED.txt")
    need(p.read_text().strip().lower() == want.lower(), f"LOOKED.txt must be the exact line '{want}'")


def check_not_withdrawn(package, repository=None):
    """Stop if any validated planet in this frozen batch has since been withdrawn in the findings repository."""
    if not repository:
        return
    import findings as fi
    repo = fi.here(repository)
    now_status = {r["planet"]: r["status"] for r in fi.everything(repo)}
    b_csv = next((Path(package)/"zenodo_upload").glob("*_planets.csv"), None)
    if not b_csv:
        return
    with b_csv.open(newline="") as f:
        frozen_good = [r["planet"] for r in csv.DictReader(f) if r.get("status") == "validated"]
    gone = [pl for pl in frozen_good if now_status.get(pl) and now_status[pl] != "validated"]
    need(not gone, f"withdrawn since this batch was frozen: {', '.join(gone[:5])}. Freeze a new batch first")


def orcid(x):
    """ISO 7064, mod 11-2, as orcid.org describes it."""
    if x is None:
        return True
    total = 0
    if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", x):
        return False
    for c in x.replace("-", "")[:-1]:
        total = (total+int(c))*2
    return x[-1] == "0123456789X"[(12-total % 11) % 11]


def same(there, some, where):
    entries = there or []
    names = [f.get("filename") or f.get("key") for f in entries]
    need(len(names) == len(set(names)), f"{where} has duplicate filenames")
    got = {f.get("filename") or f.get("key"): (int(f.get("filesize") or f.get("size") or -1), str(f.get("checksum") or "").removeprefix("md5:")) for f in entries}
    want = {n: (size, md5) for n, (_, size, md5) in some.items()}
    need(got == want, f"{where} holds other files than the package: {', '.join(sorted(n for n in set(got) | set(want) if got.get(n) != want.get(n)))}")


def good(answer, what, *codes):
    status, d = answer
    need(status in codes, f"{what}: Zenodo says {status} {str(d.get('message') or '')[:200]}")
    return d


def fresh(d, not_this=None):
    need(d.get("submitted") is False and d.get("state") in ("unsubmitted", "inprogress") and str(d.get("id")) != str(not_this), "this is no unpublished draft, and nothing published is ever touched")
    return d


def _write_receipt(path, data):
    Path(path).write_text(json.dumps(data, indent=1, allow_nan=False)+"\n")


def draft(package, after=None, send=send, key=key, sleep=time.sleep, repository=None, deposition_id=None, sandbox=False):
    package = Path(package).resolve()
    need(own.may("publish_batches"), "tools/setup --publish-batches yes was not said, so nothing leaves this computer")
    check_looked(package)
    some, meta = look(package)
    check_not_withdrawn(package, repository)
    api = SANDBOX_API if sandbox else API
    base = f"{api}/deposit/depositions"
    receipt = package/"ZENODO.json"
    if receipt.is_file():
        old_rec = json.loads(receipt.read_text())
        need(old_rec.get("state") == "DRAFT", f"this batch already has a Zenodo record ({old_rec.get('state')}: {old_rec.get('doi') or old_rec.get('record')})")
        deposition_id = deposition_id or old_rec.get("record")
        after = after or old_rec.get("after")
    if after is not None:
        need(re.fullmatch(r"\d+", str(after)), f"bad record number: {after}")
    if deposition_id is not None:
        need(re.fullmatch(r"\d+", str(deposition_id)), f"bad deposition id: {deposition_id}")
    token = key("draft")
    after_files, old = None, None
    if after:
        old = good(_ask(send, "GET", f"{base}/{after}", token, sleep=sleep), "the last version", 200)
        need(old.get("submitted") is True and old.get("state") == "done", f"record {after} is not published, so nothing can come after it")
        after_files = {f.get("filename") or f.get("key"): [int(f.get("filesize") or f.get("size") or -1), str(f.get("checksum") or "").removeprefix("md5:")] for f in (old.get("files") or []) if f.get("filename") or f.get("key")}
    if deposition_id:
        d = fresh(good(_ask(send, "GET", f"{base}/{deposition_id}", token, sleep=sleep), "the existing draft", 200), after)
    elif after:
        latest = (old.get("links") or {}).get("latest_draft")
        if not latest or latest.rstrip("/").endswith(f"/{after}"):
            actions_token = key("publish")    # POST /actions/newversion requires deposit:actions scope
            ans = _ask(send, "POST", f"{base}/{after}/actions/newversion", actions_token, b"", sleep=sleep)
            if ans[0] == 400:
                ans = _ask(send, "POST", f"{base}/{after}/actions/newversion", actions_token, b"{}", sleep=sleep)
            old = good(ans, "a new version", 200, 201, 202)
            latest = (old.get("links") or {}).get("latest_draft")
            if not latest:
                old = good(_ask(send, "GET", f"{base}/{after}", token, sleep=sleep), "the last version", 200)
                latest = (old.get("links") or {}).get("latest_draft")
        need(latest, f"Zenodo gave no latest_draft link for record {after}")
        d = fresh(good(_ask(send, "GET", latest, token, sleep=sleep), "the new draft", 200), after)
    else:
        d = fresh(good(_ask(send, "POST", base, token, {}, sleep=sleep), "a new record", 200, 201))
    # Only delete stale/mismatched files and upload missing/changed ones (supports resuming a draft cleanly)
    existing = {}
    for f in d.get("files") or []:
        fname = f.get("filename") or f.get("key")
        fsize = int(f.get("filesize") or f.get("size") or -1)
        fmd5 = str(f.get("checksum") or "").removeprefix("md5:")
        if fname in some and some[fname][1] == fsize and some[fname][2] == fmd5:
            existing[fname] = (fsize, fmd5)
        else:
            good(_ask(send, "DELETE", f"{base}/{d['id']}/files/{f['id']}", token, sleep=sleep), "an inherited or stale file", 200, 204, 404)
    for name, (path, size, md5) in some.items():
        if name in existing:
            continue
        got = good(_ask(send, "PUT", f"{d['links']['bucket']}/{urllib.parse.quote(name)}", token, path, sleep=sleep), name, 200, 201)
        need(int(got.get("size", -1)) == size and str(got.get("checksum")).removeprefix("md5:") == md5, f"{name} did not arrive whole")
    good(_ask(send, "PUT", f"{base}/{d['id']}", token, dict(metadata=meta), sleep=sleep), "the description", 200)
    d = fresh(good(_ask(send, "GET", f"{base}/{d['id']}", token, sleep=sleep), "the draft", 200), after)
    same(d.get("files"), some, "the draft")
    host = "https://sandbox.zenodo.org" if sandbox else "https://zenodo.org"
    out = dict(what_this_is="Where this batch lies on Zenodo. No key stands here.", state="DRAFT", record=str(d["id"]), after=str(after) if after else None, doi=((d.get("metadata") or {}).get("prereserve_doi") or {}).get("doi"), look_at=f"{host}/uploads/{d['id']}", at=now(), files={n: m for n, (_, _, m) in some.items()}, **({"after_files": after_files} if after_files else {}), **({"sandbox": True} if sandbox else {}))
    _write_receipt(receipt, out)
    return out


def publish(package, yes=False, send=send, key=key, sleep=time.sleep, repository=None, sandbox=False):
    package = Path(package).resolve()
    need(own.may("publish_batches"), "tools/setup --publish-batches yes was not said, so nothing leaves this computer")
    need(yes, "say --yes: this batch then stays public for ever")
    check_looked(package)
    p = package/"ZENODO.json"
    need(p.is_file(), "there is no draft yet")
    told, (some, meta) = json.loads(p.read_text()), look(package)
    sandbox = sandbox or bool(told.get("sandbox"))
    need(told["state"] == "DRAFT", f"this batch is public already: {told['doi']}")
    check_not_withdrawn(package, repository)
    api = SANDBOX_API if sandbox else API
    token, url = key("publish"), f"{api}/deposit/depositions/{told['record']}"
    d = fresh(good(_ask(send, "GET", url, token, sleep=sleep), "the draft", 200), told["after"])
    same(d.get("files"), some, "the draft")
    need(str((d.get("metadata") or {}).get("version")) == meta["version"] and d["metadata"].get("title") == meta["title"], "the draft has another title or version than the package")
    # Single attempt on POST /actions/publish; if gateway timeout or dropped connection, inspect server state before failing
    try:
        status, done = send("POST", f"{url}/actions/publish", token, b"")
    except (OSError, urllib.error.URLError) as exc:
        status, done = 0, dict(message=str(exc))
    if status in (0, 502, 503, 504):
        check_d = _ask(send, "GET", url, token, sleep=sleep)
        if check_d[0] == 200 and check_d[1].get("submitted") is True and check_d[1].get("state") == "done":
            status, done = 200, check_d[1]
        else:
            pub_d = _ask(send, "GET", f"{api}/records/{told['record']}", None, sleep=sleep, retry_codes={404, *RETRY_CODES})
            if pub_d[0] == 200:
                status, done = 200, dict(submitted=True, state="done", doi=pub_d[1].get("doi"))
    done = good((status, done), "publishing", 200, 201, 202)
    need(done.get("submitted") is True and done.get("state") == "done", "Zenodo did not say that it is published. Look at the page before anything is tried again")
    told.update(state="PUBLIC", doi=done.get("doi") or told.get("doi"), at=now())
    _write_receipt(p, told)
    r = good(_ask(send, "GET", f"{api}/records/{told['record']}", None, sleep=sleep, retry_codes={404, *RETRY_CODES}), "the public page, asked without a key", 200)
    _verify_public(r, told, some, meta, api, send, sleep)
    told.update(state="PUBLIC", doi=r["doi"], doi_of_all_versions=r.get("conceptdoi"), at=now())
    _write_receipt(p, told)
    return told


def _verify_public(r, told, some, meta, api, send_fn, sleep=time.sleep):
    """Verify public record files, DOI, version, concept DOI continuity and parent immutability."""
    same(r.get("files"), some, "the public record")
    want_doi = f"10.5281/zenodo.{told['record']}"
    need(r.get("doi") == want_doi, f"unexpected DOI {r.get('doi')} (expected {want_doi})")
    pub_ver = (r.get("metadata") or {}).get("version")
    if pub_ver is not None:
        need(str(pub_ver) == str(meta["version"]), f"public version {pub_ver} != {meta['version']}")
    if told.get("after"):
        old_r = good(_ask(send_fn, "GET", f"{api}/records/{told['after']}", None, sleep=sleep), "the previous public version", 200)
        need(old_r.get("doi") == f"10.5281/zenodo.{told['after']}", "the previous version DOI changed")
        if old_r.get("conceptdoi") and r.get("conceptdoi"):
            need(r["conceptdoi"] == old_r["conceptdoi"], f"concept DOI mismatch: {r['conceptdoi']} != {old_r['conceptdoi']}")
        old_files = old_r.get("files") or []
        need(old_files, f"the previous version {told['after']} has no files on the public record")
        if told.get("after_files"):
            got_old = {f.get("filename") or f.get("key"): [int(f.get("filesize") or f.get("size") or -1), str(f.get("checksum") or "").removeprefix("md5:")] for f in old_files}
            need(got_old == told["after_files"], f"the previous version {told['after']} files changed on the public record")


def live(package, send=send, sleep=time.sleep, sandbox=False):
    """Post-publish auditor of the live public record, asked without any key."""
    package = Path(package).resolve()
    p = package/"ZENODO.json"
    need(p.is_file(), "there is no ZENODO.json receipt yet")
    told, (some, meta) = json.loads(p.read_text()), look(package)
    need(told.get("state") == "PUBLIC", f"this batch is not public yet ({told.get('state')})")
    sandbox = sandbox or bool(told.get("sandbox"))
    api = SANDBOX_API if sandbox else API
    r = good(_ask(send, "GET", f"{api}/records/{told['record']}", None, sleep=sleep), "the live public page, asked without a key", 200)
    _verify_public(r, told, some, meta, api, send, sleep)
    return dict(record=told["record"], doi=r["doi"], doi_of_all_versions=r.get("conceptdoi"), files=len(some), state="LIVE OK")


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("what", choices=("look", "draft", "publish", "live"))
    ap.add_argument("package", type=Path)
    ap.add_argument("--after", metavar="RECORD")
    ap.add_argument("--deposition-id", metavar="RECORD")
    ap.add_argument("--repository", type=Path, help="findings repository: check that no frozen planet was withdrawn since")
    ap.add_argument("--sandbox", action="store_true", help="use sandbox.zenodo.org")
    ap.add_argument("--yes", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.what == "look":
            some, meta = look(a.package)
            print(f"{meta['title']}, version {meta['version']}: {len(some)} files, {sum(n for _, n, _ in some.values())/1e6:.1f} MB, whole, nothing private found")
        elif a.what == "live":
            d = live(a.package, sandbox=a.sandbox)
            print(f"{d['state']}: {d['doi']} (all versions: {d['doi_of_all_versions']}, {d['files']} files)")
        else:
            d = draft(a.package, a.after, repository=a.repository, deposition_id=a.deposition_id, sandbox=a.sandbox) if a.what == "draft" else publish(a.package, a.yes, repository=a.repository, sandbox=a.sandbox)
            print(f"{d['state']}: {d['doi']}"+(f", look at it: {d['look_at']}" if d["state"] == "DRAFT" else f". Next: tools/findings note REPOSITORY {a.package.resolve().name} published doi={d['doi']}"))
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
