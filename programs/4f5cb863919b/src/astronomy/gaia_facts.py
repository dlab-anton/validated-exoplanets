#!/usr/bin/env python3
"""Deterministic Gaia DR3 and DR4 image-shape, companion, and RV facts from a record.

Reads catalogues.json from a star's record folder (read-only) and looks up same-brightness
ranks exclusively from the frozen table src/astronomy/gaia_shape_ranks.json (no directory
scanning at judge time). Quotes only published limits from locally verified papers and
never says "no obstacle".

To regenerate the frozen rank table from a records shelf:
  tools/gaia_facts --write-ranks /mnt/storage/autolab/flow/records
"""
from __future__ import annotations

import argparse
import bisect
import csv
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import sys

DEFAULT_RANKS_TABLE = Path(__file__).resolve().with_name("gaia_shape_ranks.json")

# Published limits quoted only from papers present in the local library/sources.
PUBLISHED_LIMITS = {
    "image_shape": (
        "Told only. El-Badry et al. (2021 §5) and Kervella et al. (2022) use ipd_gof_harmonic_amplitude and "
        "ipd_frac_multi_peak to choose clean DR3 astrometry, not to reject planets; no published validation has a limit for them. "
        "DR4 §25.1.1 gives none either. Brightness ranks are descriptive only. "
        "Quiet IPD/RUWE does not rule out a companion."
    ),
    "rv_variability": (
        "Katz et al. (2023 Sec. 3.7 & 11): variable if rv_nb_transits >= 10, "
        "rv_template_teff in [3900, 8000] K, rv_chisq_pvalue <= 0.01, rv_renormalised_gof > 4, "
        "for grvs_mag <= 12 mag; Binnenfeld et al. (2026): DR3 rv_chisq_pvalue < 0.01 "
        "(does not by itself link RV variability to the transit); "
        "Blomme et al. (2026): DR4 rv_assumed_sb2, fraction_double_lined, rv_invalid_reason."
    ),
}

_IMAGE_FIELDS_DR3 = (
    "ruwe",
    "ipd_gof_harmonic_amplitude",
    "ipd_gof_harmonic_phase",
    "ipd_frac_multi_peak",
    "ipd_frac_odd_win",
    "astrometric_excess_noise",
    "astrometric_excess_noise_sig",
)
_IMAGE_FIELDS_DR4 = _IMAGE_FIELDS_DR3 + ("ipd_frac_high_gof", "blended")
_RV_FIELDS_DR3 = (
    "radial_velocity",
    "radial_velocity_error",
    "rv_nb_transits",
    "rv_chisq_pvalue",
    "rv_renormalised_gof",
    "rv_amplitude_robust",
    "grvs_mag",
    "rv_template_teff",
)
_RV_FIELDS_DR4 = _RV_FIELDS_DR3 + (
    "rv_assumed_sb2",
    "fraction_double_lined",
    "rv_invalid_reason",
)
_VARI_RV_FIELDS = (
    "num_selected_rv",
    "time_duration_rv",
    "range_rv",
    "trimmed_range_rv",
    "std_dev_rv",
    "mad_rv",
    "std_dev_over_rms_err_rv",
    "abbe_rv",
)
_NSS_TABLES = (
    "nss_resolved_pair",
    "nss_two_body_orbit",
    "nss_multiplicity",
    "nss_acceleration_astro",
    "nss_non_linear_spectro",
)
_NSS_KEEP = {
    "nss_resolved_pair": (
        "nss_solution_type", "solution_type", "source_id_1", "source_id_2",
        "source_id_secondary", "separation", "separation_error", "separation_au",
        "position_angle", "position_angle_error", "delta_g", "delta_mag",
        "significance", "significance_of_additional_parameters",
    ),
    "nss_two_body_orbit": (
        "nss_solution_type", "solution_type", "period", "period_error",
        "eccentricity", "eccentricity_error", "semi_amplitude_primary",
        "semi_amplitude_primary_error", "center_of_mass_velocity",
        "significance", "goodness_of_fit",
    ),
    "nss_multiplicity": (
        "nss_solution_type", "solution_type", "number_of_pairs", "related_sources",
        "partner_source_id", "separation", "delta_g", "n_components", "multiplicity",
    ),
    "nss_acceleration_astro": (
        "nss_solution_type", "solution_type", "accel_ra", "accel_ra_error",
        "accel_dec", "accel_dec_error", "significance",
    ),
    "nss_non_linear_spectro": (
        "nss_solution_type", "solution_type", "rv_slope", "rv_slope_error",
        "significance",
    ),
}

# Finding matchers: narrow, high-precision triggers for the three Gaia topics.
_RE_IMAGE_STRICT = re.compile(
    r"\b(?:ipd_gof_harmonic(?:_amplitude|_phase)?|ipd_frac_(?:multi_peak|odd_win|high_gof)|"
    r"ipd\s+harm(?:onic)?|harmonic\s+amplitude|multi[_ ]peak|odd[_ ]win|"
    r"astrometric_excess_noise(?:_sig)?)\b|"
    r"shape of the star in gaia|gaia\s+images?\s+hints?",
    re.I,
)
_RE_COMPANION_STRICT = re.compile(
    r"\b(?:nss_(?:resolved_pair|two_body_orbit|multiplicity|"
    r"acceleration_astro|non_linear_spectro))\b|"
    r"gaia\s*(?:e?dr[234])?\s*(?:non[- ]single(?:[- ]star)?|nss\b|resolved\s+pair|"
    r"astrometric\s+(?:binary|companion|acceleration)|acceleration[- ]and[- ]jerk|"
    r"companion[- ]census|stellar[- ]companion)",
    re.I,
)
_RE_RV_STRICT = re.compile(
    r"\b(?:rv_chisq_pvalue|rv_renormalised_gof|rv_amplitude_robust|rv_assumed_sb2|"
    r"fraction_double_lined|vari_rad_vel(?:_statistics)?|all_source_rvs|"
    r"rv_invalid_reason|dpac_agrees)\b|"
    r"gaia\s*(?:e?dr[234])?\s*(?:epoch[- ]?)?(?:rv|radial[- ]velocit\w*)\b",
    re.I,
)
_RE_IMAGE_READER = re.compile(
    r"\bruwe\b|(?:gaia[^.\n]{0,60}\b(?:ipd|psf\s+elongat\w*|elongated|aen)\b)|"
    r"(?:\b(?:ipd|aen)\b[^.\n]{0,60}gaia)",
    re.I,
)
_RE_COMPANION_READER = re.compile(
    r"\bnon_single_star\b|gaia\s*(?:e?dr[234])?\s*single[- ]star",
    re.I,
)
_RE_RV_READER = re.compile(
    r"katz\s+et\s+al\.?\s*\(?2023\)?",
    re.I,
)
_RE_GAIA_LINE = re.compile(
    r"ipd_|ipd\s+harm|harmonic\s+amplitude|shape of the star in gaia|gaia\s+images?\s+hints|"
    r"nss_|rv_chisq|rv_renormalised|rv_amplitude|rv_assumed|vari_rad_vel|all_source_rvs|"
    r"dpac_agrees|gaia\s*(?:e?dr[234])?\s*(?:epoch[- ]?)?(?:rv|radial|non[- ]single|companion|acceleration)"    # in logical_rows.small
)

# In-memory cache of loaded frozen rank tables keyed by (resolved_path, mtime_ns).
_RANKS_CACHE: dict[tuple, tuple[dict, str]] = {}


def _parse_val(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v if math.isfinite(v) else None
    s = str(v).strip()
    if not s or s.lower() in ("null", "none", "nan", "inf", "-inf"):
        return None
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    try:
        if re.fullmatch(r"[+-]?\d+", s):
            return int(s)
        f = float(s)
        return f if math.isfinite(f) else None
    except ValueError:
        return s


def _as_dict(obj) -> dict:
    if isinstance(obj, dict):
        return obj
    if isinstance(obj, list) and obj and isinstance(obj[0], dict):
        return obj[0]
    return {}


def _as_rows(obj) -> list[dict]:
    if isinstance(obj, dict):
        return [obj] if obj else []
    if isinstance(obj, list):
        return [x for x in obj if isinstance(x, dict)]
    return []


def _merge_fields(primary: dict, secondary: dict, keys: tuple[str, ...]) -> dict:
    out = {}
    for k in keys:
        val = _parse_val(primary.get(k))
        if val is None and secondary:
            val = _parse_val(secondary.get(k))
        if val is not None:
            out[k] = val
    return out


def _compact_nss(section: dict) -> dict:
    out = {}
    star = _as_dict(section.get("star"))
    flags = _as_dict(section.get("all_source_flags"))
    nss_flag = _parse_val(star.get("non_single_star"))
    if nss_flag is None:
        nss_flag = _parse_val(flags.get("non_single_star"))
    if nss_flag is not None:
        out["non_single_star"] = nss_flag
    for table in _NSS_TABLES:
        rows = _as_rows(section.get(table))
        if not rows:
            continue
        keep = _NSS_KEEP[table]
        cleaned = []
        for r in rows[:4]:
            item = {k: _parse_val(r.get(k)) for k in keep if _parse_val(r.get(k)) is not None}
            if not item:
                item = {k: _parse_val(v) for k, v in list(r.items())[:8] if _parse_val(v) is not None}
            if item:
                cleaned.append(item)
        if cleaned:
            out[table] = cleaned if len(cleaned) > 1 else cleaned[0]
    absent = [t for t in (section.get("tables_without_the_star") or ()) if isinstance(t, str) and t.startswith("nss_")]
    if absent:
        out["nss_tables_without_the_star"] = sorted(set(absent))
    return out


def _extract_release(section: dict, release: str) -> dict | None:
    if not isinstance(section, dict) or not section:
        return None
    star = _as_dict(section.get("star"))
    astro = _as_dict(section.get("all_source_astrometry"))
    rvs = _as_dict(section.get("all_source_rvs"))
    vari = _as_dict(section.get("vari_rad_vel_statistics"))
    if not (star or astro or rvs):
        return None
    sid = star.get("source_id") or astro.get("source_id") or rvs.get("source_id")
    g_mag = _parse_val(star.get("phot_g_mean_mag"))
    img_keys = _IMAGE_FIELDS_DR3 if release == "dr3" else _IMAGE_FIELDS_DR4
    rv_keys = _RV_FIELDS_DR3 if release == "dr3" else _RV_FIELDS_DR4
    image_shape = _merge_fields(star, astro, img_keys)
    rv = _merge_fields(rvs, star, rv_keys) if release == "dr4" else _merge_fields(star, rvs, rv_keys)
    if vari:
        vsub = {k: _parse_val(vari.get(k)) for k in _VARI_RV_FIELDS if _parse_val(vari.get(k)) is not None}
        if vsub:
            rv["vari_rad_vel_statistics"] = vsub
    companion = _compact_nss(section)
    out = {}
    if sid not in (None, ""):
        out["source_id"] = str(sid).strip()
    if g_mag is not None:
        out["phot_g_mean_mag"] = g_mag
    if image_shape:
        out["image_shape"] = image_shape
    if companion:
        out["companion"] = companion
    if rv:
        out["rv"] = rv
    return out or None


def _quantile(sorted_vals: list[float], q: float) -> float:
    idx = (len(sorted_vals) - 1) * q
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (idx - lo)


def _shelf_files(shelf_dir: Path, release: str) -> list[Path]:
    fname = f"gaia_{release}_neighbours.csv"
    if shelf_dir.is_file():
        return [shelf_dir]
    if not shelf_dir.is_dir():
        return []
    direct = shelf_dir / fname
    if direct.is_file():
        return [direct]
    return sorted(p for p in shelf_dir.glob(f"*/{fname}") if p.is_file())


def build_frozen_ranks(
    shelf_dir: str | Path,
    *,
    step_mag: float = 0.5,
    half_mag: float = 0.5,
    min_sample: int = 50,
    date_str: str | None = None,
) -> dict:
    """Build the frozen same-brightness Gaia rank table from a records shelf."""
    root = Path(shelf_dir)
    table: dict = dict(
        date=date_str or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        step_mag=step_mag,
        half_mag=half_mag,
        min_sample=min_sample,
    )
    for rel in ("dr3", "dr4"):
        files = _shelf_files(root, rel)
        hasher = hashlib.sha256()
        seen: set[str] = set()
        rows: list[tuple[float, float | None, float | None]] = []
        for f in files:
            raw = f.read_bytes()
            label = f.name if len(files) == 1 else f"{f.parent.name}/{f.name}"
            hasher.update(label.encode("utf-8"))
            hasher.update(b"\0")
            hasher.update(raw)
            text = raw.decode("utf-8-sig", errors="replace")
            for r in csv.DictReader(text.splitlines()):
                sid = (r.get("source_id") or "").strip()
                if not sid or sid in seen:
                    continue
                g = _parse_val(r.get("phot_g_mean_mag"))
                if not isinstance(g, (int, float)):
                    continue
                amp = _parse_val(r.get("ipd_gof_harmonic_amplitude"))
                ruwe = _parse_val(r.get("ruwe"))
                seen.add(sid)
                rows.append((
                    float(g),
                    float(amp) if isinstance(amp, (int, float)) else None,
                    float(ruwe) if isinstance(ruwe, (int, float)) else None,
                ))
        rows.sort(key=lambda item: item[0])
        gs = [item[0] for item in rows]
        bins: dict[str, dict] = {}
        if gs:
            c_min = math.floor(gs[0] / step_mag) * step_mag
            c_max = math.ceil(gs[-1] / step_mag) * step_mag
            k = 0
            while True:
                centre = round(c_min + k * step_mag, 4)
                if centre > c_max + 1e-9:
                    break
                k += 1
                lo = bisect.bisect_left(gs, centre - half_mag)
                hi = bisect.bisect_right(gs, centre + half_mag)
                sl = rows[lo:hi]
                entry: dict = {}
                for metric, idx in (("ipd_gof_harmonic_amplitude", 1), ("ruwe", 2)):
                    vals = sorted(item[idx] for item in sl if item[idx] is not None)
                    n = len(vals)
                    if n < min_sample:
                        continue
                    qs = [round(_quantile(vals, p / 100.0), 5) for p in range(101)]
                    m_entry: dict = dict(n=n, q=qs)
                    if metric == "ipd_gof_harmonic_amplitude":
                        gt01 = n - bisect.bisect_right(vals, 0.1)
                        m_entry["frac_gt_0_1"] = round(gt01 / n, 4)
                    entry[metric] = m_entry
                if entry:
                    bins[f"{centre:.1f}"] = entry
        table[rel] = dict(
            files=len(files),
            unique_stars=len(rows),
            shelf_sha256=hasher.hexdigest(),
            bins=bins,
        )
    return table


def write_frozen_ranks(
    shelf_dir: str | Path,
    out_path: str | Path = DEFAULT_RANKS_TABLE,
    *,
    step_mag: float = 0.5,
    half_mag: float = 0.5,
    min_sample: int = 50,
    date_str: str | None = None,
) -> tuple[Path, dict]:
    """Compute and write the frozen rank table JSON."""
    table = build_frozen_ranks(
        shelf_dir,
        step_mag=step_mag,
        half_mag=half_mag,
        min_sample=min_sample,
        date_str=date_str,
    )
    dest = Path(out_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(table, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    _RANKS_CACHE.clear()
    return dest, table


def _load_frozen_ranks(ranks_table: Path | None) -> tuple[dict | None, str | None]:
    if ranks_table is None or not ranks_table.is_file():
        return None, None
    key = (str(ranks_table.resolve()), ranks_table.stat().st_mtime_ns)
    cached = _RANKS_CACHE.get(key)
    if cached is not None:
        return cached
    raw = ranks_table.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    try:
        doc = json.loads(raw.decode("utf-8"))
    except Exception:
        return None, None
    if not isinstance(doc, dict):
        return None, None
    _RANKS_CACHE[key] = (doc, sha)
    return doc, sha


def _percentile_from_quantiles(q: list[float], val: float) -> float:
    if val <= q[0]:
        return 0.0
    if val >= q[-1]:
        return 100.0
    lo = bisect.bisect_left(q, val)
    hi = bisect.bisect_right(q, val)
    if lo < hi:
        return round(0.5 * (lo + hi - 1), 1)
    q0, q1 = q[lo - 1], q[lo]
    if q1 <= q0:
        return float(lo)
    return round((lo - 1) + (val - q0) / (q1 - q0), 1)


def _rank_from_table(
    table: dict | None,
    *,
    release: str,
    g_mag: float | None,
    values: dict,
) -> dict:
    if g_mag is None or not isinstance(g_mag, (int, float)):
        return dict(omitted=f"no Gaia {release.upper()} G magnitude recorded")
    if table is None:
        return dict(omitted=f"no frozen Gaia {release.upper()} rank table available")
    rel_block = table.get(release)
    bins = (rel_block or {}).get("bins") if isinstance(rel_block, dict) else None
    if not bins:
        return dict(omitted=f"no Gaia {release.upper()} bins in frozen rank table")
    step_mag = float(table.get("step_mag") or 0.5)
    centres = sorted((float(k), k) for k in bins)
    best_c, best_key = min(centres, key=lambda pair: abs(pair[0] - g_mag))
    if abs(best_c - g_mag) > 0.5 * step_mag + 1e-9:
        lo_c, hi_c = centres[0][0], centres[-1][0]
        if g_mag < lo_c - 0.5 * step_mag or g_mag > hi_c + 0.5 * step_mag:
            reason = f"G={g_mag:.2f} is outside frozen Gaia {release.upper()} rank table [{lo_c:.1f}..{hi_c:.1f}]"
        else:
            reason = f"no frozen Gaia {release.upper()} rank bin within {0.5 * step_mag:.2f} mag of G={g_mag:.2f}"
        return dict(omitted=reason)
    bin_data = bins[best_key]
    out: dict = dict(g_centre=best_c)
    any_ranked = False
    for metric in ("ipd_gof_harmonic_amplitude", "ruwe"):
        val = values.get(metric)
        m_data = bin_data.get(metric)
        if not isinstance(val, (int, float)):
            continue
        if not isinstance(m_data, dict) or not m_data.get("q"):
            out[metric] = dict(omitted=f"fewer than {table.get('min_sample', 50)} stars at G={best_key}")
            continue
        q = m_data["q"]
        stat: dict = dict(
            percentile=_percentile_from_quantiles(q, float(val)),
            n=m_data["n"],
            median=round(q[50], 4),
            p95=round(q[95], 4),
        )
        if metric == "ipd_gof_harmonic_amplitude" and "frac_gt_0_1" in m_data:
            stat["frac_gt_0_1"] = m_data["frac_gt_0_1"]
        out[metric] = stat
        any_ranked = True
    if not any_ranked:
        return dict(omitted=f"no rankable Gaia {release.upper()} image-shape values recorded")
    return out


def gaia_fact(
    record_dir: str | Path | None,
    *,
    ranks_table: str | Path | None = DEFAULT_RANKS_TABLE,
) -> dict | None:
    """Build a deterministic Gaia DR3+DR4 fact dict from record_dir/catalogues.json."""
    if not record_dir:
        return None
    rec = Path(record_dir)
    cat_path = rec / "catalogues.json"
    if not cat_path.is_file():
        return None
    raw = cat_path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    try:
        cat = json.loads(raw.decode("utf-8"))
    except Exception:
        return None
    if not isinstance(cat, dict):
        return None
    dr3 = _extract_release(cat.get("gaia_dr3"), "dr3")
    dr4 = _extract_release(cat.get("gaia_dr4"), "dr4")
    if dr3 is None and dr4 is None:
        return None

    rpath = Path(ranks_table) if ranks_table is not None else None
    table, table_sha = _load_frozen_ranks(rpath)
    ranks = {}
    for rel, data in (("dr3", dr3), ("dr4", dr4)):
        if data is None:
            continue
        ranks[rel] = _rank_from_table(
            table,
            release=rel,
            g_mag=data.get("phot_g_mean_mag"),
            values=data.get("image_shape") or {},
        )

    fact: dict = dict(
        source_file=str(cat_path),
        sha256=sha,
        dr3=dr3,
        dr4=dr4,
        same_brightness_rank=ranks,
        published_limits=PUBLISHED_LIMITS,
    )
    if table is not None and rpath is not None:
        fact["ranks_table"] = dict(
            file=str(rpath),
            sha256=table_sha,
            date=table.get("date"),
            dr3_files=(table.get("dr3") or {}).get("files"),
            dr3_unique_stars=(table.get("dr3") or {}).get("unique_stars"),
            dr3_shelf_sha256=(table.get("dr3") or {}).get("shelf_sha256"),
            dr4_files=(table.get("dr4") or {}).get("files"),
            dr4_unique_stars=(table.get("dr4") or {}).get("unique_stars"),
            dr4_shelf_sha256=(table.get("dr4") or {}).get("shelf_sha256"),
        )
    return fact


@lru_cache(4)
def _gaia_lines(text):
    """The lines of a long text that speak of Gaia, looked for once and not for every finding about it."""
    import logical_rows    # here, because tools/gaia_facts runs this file by itself
    return [line for line, low in zip(text.splitlines(), logical_rows.small(text).splitlines()) if _RE_GAIA_LINE.search(low)]


def finding_asks_gaia(finding: dict, hit: dict | None = None, row: dict | None = None) -> tuple[str, ...]:
    """Return matched Gaia fact aspects ('image_shape', 'companion', 'rv') for a finding, or ()."""
    reader_text = "\n".join(
        p for p in (
            str(finding.get("quote") or ""),
            str(finding.get("rule") or ""),
            str(finding.get("where") or ""),
        ) if p
    )
    hit_parts = []
    if isinstance(hit, dict):
        if hit.get("title"):
            hit_parts.append(str(hit["title"]))
        ex = str(hit.get("excerpt") or "")
        if len(ex) <= 3000:
            hit_parts.append(ex)
        else:
            hit_parts.extend(_gaia_lines(ex))
    if isinstance(row, dict):
        cols = row.get("columns") or ()
        if cols:
            hit_parts.append(" ".join(str(c) for c in cols))
    all_text = "\n".join(p for p in (reader_text, *hit_parts) if p)
    if not all_text:
        return ()
    aspects = []
    if _RE_IMAGE_STRICT.search(all_text) or (reader_text and _RE_IMAGE_READER.search(reader_text)):
        aspects.append("image_shape")
    if _RE_COMPANION_STRICT.search(all_text) or (reader_text and _RE_COMPANION_READER.search(reader_text)):
        aspects.append("companion")
    if _RE_RV_STRICT.search(all_text) or (reader_text and _RE_RV_READER.search(reader_text)):
        aspects.append("rv")
    return tuple(aspects)


def format_for_judge(fact: dict, aspects: tuple[str, ...] = ("image_shape", "companion", "rv")) -> str:
    """Short, stable, aspect-scoped lookup string for the judge prompt (no volatile hashes/paths)."""
    want_img = ("image_shape" in aspects) or ("companion" in aspects) or (not aspects)
    want_comp = ("companion" in aspects) or (not aspects)
    want_rv = ("rv" in aspects) or (not aspects)

    payload: dict = {}
    for rel in ("dr3", "dr4"):
        src = fact.get(rel)
        if not src:
            continue
        sub: dict = {}
        if want_img and src.get("phot_g_mean_mag") is not None:
            sub["phot_g_mean_mag"] = src["phot_g_mean_mag"]
        if want_img and src.get("image_shape"):
            sub["image_shape"] = src["image_shape"]
        if want_comp and src.get("companion"):
            sub["companion"] = src["companion"]
        if want_rv and src.get("rv"):
            sub["rv"] = src["rv"]
        if sub:
            payload[rel] = sub

    if want_img and fact.get("same_brightness_rank"):
        payload["same_brightness_rank"] = fact["same_brightness_rank"]

    limits: dict = {}
    if want_img:
        limits["image_shape"] = PUBLISHED_LIMITS["image_shape"]
    if want_rv:
        limits["rv_variability"] = PUBLISHED_LIMITS["rv_variability"]
    if limits:
        payload["published_limits"] = limits

    return "Gaia DR3/DR4 record lookup (catalogues.json) " + json.dumps(
        payload, ensure_ascii=False, separators=(",", ":")
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("record_dir", nargs="?", type=Path, help="star record directory containing catalogues.json")
    ap.add_argument(
        "--ranks-table",
        type=Path,
        default=DEFAULT_RANKS_TABLE,
        help="frozen Gaia rank table JSON (default: src/astronomy/gaia_shape_ranks.json)",
    )
    ap.add_argument(
        "--write-ranks",
        type=Path,
        default=None,
        metavar="SHELF_DIR",
        help="regenerate the frozen rank table from SHELF_DIR/*/gaia_dr*_neighbours.csv and exit",
    )
    ap.add_argument("--step-mag", type=float, default=0.5, help="G-centre step in mag (default 0.5)")
    ap.add_argument("--half-mag", type=float, default=0.5, help="G-window half-width in mag (default 0.5)")
    ap.add_argument("--min-sample", type=int, default=50, help="minimum stars per bin (default 50)")
    ap.add_argument("--compact", action="store_true", help="print compact single-line JSON")
    args = ap.parse_args(argv)

    if args.write_ranks is not None:
        dest, table = write_frozen_ranks(
            args.write_ranks,
            out_path=args.ranks_table,
            step_mag=args.step_mag,
            half_mag=args.half_mag,
            min_sample=args.min_sample,
        )
        print(
            f"wrote {dest} (date={table['date']}, "
            f"dr3={table['dr3']['files']} files/{table['dr3']['unique_stars']} stars/{len(table['dr3']['bins'])} bins, "
            f"dr4={table['dr4']['files']} files/{table['dr4']['unique_stars']} stars/{len(table['dr4']['bins'])} bins)"
        )
        return 0

    if args.record_dir is None:
        ap.error("record_dir is required unless --write-ranks is given")

    fact = gaia_fact(args.record_dir, ranks_table=args.ranks_table)
    if fact is None:
        print(f"gaia_facts: no Gaia DR3/DR4 data in {args.record_dir / 'catalogues.json'}", file=sys.stderr)
        return 1
    if args.compact:
        print(json.dumps(fact, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(fact, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
