"""Collects everything the later steps need for one star, for every star the same: names, catalogues, signals, light curves and pixel files.

Earlier an agent wrote this anew for each star, and each time something else was missing: a sector, a table of Gaia, the time of a question.
Here every part ends as OK or as NOT DONE with the reason. A failed question is never "nothing found". The others go on, and a second call
only repeats what is not done. What an archive sent is kept as it came, with address, time, size and checksum.

  star.txt                       the name that was asked for
  identity.json                  names, place, motion, and who says so                    (prior.py finds them)
  catalogues.json                the rows of the star in Gaia DR4 and DR3, TIC, 2MASS, WISE, dust, catalogues of spectra
  gaia_dr4_neighbours.csv ...    all stars within 150 arcseconds, nearest first: Gaia DR4, Gaia DR3, TIC
  exofop_NNNNNNNNNN.json         the page of ExoFOP, word for word
  signals.json                   each candidate with period, epoch, duration, depth, and every list that names it
  data/, data.json               light curves and pixel files, and where each came from
  answers/                       every other answer, as it came

What comes from the web is data. It is never run and never obeyed. Runs on the host, where the network is.
"""
import argparse
import array
from contextlib import closing
import csv
import datetime
import gzip
import hashlib
import io
import json
import math
import mmap
import os
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
import threading
import time
import urllib.parse
import zlib
from concurrent.futures import ThreadPoolExecutor, wait

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import archives
import prior
import raw
from listing_dates import row_day
import together
import verdict

WIDE = 150.     # arcseconds around the star
BRIGHT = 600., 10.    # so far out, a star brighter than this can still throw light into the aperture
GAIA = "https://gea.esac.esa.int/tap-server/tap/"
MAST = "https://mast.stsci.edu/api/v0/invoke?request={q}"
DOWNLOAD = archives.DOWNLOAD
SECTORS = "https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={dec}"
DUST = "https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust?locstr={ra}+{dec}+equ+j2000"
BAYESTAR = "https://argonaut.skymaps.info/api/v2/bayestar2019/query"
SIDE = 14       # files at once. One stream from another continent gives a quarter of a megabyte in a second, whatever the line could take
PART_OF = dict(identity="identity", gaia_dr4="catalogues", gaia_dr3="catalogues", tic="catalogues", bright="catalogues", infrared="catalogues", dust="catalogues", dust_3d="catalogues", spectra="catalogues", exofop="signals", archive="signals", data="data")
LATER = "pixels come later: only the light curves were asked for (--light)"    # a run over many stars looks at the light first, because pixels are nine tenths of the files
NO_K2_DIP = "no transit of a listed signal falls into this campaign"
NO_K2_SIG = "no listed K2 signal yet"
OPTIONAL = verdict.SPARE    # its failure does not make the record incomplete. It is asked again in each call, but not twice within the hour

DR4_TABLES = ("all_source_astrometry all_source_flags all_source_rvs ap_xp ap_rvs vari_rotation_modulation vari_eclipsing_binary vari_rad_vel_statistics vari_planetary_transit vari_compact_companion "
              "nss_two_body_orbit nss_acceleration_astro nss_non_linear_spectro nss_vim_fl nss_multiplicity nss_resolved_pair nss_masses gaia_exoplanet_candidates").split()
DR3_TABLES = "astrophysical_parameters nss_two_body_orbit nss_acceleration_astro nss_non_linear_spectro nss_vim_fl vari_rotation_modulation vari_eclipsing_binary".split()
NEAR = ("source_id ref_epoch ra ra_error dec dec_error parallax parallax_error pmra pmra_error pmdec pmdec_error ruwe astrometric_excess_noise ipd_frac_multi_peak ipd_gof_harmonic_amplitude "
        "phot_g_mean_mag phot_bp_mean_mag phot_rp_mean_mag bp_rp radial_velocity radial_velocity_error rv_nb_transits phot_variable_flag").split()
NEAR_DR4 = "tentative_parallax_bias blended teff logg mh ag".split()
SPECTRA = {"III/286/catalog": "APOGEE DR17", "J/other/PASA/42.51/allstar": "GALAH DR4", "V/156/dr7slrs": "LAMOST DR7", "J/AJ/156/264/table2": "CKS VII"}
VALUES = dict(teff=["Teff"], logg=["logg", "log(g)"], feh=["[Fe/H]", "[M/H]"], vsini=["vsini", "Vsini"])


class Failed(Exception):
    """This part cannot be done now. The text is the reason."""


# ---- the net: prior.py asks, this only keeps the answers under names that do not depend on the order in which they come
class Net(prior.Net):
    def __init__(self, folder, send=None, sleep=time.sleep, memory=None):
        super().__init__(None, send, sleep)
        self.home, self.memory, self.asked = Path(folder), {} if memory is None else memory, []

    @staticmethod
    def key(ask):
        return f"{ask['url']} {ask.get('data')}"

    def bring(self, ask, tag=""):
        key = self.key(ask)
        if key in self.memory:    # the page of ExoFOP serves two parts
            done, body = self.memory[key]
        else:
            done, body = self.ask_now(ask, tag)
            if body is not None:
                self.memory[key] = done, body
        with self.lock:
            self.asked.append({k: v for k, v in dict(done, sent=ask.get("data")).items() if v not in (None, [], "") and k != "form"})
        return done, body

    def shared(self, release, what, star):
        """The star's own rows from a question that was put for many stars at once (together.py), kept in the record as if they had come alone, or None."""
        got = together.held(self.home.parent/together.SHELF, release, what, star)
        if got is None:
            # A split CSV is evidence only for the existing together.held contract.
            got = archives.gaia_read(["together", release, what, str(star)])
        if got is None:
            return None
        done, body = got
        done = self.saved(dict(done, bytes=len(body), sha256=hashlib.sha256(body).hexdigest()), body, f"gaia_{release}_{what}")
        with self.lock:
            self.asked.append(done)
        return table(body, "source_id")

    def saved(self, done, body, tag):
        page = re.search(r"exofop\.ipac\.caltech\.edu/tess/target\.php\?id=(\d+)&json$", done["url"])
        if done.get("error"):    # a refusal is written down, and not kept as if it were an answer
            return done
        if tag.startswith("="):
            name = tag[1:]
        elif page:
            name = f"exofop_{int(page[1]):010d}.json"
        else:
            name = f"answers/{re.sub(r'[^A-Za-z0-9]+', '_', tag)[:40]}_{hashlib.sha256(done['url'].encode()).hexdigest()[:8]}"+("" if len(body) < 1_000_000 else ".gz")
        write(self.home/name, gzip.compress(body, mtime=0) if name.endswith(".gz") else body)
        done["file"] = name
        return done

    def get(self, ask, tag):
        """The answer, or Failed with the reason."""
        done, body = self.bring(ask, tag)
        if body is None:
            raise Failed(f"{urllib.parse.urlsplit(ask['url']).hostname}: {done['error']}"+(f", {done['said']}" if done.get("said") else ""))
        return body


def write(path, body):
    """Whole or not at all."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.new")
    part.write_bytes(body if isinstance(body, bytes) else body.encode())
    part.replace(path)


def number(v):
    return None if str(v).strip().lower() in ("", "null", "nan") else prior.number(v)


# ---- catalogues
def gaia(net, sql, tag, columns=("source_id",)):
    """Rows of a question to the archive of Gaia, as text. The quick way gives 2000 rows at most and stops after a minute, so what is longer is asked again as a job."""
    ask = dict(prior.question(GAIA+"sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY={q}", q=sql), timeout=300, tries=2)
    job = dict(prior.question(GAIA+"async", how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}", q=sql), timeout=900, tries=2)
    # Prefer the saved job over a network retry of a failed sync request.
    if archives.gaia_answer(ask) is None and archives.gaia_answer(job) is not None:
        return table(net.get(job, tag), *columns)
    try:
        rows = table(net.get(ask, tag), *columns)
    except Failed as exc:
        if not re.search("HTTP (?:400|408|50[0-4])|timeout", str(exc)):    # it says 400 also when it is busy
            raise
        rows = None
    if rows is None or len(rows) >= 2000:
        rows = table(net.get(job, tag), *columns)
    return rows


def table(body, *columns):
    """A CSV answer. One without its head is a message of the server and no empty table."""
    text = body.decode(errors="replace")
    rows = list(csv.DictReader(io.StringIO(text)))
    head = next(csv.reader(io.StringIO(text)), [])
    if any(c not in head for c in columns):
        raise Failed(f"the answer is no table: {' '.join(text.split())[:160]}")
    return rows


def one_or_all(rows):
    return rows[0] if len(rows) == 1 else rows


YEAR = dict(dr4=2017.5, dr3=2016.)    # the day for which each release gives the places


def place_for(who, release):
    return prior.moved(who, YEAR[release])


def around_key(release, star, ra, dec, columns):
    """The existing together.around split, including the exact centre and projection."""
    return ["around", release, str(star), ra, dec, WIDE, list(columns)]


def gaia_part(net, who, release, old=None):
    """The star in one release of Gaia: its row, every table that says more about it, and all stars around it. What an earlier call got is not asked again."""
    dr4 = release == "dr4"
    star, notes = who.get(f"gaia_{release}_source_id"), []
    if not star:
        raise Failed(f"identity.json has no number of the star in Gaia {release.upper()}. Repeat the part identity first")
    old = old if old and old["star"]["source_id"] == star else {}
    base, tables = f"gaia{release}", DR4_TABLES if dr4 else DR3_TABLES
    columns, year = NEAR+(NEAR_DR4 if dr4 else ["non_single_star"]), YEAR[release]
    ra, dec = place_for(who, release)
    around = f"FROM {base}.gaia_source WHERE 1=CONTAINS(POINT(ra, dec), CIRCLE({ra:.7f}, {dec:.7f}, {WIDE/3600:.7f}))"

    def ask(t):
        if t in old:
            return old[t] if isinstance(old[t], list) else [old[t]]
        if t in old.get("tables_without_the_star", []):
            return []
        try:
            return whole(t)
        except Failed as exc:
            return exc

    def whole(t):
        rows = net.shared(release, t, star)
        return gaia(net, f"SELECT * FROM {base}.{t} WHERE source_id={star}", f"gaia_{release}_{t}") if rows is None else rows

    def stars():
        """The stars around it, and the count of the archive as the proof that none is missing."""
        if old.get("neighbours"):
            return old["neighbours"]
        got = together.kept(net.home.parent/together.SHELF, f"around_{release}_{star}")
        if got is None:
            got = archives.gaia_read(around_key(release, star, ra, dec, columns))
        if got:
            net.asked.append(net.saved(*got, f"=gaia_{release}_neighbours.csv"))
            return dict(file=f"gaia_{release}_neighbours.csv", stars=len(table(got[1], "source_id", "arcsec")), within_arcsec=WIDE, epoch=year)
        near = gaia(net, f"SELECT {', '.join(columns)}, 3600*DISTANCE(POINT(ra, dec), POINT({ra:.7f}, {dec:.7f})) AS arcsec {around} ORDER BY arcsec", f"=gaia_{release}_neighbours.csv", ("source_id", "arcsec"))
        n = int(gaia(net, f"SELECT COUNT(*) AS n {around}", f"gaia_{release}_count", ("n",))[0]["n"])
        if len(near) != n:
            raise Failed(f"the list of stars around it has {len(near)} rows, and the archive counts {n}")
        if star not in {r["source_id"] for r in near[:200]}:
            raise Failed("the star is not in the list of stars around its own place")
        return dict(file=f"gaia_{release}_neighbours.csv", stars=n, within_arcsec=WIDE, epoch=year)
    with ThreadPoolExecutor(5) as pool:
        around_it, row = pool.submit(stars), old.get("star") or pool.submit(whole, "gaia_source")
        found = dict(zip(tables, pool.map(ask, tables)))
    if not isinstance(row, dict):
        row = row.result()
        if len(row) != 1:
            raise Failed(f"Gaia {release.upper()} has {len(row)} rows with the number {star}")
        row = row[0]
    out = dict(star=row)
    for t, rows in found.items():
        if isinstance(rows, Failed):
            notes.append(check(f"Gaia {release.upper()}, table {t}", "NOT DONE", str(rows), again=True))
        elif rows:
            out[t] = one_or_all(rows)
    out["tables_without_the_star"] = sorted(t for t, rows in found.items() if rows == [])
    try:
        out["neighbours"] = around_it.result()
    except Failed as exc:
        (net.home/f"gaia_{release}_neighbours.csv").unlink(missing_ok=True)
        notes.append(check(f"Gaia {release.upper()}, stars within {WIDE:g} arcsec", "NOT DONE", str(exc), again=True))
    notes.insert(0, check(f"Gaia {release.upper()}", "OK", f"the row of the star, {sum(1 for r in found.values() if not isinstance(r, Failed))} of {len(found)} further tables ({', '.join(t for t, r in found.items() if r and not isinstance(r, Failed)) or 'none'} know the star)"+(f", {out['neighbours']['stars']} stars within {WIDE:g} arcsec" if "neighbours" in out else "")))
    return {f"gaia_{release}": out}, notes


def mast(net, service, tag, tries=3, patience=300, strict=False, **params):
    """All rows of a question to MAST."""
    ask = dict(prior.question(MAST, q=json.dumps(dict(service=service, format="json", pagesize=20000, page=1, params=params))), timeout=patience, tries=tries)
    answer = prior.js(net.get(ask, tag))
    return observation_rows(answer, 20000) if strict else answer["data"]


def tic_part(net, who):
    ra, dec = prior.moved(who, 2000)
    rows = mast(net, "Mast.Catalogs.Tic.Cone", "tic_cone", ra=round(ra, 7), dec=round(dec, 7), radius=WIDE/3600)
    star = [r for r in rows if str(r.get("ID")) == who["tic"]]
    if len(star) != 1:
        raise Failed(f"TIC {who['tic']} is there {len(star)} times within {WIDE:g} arcsec of its place")
    rows.sort(key=lambda r: prior.between(ra, dec, r["ra"], r["dec"]))
    f = io.StringIO()
    out = csv.writer(f, lineterminator="\n")
    out.writerow(rows[0])
    out.writerows(["" if v is None else v for v in r.values()] for r in rows)
    write(net.home/"tic_neighbours.csv", f.getvalue())
    double = sum(str(r.get("disposition") or "") in ("DUPLICATE", "ARTIFACT", "SPLIT") for r in rows)
    return dict(tic=dict(star={k: v for k, v in star[0].items() if v is not None}, neighbours=dict(file="tic_neighbours.csv", stars=len(rows), called_double_or_false=double, within_arcsec=WIDE, epoch=2000))), [check("TESS Input Catalog", "OK", f"the row of the star, {len(rows)} entries within {WIDE:g} arcsec, {double} of them marked as double or false")]


FAR = "source_id ra dec pmra pmdec phot_g_mean_mag phot_bp_mean_mag phot_rp_mean_mag".split()


def bright_part(net, who):
    """The bright stars beyond the lists of the neighbours. Their wings reach over many pixels: TOI-2089 has one 137 arcsec away whose light enters the aperture."""
    wide, faint = BRIGHT
    try:    # the archive of Gaia itself, then VizieR: a mirror can be down for days (31 December 2026)
        x, y = place_for(who, "dr3")
        found = together.bright(net, x, y, wide, faint, FAR)
        if found is None:
            found = gaia(net, f"SELECT {', '.join(FAR)} FROM gaiadr3.gaia_source WHERE phot_g_mean_mag<{faint:g} AND 1=CONTAINS(POINT(ra, dec), CIRCLE({x:.7f}, {y:.7f}, {wide/3600:.7f}))", "bright", FAR)
    except Failed:
        c = "{:.6f}{:+.6f}".format(*prior.moved(who, 2000))
        text = net.get(dict(prior.question(prior.VIZIER+"-source=I/355/gaiadr3&-c={c}&-c.rs={r}&Gmag=<{m}&-out.max=500&-out=Source,RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag,BPmag,RPmag", c=c, r=f"{wide:g}", m=f"{faint:g}"), timeout=100, tables=["I/355/gaiadr3"]), "bright").decode(errors="replace")
        found = [dict(zip(FAR, map(d.get, "Source RA_ICRS DE_ICRS pmRA pmDE Gmag BPmag RPmag".split()))) for _, d in prior.vizier_rows(text)]
    rows = []
    for d in found:
        x, y = number(d["ra"]), number(d["dec"])
        if x is not None and y is not None and (far := prior.apart(who, x, y)) > WIDE:
            rows.append(dict(d, ra=x, dec=y, arcsec=round(far, 2)))
    f = io.StringIO()
    w = csv.DictWriter(f, [*FAR, "arcsec"], lineterminator="\n")
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: r["arcsec"]))
    write(net.home/"bright_far.csv", f.getvalue())
    return dict(bright=dict(file="bright_far.csv", stars=len(rows), from_arcsec=WIDE, to_arcsec=wide, brighter_than_g=faint)), [check("bright stars farther out", "OK", f"{len(rows)} brighter than magnitude {faint:g} between {WIDE:g} and {wide:g} arcsec")]


def vizier(net, who, sources, tag, wide=4.):
    """Rows of catalogues at VizieR at the place of the star, with the distance of each."""
    c = "{:.6f}{:+.6f}".format(*prior.moved(who, 2000))
    r = round(wide+min(20, math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*.026), 1)
    text = together.vizier(net, dict(prior.question(prior.VIZIER+"-source={s}&-c={c}&-c.rs={r}&-out.max=50&-out.all&-out.add=_RAJ,_DEJ", s=sources, c=c, r=r), timeout=100, tables=sources.split(",")), tag, prior).decode(errors="replace")
    out = []
    for name, d in prior.vizier_rows(text):
        x, y = prior.angle(d.get("_RAJ2000"), True), prior.angle(d.get("_DEJ2000"))
        if x is not None and y is not None:
            out.append((name, prior.apart(who, x, y), d))
    return sorted(out, key=lambda q: q[1])


IRSA = "https://irsa.ipac.caltech.edu/TAP/sync?FORMAT=CSV&QUERY={q}"
# The names of VizieR for the columns of the two archives themselves. On 20 stars every brightness and error was the same but one last digit (card 331).
TWOMASS = dict(pair.split("=") for pair in """2MASS=designation RAJ2000=ra DEJ2000=dec errMaj=err_maj errMin=err_min errPA=err_ang Jmag=j_m Jcmsig=j_cmsig e_Jmag=j_msigcom Jsnr=j_snr
    Hmag=h_m Hcmsig=h_cmsig e_Hmag=h_msigcom Hsnr=h_snr Kmag=k_m Kcmsig=k_cmsig e_Kmag=k_msigcom Ksnr=k_snr Qflg=ph_qual Rflg=rd_flg Bflg=bl_flg Cflg=cc_flg Ndet=ndet prox=prox pxPA=pxpa
    pxCntr=pxcntr Xflg=gal_contam Aflg=mp_flg Cntr=cntr Date=xdate""".split())
ALLWISE = dict(pair.split("=") for pair in """AllWISE=designation RAJ2000=ra DEJ2000=dec W1mag=w1mpro e_W1mag=w1sigmpro W2mag=w2mpro e_W2mag=w2sigmpro W3mag=w3mpro
    e_W3mag=w3sigmpro W4mag=w4mpro e_W4mag=w4sigmpro Jmag=j_m_2mass e_Jmag=j_msig_2mass Hmag=h_m_2mass e_Hmag=h_msig_2mass Kmag=k_m_2mass e_Kmag=k_msig_2mass ID=cntr snr1=w1snr snr2=w2snr
    snr3=w3snr snr4=w4snr nb=nb na=na sat1=w1sat sat2=w2sat sat3=w3sat sat4=w4sat ccf=cc_flags ex=ext_flg var=var_flg qph=ph_qual pmRA=pmra e_pmRA=sigpmra pmDE=pmdec e_pmDE=sigpmdec
    2Mkey=tmass_key d2M=r_2mass""".split())


def irsa(net, who, wide=4.):
    """2MASS and AllWISE at their own archive, in the form that vizier() gives."""
    x, y = prior.moved(who, 2000)
    r = round(wide+min(20, math.hypot(who.get("pmra") or 0, who.get("pmdec") or 0)*.026), 1)
    out = []
    for name, table_, names in (("II/246/out", "fp_psc", TWOMASS), ("II/328/allwise", "allwise_p3as_psd", ALLWISE)):
        ask = f"SELECT {', '.join(dict.fromkeys(names.values()))} FROM {table_} WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {x:.6f}, {y:.6f}, {r/3600:.7f}))=1"
        for d in table(net.get(dict(prior.question(IRSA, q=ask), timeout=100), "irsa_"+table_), "ra", "dec", "designation"):
            out.append((name, prior.apart(who, float(d["ra"]), float(d["dec"])), {k: d[c] for k, c in names.items()}))
    return sorted(out, key=lambda q: q[1])


def infrared_part(net, who):
    out = {}
    try:
        rows = vizier(net, who, "II/246/out,II/328/allwise", "infrared")
    except Failed:    # VizieR can be down for days (31 December 2026); IRSA is where both lists come from
        rows = irsa(net, who)
    for name, key in (("II/246/out", "twomass"), ("II/328/allwise", "wise")):
        near = [(far, d) for n, far, d in rows if n == name and far < prior.AGREE]
        out[key] = dict(star=dict(near[0][1]), arcsec=round(near[0][0], 2), others_within_3_arcsec=len(near)-1) if near else dict(star=None)
    names = [n.split(" J")[1] for n in who["names"] if n.startswith("2MASS J")]
    mine = out["twomass"]["star"] and out["twomass"]["star"].get("2MASS")
    if names and mine and mine not in names:
        raise Failed(f"the nearest star of 2MASS is {mine}, and the names say {names[0]}")
    return out, [check("2MASS and WISE", "OK", ", ".join(f"{a}: {'found' if out[k]['star'] else 'no entry within 3 arcsec'}" for a, k in (("2MASS", "twomass"), ("AllWISE", "wise"))))]


def dust_part(net, who):
    """All the dust in this direction, after Schlafly & Finkbeiner (2011) and Schlegel et al. (1998)."""
    ra, dec = prior.moved(who, 2000)
    text = net.get(prior.question(DUST, ra=f"{ra:.4f}", dec=f"{dec:.4f}"), "irsa_dust").decode(errors="replace")
    get = lambda tag: number((re.search(rf"<{tag}>\s*([0-9.]+)", text) or [0, ""])[1])
    new, old = get("refPixelValueSandF"), get("refPixelValueSFD")
    if new is None:
        raise Failed("the answer of IRSA has no value")
    return dict(irsa_dust=dict(sf11_ebv_mag=new, sfd98_ebv_mag=old, sf11_mean_within_5_arcmin=get("meanValueSandF"), what="E(B-V) of the whole line of sight, an upper limit for the star")), [check("dust of the whole line of sight", "OK", f"E(B-V) {new} mag")]


def dust_3d_part(net, who):
    """The map in three dimensions of Green et al. (2019), which covers what is north of -30 degrees. Its unit is not E(B-V), so the numbers are kept as they come."""
    ra, dec = prior.moved(who, 2000)
    if dec < -30:
        return dict(bayestar2019=dict(covered=False)), [check("dust in three dimensions", "OK", "south of -30 degrees, where the map of Green et al. (2019) ends")]
    distances = [round(10*1.12**i, 1) for i in range(60)]
    ask = dict(url=BAYESTAR, data=json.dumps(dict(ra=[ra]*60, dec=[dec]*60, distance=distances, mode="percentile", pct=[16, 50, 84])), form="bayestar", how="json", timeout=25, tries=1)
    d = prior.js(net.get(ask, "bayestar"))
    if not d.get("best") and not isinstance(d.get("percentile"), list) and not isinstance(d, list):
        raise Failed("the answer of the map has another form than expected")
    return dict(bayestar2019=dict(covered=True, distance_pc=distances, answer=d)), [check("dust in three dimensions", "OK", "the map of Green et al. (2019) in its own unit along the line of sight")]


def spectrum(row):
    """The values of a row of a catalogue of spectra under the names that star.py knows. Beside them stays the row as it came."""
    out = {}
    for what, names in VALUES.items():
        k = next((k for k in names if number(row.get(k)) is not None), None)
        if k:
            out[what], out[what+"_err"] = number(row[k]), number(row.get("e_"+k))
    return out


def spectra_part(net, who):
    rows, out = vizier(net, who, ",".join(SPECTRA), "spectra"), {}
    for name, far, d in rows:
        if far < prior.AGREE and name in SPECTRA:
            got = spectrum(d)
            if got.get("teff"):
                out.setdefault(SPECTRA[name].split()[0].lower(), []).append(dict(got, instrument=SPECTRA[name], arcsec=round(far, 2), row=dict(d)))
    return dict(spectra={k: one_or_all(v) for k, v in sorted(out.items())}), [check("catalogues of spectra", "OK", f"{', '.join(f'{len(v)} of {k}' for k, v in sorted(out.items())) or 'no entry'} in {', '.join(dict.fromkeys(SPECTRA.values()))}. The spectra that ExoFOP lists are in its own file")]


# ---- signals
def value(v, up=None, down=None, unit="", factor=1.):
    v, up, down = number(v), number(up), number(down)
    if v is None:
        return None
    up, down = (abs(x)*factor if x else None for x in (up, down if down is not None else up))
    return dict(value=round(v*factor, 9) if factor != 1 else v, err_plus=up, err_minus=down, unit=unit)


def listing(name, by, source, says="", period=None, epoch=None, duration=None, depth=None, first=5):
    if epoch and epoch["value"] < 2.4e6:    # days from some other beginning, and the list does not say from which
        epoch = None
    if period and period["value"] <= 0:
        period = None
    return dict(name=name, by=by, source=source, says=says or None, period=period, epoch=epoch, duration=duration, depth=depth, first=first)


def listed_by_exofop(page):
    out, by = [], ""
    for r in page.get("planet_parameters") or []:
        if "prov" in r:
            by = str(r["prov"])
            continue
        kind = "toi" if by == "toi" else "ctoi" if by == "ctoi" else by
        name = (r.get("toi") if kind == "toi" else None) or r.get("name") or r.get("candname") or ""
        out.append(listing(re.sub(r"^(C?TOI|KOI)[ -]+", r"\1-", str(name)), f"ExoFOP ({r.get('puser') or by})", "exofop", r.get("disp"), value(r.get("per"), r.get("per_e"), unit="d"), value(r.get("epoch"), r.get("epoch_e"), unit="BJD"), value(r.get("dur"), r.get("dur_e"), unit="h"), value(r.get("dep_p"), r.get("dep_p_e"), unit="ppm"),
                           first=0 if kind == "toi" else 3))
    says = {re.sub(r"^TOI[ -]+", "TOI-", str(r.get("toi"))): r.get("disp_tfop") or r.get("disp_tess") for r in page.get("tois") or []}
    also = {str(r["ctoi"]).strip(): re.sub(r"^TOI[ -]+", "TOI-", str(r["toi"])) for r in page.get("tois") or [] if r.get("ctoi") and r.get("toi")}
    for x in out:
        x["says"] = x["says"] or says.get(x["name"])
        if x["name"] in also:
            x["said_to_be"] = also[x["name"]]    # ExoFOP's own word for: this private entry has become that TOI
    return out


def listed_by_archive(tables):
    out, two = [], lambda r, k, unit, f=1.: value(r.get(k), r.get(k+"err1") or r.get(k+"_err1"), r.get(k+"err2") or r.get(k+"_err2"), unit, f)
    for r in tables.get("toi") or []:
        out.append(listing(f"TOI-{r['toi']}", "NASA Exoplanet Archive, TOI", "toi", r.get("tfopwg_disp"), two(r, "pl_orbper", "d"), two(r, "pl_tranmid", "BJD"), two(r, "pl_trandurh", "h"), two(r, "pl_trandep", "ppm"), first=1))
        if day := row_day(r):
            out[-1]["listed_on"] = day
    for t, first in (("cumulative", 1), ("q1_q17_dr25_koi", 2)):
        for r in tables.get(t) or []:
            m = re.fullmatch(r"K0*(\d+)\.(\d\d)", r.get("kepoi_name") or "")
            if m:
                out.append(listing(f"KOI-{m[1]}.{m[2]}", f"NASA Exoplanet Archive, {t}", t, r.get("koi_disposition") or r.get("koi_pdisposition"), two(r, "koi_period", "d"), two(r, "koi_time0", "BJD"), two(r, "koi_duration", "h"), two(r, "koi_depth", "ppm"), first=first))
                if day := row_day(r):
                    out[-1]["listed_on"] = day
    for t in ("k2pandc", "ps"):    # these two give the depth in per cent
        for r in sorted(tables.get(t) or [], key=lambda r: r.get("default_flag") != "1"):
            names = list(dict.fromkeys(n for n in (r.get("epic_candname"), r.get("pl_name")) if n))
            by = html_free(r.get("pl_refname") or r.get("disp_refname") or "")
            out.append(dict(listing(names[0] if names else "", f"NASA Exoplanet Archive, {t}: {by}".rstrip(": "), t, r.get("disposition"), two(r, "pl_orbper", "d"), two(r, "pl_tranmid", "BJD"), two(r, "pl_trandur", "h"), two(r, "pl_trandep", "ppm", 1e4) or from_ratio(two(r, "pl_ratror", "")), first=2 if t == "k2pandc" else 4), also=names[1:]))
    return out


def from_ratio(k):
    """The depth where a list only has the ratio of the radii: its square, without the darkening of the edge of the star."""
    if not k:
        return None
    up, down = (e and round(2e6*k["value"]*e, 3) for e in (k["err_plus"], k["err_minus"]))
    return dict(value=round(1e6*k["value"]**2, 3), err_plus=up, err_minus=down, unit="ppm", how="square of the ratio of the radii")


def html_free(text):
    return " ".join(re.sub(r"<[^>]*>", " ", text).split())


def number_of(name):
    """The number of a candidate as the mission gives it. Planet b is the first one."""
    if not name:
        return None
    m = re.search(r"\.(\d\d)$", name)
    if m:
        return m[1]
    m = re.search(r"\d\s*([b-i])$", name)
    return f"{ord(m[1])-97:02d}" if m else None


def twin(x, s):
    """How often one period fits into the other, when both entries are the same dips: the periods stand as whole numbers and the days of the transits agree. Two planets
    in step would not transit within the same hours for years, and no list could keep them apart."""
    if not all(a[k] for a in (x, s) for k in ("period", "epoch")):
        return None
    (long, a), (short, b) = sorted(((y["period"]["value"], y["epoch"]["value"]) for y in (x, s)), reverse=True)
    n = round(long/short)
    hours = max([y["duration"]["value"] for y in (x, s) if y.get("duration")] or [2.])
    off = (a-b)/short
    return n if 2 <= n <= 4 and abs(long/short/n-1) < 5e-4 and abs(off-round(off))*short*24 < hours/2 else None


def now_a_toi(x, s):
    """ExoFOP says that this private entry has become the signal s, and the one day it gives is a day of its transits. Three entries of our stars stood there for years with the period of the first guess: 31.4 days for 29.75,
    57.3 for 90.1, 6.54 for 19.6. Each was measured as a planet of its own. The word alone is not enough: at TOI-6257 the two numbers are swapped."""
    if x.get("said_to_be") not in s["names"] or not (x["epoch"] and s["epoch"]):
        return False
    away, p = abs(x["epoch"]["value"]-s["epoch"]["value"]), s["period"] and s["period"]["value"]
    turns = round(away/p) if p else 0
    hours = max([y["duration"]["value"] for y in (x, s) if y.get("duration")] or [2.])
    unsure = math.hypot(x["epoch"].get("err_plus") or 0., s["epoch"].get("err_plus") or 0., turns*((s["period"] or {}).get("err_plus") or 0.))
    return abs(away-turns*(p or 0.)) < hours/48+min(3*unsure, .1)


def in_days(x):
    """A length that stands under hours and can only be days: far shorter than any transit of that period, and right with 24 times as much. TIC 235713297.01 had 0.165 hours at 14 days."""
    p, t = x.get("period") and x["period"]["value"], x.get("duration") and x["duration"]["value"]
    if not p or not t:
        return False
    whole = 13*(p/365.25)**(1/3)    # hours through the middle of a star like the Sun
    return t < .07*whole and .25*whole < 24*t < 1.3*whole


def merged(out, notes):
    """Entries that turn out to be the same planet once all lists are read: an entry without a period took a number first, and another list gave it the period of a planet that was there already."""
    kept = []
    for s in out:
        same = next((t for t in kept if s["period"] and t["period"] and prior.ratio(s["period"]["value"], t["period"]["value"]) == prior.RATIOS[0][1] and alike_days(s, t)), None)
        if same:
            same["names"] += [n for n in s["names"] if n not in same["names"]]
            same["listings"] += s["listings"]
            notes.append(check(f"{s['name']} and {same['name']}", "OK", f"both have {s['period']['value']:g} days, and their transits fall on the same days: one signal, listed twice"))
        else:
            kept.append(s)
    return kept


def alike_days(s, t):
    """Do the transits of both fall together? Without an epoch the same period is enough."""
    if not (s["epoch"] and t["epoch"]):
        return True
    p, q = s["period"]["value"], t["period"]["value"]
    away = abs(s["epoch"]["value"]-t["epoch"]["value"])
    return min(away % p, p-away % p) < max(.05*p, .3)+abs(p-q)*away/p


def signals(listings):
    """One entry for each signal. Two lists mean the same one if they give the same name, or the same period."""
    out, notes = [], []
    listings = [dict(x) for x in listings]
    for x in listings:
        if in_days(x):
            notes.append(check(f"duration of {x['name'] or 'an entry'} by {x['by']}", "DIFFERS", f"{x['duration']['value']:g} hours are far too short for {x['period']['value']:g} days; as days they fit, so {24*x['duration']['value']:.3g} hours are taken"))
            x["duration"] = {k: 24*v if isinstance(v, (int, float)) else v for k, v in x["duration"].items()}
    for x in sorted(listings, key=lambda x: x["first"]):
        names = [x["name"], *x.get("also", [])]
        p, entry = x["period"] and x["period"]["value"], x
        one = lambda s: bool(p and s["period"] and prior.ratio(p, s["period"]["value"]) == prior.RATIOS[0][1])
        called = [s for s in out if set(names) & set(s["names"])]
        other_p = lambda y: y["period"] and y["period"]["value"]
        swapped = bool(called and p and called[0]["period"] and not one(called[0]) and any(
            not (set(names) & {y["name"], *y.get("also", [])}) and (q := other_p(y)) and
            (prior.ratio(q, p) == prior.RATIOS[0][1] or prior.ratio(q, called[0]["period"]["value"]) == prior.RATIOS[0][1])
            for y in listings))
        same = next((s for s in called if one(s)), None) or next((s for s in out if one(s) and called and called[0]["period"]), None) or (None if swapped else next(iter(called), None)) or next((s for s in out if one(s)), None)
        if called and same is not called[0]:    # two archives have swapped the numbers of two planets: EPIC 246042088 has 8.05 days as .01 at ExoFOP and as .02 at the NASA Exoplanet Archive
            why = f"its {p:g} days are the period of {same['name']} here, and not of {called[0]['name']}: the period says which one is meant, and not the number" if same else f"its {p:g} days are not the {called[0]['period']['value']:g} days of {called[0]['name']} here: the period says which one is meant, and not the number"
            notes.append(check(f"{x['name']} by {x['by']}", "DIFFERS", why))
            names = [n for n in names if n not in called[0]["names"]]
        if same is not None and not called and p and same["names"]:
            names = [n for n in names if not any(n in {y["name"], *y.get("also", [])} and (q := other_p(y)) and prior.ratio(q, p) != prior.RATIOS[0][1] for y in listings)]
        if same is None and x["first"] >= 3:    # a private entry that only counts every second dip of a signal the mission lists
            same = next((s for s in out if twin(x, s)), None)
            if same:
                notes.append(check(f"{x['name'] or 'an entry'} by {x['by']}", "OK", f"its {p:g} days are {'a multiple' if p > same['period']['value'] else 'a part'} of the period of {same['name']}, and its transits fall on the same days: one signal, listed twice"))
                x = dict(x, period=None, epoch=None)
            else:
                same = next((s for s in out if now_a_toi(x, s)), None)
                if same:
                    notes.append(check(f"{x['name']} by {x['by']}", "OK", f"ExoFOP says that it is {same['name']} now, and its transit falls on a transit of that one: one signal, listed twice"+(f". Its period of {p:g} days was an early guess" if p and same["period"] else "")))
                    x = dict(x, period=None, epoch=None) if same["period"] else x
        if same is None:
            nn = number_of(x["name"])
            used = {s["number"] for s in out}
            if nn is None or nn in used:
                free = next(f"{i:02d}" for i in range(1, 100) if f"{i:02d}" not in used)
                notes.append(check(f"number of {x['name'] or 'a signal without a name'}", "DIFFERS" if nn else "OK", f"{'its number belongs to '+next((s['names'][0] if s['names'] else s['name'] or s['listings'][0].get('name') or 'a signal without a name') for s in out if s['number'] == nn)+' already' if nn else 'it has none'}, so it is {free} here"))
                nn = free
            same = dict(number=nn, name=names[0] if names else None, names=[], period=None, epoch=None, duration=None, depth=None, listings=[])
            out.append(same)
        same["names"] += [n for n in names if n and n not in same["names"]]
        if not same["name"] and same["names"]:
            same["name"] = same["names"][0]
        same["listings"].append({k: v for k, v in entry.items() if v is not None and k not in ("first", "also", "said_to_be")})
        # Period and epoch belong together, so both are from one list. The mission's own comes first.
        if x["period"] and x["epoch"] and not (same["period"] and same["epoch"]):
            same.update(period=dict(x["period"], source=x["by"]), epoch=dict(x["epoch"], source=x["by"]))
        for k in ("period", "epoch", "duration", "depth"):
            if x[k] and not same[k]:
                same[k] = dict(x[k], source=x["by"])
    for s in out:
        if not s["name"]:
            s["name"] = s["names"][0] if s["names"] else s["listings"][0].get("name")
    out.sort(key=lambda s: s["number"])
    out = merged(out, notes)
    for s in out:
        for t in out:
            how = s is not t and s["period"] and t["period"] and prior.ratio(s["period"]["value"], t["period"]["value"])
            if how:
                notes.append(check(f"periods of {s['name']} and {t['name']}", "DIFFERS", f"the first one has {how} of the second"))
        missing = [k for k in ("period", "epoch", "duration", "depth") if not s[k]]
        s["values"] = {k: s[k] for k in ("period", "epoch", "duration", "depth") if s[k]}
        notes.append(check(f"signal {s['number']}, {s['name']}", "NOT DONE" if missing else "OK", f"no list gives its {', '.join(missing)}" if missing else f"in {len(s['listings'])} lists: "+", ".join(sorted({str(x.get('says')) for x in s['listings']}-{'None'}) or ["no verdict"])))
    # Plain numbers for the programs that only want these four: days, BJD, hours, parts in a million. With errors and sources they are in "values".
    units = dict(period="period", epoch="epoch", duration="duration_hours", depth="depth_ppm")
    return [dict(number=s["number"], name=s["name"], names=s["names"], **{units[k]: s["values"].get(k, {}).get("value") for k in units}, values=s["values"], listings=s["listings"]) for s in out], notes


def exofop_part(net, who):
    page = prior.js(net.get(dict(prior.question("https://exofop.ipac.caltech.edu/tess/target.php?id={id}&json", id=who["tic"]), timeout=60), "who_exofop"))
    if str((page.get("basic_info") or {}).get("tic_id")) != who["tic"] or "planet_parameters" not in page:
        raise Failed("the page of ExoFOP is not that of the star")
    n = lambda k: sum("prov" not in r for r in page.get(k) or [])
    return dict(exofop=dict(file=f"exofop_{int(who['tic']):010d}.json", listings=listed_by_exofop(page))), [check("page of ExoFOP", "OK", f"{n('tois')} TOIs, {n('ctois')} CTOIs, {n('planet_parameters')} sets of values of a planet, {n('stellar_parameters')} of the star, {n('files')} files")]


def archive_part(net, who):
    """The rows of the star in the tables of the NASA Exoplanet Archive."""
    kic, epic = " or ".join(f"kepid={k}" for k in who["kic"]), " or ".join(f"epic_hostname='EPIC {k}'" for k in who["epic"])
    asks = dict(toi=("toi", f"tid={who['tic']}"), ps=("pl_name", f"tic_id='TIC {who['tic']}'"), k2pandc=("pl_name", f"tic_id='TIC {who['tic']}'"+(f" or {epic}" if epic else "")))
    if kic:
        asks.update(cumulative=("kepoi_name", kic), q1_q17_dr25_koi=("kepoi_name", kic))
    with ThreadPoolExecutor(4) as pool:
        rows = dict(zip(asks, pool.map(lambda t: table(net.get(dict(prior.question(prior.NEA, q=f"select * from {t} where {asks[t][1]}"), timeout=90), f"nea_{t}"), asks[t][0]), asks)))
    return dict(archive=dict(listings=listed_by_archive(rows), rows={t: [{k: v for k, v in r.items() if v} for r in x] for t, x in rows.items()})), [check("tables of the NASA Exoplanet Archive", "OK", ", ".join(f"{t}: {len(x)}" for t, x in rows.items()))]


# ---- light curves and pixel files
KINDS = (    # mission, form of the name with the number of sector or campaign, maker, what it is by its ending
    ("TESS", r"tess\d+-s0*(?P<no>\d+)-0*(?P<star>\d+)-\d+-s_(?P<what>lc|tp)\.fits", "SPOC", 120),
    ("TESS", r"tess\d+-s0*(?P<no>\d+)-0*(?P<star>\d+)-\d+-a_fast-(?P<what>lc|tp)\.fits", "SPOC", 20),
    ("TESS", r"hlsp_tess-spoc_tess_phot_0*(?P<star>\d+)-s0*(?P<no>\d+)_tess_v\d+_(?P<what>lc|tp)\.fits", "TESS-SPOC", None),
    ("TESS", r"hlsp_qlp_tess_ffi_s0*(?P<no>\d+)-0*(?P<star>\d+)_tess_v(?P<version>\d+)_(?P<what>llc)\.fits", "QLP", None),
    ("Kepler", r"kplr0*(?P<star>\d+)-(?P<no>\d{13})_(?P<what>llc|lpd-targ)\.fits(?:\.gz)?", "Kepler", 1765),
    ("Kepler", r"kplr0*(?P<star>\d+)-(?P<no>\d{13})_(?P<what>slc|spd-targ)\.fits(?:\.gz)?", "Kepler", 59),
    ("K2", r"ktwo0*(?P<star>\d+)-c0*(?P<no>\d+)_(?P<what>llc|lpd-targ)\.fits(?:\.gz)?", "K2", 1765),
    ("K2", r"ktwo0*(?P<star>\d+)-c0*(?P<no>\d+)_(?P<what>slc|spd-targ)\.fits(?:\.gz)?", "K2", 59),
    ("K2", r"hlsp_everest_k2_llc_0*(?P<star>\d+)-c0*(?P<no>\d+)_kepler_v[\d.]+_(?P<what>lc)\.fits", "EVEREST", None),
    ("K2", r"hlsp_k2sff_k2_lightcurve_0*(?P<star>\d+)-c0*(?P<no>\d+)_kepler_v\d+_(?P<what>llc)\.fits", "K2SFF", None))


QUARTERS = ("2009131105131 2009166043257 2009259160929 2009350155506 2010078095331 2010174085026 2010265121752 2010355172524 2011073133259 2011177032512 2011271113734 2012004120508 2012088054726 2012179063303 2012277125453 2013011073258 2013098041711 2013131215648").split()    # Q0 to Q17 in the names of the long cadence


def known(name, who):
    """What a file of the archive is, or None if this project does not use its kind or it belongs to another star."""
    for of, form, maker, seconds in KINDS:
        m = re.fullmatch(form, name)
        if m and m["star"] in ([who["tic"]] if of == "TESS" else who["kic"] if of == "Kepler" else who["epic"]):
            return dict(name=name, mission=of, maker=maker, no=QUARTERS.index(m["no"]) if m["no"] in QUARTERS else int(m["no"]), cadence_s=seconds, what="light curve" if m["what"] in ("lc", "llc", "slc") else "pixels")
    return None



def by_rule(row):
    """The addresses of the light curve and of the pixels, from the row of an observation alone."""
    url, oid = str(row.get("dataURL") or ""), str(row.get("obs_id") or "")
    m = re.fullmatch(r"kplr(\d{9})_lc_Q(\d+)", oid)
    if m:
        place = f"{m[1][:4]}/{m[1]}/kplr{m[1]}-"
        return [f"mast:KEPLER/url/missions/kepler/{a}/{place}{t}_{b}" for t, there in zip(QUARTERS, m[2]) if there != "0" for a, b in (("lightcurves", "llc.fits"), ("target_pixel_files", "lpd-targ.fits.gz"))]
    if not url.startswith("mast:") or not url.endswith(".fits"):
        return []
    if "/k2/lightcurves/" in url:
        return [url, url.replace("/lightcurves/", "/target_pixel_files/").replace("_llc.fits", "_lpd-targ.fits.gz").replace("_slc.fits", "_spd-targ.fits.gz")]
    if oid.endswith("_lc"):    # TESS-SPOC observations without a pixel file (e.g. sector 1751) end in _lc rather than _tp
        return [url]
    pixels = re.sub(r"([_-])lc\.fits$", r"\1tp.fits", url) if "tess" in url.lower() else url
    return list(dict.fromkeys((url, pixels)))


NOT_THERE = (404, 410)    # archive says the file is not there, as opposed to timeout / 5xx ("not reached")
ABSENT_AFTER = 86400      # seconds (one day): a file that returns 404 on two different days is no light that anybody has


def not_there(f):
    """Did the archive (and its public copy, if one applies) explicitly say this file does not exist?"""
    return f.get("status") in NOT_THERE and (not archives.verified_copy(f.get("uri") or "") or f.get("copy_status") in NOT_THERE)


FEW = 5    # transits. With fewer, each one more says something about the period, and the periods in between can only be ruled out by sectors in which nothing happens


def days(row):
    """From when to when an observation of MAST lasted, in BJD, or None. MAST counts from another day, and the way of the light around the Sun, eight minutes at most, does not matter here."""
    a, b = number(row.get("t_min")), number(row.get("t_max"))
    return (a+2400000.5, b+2400000.5) if a and b and a <= b else None


def asked_of(signals):
    """What the choice of the sectors hangs on: name, period, epoch and length of every signal, with the errors that the lists give."""
    err = lambda s, k: next((v[e] for v in [(s.get("values") or {}).get(k) or {}] for e in ("err_plus", "err_minus") if v.get(e)), None)
    return [dict(name=s["name"], period=s.get("period"), period_err=err(s, "period"), epoch=s.get("epoch"), epoch_err=err(s, "epoch"), hours=s.get("duration_hours")) for s in signals]


def wanted(signals, light, gaps):
    """Which sectors without a light curve of the mission are needed, and for which signal: {sector: reason}. signals: as asked_of() has them, light: the times of the light curves that the mission has, gaps: {sector: its times}.

    A sector counts if a transit may fall into it. Before, only the number of sectors was asked, and two stars lost the one that mattered: sector 61 has the third transit of TOI-6460.02, and sector 83 the second one of
    TIC 233056078.01, which was printed with one transit and a period that nobody could check (25 December 2026)."""
    out, seen_ = {no: [] for no in gaps}, []
    for a, b in sorted(x for x in light if x):    # the same sector may be there twice, and one transit counts once
        if seen_ and a <= seen_[-1][1]:
            seen_[-1][1] = max(b, seen_[-1][1])
        else:
            seen_.append([a, b])
    for s in signals:
        P, t, half = s["period"], s["epoch"], (s["hours"] or 2.)/48
        turns = lambda a, b: math.floor((b-t)/P)-math.ceil((a-t)/P)+1
        seen = sum(turns(a, b) for a, b in seen_) if P and t else 0
        why = f"no list gives {'a period' if not P else 'an epoch'} of {s['name']}" if not (P and t) else f"the light curves of the mission cover {seen or 'none'} of the transits of {s['name']}" if seen < FEW else f"no list says how well the period of {s['name']} is known" if not s["period_err"] else None
        for no, span in gaps.items():
            if why or not span:
                out[no].append(why or f"MAST does not say when it was, and a transit of {s['name']} may fall into it")
                continue
            a, b = span
            unsure = 3*math.hypot(s["epoch_err"] or 0., max(abs(a-t), abs(b-t))/P*s["period_err"])+half
            if turns(a-unsure, b+unsure) > 0:
                out[no].append(f"a transit of {s['name']} falls into it")
    return {no: "; ".join(some) for no, some in out.items() if some}


def k2_dip_campaigns(signals, spans):
    """Which K2 campaigns hold a dip of a listed signal: {campaign: reason}.
    signals: as asked_of() has them, spans: {campaign: (t_min_bjd, t_max_bjd) or None}.
    K2 pixel files are fetched only for campaigns where a dip of a listed signal falls (or when times are unknown)."""
    out = {no: [] for no in spans}
    for s in signals:
        P, t, half = s["period"], s["epoch"], (s["hours"] or 2.)/48
        if not (P and t):
            for no in spans:
                out[no].append(f"no list gives {'a period' if not P else 'an epoch'} of {s['name']}")
            continue
        turns = lambda a, b: math.floor((b-t)/P)-math.ceil((a-t)/P)+1
        for no, span in spans.items():
            if not span:
                out[no].append(f"MAST does not say when campaign {no} was, and a transit of {s['name']} may fall into it")
                continue
            a, b = span
            unsure = 3*math.hypot(s["epoch_err"] or 0., max(abs(a-t), abs(b-t))/P*(s["period_err"] or 0.))+half
            if turns(a-unsure, b+unsure) > 0:
                out[no].append(f"a transit of {s['name']} falls into it")
    return {no: "; ".join(some) for no, some in out.items() if some}


def _k2_span(path):
    """(t_min_bjd, t_max_bjd) from HDU 1 header of a local K2 light curve FITS file, or None."""
    try:
        with open(path, "rb") as f:
            buf = f.read(2880 * 16)
        h0, at = header(buf, 0)
        if int(h0.get("NAXIS") or 0) > 0:
            return None
        h1, _ = header(buf, at)
        a, b = number(h1.get("TSTART")), number(h1.get("TSTOP"))
        ref = (number(h1.get("BJDREFI")) or 2454833.0) + (number(h1.get("BJDREFF")) or 0.0)
        return (a + ref, b + ref) if a is not None and b is not None and a <= b else None
    except Exception:
        return None


def asks_of(who):
    """The questions to MAST that find every observation of a star: [(mission, filters)]."""
    return [("TESS", dict(target_name=[who["tic"]], obs_collection=["TESS", "HLSP"])), *(("Kepler", dict(target_name=[f"kplr{int(k):09d}"], obs_collection=["Kepler"])) for k in who["kic"]), *(("K2", dict(target_name=[f"ktwo{k}", f"EPIC{k}", f"EPIC {k}", k], obs_collection=["K2", "HLSP"])) for k in who["epic"])]


def name_of(kind, a):
    """Under which name the shared answer for one star is kept."""
    return f"observations_{kind}_{a['target_name'][0]}"


NO_LIGHT = "MAST has no light curve of a kind that is used here"
DEFERRED = "light files were not asked for yet, pending the catalogue checks"


def observation_rows(answer, limit, split=False):
    """An incomplete list cannot exclude a star. Shared slices have no paging."""
    if not isinstance(answer, dict) or not isinstance(answer.get("paging", {}), dict):
        raise Failed("malformed MAST observation list")
    rows = answer.get("data")
    page = answer.get("paging") or {}
    if (answer.get("status") != "COMPLETE" or not isinstance(rows, list) or len(rows) >= limit
            or page.get("page", 1) not in ((1,) if rows else (0, 1)) or    # an empty answer of MAST says page 0 of 0 (54 stars in Kepler's fields waited for ever, 2 January 2027)
            page.get("pagesFiltered", 1) not in (0, 1)
            or any(page.get(k, len(rows)) != len(rows) for k in ("rows", "rowsFiltered", "rowsTotal"))
            or any(not isinstance(r, dict) for r in rows)):
        raise Failed("MAST did not give a complete list of observations")
    keys = ("target_name",) if split else ("obs_id", "provenance_name")
    if (any(not isinstance(r.get(k), str) or not r[k].strip() for r in rows for k in keys)
            or not split and any(not str(r.get("obsid", "")).isdigit() for r in rows)):
        raise Failed("MAST did not give a complete list of observations")
    return rows


def usable(r):
    """The two sources of files in inventory. A possible QLP sector is enough."""
    maker = r.get("provenance_name") or ""
    if maker == "QLP" and re.search(r"hlsp_qlp_tess_ffi_s\d+-\d+_tess_v\d+_llc$", str(r["obs_id"])):
        return "QLP"
    if maker in ("SPOC", "TESS-SPOC", "Kepler", "K2", "EVEREST", "K2SFF") and not re.search(r"dvt|dv_|s\d{4}-s\d{4}", str(r["obs_id"])):
        return "products"


def observations(net, who, strict=False):
    seen, shared = {}, 0
    for kind, a in asks_of(who):
        got = together.kept(net.home.parent/together.SHELF, name_of(kind, a), 1)
        if got:
            shared = got[0]["together_with"]+1
            net.asked.append(net.saved(*got, "observations"))
            answer = json.loads(got[1])
            rows = observation_rows(answer, 50000) if strict else answer["data"]
        else:
            rows = mast(net, "Mast.Caom.Filtered", "observations", strict=strict, columns="*",
                        filters=[dict(paramName=k, values=v) for k, v in a.items()])
        for r in rows:
            seen[str(r["obsid"])] = r
    return seen, shared


def probe(net, who):
    seen, _ = observations(net, who, strict=True)
    if not any(map(usable, seen.values())):
        return dict(no_usable_observations=True, files=[]), [check("light curves", "NOT DONE", NO_LIGHT)]
    return dict(light_deferred=True), [check("light files", "NOT DONE", DEFERRED, again=True)]


def inventory(net, who, large=False, signals_=list, had=(), no_pixels=False, by_name=True, had_k2=()):
    """What there is of the star: (files to fetch, files left out with the reason, observations by others for each sector, sectors that saw its place, quarters that Kepler has, why the list of files is not from MAST,
    what became of the sectors that only the full images have). signals_() gives the signals, as soon as the lists have answered. had: the sectors
    of the full images that are here already. They stay, for a file in the folder that data.json does not name would still be measured."""
    seen, shared = observations(net, who)
    ours, others, full = {}, {}, {}
    for i, r in seen.items():
        maker, of = r.get("provenance_name") or "", "TESS" if "tess" in str(r["obs_id"]).lower() else "Kepler" if str(r["obs_id"]).startswith("kplr") else "K2"
        kind = usable(r)
        if kind == "QLP":
            full.setdefault(int(r.get("sequence_number") or -1), []).append(r)
        if kind == "products":
            ours[i] = r
        elif r.get("dataproduct_type") == "timeseries" and not re.search(r"dvt|s\d{4}-s\d{4}", str(r["obs_id"])):
            others.setdefault((of, int(r.get("sequence_number") or -1)), set()).add(maker)
    files, ids, silent = {}, sorted(ours), ""
    for i in range(0, len(ids), 40):
        try:
            if shared and by_name:    # the lists of files take a minute for each 40 observations, and the names follow a rule
                raise Failed(f"MAST was asked for the observations of {shared} stars at once, and not for the lists of files")
            rows = mast(net, "Mast.Caom.Products", "products", tries=1, patience=300 if who["kic"] else 60, obsid=",".join(ids[i:i+40]))
        except Failed as exc:    # this question is the slowest one of all. The names of the files follow a rule, so it can be done without
            rows, silent = [dict(productFilename=u.rsplit("/", 1)[1], dataURI=u) for j in ids[i:i+40] for u in by_rule(ours[j])], f"{exc}. So the names of the files follow from those of the observations, without the short cadence of Kepler, and their sizes are those that the store gives"
        for r in rows:
            k = known(r.get("productFilename") or "", who)
            if k and k["maker"] != "QLP":    # those come in below, and only where they are needed
                files[k["name"]] = dict(k, uri=r["dataURI"], size=int(r["size"]) if r.get("size") else None)
    best = {f["no"] for f in files.values() if f["maker"] == "SPOC" and f["cadence_s"] == 120 and f["what"] == "light curve"}
    # Where the mission made no light curve of a sector, MIT often has one from the full images (QLP). It is taken if a transit may fall into that sector, and in any case where the mission has fewer than a third of
    # the sectors. TOI-7103: one sector of the mission, with 30 minutes and one transit of the outer planet, and six of QLP with 200 seconds.
    mine, images = {f["no"] for f in files.values() if f["mission"] == "TESS" and f["what"] == "light curve"}, []
    lacks = {no: max(full[no], key=lambda r: str(r["dataURL"])) for no in sorted(set(full)-mine)}    # the highest version
    lacks = {no: (r, k) for no, r in lacks.items() if (k := known(str(r["dataURL"]).rsplit("/", 1)[1], who))}
    asked_sigs = None
    if lacks:
        asked_sigs = asked_of(signals_())
        light = [days(r) for r in ours.values() if "tess" not in str(r["obs_id"]).lower() or int(r.get("sequence_number") or -1) in mine]
        need_ = wanted(asked_sigs, light, {no: days(r) for no, (r, _) in lacks.items()})
        little = "the mission has light curves of fewer than a third of the sectors" if len(mine) < len(mine | set(full))/3 else None
        for no, (r, k) in lacks.items():
            why = need_.get(no) or little or ("it was fetched for a signal as it was listed before" if no in had else None)
            if why:
                files[k["name"]] = dict(k, uri=str(r["dataURL"]), size=None)
            images.append(dict(mission="TESS", no=no, maker="QLP", from_to_bjd=[round(x, 3) for x in days(r) or ()], fetched=bool(why), why=why or "no transit of a listed signal falls into it"))
    k2_pix_nos = {f["no"] for f in files.values() if f["mission"] == "K2" and f["what"] == "pixels" and f["cadence_s"] not in (20, 59)}
    k2_need, k2_has_sigs = None, False
    if k2_pix_nos and not no_pixels:
        if asked_sigs is None:
            asked_sigs = asked_of(signals_())
        k2_has_sigs = bool(asked_sigs)
        k2_spans = {no: None for no in k2_pix_nos}
        for r in ours.values():
            if (r.get("provenance_name") or "") in ("K2", "EVEREST", "K2SFF"):
                no = int(r.get("sequence_number") or -1)
                if no not in k2_spans:
                    m = re.search(r"-c0*(\d+)", str(r.get("obs_id") or "") + " " + str(r.get("dataURL") or ""))
                    no = int(m[1]) if m else -1
                sp = days(r)
                if no in k2_spans and sp:
                    old_sp = k2_spans[no]
                    k2_spans[no] = (min(old_sp[0], sp[0]), max(old_sp[1], sp[1])) if old_sp else sp
        k2_need = k2_dip_campaigns(asked_sigs, k2_spans) if k2_has_sigs else {}
    get, left = [], []
    for f in sorted(files.values(), key=lambda f: (f["mission"], f["no"], f["name"])):
        why = (
            LATER if no_pixels and f["what"] == "pixels"
            else "the mission has its own light curve of two minutes for this sector" if f["maker"] == "TESS-SPOC" and f["no"] in best
            else "large, and no step reads pixels of the short cadence. --large fetches them" if f["what"] == "pixels" and f["cadence_s"] in (20, 59) and not large
            else (NO_K2_DIP if k2_has_sigs else NO_K2_SIG) if f["mission"] == "K2" and f["what"] == "pixels" and k2_need is not None and f["no"] not in k2_need and f["no"] not in had_k2
            else None
        )
        (left if why else get).append(dict(f, why=why) if why else f)
    ra, dec = prior.moved(who, 2020)
    try:
        d = prior.js(net.get(prior.question(SECTORS, ra=f"{ra:.5f}", dec=f"{dec:.5f}"), "sectors"))
        over = sorted({int(r["sector"]) for r in d["results"]})
    except (Failed, KeyError, TypeError, ValueError) as exc:
        over = Failed(f"MAST did not say which sectors saw the place of the star: {exc}")
    quarters = {i for r in ours.values() for m in [re.search(r"_lc_Q(\d+)$", str(r["obs_id"]))] if m for i, c in enumerate(m[1]) if c != "0"}
    return get, left, others, over, quarters, silent, images


def header(data, at):
    """The words of one header of a FITS file and the place where it ends."""
    out = {}
    while True:
        block = bytes(data[at:at+2880])
        if len(block) < 2880:
            raise Failed("the file ends within a header")
        at += 2880
        for i in range(0, 2880, 80):
            card = block[i:i+80].decode("latin-1")
            if card[:8] == "END     ":
                return out, at
            if card[8:10] == "= ":
                m = re.match(r"\s*(?:'((?:[^']|'')*)'|([^/]*))", card[10:])
                out.setdefault(card[:8].strip(), m[1].rstrip() if m[1] is not None else m[2].strip())


def opened(path, star):
    """Reads a FITS file from end to end: all its parts have to be there, their own checksums have to agree, and it has to be of this star."""
    with open(path, "rb") as f:
        packed = f.read(2) == b"\x1f\x8b"
        f.seek(0)
        if packed:
            try:
                data = gzip.decompress(f.read())
            except (OSError, EOFError, ValueError) as exc:
                raise Failed(f"the packed file is damaged: {exc}") from None
        else:
            data = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    try:
        if data[:9] != b"SIMPLE  =":
            raise Failed(f"no FITS file but {bytes(data[:60])!r}")
        at, heads, wrong = 0, [], []
        while at < len(data):
            begin = at
            h, at = header(data, at)
            axes = [int(h[f"NAXIS{i}"]) for i in range(1, int(h.get("NAXIS", 0))+1)]
            size = abs(int(h["BITPIX"]))//8*int(h.get("GCOUNT", 1))*(int(h.get("PCOUNT", 0))+math.prod(axes)) if axes else 0
            at += -(-size//2880)*2880
            if at > len(data):
                raise Failed(f"the file ends {at-len(data)} bytes too early")
            if h.get("CHECKSUM", "").strip("0 "):
                words = array.array("I", data[begin:at])
                if sys.byteorder == "little":
                    words.byteswap()
                s = sum(words)
                while s >> 32:
                    s = (s & 0xffffffff)+(s >> 32)
                if s not in (0, 0xffffffff):
                    wrong.append(len(heads))
            heads.append(h)
        if len(heads) < 2 or int(heads[1].get("NAXIS2", 0)) < 1:
            raise Failed("the file has no table")
        p = heads[0]
        said = {str(int(m[0])) for k in ("TICID", "KEPLERID", "OBJECT") for m in [re.search(r"\d+", p.get(k, ""))] if m}
        if star not in said:
            raise Failed(f"the file says that it is of {', '.join(sorted(said)) or 'no star'}")
        no = next((int(float(p[k])) for k in ("SECTOR", "QUARTER", "CAMPAIGN") if re.fullmatch(r"\d+(?:\.0*)?", p.get(k, ""))), None)
        return dict(parts=len(heads), rows=int(heads[1]["NAXIS2"]), no=no, **(dict(own_checksum_wrong_in_part=wrong) if wrong else {}))
    finally:
        if isinstance(data, mmap.mmap):
            data.close()


def checksum(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while part := f.read(1 << 20):
            h.update(part)
    return h.hexdigest()


def indexed_file(path, urls, star, product, expected=None):
    """An optional, atomically rebuilt shelf of archive files. Any miss falls through to take."""
    index = os.environ.get("AUTOLAB_LIGHT_INDEX")
    if not index:
        return
    try:
        with closing(sqlite3.connect(Path(index).absolute().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            for address in urls:
                rows = db.execute("SELECT path,bytes,sha256,origin FROM light WHERE name=? AND url=?",
                                  (path.name, address))
                for source, size, sha, origin in rows:
                    if expected and sha != expected:
                        continue
                    try:
                        src = Path(source)
                        if (not src.is_absolute() or src.name != path.name or src.parent.name != "data"
                                or src.resolve(strict=True) != src or not src.is_file()
                                or size <= 0 or src.stat().st_size != size
                                or not re.fullmatch("[0-9a-f]{64}", origin)):
                            continue
                        # Never share a writable inode. Use our own staging name, not
                        # the .part that a later network retry could append to.
                        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                            staged = Path(tmp)/path.name
                            method = "copy"
                            if not src.stat().st_mode & 0o222:
                                try:
                                    os.link(src, staged, follow_symlinks=False)
                                    method = "link"
                                except OSError:
                                    pass  # different filesystem or links disallowed
                            if method == "copy":
                                shutil.copyfile(src, staged)
                            if (staged.is_symlink() or staged.stat().st_size != size
                                    or method == "link" and staged.stat().st_mode & 0o222
                                    or checksum(staged) != sha):
                                continue
                            what = opened(staged, star)
                            if "own_checksum_wrong_in_part" in what:
                                continue  # only fresh reads can satisfy the archive retry rule
                            staged.replace(path)
                        no = what.pop("no")
                        return {**product, **what, "no": no if product["mission"] == "Kepler" and no is not None else product["no"],
                                "url": address, "at": archives.now(), "tries": 0, "bytes": size, "sha256": sha,
                                "reused": {"method": method, "data_json_sha256": origin}}
                    except (Failed, OSError, ValueError, TypeError, KeyError, OverflowError, RuntimeError, zlib.error):
                        continue
    except (OSError, ValueError, sqlite3.Error):
        return


def bring_file(f, folder, who, gate, old, sleep=time.sleep):
    """One file of the archive on this computer, checked, or the reason why not."""
    path = folder/"data"/f["name"]
    star = who["tic"] if f["mission"] == "TESS" else re.search(r"(?:kplr|ktwo|llc_|lightcurve_)0*(\d+)", f["name"])[1]
    if path.is_file() and old and old.get("sha256") and path.stat().st_size == old["bytes"] and checksum(path) == old["sha256"]:
        try:
            what = opened(path, star)
            no = what.pop("no")
            return {**{k: old[k] for k in ("url", "at", "status", "tries", "bytes", "seconds", "went_on_at", "sha256", "reused") if k in old}, **f, **({"no": no} if f["mission"] == "Kepler" and no is not None else {}), **what}
        except Failed:
            pass
    url = DOWNLOAD+urllib.parse.quote(f["uri"], safe=":/")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():    # changed since, or from a run that was stopped before it could write its list
        path.unlink()
    urls = archives.file_urls(f["uri"], url)
    expected = (old or {}).get("sha256") or (old or {}).get("expected_sha256")
    if found := indexed_file(path, urls, star, f, expected):
        return found
    failures = {}
    for address in urls:
        if failures:
            part.unlink(missing_ok=True)    # never append one store's bytes to the other's
        for again in range(2):
            done, part = archives.take(address, path, gate, sleep)
            if done["error"]:
                break
            try:
                what = opened(part, star)
                sha = checksum(part)
                if expected and sha != expected:
                    part.unlink()
                    done["error"] = "different SHA-256 from the recorded file"
                    break
                if "own_checksum_wrong_in_part" in what:
                    if address != url and url not in failures:
                        raise Failed("bad internal checksum on the public copy")
                    if not again:    # retain the archive's existing two-read check
                        part.unlink()
                        continue
                part.replace(path)
                no = what.pop("no")
                if failures:
                    host = urllib.parse.urlsplit(urls[0]).hostname
                    done["instead_of"] = f"{host}: {failures[urls[0]]['error']}"
                return dict({**f, "no": no if f["mission"] == "Kepler" and no is not None else f["no"]}, **done, sha256=sha, **what)
            except (Failed, ValueError, KeyError, OverflowError) as exc:
                part.unlink(missing_ok=True)
                done["error"] = f"{exc}" if isinstance(exc, Failed) else f"not to be read as FITS: {exc!r}"
                if address != url:
                    break    # a broken copy is reason to try the archive
        failures[address] = done
    # The absence rule always needs both HTTP statuses in their original roles.
    res = dict(f, **failures[url])
    if expected:    # keep the pin across retries without claiming a successful file
        res["expected_sha256"] = expected
    for address, failed in failures.items():
        if address != url:
            res.update(copy_status=failed.get("status"), copy_error=failed.get("error"))
    if not_there(res):
        res["first_404_at"] = (old.get("first_404_at") or old.get("at")) if old and not_there(old) else res["at"]
    return res


def spans(numbers):
    """1 2 3 5 as 1-3, 5"""
    out = []
    for n in sorted(numbers):
        if out and n == out[-1][1]+1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in out) or "none"


def data_part(net, who, old=None, large=False, say=lambda *a: None, sleep=time.sleep, signals_=list, no_pixels=False):
    had_qlp = {f["no"] for f in (old or {}).get("files", []) if f["maker"] == "QLP" and not f.get("error")}
    had_k2 = {f["no"] for f in (old or {}).get("files", []) if f["mission"] == "K2" and f["what"] == "pixels" and not f.get("error")}
    get, left, others, over, quarters, silent, images = inventory(net, who, large, signals_, had_qlp, no_pixels, had_k2=had_k2)
    folder = net.home
    before = {f["name"]: f for f in [*(old or {}).get("left_out", []), *(old or {}).get("files", [])] if f.get("name")}
    room, size = shutil.disk_usage(folder).free, sum(f["size"] or 0 for f in get if not (folder/"data"/f["name"]).is_file())
    if room < 1.1*size+1e9:
        raise Failed(f"{size/1e9:.1f} GB are to be fetched and only {room/1e9:.1f} GB are free")
    say(f"  data: {len(get)} files, {size/1e6:.0f} MB to fetch, {len(left)} left out")
    gate = threading.Semaphore(SIDE)
    with ThreadPoolExecutor(SIDE) as pool:
        files = list(pool.map(lambda f: bring_file(f, folder, who, gate, before.get(f["name"]), sleep), get))
        if silent and any(f.get("status") in NOT_THERE for f in files):    # a name that follows from the rule and does not exist. In the fourth quarter of Kepler some files have the time of another day: KOI-3371. Then the list itself is asked for
            get, left, others, over, quarters, silent, images = inventory(net, who, large, signals_, had_qlp, no_pixels, by_name=False, had_k2=had_k2)
            have = {f["name"]: f for f in files if not f.get("error")}
            files = list(pool.map(lambda f: have.get(f["name"]) or bring_file(f, folder, who, gate, before.get(f["name"]), sleep), get))
    notes, good = [], [f for f in files if not f.get("error")]
    ok_lc = {(f["mission"], f["maker"], f["no"]) for f in good if f["what"] == "light curve"}
    def confirmed_absent(f):
        return (not_there(f) and bool(f.get("first_404_at")) and prior.stamp(f["at"])-prior.stamp(f["first_404_at"]) >= ABSENT_AFTER
                and (not silent or f["what"] == "pixels" and (f["mission"], f["maker"], f["no"]) in ok_lc))
    absent = [f for f in files if f.get("error") and confirmed_absent(f)]
    bad = [f for f in files if f.get("error") and not confirmed_absent(f)]
    if absent:
        gone_names = {f["name"] for f in absent}
        files = [f for f in files if f["name"] not in gone_names]
        for f in absent:
            left.append(dict(f, why=f"MAST returned {f['error']} on different days (since {f['first_404_at'][:10]}); no file is there"))
            notes.append(check(f"file {f['name']}", "DIFFERS", f"MAST returned {f['error']} on different days (first {f['first_404_at'][:10]}); left out as absent"))
    for f in bad:
        notes.append(check(f"file {f['name']}", "NOT DONE", f["error"], again=True))
    lacking = []
    for of in ("TESS", "Kepler", "K2"):
        light = {f["no"] for f in good if f["mission"] == of and f["what"] == "light curve"}
        if of == "TESS":
            if isinstance(over, Failed):
                notes.append(check("sectors that saw the place of the star", "NOT DONE", str(over), again=True))
            there = set() if isinstance(over, Failed) else set(over)
            there |= {n for m, n in others if m == of and n > 0}
        else:
            there = {n for m, n in others if m == of and n > 0} | (quarters if of == "Kepler" else set(who.get("campaigns") or []))
        there |= {f["no"] for f in get if f["mission"] == of and not (of == "Kepler" and f["no"] > 99)} | light
        if not there:
            continue
        word = dict(TESS="sectors", Kepler="quarters", K2="campaigns")[of]
        gone = sorted(there-light)
        for n in gone:
            by = sorted(others.get((of, n), ()))
            failed = [f["name"] for f in bad if f["mission"] == of and f["no"] == n]
            missing_at_mast = [f for f in absent if f["mission"] == of and f["no"] == n and f["what"] == "light curve"]
            lacking.append(dict(mission=of, no=n, why=f"could not be fetched: {', '.join(failed)}" if failed else f"MAST lists {', '.join(f['name'] for f in missing_at_mast)}, but returned {missing_at_mast[0]['error']} on different days" if missing_at_mast else f"no light curve of the mission. Others have one: {', '.join(by)}"+"".join(f". Not fetched, for {x['why']}" for x in images if x["no"] == n and x["mission"] == of and not x["fetched"]) if by else "no light curve at MAST"))
        kinds = {}
        for f in good:
            if f["mission"] == of:
                kinds.setdefault(f"{f['maker']} {f['what']}"+(f" of {f['cadence_s']} s" if f["cadence_s"] else ""), set()).add(f["no"])
        notes.append(check(f"{word} of {of}", "NOT DONE" if gone else "OK", (f"{len(there)} {word} saw the star, and there is no light curve here for {spans(gone)}. " if gone else "")+("; ".join(f"{k}: {spans(v)}" for k, v in sorted(kinds.items())) or "no file")))
        skipped_k2 = {f["no"] for f in left if f["mission"] == of and f["what"] == "pixels" and f.get("why") in (NO_K2_DIP, NO_K2_SIG)}
        dark = sorted(light-{f["no"] for f in good if f["mission"] == of and f["what"] == "pixels"}-skipped_k2)
        if dark and not no_pixels:
            notes.append(check(f"pixel files of {of}", "NOT DONE", f"none for {word} {spans(dark)}"))
    odd = [f["name"] for f in good if f.get("own_checksum_wrong_in_part")]
    if odd:
        notes.append(check("checksums within the files", "DIFFERS", f"the archive sent {', '.join(odd)} twice with the same bytes, and they do not agree with the checksum that the file itself holds"))
    other = [f for f in good if f["size"] and f["bytes"] != f["size"]]
    if other:
        notes.append(check("sizes in the list of the archive", "DIFFERS", f"{len(other)} files ({other[0]['name']} ...) have another size than the archive lists. They are whole all the same: the store gave this size, and each was read from end to end"))
    if silent:
        notes.append(check("list of the files", "DIFFERS", silent))
    if took := [x for x in images if x["fetched"]]:
        whys = {}
        for x in took:
            whys.setdefault(x["why"], []).append(x["no"])
        notes.append(check("light curves from the full images", "OK", f"{len(took)} by QLP, for sectors of which the mission has none. "+". ".join(f"{spans(v)}: {k}" for k, v in whys.items())))
    if not get:
        notes.append(check("light curves", "NOT DONE", NO_LIGHT))
    notes.insert(0, check("files", "NOT DONE" if bad else "OK", f"{len(good)} of {len(files)} files, {sum(f['bytes'] for f in good)/1e6:.0f} MB, each read from end to end"))
    return dict(files=files, left_out=[{k: v for k, v in f.items() if v is not None} for f in left], not_found=lacking, full_images=images, chosen_for=asked_of(signals_())), notes


# ---- the record
def check(what, state, why, again=False):
    return dict(what=what, state=state, why=why, **(dict(again=True) if again else {}))


def identity(net, name, shelf):
    """Who the star is, from prior.py, in the form of the record. Every source that did not answer is written down."""
    w = prior.identify(name, [], net, shelf, for_light=True)
    gaia_id = lambda r: next((n.split()[-1] for n, by in w["by_source"].items() if n.startswith(f"Gaia {r} ") and f"Gaia {r}" in by), None)
    kind = lambda k: sorted(x.split()[1] for x in w["keys"] if x.startswith(k+" "))
    out = dict(name=w["name"], tic=str(w["tic"]), kic=kind("KIC"), epic=kind("EPIC"), gaia_dr4_source_id=gaia_id("DR4"), gaia_dr3_source_id=gaia_id("DR3"), ra_deg=w["ra"], dec_deg=w["dec"], pmra_mas_yr=w["pmra"], pmdec_mas_yr=w["pmdec"], epoch=w["year"],
               place_from=w.get("place_from") or w["places"][0]["by"], tess_mag=w["tmag"], planet=w["planet"], names=[dict(name=n, by=b) for n, b in w["by_source"].items()], places=w["places"],
               campaigns=[int(x) for x in re.findall(r"\d+", str(w.get("observed") or ""))])
    if w.get("related"):
        out["related"] = w["related"]
    if w.get("components"):
        out["components"] = w["components"]
    notes = [check("identity", "OK", f"{w['name']} is TIC {w['tic']}: {len(w['places'])} sources give the same place within {max((p.get('arcsec', 0) for p in w['places']), default=0):.1f} arcsec")]
    for r in ("DR4", "DR3"):
        if not gaia_id(r):
            notes.append(check(f"number in Gaia {r}", "NOT DONE", next((m for m in w["missing"] + w.get("notes", []) if m.startswith(f"Gaia {r}")), f"no verified source in Gaia {r}"), again=True))
    notes += [check("a source of names", "NOT DONE", m) for m in w["missing"] if not m.startswith("Gaia DR")]
    return out, notes


def person(record):
    """What prior.py needs to know of the star, from identity.json."""
    return dict(record, ra=record["ra_deg"], dec=record["dec_deg"], pmra=record["pmra_mas_yr"], pmdec=record["pmdec_mas_yr"], year=record["epoch"], names=[n["name"] for n in record["names"]])


ABOUT = dict(identity="The star: every name, its place and motion, and who says so.", catalogues="The rows of the star in the catalogues, as the archives sent them.", signals="Each signal of the star that somebody lists. The values are those of the first list that has them.",
             data="Light curves and pixel files of the star: where each came from, its size and checksum. The files are not copied to GitHub.")


def without_pixels(data):
    """Was a record made with the light curves alone? Then the next full call brings the pixels."""
    return any(f.get("why") == LATER for f in data.get("left_out", []))


class Record:
    """The files of one star. Each part owns its checks and its requests, so that one part can be done again without touching the others."""

    def __init__(self, folder):
        self.folder, self.lock = Path(folder), threading.Lock()
        self.files = {n: json.loads((self.folder/f"{n}.json").read_text()) if (self.folder/f"{n}.json").is_file() else {} for n in ABOUT}

    def state(self, part):
        return self.files[PART_OF[part]].get("parts", {}).get(part, {}).get("state")

    def lately(self, part):
        """Was it asked within the last hour?"""
        at = self.files[PART_OF[part]].get("parts", {}).get(part, {}).get("at")
        return bool(at) and time.time()-prior.stamp(at) < 3600

    def signals(self):
        """Every signal of the star: those of the lists, and those that only this project has."""
        p = self.folder/"own_signals.json"
        listed = self.files["signals"].get("signals") or []
        return listed+[s for s in (json.loads(p.read_text())["signals"] if p.is_file() else []) if str(s["number"]).zfill(2) not in {str(x["number"]).zfill(2) for x in listed}]

    def reuse_observations(self, memory):
        """Re-use the direct replies from this catalogue pass. Group replies
        already have their own one-day cache and product naming rules."""
        data = self.files["data"]
        if not data.get("light_deferred") or not self.lately("data"):
            return
        for q in data.get("requests", []):
            name = q.get("file", "")
            if "together_with" in q or not re.fullmatch(r"answers/observations_[0-9a-f]{8}(?:\.gz)?", name):
                continue
            try:
                body = (self.folder/name).read_bytes()
                if name.endswith(".gz"):
                    body = gzip.decompress(body)
            except (OSError, EOFError, zlib.error):
                continue
            if hashlib.sha256(body).hexdigest() == q.get("sha256"):
                memory[Net.key(q)] = {k: v for k, v in q.items() if k != "part"}, body

    def gaps(self):
        """May a light curve from the full images or a K2 pixel file be missing that is needed today? So it is in a record from the time when only the number of sectors was asked, and where a signal is new or has another period."""
        f = self.files["data"]
        if "full_images" not in f:
            return any(x.get("mission") == "TESS" and re.search(r"Others have one:.*QLP", str(x.get("why"))) for x in f.get("not_found", []))
        changed = f.get("chosen_for") != asked_of(self.signals())
        qlp_gap = not all(x["fetched"] for x in f["full_images"]) and changed
        k2_gap = any(x.get("mission") == "K2" and x.get("what") == "pixels" and x.get("why") in (NO_K2_DIP, NO_K2_SIG) for x in f.get("left_out", [])) and changed
        return qlp_gap or k2_gap

    def _carry(self, old_signals, found):
        """Preserve from_the_light edits when the underlying archive listing still matches."""
        by = {str(s["number"]).zfill(2): s for s in old_signals or () if s.get("number") and s.get("from_the_light")}
        for s in found:
            prev = by.get(str(s["number"]).zfill(2))
            if not prev:
                continue
            mended = prev["from_the_light"]
            was = mended.get("was") or {}
            if was and any(s.get(k) != v for k, v in was.items()):
                continue
            what = [k for k in mended.get("what") or () if k in was or not s.get(k)]
            if not what:
                continue
            for k in what:
                s[k] = prev[k]
            s["from_the_light"] = dict(mended, what=what)
        return found

    def again(self):
        """The signals once more from the lists that are here, by the rules of today. Writes only if something is different: what depends on the file would be worked out again."""
        f = self.files["signals"]
        if not f.get("signals") or any(k not in f for k in ("exofop", "archive")):
            return False
        old = json.dumps([s for s in f["signals"] if s.get("listed_by") != "this project"], sort_keys=True)
        found, _ = signals([x for k in ("exofop", "archive") for x in (f.get(k) or {}).get("listings", [])])
        self._carry(f["signals"], found)
        if json.dumps(found, sort_keys=True) == old:
            return False
        self.gather()
        write(self.folder/"signals.json", json.dumps(self.files["signals"], indent=1, ensure_ascii=False, allow_nan=False)+"\n")
        return True

    def held(self, part):
        """What an earlier call got for this part."""
        f = self.files[PART_OF[part]]
        return {k: f[k] for k in f.get("parts", {}).get(part, {}).get("holds", []) if k in f}

    def put(self, part, content, notes, asked, seconds, more=False):
        """more: the requests of the earlier calls stay, because something of what they got is still used."""
        name = PART_OF[part]
        with self.lock:
            f = self.files[name]
            old = f.get("parts", {}).get(part, {})
            if more:
                asked = [{k: v for k, v in q.items() if k != "part"} for q in f.get("requests", []) if q["part"] == part]+asked
            for k in old.get("holds", []):
                f.pop(k, None)
            state = "NOT DONE" if any(c["state"] == "NOT DONE" and (c.get("again") or c["what"].startswith("part ")) for c in notes) else "OK"
            parts = {**f.get("parts", {}), part: dict(state=state, at=prior.now(), seconds=round(seconds, 1), holds=sorted(content))}
            rows = lambda k, new: [x for p in PART_OF for x in ([dict(part=part, **n) for n in new] if p == part else [y for y in f.get(k, []) if y["part"] == p])]
            checks, requests = rows("checks", notes), rows("requests", asked)
            body = {k: v for k, v in f.items() if k not in ("what_this_is", "parts", "checks", "requests")}
            self.files[name] = dict(what_this_is=ABOUT[name], parts={p: parts[p] for p in PART_OF if p in parts}, checks=checks, **{**body, **content}, requests=requests)
            if name == "signals":
                self.gather()
            write(self.folder/f"{name}.json", json.dumps(self.files[name], indent=1, ensure_ascii=False, allow_nan=False)+"\n")
        return state

    def gather(self):
        """The signals from both sources of lists."""
        f = self.files["signals"]
        found, notes = signals([x for k in ("exofop", "archive") for x in (f.get(k) or {}).get("listings", [])])
        self._carry(f.get("signals"), found)
        f["checks"] = [c for c in f["checks"] if c["part"] != "signals"]+[dict(part="signals", **n) for n in notes]
        requests = f.pop("requests")
        f.update(signals=found, requests=requests)


def fetch(name, folder, again=(), large=False, say=print, send=None, shelf=None, sleep=time.sleep, no_pixels=False, catalogues=False):
    """Does every part that is not done yet, or only the parts that were asked for. Returns the record and the parts that are not done."""
    folder = Path(folder)
    begin = time.monotonic()
    folder.mkdir(parents=True, exist_ok=True)
    label = folder/"star.txt"
    if label.is_file():
        need(label.read_text().strip() == name.strip(), f"{folder} is the record of {label.read_text().strip()}, not of {name}")
    else:
        # The pipeline takes its locks before the first question: a run that was stopped in between leaves only those.
        need(all(re.fullmatch(r"\.(\w+\.)?lock", x.name) for x in folder.iterdir()), f"{folder} is not empty and no record of a star")
        write(label, name.strip()+"\n")
    record, memory, did = Record(folder), {}, {}
    if no_pixels and tuple(again) == ("data",):
        record.reuse_observations(memory)
    catalogues = catalogues and not again and not record.files["data"].get("files")
    todo = [p for p in PART_OF if (p in again if again else (record.state(p) != "OK" or p == "data" and not no_pixels and (without_pixels(record.files["data"]) or raw.gap(record.folder))) and not (p in OPTIONAL and record.lately(p)))]

    def do(part, work, more=False):
        net, start = Net(folder, send, sleep, memory), time.monotonic()
        try:
            content, notes = work(net)
        except Exception as exc:    # one part that fails must not take the others with it
            why = str(exc) if isinstance(exc, (Failed, prior.Unsure, ValueError)) else f"{type(exc).__name__}: {exc}"
            if part in OPTIONAL and record.state(part) == "NOT DONE" and not again:    # still silent. The file stays as it is, or the star would be measured again for nothing
                did[part] = "NOT DONE"
                say(f"  {part}: still no answer, {time.monotonic()-start:.1f} s · {why[:200]}")
                return
            if part == "identity" and isinstance(exc, prior.IdentityConflict):
                note = dict(check("part identity", "NOT DONE", why), identity_conflict=True)
                content = record.held(part)
                did[part] = record.put(part, content, [note], net.asked, time.monotonic()-start, bool(content))
                say(f"  identity: {why}")
                return
            content = record.held(part)    # a search that fails today does not undo that of yesterday
            if part == "data" and (catalogues or content.get("light_deferred")):
                content = {}    # neither an old negative nor a planned deferral is today's failed request
            notes = [check(f"part {part}", "NOT DONE", why+(". What an earlier call got is still here" if content else ""), again=True)]
            did[part] = record.put(part, content, notes, net.asked, time.monotonic()-start, bool(content))
        else:
            did[part] = record.put(part, content, notes, net.asked, time.monotonic()-start, more)
        say(f"  {part}: {did[part]}, {time.monotonic()-start:.1f} s · "+" · ".join(f"{c['what']}: {c['why']}" for c in notes if c["state"] != "OK" or len(notes) == 1)[:600])
    if "identity" in todo:
        if shelf is None:
            shelf = prior.Shelf()
            prior.renew(prior.Net(), shelf, 24, None, only={"nea_toi", "exofop_toi", "exofop_ctoi", "nea_ps", "nea_k2", "nea_koi"})
        do("identity", lambda net: identity(net, name, shelf))
    who = record.files["identity"]
    rest = [p for p in todo if p != "identity"]
    if not who.get("tic") or any(c.get("identity_conflict") for c in who.get("checks", ())):
        why = next(c["why"] for c in who["checks"] if c["state"] == "NOT DONE")
        for p in rest:
            did[p] = record.put(p, {}, [check(f"part {p}", "NOT DONE", f"it is not known which star this is: {why}", again=True)], [], 0)
    else:
        who = person(who)
        if catalogues:
            do("data", lambda net: probe(net, who))
            rest = [p for p in rest if p != "data"] if record.files["data"].get("light_deferred") else []
        together.prepare(record, memory, rest, again, SPECTRA, prior)
        was = {p: {} if again else record.held(p).get(p) or {} for p in ("gaia_dr4", "gaia_dr3")}
        works = dict(gaia_dr4=lambda n: gaia_part(n, who, "dr4", was["gaia_dr4"]), gaia_dr3=lambda n: gaia_part(n, who, "dr3", was["gaia_dr3"]), tic=lambda n: tic_part(n, who), bright=lambda n: bright_part(n, who), infrared=lambda n: infrared_part(n, who), dust=lambda n: dust_part(n, who), dust_3d=lambda n: dust_3d_part(n, who), spectra=lambda n: spectra_part(n, who),
                     exofop=lambda n: exofop_part(n, who), archive=lambda n: archive_part(n, who), data=lambda n: data_part(n, who, record.files["data"], large, say, sleep, signals_, no_pixels))
        jobs = {}

        def signals_():
            """Which sectors are needed hangs on the signals, so the files wait until the lists have answered."""
            wait([jobs[p] for p in ("exofop", "archive") if p in jobs])
            with record.lock:
                return record.signals()
        with ThreadPoolExecutor(len(works)) as pool:
            for p in sorted(rest, key=lambda p: PART_OF[p] != "signals"):
                jobs[p] = pool.submit(do, p, works[p], bool(was.get(p)))
        for j in jobs.values():
            j.result()
    if record.again():
        say("  signals: gathered again from the lists that are here, by the rules of today")
    if not again and "data" not in did and who.get("tic") and record.gaps():
        do("data", works["data"])
    open_ = [p for p in PART_OF if record.state(p) != "OK" and p not in OPTIONAL]
    if catalogues:
        if record.files["data"].get("light_deferred"):
            open_.remove("data")
        elif record.files["data"].get("no_usable_observations"):
            open_ = [p for p in open_ if p == "identity"]
    if did:
        version = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
        with open(folder/"log.txt", "a") as f:
            result = "NOT DONE "+" ".join(open_) if open_ else "all done"
            if catalogues and not open_:
                result = DEFERRED if record.files["data"].get("light_deferred") else NO_LIGHT
            f.write(f"{prior.now()} fetch {version} {time.monotonic()-begin:.0f} s, did {' '.join(did)}: {result}\n")
    return record, open_


def k2_pixels(folder, signals=None, say=print, send=None, sleep=time.sleep):
    """Fetch K2 target pixel files on demand, only for campaigns where a dip of a listed K2 signal lies.
    Updates data.json with each fetched file's size and SHA-256 hash. Returns the newly fetched entries."""
    folder = Path(folder)
    record = Record(folder)
    who_raw = record.files["identity"]
    if not who_raw.get("epic"):
        return []
    who = person(who_raw)
    data = record.files["data"]
    sigs = list(signals) if signals is not None else record.signals()
    if not sigs:
        return []
    spans_k2 = {}
    for f in data.get("files", []):
        if f.get("mission") == "K2" and f.get("what") == "light curve" and not f.get("error"):
            no = f["no"]
            sp = _k2_span(folder/"data"/f["name"])
            if sp:
                old_sp = spans_k2.get(no)
                spans_k2[no] = (min(old_sp[0], sp[0]), max(old_sp[1], sp[1])) if old_sp else sp
            else:
                spans_k2.setdefault(no, None)
    if not spans_k2:
        return []
    asked = asked_of(sigs)
    need_c = k2_dip_campaigns(asked, spans_k2)
    have_c = {f["no"] for f in data.get("files", []) if f.get("mission") == "K2" and f.get("what") == "pixels" and not f.get("error") and f.get("sha256") and (folder/"data"/f["name"]).is_file()}
    missing = sorted(set(need_c) - have_c)
    if not missing:
        return []
    left_map = {f["no"]: dict(f) for f in data.get("left_out", []) if f.get("mission") == "K2" and f.get("what") == "pixels" and f.get("cadence_s") not in (20, 59) and f.get("uri")}
    to_get = [left_map[no] for no in missing if no in left_map]
    still = [no for no in missing if no not in left_map]
    net = Net(folder, send, sleep, {})
    if still:
        seen = {}
        for kind, a in asks_of(who):
            if kind != "K2":
                continue
            for r in mast(net, "Mast.Caom.Filtered", "observations", columns="*", filters=[dict(paramName=k, values=v) for k, v in a.items()]):
                if (r.get("provenance_name") or "") == "K2" and not re.search(r"dvt|dv_", str(r["obs_id"])):
                    seen[str(r["obsid"])] = r
        ids = sorted(seen)
        rows = []
        if ids:
            try:
                rows = mast(net, "Mast.Caom.Products", "products", tries=1, patience=60, obsid=",".join(ids))
            except Failed:
                rows = [dict(productFilename=u.rsplit("/", 1)[1], dataURI=u) for j in ids for u in by_rule(seen[j])]
        found = {}
        for r in rows:
            k = known(r.get("productFilename") or "", who)
            if k and k["mission"] == "K2" and k["what"] == "pixels" and k["cadence_s"] not in (20, 59) and k["no"] in still:
                found[k["no"]] = dict(k, uri=r["dataURI"], size=int(r["size"]) if r.get("size") else None)
        to_get.extend(found[no] for no in still if no in found)
    if not to_get:
        return []
    room = shutil.disk_usage(folder).free
    size = sum(f.get("size") or 0 for f in to_get if not (folder/"data"/f["name"]).is_file())
    if room < 1.1*size+1e9:
        raise Failed(f"{size/1e9:.1f} GB are to be fetched and only {room/1e9:.1f} GB are free")
    say(f"  k2_pixels: {len(to_get)} file(s) for campaign(s) {', '.join(str(f['no']) for f in to_get)}")
    before = {f["name"]: f for f in [*(data.get("left_out") or []), *(data.get("files") or [])] if f.get("name")}
    gate = threading.Semaphore(min(SIDE, 2))
    fetched = [bring_file({k: v for k, v in f.items() if k != "why"}, folder, who, gate, before.get(f["name"]), sleep) for f in to_get]
    good = [f for f in fetched if not f.get("error")]
    if not fetched:
        return []
    got_names = {f["name"] for f in fetched}
    files_new = [f for f in data.get("files", []) if f.get("name") not in got_names] + fetched
    left_new = [f for f in data.get("left_out", []) if f.get("name") not in {f["name"] for f in good}]
    ok_all = [f for f in files_new if not f.get("error")]
    bad_all = [f for f in files_new if f.get("error")]
    checks = [c for c in data.get("checks", []) if c.get("part") != "data" or c.get("what") not in ("files", "pixel files of K2")]
    checks.insert(0, dict(part="data", **check("files", "NOT DONE" if bad_all else "OK", f"{len(ok_all)} of {len(files_new)} files, {sum(f.get('bytes') or 0 for f in ok_all)/1e6:.0f} MB, each read from end to end")))
    for f in fetched:
        if f.get("error"):
            checks.append(dict(part="data", **check(f"file {f['name']}", "NOT DONE", f["error"], again=True)))
    data["files"] = files_new
    data["left_out"] = left_new
    data["chosen_for"] = asked
    data["checks"] = checks
    if net.asked:
        data["requests"] = list(data.get("requests") or []) + [dict(part="data", **q) for q in net.asked]
    write(folder/"data.json", json.dumps(data, indent=1, ensure_ascii=False, allow_nan=False)+"\n")
    return good


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("star", help="a name: TOI-1234, TOI-1234.01, TIC 1234, KOI-1234.01, KIC 1234, EPIC 1234 ...")
    ap.add_argument("record", type=Path, help="the folder of the record. If it is there already, only what is not done is done")
    ap.add_argument("--again", nargs="+", default=[], choices=list(PART_OF), metavar="PART", help="do only these parts, and do them anew: "+" ".join(PART_OF))
    ap.add_argument("--catalogues", action="store_true", help="check MAST observations and get the catalogues before asking for light files")
    ap.add_argument("--light", action="store_true", help="light curves without pixel files. The next call without this word brings those")
    ap.add_argument("--large", action="store_true", help="also pixel files of 20 seconds (TESS) and one minute (Kepler), about 300 MB for each sector")
    ap.add_argument("--k2-pixels", action="store_true", help="fetch K2 target pixel files on demand, only for campaigns where a dip of a listed signal lies")
    args = ap.parse_args(argv)
    begin = time.monotonic()
    if args.k2_pixels:
        try:
            got = k2_pixels(args.record, say=lambda *a: print(*a, flush=True))
        except (ValueError, Failed) as exc:
            print("HOLD", exc)
            return 2
        print(f"{args.record}: fetched {len(got)} K2 pixel file(s), {time.monotonic()-begin:.0f} s")
        return 0
    try:
        record, open_ = fetch(args.star, args.record, args.again, args.large, say=lambda *a: print(*a, flush=True), no_pixels=args.light, catalogues=args.catalogues)
    except ValueError as exc:
        print("HOLD", exc)
        return 2
    for s in record.files["signals"].get("signals", []):
        print(f"signal {s['number']} {s['name']}: "+", ".join(f"{k} {s['values'][k]['value']:.13g} {s['values'][k]['unit']}" if (s.get("values") or {}).get(k) else f"no {k}" for k in ("period", "epoch", "duration", "depth")))
    if args.catalogues and not open_:
        data = record.files["data"]
        print(f"{args.record}: {DEFERRED if data.get('light_deferred') else NO_LIGHT if data.get('no_usable_observations') else 'kept files'}")
        return 0
    print(f"{args.record}: {'complete' if not open_ else 'NOT DONE: '+', '.join(open_)+'. The same call tries these again'}, {time.monotonic()-begin:.0f} s")
    return 1 if open_ else 0


if __name__ == "__main__":
    raise SystemExit(main())
