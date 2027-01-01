"""Private, operator-built allowlist. Never read a grant from a star record."""
import csv
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import seal
import re

FIELDS = ("id tic star telescope instrument date filter uploader right day words article doi table row "
          "curve_kind curve_sha256 raw_sha256 exofop_fid exofop_url letter companions source").split()
PUBLIC = "id tic telescope instrument date filter right article doi table row curve_kind curve_sha256 raw_sha256 exofop_fid exofop_url".split()
PERMISSION = {"GRANTED", "PERMITTED"}
HOME = Path(__file__).resolve().parents[2]/".local/image_rights.csv"    # private, never in git
CONTACTED = {"LETTER WRITTEN", "SENT", "REFUSED", *PERMISSION}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def target(record):
    identity = json.loads((Path(record)/"identity.json").read_text())
    tic = str(identity.get("tic") or "")
    if not tic.isdecimal():
        raise ValueError("no TIC in identity")
    return tic


def configured():
    """The table of this computer: AUTOLAB_IMAGE_RIGHTS, else .local/image_rights.csv beside the program, so that no unit can forget it. An empty variable says: none."""
    path = os.environ.get("AUTOLAB_IMAGE_RIGHTS")
    if path is None and HOME.is_file():
        return HOME.resolve()    # its curves lie beside the table itself
    return Path(path) if path else None


def ledger():
    path = configured()
    if not path:
        raise ValueError("cannot judge: images/rights.csv is missing (no trusted image rights table configured)")
    return path


def by_tic():
    table = {}
    with seal.using(ledger(), "images/rights.csv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("invalid image rights header")
        for row in reader:
            table.setdefault(row["tic"], []).append(row)
    return table


def rows(tic, table=None):
    found = (by_tic() if table is None else table).get(tic, [])
    if len({r["id"] for r in found}) != len(found) or any(None in r.values() for r in found):
        raise ValueError("ambiguous or incomplete image rights")
    if len({r["companions"] for r in found}) > 1:
        raise ValueError("inconsistent companion audit")
    return found


def published(row):
    if not (row.get("article", "").strip() and re.fullmatch(r"10\.\d{4,9}/\S+", row.get("doi", ""))):
        raise ValueError("missing article or DOI")


def check(row):
    if row["right"] == "PUBLISHED":
        published(row)
    elif row["right"] in PERMISSION:
        if not row["words"].strip() or not row["uploader"].strip() or row["curve_kind"] != "permission":
            raise ValueError("missing grant words or uploader")
        datetime.date.fromisoformat(row["day"])
    else:
        raise ValueError(row["right"] or "no permission")
    if not all(row[k].strip() for k in ("id", "table", "row", "telescope", "instrument", "date")):
        raise ValueError("incomplete observation or row pointer")
    if not re.fullmatch("[a-f0-9]{64}", row["curve_sha256"]):
        raise ValueError("no verified curve checksum")


def path_for(row):
    check(row)
    return ledger().parent/"image_curves"/row["curve_sha256"]


def verified(path, row):
    data = seal.using(path, "images/"+path.name).read_bytes()
    if digest(data) != row["curve_sha256"]:
        raise ValueError("curve checksum mismatch")
    return data.decode(errors="replace")


def odds_input(record, table=None):
    """Only a usable library changes a legacy run. Bind all of this TIC's
    rows (including pending grants) and which files actually verified."""
    if not configured():
        return None
    try:
        tic = target(record)
    except (FileNotFoundError, ValueError):
        return None
    found = rows(tic, table)
    available = []
    for row in found:
        try:
            verified(path_for(row), row)
        except (OSError, ValueError):
            continue
        available.append(row["id"])
    if available:
        return digest(json.dumps([found, available], sort_keys=True).encode())
    return None


def citation(row):
    return {k: row[k] for k in PUBLIC if row[k]}


def audit(row, stars):
    """127 companion_in_calc, against the current odds scene (target first)."""
    if not stars or str(stars[0]["ID"]) != row["tic"]:
        raise ValueError("odds target differs from image TIC or scene missing")
    measured = json.loads(row["companions"])
    if not isinstance(measured, list):
        raise ValueError("missing companion audit")
    matches = []
    for c in measured:
        sep = float(c["sep"])
        # Never allow the host, or an unrelated catalogue outside this run.
        near = [s for s in stars[1:] if str(s["ID"]) != row["tic"] and math.isfinite(sep) and sep > .5
                and abs(s["sep"] - sep) <= max(.25, .08 * sep)]
        if not near:
            raise ValueError(f"uncounted companion at {sep:g} arcsec in {c['table']}")
        star = min(near, key=lambda s: abs(s["sep"] - sep))
        matches.append(dict(ID=star["ID"], sep=star["sep"]))
    return dict(sha256=digest(row["companions"].encode()), matches=matches)


def accepted(record, follow, stars, discover=False, *, require_accounted=False):
    """A direct request must identify one authorized curve. Discovery uses the
    library itself. In both cases take metadata exclusively from the table."""
    requests = [i for i in (follow or {}).get("images", []) if i.get("contrast_curve")]
    if not requests and not discover:
        return [], []
    try:
        table = rows(target(record))
    except (OSError, ValueError) as exc:
        return [], [str(exc)]
    good, no, seen = [], [], set()
    pending = any(r["right"] in ("LETTER WRITTEN", "SENT") for r in table)
    for i in requests:
        try:
            path = (record/i["contrast_curve"]).resolve()
            if not path.is_relative_to(record.resolve()):
                raise ValueError("curve outside record")
            sha = digest(path.read_bytes())
            options = [r for r in table if r["curve_sha256"] == sha and
                       all(str(i[k]) == r[k] for k in ("date", "telescope", "instrument", "filter", "exofop_fid")
                           if i.get(k)) and (not i.get("rights_id") or i["rights_id"] == r["id"])]
            if len(options) != 1:
                raise ValueError("no unique authorized row for this observation and checksum")
            check(options[0])
            seen.add(options[0]["id"])
        except (OSError, ValueError, TypeError) as exc:
            no.append(str(exc))
    for row in table:
        if not discover and row["id"] not in seen:
            continue
        try:
            path = path_for(row)
        except ValueError as exc:
            no.append(f"{row['id']}: {exc}")
            continue
        try:
            proof = dict(audit(row, stars), pending=pending)
        except (ValueError, KeyError, TypeError) as exc:
            if require_accounted:
                raise ValueError(f"image companion audit: {exc}") from exc
            return [], [*no, str(exc)]
        try:
            good.append((row, path, verified(path, row), proof))
        except (ValueError, OSError) as exc:
            no.append(f"{row['id']}: {exc}")
    if discover and not table:
        no.append("no observation in image rights")
    return good, no


def validate(record, odds):
    """Also close the cached and sibling-odds paths. A grant can be revoked."""
    checks = [c for c in odds.get("checks") or [] if str(c.get("what", "")).startswith("image ")
              and c["what"] != "image not used"]
    sources = odds.get("image_sources", [])
    if not (checks or sources or any(d.get("what") == "without any image" for d in odds.get("depends_on") or [])):
        return
    if not sources or len(sources) != len(checks):
        raise ValueError("missing image provenance")
    tic = target(record)
    table = {r["id"]: r for r in rows(tic)}
    proof = odds["image_companions"]
    stars = [dict(ID=tic), *proof["matches"]]
    pending = any(r["right"] in ("LETTER WRITTEN", "SENT") for r in table.values())
    for source in sources:
        row = table[source["id"]]
        if citation(row) != source or dict(audit(row, stars), pending=pending) != proof:
            raise ValueError("stale image source or companion audit")
        verified(path_for(row), row)


def observation(i):
    return " ".join(str(i[k]) for k in ("telescope", "instrument", "filter", "date") if i.get(k))


def published_companions(record):
    """A companion in the audit may come from a different paper than the curve."""
    table = rows(target(record))
    articles = {r["doi"]: r["article"] for r in table if r["right"] == "PUBLISHED"}
    measured = json.loads(table[0]["companions"]) if table else []
    for c in measured:
        c["article"] = articles.get(c.get("doi"), "")
        published(c)
        if not c.get("table") or not c.get("row"):
            raise ValueError("missing published table or row")
    return measured


def companion_matches(item, c):
    if isinstance(item, str):
        return (item.startswith(f"{float(c['sep']):.2f} arcsec, ") and
                item.endswith((f"({c['article']})", f"({c['article']} [likely])")))
    return all(item.get(k) == c[k] for k in ("doi", "table", "sep")) and item.get("article", c["article"]) == c["article"]


def page_inputs(record, odds, follows):
    """Check both direct requests and library discoveries, including cached odds."""
    images = [i for f in follows for i in f.get("images") or []]
    companions = [c for f in follows for c in f.get("companions") or []]
    sources = odds.get("image_sources") or []
    label = "image" if images else "companion"
    try:
        if images or companions:
            tic = target(record)
            scene = [dict(ID=tic), *(odds.get("image_companions") or {}).get("matches", [])]
            for i in images:
                label = "image " + (observation(i) or str(i.get("contrast_curve") or "unknown"))
                good, why = accepted(record, dict(images=[i]), scene)
                if not good or why:
                    raise ValueError("; ".join(why) or "no contrast curve")
                if i.get("companion"):
                    companions.append(i["companion"])
        label = "image " + ", ".join(observation(i) for i in sources)
        validate(record, odds)
        if sources:
            without(odds)
        if companions or (odds.get("image_companions") or {}).get("matches"):
            label = "companion"
            measured = published_companions(record)
            for item in companions:
                if not any(companion_matches(item, c) for c in measured):
                    raise ValueError("no matching published article, DOI and table")
    except (ValueError, KeyError, OSError, TypeError, AttributeError) as exc:
        raise ValueError(f"{label}: {exc}") from exc


def without(odds):
    values = [d.get("fpp") for d in odds.get("depends_on") or [] if d.get("what") == "without any image"]
    if len(values) != 1 or type(values[0]) not in (float, int) or not 0 <= values[0] <= 1:
        raise ValueError("missing or invalid chance without any image")
    return values[0]


def sentence(odds):
    """Page hook. Never include contact details, drafts or permission text."""
    def describe(r):
        if r["right"] == "PUBLISHED":
            source = f"{reference(r)}, {r['table']}"
        elif r["right"] in PERMISSION:
            source = "used with permission"
        else:
            raise ValueError("image has no permission")
        day = ("MJD " if r["instrument"] == "NIRC2" and "-" not in r["date"] else "") + r["date"]
        kind = r.get("curve_kind", "")
        extra = f", quality class {kind.split(':')[1]}" if kind.startswith("roboao_quality_class:") else ""
        return f"{r['telescope']} {r['instrument']} ({day}, {r.get('filter') or 'filter unknown'}{extra}), {source}"
    return " ".join("The odds use the contrast curve from " + describe(r) + "." for r in odds.get("image_sources", []))


def reference(r):
    published(r)
    return f"{r['article']}, DOI {r['doi']}"


def report(name, odds):
    """One signal, with its own comparison run. Do not apply a family factor."""
    return f"{name}. Without any image, the chance of another cause is {without(odds)}."


def page_section(record):
    """Read only the public record, including signals whose images came from discovery."""
    lines, refs = [], {}
    for path in sorted(Path(record).glob("fpp_[0-9][0-9].json")):
        odds = json.loads(path.read_text())
        sources = odds.get("image_sources") or []
        if not sources:
            continue
        name = json.loads((Path(record)/"identity.json").read_text())["name"]
        lines += [report(f"{name}.{path.stem.split('_')[-1]}", odds), "",
                  "| Observation and source | Where to get the curve |", "|---|---|"]
        for r in sources:
            if r["right"] == "PUBLISHED":
                refs[r["doi"]] = reference(r)
            line = sentence(dict(image_sources=[r]))
            where = r.get("exofop_url") or ("Ask the observers for the permitted file" if r["right"] in PERMISSION
                                            else f"Use the published table {r['table']}")
            if r.get("exofop_url"):
                where = f"<{where}>"
            raw = f" Original file SHA-256 `{r['raw_sha256']}`." if r.get("raw_sha256") else ""
            lines.append(f"| {line} | {where}.{raw} Curve SHA-256 `{r['curve_sha256']}`. |")
        lines.append("")
    if not lines:
        return ""
    if refs:
        lines += ["### Image references", "", "| Article and DOI |", "|---|", *(f"| {ref} |" for ref in refs.values()), ""]
    lines += ["To repeat the odds, check the original files and the curves separately. "
              "Save each verified curve in the `image_curves` folder beside your rights table, using its checksum as the filename. "
              "Set `AUTOLAB_IMAGE_RIGHTS` to that table before running `twice.py`.", ""]
    return "\n".join(["## Images used in the odds", "", *lines])


def page_errors(text, record=None):
    """Also check detached pages, where the odds files may be unavailable."""
    for line in text.splitlines():
        if "The odds use the contrast curve from " not in line:
            continue
        credit = line.strip().lstrip("|").partition("|")[0].strip()
        if credit.endswith(", used with permission."):
            continue
        cited = re.search(r"\), (.+?), DOI (\S+), (.+)\.$", credit)
        try:
            published(dict(article=cited[1], doi=cited[2]) if cited else {})
        except ValueError:
            return ["image without its article, DOI and table or permission"]
    if record is not None:
        try:
            expected = page_section(record)
        except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
            return [f"invalid image evidence: {exc}"]
        if (expected and expected not in text) or "The odds use the contrast curve from " in text.replace(expected, "", 1):
            return ["image citations or chance without images differ from the odds"]
    return []


def paper(records):
    """Use just the odds printed for each signal, including library discoveries."""
    lines, refs = [], {}
    for name, odds in records:
        sources = odds.get("image_sources") or []
        if sources:
            lines.append(report(name, odds))
            for r in sources:
                lines.append(sentence(dict(image_sources=[r])))
                if r["right"] == "PUBLISHED":
                    refs[r["doi"]] = reference(r)
    return lines, refs


def batch_images(folder, rows):
    def read(r):
        path = Path(folder)/r["folder"]/"record"/f"fpp_{r['planet'][-2:]}.json"
        return json.loads(path.read_text()) if path.is_file() else {}
    return paper((r["planet"], read(r)) for r in rows)
