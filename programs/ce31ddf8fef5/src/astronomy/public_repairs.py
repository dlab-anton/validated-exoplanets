"""Evidence for amendments to already published records. No change to a rule or measurement."""
from datetime import datetime, timezone
import csv
import json

import first_evidence
import first_lister


def utc_day(timestamp):
    d = datetime.fromisoformat(timestamp)
    if d.tzinfo is None:
        raise ValueError("missing time zone")
    return d.astimezone(timezone.utc).date().isoformat()


def earlier(hit, period, old):
    when = first_evidence.day(hit.get("when"))
    return bool(when and first_evidence.day(old) and when < old
                and hit.get("level") == "CANDIDATE" and not first_evidence.limited(hit)
                and first_lister.period_relation(hit["period"], period) == "same")


def candidate_credit(db, meta, challenge, row, credit):
    """A challenge points to a row, never establishes priority on its own."""
    loc = challenge["row"].removeprefix("raven:")
    part = loc.rsplit(":", 1)[0]
    if part != f'{meta["id"]}/nsfp09_table.csv':
        raise ValueError("not the candidates table")
    head, text = db.execute("SELECT head,text FROM row WHERE place=?", (loc,)).fetchone()
    fields = dict(zip(*csv.reader([head.removeprefix(","), text]), strict=True))
    day = utc_day(meta["created"])
    hit = dict(level=challenge["level"], when=day, period=fields["bls_per"], tic=fields["ticid"], where=loc)
    if (hit["tic"] != row["tic"] or not earlier(hit, float(row["period_days"]), credit["when"])
            or credit["who"] != challenge["credited"] or day != challenge["upper"]
            or challenge["lower"] != day):
        raise ValueError(f"{loc}: not an earlier dated candidate of {row['planet']}")
    by, publication = credit["who"].rsplit(", ", 1)
    if not by.startswith("ExoFOP user ") or not publication.endswith(")"):
        raise ValueError("check the later listing")
    return dict(credit, state="LISTED", when=day, row=hit, where=loc,
                who=f'Lafarga and co-authors in Zenodo record {meta["id"]}, posted on {day}. '
                    f'On {credit["when"]}, {by}), from the same group, listed it again')


def later_reports(record, number, zen):
    """Check the watchlist and the review. Neither supersedes the paper it followed."""
    ids, period, err = first_lister.star_ids_from_record(record, number)
    result = first_lister.check_signal(ids, period, err, record=record, allow_build_index=False)
    old = json.loads((record/"prior_old.json").read_text())
    ours = old["signals"][number]
    first = ours["first_published"]
    tic = str(old["tic"])
    reports = {}
    for hit in result["hits"]:
        if hit.get("relation") != "same" or not hit.get("when") or first_evidence.limited(hit):
            continue
        if hit["source"] == "git_aclaybrook" and hit["part"] == "data/watchlist.csv":
            commit, file, line = hit["place"].rsplit(":", 3)[1:]
            repo = zen/first_lister.GIT_REPOS[hit["source"]][1]
            text = first_lister._git_ro(repo, "show", f"{commit}:{file}").decode().splitlines()
            row = dict(zip(*csv.reader([text[0], text[int(line)-1]]), strict=True))
            when = utc_day(first_lister._git_ro(repo, "show", "-s", "--format=%cI", commit).decode().strip())
            if row["tic"] != tic or first_lister.period_relation(row["period"], period) != "same":
                raise ValueError("wrong watchlist row")
            reports["watch"] = (when, hit)
        elif hit["source"] == "zenodo_files" and hit["part"].endswith("/reviewed_signals.csv"):
            rid = hit["part"].split("/")[0]
            when = utc_day(json.loads((zen/f"{rid}.json").read_text())["created"])
            if ours["doi"].split(".")[-1] not in hit["excerpt"]:
                continue
            reports["review"] = (when, hit)
    watch, a = reports["watch"]
    review, b = reports["review"]
    if watch != a["when"] or review != b["when"]:
        raise ValueError("listing dates disagree")
    return later_credit(first, a, b)


def later_credit(first, a, b):
    watch, review = a["when"], b["when"]
    if not first < watch <= review:
        raise ValueError("check priority")
    return dict(state="LISTED", when=first, where=[a["place"], b["place"]],
                who=f'me on {first}. AClaybrook put it on a watchlist on {watch}. '
                    f'{b["who"]} cited my paper on {review}')


def pair_note(separation):
    return f"the two stars are {separation:g} arcseconds apart. I cannot tell from this list whether they share a pixel"


def corrected_doubts(doc):
    """Display only the supported pair statement. Retain the old text for seal verification."""
    rows = list(doc["doubts"])
    for fix in doc["pair_sources"]:
        i = fix["index"]
        item = rows[i]
        if item["who"]["work"] != fix["work"]:
            raise ValueError("wrong source for pair")
        if "citation" in fix:
            who = dict(item["who"], work=fix["citation"], url=fix["url"])
            rows[i] = dict(item, who=who)
        else:
            if "shares its TESS pixel" not in item["meaning"]:
                raise ValueError("no pixel statement to correct")
            rows[i] = dict(item, meaning=pair_note(fix["arcsec"]))
    return dict(doc, doubts=rows)
