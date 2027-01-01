"""Reconstruct the measurement for an added position, without changing the saved field."""
import math

import fpp
import measure
import verdict
import where
from listed_field import position


def tess_images(record, d, stars, target):
    lights, files, _ = measure.survey(record/"data")
    if not files:
        return [], ["no TESS pixel files"]
    planet, o = d["planet"], d["o"]
    saved = {r["name"]:r for r in planet["sectors"]}
    sectors = {s.no:s for s in d["used"] if s.telescope=="TESS"}
    times = {}
    for t in planet["transits"]:
        if t["state"]=="kept":
            times.setdefault(t["sector"],[]).append(t["expected_bjd"])
    if set(times)-{s.name for s in sectors.values()}:
        for s in measure.curves(lights,lambda _:None):
            if s.telescope=="TESS" and s.name in times:
                measure.unflattened([s],o["hours"])
                sectors.setdefault(s.no,s)
    images, notes, done = [], [], set()
    for path,_ in files:
        if "fast" in path.name:
            continue
        h = measure.fits.getheader(path,0)
        s = sectors.get(h.get("SECTOR"))
        if not s or s.name in done or s.name not in times:
            continue
        row = saved[s.name]
        measure.noise(s,o)
        if not hasattr(s,"free"):
            notes.append(f"{s.name} lacks control times")
            continue
        s.order, s.white = row["polynomial"], row["white_ppm"]*1e-6
        s.beta, s.beta_time = row["noise_factor"],row["noise_factor_of_times"]
        im = measure.careful((path,s,o,times[s.name],s.free))
        if isinstance(im,str):
            notes.append(im)
            continue
        images.append(measure.settled((im,stars,target)))
        done.add(s.name)
    return sorted(images,key=lambda im:im.sec.span[0]), notes


def replay(record, d, components):
    """Use the same field, saved transit times, DR25 row and measurement functions."""
    planet = d["planet"]
    stars = measure.stars_near(record,lambda _:None)
    who = next((r["who"] for r in planet.get("sources",[]) if r.get("target")),None)
    target = next((s for s in stars if s["who"]==who),None)
    fpp.need(target, "no saved target in pixel field")
    depth = fpp.value(planet,"depth_mean")*1e-6
    o = d["o"]
    kep = (measure.place_by_kepler(record,o,depth) or {}).get("both")
    why = next((c["why"] for c in planet["checks"] if c["what"]=="which star loses the light"),"")
    errors = tuple(planet["values"].get(k,{}).get("err_plus") for k in ("offset_ra","offset_dec"))
    field = list(stars)
    for c in components:
        x,y = position(c)
        dm = min(c["contrasts"])
        field.append(dict(target, who=c["id"], ra=target["ra"]+x/(3600*math.cos(math.radians(target["dec"]))),
                          dec=target["dec"]+y/3600, g=None if target["g"] is None else target["g"]+dm,
                          red=(target["red"] or target["g"])+dm))
    notes = []
    if "the Kepler project" in why:
        fpp.need(kep,"no two-axis Kepler measurement for this period")
        errors = kep["row"]["err"]
        got = where.by_kepler(kep["row"],field,target,kep["home"])
    elif "campaigns of K2" in why:
        import roll
        pix, tables = measure.k2_files(record/"data")
        files = {s.no:(pix[s.no],tables.get(s.no)) for s in d["used"] if s.no in pix}
        masks = [(r["period"],r["epoch"],r["hours"]/24) for r in planet.get("masked",[])]
        got = roll.source(files,field,target,o["period"],o["epoch"],o["hours"]/24,masks)
    else:
        images, notes = tess_images(record,d,field,target)
        fpp.need(images, ", ".join(notes) or "no usable difference images")
        err = planet["values"]["depth_mean"]["err_plus"]*1e-6
        got = where.source(images,field,target,depth,err,o["period"])
    return got, errors, notes


def apply(record, d, components):
    todo = []
    for c in components:
        if c["catalogued"]:
            continue
        c.update(pixel=1.,pixel_reason="unknown position angle")
        if c["pa_deg"] is not None:
            todo.append(c)
    if not todo:
        return
    planet = d["planet"]
    ev = verdict.pixel_evidence(planet=planet)
    try:
        fpp.need(ev["usable"],ev["why"])
        got, errors, notes = replay(record,d,todo)
        kep = "the Kepler project" in got.get("by","")
        check = verdict.pixel_evidence(sources=got["stars"],best=got["best_place"],need_best=True,
            full=got["full"],sectors=got["sectors"],no_star_there=got["no_star_there"] and got["word"]!="OTHER STAR",
            null_ln=-math.log(math.pi*where.FAR_KEPLER**2) if kep else None,
            min_gain=verdict.KEPLER_MIN_GAIN if kep else None)
        fpp.need(check["usable"],check["why"])
    except (ValueError, OSError, KeyError) as exc:
        for c in todo:
            c["pixel_reason"] = str(exc)
        return
    rows = got["stars"]
    stars = [d["stars"][0]] + [dict(ID=c["id"],gaia="") for c in todo]
    factors = fpp.by_pixels(dict(planet,sources=rows),stars,{})
    for c in todo:
        c.update(pixel_sectors=got["sectors"], pixel_notes=notes,
                 pixel_likelihoods={r["who"]:r["ln_like"] for r in rows if r["target"] or r["who"]==c["id"]})
        # A source inside the measured directional uncertainty is unresolved.
        if all(e is not None and math.isfinite(e) for e in errors):
            c["place_error"] = math.hypot(*(e*x for e,x in zip(errors,position(c))))/c["sep_arcsec"]
            if c["sep_arcsec"] <= c["place_error"]:
                c["pixel_reason"] = "within the measured position error"
                continue
        if c["id"] in factors:
            c.update(pixel=float(f'{factors[c["id"]]:.6g}'),pixel_reason=got.get("by","TESS difference images"))
        else:
            c["pixel_reason"] = "no usable likelihood for this position"
