"""Small candidate tables. One schema, one shelf list, one part per file.

Rows use physical line numbers, zero-based JSON subscripts or JSON keys.
Never extract archive paths to disk or run code from a deposit.
"""
import csv
import hashlib
import io
import json
import math
import re
import tarfile
import zipfile
from urllib.parse import quote

import listing_dates as dates


def signal(row, star, period, disposition, epoch=None, *, offset=2457000, hours="", name="", against=False, also=""):
    kind, number = str(star).split() if " " in str(star) else ("TIC", str(star))
    if kind not in ("TIC", "KIC", "EPIC") or not number.isdigit() or not int(number):
        raise ValueError(f"bad identifier at {row}")
    if not 0 < float(period) < math.inf:
        raise ValueError(f"bad period at {row}")
    bjd = float(epoch)+offset if epoch not in (None, "") else ""
    if bjd != "" and not 2400000 <= bjd < math.inf:
        raise ValueError(f"bad epoch at {row}")
    return dict(file_row=str(row), tic="", kic="", epic="", name=name or f"{kind} {number}",
                period_days=str(period), epoch_bjd=str(bjd), duration_hours=str(hours or ""),
                disposition=" ".join(disposition.split()), role="against" if against else "candidate",
                also=also) | {kind.lower(): str(int(number))}


def table(raw):
    return enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2)


def diamante(raw):
    for i, r in table(raw):
        linear = float(r["periodLin"] or 0) > 0
        # Montalto 2210.14559 explicitly retained the stars flagged for poor astrometry.
        yield signal(i, r["ticID"], r["periodLin" if linear else "periodBLS"],
                     "binflag="+r["binflag"]+("" if linear else " (periodBLS)"),
                     r["t0Lin" if linear else "t0Fit"], hours=float(r["duration"])*24) | {"refmask": r["refmask"]}


def alerts(raw):
    for i, r in table(raw):
        if r["Period"] != "NaN":
            yield signal(i, r["#tic_id"], r["Period"], r["Disposition"], r["Epoc"],
                         name="TOI-"+r["toi_id"], hours=r["Duration"], against=r["Disposition"] != "PC")


def atlas(raw):
    for i, r in enumerate(json.loads(raw)["candidates"]):
        words = r["status"]+" "+(r["deep"] or "")
        yield signal(f"candidates[{i}]", r["tic"], r["period"], words, name=r["key"],
                     against=r["status"].lower() in ("rejected", "failed", "binary", "false positive", "not a candidate")
                     or "REJECTED" in words)


def hunter(raw):
    for i, r in table(raw):
        yield signal(i, r["star_id"], r["period_days"], "interesting="+r["interesting"],
                     against=r["interesting"] != "True")


def lines(raw):
    return enumerate(raw.decode("utf-8-sig").splitlines(), 1)


def morgan(raw):
    text = raw.decode("utf-8-sig")
    for m in re.finditer(r"(?ms)^\| \*\*TIC\*\* \| (\d+)(.*?)(?=^## |\Z)", text):
        block = m[2]
        period = re.search(r"\*\*Period\*\* \| ([\d.]+)", block)
        epoch = re.search(r"\| BTJD ([\d.]+)", block)
        hours = re.search(r"\*\*Duration\*\* \| ~?([\d.]+) hours", block)
        yield signal(text.count("\n", 0, m.start())+1, m[1], period[1], "TESS planet candidates",
                     epoch[1] if epoch else None, hours=hours[1] if hours else "")


def canton(raw):
    for i, s in lines(raw):
        if m := re.match(r"\| \[(\d+)\]\(TIC\d+\) \| ([^|]+)", s):
            for period in re.findall(r"([\d.]+) d", m[2]):
                yield signal(i, m[1], period, "TESS candidates")


def rastogi(raw):
    for i, s in lines(raw):
        if s.startswith("| **TIC ") and "| TIC " in s:
            c = [x.strip(" *") for x in s.split("|")]
            yield signal(i, c[2], c[6], c[12], c[7], offset=0, name=c[1], against="Viable New" not in c[12])


def dragon(raw):
    for i, s in lines(raw):
        if s.startswith("| | TOI-"):
            names = re.findall(r"TOI-(\d+)( [bc])? *\|", s)
        elif s.startswith(("| Orbital period |", "| Period |")):
            for (toi, suffix), val in zip(names, s.split("|")[2:-1], strict=True):
                if toi in TOI_TIC:
                    yield signal(i, TOI_TIC[toi], val.split()[0], val.strip(), name=f"TOI-{toi}{suffix}")
                elif suffix:
                    raise ValueError("missing TIC for TOI-"+toi)


def sauron(raw):
    for i, s in lines(raw):
        if m := re.search(r"TIC (\d+)\*\*.*?P ~ ([\d.]+)", s):
            yield signal(i, m[1], m[2], s.split("?", 1)[-1])


def eschen(raw):
    member = "mnras_template.tex"
    with tarfile.open(fileobj=io.BytesIO(raw)) as z:
        data = z.extractfile(member).read()
    for i, s in lines(data):
        if m := re.search(r"\$(\d{7,9})\$\s*&\s*\$([\d.]+)[^&]+&\s*\$(245[\d.]+)", s):
            yield signal(f"{member}:{i}", m[1], m[2], "Planet Candidates", m[3], offset=0, also="13112476")


def member(raw, path):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name, = [n for n in z.namelist() if n == path or n.endswith("/"+path)]
        return name, z.read(name)


def polymeras(raw):
    name, data = member(raw, "candidates.csv")
    for i, r in table(data):
        if r["period_days"]:
            yield signal(f"{name}:{i}", r["catalog_id"], r["period_days"], "tier "+r["tier"]+" "+r["prior_status"],
                         r["t0"], offset={"BTJD": 2457000, "BKJD": 2454833}[r["t0_system"]],
                         hours=r["duration_hours"], name=r["star_name"], against=r["tier"] not in ("1", "2"),
                         also="25873803")


def watt(raw):
    name, data = member(raw, "candidates_mrt.txt")
    for i, s in lines(data):
        if re.match(r"^ *\d+ +[ABCS] ", s):
            tier = s[10:14].strip()   # Note 1: only A and B are proposed as candidates
            yield signal(f"{name}:{i}", s[:9].strip(), s[15:24].strip(), "Tier "+tier, s[34:43].strip(),
                         hours=s[148:153].strip(), against=tier not in ("A", "B"))


def shabtay(raw):
    for i, s in lines(raw):
        if m := re.match(r"\| \*\*(TIC \d+\.01)\*\* \| ([\d.]+).*?\[10.5281/zenodo\.(\d+)", s):
            yield signal(i, m[1].split(".")[0], m[2], "Candidate", name=m[1], also=m[3])


def backlog(raw):
    for r in json.loads(raw):
        if r["class"] == "periodic":
            d, status = r["detection"], r["panel"]["status"]
            yield signal(r["id"], r["tic_id"], d["period_days"], status, d["t0_btjd"],
                         name=r["id"], against=status != "flagged-for-review")


def neat(raw):
    for i, r in table(raw):
        if r["interpretation"].startswith("Repeated spacing"):
            yield signal(i, r["tic"], r["conditional_period_d"], r["interpretation"],
                         r["conditional_epoch_btjd"], hours=r["duration_h"], name="T16 row "+r["t16_row"])


def gupta(raw):
    name, data = member(raw, "report/data.json")
    for key, r in json.loads(data)["candidates"].items():
        yield signal(f"{name}:candidates/{key}", f'KIC {r["kic"]}', r["period_d"], "candidates",
                     r["t0_bjd"], offset=0, hours=r["box_duration_h"], name=key) | {"tic": str(int(r["tic"])) if r.get("tic") else ""}


# TOI-only columns of the Dragon-Folly table, joined to NEA toi.toi → toi.tid.
TOI_TIC = {'4298': '146282666'}

# Parser, minimum number of periodic rows in the saved edition, file, attribution.
SOURCES = (
    (diamante, 1160, "https://archive.stsci.edu/hlsps/diamante/hlsp_diamante_tess_lightcurve_catalog_tess_v2_cat.csv", "Montalto (DIAmante v2)"),
    (alerts, 324, "https://archive.stsci.edu/hlsps/tess-data-alerts/hlsp_tess-data-alerts_tess_phot_alert-summary-s01+s02+s03+s04_tess_v9_spoc.csv", "TESS project"),
    (atlas, 69, "https://raw.githubusercontent.com/raultovar-space/tess-planet-hunt/{sha}/live/data.json", "raultovar-space on GitHub"),
    (hunter, 251, "https://raw.githubusercontent.com/ericmc2408-dotcom/planet-hunter/{sha}/TOTAL_FINAL.csv", "ericmc2408-dotcom on GitHub"),
    (morgan, 2, "https://raw.githubusercontent.com/morganb180/tess-planet-candidates/{sha}/README.md", "morganb180 on GitHub"),
    (canton, 2, "https://raw.githubusercontent.com/danielcanton/tess-candidates/{sha}/README.md", "danielcanton on GitHub"),
    (rastogi, 3, "https://raw.githubusercontent.com/AkshatRastogi-1nC0re/tess-subneptune-candidates/{sha}/README.md", "Akshat Rastogi on GitHub"),
    (dragon, 2, "https://raw.githubusercontent.com/Dragon-Folly/tess-inner-candidates/{sha}/README.md", "Dragon-Folly on GitHub"),
    (sauron, 1, "https://raw.githubusercontent.com/sauronsoul-bit/tess-candidates/{sha}/README.md", "sauronsoul-bit on GitHub"),
    (eschen, 9, "https://arxiv.org/src/2406.06688v1", "Eschen and Kunimoto"),
    (polymeras, 102, "https://zenodo.org/api/records/25878063/files/bapoliss/exoplanet-candidates-v1.11.0.zip/content", "zenodo.25878063"),
    (watt, 343, "https://zenodo.org/api/records/22133172/files/data_release.zip/content", "zenodo.22133172"),
    (shabtay, 3, "https://raw.githubusercontent.com/ShabtaySpace/exoplanet-candidates/{sha}/README.md", "Ori Shabtay on GitHub"),
    (backlog, 1, "https://raw.githubusercontent.com/denhanglim/planet-backlog/{sha}/data/candidates.json", "denhanglim on GitHub"),
    (neat, 3, "https://raw.githubusercontent.com/Neat2b/TESS-Exoplanet-Search/{sha}/results/tables/targets.csv", "Neat2b on GitHub"),
    (gupta, 3, "https://zenodo.org/api/records/24220677/files/ZyushgPlanet_Zenodo.zip/content", "zenodo.24220677"),
)


def github(read, template, get):
    """Use path history, not the date of HEAD. Commits on the same UTC day
    as the current file cannot move its rows to an earlier day."""
    _, _, _, owner, repo, _, path = template.split("/", 6)
    api = f"https://api.github.com/repos/{owner}/{repo}/commits?path={quote(path, safe='')}&per_page=100"
    history = []
    page = 1
    while True:
        batch = json.loads(get(api if page == 1 else api+f"&page={page}"))
        if not isinstance(batch, list) or not batch and not history:
            raise ValueError(f"missing file history for {repo}/{path}")
        for entry in batch:
            day = dates.iso(entry["commit"]["committer"]["date"])
            sha = entry["sha"]
            if not day or not re.fullmatch("[a-f0-9]{40}", sha):
                raise ValueError(f"bad history for {repo}")
            history.append((day, sha))
        if len(batch) < 100:
            break
        page += 1
    current, latest = history[0]
    url = template.format(sha=latest)
    rows = list(read(get(url)))
    for r in rows:
        r.update(day=current, commit=latest)
    # Match the signal through edits to its period, e.g. TOI-4298 b.
    for day, sha in reversed(history[1:]):
        if day >= current:
            continue
        for old in read(get(template.format(sha=sha))):
            for r in rows:
                if (day < r["day"] and old["tic"] == r["tic"] and old["role"] == r["role"]
                        and dates.same_period(old["period_days"], r["period_days"])):
                    r.update(day=day, commit=sha)
    for r in rows:
        r.update(precision="exact", basis="git "+r.pop("commit")+" (file commit UTC, visibility unknown)")
    return url, rows


def cut(spec, get):
    read, minimum, url, who = spec
    if "{sha}" in url:
        url, rows = github(read, url, get)
    else:
        raw = get(url)
        rows = list(read(raw))
        if who.startswith("zenodo."):
            paper = dates.papers()[who]
            if hashlib.sha256(raw).hexdigest() != paper["source_sha256"]:
                raise ValueError(f"changed deposit {who}")
            who = paper["who"]+" in Zenodo record "+who.split(".")[1]
            day, precision, basis = paper["day"], "exact", "Zenodo created UTC, this edition"
        elif read is diamante:
            day, precision, basis = "2022-10-27", "upper limit", "MAST hp_last_update, DIAmante v2"
        elif read is alerts:
            day, precision, basis = "", "upper limit", "v9 observed on shelf, collection date is not a row date"
        else:
            day, precision, basis = "", "upper limit", "arXiv v1 submitted 2024-06-10, announcement unknown"
        for r in rows:
            r.update(day=day, precision=precision, basis=basis)
    if len(rows) < minimum:
        raise ValueError(f"short {read.__name__}: {len(rows)} rows, expected at least {minimum}")
    for r in rows:
        r.update(who=who, file_url=url)
    return rows


def parts(get, have):
    """Shelf.refresh publishes all parts together or keeps the last complete index."""
    changes = []
    for spec in SOURCES:
        name = spec[0].__name__+".tsv"
        rows = cut(spec, get)
        stream = io.StringIO()
        writer = csv.DictWriter(stream, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        raw = stream.getvalue().encode()
        mark = hashlib.sha256(raw).hexdigest()
        if have(name, mark):
            yield dict(name=name)
        else:
            changes.append(f"{name} ({len(rows)} rows)")
            yield dict(name=name, url=rows[0]["file_url"], raw=raw, mark=mark, expected_rows=len(rows))
    have.extra["changed"] = changes


def identifiers(head, text):
    # Do not index record numbers, dates or digits in URLs as star IDs.
    d = dict(zip(head[1:].split("\t"), next(csv.reader([text], delimiter="\t")), strict=True))
    names = {f"{k.upper()} {d[k]}" for k in ("tic", "kic", "epic") if d[k]}
    if toi := re.match(r"TOI-(\d+)", d["name"]):
        names.add("TOI "+toi[1])
    return names


def says(d, row):
    return ("MENTION" if d["role"] == "against" else "CANDIDATE",
            f'{d["who"]}, {d["name"]}, {d["file_row"]}: {d["disposition"]}')


def turn(row):
    d = row["data"]
    return dict(row, date=d["day"], precision=d["precision"], date_source=d["basis"])


def montalto(fields):
    # The public export removes User. The source's own note can still identify the report.
    return isinstance(fields, dict) and (str(fields.get("User", "")).strip().lower() == "montalto" or
            bool(re.search(r"(?i)\bmontalto \(2022\)", str(fields.get("Notes", "")))))


def duplicate(part, data, other, address, same_author=False):
    """Call only for two witnesses of the same signal. A matching star or
    another contributor to the same archive does not establish a copy."""
    if part == "alerts.tsv" and other in ("exofop_toi", "nea_toi"):
        return True
    if part == "diamante.tsv":
        # DIAmante v2 readme-catalog, refmask: 2 TOI, 4 cTOI. Montalto
        # also submitted previously unnumbered candidates himself.
        mask = int(data.get("refmask") or 0)
        if other in ("exofop_toi", "nea_toi") and mask & 2:
            return True
        if other == "exofop_ctoi" and (mask & 4 or same_author):
            return True
    if part == "neat.tsv" and other == "t16":
        return True
    if other in ("zenodo_files", "zenodo"):
        records = re.findall(r"/records/(\d+)", data.get("file_url", ""))
        return any(r and re.search(rf"(?<!\d){r}(?!\d)", address) for r in [*records, data.get("also")])
    return False
