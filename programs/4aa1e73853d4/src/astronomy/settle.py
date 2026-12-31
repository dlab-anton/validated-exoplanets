"""Does the light settle the listed periods, and how sure is that? For a run over many stars, before anything dear is done. One program, one answer: tools/explain has asked the light, and here its explanation.json is held against the lists.

  tools/settle RECORD       reads explanation.json and signals.json, writes settle.json

settle.json: for each listed signal `state`: SETTLED (the light settles the listed period), CORRECTED (the listed signal, with a period that the list had slightly wrong, or of which the list has only every second, third, 29th dip, or a part of the period, and the light is empty where only the list wants a dip: then `listed_period`, `orbits` and `beside_the_list` say what the light shows at the times that only one of the two has), ANOTHER PERIOD, OPEN (the light has it, with several periods), ONE DIP, NOT ASKED (a period below half a day, which the
search does not reach), NOT FOUND; `error`: the corrected chance that the period is wrong; `error_b`: what the equation alone says; `agreed`: does the second program, which is told nothing, settle the same one.
Exam 2 is held with frozen copies of both programs and not with this one."""
import argparse
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import verdict

NOT_THERE = "not seen", "not asked", "same as", "a wave"    # what is told of a name in a list, or of the star, and is no signal in the explanation


def settled_(x):
    """Is this signal settled by the light? Either explain.py called it settled, or it left it open with a corrected chance of error below verdict.PERIOD (TOI-6633.01: 0.00718 < 0.01 vs decide.py's 1/148)."""
    return x["end"] == "settled" or x["end"] == "open" and x.get("error") is not None and x["error"] < verdict.PERIOD


def listed(record):
    """Every signal of the lists that has a number: period, its error, epoch."""
    f = record/"signals.json"
    out = {}
    for s in (json.loads(f.read_text()).get("signals") or []) if f.is_file() else []:
        if not s.get("number"):
            continue
        v, mended = (s.get("values") or {}).get, s.get("from_the_light") or {}
        was = mended.get("was") or {}
        if mended.get("orbits"):    # what the list had, as in tools/explain
            s = dict(s, **was, **({"duration_hours": None} if "duration_hours" in (mended.get("what") or ()) and "duration_hours" not in was else {}))
        err = lambda k: max([abs(x) for x in ((v(k) or {}).get("err_plus"), (v(k) or {}).get("err_minus")) if isinstance(x, (int, float))] or [0.])
        out[str(s["number"]).zfill(2)] = dict(name=s.get("name"), period=s.get("period") or None, period_err=err("period"), epoch=s.get("epoch"), epoch_err=err("epoch"), hours=s.get("duration_hours"), was=was.get("period"))
    return out


def off(P, want, hours, span):
    """How far the clocks of two periods part over the light, in units of what is allowed: one transit length and twice the listed error (95 per cent). Up to 1 they are the same."""
    room = hours/24/max(span, want["period"])+2*want["period_err"]/want["period"]
    return abs(math.log(P/want["period"]))/room


def on_the_day(P, t0, hours, want, span):
    """Is there a dip of this clock where the list has one? Two signals can have one period: a pair of stars with two eclipses, or two planets. The clock is good to one length over the light, farther from it less in proportion, and what the list says may be off by twice its
    error. Without a listed day the period alone counts. A list can have a wrong day as well: TIC 307788096.01, one of 41 sigma that two programs settle, stands there 20 hours beside its dips. So the day chooses between signals of one period, and it is told if none lies on it."""
    if not want["epoch"]:
        return True
    d, far = (want["epoch"]-t0+P/2) % P-P/2, abs(want["epoch"]-t0)
    return abs(d) <= (hours+max(hours, want["hours"] or 0))/48+hours/24*max(far/max(span, P)-1, 0)+2*want["epoch_err"]+2*want["period_err"]*far/P


def met(x, want, span):
    """Is the signal x of an answer the listed one?"""
    if want["period"]:
        return any(off(p, want, x["hours"], span) <= 1 for p in (x["period"], *(o["period"] for o in x.get("same_clock") or ())))    # periods that are one within their error
    if not want["epoch"]:
        return False
    d = (want["epoch"]-x["epoch"]+x["period"]/2) % x["period"]-x["period"]/2    # a listed dip without a period: a transit has to lie on it
    return abs(d) <= max(x["hours"], want["hours"] or 0)/48+2*want["epoch_err"]


def same(answer_, x, span):
    """Does the other program settle the same period? Where the last step of tools/explain has asked that, its answer; else by its rule."""
    if (x.get("honest") or {}).get("second_opinion") is not None:
        return x["honest"]["second_opinion"]
    return any(y["end"] == "settled" and honest_same(x["period"], y["period"], x["hours"], span) for y in answer_.values())


def honest_same(P, other, hours, span):
    """honest.same_period, which needs NumPy."""
    return abs(math.log(other/P)) <= max(hours/24/max(span, P), 2e-5)


SECTOR = 27.4    # days, two orbits of TESS: Ricker et al. 2015, JATIS 1, 014003


def corrected(x, want, piece=SECTOR):
    """Is it the listed signal with a better period? A transit lies on the listed day, and within one piece of light the two clocks part by at most one transit length, so somebody who had one piece could not tell them apart. piece: how many days the shortest light
    curve of the star has, for a list may come from that one: a sector of TESS, a campaign of K2 (some 80 days) or a quarter of Kepler (some 90). Who made a list from K2 knew the period three times better than from one sector."""
    return bool(want["period"] and want["epoch"]) and abs(math.log(x["period"]/want["period"])) <= x["hours"]/24/max(piece, x["period"]) and met(x, dict(want, period=None), 0)


def judged(want, b, a, span, piece=SECTOR, name=None):
    """What the answers say about one listed signal. name: under which tools/explain has it, if it looked for it at the listed times."""
    hit = [(n, x) for n, x in b.items() if x["end"] in ("settled", "open") and met(x, want, span)]
    good = [q for q in hit if settled_(q[1])]
    better = [] if good else [(n, x) for n, x in b.items() if settled_(x) and corrected(x, want, piece)]
    part = [] if good or better else [(n, x) for n, x in b.items() if settled_(x) and (y := x.get("beside_the_list")) and (y["listed_period"], y["listed_epoch"]) == (want["period"], want["epoch"])]
    if good or better or part:
        good, state = good or better or part, "SETTLED" if good else "CORRECTED"
        there = lambda x: on_the_day(x["period"], x["epoch"], x["hours"], want, span)
        n, x = max(good, key=lambda q: (there(q[1]), q[1]["sigma"]))
        return dict(state=state, signal=n, period=x["period"], epoch=x["epoch"], hours=x["hours"], sigma=round(x["sigma"], 2), depth_ppm=round(x["depth_ppm"], 1), error_b=(x.get("honest") or {}).get("by_the_equation", x["error"]), error=x["error"], agreed=None if a is None else same(a, x, span),
                    **(dict(listed_period=want["period"], orbits=x["beside_the_list"]["orbits"], beside_the_list={k: x["beside_the_list"][k] for k in ("new", "at_the_listed_times", "ratio", "empty") if k in x["beside_the_list"]}) if part else {}), **({} if there(x) or part else dict(another_day=f"the list has a day {24*abs((want['epoch']-x['epoch']+x['period']/2) % x['period']-x['period']/2):.0f} hours beside these dips")))
    among = [(n, x) for n, x in b.items() if x["end"] == "open" and any(met(dict(x, period=o["period"], epoch=o["epoch"], hours=o["hours"]), want, span) for o in x["others"])]
    if hit or among:
        n, x = max(hit or among, key=lambda q: q[1]["sigma"])
        return dict(state="OPEN", signal=n, sigma=round(x["sigma"], 2), chances=x["chances"][:5], periods=[x["period"], *(o["period"] for o in x["others"][:4])], agreed=None if a is None or not want["period"] else any(y["end"] == "settled" and met(y, want, span) for y in a.values()))
    if want["period"] and want["epoch"]:    # a signal on the listed day, with another clock
        on = [(n, x) for n, x in b.items() if x["end"] in ("settled", "open") and abs(math.log(x["period"]/want["period"])) > 1e-3 and any(abs(x["period"]/want["period"]*q/p-1) < 3e-3 for p in range(1, 7) for q in range(1, 7)) and met(x, dict(want, period=None), span)]
        if on:
            n, x = max(on, key=lambda q: q[1]["sigma"])
            return dict(state="ANOTHER PERIOD", signal=n, end=x["end"], period=x["period"], sigma=round(x["sigma"], 2), agreed=None if a is None else same(a, x, span))
        once = [(n, x) for n, x in b.items() if x["end"] == "one dip" and (n == name or abs((x["epoch"]-want["epoch"]+want["period"]/2) % want["period"]-want["period"]/2) <= min(x["hours"], want["hours"] or x["hours"])/48+2*want["epoch_err"])]    # a wide dip lies on some time of any short period: one of 17.6 hours was taken for a signal of 15 hours' period (TIC 99569532.01)
        if once:
            n, x = max(once, key=lambda q: q[1]["sigma"])
            return dict(state="ONE DIP", signal=n, sigma=round(x["sigma"], 2), agreed=None if a is None else any(y["end"] == "settled" and met(y, want, span) for y in a.values()))
    return dict(state="NOT FOUND", agreed=None if a is None else any(y["end"] == "settled" and met(y, want, span) for y in a.values()))


def settle(record):
    record = Path(record)
    f = record/"explanation.json"
    need(f.is_file(), "no explanation.json: tools/explain comes first")
    e = json.loads(f.read_text())
    need("light_curves" in e, "explanation.json is from an older version: tools/explain has to ask the light again")
    got = {n: dict(x, error=x["chance_of_error"], chances=[x["chance"], *(o["chance"] for o in x["others"])], others=[dict(o, hours=x["hours"]) for o in x["others"]]) for n, x in e["signals"].items() if not x["end"].startswith(NOT_THERE)}
    second = None if e["second_program"] is None else {str(i): dict(x, end="settled") for i, x in enumerate(e["second_program"])}
    piece, span, out = max(min(c["days"] for c in e["light_curves"]), SECTOR), e["span_days"], {}    # nobody made a list from two days that are left of a sector
    rows = listed(record)
    for n, w in rows.items():
        if (e["signals"].get(n) or {}).get("end") == "not asked":
            out[n] = dict(state="NOT ASKED", agreed=None if second is None else any(y["end"] == "settled" and met(y, w, span) for y in second.values()))
            continue
        out[n] = judged(w, got, second, span, piece, n)
        if out[n]["state"] == "SETTLED" and w["was"]:    # bulk.complete has written the period of the light over the one of the list
            out[n].update(state="CORRECTED", listed_period=w["was"])
    for n, x in out.items():    # a corrected period that another entry of the list has is that one, and no new planet
        twin = next((m for m, w in rows.items() if m != n and x.get("orbits") and w["period"] and honest_same(x["period"], w["period"], x["hours"], span)), None)
        if twin:
            x.update(state="ANOTHER PERIOD", end="settled", same_as=twin)
    # Never count one settled signal under two listed numbers (e.g. "same as 01" or dual CORRECTED)
    active = [n for n, x in out.items() if x["state"] in ("SETTLED", "CORRECTED")]
    same_sig = lambda a, b: a.get("signal") == b.get("signal") or honest_same(a["period"], b["period"], a["hours"], span) and on_the_day(a["period"], a["epoch"], a["hours"], dict(period=b["period"], period_err=0., epoch=b["epoch"], epoch_err=0., hours=b["hours"]), span)
    same_as = lambda n: ((e["signals"].get(n) or {}).get("end") or "").startswith("same as ")
    rank = lambda n: (same_as(n), out[n]["state"] != "SETTLED", bool(out[n].get("orbits")), rows[n]["period"] is None, out[n].get("signal") != n, n)
    kept = []
    for n in sorted(active, key=rank):
        owner = next((m for m in kept if same_sig(out[n], out[m])), None)
        if owner:
            out[n].update(state="ANOTHER PERIOD", end="settled", same_as=owner)
        else:
            kept.append(n)
    told = {s.get("signal") for s in out.values()}
    r = dict(what_this_is="What the light says about the listed periods, from explanation.json, and the chance that a settled one is wrong.", light_curves=len(e["light_curves"]), span_days=round(span, 2), runs=(json.loads((record/"steps.json").read_text()) if (record/"steps.json").is_file() else {}).get("explain"),
             signals=out, also=[dict(signal=n, end=x["end"], period=x["period"], sigma=x["sigma"], error=x["error"]) for n, x in got.items() if x["end"] in ("settled", "open") and n not in told], fault=None)
    (record/"settle.json").write_text(json.dumps(r, indent=1)+"\n")
    return r


def main():
    ap = argparse.ArgumentParser(prog="tools/settle", description=__doc__.split("\n\n")[0])
    ap.add_argument("record", type=Path)
    a = ap.parse_args()
    try:
        got = settle(a.record)
    except ValueError as exc:
        print("HOLD", exc)
        return 2
    for n, x in got["signals"].items():
        print(f"{n}: {x['state']}"+(f", {x['period']:.6f} d" if x.get("period") else "")+(f", chance of a wrong period {x['error']:.2g}" if x.get("error") is not None else "")+f", the other program {'did not answer' if x['agreed'] is None else 'agrees' if x['agreed'] else 'does not agree'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
