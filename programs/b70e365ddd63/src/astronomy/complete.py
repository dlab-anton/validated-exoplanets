"""Is everything there that a planet needs before it goes out? One list for the flow, which mends what is missing, and for the builder, which takes only complete signals."""
import csv
import datetime
import json
from pathlib import Path

import raw
import verdict

SEARCH_DAYS = 7    # the rule of the project: a planet goes out before its search for earlier work is older than this
BUILD_DAYS = 1    # kept free for the build and its review, so the search is made again this much earlier
SEARCH_AGAIN = SEARCH_DAYS-BUILD_DAYS
MEASURE_AGAIN = "fit table missing: measure again"    # the flow finds its station by these words


def no_fit_table(planet, chain):
    """The samples of the fit, with the limb darkening that the odds need. Without them fpp.py took a usual value and said nothing (31 December 2026, 74 records).
    A signal too weak for a fit has no error of its period, and no samples."""
    if not (((planet or {}).get("values") or {}).get("period") or {}).get("err_plus"):
        return ""
    if Path(chain).is_file():
        with Path(chain).open(newline="") as f:
            first = next(csv.DictReader(f), None)
        if first and first.get("u1") and first.get("u2"):
            return ""
    return MEASURE_AGAIN


def asked(prior):
    """When the oldest answer was given on which the search for earlier work rests. A search put together today can rest on answers of last week. None when nobody can say.
    An archive that cannot hold the star (the Kepler lists outside their field) was not asked and has no time."""
    times = [s.get("asked_utc") for s in prior.get("sources") or [] if s.get("must") and s.get("state") != "CANNOT HOLD IT"] or [prior.get("made_utc")]
    if not all(times):
        return None
    when = [datetime.datetime.fromisoformat(t.replace("Z", "+00:00")) for t in times]
    return min(t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc) for t in when)


def age(prior, now=None):
    """Days since then, or None."""
    then = asked(prior)
    return None if then is None else ((now or datetime.datetime.now(datetime.timezone.utc))-then).total_seconds()/86400


def old_search(prior, now=None):
    days = age(prior, now)
    if days is None:
        return "the search for earlier work does not say when it was made"
    return f"the search for earlier work is {days:.1f} days old, at most {SEARCH_DAYS}: ask again" if days > SEARCH_DAYS else ""


def no_odds(record, nn):
    odds, why, _ = verdict.odds_record(Path(record), nn)
    return "" if odds is not None else f"the odds of planet {nn} are not complete: {(why or ['missing'])[0]}"


def lacks(record, nn):
    """All that is missing in the record of one planet, each with what ends it."""
    record = Path(record)
    table = no_fit_table(verdict.read(record/f"planet_{nn}.json"), record/f"planet_{nn}_chain.csv")
    return [x for x in (table, raw.gap(record), no_odds(record, nn)) if x]


def sibling_odds(home, record):
    """A public planet stays on the page of its star, so the whole page stops when its odds are not complete (TOI-761, batch 14). home: the folder of the star in the public repository. The odds of the record count too, as the builder takes them where a companion is new."""
    home, record = Path(home), Path(record)
    gone = {n for n, x in ((verdict.read(home/"record/status.json") or {}).get("signals") or {}).items() if isinstance(x, dict) and x.get("what") == "withdrawn"}
    public = [p.stem[-2:] for p in sorted((home/"record").glob("planet_[0-9][0-9].json"))]
    return [f"public planet of the same star: {why}" for n in public if n not in gone and (why := no_odds(home/"record", n)) and no_odds(record, n)]


def oldest(priors, now):
    """(days, name) of the oldest search among these files, {name: path}."""
    return max(((d, n) for n, p in priors.items() if (d := age(verdict.read(Path(p)) or {}, now)) is not None), default=None)
