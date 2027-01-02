"""Offline imaging catalogue adapter. Output is a separate tree of record inputs."""
import argparse
import csv
import hashlib
import json
import math
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def number(x):
    try:
        y = float(x)
        if math.isfinite(y):
            return y
    except (TypeError, ValueError):
        pass


def table(prior, name, source="papers_vizier"):
    """The mirror pins the downloaded part's hash. Do not hash a reformatted row."""
    db = prior / "lists" / source / "index.sqlite"
    conn = sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
    try:
        part = conn.execute("SELECT id,url,sha FROM part WHERE name=?", (name,)).fetchone()
        if not part:
            raise ValueError(f"missing table {name}")
        for place, head, text in conn.execute("SELECT place,head,text FROM row WHERE part=? ORDER BY id", (part[0],)):
            keys, vals = [next(csv.reader([s], delimiter=head[0])) for s in (head[1:], text)]
            yield dict(zip(keys, map(str.strip, vals), strict=True)), dict(
                source=source, address=part[1], row=place, sha256=part[2])
    finally:
        conn.close()


def observation(src, sep, pa, dm, band, es=None, ep=None, em=None, **extra):
    return dict(src, sep_arcsec=number(sep), pa_deg=number(pa), dmag=number(dm),
                band=band, sep_error_arcsec=number(es), pa_error_deg=number(ep),
                dmag_error=number(em), **extra)


def catalogues(prior):
    """Use detection tables only. Keep every band and null error separately."""
    by = defaultdict(list)
    kp = {}
    for t, src in table(prior, "J/AJ/153/71/table2.tsv"):
        kp[t["KOI"]] = (number(t["Kpmag"]), src)
    factors = {}
    for t, src in table(prior, "J/AJ/153/71/companions.tsv"):
        if number(t["Avg"]) and float(t["Avg"]) > 0:
            factors[t["KOI"],t["m_KOI"]] = (float(t["Avg"]),src)
    for t, src in table(prior, "J/AJ/153/71/table8.tsv"):
        # Tables 9 and 10 give factors relative to *undiluted catalogue*
        # estimates. Divide them to transfer only the host change to our fit.
        extra = {}
        a = factors.get((t["KOI"],""))
        b = factors.get((t["KOI"],t["m_KOI"]))
        if a and b and t["m_KOI"]:
            extra["factor"] = dict(relative_radius=b[0]/a[0], primary=a[1], secondary=b[1])
        for col, band in (("DLP600","LP600"), ("D692nm","692"), ("Dimag","i"),
                          ("DJmag","J"), ("DKmag","K"), ("DHmag","H"), ("D880nm","880"),
                          ("D562nm","562"), ("Dzmag","z"), ("DVmag","V"), ("DBmag","B"),
                          ("DUmag","U"), ("DF555W","F555W"), ("DF775W","F775W")):
            if number(t[col]) is not None:
                by["koi"+t["KOI"]].append(observation(src, t["Sep"], t["PA"], t[col], band,
                    t["e_Sep"], t["e_PA"], t["e_"+col], component=t["m_KOI"], kic=t["KIC1"], **extra))
    for journal, tables, band, dm in (
            ("ApJ/791/35", "23", "Filter", "magdiff"), ("AJ/152/18", "23", "Flt", "dmag"),
            ("AJ/153/66", "4567", "Filter", "Dmag"), ("AJ/155/161", "13", "Filt", "Dmag")):
        for index in tables:
            for t, src in table(prior, f"J/{journal}/table{index}.tsv"):
                koi = str(int(re.search(r"\d+", t["KOI"])[0]))
                by["koi"+koi].append(observation(src, t["Sep"], t["PA"], t[dm], t[band],
                    t["e_Sep"], t["e_PA"], t["e_"+dm]))
    for t, src in table(prior, "J/AJ/152/8/companions.tsv"):
        # NIRC2 Kp means K prime. Astrometry here is in mas.
        by["koi"+t["KOI"]].append(observation(src, float(t["Sep"])/1000, t["PA"], t["dmag"],
            "K'" if t["Flt"] == "Kp" else t["Flt"], float(t["e_Sep"])/1000 if t["e_Sep"] else None,
            t["e_PA"], t["e_dmag"]))
    for t, src in table(prior, "J/AJ/156/277/table4.tsv"):
        by["epic"+t["EPIC"]].append(observation(src, t["rho"], None, t["DKpmag"], "Kepler"))
    for name, dm in (("159/19/table1","Cont"), ("162/192/table6","Con")):
        for t, src in table(prior, "J/AJ/"+name+".tsv"):
            by["toi"+t["TOI"]].append(observation(src, t["Sep"], t["PA"], t[dm], "I"))
    for t, src in table(prior, "findings/code/roman-wfi-kepler-exoplanet-neighbors/verified_neighbors_final_vetted.csv", "skydex_files"):
        if t["verified"] != "True":
            continue
        for k in set(re.findall(r"K(\d+)\.", t["kepoi_names"])):
            by["koi"+str(int(k))].append(observation(src, t["sep_arcsec"], t["pa_deg"], t["dmag_f146"],
                "F146", t["sep_std_arcsec"], None, t["dmag_std"], scatter_arcsec=number(t["pos_scatter_arcsec"]),
                lit_sep=number(t["lit_sep"]), lit_pa=number(t["lit_pa"]), gaia=t["gaia_comp_id"], kic=t["kepid"]))
    for t, src in table(prior, "25446210/toi_hybrid_v5_gaia_dr4_catalog_v4_mrt.csv", "zenodo_files"):
        if t["GaiaDR4_TopNb_ID"].isdigit() and number(t["TopNb_Sep_arcsec"]):
            by["tic"+t["TIC"]].append(observation(src, t["TopNb_Sep_arcsec"], None, t["TopNb_dT_mag"],
                "T", gaia=t["GaiaDR4_TopNb_ID"], signal="toi"+format(float(t["TOI"]), ".2f")))
    for name, sep, band, col in (
            ("ApJ/783/4/table4", "Sep", "Kepler", "DKpmag"),
            ("MNRAS/457/2877/table2", "theta", "K'", "DK'"),
            ("AJ/156/259/table2", "Sep", "Robo-AO", "Dgmag"),
            ("AJ/156/259/table3", "Sep", "G", "Dgmag")):
        for t, src in table(prior, "J/"+name+".tsv"):
            by["koi"+t["KOI"]].append(observation(src,t[sep],t["PA"],t[col],band,
                dr2=t.get("SecDR2"),kic=t.get("KIC")))
    for t,src in table(prior, "J/AJ/153/25/table4.tsv"):
        for band in ("J","H","K"):
            col = "D"+band+"mag"
            if number(t[col]) is not None:
                by["koi"+t["KOI"]].append(observation(src,t["Sep"],t["PA"],t[col],band,
                    t["e_Sep"],t["e_PA"],t["e_"+col]))
    for t,src in table(prior, "J/AJ/168/129/sample.tsv"):
        for col in ("i","LP600","Gaia","562nm","692nm","880nm","J","K"):
            if number(t["dm"+col]) is not None:
                by["koi"+str(int(t["KOI"]))].append(observation(src,t["Sep"],None,
                    t["dm"+col],{"Gaia":"G","692nm":"692"}.get(col,col),em=t["e_dm"+col],
                    stellar_ratio=number(t["Rstar2/Rstar1"])))
    for t,src in table(prior, "J/AJ/168/129/table3.tsv"):
        by["koi"+str(int(t["KOI"]))].append(observation(src,float(t["rho"])/1000,t["PA"],
            t["dmag"],"K'" if t["Filt"]=="Kp" else t["Filt"],
            number(t["e_rho"])/1000 if number(t["e_rho"]) is not None else None,t["e_PA"],t["e_dmag"]))
    for t,src in table(prior,"25733864/candidates.csv","zenodo_files"):
        note = t["main_open_question"]
        if re.search(r"background star within [0-9.]+ arcsec",note,re.I):
            by["tic"+t["tic"]].append(observation(src,None,None,None,None,note=note))
    for t,src in table(prior,"J/AJ/156/83/table2.tsv"):
        for band in "grizJHK":
            col = "D"+band+"mag"
            if number(t[col]) is not None:
                by["koi"+t["KOI"]].append(observation(src,t["Sep"],None,t[col],band,em=t["e_"+col]))
    for t,src in table(prior,"J/AJ/155/161/table8.tsv"):
        star = "koi"+t["KOI"].split(".")[0]
        a,b = number(t["R*(p)"]),number(t["R*(s)"])
        by[star].append(observation(src,t["Sep"],None,t["Dmag"],"Robo-AO",
            stellar_ratio=b/a if a and b else None))
    for survey in ("341/996","342/840","344/55","346/70005"):
        base = "J/AN/"+survey
        phot = {t["Name"]:(number(t["Gmag"]),src) for t,src in table(prior,base+"/table1.tsv")}
        for t,src in table(prior,base+"/table2.tsv"):
            name = t["Name"]
            m = re.fullmatch(r"C?TOI([0-9]+)[B-Z]",name)
            if not m or name not in phot or name[:-1]+"A" not in phot:
                continue
            a,b = phot[name[:-1]+"A"],phot[name]
            if None not in (a[0],b[0]):
                by[("tic" if name.startswith("CTOI") else "toi")+m[1]].append(observation(src,t["rho"],t["PA"],b[0]-a[0],"G",
                    t["e_rho"],t["e_PA"], photometry_rows=[a[1],b[1]]))
    for tab in ("table3","table4"):
        for t,src in table(prior,"J/AJ/162/192/"+tab+".tsv"):
            band = "T" if tab=="table3" else "G"
            by["toi"+t["TOI"]].append(observation(src,t[band+"-Sep"],t[band+"-PA"],t[band+"-Con"],band,
                tic_id=t.get("STIC"),dr2=t.get("SGaia")))
    for t,src in table(prior,"J/AJ/169/76/table3.tsv"):
        if t["Sep"] and t["dMag"]:
            by["toi"+t["TOI"]].append(observation(src,t["Sep"],t["PosAng"],t["dMag"],"G"))
    return by, kp


def castro(tex, by):
    """Castro González et al. arXiv:2007.12744. Local TeX, no execution.
    Keep the absolute magnitude separate from a measured contrast.
    """
    lines = tex.read_text().splitlines()
    digest = sha(tex)
    for i,line in enumerate(lines):
        match = re.match(r"\\subsection\{EPIC (\d+)\}",line)
        if not match:
            continue
        position = None
        for j in range(i+1,len(lines)):
            if lines[j].startswith("\\subsection"):
                break
            m = re.search(r"angular distance of ([.\d]+)\\arcsec \(PA = ([.\d]+)",lines[j])
            if m:
                position = j,m
            mg = re.search(r"M_\{G\} \\sim\$ ([\d.]+)\.",lines[j])
            rad = re.search(r"R \\sim ([.\d]+)",lines[j])
            if position and mg and rad:
                start,pos = position
                src = dict(source="arXiv",address="https://arxiv.org/abs/2007.12744",
                           sha256=digest,row=f"{tex.name}:{start+1}-{j+1}")
                by["epic"+match[1]].append(observation(src,pos[1],pos[2],None,"G",
                    absolute_G=float(mg[1]),radius_solar=float(rad[1])))
                break


def exofop(path, tic, raw=False):
    j = json.loads(path.read_text())
    info = dict(source="ExoFOP", address="https://exofop.ipac.caltech.edu/tess/target.php?id="+tic,
                sha256=sha(path), file=path.name)
    if raw:
        records = [(str(i), t) for i,t in enumerate(j["stellar_companions"])]
    else:
        j = j.get("bundle") or j
        if str(j.get("star", {}).get("tic")) != tic:
            return
        records = []
        for h in j.get("hits", []):
            for a in h.get("addresses", []):
                if a["source"] == "exofop" and a["id"].startswith("stellar_companions "):
                    head, *rows = h["excerpt"].splitlines()[1:]
                    for row in rows:
                        records.append((a["id"], dict(zip(head.split(" | "), row.split(" | ")))))
    for row, t in records:
        yield observation(dict(info,row=row), t.get("sep"), t.get("pa"), t.get("dmag"), t.get("filt"),
                          t.get("sep_e"), t.get("pa_e"), t.get("dmag_e"), date=t.get("odate") or None)


def delta(a, b):
    return abs((a-b+180) % 360 - 180)


def same(a, b):
    if a.get("gaia") and b.get("gaia"):
        return a["gaia"] == b["gaia"]
    for c, other in ((a,b), (b,a)):
        if c.get("lit_sep") == other["sep_arcsec"] and c.get("lit_pa") in (None, other["pa_deg"]):
            return True
    # Only compare like filters. Different passbands may have very
    # different contrasts even for repeated images of the same star.
    like = a["band"] == b["band"] and None not in (a["dmag"], b["dmag"])
    if like and None not in (a["dmag_error"], b["dmag_error"]):
        if abs(a["dmag"]-b["dmag"]) > a["dmag_error"]+b["dmag_error"]:
            return False
    # Where positional errors were not reported, allow the existing TIC/Gaia
    # place-and-brightness association as a hypothesis, never as an exclusion.
    if (a["pa_deg"] is not None and b["pa_deg"] is not None
            and a["dmag"] is not None and b["dmag"] is not None
            and any(x[k] is None for x in (a,b) for k in ("sep_error_arcsec","pa_error_deg"))):
        import fpp
        theta = math.radians(delta(a["pa_deg"],b["pa_deg"]))
        dist = math.hypot(a["sep_arcsec"]-b["sep_arcsec"]*math.cos(theta),b["sep_arcsec"]*math.sin(theta))
        if (dist < fpp.SAME_PLACE and (not like or abs(a["dmag"]-b["dmag"]) < fpp.LIKE)
                and (a["source"] != b["source"] or a["band"] != b["band"] or a.get("sha256") != b.get("sha256"))):
            return True
    for key, err, difference in (("sep_arcsec","sep_error_arcsec",lambda x,y:abs(x-y)), ("pa_deg","pa_error_deg",delta)):
        if None in (a[key], b[key]):
            continue
        if difference(a[key],b[key]) > (a[err] or 0)+(b[err] or 0)+math.ulp(360.):
            return False
    return True


def group(observations):
    """Match detections by explicit associations or overlapping error intervals."""
    groups = []
    for obs in observations:
        matches = [g for g in groups if any(same(obs,x) for x in g)
                   and not any(obs.get("gaia") and x.get("gaia") and obs["gaia"] != x["gaia"] for x in g)]
        if len(matches)>1:
            exact = [g for g in matches if any((x["sep_arcsec"],x["pa_deg"]) == (obs["sep_arcsec"],obs["pa_deg"]) for x in g)]
            if len(exact)==1:
                matches = exact
        if len(matches) == 1:
            matches[0].append(obs)
        else:
            groups.append([obs])
    return groups


def inputs(star, tic, by, kp, bundles, raw, record, kic=None):
    obs = [dict(x) for key in dict.fromkeys([star, "tic"+tic]) for x in by.get(key, ())
           if not kic or not x.get("kic") or x["kic"] in (list(map(str,kic)) if isinstance(kic,list) else [str(kic)])]
    # An upload alone is not a published measurement. The old CLI options
    # remain accepted so callers can rebuild from the same table mirror.
    usable = [x for x in obs if (x["sep_arcsec"] or 0)>0 and (x["dmag"] is not None or x.get("absolute_G") is not None) and x["band"]]
    groups = group(usable)
    missing = []
    for x in obs:
        if x in usable:
            continue
        matches = [g for g in groups if x["sep_arcsec"] and any(same(x,y) for y in g)]
        if len(matches)==1:
            matches[0][0].setdefault("other_reports",[]).append(x)
        else:
            missing.append(x)
    return dict(version=1, star=star, tic=tic, kp=kp.get(star[3:]) if star.startswith("koi") else None,
                companions=groups, incomplete=missing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("state","prior","bundles","out","storage","board","raw"):
        parser.add_argument("--"+name, type=Path, required=name!="raw")
    parser.add_argument("--castro-tex",type=Path,help="local original arXiv:2007.12744 TeX")
    a = parser.parse_args()
    by, kp = catalogues(a.prior)
    if a.castro_tex:
        castro(a.castro_tex,by)
    seen = set()
    a.out.mkdir(parents=True,exist_ok=True)
    with a.state.open() as f, (a.out/"coverage.csv").open("w") as out:
        w = csv.writer(out)
        w.writerow(["star","tic","groups","incomplete","record","bundle"])
        for r in csv.DictReader(f):
            star = r["signal"].split(".")[0]
            if not re.fullmatch(r"[a-z]+[0-9]+", star):
                raise ValueError(star)
            if star in seen:
                continue
            seen.add(star)
            rec = next((d/r["where"] for d in (a.storage,a.board,a.board.resolve().parent) if (d/r["where"]).is_dir()), Path("/nonexistent"))
            ident = rec/"identity.json"
            kic = json.loads(ident.read_text()).get("kic") if ident.exists() else None
            data = inputs(star,r["tic"],by,kp,a.bundles,a.raw,rec,kic)
            w.writerow([star,r["tic"],len(data["companions"]),len(data["incomplete"]),ident.exists(),(a.bundles/(star+".json")).exists()])
            dest = a.out/star/"companions.json"
            if data["companions"] or data["incomplete"]:
                dest.parent.mkdir(exist_ok=True)
                dest.write_text(json.dumps(data,indent=1,allow_nan=False)+"\n")
            elif dest.exists():
                raise ValueError(f"no observations for existing {dest}, check source coverage")


if __name__ == "__main__":
    main()
