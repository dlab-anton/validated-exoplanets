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
