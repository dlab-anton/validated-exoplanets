"""When the other planets of a star pass, so that their transits can be left out while one is measured. No NumPy: the chain asks here too.

A list can be hours off after some years. TIC 404736082.01: the listed period is two minutes too long, its transits were left out 2.8 hours too late, and what stayed looked like a second eclipse
of the other planet. So a planet that has been measured passes when its measurement says, and tools/pipe measures the others once more if that moves a transit by more than a tenth of its length."""
import json
from pathlib import Path
import seal


def read(folder, number):
    p = Path(folder)/f"planet_{str(number).zfill(2)}.json"
    return json.loads(p.read_text()) if p.is_file() else {}


def off(a, b, low, high):
    """By how many hours two beats (period, epoch, ...) part between two days, at most."""
    out = []
    for day in (low, high):
        c = b[1]+round((day-b[1])/b[0])*b[0]
        n = round((c-a[1])/a[0])
        out.append(24*abs(a[1]+n*a[0]-c))
    return max(out)


def _read_json(path):
    return json.loads(seal.using(path).read_text()) if path.is_file() else {}


def _same_period(a, b):
    return bool(a and b) and abs(a/b-1) <= .01


def period_of(folder, number, settled=None):
    """The one answer for what the light says about signal `number`:
    dict(state, signal, period, epoch, hours, depth_ppm, error, orbits, listed_period, explained) or None.
    Follows settle.json's mapping (`signal`: '01', 'new1', ...) into explanation.json, and falls back to explanation.json[nn] when settle.json is absent or stale."""
    folder, nn = Path(folder), str(number).zfill(2)
    exp = _read_json(folder/"explanation.json").get("signals") or {}
    got = (settled.get("signals") if isinstance(settled, dict) and "signals" in settled else settled) if settled is not None else (_read_json(folder/"settle.json").get("signals") or {})
    s, raw = got.get(nn), exp.get(nn)
    if s and exp and s.get("state") in ("SETTLED", "CORRECTED", "OPEN", "ONE DIP"):
        fits = lambda x: x is not None and (not (s.get("period") and x.get("period")) or _same_period(x["period"], s["period"]))
        if not fits(exp.get(s.get("signal") or nn)) and not fits(raw):    # the explanation was made anew after settle.json, which does not belong to it any more
            s = None
    if s and s.get("state") in ("SETTLED", "CORRECTED", "OPEN", "ONE DIP"):
        key = s.get("signal") or nn
        x = exp.get(key)
        if exp and not fits(x):
            key, x = nn, raw
        if x is not None:
            x = dict(x)
            if s["state"] in ("SETTLED", "CORRECTED") and x.get("end") == "open":
                x["end"] = "settled"
            if s.get("beside_the_list") and not x.get("beside_the_list"):
                x["beside_the_list"] = dict(listed_period=s.get("listed_period"), orbits=s.get("orbits"), **s["beside_the_list"])
        return dict(
            state=s["state"], signal=key,
            period=(x or s).get("period"), epoch=(x or s).get("epoch"),
            hours=(x or s).get("hours"), depth_ppm=(x or s).get("depth_ppm"),
            error=s.get("error") if s.get("error") is not None else (x or {}).get("chance_of_error"),
            orbits=s.get("orbits"), listed_period=s.get("listed_period"),
            explained=x,
        )
    if raw is not None:
        return dict(
            state=s.get("state") if s else None, signal=nn,
            period=raw.get("period"), epoch=raw.get("epoch"),
            hours=raw.get("hours"), depth_ppm=raw.get("depth_ppm"),
            error=raw.get("chance_of_error"), orbits=None, listed_period=None,
            explained=dict(raw),
        )
    if s:
        return dict(state=s.get("state"), signal=s.get("signal"), period=s.get("period"), epoch=s.get("epoch"), hours=s.get("hours"), depth_ppm=s.get("depth_ppm"), error=s.get("error"), orbits=s.get("orbits"), listed_period=s.get("listed_period"), explained=None)
    return None


def said(folder):
    """The whole answer of tools/explain for each signal of the star, by number (resolved through settle.json)."""
    folder = Path(folder)
    exp = _read_json(folder/"explanation.json").get("signals") or {}
    got = _read_json(folder/"settle.json").get("signals") or {}
    if not exp and not got:
        return {}
    out, claimed = {}, set()
    for n in list(dict.fromkeys([*got, *exp])):
        if n in claimed:
            continue
        info = period_of(folder, n)
        if info and info["explained"] is not None:
            out[n] = info["explained"]
            if info["signal"] and info["signal"] != n and info["state"] in ("SETTLED", "CORRECTED", "OPEN", "ONE DIP"):
                claimed.add(info["signal"])
    return {k: v for k, v in out.items() if k not in claimed or k in got}


def rather_once(x):
    """Is it likelier that one of these dips came only once than that any of the periods is right? Then the light names no period. EPIC 249236972.01: its most likely one had a chance of .014, and measured with that a planet became a false alarm."""
    return x["end"] == "open" and max((p for _, p in x.get("came_once") or ()), default=0.) > x["chance"]+sum(o["chance"] for o in x["others"])


def explained(folder):
    """The same for those signals to which it gives a clock."""
    return {n: x for n, x in said(folder).items() if x["end"] not in ("not seen", "not asked") and not x["end"].startswith("same as") and not rather_once(x)}


def rows(folder):
    """The signals of the star with the period and the day that explain the light. What the lists say is only where that search began."""
    out = json.loads((Path(folder)/"signals.json").read_text())["signals"]
    exp = explained(folder)
    for r in out:
        x = exp.get(str(r["number"]).zfill(2))
        if x and x.get("period") and x.get("epoch") and x["end"] in ("settled", "open", "not explained"):
            near = r.get("duration_hours") and 1/1.6 < x["hours"]/r["duration_hours"] < 1.6    # the search has lengths in steps of 1.6, the list may know it better
            r.update(period=x["period"], epoch=x["epoch"], duration_hours=r["duration_hours"] if near else x["hours"])
    return out


def beat(folder, row):
    """(period, epoch, hours) as listed, or as measured if that is somewhere else; and the times of its own of a planet that keeps no even beat."""
    old = read(folder, row["number"])
    listed = row["period"], row["epoch"], row["duration_hours"]
    v = old.get("values", {})
    if not all((v.get(k) or {}).get("value") for k in ("period", "epoch", "duration")):
        return listed
    own = {t["n"]: t["beside_the_beat_min"]/1440 for t in old.get("transits", []) if t.get("beside_the_beat_min")}
    mine = v["period"]["value"], v["epoch"]["value"], v["duration"]["value"]
    if own:
        return *mine, own
    days = [t["expected_bjd"] for t in old.get("transits", []) if t.get("state") == "kept" and t.get("expected_bjd")]
    if not days or off(listed, mine, min(days), max(days)) <= .1*mine[2] and mine[2] <= 1.1*listed[2]:
        return listed
    return round(mine[0], 6), round(mine[1], 3), round(mine[2], 2)    # rounded, so that the same is left out when the whole is done again


def others(folder, rows, nn):
    """The beats of all other known periodic signals of the star (listed and settled/open in explanation.json), by number/name."""
    row = next(r for r in rows if r["number"] == nn)
    out = {r["number"]: beat(folder, r) for r in rows if r is not row and r.get("period") and r.get("epoch") and r.get("duration_hours") and abs(r["period"]/row["period"]-1) > .001}
    have = [row["period"], *(b[0] for b in out.values())]
    for k, x in said(folder).items():
        if k == nn or k in out or x.get("end") not in ("settled", "open") or rather_once(x):
            continue
        if x.get("period") and x.get("epoch") and x.get("hours") and all(abs(x["period"]/p-1) > .001 for p in have):
            out[k] = (x["period"], x["epoch"], x["hours"])
            have.append(x["period"])
    return out


def told(some):
    """For the record: which times were left out."""
    return [dict(number=n, period=b[0], epoch=b[1], hours=b[2], **({"own": {str(k): x for k, x in b[3].items()}} if len(b) > 3 else {})) for n, b in some.items()]


def moved(folder, nn):
    """Would other times be left out today than when this planet was measured?"""
    folder = Path(folder)
    old, now = read(folder, nn), rows(folder)
    if "masked" not in old or not any(r["number"] == nn for r in now):
        return False
    days = [t["expected_bjd"] for t in old.get("transits", []) if t.get("expected_bjd")] or [2459000., 2461000.]
    then, today = {m["number"]: m for m in old["masked"]}, others(folder, now, nn)
    if then.keys() != today.keys():
        return True
    for n, b in today.items():
        m = then[n]
        if off((m["period"], m["epoch"]), b, min(days), max(days)) > .1*b[2] or abs(m["hours"]/b[2]-1) > .1 or bool(m.get("own")) != (len(b) > 3):
            return True
        if len(b) > 3 and any(abs(x-m["own"].get(str(k), 9.))*24 > .1*b[2] for k, x in b[3].items()):
            return True
    return False
