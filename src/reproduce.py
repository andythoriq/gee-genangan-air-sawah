"""One-command reproduction of all Phase-1 Capstone experiments, tables, and figures.

Runs the four classical digital image processing experiments over Desa Citrajaya,
exports CSV tables to outputs/paper/, generates publication figures in
outputs/figures/, writes outputs/paper/results_summary.md, and saves one locked
canonical run to outputs/runs/.

Usage:
    python src/reproduce.py
    python src/reproduce.py --skip-null
"""

import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ee
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

import calibrate_threshold as cal
import config
import evaluate_morphology as em
import indices
import morphology
import null_model
import runs
import sentinel

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT_DIR, "outputs")
PAPER_DIR = os.path.join(OUT_DIR, "paper")
FIG_DIR = os.path.join(OUT_DIR, "figures")


def parse_args():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument(
        "--skip-null", action="store_true",
        help="reuse existing outputs/paper/table4_null_model.csv if present",
    )
    return p.parse_args()


def area_ha(mask, geom):
    """Area of a mask in hectares inside geom."""
    sq_m = (
        ee.Image.pixelArea()
        .updateMask(mask)
        .reduceRegion(ee.Reducer.sum(), geom, 10, maxPixels=int(1e9), bestEffort=True)
        .get("area")
        .getInfo()
    )
    return (sq_m or 0.0) / 10000.0


def safe_coverage(start, end, mode, geom):
    """Return (coverage_fraction, scene_count), returning 0.0 if empty."""
    scenes = sentinel.scene_count(start, end, geom).getInfo() or 0
    if scenes == 0:
        return 0.0, 0
    comp = sentinel.composite(start, end, mode=mode, geom=geom)
    cov = sentinel.coverage(comp, geom).getInfo() or 0.0
    return float(cov), int(scenes)


def run_experiment_1(geom):
    """Experiment 1: Cloud masking comparison (SCL vs QA60 vs Strict) + monthly."""
    print("[1/4] Eksperimen 1: Cloud masking (SCL vs QA60 vs Strict) & cakupan bulanan...")
    windows = []
    for ev in sorted(config.EVENTS):
        for win in ("t1", "t2"):
            windows.append(("%s %s" % (ev, win), *config.EVENTS[ev][win]))
    for base_name in ("dry_season_2024", "pre_event_2025_02", "pre_event_2026_01"):
        windows.append((base_name, *config.BASELINES[base_name]))

    rows = []
    for label, start, end in windows:
        scenes = sentinel.scene_count(start, end, geom).getInfo() or 0
        row = {"window": label, "start": start, "end": end, "scenes": int(scenes)}
        for mode in ("scl", "qa60", "strict"):
            if scenes == 0:
                cov = 0.0
            else:
                comp = sentinel.composite(start, end, mode=mode, geom=geom)
                cov = sentinel.coverage(comp, geom).getInfo() or 0.0
            row["%s_pct" % mode] = round(100.0 * float(cov), 1)
        rows.append(row)

    df_t1 = pd.DataFrame(rows)
    df_t1.to_csv(os.path.join(PAPER_DIR, "table1_cloud_masking.csv"), index=False)

    feats = sentinel.monthly_coverage("2024-01-01", "2026-11-01", geom=geom).getInfo()["features"]
    df_m = pd.DataFrame([
        {
            "month": f["properties"]["month"],
            "scenes": int(f["properties"]["scenes"]),
            "coverage_pct": round(100.0 * float(f["properties"].get("coverage") or 0.0), 1),
        }
        for f in feats
    ])
    df_m.to_csv(os.path.join(PAPER_DIR, "monthly_coverage.csv"), index=False)
    return df_t1, df_m


def _evaluate_layer(method_name, event_name, layer, domain, op_thr, geom, total_ha):
    """Sample validation points, histogram, Otsu, and sweep for one index layer."""
    observed = float(sentinel.coverage(layer, geom).getInfo() or 0.0)
    points = cal.sample_points(layer, event_name)
    hist = cal.histogram(layer, domain, geom)
    otsu_thr = cal.otsu(hist)
    otsu_frac = cal.water_fraction(hist, otsu_thr) * observed if otsu_thr is not None else None

    sweep_rows = []
    for thr in cal.THRESHOLDS:
        m = cal.score(points, thr)
        frac = cal.water_fraction(hist, thr) * observed
        sweep_rows.append({
            "threshold": thr,
            "tp": m["tp"], "fn": m["fn"], "fp": m["fp"], "tn": m["tn"],
            "recall": m["recall"], "specificity": m["specificity"],
            "balanced": m["balanced"],
            "water_pct": 100.0 * frac,
            "water_ha": frac * total_ha,
        })

    op_metrics = cal.score(points, op_thr)
    op_frac = cal.water_fraction(hist, op_thr) * observed
    n_scored = op_metrics["tp"] + op_metrics["fn"] + op_metrics["fp"] + op_metrics["tn"]

    summary_rows = [{
        "method": method_name,
        "event": event_name,
        "setting": "Titik operasi (%.2f)" % op_thr,
        "threshold": op_thr,
        "observed_pct": round(100.0 * observed, 1),
        "n_scored": n_scored,
        "tp": op_metrics["tp"], "fn": op_metrics["fn"],
        "fp": op_metrics["fp"], "tn": op_metrics["tn"],
        "recall": round(op_metrics["recall"], 3) if op_metrics["recall"] is not None else None,
        "specificity": round(op_metrics["specificity"], 3) if op_metrics["specificity"] is not None else None,
        "balanced_acc": round(op_metrics["balanced"], 3) if op_metrics["balanced"] is not None else None,
        "water_ha": round(op_frac * total_ha, 2),
        "water_pct_aoi": round(100.0 * op_frac, 1),
        "otsu_thr": round(otsu_thr, 3) if otsu_thr is not None else None,
        "otsu_ha": round(otsu_frac * total_ha, 2) if otsu_frac is not None else None,
    }]

    bal_vals = [r["balanced"] for r in sweep_rows if r["balanced"] is not None]
    if bal_vals:
        best_bal = max(bal_vals)
        plateau = [r for r in sweep_rows if r["balanced"] == best_bal]
        best_row = plateau[-1]  # conservative end
        summary_rows.append({
            "method": method_name,
            "event": event_name,
            "setting": "Terbaik plateau (%.2f..%.2f)" % (plateau[0]["threshold"], plateau[-1]["threshold"]),
            "threshold": best_row["threshold"],
            "observed_pct": round(100.0 * observed, 1),
            "n_scored": n_scored,
            "tp": best_row["tp"], "fn": best_row["fn"],
            "fp": best_row["fp"], "tn": best_row["tn"],
            "recall": round(best_row["recall"], 3),
            "specificity": round(best_row["specificity"], 3),
            "balanced_acc": round(best_row["balanced"], 3),
            "water_ha": round(best_row["water_ha"], 2),
            "water_pct_aoi": round(best_row["water_pct"], 1),
            "otsu_thr": round(otsu_thr, 3) if otsu_thr is not None else None,
            "otsu_ha": round(otsu_frac * total_ha, 2) if otsu_frac is not None else None,
        })

    if method_name == "Delta MNDWI" and event_name == "2025-02-17" and otsu_thr is not None:
        om = cal.score(points, otsu_thr)
        summary_rows.append({
            "method": method_name,
            "event": event_name,
            "setting": "Otsu bebas label (%.3f)" % otsu_thr,
            "threshold": round(otsu_thr, 3),
            "observed_pct": round(100.0 * observed, 1),
            "n_scored": n_scored,
            "tp": om["tp"], "fn": om["fn"], "fp": om["fp"], "tn": om["tn"],
            "recall": round(om["recall"], 3) if om["recall"] is not None else None,
            "specificity": round(om["specificity"], 3) if om["specificity"] is not None else None,
            "balanced_acc": round(om["balanced"], 3) if om["balanced"] is not None else None,
            "water_ha": round(otsu_frac * total_ha, 2),
            "water_pct_aoi": round(100.0 * otsu_frac, 1),
            "otsu_thr": round(otsu_thr, 3),
            "otsu_ha": round(otsu_frac * total_ha, 2),
        })

    return {
        "observed": observed,
        "points": points,
        "otsu_thr": otsu_thr,
        "otsu_frac": otsu_frac,
        "sweep": sweep_rows,
        "summary_rows": summary_rows,
    }


def run_experiment_2(geom):
    """Experiment 2: Spectral index & thresholding baselines on 15 validation blocks."""
    print("[2/4] Eksperimen 2: Baseline indeks spektral & kalibrasi 15 titik...")
    total_ha = area_ha(ee.Image.constant(1), geom)

    ev25 = sentinel.composite(*config.EVENTS["2025-02-17"]["t2"], mode="scl", geom=geom, clip=False)
    bs25 = sentinel.composite(*config.BASELINES["pre_event_2025_02"], mode="scl", geom=geom, clip=False)
    ev26 = sentinel.composite(*config.EVENTS["2026-01-24"]["t2"], mode="scl", geom=geom, clip=False)
    bs26 = sentinel.composite(*config.BASELINES["pre_event_2026_01"], mode="scl", geom=geom, clip=False)

    ev25_cov = float(sentinel.coverage(ev25, geom).getInfo() or 0.0)
    bs25_cov = float(sentinel.coverage(bs25, geom).getInfo() or 0.0)

    ndwi_abs_25 = indices.ndwi(ev25)
    mndwi_abs_25 = indices.mndwi(ev25)
    delta_ndwi_25 = ndwi_abs_25.subtract(indices.ndwi(bs25))
    delta_mndwi_25 = mndwi_abs_25.subtract(indices.mndwi(bs25))
    delta_mndwi_26 = indices.mndwi(ev26).subtract(indices.mndwi(bs26))

    specs = [
        ("NDWI absolut", "2025-02-17", ndwi_abs_25, "mndwi", 0.00),
        ("MNDWI absolut", "2025-02-17", mndwi_abs_25, "mndwi", 0.00),
        ("Delta NDWI", "2025-02-17", delta_ndwi_25, "delta", 0.05),
        ("Delta MNDWI", "2025-02-17", delta_mndwi_25, "delta", config.CALIBRATED_DELTA_THRESHOLD),
        ("Delta MNDWI", "2026-01-24", delta_mndwi_26, "delta", config.CALIBRATED_DELTA_THRESHOLD),
    ]

    all_summary = []
    evals = {}
    for method, ev, layer, domain, op_thr in specs:
        res = _evaluate_layer(method, ev, layer, domain, op_thr, geom, total_ha)
        evals[(method, ev)] = res
        all_summary.extend(res["summary_rows"])

    df_t2 = pd.DataFrame(all_summary)
    df_t2.to_csv(os.path.join(PAPER_DIR, "table2_index_baselines.csv"), index=False)

    d25 = evals[("Delta MNDWI", "2025-02-17")]
    df_sweep = pd.DataFrame(d25["sweep"])
    df_sweep.to_csv(os.path.join(PAPER_DIR, "sweep_delta_mndwi.csv"), index=False)

    # Build 15-block per-point breakdown table
    by_name = {
        key: {p["name"]: p["value"] for p in res["points"]}
        for key, res in evals.items()
    }
    pt_rows = []
    for p in d25["points"]:
        name = p["name"]
        spec = config.VALIDATION_POINTS[name]
        lon, lat = spec["lonlat"]
        cell_005 = cal.cell(p, config.CALIBRATED_DELTA_THRESHOLD) or "-"
        pt_rows.append({
            "point": name,
            "lon": lon,
            "lat": lat,
            "inside_aoi": config.point_in_aoi([lon, lat]),
            "expected": p["expected"],
            "observed_on": spec.get("observed_on") or "",
            "source": spec.get("source") or "",
            "ndwi_abs": _round_opt(by_name[("NDWI absolut", "2025-02-17")][name]),
            "mndwi_abs": _round_opt(by_name[("MNDWI absolut", "2025-02-17")][name]),
            "delta_ndwi": _round_opt(by_name[("Delta NDWI", "2025-02-17")][name]),
            "delta_mndwi_2025": _round_opt(p["value"]),
            "cell_delta_005": cell_005,
            "delta_mndwi_2026": _round_opt(by_name[("Delta MNDWI", "2026-01-24")][name]),
        })
    df_pts = pd.DataFrame(pt_rows)
    df_pts.to_csv(os.path.join(PAPER_DIR, "table2b_validation_points.csv"), index=False)

    return {
        "total_ha": total_ha,
        "ev25_cov": ev25_cov,
        "bs25_cov": bs25_cov,
        "delta_mndwi_25": delta_mndwi_25,
        "d25_eval": d25,
        "df_t2": df_t2,
        "df_pts": df_pts,
        "df_sweep": df_sweep,
    }


def _round_opt(val, digits=3):
    return None if val is None else round(float(val), digits)


def run_experiment_3(delta_mndwi_25, geom):
    """Experiment 3: River-preserving morphology benchmark (synthetic + real)."""
    print("[3/4] Eksperimen 3: Benchmark morfologi pelestarian sungai...")
    layers = em.synthetic_layers()
    combined = ee.ImageCollection(list(layers.values())).max()
    baseline_px = em.count(combined)

    variants = [
        ("circular r=1", lambda m: morphology.open_circular(m, 1)),
        ("circular r=2", lambda m: morphology.open_circular(m, 2)),
        ("small objects >=12px", lambda m: morphology.remove_small_objects(m, 12)),
        ("path len=9", lambda m: morphology.path_open(m, 9)),
        ("path len=15", lambda m: morphology.path_open(m, 15)),
        ("preserve len=15", lambda m: morphology.preserve_linear(m, 15)),
        ("clean len=15", lambda m: morphology.clean(m, 15)),
    ]
    syn_rows = []
    for label, op in variants:
        filtered = op(combined)
        syn_rows.append({
            "operator": label,
            "river_pct": round(100.0 * em.retention(layers["river"], filtered), 1),
            "bunds_pct": round(100.0 * em.retention(layers["bunds"], filtered), 1),
            "blobs_pct": round(100.0 * em.retention(layers["blobs"], filtered), 1),
            "body_pct": round(100.0 * em.retention(layers["body"], filtered), 1),
            "all_px_pct": round(100.0 * em.count(filtered) / baseline_px, 1),
        })
    df_syn = pd.DataFrame(syn_rows)
    df_syn.to_csv(os.path.join(PAPER_DIR, "table3_morphology_synthetic.csv"), index=False)

    water = delta_mndwi_25.gt(config.CALIBRATED_DELTA_THRESHOLD).rename("water")
    raw_ha = area_ha(water.selfMask(), geom)
    real_variants = [
        ("none (raw)", water),
        ("circular r=1", morphology.open_circular(water, 1)),
        ("circular r=2", morphology.open_circular(water, 2)),
        ("path len=15", morphology.path_open(water, 15)),
        ("clean len=15", morphology.clean(water, 15)),
    ]
    real_rows = []
    for label, img in real_variants:
        ha = area_ha(img.selfMask(), geom)
        real_rows.append({
            "operator": label,
            "water_ha": round(ha, 2),
            "kept_pct": round(100.0 * ha / raw_ha, 1) if raw_ha else 0.0,
        })
    df_real = pd.DataFrame(real_rows)
    df_real.to_csv(os.path.join(PAPER_DIR, "table3b_morphology_real.csv"), index=False)

    # Save pinned 10 m thumbnails
    vis = {"min": 0, "max": 1, "palette": ["ffffff", "08306b"]}
    for name, img in (
        ("synthetic_raw.png", combined),
        ("synthetic_circular.png", morphology.open_circular(combined, 2)),
        ("synthetic_clean.png", morphology.clean(combined, 15)),
    ):
        em.save_thumb(img, name, vis)
    for name, img in (
        ("real_raw.png", water),
        ("real_clean.png", morphology.clean(water, 15)),
    ):
        em.save_thumb(img, name, vis, geom=geom, width=330)

    clean_ha = float(df_real.loc[df_real["operator"] == "clean len=15", "water_ha"].iloc[0])
    return df_syn, df_real, raw_ha, clean_ha


def run_experiment_4(df_sweep, skip_null):
    """Experiment 4: Null-model control (2 compositing orders) & threshold sensitivity."""
    print("[4/4] Eksperimen 4: Kontrol null-model & analisis sensitivitas...")
    t4_path = os.path.join(PAPER_DIR, "table4_null_model.csv")

    if skip_null and os.path.exists(t4_path):
        df_null = pd.read_csv(t4_path)
        base_start, base_end = config.BASELINES["pre_event_2025_02"]
        ev_start, ev_end = config.EVENTS["2025-02-17"]["t2"]
        _, flood_iom = null_model.measure_window(
            ev_start, ev_end, base_start, base_end,
            config.CALIBRATED_DELTA_THRESHOLD, "scl", "index-of-median",
        )
        _, flood_moi = null_model.measure_window(
            ev_start, ev_end, base_start, base_end,
            config.CALIBRATED_DELTA_THRESHOLD, "scl", "median-of-index",
        )
    else:
        base_start, base_end = config.BASELINES["pre_event_2025_02"]
        rows_iom, _ = null_model.run(
            "2025-03-01", "2025-11-30", base_start, base_end,
            threshold=config.CALIBRATED_DELTA_THRESHOLD, mask_mode="scl",
            order="index-of-median",
        )
        rows_moi, _ = null_model.run(
            "2025-03-01", "2025-11-30", base_start, base_end,
            threshold=config.CALIBRATED_DELTA_THRESHOLD, mask_mode="scl",
            order="median-of-index",
        )
        ev_start, ev_end = config.EVENTS["2025-02-17"]["t2"]
        _, flood_iom = null_model.measure_window(
            ev_start, ev_end, base_start, base_end,
            config.CALIBRATED_DELTA_THRESHOLD, "scl", "index-of-median",
        )
        _, flood_moi = null_model.measure_window(
            ev_start, ev_end, base_start, base_end,
            config.CALIBRATED_DELTA_THRESHOLD, "scl", "median-of-index",
        )
        paired = []
        for r1, r2 in zip(rows_iom, rows_moi):
            v1 = None if r1["water_ha"] is None else round(r1["water_ha"], 2)
            v2 = None if r2["water_ha"] is None else round(r2["water_ha"], 2)
            diff = None if (v1 is None or v2 is None) else round(v2 - v1, 2)
            paired.append({
                "start": r1["start"],
                "end": r1["end"],
                "coverage_pct": round(100.0 * r1["coverage"], 1),
                "water_ha_iom": v1,
                "water_ha_moi": v2,
                "diff_ha": diff,
            })
        df_null = pd.DataFrame(paired)
        df_null.to_csv(t4_path, index=False)

    valid_iom = sorted(df_null["water_ha_iom"].dropna().tolist())
    valid_moi = sorted(df_null["water_ha_moi"].dropna().tolist())
    p90_idx = max(0, math.ceil(0.9 * len(valid_iom)) - 1) if valid_iom else 0
    null_stats = {
        "n_windows": len(df_null),
        "n_valid": len(valid_iom),
        "median_iom": float(np.median(valid_iom)),
        "p90_iom": float(valid_iom[p90_idx]),
        "max_iom": float(max(valid_iom)),
        "median_moi": float(np.median(valid_moi)),
        "max_moi": float(max(valid_moi)),
        "flood_iom": float(flood_iom),
        "flood_moi": float(flood_moi),
        "rank_below_iom": sum(1 for v in valid_iom if v < flood_iom),
        "mean_abs_diff": float(df_null["diff_ha"].dropna().abs().mean()),
        "max_abs_diff": float(df_null["diff_ha"].dropna().abs().max()),
    }

    sens_thresholds = [0.03, 0.04, 0.05, 0.06, 0.08, 0.10]
    sens_rows = []
    for thr in sens_thresholds:
        row = df_sweep.iloc[(df_sweep["threshold"] - thr).abs().idxmin()]
        sens_rows.append({
            "threshold": round(float(row["threshold"]), 2),
            "tp": int(row["tp"]), "fn": int(row["fn"]),
            "fp": int(row["fp"]), "tn": int(row["tn"]),
            "recall": round(float(row["recall"]), 3),
            "specificity": round(float(row["specificity"]), 3),
            "balanced_acc": round(float(row["balanced"]), 3),
            "water_ha": round(float(row["water_ha"]), 2),
            "water_pct_aoi": round(float(row["water_pct"]), 1),
        })
    df_sens = pd.DataFrame(sens_rows)
    df_sens.to_csv(os.path.join(PAPER_DIR, "table4b_threshold_sensitivity.csv"), index=False)

    return df_null, null_stats, df_sens


def save_canonical_run(exp2, raw_ha, clean_ha, geom):
    """Lock one canonical run archive in outputs/runs/ (DoD Gate A1)."""
    d25 = exp2["d25_eval"]
    ev_start, ev_end = config.EVENTS["2025-02-17"]["t2"]
    base_start, base_end = config.BASELINES["pre_event_2025_02"]

    points = []
    for p in d25["points"]:
        copy_p = dict(p)
        copy_p["inside_aoi"] = config.point_in_aoi(
            config.VALIDATION_POINTS[p["name"]]["lonlat"]
        )
        points.append(copy_p)

    water = exp2["delta_mndwi_25"].gt(config.CALIBRATED_DELTA_THRESHOLD).selfMask()
    thumb_url = water.clip(geom).getThumbURL({
        "palette": ["ffffff", "08306b"], "region": geom,
        "dimensions": 512, "format": "png",
    })

    otsu_thr = d25["otsu_thr"]
    otsu_frac = d25["otsu_frac"]
    observed = d25["observed"]

    result = {
        "label": "2025-02-17-t2",
        "layer_label": "MNDWI delta",
        "event": "2025-02-17",
        "mode": "delta",
        "mask_mode": "scl",
        "threshold": config.CALIBRATED_DELTA_THRESHOLD,
        "clean_length": 15,
        "observed": observed,
        "total_ha": exp2["total_ha"],
        "event_coverage": exp2["ev25_cov"],
        "base_coverage": exp2["bs25_cov"],
        "points": points,
        "sweep": d25["sweep"],
        "otsu": None if otsu_thr is None else {
            "threshold": otsu_thr,
            "water_pct": 100.0 * otsu_frac,
            "water_ha": otsu_frac * exp2["total_ha"],
            "observed_pct": 100.0 * otsu_frac / observed if observed else None,
        },
        "raw_ha": raw_ha,
        "clean_ha": clean_ha,
        "thumb_url": thumb_url,
        "event_window": "%s..%s" % (ev_start, ev_end),
        "event_start": ev_start,
        "event_end": ev_end,
        "base_start": base_start,
        "base_end": base_end,
        "base_window": "%s..%s" % (base_start, base_end),
    }
    folder = runs.save(result, note="canonical Phase-1 reproduction (15 validation blocks)")
    print("  Run final tersimpan di:", folder)
    return folder


def _short_label(name):
    if "(" in name and name.endswith(")"):
        return name[name.rfind("(") + 1 : -1]
    return name.replace("Sawah ", "")


def generate_figures(df_t1, df_m, exp2, df_syn, raw_ha, clean_ha, df_null, null_stats):
    """Generate 5 publication-quality figures at 300 DPI in outputs/figures/."""
    print("Membuat 5 figur publikasi di outputs/figures/...")
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10.5, "axes.labelsize": 9.5})

    # --- Fig 1: Study Area & 15 Validation Blocks ---
    fig, ax = plt.subplots(figsize=(8.2, 6.8))
    ring_lons = [p[0] for p in config.AOI_RING]
    ring_lats = [p[1] for p in config.AOI_RING]
    ax.fill(ring_lons, ring_lats, color="#edf2f7", alpha=0.85, zorder=1)
    ax.plot(ring_lons, ring_lats, color="#c92a2a", lw=2.0, label="Poligon AOI (172,7 ha)", zorder=2)

    offsets = {
        "Sawah Kontrak 1": (10, 6),
        "Sawah Impres": (8, 8),
        "Sawah PU & Keprak": (-12, 10),
        "Sawah Kontrak 2": (-56, -15),
        "Blok Utara Tengah (N1)": (8, 5),
        "Blok Barat Laut (N2)": (10, -8),
        "Blok Tengah Utara (N3)": (8, 5),
        "Blok Barat Tengah (N4)": (8, 5),
        "Blok Tengah Timur (N5)": (8, 5),
        "Blok Tengah Tenggara (N6)": (8, 5),
        "Blok Barat Daya 1 (N7)": (8, 5),
        "Blok Barat Daya 2 (N8)": (8, 5),
        "Lekukan Kali Tengah (P1)": (8, 5),
        "Koridor Jalan Selatan (P2)": (10, -10),
        "Bantaran Kali Tenggara (P3)": (8, -10),
    }

    plotted_groups = set()
    for name, spec in config.VALIDATION_POINTS.items():
        lon, lat = spec["lonlat"]
        src = spec.get("source") or ""
        exp = spec.get("expected")
        if "2026-12-10" in src:
            marker, color, grp = "*", "#d9480f", "Tergenang (10 Des, blind)"
            ms = 130
        elif "2026-11-06" in src:
            marker, color, grp = "^", "#2b8a3e", "Aman (6 Nov, verifikasi peta)"
            ms = 75
        elif exp == "inundated":
            marker, color, grp = "o", "#1864ab", "Tergenang (survei awal 2025)"
            ms = 75
        else:
            marker, color, grp = "s", "#5c940d", "Aman (survei awal, luar AOI)"
            ms = 70

        lbl = grp if grp not in plotted_groups else None
        plotted_groups.add(grp)
        ax.scatter([lon], [lat], marker=marker, s=ms, color=color, edgecolors="black", linewidths=0.7, label=lbl, zorder=5)
        dx, dy = offsets.get(name, (8, 5))
        ax.annotate(
            _short_label(name), xy=(lon, lat), xytext=(dx, dy),
            textcoords="offset points", fontsize=8, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=color, alpha=0.85, lw=0.6),
            arrowprops=dict(arrowstyle="-", color="#868e96", lw=0.6), zorder=6,
        )

    ax.set_title("Wilayah Studi Desa Citrajaya (172,7 ha) dan Sebaran 15 Blok Validasi", fontweight="bold")
    ax.set_xlabel("Bujur (Longitude, WGS84)")
    ax.set_ylabel("Lintang (Latitude, WGS84)")
    ax.set_xlim(107.8055, 107.8340)
    ax.set_ylim(-6.4002, -6.3812)
    ax.set_aspect(1.0 / math.cos(math.radians(-6.39)))
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", fontsize=8, framealpha=0.92)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig1_study_area_and_points.png"), dpi=300)
    plt.close(fig)

    # --- Fig 2: Monthly Coverage + Mask Comparison ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 4.6), gridspec_kw={"width_ratios": [1.7, 1.0]})
    months = df_m["month"].tolist()
    covs = df_m["coverage_pct"].tolist()
    colors = ["#c92a2a" if c == 0 else ("#f08c00" if c < 50 else "#2b83ba") for c in covs]
    x_idx = np.arange(len(months))
    ax1.bar(x_idx, covs, color=colors, width=0.78)
    ax1.axhline(50, color="#495057", ls="--", lw=1.0, label="Batas layak 50%")
    ax1.set_xticks(x_idx[::2])
    ax1.set_xticklabels(months[::2], rotation=45, ha="right", fontsize=7.5)
    ax1.set_ylim(0, 110)
    ax1.set_ylabel("Cakupan AOI bebas awan (%)")
    ax1.set_title("(a) Cakupan Bulanan Sentinel-2 AOI (Jan 2024 – Okt 2026)", fontweight="bold")
    ax1.grid(axis="y", ls=":", alpha=0.5)
    ax1.legend(loc="lower right", fontsize=8)

    key_wins = ["2025-02-17 t2", "2026-01-24 t2", "pre_event_2025_02", "pre_event_2026_01"]
    sub = df_t1.set_index("window").loc[key_wins]
    w = 0.25
    xk = np.arange(len(key_wins))
    ax2.bar(xk - w, sub["scl_pct"], width=w, color="#1864ab", label="SCL (digunakan)")
    ax2.bar(xk, sub["qa60_pct"], width=w, color="#e67700", label="QA60")
    ax2.bar(xk + w, sub["strict_pct"], width=w, color="#868e96", label="Strict (SCL+QA60)")
    ax2.set_xticks(xk)
    ax2.set_xticklabels(["Feb 25\nt2", "Jan 26\nt2", "Ref\nNov-Des 24", "Ref\nDes 25-Jan 26"], fontsize=8)
    ax2.set_ylim(0, 130)
    ax2.set_ylabel("Cakupan AOI (%)")
    ax2.set_title("(b) Perbandingan Masker Awan per Jendela Kunci", fontweight="bold")
    ax2.grid(axis="y", ls=":", alpha=0.5)
    ax2.legend(loc="upper right", fontsize=8, ncol=1)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig2_monthly_coverage.png"), dpi=300)
    plt.close(fig)

    # --- Fig 3: Threshold Sweep + Per-Block Delta MNDWI ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw={"width_ratios": [1.05, 1.15]})
    df_sw = exp2["df_sweep"]
    ax1.plot(df_sw["threshold"], df_sw["recall"], color="#1864ab", lw=1.8, label="Recall (sensitivitas)")
    ax1.plot(df_sw["threshold"], df_sw["specificity"], color="#2b8a3e", lw=1.8, label="Specificity")
    ax1.plot(df_sw["threshold"], df_sw["balanced"], color="#d9480f", lw=2.2, label="Balanced accuracy")
    ax1.plot(df_sw["threshold"], df_sw["water_pct"] / 100.0, color="#495057", ls="-.", lw=1.5, label="Fraksi air (% AOI / 100)")
    otsu_thr = exp2["d25_eval"]["otsu_thr"]
    ax1.axvline(config.CALIBRATED_DELTA_THRESHOLD, color="black", ls="--", lw=1.4, label="Titik operasi (0,05)")
    if otsu_thr is not None:
        ax1.axvline(otsu_thr, color="#7048e8", ls=":", lw=1.5, label="Otsu (%.3f)" % otsu_thr)
    ax1.set_xlim(-0.55, 0.55)
    ax1.set_ylim(-0.04, 1.25)
    ax1.set_xlabel("Ambang Delta MNDWI")
    ax1.set_ylabel("Skor Metrik / Fraksi AOI")
    ax1.set_title("(a) Sapuan Ambang & Otsu (2025-02-17, n=12 teramati)", fontweight="bold")
    ax1.grid(True, ls=":", alpha=0.5)
    ax1.legend(loc="upper center", ncol=2, fontsize=7.5)

    obs_pts = exp2["df_pts"].dropna(subset=["delta_mndwi_2025"]).sort_values("delta_mndwi_2025")
    y_pos = np.arange(len(obs_pts))
    bar_colors = ["#1864ab" if exp == "inundated" else "#2b8a3e" for exp in obs_pts["expected"]]
    ax2.barh(y_pos, obs_pts["delta_mndwi_2025"], color=bar_colors, height=0.68, alpha=0.88)
    ax2.axvline(config.CALIBRATED_DELTA_THRESHOLD, color="black", ls="--", lw=1.4, label="Ambang 0,05")
    ax2.axvline(0.0, color="#adb5bd", lw=0.8)
    labels_y = ["%s [%s]" % (r["point"], r["cell_delta_005"]) for _, r in obs_pts.iterrows()]
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels_y, fontsize=8)
    ax2.set_xlabel("Nilai Delta MNDWI (2025-02-17 vs Nov-Des 2024)")
    ax2.set_title("(b) Nilai Delta MNDWI per Blok (Biru=Tergenang, Hijau=Aman)", fontweight="bold")
    ax2.grid(axis="x", ls=":", alpha=0.5)
    ax2.legend(loc="lower right", fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig3_threshold_sweep_and_otsu.png"), dpi=300)
    plt.close(fig)

    # --- Fig 4: Morphology Comparison (Thumbnails + Synthetic Retention Chart) ---
    fig, axes = plt.subplots(2, 3, figsize=(13.0, 7.8))
    thumb_panels = [
        (axes[0, 0], "synthetic_raw.png", "(a) Sintetis: Mask Mentah"),
        (axes[0, 1], "synthetic_circular.png", "(b) Sintetis: Circular r=2 (Kanal 0%)"),
        (axes[0, 2], "synthetic_clean.png", "(c) Sintetis: Clean len=15 (Kanal 100%)"),
        (axes[1, 0], "real_raw.png", "(d) Citra Nyata: Mentah (%.1f ha)" % raw_ha),
        (axes[1, 1], "real_clean.png", "(e) Citra Nyata: Clean len=15 (%.1f ha)" % clean_ha),
    ]
    for ax, fname, title in thumb_panels:
        img = np.array(Image.open(os.path.join(OUT_DIR, fname)))
        ax.imshow(img)
        ax.set_title(title, fontsize=9.5, fontweight="bold")
        ax.set_xticks([])
        ax.set_yticks([])

    ax_b = axes[1, 2]
    chosen_ops = ["circular r=2", "small objects >=12px", "path len=15", "clean len=15"]
    sub_syn = df_syn.set_index("operator").loc[chosen_ops]
    x_c = np.arange(len(chosen_ops))
    bw = 0.2
    ax_b.bar(x_c - 1.5 * bw, sub_syn["river_pct"], width=bw, color="#1864ab", label="Kanal (1 px)")
    ax_b.bar(x_c - 0.5 * bw, sub_syn["bunds_pct"], width=bw, color="#d9480f", label="Pematang")
    ax_b.bar(x_c + 0.5 * bw, sub_syn["blobs_pct"], width=bw, color="#e67700", label="Blok noise")
    ax_b.bar(x_c + 1.5 * bw, sub_syn["body_pct"], width=bw, color="#2b8a3e", label="Badan air")
    ax_b.set_xticks(x_c)
    ax_b.set_xticklabels(["Circular\nr=2", "Small Obj\n>=12px", "Path\nlen=15", "Clean\nlen=15"], fontsize=8)
    ax_b.set_ylim(0, 134)
    ax_b.set_ylabel("Retensi (%)")
    ax_b.set_title("(f) Retensi Geometri Sintetis (%)", fontsize=9.5, fontweight="bold")
    ax_b.grid(axis="y", ls=":", alpha=0.5)
    ax_b.legend(loc="upper center", fontsize=7.5, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig4_morphology_comparison.png"), dpi=300)
    plt.close(fig)

    # --- Fig 5: Null-Model Control ---
    fig, ax = plt.subplots(figsize=(12.2, 4.9))
    valid_df = df_null.dropna(subset=["water_ha_iom"]).reset_index(drop=True)
    x_n = np.arange(len(valid_df))
    w_n = 0.36
    ax.bar(x_n - w_n / 2, valid_df["water_ha_iom"], width=w_n, color="#4c6ef5", label="Index-of-median")
    ax.bar(x_n + w_n / 2, valid_df["water_ha_moi"], width=w_n, color="#74c0fc", label="Median-of-index")
    ax.axhline(null_stats["median_iom"], color="#2b8a3e", ls="--", lw=1.5,
               label="Median tenang (%.1f ha)" % null_stats["median_iom"])
    ax.axhline(null_stats["flood_iom"], color="#d9480f", ls="-", lw=1.8,
               label="Banjir 2025-02-17 (%.1f ha, peringkat %d/%d)"
                     % (null_stats["flood_iom"], null_stats["rank_below_iom"], null_stats["n_valid"]))
    ax.axhline(null_stats["p90_iom"], color="#c92a2a", ls=":", lw=1.8,
               label="p90 null-model (%.1f ha)" % null_stats["p90_iom"])

    peak_idx = int(valid_df["water_ha_iom"].idxmax())
    peak_val = float(valid_df.loc[peak_idx, "water_ha_iom"])
    ax.annotate(
        "Puncak olah tanah\n(%.1f ha)" % peak_val,
        xy=(peak_idx, peak_val), xytext=(peak_idx + 1.0, peak_val - 6.0),
        fontsize=8, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#c92a2a", lw=1.0),
    )
    ax.set_xticks(x_n)
    ax.set_xticklabels([s[5:] for s in valid_df["start"]], rotation=35, ha="right", fontsize=8)
    ax.set_ylim(0, 98)
    ax.set_ylabel("Luas terdeteksi (ha)")
    ax.set_xlabel("Awal jendela tenang 16-hari (tahun 2025)")
    ax.set_title("Kontrol Null-Model: Jendela Tenang Mar–Nov 2025 vs Jendela Banjir (Delta MNDWI > 0,05)", fontweight="bold")
    ax.grid(axis="y", ls=":", alpha=0.5)
    ax.legend(loc="upper left", fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_null_model_control.png"), dpi=300)
    plt.close(fig)


def _df_to_md(df):
    """Format a DataFrame as a GitHub-flavored Markdown table without tabulate."""
    cols = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(cols) + " |",
        "| " + " | ".join(["---"] * len(cols)) + " |",
    ]
    for _, row in df.iterrows():
        cells = []
        for c in df.columns:
            val = row[c]
            if pd.isna(val):
                cells.append("-")
            else:
                cells.append(str(val))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write_results_summary(df_t1, exp2, df_syn, df_real, null_stats, df_sens, run_folder):
    """Write a canonical markdown summary of all tables and figures for the article."""
    lines = [
        "# Ringkasan Hasil Reproduksi Fase 1 (Canonical)",
        "",
        "Dibangkitkan otomatis oleh `src/reproduce.py`.  ",
        "Arsip run final (Gerbang A1): `%s`" % os.path.relpath(run_folder, ROOT_DIR),
        "",
        "## Tabel 1 — Perbandingan Masker Awan (Cakupan AOI %)",
        "",
        _df_to_md(df_t1),
        "",
        "## Tabel 2 — Perbandingan Baseline Indeks Spektral & Kalibrasi (15 Blok Validasi)",
        "",
        _df_to_md(exp2["df_t2"]),
        "",
        "## Tabel 2b — Rincian Nilai per Blok Validasi (15 Titik)",
        "",
        _df_to_md(exp2["df_pts"]),
        "",
        "## Tabel 3 — Benchmark Morfologi Geometri Sintetis (Retensi %)",
        "",
        _df_to_md(df_syn),
        "",
        "## Tabel 3b — Dampak Morfologi pada Mask Nyata (2025-02-17, Delta MNDWI > 0,05)",
        "",
        _df_to_md(df_real),
        "",
        "## Tabel 4 — Ringkasan Kontrol Null-Model & Urutan Komposit",
        "",
        "| Ukuran | Nilai |",
        "|---|---|",
        "| Jendela tenang dijalankan / terpakai (>=90%% irisan) | %d / %d |" % (null_stats["n_windows"], null_stats["n_valid"]),
        "| Median tenang (index-of-median) | %.2f ha |" % null_stats["median_iom"],
        "| p90 tenang (index-of-median) | %.2f ha |" % null_stats["p90_iom"],
        "| Maksimum tenang (index-of-median) | %.2f ha |" % null_stats["max_iom"],
        "| Median tenang (median-of-index) | %.2f ha |" % null_stats["median_moi"],
        "| Maksimum tenang (median-of-index) | %.2f ha |" % null_stats["max_moi"],
        "| Jendela banjir 2025-02-17 (iom / moi) | %.2f ha / %.2f ha |" % (null_stats["flood_iom"], null_stats["flood_moi"]),
        "| Jendela tenang di bawah banjir | %d / %d |" % (null_stats["rank_below_iom"], null_stats["n_valid"]),
        "| Selisih rata-rata / maks antar-urutan komposit | %.2f ha / %.2f ha |" % (null_stats["mean_abs_diff"], null_stats["max_abs_diff"]),
        "",
        "## Tabel 4b — Sensitivitas Ambang Delta MNDWI (2025-02-17)",
        "",
        _df_to_md(df_sens),
        "",
    ]
    out_md = os.path.join(PAPER_DIR, "results_summary.md")
    with open(out_md, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    print("Ringkasan markdown ditulis ke:", out_md)


def main():
    args = parse_args()
    os.makedirs(PAPER_DIR, exist_ok=True)
    os.makedirs(FIG_DIR, exist_ok=True)
    sentinel.init()
    geom = sentinel.aoi()

    df_t1, df_m = run_experiment_1(geom)
    exp2 = run_experiment_2(geom)
    df_syn, df_real, raw_ha, clean_ha = run_experiment_3(exp2["delta_mndwi_25"], geom)
    df_null, null_stats, df_sens = run_experiment_4(exp2["df_sweep"], args.skip_null)
    run_folder = save_canonical_run(exp2, raw_ha, clean_ha, geom)
    generate_figures(df_t1, df_m, exp2, df_syn, raw_ha, clean_ha, df_null, null_stats)
    write_results_summary(df_t1, exp2, df_syn, df_real, null_stats, df_sens, run_folder)
    print("SELESAI: seluruh 4 eksperimen, tabel CSV, figur PNG, dan run final berhasil direproduksi.")


if __name__ == "__main__":
    main()
