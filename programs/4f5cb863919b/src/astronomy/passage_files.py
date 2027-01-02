"""Optional private shelf of line ranges, rebuilt from originals without a reader."""
import hashlib
import json
import os
from pathlib import Path
import re

import questions
import zenodo_files


def digest(data):
    return hashlib.sha256(data).hexdigest()


def shelf():
    """The named folder, else .local/passages of this copy: every lane sees the same shelf without being told. An empty name means none."""
    return os.environ.get("AUTOLAB_PASSAGES", str(Path(__file__).resolve().parents[2] / ".local/passages"))


def enabled():
    folder = shelf()
    return bool(folder and Path(folder).is_dir())


def location(star, key):
    folder = shelf()
    tic = str((star or {}).get("tic") or "")
    if folder and tic.isdecimal() and re.fullmatch("[0-9a-f]{16}", key or ""):
        return Path(folder) / (tic + "-" + key + ".json")


def of_stars(tics):
    """The files of the shelf that belong to these stars: each receipt, and the originals that it names."""
    tics, files = {str(t) for t in tics}, {}
    for path in sorted(Path(shelf()).iterdir()) if enabled() else ():
        if (m := re.fullmatch(r"(\d+)-[0-9a-f]{16}\.json", path.name)) and m[1] in tics:
            files[path.name] = path
            for sha in (cut["sha256"] for cut in json.loads(path.read_bytes())["cuts"]):
                if not re.fullmatch("[a-f0-9]{64}", sha):
                    raise ValueError(f"invalid source digest in {path}")
                files[sha] = path.with_name(sha)
    return files


def load(star, key, hit_hash):
    path = location(star, key)
    if not path or not path.is_file():
        return
    if path.is_symlink() or path.stat().st_size > 500000:
        raise ValueError("invalid source receipt")
    data = json.loads(path.read_bytes())
    h = data["hit"]
    if (str(data["tic"]) != str(star["tic"]) or h["hash"] != key or not h["addresses"]
            or not h["excerpt"] or hit_hash(h["excerpt"]) != key):
        raise ValueError("wrong source receipt")
    return data


def restore(answers, bundle, hit_hash):
    """Restore only hits actually cited in a reading of this star. Never substitute a successor."""
    if not enabled():
        return bundle
    current = {h["hash"] for h in bundle["hits"]}
    restored = {}
    for answer in answers:
        read = set(answer.get("hits_read") or ())
        for old in answer.get("needs_open") or ():
            key = old.get("hash") if isinstance(old, dict) else old
            if key and key in read and key not in current:
                receipt = load(bundle["star"], key, hit_hash)
                if receipt and receipt.get("restore"):
                    restored[key] = receipt["hit"]
        for signal in (answer.get("signals") or {}).values():
            if not isinstance(signal, dict):
                continue
            items = [signal]
            for field in ("doubts", "claims", "refutations"):
                items.extend(signal.get(field) or ())
            for item in items:
                if not isinstance(item, dict):
                    continue
                for key in [item.get("hash"), *(item.get("hashes") or ())]:
                    if key and key in read and key not in current:
                        receipt = load(bundle["star"], key, hit_hash)
                        if receipt and receipt.get("restore"):
                            restored[key] = receipt["hit"]
    if restored:
        hits = bundle["hits"] + list(restored.values())
        return dict(bundle, hits=hits, hit_count=len(hits))
    return bundle


def extract(folder, cuts):
    """Read exact inclusive line ranges. Corrupt material stops replay, never clears a vote."""
    chunks = []
    for cut in cuts:
        sha = cut["sha256"]
        if not re.fullmatch("[a-f0-9]{64}", sha):
            raise ValueError("invalid source digest")
        p = folder / sha
        if p.is_symlink() or p.stat().st_size > zenodo_files.MAX_BYTES:
            raise ValueError("invalid original")
        raw = p.read_bytes()
        if digest(raw) != sha:
            raise ValueError("changed original")
        lines = raw.decode("utf8").split("\n")
        for a, b in cut["lines"]:
            if not 1 <= a <= b <= len(lines):
                raise ValueError("invalid source lines")
            text = "\n".join(lines[a-1:b])
            if not text.strip():
                raise ValueError("empty passage")
            chunks.append(f'{cut["url"]} L{a}-{b} SHA256 {sha}\n{text}')
    result = "\n".join(chunks)
    if len(result) > zenodo_files.MAX_PASSAGE or questions.EMAIL_RE.search(result):
        raise ValueError("unsafe or oversized passage")
    return result


ADDRESS = re.compile(r"\S+ L\d+-\d+ SHA256 [0-9a-f]{64}")    # the line that extract puts above each part


def values(text):
    """The words and numbers of a text, whole and in their order, without the signs that only hold them together."""
    return [w for w in (x.strip(":") for x in re.split(r"[\s\"'{}\[\](),;|]+", text)) if w]


def unseen(page, hit, saved, vote):
    """The page, if it holds anything beyond what the judges of this vote were shown, else "": a source text that arrives later and only repeats the row takes no vote
    back. Each part has to stand there whole, value for value and in the same order. Where a source was missing, the page is always new (card 397)."""
    if not page or not saved or saved.get("passage_id") or not vote or not str(vote.get("verdict")).startswith(("no obstacle", "obstacle")) or vote.get("unresolved"):
        return page
    shown = [values(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)) for x in (hit.get("excerpt"), saved.get("source_context"), saved.get("source_data")) if x]
    parts = [[]]
    for line in page.split("\n"):
        if ADDRESS.fullmatch(line):
            parts.append([])
        else:
            parts[-1].append(line)
    def stands(part):
        return any(part == text[i:i+len(part)] for text in shown for i in range(len(text)-len(part)+1))
    return "" if all(stands(values("\n".join(x))) for x in parts) else page


def page(star, hit, hit_hash):
    if not hit or not enabled():
        return ""
    key = hit["hash"]
    receipt = load(star, key, hit_hash)
    if not receipt:
        return ""
    old = receipt["hit"]
    if hit_hash(hit["excerpt"]) != key or old["addresses"] != hit.get("addresses"):
        return ""
    text = extract(location(star, key).parent, receipt["cuts"])
    if not text or digest(text.encode()) != receipt["page"]:
        raise ValueError("source receipt no longer reproduces")
    return text
