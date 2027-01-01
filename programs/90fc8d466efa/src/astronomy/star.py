"""Works out the star of a planet again from its saved catalogue rows. One fixed program for every star.

It only reads what the analysis saved: the rows of Gaia DR4 and DR3, the TESS catalogue with 2MASS, and the spectra that ExoFOP or a paper lists.
It works out distance, dust, luminosity, temperature, radius, mass and density, and says to each value that the analysis adopted OK, DIFFERS or
NOT DONE with the reason. Which equation of which paper a number is from stands beside it, and each was compared with the paper.

How the errors are made. Everything uncertain is drawn once per sample and used wherever it is needed. So the temperature and the radius of a
sample belong to the same light, and nothing is counted twice. The limits of Tayar et al. (2022) are drawn once, at the end, for temperature and
light. The radius then has theirs by itself.

Two kinds of stars. FGK stars: Ks or G with a bolometric correction, whichever gives the smaller error, the other one as a check. The temperature
is the mean of the spectra and of the colours, or of the colours alone. Late K and M dwarfs (absolute Ks fainter than 4.6): the relations of Mann et al.
"""
import argparse
import collections
import csv
import functools
import json
import math
from pathlib import Path
import random
import re
import statistics
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import companion_numbers
if (HERE.parent/"autolab"/"core.py").is_file():
    sys.path.insert(0, str(HERE.parent/"autolab"))
    from core import need
else:    # the copy in the archive of a paper stands alone
    def need(condition, reason):
        if not condition:
            raise ValueError(reason)

SKIP = r"(?i)posctrl|triceratops|trilegal|contrast_curves|chain|openalex|zenodo|github|arxiv|crossref|skydex|field_pma|completeness|expected_|__pycache__|(?:^|/)uploads(?:/|$)"
OTHERS = r"(?i)neigh|compan|\bcc\b|rival|nearby|within_|field|secondary|binary_c|posctrl|calib|bright_window|benchmark|control|stars\[|cone"


def number(v):
    """A number, also where it was saved as text. Catalogues say NaN or nothing for a missing value, and some say 1e20."""
    if isinstance(v, bool) or v is None:
        return None
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) and abs(v) < 1e19 else None


def dicts(o, at=""):
    """Every table row and every group of values in a file, with its place."""
    if isinstance(o, dict):
        yield at, o
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                yield from dicts(v, f"{at}.{k}" if at else str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, (dict, list)):
                yield from dicts(v, f"{at}[{i}]")


@functools.lru_cache(maxsize=None)
def useful(key):
    """Can a value of this name have to do with the star? Most rows of an analysis are light curves and trials."""
    return bool(re.search(r"(?i)source_?id|gaia|^tic|teff|t_eff|mag$|_mag|parallax|plx|dist|ruwe|a_?v(?:_|$)|e_?b_?v|rad|^r_?s|r_?star|mass|m_?star|^m_?s|lum|l_?star|rho|logg|insol|teq|t_eq|s_(?:p|inc|eff)|rot|period|sin_?i|magnitudes|non_single|^(?:g|bp|rp|kepid|ra)$", key))


def load(folder, unread=None):
    """All rows of the JSON and CSV files that can hold a catalogue: (file, place, row)."""
    out = []
    for p in sorted(folder.rglob("*")):
        name = str(p.relative_to(folder))
        if p.suffix not in (".json", ".csv") or re.search(SKIP, name) or not p.is_file() or p.stat().st_size > 6e6:
            continue
        try:
            if p.suffix == ".json":
                out += [(name, at, d) for at, d in dicts(json.loads(p.read_text(errors="replace"))) if any(useful(str(k)) for k in d)]
            else:
                with p.open(newline="", errors="replace") as f:
                    out += [(name, f"[{i}]", r) for i, r in enumerate(csv.DictReader(line for line in f if not line.startswith("#"))) if i < 5000]
        except (ValueError, csv.Error, RecursionError) as exc:
            if unread is not None:
                unread.append(f"{name} ({type(exc).__name__})")
    return out


# ---------------------------------------------------------------- what the catalogues say

GAIA = dict(    # name here: the names it has in the archive, and those that the analyses gave it
    g="phot_g_mean_mag g_mag gmag g", bp="phot_bp_mean_mag bp_mag bpmag bp", rp="phot_rp_mean_mag rp_mag rpmag rp", colour="bp_rp bprp", plx="parallax parallax_mas parallaxmas parallax_raw_mas plx_mas",
    plx_err="parallax_error parallax_error_mas parallax_err_mas parallaxerrmas parallax_err_formal_mas", bias="tentative_parallax_bias tentative_parallax_bias_mas parallax_bias_mas",
    ruwe="ruwe", noise="astrometric_excess_noise astrometricexcessnoise", nss="non_single_star", sb2="rv_assumed_sb2 rvassumedsb2", lines="fraction_double_lined fractiondoublelined", rv_p="rv_chisq_pvalue rvchisqpvalue",
    rv_gof="rv_renormalised_gof rvrenormalisedgof", rv_n="rv_nb_transits rvnbtransits", rv_amp="rv_amplitude_robust rvamplituderobustkms", template="rv_template_teff", vbroad="vbroad", vbroad_err="vbroad_error", duplicated="duplicated_source",
    av="av_gspphot", feh="mh_gspphot feh_gspphot", logg="logg_gspphot", teff="teff_gspphot", turn="best_rotation_period", turn_err="best_rotation_period_error", unreliable="unreliable_astrometry", bc="bc_flame", tc="teff_gspphot", ra="ra", dec="dec", lat="ecl_lat", nu="nu_eff_used_in_astrometry")
GAIA = {k: v.split() for k, v in GAIA.items()}
TRUTH = {"true": 1., "false": 0.}


def truth(v):
    return TRUTH.get(str(v).strip().lower(), number(v))


def target_id(rows):
    """The Gaia number of the star. The files name it far more often than any neighbour."""
    seen = collections.Counter(str(v) for name, at, d in rows for k, v in d.items() if re.search(r"(?i)source_?id$|^gaia(_?dr[34])?(_id)?$", str(k)) and str(v).isdigit() and len(str(v)) > 14 and not re.search(OTHERS, f"{at} {name} {k}"))
    return seen.most_common(1)[0][0] if seen else None


def digits(v):
    return len(re.sub(r"(?i)e.*|[^0-9]", "", str(v)).lstrip("0"))


def gaia(rows, who):
    """The values of the star in each release. A number that was rounded on the way loses against the full one."""
    out = {"DR4": {}, "DR3": {}}
    for name, at, d in rows:
        low = {str(k).lower(): v for k, v in d.items()}
        ids = {str(low[k]) for k in ("source_id", "sourceid", "gaia_dr4_source_id", "gaia_dr3_source_id", "gaia_source_id") if low.get(k) not in (None, "")}
        own = who in ids
        if ids and not own or not ids and (re.search(OTHERS, f"{at} {name}") or not re.search(r"(?i)gaia|dr[34]", f"{at} {name}")):
            continue
        epoch, place = number(low.get("ref_epoch")), f"{at} {name}"
        # The row itself says its release, or its place does. A place that names both, or none, only counts where nothing better is saved.
        three, four = ((epoch == e or k in low or any(re.search(f"(?i){r}", w) for w in (at, name)) and not any(re.search(f"(?i){q}", w) for w in ((at,) if re.search("(?i)dr[34]", at) else (name,)))) for e, k, r, q in ((2016, "phot_bp_rp_excess_factor", "dr3", "dr4"), (2017.5, "tentative_parallax_bias", "dr4", "dr3")))
        release, sure = "DR3" if three and not four else "DR4", three != four
        side = re.search(r"(?i)nss|pair|orbit|vari_|var_|epoch", at)    # tables of Gaia with their own solution, which is not the one of the star
        for what, names in GAIA.items():
            if side and what not in ("turn", "turn_err"):
                continue
            for k in names:
                v = truth(low.get(k))
                if v is None or what == "g" and k == "g" and "bp" not in low:
                    continue
                old = out[release].get(what)
                rank = (own, sure, digits(low[k]))
                if old is None or rank > old["rank"]:
                    out[release][what] = dict(value=v, text=str(low[k]), own=own, rank=rank, place=f"{name} {at}")
    return out


BANDS = dict(v="V", j="J", h="H", ks="K", g_sdss="g", r="r", i="i", tmag="TESS")
TIC_NAMES = dict(v="vmag", j="jmag", h="hmag", ks="kmag", r="rmag", tmag="tmag")


def tic_id(rows):
    seen = collections.Counter(str(v) for name, at, d in rows for k, v in d.items() if str(k).lower() in ("tic", "tic_id") and str(v).isdigit() and not at.count(".") and not re.search(OTHERS, f"{at} {name}"))
    return seen.most_common(1)[0][0] if seen else None


def is_star(low, at, places, ids, ra, dec):
    """Is this row of a list the star itself? A list around a place, or of a whole paper, holds others too."""
    if not re.search(r"\[\d+\](?:\.\w+)?$", at):
        return True
    if any(str(v) in ids for v in low.values()):
        return True
    x, y = (next((number(low[k]) for k in names if number(low.get(k)) is not None), None) for names in (("ra", "raj2000", "_ra", "ra_icrs", "_raj2000", "radeg"), ("dec", "dej2000", "_de", "de_icrs", "_dej2000", "dedeg", "decj2000")))
    if None not in (x, y, ra, dec):
        return 3600*math.hypot(((x-ra+180) % 360-180)*math.cos(math.radians(dec)), y-dec) < 2.5
    head, i = re.match(r"(.*)\[(\d+)\][^\[]*$", at).groups()
    return i == "0" and f"{head}[1]" not in places


def catalogue(rows, tic, who="", ra=None, dec=None):
    """Magnitudes and reddening of the TESS catalogue, from its own row or from ExoFOP, and the spectra that ExoFOP lists."""
    mags, dust, spectra, others, seen = {}, [], [], [], set()
    places = collections.defaultdict(set)
    for name, at, _ in rows:
        places[name].add(re.sub(r"(\]).[^\[]*$", r"\1", at))
    for name, at, d in rows:
        low = {str(k).lower(): v for k, v in d.items()}
        star = str(next((low[k] for k in ("tic", "tic_id", "ticid", "id") if low.get(k) not in (None, "")), ""))
        if star == tic or not star.isdigit() and re.search(r"tic_?v?8|tic82", at.lower()) and not re.search(OTHERS+r"|\[[1-9]", at):
            for what, k in TIC_NAMES.items():
                v, e = number(low.get(k)), number(low.get("e_"+k))
                if e and e > 9:    # 9.998 and 9.999 are no errors: 2MASS could not say how good the magnitude is (quality F). TIC 293689267 ended the program with it
                    continue
                if v and v > -2 and (what not in mags or digits(low[k]) > digits(mags[what]["text"])):
                    mags[what] = dict(value=v, err=e if e and e > 0 else mags.get(what, {}).get("err"), text=str(low[k]), place=f"{name} {at}")
            v = number(low.get("ebv"))
            if v is not None:
                down, up = (abs(number(low.get(k)) or 0) for k in ("eneg_ebv", "epos_ebv"))
                dust.append(dict(kind="tic", av=3.1*v, err=3.1*max(down, up, number(low.get("e_ebv")) or 0), flag=str(low.get("ebvflag", "")), place=f"{name} {at}.ebv"))
        if isinstance(d.get("magnitudes"), list) and str((d.get("basic_info") or {}).get("tic_id", tic)) == tic:
            for m in d["magnitudes"]:
                what = next((k for k, b in BANDS.items() if isinstance(m, dict) and m.get("band") == b), None)
                v = number(m.get("value")) if what else None
                e = number(m.get("value_e")) if what else None
                if v and not (e or 0) > 9 and (what not in mags or mags[what]["err"] is None):
                    mags[what] = dict(value=v, err=e if e and e > 0 else None, text=str(m["value"]), place=f"{name} magnitudes {m['band']}")
            for i, s in enumerate(d.get("stellar_parameters") or []):
                if isinstance(s, dict) and number(s.get("teff")) and s.get("tel") and s.get("inst"):
                    one = dict(teff=number(s["teff"]), teff_err=number(s.get("teff_e")), logg=number(s.get("logg")), logg_err=number(s.get("logg_e")), feh=number(s.get("met")), feh_err=number(s.get("met_e")), vsini=number(s.get("vsini")), vsini_err=number(s.get("vsini_e")),
                               rv=number(s.get("rv")), rv_err=number(s.get("rv_e")), time=number(s.get("otime")), instrument=s["inst"], place=f"{name} stellar_parameters[{i}]")
                    mark = (one["instrument"], one["teff"], one["logg"], one["vsini"], one["rv"])
                    if mark not in seen:
                        seen.add(mark)
                        spectra.append(one)
        elif number(low.get("teff", low.get("teff_k"))) and re.search(SPECTRA, f"{at} {low.get('instrument', '')}") and not re.search(r"(?i)exofop_|gaia|dr[234]|gsp|template|stellar_parameters\[|mean|combin|consensus|adopt", f"{at.split('.')[-1]}"+("" if "stellar_parameters[" not in at else "exofop_")) and is_star(low, at, places[name], {who, tic}, ra, dec):
            name_ = re.search(SPECTRA, f"{at} {low.get('instrument', '')}")[0].upper()
            pick = lambda *k: next((number(low[x]) for x in k if number(low.get(x)) is not None), None)
            others.append(dict(teff=pick("teff", "teff_k"), teff_err=pick("teff_err", "teff_err_k", "e_teff", "teff_e"), logg=pick("logg", "logg_cgs"), logg_err=pick("logg_err", "e_logg", "logg_e"), feh=pick("feh", "met", "mh", "fe_h", "feh_dex", "m_h"), feh_err=pick("feh_err", "e_feh", "met_e", "feh_err_dex"),
                               vsini=pick("vsini", "vsini_kms"), vsini_err=pick("vsini_err", "vsini_err_kms", "vsini_e"), rv=None, rv_err=None, time=None, instrument=name_, place=f"{name} {at}"))
    # What the analysis wrote down from spectra only counts where ExoFOP has none: it is mostly the same spectrum.
    others = [x for i, x in enumerate(others) if not any(x["teff"] == y["teff"] for y in others[:i])]
    if not spectra and not others:    # only the mean that the analysis made of its spectra
        for name, at, d in rows:
            if re.search(r"(?i)spectroscopic_consensus$|spectroscop\w*_mean$|spectroscopy_adopted$", at) and number(d.get("teff_adopted_k", d.get("teff_k"))):
                v = lambda *k: next((number(d[x]) for x in k if number(d.get(x)) is not None), None)
                others = [dict(teff=v("teff_adopted_k", "teff_k"), teff_err=v("teff_err_k"), logg=v("logg_adopted_cgs", "logg"), logg_err=v("logg_err_cgs", "logg_err"), feh=v("feh_adopted_dex", "feh"), feh_err=v("feh_err_dex", "feh_err"), vsini=None, vsini_err=None, rv=None, rv_err=None, time=None, instrument="spectra of the analysis", place=f"{name} {at}")]
                break
    return mags, dust, spectra or others


SPECTRA = r"(?i)tres|nres|chiron|feros|harps|hires|specmatch|\bspc|mcdonald|\bkea\b|cks|lamost|apogee|galah|recon_spec"


def dust_of(rows, who):
    """What was saved about the dust: all of it on this line of sight, and maps in three dimensions. The formula of host_astro_v24 is no map."""
    out = []
    for name, at, d in rows:
        if re.search(OTHERS, f"{at} {name}"):
            continue
        low = {str(k).lower(): v for k, v in d.items()}
        model = " ".join(str(v) for k, v in low.items() if isinstance(v, str))
        for k, v in low.items():
            v = number(v)
            if v is None or v < 0 or v > 60 or re.search(r"err|sig|unc|frac|lower|upper(?!_bound)|deprecated", k):
                continue
            ebv, words = "ebv" in k or "e_bv" in k or "e_b_v" in k, f"{at}.{k}".lower()
            if not ebv and not re.search(r"(?:^|_)a_?v(?:_|$)", k):
                continue
            av = v*3.1 if ebv else v
            if re.search(r"sf11|sandf|schlafly|av_inf|ebv_inf|sfd_total", words) and not re.search(r"3d_adopted|sfd98", k):
                out.append(dict(kind="total", av=av, err=None, flag="", place=f"{name} {at}.{k}"))
            elif re.search(r"bayestar|green19|lallement|edenhofer|vergely|stilism|direct_3d_dust_query", words+" "+(model.lower() if "direct_3d" in model else "")):
                out.append(dict(kind="map", av=av, err=None, flag="", place=f"{name} {at}.{k}"))
    return out


# ---------------------------------------------------------------- what the analysis adopted

HOME = r"(?i)adopt|host_?star|host_?astro|canonical_host|host_?prior|stellar_prior|stellar_param|host_?param|host_?stellar|host_summary|key_physical|primary_a\b"
NOT_HOME = r"(?i)exofop|stellar_parameters\[|tic|compar|liter|cross|gspphot|flame|floor|breakdown|detail|deprecated|pre_remed|neigh|compan|catalog(?!s\.adopted)|check|sensitiv|limb|_ld\b|claret|dust|extinction_3d|spectro|pm13|torres|berger|unfit|alternat|run_[ab]|tres|nres|chiron|recon"
OWN = dict(teff=r"t_?eff(?:_adopted)?(?:_k)?(?:_adopted)?|teff_star(?:_k)?", radius=r"(?:r|radius|rad)_?(?:s|star|host)?(?:_adopted)?(?:_?rsun|_solar)?(?:_adopted)?", mass=r"(?:m|mass)_?(?:s|star|host)?(?:_adopted)?(?:_?msun|_solar)?(?:_adopted)?",
           lum=r"(?:l|lum|luminosity)_?(?:s|star|bol|host)?(?:_adopted)?(?:_?lsun)?(?:_adopted)?", rho=r"rho_?(?:s|star|host)?(?:_adopted)?(?:_(?:cgs|g_?cm3|gcc|g_cm_3|solar|rhosun|rho_sun))?(?:_derived)?", logg=r"logg(?:_derived|_adopted)?(?:_cgs)?", feh=r"(?:feh|fe_h|met|mh|m_h)(?:_adopted)?(?:_dex)?",
           av=r"a_?v(?:_adopted)?(?:_mag)?(?:_adopted)?", dist=r"(?:distance|dist|d)(?:_adopted|_corr(?:ected)?|_bias_corrected)?_?pc(?:_adopted|_corr(?:ected)?)?", plx=r"(?:parallax|plx)(?:_bias|_zp)?_?corr(?:ected)?(?:_mas)?|(?:parallax|plx)_adopted(?:_mas)?", vsini=r"v_?sin_?i(?:_kms|_km_s)?", turn=r"(?:p_?rot|rotation_period)(?:_d|_days)?(?:_adopted)?")
WRONG = r"err|sig|unc|floor|frac|lower|upper|min|max|formal|spec|prior_from"


def error_of(low, key, base):
    """The full error that stands beside a value. A formal one only counts where there is no other, and is called so."""
    stem = re.sub(r"_?(?:adopted|k|rsun|msun|lsun|cgs|kms|mag|pc|mas|dex|g_?cm3|gcc|derived|solar|d|days)(?=_|$)", "", key)
    some = []
    for k, v in low.items():
        if not re.search(r"err|sig|unc|(?:^|_)e_", k) or re.search(r"floor|frac|pct|percent|ppm|reason|method|source", k):
            continue
        bare = re.sub(r"_?(?:adopted|total|tot|formal|stat|sys|tayar22|tayar|errors?|err|sigma|sig|unc(?:ertainty)?|plus|minus|hi|lo|1sig|k|rsun|msun|lsun|cgs|kms|mag|pc|mas|dex|g_?cm3|gcc|derived|solar|d|days)(?=_|$)", "", re.sub(r"^e_", "", k)).strip("_")
        n = number(v) if not isinstance(v, (list, tuple)) else max((abs(number(x) or 0) for x in v), default=None)
        if n and bare == stem.strip("_"):
            some.append((bool(re.search(r"formal|stat", k)), -abs(n), k))
    if not some:
        return None, False
    some.sort()
    return -some[0][1], some[0][0]


def adopted(rows):
    """Every group of values that the analysis calls the star it used: (file, place, {what: (value, error, formal only?)})."""
    out = []
    for name, at, d in rows:
        words = f"{at}"
        if "/" in name or not re.search(HOME, words) or re.search(NOT_HOME, words) or re.search(r"(?i)exofop|gate0|receipt|stage2_seed", name):
            continue
        low = {str(k).lower(): v for k, v in d.items()}
        got = {}
        for what, pattern in OWN.items():
            for k, v in low.items():
                if not re.fullmatch(pattern, k) or re.search(WRONG, k):
                    continue
                e, formal = None, False
                if isinstance(v, dict):
                    e = next((number(v[x]) for x in ("adopted_err", "err_adopted", "err_total", "total_err", "tayar22_total_err", "tayar22_err", "err", "error", "sigma", "err_plus", "unc", "std", "stat_err", "formal_err") if number(v.get(x))), None)
                    v = next((number(v[x]) for x in ("value", "adopted", "median", "val") if number(v.get(x)) is not None), None)
                elif isinstance(v, list) and len(v) in (2, 3):
                    v, e = number(v[0]), number(v[1])
                else:
                    v = number(v)
                    e, formal = error_of(low, k, what)
                if v is None:
                    continue
                if what == "rho" and re.search(r"solar|rhosun|rho_sun", k):
                    v, e = v*SUN_DENSITY, e and e*SUN_DENSITY
                got.setdefault(what, (v, e, formal))
        if "teff" in got and not 2000 < got["teff"][0] < 60000 or "radius" in got and not .05 < got["radius"][0] < 100:
            continue
        if len(got) > 1 or "dist" in got or "av" in got:
            out.append((name, at, got))
    rank = lambda g: (not re.search(r"(?i)adopt", g[1]), not g[0].startswith("step1"), "master" in g[0], g[1].count("."), -len(g[2]))
    out.sort(key=rank)
    if out and "av" not in out[0][2]:    # the dust mostly stands in a group of its own
        for name, at, d in rows:
            if "/" in name or re.search(OTHERS+r"|exofop|gate0|receipt", name) or not re.search(HOME+r"|^extinction", at) or re.search(r"(?i)crosscheck|cross_check|liter|compar|dust_3d|deprecated|companion|sensitiv|tic|total|irsa|sandf", at):
                continue
            low = {str(k).lower(): v for k, v in d.items()}
            k = next((k for k in low if re.fullmatch(r"a_?v(?:_mag|_adopted|_adopted_mag|_mag_adopted|_used)?" if not re.search(r"inputs$", at) else r"a_?v(?:_gspphot|_adopted)?(?:_mag)?", k) and number(low[k]) is not None), None)
            if k:
                out[0][2]["av"] = (number(low[k]), error_of(low, k, "av")[0], False)
                break
    return out


# ---------------------------------------------------------------- the relations

TSUN, MBOL_SUN = 5772., 4.74      # IAU 2015 resolutions B3 and B2 (arXiv:1510.06262: absolute bolometric magnitude zero at 3.0128e28 W, so 3.828e26 W is 4.74)
GM_SUN, RSUN = 1.3271244e20, 6.957e8
SUN_DENSITY = 3*1.98841e30/(4*math.pi*RSUN**3)/1000     # g/cm3
SUN_LOGG = math.log10(100*GM_SUN/RSUN**2)
FLOOR = dict(teff=.020, light=.024, radius=.042, mass=.05)    # Tayar et al. (2022), sections 2.1 to 2.3 and 3: temperature, bolometric flux, radius, mass

# Andrae et al. (2018), table 4: BC_G(T) = sum of a_i (T-5772)^i, for 4000 to 8000 K, and its scatter with log g.
BC_G = (6.000e-2, 6.731e-5, -6.647e-8, 2.859e-11, -7.197e-15)
BC_G_SCATTER = (2.634e-2, 2.438e-5, -1.129e-9, -6.722e-12, 1.635e-15)
# The zero point for the magnitudes of Gaia EDR3 and DR3: Casagrande et al. (2021), note to table C1, give the Sun M_G = 4.665, so 4.74-4.665 = 0.075 in place of 0.060.
# Creevey et al. (2022), section 4 on bolometric corrections: +0.08 for the Sun, good to 0.015.
BC_G_ZERO, BC_G_ZERO_ERR = .015, .015
# Pecaut & Mamajek (2013), table 4 in appendix C, dwarfs from F0 to K7: temperature, BC_V, V-Ks. BC_Ks = BC_V + (V-Ks).
# Only the shape is taken. The zero point is the Sun of Casagrande et al. (2021), table C1: M_Ks = 4.665-1.383 = 3.282, so BC_Ks = 1.458. The table itself
# gives 1.437 for the Sun, once its own M_bol of 4.7554 is brought to 4.74. In 120 stars the light from Ks was 3 % more than that from G with it.
PM13 = ((7200, -.01, .732), (7030, -.01, .828), (6810, -.02, .925), (6720, -.03, .961), (6640, -.04, 1.017), (6510, -.04, 1.079), (6340, -.05, 1.185), (6240, -.06, 1.244), (6150, -.07, 1.290), (6040, -.08, 1.340), (5920, -.09, 1.421), (5880, -.10, 1.458),
        (5770, -.11, 1.564), (5720, -.12, 1.590), (5680, -.13, 1.621), (5660, -.13, 1.635), (5590, -.15, 1.691), (5530, -.16, 1.712), (5490, -.17, 1.768), (5340, -.21, 1.861), (5280, -.22, 1.953), (5170, -.26, 2.034), (5040, -.29, 2.155), (4840, -.41, 2.410), (4620, -.55, 2.733), (4450, -.67, 2.835), (4200, -.86, 3.190), (4050, -1.00, 3.407))
BC_K_SUN = 1.458
BC_K_ERR = lambda t: .03 if t > 4900 else .05    # they give no error for the table. These are about its unevenness from type to type, which is larger for cool stars; the light from G and from Ks agrees as well as that in 120 stars
# Casagrande et al. (2021), table A1 (Gaia EDR3) for equation 1: a0 ... a14; range of colour for dwarfs from table 2; scatter in K, the larger of the two.
COLOURS = {"BP-RP": ((7981, -4138.3457, 1264.9366, -130.4388, 0, 285.8393, -324.2196, 106.8511, -4.9825, 0, 4.5138, -203.7774, 126.6981, -14.7442, 40.7376), (.20, 2.00), 64),
           "G-Ks": ((8032, -1815.3523, 0, 70.7201, -1.7309, 252.9647, -342.0817, 161.3031, -26.7714, 0, -120.1133, 42.6723, 0, 0, 10.0433), (.20, 2.80), 31)}
COLOUR_ZERO = 20.    # K, the zero point of their temperatures (appendix C)
# The same, table B1, Gaia EDR3, extinction law of Cardelli et al. and O'Donnell with R_V = 3.1: A = E(B-V) (b0 + b1 c + b2 c^2 + b3 c^3), c = (BP-RP) without dust.
DUST = dict(g=(3.071, -.511, .058, 0), bp=(3.526, -.168, -.170, .060), rp=(2.062, -.072, 0, 0), j=(.899, 0, 0, 0), h=(.567, 0, 0, 0), ks=(.366, 0, 0, 0), v=(3.1, 0, 0, 0))
# Gaia DR4 magnitudes are fainter than those of DR3 by this much: a + b (BP-RP). Measured here on 63, 29 and 33 stars that have both in the saved rows, scatter 0.002 mag.
# The relations above are for EDR3 = DR3.
DR4_SHIFT = dict(g=(.0082, .0075), bp=(.0139, -.0018), rp=(.0102, -.0044))
# Torres, Andersen & Gimenez (2010), table 1 and the equations above it. X = log T - 4.1. Scatter 0.027 in log M, 0.014 in log R; above 0.6 solar masses.
TORRES_M, TORRES_M_ERR = (1.5689, 1.3787, .4243, 1.139, -.1425, .01969, .1010), .027
# It gives the Sun 1.045. The correction of Santos et al. (2013), equation 1, was measured on our dwarfs and left out: it only turns the sign (planet papers +5.9 to -2.8 per cent, the Sun to .964, FLAME +1.4 to -5.8), the scatter stays, and our error of 7 per cent holds the offset (.local/experiments/star2mass/masses.py).
# Torres et al. had four red giants. For log g below 3.5 the mass is less sure: KOI-5174, with a mass from its oscillations, has 27 per cent less than the relation says, .104 in the logarithm, and four more of ours scatter by .12 to .15 against Gaia. (log g, error of log M)
TORRES_GIANTS = ((3.25, .10), (3.5, .027))
# Mann et al. (2015), table 1: R = a + b K + c K^2, scatter 2.89 %, for 4.6 < M_Ks < 9.8; table 3: BC_K from V-J, scatter 0.036; table 2: T/3500 from V-J and J-H, scatter 48 K, and 60 K for the scale.
MANN_R, MANN_R_ERR, MANN_RANGE = (1.9515, -.3520, .01680), .0289, (4.6, 9.8)
MANN_BC, MANN_BC_ERR = (1.421, .6084, -.09655, 6.263e-3), .036
MANN_T, MANN_T_ERR = (2.769, -1.421, .4284, -.06133, .003310, .1333, .05416), math.hypot(48, 60)
# Mann et al. (2019), table 6, n = 5 without [Fe/H]: log M = sum a_i (M_Ks - 7.5)^i, for 4 < M_Ks < 11; its error from table 7.
MANN_M = (-.642, -.208, -8.43e-4, 7.87e-3, 1.42e-4, -2.13e-4)
MANN_M_ERR = ((4., .037), (4.5, .024), (5., .024), (6., .022), (8., .022), (9., .023), (10., .026), (11., .032))
DR4_BIAS, DR4_BIAS_ERR = -.046, .015    # Gaia Collaboration (2026), arXiv:2612.06191: median parallax bias of DR4; the error is the spread between the stars here
DR4_SKY = .009    # mas, the same paper: the bias still varies by 7 to 8 microarcsec over the sky and by 3 to 4 over small angles


# Two stars in one magnitude. G is that of each star alone where Gaia lists both; Ks, BP and RP can hold both.
# Riello et al. (2021), table 2 and equation 18: how much more light BP and RP together have than G, by the colour of a single star, and the scatter of that; table 5: the zero points.
EXCESS, EXCESS_ERR = ((.5, (1.154360, .033772, .032277)), (4., (1.162004, .011464, .049255, -.005879)), (99., (1.057572, .140537))), (.0059898, 8.817481e-12, 7.618399)
ZERO = dict(g=25.6874, bp=25.3385, rp=24.7479)
# Documentation of Gaia DR3, table 5.9: G - Ks from BP - RP, and its scatter.
G_KS, G_KS_ERR = (-.0981, 2.089, -.1579), .08553
# The images of 2MASS are 2.5 arcsec wide at best (Skrutskie et al. 2006, figure 5). 2 to 15 per cent of the light of a star falls outside of 4 arcsec (section 4.4 there); 2 per cent of a round bell curve would be 3.4 arcsec wide.
WIDTH_2MASS = 2.5, 3.4
# BP - RP without dust of a dwarf by its absolute G: a cubic in M_G - 6. Measured on 243 clean dwarfs of our own (.local/experiments/star2mass/calibrate.py), M_G 2.7 to 12.2.
SEQUENCE, SEQUENCE_ERR = (1.1407, .2993, .0310, -.0043), .062
FIELD = 1.35, .59    # BP - RP of 196 stars 4 to 8 arcsec beside our targets, and its spread: for one that is not bound and has no colour of its own


def power(a, x):
    return sum(c*x**i for i, c in enumerate(a))


def between(table, x, i=1):
    """A value between two lines of a table; None outside."""
    t = sorted(table)
    if not t[0][0] <= x <= t[-1][0]:
        return None
    for p, q in zip(t, t[1:]):
        if x <= q[0]:
            return p[i]+(q[i]-p[i])*(x-p[0])/(q[0]-p[0])


def bc_g(t):
    return power(BC_G, t-TSUN)+BC_G_ZERO


def bc_k(t):
    at = lambda t: between(PM13, t, 1)+between(PM13, t, 2)
    return at(min(max(t, PM13[-1][0]), PM13[0][0]))-at(TSUN)+BC_K_SUN


def dust_in(band, av, colour):
    return av/3.1*power(DUST[band], colour)


def pow10(x):
    """10**x, or ValueError when x would overflow or underflow to zero."""
    if not (-300. < x < 300.):
        raise ValueError("numerical value out of range")
    return 10.**x


def light_ratio(dg):
    """Flux ratio 10**(-0.4*dg) clamped so extreme magnitude differences never overflow."""
    return 10.**max(-300., min(300., -.4*dg))


def bare_colour(bprp, av):
    """The colour without dust. The strength of the dust depends on the colour, so a few turns are needed."""
    c = bprp-av/3.1
    for _ in range(6):
        c = bprp-dust_in("bp", av, c)+dust_in("rp", av, c)
        if not math.isfinite(c) or abs(c) > 20:
            raise ValueError("the dust and colour are outside the range of the extinction law")
    return c


def colour_teff(which, x, logg, feh):
    a = COLOURS[which][0]
    return a[0]+a[1]*x+a[2]*x*x+a[3]*x**3+a[4]*x**5+logg*(a[5]+a[6]*x+a[7]*x*x+a[8]*x**3+a[9]*x**5)+feh*(a[10]+a[11]*x+a[12]*x*x+a[13]*x**3+a[14]*logg*x)


def mass_torres(t, r, feh, turns=12):
    """The mass that fits its own log g: Torres needs log g, and log g needs the mass."""
    if t <= 0 or r <= 0:
        return None
    m, x = 1., math.log10(t)-4.1
    for _ in range(turns):
        g = SUN_LOGG+math.log10(m/r**2)
        log_m = TORRES_M[0]+TORRES_M[1]*x+TORRES_M[2]*x*x+TORRES_M[3]*x**3+TORRES_M[4]*g*g+TORRES_M[5]*g**3+TORRES_M[6]*feh
        if not -3 < log_m < 3:
            return None
        m = 10.**log_m
    return m


def radius_from(light, t):
    if light <= 0 or t <= 0:
        raise ValueError("non-positive luminosity or temperature")
    return math.sqrt(light)*(TSUN/t)**2


# ---------------------------------------------------------------- working it out

DRAWS = 6000


def middle(v):
    """Median and the errors to both sides."""
    s = sorted(v)
    at = lambda q: s[min(len(s)-1, int(q*len(s)))]
    return at(.5), at(.5)-at(.15865), at(.84135)-at(.5)


def near(v):
    m, low, high = middle(v)
    return m, (low+high)/2


def together(some, least):
    """Mean of measurements from several instruments. Spectra of one instrument share its faults, so they count as one and their error does not shrink."""
    by = collections.defaultdict(list)
    for v, e, who in some:
        by[who].append((v, max(e or least, least)))
    one = [(statistics.fmean(v for v, _ in x), min(e for _, e in x)) for x in by.values()]
    w = [1/e**2 for _, e in one]
    mean = sum(v*k for (v, _), k in zip(one, w))/sum(w)
    chi = sum(k*(v-mean)**2 for (v, _), k in zip(one, w))
    return mean, sum(w)**-.5*max(1, math.sqrt(chi/(len(one)-1)) if len(one) > 1 else 1)


class Star:
    """What is known of one star before anything is worked out."""
    def __init__(self, folder, total=None):
        self.unread = []    # a file that nobody can read may be the one that says something else
        self.rows = load(folder, self.unread)
        need(self.rows, "no JSON or CSV files here")
        self.id, self.tic = target_id(self.rows), tic_id(self.rows)
        need(self.id, "the files name no Gaia number of the star")
        self.gaia = gaia(self.rows, self.id)
        self.mags, tic_dust, self.spectra = catalogue(self.rows, self.tic, self.id, *(self.get(k) if self.get(k) is not None else self.get(k, "DR3") for k in ("ra", "dec")))
        self.used = adopted(self.rows)
        self.dust = tic_dust+dust_of(self.rows, self.id)
        # Analyses wrote the reddening of the TESS catalogue, which ends at the star, into the place for the whole line of sight. It is no upper limit.
        self.false_total = [d for d in self.dust if d["kind"] == "total" and any(t["kind"] == "tic" and t["av"] > 0 and abs(t["av"]-d["av"]) < 2e-4+1e-3*t["av"] for t in tic_dust)]
        true = [d for d in self.dust if d["kind"] == "total" and d not in self.false_total and d["av"] > 0]
        self.total = max(true, key=lambda d: d["av"]) if true else None
        if total is not None:
            self.total = dict(kind="total", av=total, err=None, flag="", place="the command line")

    def get(self, what, release="DR4"):
        x = self.gaia[release].get(what)
        return None if x is None else x["value"]


def photometry(s):
    """G, BP and RP on the scale of DR3, for which the relations were made."""
    three, four = ({b: s.get(b, r) for b in ("g", "bp", "rp")} for r in ("DR3", "DR4"))
    if None not in three.values() and all(s.gaia["DR3"][b]["own"] for b in three):
        return three, "Gaia DR3"
    if None not in four.values():
        c = four["bp"]-four["rp"]
        return {b: four[b]-power(DR4_SHIFT[b], c) for b in four}, "Gaia DR4, moved to the scale of DR3"
    colour, g = s.get("colour") or s.get("colour", "DR3"), four["g"] or three["g"]
    need(colour is not None and g is not None, "no complete Gaia photometry of the star is saved")
    if three["g"] is not None and s.get("colour", "DR3") is not None:
        return dict(g=three["g"], colour=s.get("colour", "DR3")), "Gaia DR3"
    c = colour-(DR4_SHIFT["bp"][0]-DR4_SHIFT["rp"][0])-(DR4_SHIFT["bp"][1]-DR4_SHIFT["rp"][1])*colour
    return dict(g=g-power(DR4_SHIFT["g"], colour), colour=c), "Gaia DR4, moved to the scale of DR3"


def parallax(s):
    """The parallax without its bias, the error, and where the bias is from."""
    p, e = s.get("plx"), s.get("plx_err")
    if p is None or e is None:
        raise ValueError("no Gaia DR4 parallax with its error is saved")
    bias, how, extra = s.get("bias"), "bias that Gaia DR4 gives for this star", 0.
    if bias is None or not -.2 < bias < .1:
        bias, how, extra = DR4_BIAS, "median bias of Gaia DR4", DR4_BIAS_ERR
    err = math.hypot(e, DR4_SKY, extra)
    need(p-bias > 5*e and p-bias > .05, "the parallax is too uncertain for a distance")
    return p-bias, err, bias, how


def close_stars(s, reach=6.):
    """The stars that Gaia lists within so many arcsec: [dict(id, far, dg, colour, plx, plx_err)]. One release only: in another one the same star can have another number, and stood there as its own neighbour (TOI-1231, TOI-6850). None if no list of neighbours is saved."""
    ra, dec, g = s.get("ra") or s.get("ra", "DR3"), s.get("dec") or s.get("dec", "DR3"), s.get("g") or s.get("g", "DR3")
    out, any_ = {}, False
    lows = [{str(k).lower(): v for k, v in d.items()} for _, _, d in s.rows]
    newest = max((number(low.get("ref_epoch")) or 0 for low in lows if str(low.get("source_id") or "") == s.id), default=0)
    for low in lows:
        who, x, y, m = str(low.get("source_id") or ""), number(low.get("ra")), number(low.get("dec")), number(low.get("phot_g_mean_mag", low.get("g_mag")))
        if not who.isdigit() or len(who) < 15 or who == s.id or m is None or None in (x, y, ra, dec) or newest and number(low.get("ref_epoch")) not in (None, newest):
            continue
        any_ = True
        far = 3600*math.hypot(((x-ra+180) % 360-180)*math.cos(math.radians(dec)), y-dec)
        if far < reach:
            out[who] = dict(id=who, far=far, dg=m-g, colour=number(low.get("bp_rp")), plx=number(low.get("parallax")), plx_err=number(low.get("parallax_error")))
    return list(out.values()) if any_ else None


def light_of(colour):
    """BP and RP light of a single star of this colour over its G light."""
    c = power(next(a for top, a in EXCESS if colour < top), colour)
    x = light_ratio(colour-ZERO["bp"]+ZERO["rp"])    # BP over RP light
    return c*x/(1+x), c/(1+x)


def own_light(others, more, sure):
    """What part of the G light that Gaia lists for the nearer one of two close stars is its own: (part, error), or None if all of it is. others: the light of the other one in G over that of this one, as listed. more: how much more light BP and RP hold than a single star with this G.
    So near that both stand in the window of BP and RP on every scan, those hold the light of both. If G were that of each star alone, `more` would be `others`. Of our pairs it is, from .4 to .75 arcsec. Nearer it is a fifth to a half of that: then G holds something of the other star too. How much, nobody says. At
    most all is right that is listed; at least the two share the whole light, (1+more), as their listed G has it. The truth is taken to lie anywhere between. As listed, G gives 1.2 to 1.8 times the light of Ks for eight of our ten pairs within .4 arcsec; taken so, it is .9 to 1.2 for nine of them, and 1.5 for TOI-2772."""
    if others-more < 2*sure*(1+others):
        return None
    least = (1+max(more, 0.))/(1+others)
    return (1+least)/2, (1-least)/math.sqrt(12)


WINDOW = 3.5, 2.1    # arcsec: the window of BP and RP along and across the scan (Riello et al. 2021, section 2)


def blended(s, phot, mags, d0, av):
    """The magnitudes of the star without the light of stars that stand in the same image: dict(ks = value or None, ks_err, colour, colour_err, why), or None if there is nothing to take off.
    G is measured for each star that Gaia lists, down to some .4 arcsec (own_light()). BP and RP are not: how much light they hold beside that of a single star of this colour is measured (the flux excess of Riello et al. 2021), and that much is taken off. Ks is one measurement for all stars that 2MASS did not see apart:
    a star of Gaia that is nearer than the nearest entry of 2MASS (its column prox) is in it. By how much follows from its distance and the width of the images. How bright it is in Ks follows from G and its colour. All of it has an error, and it goes into the values of the star, so that a star
    with much foreign light in Ks is measured by G, and one with a little of it keeps the better of the two."""
    some = [x for x in close_stars(s) or [] if x["dg"] < 6]    # fainter than that it adds less than the error of any magnitude
    if not some or "bp" not in phot:
        return None
    raw, g = phot["bp"]-phot["rp"], phot["g"]
    flux = lambda b, m: light_ratio(m-ZERO[b])
    sure, both = EXCESS_ERR[0]+EXCESS_ERR[1]*max(g, 0.)**EXCESS_ERR[2], flux("bp", phot["bp"])+flux("rp", phot["rp"])
    single = power(next(a for top, a in EXCESS if raw < top), raw)
    fg = flux("g", g)
    if single <= 0 or fg <= 0:
        return None
    inner, part = [x for x in some if x["far"] < WINDOW[1]/2], None
    if inner:
        part = own_light(sum(light_ratio(x["dg"]) for x in inner), both/fg/single-1, sure)
    absolute, plx, plx_err = g-5*math.log10(d0/10)-dust_in("g", av, bare_colour(raw, av)), s.get("plx"), s.get("plx_err")
    red = lambda c: dust_in("bp", av, c)-dust_in("rp", av, c)
    bound = lambda x: x["plx"] is None or abs(x["plx"]-plx) < 3*math.hypot(x["plx_err"] or 0, plx_err or 0, .05*plx)
    have = both/fg
    shares = lambda own, theirs: [(light_ratio(x["dg"])*p, light_ratio(x["dg"])*q) for x, c in zip(near_, theirs) for p, q in (light_of(c),)]
    reach = math.hypot(*WINDOW)/2    # the corner of the window: farther out no scan has both
    near_ = [x for x in some if x["far"] < reach]
    more = max(have/single-1, 0.) if near_ else 0.

    def colours(own, off=0.):
        """What the others look like, if the star has this colour."""
        out = []
        for x in some:
            alone = x["colour"] is not None and (x["far"] >= reach or more < 2*sure)
            if alone:
                c = x["colour"]
            elif bound(x):
                c = own+power(SEQUENCE, min(max(absolute+x["dg"], 2.7), 12.2)-6)-power(SEQUENCE, min(max(absolute, 2.7), 12.2)-6)+off*math.sqrt(2)*SEQUENCE_ERR
            else:
                c = FIELD[0]+red(FIELD[0])+off*FIELD[1]
            out.append(min(max(c, -.4), 5.))
        return out

    def own(off=0., more_=None):
        """The colour of the star alone: what is left of BP and RP."""
        c, m = raw, more if more_ is None else max(more_, 0.)
        for _ in range(8):
            theirs = shares(c, [q for x, q in zip(some, colours(c, off)) if x in near_])
            full = sum(p+q for p, q in theirs)
            part = min(have*m/(1+m)/full, 1.) if full else 0.    # which part of their light fell into the windows, by what is measured
            bp, rp = (flux(b, phot[b])/flux("g", g)-part*sum(t[k] for t in theirs) for k, b in enumerate(("bp", "rp")))
            if bp <= 0 or rp <= 0:
                return raw
            c = -2.5*math.log10(bp/rp)+ZERO["bp"]-ZERO["rp"]
        return c
    out = dict(g=g, g_err=0., colour=raw, colour_err=0., ks=None, ks_err=0., why=[], stars=some)
    if part:
        out.update(g=g-2.5*math.log10(part[0]), g_err=2.5/math.log(10)*part[1]/part[0])
        out["why"].append(f"So near, G holds light of the other star as well: {100*part[0]:.0f} +- {100*part[1]:.0f} per cent of it is taken as that of this one")
    if more > 2*sure:
        c = own()
        out.update(colour=c, colour_err=math.hypot((own(1)-own(-1))/2, (own(more_=more+sure)-own(more_=more-sure))/2))
        out["why"].append(f"BP and RP hold {100*more:.0f} per cent of foreign light, and without it BP-RP is {c:.2f} in place of {raw:.2f}")
    ks, two = mags.get("ks"), next(({str(k).lower(): v for k, v in d.items()} for _, _, d in s.rows if number({str(k).lower(): v for k, v in d.items()}.get("prox")) is not None and "kmag" in {str(k).lower() for k in d}), None)
    prox, wide = number(two["prox"]) if two else None, str((two or {}).get("rflg") or "222")[2:3] == "1"
    def in_ks(off=0., width=statistics.fmean(WIDTH_2MASS)):
        """Light of the others in Ks over that of the star."""
        total, mine, spread = 0., power(G_KS, min(max(out["colour"], -.5), 2.5)), width/2.3548
        for x, c in zip(some, colours(out["colour"], off)):
            if prox is not None and x["far"] > prox-width/2:    # 2MASS has it as a star of its own
                continue
            part = .5*math.erfc((x["far"]-4)/spread/math.sqrt(2)) if wide else math.exp(-x["far"]**2/(4*spread**2))    # in a circle of 4 arcsec, or in the fit of one image of this width
            total += part*light_ratio(x["dg"]-power(G_KS, min(max(c, -.5), 2.5))+mine)
        return total
    if ks:
        x = in_ks()
        one = math.hypot((in_ks(1)-in_ks(-1))/2, (in_ks(width=WIDTH_2MASS[1])-in_ks(width=WIDTH_2MASS[0]))/math.sqrt(12), .4*math.log(10)*G_KS_ERR*math.sqrt(2)*x)
        if x > 1e-3:
            out.update(ks=ks["value"]+2.5*math.log10(1+x), ks_err=2.5/math.log(10)*one/(1+x))
            out["why"].append(f"Ks holds {100*x:.1f} +- {100*one:.1f} per cent of foreign light on top of that of the star")
    return out if out["why"] else None


def latitude(s):
    ra, dec = (s.get(k) if s.get(k) is not None else s.get(k, "DR3") for k in ("ra", "dec"))
    if ra is None or dec is None:
        at = next(((number(d["ra_deg"]), number(d["dec_deg"])) for _, at, d in s.rows if at.count(".") < 2 and number(d.get("ra_deg")) is not None and number(d.get("dec_deg")) is not None and not re.search(OTHERS, at)), None)
        if at is None:
            return None
        ra, dec = at
    ra, dec, pole_ra, pole_dec = map(math.radians, (ra, dec, 192.85948, 27.12825))
    return math.degrees(math.asin(max(-1., min(1., math.sin(dec)*math.sin(pole_dec)+math.cos(dec)*math.cos(pole_dec)*math.cos(ra-pole_ra)))))


def colour_temperatures(phot, mags, av, logg, feh):
    """Temperatures from two colours, each only inside its range."""
    raw = phot.get("colour", (phot.get("bp") or 0)-(phot.get("rp") or 0))
    c, out = bare_colour(raw, av), {}
    ks = mags.get("ks")
    for which, x in (("BP-RP", c), ("G-Ks", phot["g"]-dust_in("g", av, c)-(ks["value"]-dust_in("ks", av, c)) if ks else None)):
        if x is not None and COLOURS[which][1][0] <= x <= COLOURS[which][1][1]:
            out[which] = colour_teff(which, x, logg, feh)
    return out, c


def dust_from_colour(phot, teff, logg, feh):
    """How much dust makes the star look as red as it does, if it is as hot as its spectrum says."""
    raw = phot.get("colour", (phot.get("bp") or 0)-(phot.get("rp") or 0))
    f = lambda av: colour_teff("BP-RP", bare_colour(raw, av), logg, feh)-teff
    low, high = -1., 6.
    if not COLOURS["BP-RP"][1][0] <= bare_colour(raw, 0.) <= COLOURS["BP-RP"][1][1]:
        return None
    if f(low)*f(high) > 0:
        return None
    for _ in range(50):
        mid = (low+high)/2
        low, high = (mid, high) if f(low)*f(mid) > 0 else (low, mid)
    return (low+high)/2


def dust(s, phot, spectrum, d):
    """The extinction in V: the middle of all that is known about this star, never more than the whole line of sight."""
    some = {}
    maps = [x for x in s.dust if x["kind"] == "map"]
    tic = [x for x in s.dust if x["kind"] == "tic" and x["flag"] == "panstarrs"]
    if maps:
        some["a saved map in three dimensions"] = (statistics.median(x["av"] for x in maps), .05)
    elif tic:
        some["the TESS catalogue (Pan-STARRS map at its distance)"] = (tic[0]["av"], max(.03, tic[0]["err"]))
    # For a cool star GSP-Phot cannot tell dust from a lower temperature: it gave 4.6 and 5.4 mag to M dwarfs at 60 pc.
    if s.get("av") is not None and phot.get("colour", (phot.get("bp") or 0)-(phot.get("rp") or 0)) < 1.4:
        some["GSP-Phot of Gaia DR4"] = (s.get("av"), max(.06, .1*s.get("av")))
    if spectrum:
        a = dust_from_colour(phot, spectrum["teff"][0], spectrum["logg"][0], spectrum["feh"][0])
        b = dust_from_colour(phot, spectrum["teff"][0]+math.hypot(spectrum["teff"][1], 60), spectrum["logg"][0], spectrum["feh"][0])
        if a is not None and b is not None:
            some["the colour against the spectrum"] = (max(0., a), max(.05, abs(b-a)))
    lat = latitude(s)
    if s.total and lat is not None and not some:    # the roughest of all, so only where nothing else is known
        # Stassun et al. (2019), section 2.3.3: a disk with a scale height of 125 pc takes this part of the whole line of sight.
        part = 1-math.exp(-d*abs(math.sin(math.radians(lat)))/125)
        some["the whole line of sight, thinned with height"] = (s.total["av"]*part, max(.03, .4*s.total["av"]*part))
    if not some:
        return None, None, some
    v = statistics.median(x[0] for x in some.values())
    e = max(.03, min(x[1] for x in some.values()), statistics.pstdev([x[0] for x in some.values()]) if len(some) > 1 else 0)
    if s.total:
        v = min(v, s.total["av"])
    return v, e, some


def spectrum_of(s):
    """The mean of the spectra, or None. Below 4200 K the templates of these pipelines are not made for the star."""
    good = [x for x in s.spectra if x["teff"] and 4200 < x["teff"] < 8000]
    good = [x for x in good if x["teff_err"]] or good
    if not good:
        return None
    out = dict(teff=together([(x["teff"], x["teff_err"], x["instrument"]) for x in good], 50.), n=len(good), instruments=sorted({x["instrument"] for x in good}))
    for k, least, other in (("logg", .1, (4.4, .3)), ("feh", .08, (0., .2))):
        some = [(x[k], x[k+"_err"], x["instrument"]) for x in good if x[k] is not None]
        out[k] = together(some, least) if some else other
    spin = [(x["vsini"], x["vsini_err"], x["instrument"]) for x in good if x["vsini"]]
    out["vsini"] = together(spin, .5) if spin else None
    return out


ASSUMED = "nothing is saved, so 0.1 +/- 0.1 mag per 300 pc is assumed"


def work_out(s, seed=5):
    """All values of the star as samples. Each uncertain thing is drawn once and used everywhere, so nothing is counted twice."""
    phot, source = photometry(s)
    plx, plx_err, bias, bias_how = parallax(s)
    mags, spectrum, d0 = s.mags, spectrum_of(s), 1000/plx
    av, av_err, dusts = dust(s, phot, spectrum, d0)
    assumed = None
    if av is None:
        saved = next((g["av"] for _, _, g in s.used if g.get("av")), None)
        assumed = "taken from the analysis" if saved else ASSUMED
        av, av_err = (saved[0], max(.05, .3*saved[0])) if saved else (min(.4, .1*d0/300), min(.4, .1*d0/300)+.02)
    logg, feh = (spectrum["logg"][0], spectrum["feh"]) if spectrum else (4.4, (0., .2))
    alone = blended(s, phot, mags, d0, av)    # without the light of stars in the same image
    if alone:
        phot = dict(g=alone["g"], colour=alone["colour"])
        if alone["ks"] is not None:
            mags = dict(mags, ks=dict(mags["ks"], value=alone["ks"], err=math.hypot(mags["ks"]["err"] or .03, alone["ks_err"])))
        av, av_err, dusts = dust(s, phot, spectrum, d0) if av is not None and not assumed else (av, av_err, dusts)
    raw_err = alone["colour_err"] if alone else 0.
    ks, v, j, h = (mags.get(k) for k in ("ks", "v", "j", "h"))
    err = lambda m: max(m["err"] or .03, .005)
    raw = phot.get("colour", (phot.get("bp") or 0)-(phot.get("rp") or 0))
    c0 = bare_colour(raw, av)
    mk = ks and ks["value"]-dust_in("ks", av, c0)-5*math.log10(d0/10)
    # No dwarf hotter than about 4200 K is this faint in Ks, and dust hardly changes Ks. So the colour is only looked at roughly.
    small = bool(mk and MANN_RANGE[0] < mk < MANN_RANGE[1] and raw > 1.3)
    if small and spectrum:    # the templates of these spectra are not made for such stars, and dust must not be made up from them
        spectrum = None
        av, av_err, dusts = dust(s, phot, None, d0)
        assumed = None
        if av is None:
            assumed, av, av_err = ASSUMED, min(.4, .1*d0/300), min(.4, .1*d0/300)+.02
        c0 = bare_colour(raw, av)
    out = dict(small=small, alone=alone, phot=phot, source=source, bias=bias, bias_how=bias_how, dusts=dusts, assumed=assumed, values={}, plain={}, c0=c0, av0=av, plx=(plx, plx_err), d0=d0)
    temps, _ = colour_temperatures(phot, mags, av, logg, feh[0])
    apart = None
    if spectrum and temps and not small:
        # Where the dust is known without the spectrum, the colours are a second measurement of the temperature.
        a, e, known = dust(s, phot, None, d0)
        if known:
            here, more = (statistics.fmean(colour_temperatures(phot, mags, x, logg, feh[0])[0].values() or [0]) for x in (a, a+e))
            if here and more:
                ec, (ts, es) = math.hypot(COLOURS["BP-RP"][2]/math.sqrt(2), COLOUR_ZERO, more-here), spectrum["teff"]
                apart = (here-ts)/math.hypot(ec, es, FLOOR["teff"]*ts), here, ec
                spectrum = {**spectrum, "teff": together([(ts, es, "spectra"), (here, ec, "colours")], 50.), "colours": True}
                av, av_err, dusts = dust(s, phot, spectrum, d0)
    if not small:
        need(spectrum or temps, "no spectrum, and the colours are outside the range of the relations of Casagrande et al. (2021)")
        guess = spectrum["teff"][0] if spectrum else statistics.fmean(temps.values())
        need(4000 <= guess <= 8000, f"at {guess:.0f} K the bolometric correction of Andrae et al. (2018) does not hold")
        # The log g of the relation follows from the star itself.
        if not spectrum:
            for _ in range(4):
                light = light_ratio(phot["g"]-5*math.log10(d0/10)-dust_in("g", av, c0)+bc_g(guess)-MBOL_SUN)
                r = radius_from(light, guess)
                m = mass_torres(guess, r, feh[0])
                logg = SUN_LOGG+math.log10(m/r**2) if m else logg
                temps, _ = colour_temperatures(phot, mags, av, logg, feh[0])
                guess = min(8000, max(4000, statistics.fmean(temps.values()))) if temps else guess
        within = max(statistics.pstdev(temps.values()) if len(temps) > 1 else 0, 30.)
    rnd, got = random.Random(seed), collections.defaultdict(list)
    n = lambda e=1.: rnd.gauss(0, e)
    for _ in range(DRAWS):
        p = plx+n(plx_err)
        if p <= 0:
            continue
        a = max(0., av+n(av_err))
        if s.total and a > s.total["av"]:
            a = s.total["av"]*rnd.random()**.2
        dm, z = 5*math.log10(100/p), min(.5, max(-1.5, feh[0]+n(feh[1])))
        try:
            c = bare_colour(raw+n(raw_err) if raw_err else raw, a)
        except ValueError:
            continue
        k = ks["value"]+n(err(ks))-dust_in("ks", a, c)-dm if ks else None
        gg = phot["g"]+n(alone["g_err"]) if alone and alone["g_err"] else phot["g"]
        if small:
            r = power(MANN_R, k)*(1+n(MANN_R_ERR))
            log_m = power(MANN_M, k-7.5)
            if r <= 0 or not -3 < log_m < 3:
                continue
            m = 10.**log_m*(1+n(max(between(MANN_M_ERR, min(11, max(4, k))), FLOOR["mass"])))
            r *= 1+n(math.sqrt(max(0, FLOOR["radius"]**2-MANN_R_ERR**2)))    # the floor, not on top of the scatter but up to it
            if r <= 0 or m <= 0:
                continue
            light, t = None, None
            if v and j:
                vj = v["value"]+n(err(v))-j["value"]-n(err(j))-dust_in("v", a, c)+dust_in("j", a, c)
                exp_l = -.4*(k+power(MANN_BC, vj)+n(MANN_BC_ERR)-MBOL_SUN)
                fl = 1+n(FLOOR["light"])
                if -300 < exp_l < 300 and fl > 0:
                    light = 10.**exp_l*fl
                    t = TSUN*(light/r**2)**.25
        else:
            if spectrum:
                t = spectrum["teff"][0]+n(spectrum["teff"][1])
            else:
                x = [colour_teff(q, y, logg, z) for q, y in (("BP-RP", c), ("G-Ks", gg-dust_in("g", a, c)-(ks["value"]-dust_in("ks", a, c)) if ks else None)) if y is not None and q in temps]
                t = statistics.fmean(x)+n(math.hypot(within, COLOURS["BP-RP"][2]/math.sqrt(2), COLOUR_ZERO))
            if t <= 0:
                continue
            at = min(8000, max(4000, t))
            exp_g = -.4*(gg-dust_in("g", a, c)-dm+bc_g(at)+n(math.hypot(power(BC_G_SCATTER, at-TSUN), BC_G_ZERO_ERR))-MBOL_SUN)
            if not -300 < exp_g < 300:
                continue
            lg = 10.**exp_g
            got["light_g"].append(lg)
            got["radius_g"].append(radius_from(lg, t))
            if k is not None:
                exp_k = -.4*(k+bc_k(t)+n(BC_K_ERR(t))-MBOL_SUN)
                if -300 < exp_k < 300:
                    lk = 10.**exp_k
                    got["light_k"].append(lk)
                    got["radius_k"].append(radius_from(lk, t))
            got["feh"].append(z)
        for what, x in (("plx", p), ("dist", 1000/p), ("av", a), ("mk", k)):
            if x is not None:
                got[what].append(x)
        if small:
            for what, x in (("radius", r), ("mass", m), ("light", light), ("teff", t if light else None)):
                if x is not None:
                    got[what].append(x)
        else:
            got["teff"].append(t)
    need(got.get("radius" if small else "radius_g"), "the photometry and parallax give no physical stellar radius")
    if not small:
        # Both kinds of light give a radius. The one with the smaller error is used, for all values.
        rg, rk = near(got["radius_g"]), near(got["radius_k"]) if len(got["radius_k"]) == len(got["radius_g"]) else (0., 0.)
        best = "k" if len(got["radius_k"]) == len(got["radius_g"]) and rk[0] > 0 and rg[0] > 0 and rk[1]/rk[0] < .9*rg[1]/rg[0] else "g"
        out["best"] = best
        # The limits of Tayar et al. come once, here: 2.0 % of the temperature and 2.4 % of the light. The radius that follows from the two has their 4.2 %.
        # They are the limits of the scales themselves, so they must not pass through the relations above, where a part of them would cancel.
        scales = [(max(.1, 1+n(FLOOR["teff"])), max(.1, 1+n(FLOOR["light"]))) for _ in range(len(got["teff"]))]
        got["light"] = [x*b for x, (_, b) in zip(got["light_"+best], scales)]
        got["teff_formal"], got["teff"] = got["teff"], [x*a for x, (a, _) in zip(got["teff"], scales)]
        got["radius"] = [radius_from(x, t) for x, t in zip(got["light"], got["teff"])]
        for t, r, z in zip(got["teff"], got["radius"], got["feh"]):
            m = mass_torres(t, r, z)
            g_ = SUN_LOGG+math.log10(m/r**2) if m and r > 0 else 4.4
            got["mass"].append((m or float("nan"))*10**n(TORRES_M_ERR if g_ >= 3.5 else between(TORRES_GIANTS, max(g_, TORRES_GIANTS[0][0]))))
        if any(x != x for x in got["mass"]) or not .6 < near(got["mass"])[0] < 10:
            out["mass_refused"] = "the mass is outside the range of Torres et al. (2010), which holds above 0.6 solar masses"
            got.pop("mass")
            if len(got["mk"]) == len(got["radius"]) and MANN_M_ERR[0][0] < near(got["mk"])[0] < 5:    # between the two relations for size lies a star of about 0.7 solar masses, and that for the mass of small stars reaches there
                ms = [10.**lm*(1+n(max(between(MANN_M_ERR, min(11, max(4, k))), FLOOR["mass"]))) for k in got["mk"] if -3 < (lm := power(MANN_M, k-7.5)) < 3]
                if len(ms) == len(got["radius"]) and all(x > 0 for x in ms):
                    got["mass"] = ms
                    out["mass_from_ks"] = True
    if got.get("mass") and all(m > 0 and r > 0 for m, r in zip(got["mass"], got["radius"])):
        got["rho"] = [m/r**3*SUN_DENSITY for m, r in zip(got["mass"], got["radius"])]
        got["logg"] = [SUN_LOGG+math.log10(m/r**2) for m, r in zip(got["mass"], got["radius"])]
    if got.get("light") and got.get("mass") and all(m > 0 for m in got["mass"]):
        got["sunlight"] = [x/m**(2/3) for x, m in zip(got["light"], got["mass"])]    # what reaches a planet of a given period goes with L / M^(2/3)
    out["samples"] = got
    # The choices, one at a time, all else at its middle.
    def plain(t=None, a=av, p=plx):
        if p is None or p <= 0:
            raise ValueError("non-positive parallax")
        dm, c = 5*math.log10(100/p), bare_colour(raw, a)
        if small:
            return power(MANN_R, ks["value"]-dust_in("ks", a, c)-dm)
        if t is None:
            x = None if spectrum else colour_temperatures(phot, mags, a, logg, feh[0])[0]
            t = spectrum["teff"][0] if spectrum else statistics.fmean(x.values()) if x else guess
        at = min(8000, max(4000, t))
        if out["best"] == "k":
            return radius_from(pow10(-.4*(ks["value"]-dust_in("ks", a, c)-dm+bc_k(t)-MBOL_SUN)), t)
        return radius_from(pow10(-.4*(phot["g"]-dust_in("g", a, c)-dm+bc_g(at)-MBOL_SUN)), t)
    choices = {}
    for cname, kw in (("no parallax correction", dict(p=s.get("plx"))), ("the median parallax correction of DR4 for all stars", dict(p=(s.get("plx")-DR4_BIAS) if s.get("plx") is not None else None)), ("no dust", dict(a=0.))):
        try:
            choices[cname] = plain(**kw)
        except (ValueError, OverflowError, ZeroDivisionError):
            pass
    if s.total:
        try:
            choices["all dust of the line of sight"] = plain(a=s.total["av"])
        except (OverflowError, ValueError):    # behind so much dust the star would be bluer than any (TOI-3571: 8 magnitudes in V). It cannot stand behind all of it
            out["too_dusty"] = f"with all {s.total['av']:.1f} magnitudes of dust the star would be bluer than the formulas for colours reach, so it stands in front of most of it"
    if not small:
        for name, t in [*((f"the temperature from {k}", x) for k, x in temps.items()), ("the temperature of GSP-Phot", s.get("teff"))]:
            if t and 4000 < t < 8000:
                try:
                    choices[name] = plain(t=t)
                except (ValueError, OverflowError, ZeroDivisionError):
                    pass
    out.update(middle=plain(), choices=choices, temps=temps, spectrum=spectrum, apart=apart, dusts=dusts, av0=av, assumed=assumed)
    return out


# ---------------------------------------------------------------- what the analysis said, against it

class Report:
    """Values and checks, in the layout of remeasured.json."""
    def __init__(self):
        self.values, self.checks = {}, []

    def add(self, name, v, down, up, unit, how, source):
        need(len(how.split()) <= 15, f"too many words: {how}")
        need(all(x is None or math.isfinite(x) for x in (v, down, up)), f"{name} is not a number")
        r = lambda x: None if x is None else float(f"{x:.6g}")
        self.values[name] = dict(value=r(v), err_minus=r(down), err_plus=r(up), unit=unit, replaces=None, how=how, source=source)

    def check(self, what, state, saved, measured, why):
        self.checks.append(dict(what=what, state=state, saved=saved, measured=measured, why=why))


NAMES = dict(teff="temperature", radius="radius", mass="mass", lum="luminosity", rho="density", logg="log g", dist="distance", av="extinction")
UNITS = dict(teff="K", radius="solar radii", mass="solar masses", lum="solar luminosities", rho="g/cm3", logg="dex", dist="pc", av="mag")
HERE_IS = dict(lum="light")


def say_values(R, s, o):
    """Everything that was worked out, each with its error, its source and one sentence."""
    got, small, sp = o["samples"], o["small"], o["spectrum"]
    def give(name, what, unit, how, source):
        if got.get(what):
            R.add(name, *middle(got[what]), unit, how, source)
    give("star_parallax", "plx", "mas", "Gaia DR4 parallax minus its bias; error with the variation over the sky", f"{s.gaia['DR4']['plx']['place']}; arXiv:2612.06191")
    give("star_distance", "dist", "pc", "one over the corrected parallax", "star_parallax")
    give("star_extinction_v", "av", "mag", "middle of what is known about the dust" if not o["assumed"] else "assumed, because no dust value is saved", "; ".join(o["dusts"]) or o["assumed"])
    if s.total:
        R.add("star_extinction_v_whole_line_of_sight", s.total["av"], None, None, "mag", "all dust in this direction, an upper limit", s.total["place"])
    ways = "Mann et al. (2015)" if small else "Andrae et al. (2018), Casagrande et al. (2021)" if o["best"] == "g" else "Pecaut & Mamajek (2013)"
    if small:
        give("star_temperature", "teff", "K", "from luminosity and radius", "Stefan-Boltzmann")
    else:
        give("star_temperature", "teff", "K", (f"mean of {sp['n']} spectra"+(" and the colours" if sp.get("colours") else "")+", with the limit of Tayar et al.") if sp else "from the colours BP-RP and G-Ks without dust, limit of Tayar et al.", " ".join(sp["instruments"]) if sp else "Casagrande et al. (2021), table A1")
        give("star_temperature_without_the_limit", "teff_formal", "K", "the same without the limit of Tayar et al.", "star_temperature")
    give("star_luminosity", "light", "solar luminosities", "absolute Ks and its bolometric correction" if small or o["best"] == "k" else "absolute G and its bolometric correction", ways)
    if not small:
        give("star_luminosity_from_g", "light_g", "solar luminosities", "absolute G and its bolometric correction, without the limit", "Andrae et al. (2018), table 4; Casagrande et al. (2021)")
        give("star_luminosity_from_ks", "light_k", "solar luminosities", "absolute Ks and its bolometric correction, without the limit", "Pecaut & Mamajek (2013), table 4")
    give("star_radius", "radius", "solar radii", "from absolute Ks" if small else "from luminosity and temperature, with the limits of Tayar et al.", "Mann et al. (2015), table 1" if small else "Stefan-Boltzmann")
    give("star_mass", "mass", "solar masses", "from absolute Ks" if small or o.get("mass_from_ks") else "from temperature, log g and metals, with its own log g", "Mann et al. (2019), table 6" if small or o.get("mass_from_ks") else "Torres et al. (2010), table 1")
    give("star_density", "rho", "g/cm3", "from mass and radius of the same samples", "star_mass, star_radius")
    give("star_logg", "logg", "dex", "from mass and radius of the same samples", "star_mass, star_radius")
    give("star_absolute_ks", "mk", "mag", "Ks without dust at the distance", "2MASS")
    for k, t in o["temps"].items():
        R.add("star_temperature_from_"+k.lower().replace("-", "_"), t, None, None, "K", f"from the colour {k} without dust", "Casagrande et al. (2021), table A1")
    for k, r in o["choices"].items():
        R.add("star_radius_with_"+re.sub(r"[^a-z0-9]+", "_", k.lower()).strip("_"), r, None, None, "solar radii", f"all as adopted, but with {k}"[:200] if len(k.split()) < 9 else "all as adopted, but one choice changed", f"the adopted choice gives {o['middle']:.4g}")
    if o.get("too_dusty"):
        R.check("star: radius with all dust of the line of sight", "NOT DONE", None, None, o["too_dusty"])


def tell_adopted(R, s, o):
    """Each value that the analysis adopted beside the one worked out here, and its error beside the limits."""
    got = o["samples"]
    name, at, used = s.used[0]
    for what in ("dist", "teff", "radius", "mass", "lum", "rho", "logg", "av"):
        if what not in used:
            continue
        mine = got.get(HERE_IS.get(what, what))
        label, unit = NAMES[what], UNITS[what]
        v, e, formal = used[what]
        saved = dict(value=v, err=e, place=f"{name} {at}")
        if not mine:
            R.check(f"star: {label}", "NOT DONE", saved, None, o.get("mass_refused") or "what this needs is not saved")
            continue
        m, err = near(mine)
        here, far = dict(value=float(f"{m:.6g}"), err=float(f"{err:.3g}"), unit=unit), abs(v-m) > max(2*err, 0 if what == "dist" else e or 0)
        say = f"{(v-m)/err:+.1f} of the error from the value here" if err else f"{v-m:+.3g} from the value here"
        if what == "dist":
            raw_plx = s.get("plx")
            if raw_plx and raw_plx > 0:
                raw = 1000/raw_plx
                if abs(v/raw-1) < 5e-4 and m > 0 and abs(raw/m-1) > 1e-3 and abs(raw-m) > err:
                    far, say = True, f"it is one over the parallax of Gaia DR4 without the bias of {o['bias']:.3f} mas. The distance is {100*(raw/m-1):.1f} % too large, and a radius made from it as well"
            R.check(f"star: {label}", "DIFFERS" if far else "OK", saved, here, say)
            continue
        if what == "av":
            if s.total and v > 1.05*s.total["av"]:
                R.check(f"star: {label}", "DIFFERS", saved, here, f"it is more than all the dust in this direction, {s.total['av']:.3g} mag. The star is then taken as too bright")
                continue
            if o["assumed"]:
                R.check(f"star: {label}", "NOT DONE", saved, None, "no other dust value is saved to compare it with")
                continue
        # Tayar et al. speak of stars like the Sun. For M dwarfs the scatter of the relations of Mann et al. is the least.
        limit, by = (dict(teff=FLOOR["teff"], radius=MANN_R_ERR, mass=.022), "Mann et al. (2015, 2019)") if o["small"] else (FLOOR, "Tayar et al. (2022)")
        limit = limit.get(what)
        if limit and e and v > 0 and e/v < .95*limit:
            R.check(f"star: error of the {label}", "DIFFERS", saved, here, f"{100*e/v:.1f} % is below the limit of {100*limit:.1f} % of {by}"+(", and only called a formal error" if formal else ""))
        elif limit and not e:
            R.check(f"star: error of the {label}", "NOT DONE", saved, here, "no error is saved beside the value")
        # Two sound methods differ by up to about the limit of the scale. Only more than twice that is called a difference.
        R.check(f"star: {label}", "DIFFERS" if far else "OK", saved, here, say+("" if far or abs(v-m) < err else ". That is what another method can give"))


def tell_twice(R, s, o):
    """Radius and temperature come from the same light. Whoever draws them apart counts their errors twice in the luminosity and in what reaches the planet."""
    _, _, used = s.used[0]
    if not all(used.get(k) and used[k][1] for k in ("teff", "radius")):
        return
    t, r, m = (used[k][1]/used[k][0] if used.get(k) and used[k][1] else .05 for k in ("teff", "radius", "mass"))
    light = o["samples"].get("light")
    if not light or near(light)[0] <= 0:
        return
    lum = near(light)[1]/near(light)[0]
    apart = math.hypot(4*t, 2*r)
    seen, first = collections.Counter(), {}
    for name, at, d in s.rows:
        if "/" in name or re.search(OTHERS+"|master", name) or re.search(r"(?i)neigh|compan|null|prior_art|tic_|exofop|raven|toi_table|catalog", at):
            continue
        low = {str(k).lower(): v for k, v in d.items()}
        for k, v in low.items():
            kind = "insolation" if re.fullmatch(r"(?:insol(?:ation)?|s_?p|s_?inc|s_?eff|flux_insol\w*|stellar_flux)(?:_(?:s_?earth|earth|searth|rel|flux|seff|s_?p|adopted))*", k) else "temperature of the planet" if re.fullmatch(r"(?:t_?eq|equilibrium_temp\w*)(?:_(?:k|a0|zero_albedo|ab0|full_redist\w*|adopted))*", k) else "luminosity" if re.fullmatch(OWN["lum"], k) and re.search(HOME, at) and not re.search(NOT_HOME, at) else None
            if not kind:
                continue
            if isinstance(v, dict):
                e = next((abs(number(v[x])) for x in ("std", "err_plus", "err", "error", "adopted_err", "plus", "err_hi") if number(v.get(x))), None)
                v = next((number(v[x]) for x in ("median", "value", "mean") if number(v.get(x)) is not None), None)
            elif isinstance(v, list) and len(v) in (2, 3):
                v, e = number(v[0]), number(v[1])
            else:
                v, e = number(v), error_of(low, k, kind)[0] or number(low.get(k+"_err", low.get(k+"_std")))
            if not v or not e or v <= 0:
                continue
            right, wrong = {"luminosity": (lum, apart), "insolation": (math.hypot(lum, 2/3*m), math.hypot(apart, 2/3*m)), "temperature of the planet": (math.hypot(lum, 2/3*m)/4, math.hypot(apart, 2/3*m)/4)}[kind]
            if right <= 0 or wrong <= 0:
                continue
            twice = e/v > 1.4*right and abs(e/v/wrong-1) < .15
            seen[kind, twice] += 1
            if (kind, twice) in first:
                continue
            first[kind, twice] = len(R.checks)
            R.check(f"star: error of the {kind}", "DIFFERS" if twice else "OK", dict(value=v, err=e, place=f"{name} {at}.{k}"), dict(value=right*v, err=None, unit="the error that it should have"),
                    f"{100*e/v:.1f} % where {100*right:.1f} % are right: the temperature was drawn apart from the radius, though the light of the star ties them together. The error is {e/v/right:.1f} times too large" if twice else f"{100*e/v:.1f} %, and {100*right:.1f} % come out here")


    for key, i in first.items():
        if key[1] and seen[key] > 1:
            R.checks[i]["why"] += f". The same in {seen[key]-1} more places"


def tell_one_star(R, s, o):
    """Do the values belong together, and are they the same in every file?"""
    name, at, used = s.used[0]
    v = {k: x[0] for k, x in used.items() if x[0]}
    for what, need_, f, room in (("lum", ("radius", "teff"), lambda: v["radius"]**2*(v["teff"]/TSUN)**4, .03), ("rho", ("mass", "radius"), lambda: v["mass"]/v["radius"]**3*SUN_DENSITY, .05), ("logg", ("mass", "radius"), lambda: SUN_LOGG+math.log10(v["mass"]/v["radius"]**2), .03)):
        if what in v and all(k in v and v[k] > 0 for k in need_):
            x = f()
            if what != "logg" and x <= 0:
                continue
            off = abs(v[what]-x) if what == "logg" else abs(v[what]/x-1)
            if what == "logg" and used[what][1]:
                room = max(room, .5*used[what][1])    # a log g with an error may be the one of the spectrum
            if what == "lum" and o["small"]:
                room = max(room, 4*(used["teff"][1] or .02*v["teff"])/v["teff"])    # three relations with their own scatter
            R.check(f"star: {NAMES[what]} against {' and '.join(NAMES[k] for k in need_)}", "DIFFERS" if off > room else "OK", dict(value=v[what], err=used[what][1], place=f"{name} {at}"), dict(value=float(f"{x:.5g}"), err=None, unit=UNITS[what]),
                    f"the other two values give {x:.4g}"+(". They do not belong to one star, or one is from another source" if off > room else ""))
    for what in ("teff", "radius", "mass"):
        if what not in v:
            continue
        other = next(((n, a, u[what]) for n, a, u in s.used[1:] if what in u and u[what][0] and n != name and abs(u[what][0]/v[what]-1) > .01), None)
        if other:
            R.check(f"star: one {NAMES[what]} in all files", "DIFFERS", dict(value=v[what], err=used[what][1], place=f"{name} {at}"), dict(value=other[2][0], err=other[2][1], place=f"{other[0]} {other[1]}"), f"the files use two values, {100*(other[2][0]/v[what]-1):+.1f} % apart")


def tell_rounded(R, s):
    """Numbers of Gaia that lost digits on the way, by more than a tenth of their error."""
    for name, at, d in s.rows:
        if "/" in name or re.search(OTHERS, f"{at} {name}") or re.search(r"(?i)dr3", at) or "master" in name:
            continue
        low = {str(k).lower(): v for k, v in d.items()}
        for k in GAIA["plx"]:
            x, e, full = number(low.get(k)), s.get("plx_err"), s.gaia["DR4"].get("plx")
            if x and e and full and full["own"] and abs(x-full["value"]) > .1*e and abs(x-full["value"]) <= .5001*10.**-len((str(low[k])+".").split(".")[1]):
                R.check("star: Gaia parallax as saved", "DIFFERS", dict(value=x, err=e, place=f"{name} {at}.{k}"), dict(value=full["value"], err=e, unit="mas"), f"rounded, by {abs(x-full['value'])/e:.1f} of its error")
                return


def tell_g_and_k(R, o):
    if o["apart"]:
        far, t, e = o["apart"]
        R.check("star: spectra against colours", "DIFFERS" if abs(far) > 3 else "OK", None, dict(value=float(f"{t:.5g}"), err=float(f"{e:.3g}"), unit="K"), f"the colours give a temperature {far:+.1f} times the common error from the spectra")
    if o["small"] or not o["samples"].get("radius_k"):
        return
    (g, eg), (k, ek) = near(o["samples"]["radius_g"]), near(o["samples"]["radius_k"])
    # The temperature is the same in both, so only the light tells them apart.
    ratios = [a/b for a, b in zip(o["samples"]["light_g"], o["samples"]["light_k"]) if b > 0]
    if not ratios:
        return
    ratio, err = near(ratios)
    off = abs(ratio-1) > 3*err
    R.check("star: G against Ks", "DIFFERS" if off else "OK", dict(value=g, err=eg, place="radius from G"), dict(value=k, err=ek, unit="solar radii"),
            f"G gives {100*(ratio-1):+.0f} % light against Ks"+(f", {abs(ratio-1)/err:.1f} times the error" if err else "")+(". A companion, light of a neighbour, a wrong temperature or wrong dust would do that" if off else ""))


def told(s, words):
    """Does the analysis say this anywhere in its own words?"""
    if not hasattr(s, "report"):
        said = lambda o: [o] if isinstance(o, str) else [x for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()) for x in said(v)]
        s.report = " ".join([p.read_text(errors="replace") for p in sorted(s.folder.glob("*.md"))]+[x for p in ("stage2_verdict.json", "release_contract.json") if (s.folder/p).is_file() for x in said(json.loads((s.folder/p).read_text(errors="replace")))])
    return re.search(words, s.report)


def pairs_of(folder):
    """Partners that Gaia DR4 itself names in its table of pairs, each with its distance and brightness from the list of neighbours."""
    p = Path(folder)/"catalogues.json"
    row = ((json.loads(p.read_text()).get("gaia_dr4") or {}).get("nss_multiplicity") or {}) if p.is_file() else {}
    names = re.findall(r"[0-9]{15,19}", str(row.get("related_sources") or ""))
    near_ = {}
    q = Path(folder)/"gaia_dr4_neighbours.csv"
    if names and q.is_file():
        with q.open(newline="") as f:
            near_ = {r["source_id"]: r for r in csv.DictReader(f)}
    return [(n, *(float(near_[n][k]) if n in near_ and near_[n].get(k) else None for k in ("arcsec", "phot_g_mean_mag"))) for n in names]


WIDE_PAIR = 1.5    # arcsec: Collier et al. (2026, section 4.7) leave a target out for a companion nearer than this


def only_seen_apart(folder):
    """Does the flag of Gaia mean no more than a second star that it sees apart, farther than 1.5 arcsec? Such a star is a neighbour and is counted as one. KOI-4657: two stars 2.1 arcsec apart, and nothing that one star would not do.
    Any orbit, any acceleration and any change of speed in the tables of Gaia stays a sign: TOI-6493 has an orbit of 3.067 days, the very period of its dips."""
    p = Path(folder)/"catalogues.json"
    both = json.loads(p.read_text()) if p.is_file() else {}
    if any((both.get(g) or {}).get(t) for g in ("gaia_dr4", "gaia_dr3") for t in ("nss_two_body_orbit", "nss_acceleration_astro", "nss_non_linear_spectro", "nss_vim_fl")):
        return False
    far = [a for _, a, _ in pairs_of(folder)]
    return bool(far) and all(a is not None and a >= WIDE_PAIR for a in far)


def orbit_of(folder):
    """The orbit that Gaia DR4 gives for a star that is not single, in words, from the saved row."""
    p = Path(folder)/"catalogues.json"
    row = ((json.loads(p.read_text()).get("gaia_dr4") or {}).get("nss_two_body_orbit") or {}) if p.is_file() else {}
    row = row[0] if isinstance(row, list) and row else row if isinstance(row, dict) else {}
    x = {k: number(row[k]) if row.get(k) else None for k in ("period", "semi_amplitude_primary", "significance")}
    if not x["period"]:
        return ""
    return f": an orbit of {x['period']:.4g} days (solution {row.get('solution_type')}"+(f", velocity up and down by {x['semi_amplitude_primary']:.2g} km/s" if x["semi_amplitude_primary"] else "")+(f", {x['significance']:.1f} sigma" if x["significance"] else "")+")"


def tell_companion(R, s):
    """Signs that the star is not alone. A sign is no proof, but it has to be said."""
    signs = []
    ruwe = s.get("ruwe")
    numeric = []
    if (s.folder/"identity.json").is_file():
        rows = companion_numbers.measure(s.folder)
        numeric = list(companion_numbers.checks(rows))
        R.checks.extend(numeric)
        ruwe = next(r["value"] for r in rows if r["metric"]=="DR4.ruwe")
    elif ruwe and ruwe > companion_numbers.RUWE:
        signs.append((f"RUWE {ruwe:.2f} is above {companion_numbers.RUWE}, so one star does not fit the astrometry", r"(?i)ruwe"))
    if (s.get("nss") or s.get("nss", "DR3")) and not only_seen_apart(s.folder):
        signs.append(("Gaia lists it as a non-single star"+orbit_of(s.folder), r"(?i)non.?single|NSS|resolved.?pair|wide.?binar|bound.{0,20}companion"))
    p, gof, n, template = (s.get(k) for k in ("rv_p", "rv_gof", "rv_n", "template"))
    if None not in (p, gof, n) and p <= .01 and gof > 4 and n >= 10 and (template is None or 3900 <= template <= 8000):
        signs.append((f"the velocities of Gaia vary (p = {p:.1g}, goodness {gof:.1f}, {n:.0f} transits; the test of Katz et al. 2023)", r"(?i)rv_chisq|velocit\w+ var|SB1|SB2|spectroscopic binary|rv.{0,20}varia"))
    if s.get("sb2") or (s.get("lines") or 0) > .1:
        signs.append((f"Gaia saw double lines in {100*(s.get('lines') or 1):.0f} % of the spectra", r"(?i)double.?line|SB2|spectroscopic binary"))
    by = collections.defaultdict(list)
    for x in s.spectra:
        if x["rv"] is not None and x["rv_err"]:
            by[x["instrument"]].append(x)
    for who, x in by.items():
        if len(x) > 1:
            v, e = max(y["rv"] for y in x)-min(y["rv"] for y in x), math.sqrt(2)*max(max(y["rv_err"] for y in x), .1)
            if v > 5*e:
                signs.append((f"the velocities of {who} differ by {v:.2f} km/s", r"(?i)velocit\w+ var|SB1|SB2|spectroscopic binary|rv.{0,20}varia"))
    for name, apart_, g in pairs_of(s.folder):
        where = f"Gaia DR4 lists the star as a pair with {name}"+(f", {apart_:.2f} arcsec away" if apart_ is not None else "")+(f", magnitude {g:.1f}" if g is not None else "")
        if apart_ is not None and apart_ >= 1.5:    # wide enough to be a neighbour, and the images have to exclude it
            R.check("star: a partner that Gaia sees apart", "OK", None, dict(value=apart_, err=None, unit="arcsec"), where+". It counts as a neighbour")
        else:
            signs.append((where, r"(?i)nss_multiplicity|resolved.?pair|bound.{0,20}companion"))
    if ruwe is None:
        R.check("star: signs of a companion", "NOT DONE", None, None, "no RUWE is saved")
    for what, words in signs:
        said = bool(told(s, words)) and not (s.folder/"identity.json").is_file()    # a record of the new pipeline has no report that could have dealt with it
        R.check("star: sign of a companion", "OK" if said else "DIFFERS", None, dict(value=ruwe, err=None, unit="RUWE"), what+("" if (s.folder/"identity.json").is_file() else ". The analysis speaks of it" if said else ". The report of the analysis does not say so"))
    if ruwe is not None and not signs and not any(c["state"]=="DIFFERS" for c in numeric):
        R.check("star: signs of a companion", "OK", None, dict(value=ruwe, err=None, unit="RUWE"), f"RUWE {ruwe:.2f}, and no sign in the measurements available")


def tell_turning(R, s, o):
    """A star cannot turn more slowly than its line width allows: P < 2 pi R / (v sin i)."""
    sp = o["spectrum"]
    spin = sp and sp["vsini"]
    if not spin or spin[0] < 3 or not o["samples"].get("radius"):
        return
    r, er = near(o["samples"]["radius"])
    most, sure = 50.59*r/spin[0], 50.59*(r+2*er)/max(.5, spin[0]-3*spin[1])
    R.add("star_longest_rotation_period", most, None, None, "d", "2 pi R over v sin i of the spectra", f"v sin i = {spin[0]:.3g} +/- {spin[1]:.2g} km/s, {' '.join(sp['instruments'])}")
    seen = set()
    for name, at, d in s.rows:
        if "/" in name or "master" in name or re.search(r"(?i)neigh|compan|exofop|planet|candidate", at):
            continue
        for k, v in d.items():
            n = number(v)
            if n and n > .3 and re.search(r"(?i)rot|lomb|gls", f"{at}.{k}") and re.fullmatch(r"(?i)(?:ls_|gls_)?(?:best|peak|ls_peak|p_?rot|prot|ls_prot|best_rotation|rotation|adopted_rotation)_?(?:period)?(?:_?d(?:ays)?)?(?:_adopted)?", str(k)) and round(n, 2) not in seen:
                seen.add(round(n, 2))
                R.check("star: rotation period", "DIFFERS" if n > sure else "OK", dict(value=n, err=None, place=f"{name} {at}.{k}"), dict(value=float(f"{most:.4g}"), err=None, unit="d at most"), f"v sin i = {spin[0]:.3g} km/s and the radius allow at most {most:.1f} days"+(f", {sure:.1f} with three times the error of the speed" if n > most else "")+(". Either it is not the rotation, or the lines are not wide from rotation alone" if n > sure else ""))


def tell_crowded(R, s, o):
    """Stars so close that 2MASS or the Gaia photometer took them together."""
    some = close_stars(s, 4.)
    if some is None:
        R.check("star: crowding", "NOT DONE", None, None, "no list of the neighbours in Gaia is saved")
        return
    near_, light = some, sum(light_ratio(x["dg"]) for x in some)
    R.add("star_light_of_others_within_4_arcsec", light, None, None, "of its own in G", "stars of Gaia this close are one star for 2MASS", "saved Gaia rows")
    sep = min((x["far"] for x in near_), default=None)
    R.check("star: crowding", "DIFFERS" if light > .03 and not told(s, r"(?i)blend|companion|dilut|neighbou?r") else "OK", None, dict(value=float(f"{light:.3g}"), err=None, unit="of the light"), f"{len(near_)} stars within 4 arcsec with {100*light:.1f} % of its light"+(f", the nearest at {sep:.1f} arcsec" if near_ else "")+"".join(f". {w}" for w in ((o or {}).get("alone") or {}).get("why", []))+(". What is worked out here is without it" if ((o or {}).get("alone") or {}).get("why") else ""))


def tell_dust(R, s, o):
    for d in s.false_total[:1]:
        R.check("star: what is called the whole line of sight", "DIFFERS", dict(value=d["av"], err=None, place=d["place"]), None, "this is the reddening of the TESS catalogue, which ends at the star. It is no upper limit, and nothing may be tested against it")


def run(folder, total=None):
    s = Star(Path(folder), total)
    s.folder = Path(folder)
    R, o = Report(), None
    try:
        o = work_out(s)
    except ValueError as exc:
        R.check("star: everything that needs light and distance", "NOT DONE", None, None, str(exc))
    if o:
        say_values(R, s, o)
        if o["assumed"]:
            R.check("star: dust", "NOT DONE", None, dict(value=o["av0"], err=None, unit="mag"), o["assumed"])
        for tell in (tell_adopted, tell_twice, tell_one_star) if s.used else ():
            tell(R, s, o)
        tell_g_and_k(R, o)
        tell_dust(R, s, o)
        tell_turning(R, s, o)
    if not s.used and not (s.folder/"identity.json").is_file():    # a new star has no older analysis
        R.check("star: values that the analysis adopted", "NOT DONE", None, None, "no group of adopted values was found in the files")
    if s.unread:
        R.check("star: files that cannot be read", "DIFFERS", None, None, ", ".join(s.unread[:9]))
    tell_rounded(R, s)
    tell_companion(R, s)
    tell_crowded(R, s, o)
    return R


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("folder", type=Path, help="the folder of the analysis, which is only read")
    ap.add_argument("out", type=Path, help="where star.json goes")
    ap.add_argument("--dust", type=float, metavar="AV", help="extinction of the whole line of sight in V, 3.1 E(B-V) of Schlafly & Finkbeiner, where the analysis did not save it")
    args = ap.parse_args(argv)
    began = time.time()
    try:
        need(args.folder.is_dir(), f"no folder {args.folder}")
        need(not args.out.resolve().is_relative_to(args.folder.resolve()) or (args.folder/"identity.json").is_file() and args.out.resolve() == args.folder.resolve()/"star", "the results must not go into the folder of the analysis")
        R = run(args.folder, args.dust)
    except ValueError as exc:
        print("HOLD", exc)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    what = f"The star of {args.folder.resolve().name} worked out again from the saved catalogue rows by star.py. No number was typed."
    (args.out/"star.json").write_text(json.dumps(dict(what_this_is=what, values=R.values, checks=R.checks), indent=1, allow_nan=False)+"\n")
    for c in R.checks:
        print(f"{c['state']:8} {c['what']}: {c['why']}")
    print(f"{len(R.values)} values, {collections.Counter(c['state'] for c in R.checks)['DIFFERS']} differ, {time.time()-began:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
