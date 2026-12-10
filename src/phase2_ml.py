"""Fase 2 (v3): Klasifikasi genangan multi-band dengan Machine Learning sederhana.

Menjawab keterbatasan Fase 1 (indeks tunggal delta MNDWI belum memisahkan
genangan banjir dari sawah olah tanah berlumpur) dengan menggabungkan fitur
spektral & indeks:
    B2, B3, B4, B8, B11, B12, MNDWI, NDWI, NDVI, delta_MNDWI

Model yang dijalankan (server-side Google Earth Engine, tanpa scikit-learn):
1. K-Means (unsupervised, 4 klaster) — tanpa label, memilih klaster air/basah.
2. Decision Tree (CART) & Random Forest (50 pohon) — dievaluasi secara jujur
   dengan Leave-One-Plot-Out Cross-Validation (LOPO-CV) pada blok validasi.
3. Pembersihan morfologi pelestarian sungai (`morphology.clean(length=15)`).

Luaran (tanpa Streamlit):
- results/perbandingan_fase1_vs_fase2_<event>_<window>.csv
- results/feature_importance_<event>_<window>.csv
- figures/peta_fase2_petani_<event>_<window>.html
- figures/peta_fase2_petani_<event>_<window>.png

Contoh penggunaan:
    python src/phase2_ml.py --event 2025-02-17 --window t2
"""

import argparse
import csv
import io
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ee
import folium
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from PIL import Image
import requests

import calibrate_threshold as cal
import config
import indices
import morphology
import sentinel

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(ROOT_DIR, "figures")
RES_DIR = os.path.join(ROOT_DIR, "results")

FEATURE_BANDS = [
    "B2", "B3", "B4", "B8", "B11", "B12",
    "MNDWI", "NDWI", "NDVI", "delta_MNDWI",
]


def parse_args():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--event", default="2025-02-17", choices=sorted(config.EVENTS),
                   help="tanggal kejadian banjir")
    p.add_argument("--window", default="t2", choices=("t1", "t2"),
                   help="jendela pengamatan: t1 atau t2")
    p.add_argument("--clusters", type=int, default=4,
                   help="jumlah klaster K-Means (default: 4)")
    p.add_argument("--trees", type=int, default=50,
                   help="jumlah pohon Random Forest (default: 50)")
    p.add_argument("--no-png", action="store_true",
                   help="lewati pembuatan gambar PNG statis")
    return p.parse_args()


def build_feature_stack(event_comp, base_comp):
    """Susun 10 fitur multi-band & indeks spektral untuk Fase 2."""
    event_mndwi = indices.mndwi(event_comp)
    base_mndwi = indices.mndwi(base_comp)
    delta_mndwi = event_mndwi.subtract(base_mndwi).rename("delta_MNDWI")

    return (
        event_comp.select(["B2", "B3", "B4", "B8", "B11", "B12"])
        .addBands(event_mndwi)
        .addBands(indices.ndwi(event_comp))
        .addBands(indices.ndvi(event_comp))
        .addBands(delta_mndwi)
        .select(FEATURE_BANDS)
    )


def _area_ha(mask, geom):
    sq_m = (
        ee.Image.pixelArea()
        .updateMask(mask)
        .reduceRegion(ee.Reducer.sum(), geom, 10, maxPixels=int(1e9), bestEffort=True)
        .get("area")
        .getInfo()
    )
    return (sq_m or 0.0) / 10000.0


def _metrics_from_counts(tp, fn, fp, tn):
    recall = tp / (tp + fn) if (tp + fn) else None
    spec = tn / (tn + fp) if (tn + fp) else None
    bal = (recall + spec) / 2.0 if (recall is not None and spec is not None) else None
    return {
        "tp": tp, "fn": fn, "fp": fp, "tn": tn,
        "recall": recall, "specificity": spec, "balanced": bal,
    }


def _score_binary_mask(mask_unclipped, event):
    """Evaluasi mask biner (0/1) pada titik validasi berlabel."""
    points = cal.sample_points(mask_unclipped.rename("pred"), event)
    tp = fn = fp = tn = 0
    for pt in points:
        if pt["expected"] is None or pt["value"] is None:
            continue
        pred_pos = pt["value"] >= 0.5
        actual_pos = pt["expected"] == "inundated"
        if actual_pos and pred_pos:
            tp += 1
        elif actual_pos and not pred_pos:
            fn += 1
        elif not actual_pos and pred_pos:
            fp += 1
        else:
            tn += 1
    return _metrics_from_counts(tp, fn, fp, tn), points


def run_kmeans(features, geom, n_clusters=4):
    """Latih K-Means tanpa label di AOI dan pilih klaster genangan."""
    training = features.sample(
        region=geom, scale=10, numPixels=2000, seed=42, geometries=False
    )
    clusterer = ee.Clusterer.wekaKMeans(n_clusters).train(training, FEATURE_BANDS)
    clustered = features.cluster(clusterer).rename("cluster")

    # Identifikasi klaster air/genangan: rata-rata delta_MNDWI > 0.05 atau
    # klaster dengan rata-rata MNDWI + delta_MNDWI tertinggi bila tidak ada.
    cluster_stats = []
    for cid in range(n_clusters):
        c_mask = clustered.eq(cid)
        means = features.select(["MNDWI", "NDVI", "delta_MNDWI"]).updateMask(c_mask).reduceRegion(
            ee.Reducer.mean(), geom, 10, maxPixels=int(1e9), bestEffort=True
        ).getInfo()
        cluster_stats.append({
            "cluster": cid,
            "mndwi": means.get("MNDWI") or -999.0,
            "ndvi": means.get("NDVI") or 999.0,
            "delta_mndwi": means.get("delta_MNDWI") or -999.0,
        })

    wet_ids = [
        c["cluster"] for c in cluster_stats
        if c["delta_mndwi"] > config.CALIBRATED_DELTA_THRESHOLD and c["ndvi"] < 0.45
    ]
    if not wet_ids:
        best = max(cluster_stats, key=lambda c: c["mndwi"] + c["delta_mndwi"])
        wet_ids = [best["cluster"]]

    water_mask = ee.Image.constant(0)
    for cid in wet_ids:
        water_mask = water_mask.Or(clustered.eq(cid))
    return water_mask.rename("kmeans_water").updateMask(features.select("MNDWI").mask()), cluster_stats, wet_ids


def _labeled_samples(features_unclipped, event):
    """Ambil sampel piksel berlabel (1=inundated, 0=safe) per blok validasi."""
    plot_fc_list = []
    observed_plots = []
    for name, spec in config.VALIDATION_POINTS.items():
        label = config.label_for(name, event)
        if label is None:
            continue
        val = 1 if label == "inundated" else 0
        geom_buf = ee.Geometry.Point(spec["lonlat"]).buffer(config.VALIDATION_BUFFER_M)
        feat = ee.Feature(geom_buf, {"plot_name": name, "class": val, "expected": label})
        samples = features_unclipped.sampleRegions(
            collection=ee.FeatureCollection([feat]),
            properties=["plot_name", "class"],
            scale=10,
            geometries=False,
        )
        n_samp = samples.size().getInfo() or 0
        if n_samp > 0:
            plot_fc_list.append((name, val, geom_buf, samples))
            observed_plots.append(name)
    return plot_fc_list, observed_plots


def run_supervised_lopo(features_unclipped, plot_samples, classifier_fn, label_name):
    """Evaluasi jujur dengan Leave-One-Plot-Out Cross-Validation (LOPO-CV)."""
    tp = fn = fp = tn = 0
    per_plot = []
    for i, (held_name, held_class, held_geom, _) in enumerate(plot_samples):
        train_fc = ee.FeatureCollection([])
        for j, (_, _, _, samp) in enumerate(plot_samples):
            if i != j:
                train_fc = train_fc.merge(samp)

        clf = classifier_fn().train(
            features=train_fc, classProperty="class", inputProperties=FEATURE_BANDS
        )
        pred_img = features_unclipped.classify(clf).rename("pred")
        mean_pred = pred_img.reduceRegion(
            ee.Reducer.mean(), held_geom, 10, maxPixels=int(1e9), bestEffort=True
        ).get("pred").getInfo()

        pred_pos = (mean_pred or 0.0) >= 0.5
        actual_pos = held_class == 1
        if actual_pos and pred_pos:
            tp += 1
        elif actual_pos and not pred_pos:
            fn += 1
        elif not actual_pos and pred_pos:
            fp += 1
        else:
            tn += 1
        per_plot.append({
            "name": held_name,
            "actual": "inundated" if actual_pos else "safe",
            "pred_prob": round(float(mean_pred or 0.0), 3),
            "pred_label": "inundated" if pred_pos else "safe",
        })

    metrics = _metrics_from_counts(tp, fn, fp, tn)
    print("  [%s LOPO-CV] TP=%d FN=%d FP=%d TN=%d | Recall=%.3f Spec=%.3f BalAcc=%.3f" % (
        label_name, tp, fn, fp, tn,
        metrics["recall"] or 0.0, metrics["specificity"] or 0.0, metrics["balanced"] or 0.0,
    ))
    return metrics, per_plot


def train_full_classifier(features, plot_samples, classifier_fn):
    """Latih model final pada seluruh blok teramati untuk membuat peta AOI."""
    all_fc = ee.FeatureCollection([])
    for _, _, _, samp in plot_samples:
        all_fc = all_fc.merge(samp)
    clf = classifier_fn().train(
        features=all_fc, classProperty="class", inputProperties=FEATURE_BANDS
    )
    classified = features.classify(clf).rename("ml_water")
    return classified.updateMask(features.select("MNDWI").mask()), clf


def _tile_url(image, vis_params):
    return image.getMapId(vis_params)["tile_fetcher"].url_format


def build_phase2_html(event, window, event_range, rows, event_comp,
                      f1_clean, km_clean, rf_clean, total_ha, out_html):
    """Buat peta HTML interaktif membandingkan Fase 1 vs Fase 2 untuk petani."""
    lats = [p[1] for p in config.AOI_RING]
    lons = [p[0] for p in config.AOI_RING]
    center = [(min(lats) + max(lats)) / 2.0, (min(lons) + max(lons)) / 2.0]

    fmap = folium.Map(location=center, zoom_start=15, tiles=None, control_scale=True)
    folium.TileLayer(
        tiles=("https://server.arcgisonline.com/ArcGIS/rest/services/"
               "World_Imagery/MapServer/tile/{z}/{y}/{x}"),
        attr="Esri, Maxar, Earthstar Geographics",
        name="Citra Satelit (Esri)", overlay=False, control=True,
    ).add_to(fmap)
    folium.TileLayer("OpenStreetMap", name="Peta Jalan (OSM)", overlay=False, control=True).add_to(fmap)

    folium.raster_layers.TileLayer(
        tiles=_tile_url(event_comp, {"bands": [config.RED, config.GREEN, "B2"], "min": 0, "max": 3000}),
        attr="Google Earth Engine", name="Sentinel-2 Kejadian",
        overlay=True, control=True, show=False,
    ).add_to(fmap)

    folium.raster_layers.TileLayer(
        tiles=_tile_url(f1_clean.selfMask(), {"palette": ["f77f00"]}),
        attr="Google Earth Engine", name="Fase 1: Delta MNDWI > 0.05 (Oranye)",
        overlay=True, control=True, show=False, opacity=0.75,
    ).add_to(fmap)

    folium.raster_layers.TileLayer(
        tiles=_tile_url(km_clean.selfMask(), {"palette": ["3a86ff"]}),
        attr="Google Earth Engine", name="Fase 2: K-Means + Morfologi (Biru)",
        overlay=True, control=True, show=False, opacity=0.75,
    ).add_to(fmap)

    folium.raster_layers.TileLayer(
        tiles=_tile_url(rf_clean.selfMask(), {"palette": ["d90429"]}),
        attr="Google Earth Engine", name="Fase 2: Random Forest + Morfologi (Merah)",
        overlay=True, control=True, show=True, opacity=0.80,
    ).add_to(fmap)

    folium.Polygon(
        locations=[(p[1], p[0]) for p in config.AOI_RING],
        color="#1d3557", weight=2.5, fill=False,
        name="Batas Sawah Desa Citrajaya (%.1f ha)" % total_ha,
    ).add_to(fmap)

    for name, spec in config.VALIDATION_POINTS.items():
        lon, lat = spec["lonlat"]
        lbl = config.label_for(name, event)
        color = "#d90429" if lbl == "inundated" else ("#2b8a3e" if lbl == "safe" else "#6c757d")
        folium.CircleMarker(
            location=[lat, lon], radius=5.5, color="#111111", weight=1.2,
            fill=True, fill_color=color, fill_opacity=0.95,
            tooltip="%s (%s)" % (name, lbl or "tidak diamati"),
        ).add_to(fmap)

    folium.LayerControl(collapsed=False).add_to(fmap)

    table_rows = "".join(
        "<tr><td>%s</td><td style='text-align:right'>%.3f</td><td style='text-align:right'>%.1f ha</td></tr>"
        % (r["metode"], r["balanced_acc"] or 0.0, r["luas_bersih_ha"])
        for r in rows
    )
    legend_html = """
    <div style="position:fixed;bottom:20px;left:20px;z-index:9999;background:rgba(255,255,255,0.95);
         padding:12px 14px;border:1px solid #cbd5e1;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.18);
         font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-size:12px;color:#1e293b;max-width:340px;">
      <div style="font-weight:700;font-size:13px;margin-bottom:4px;">
        Peta Genangan Fase 2 (Multi-Band ML) — Desa Citrajaya
      </div>
      <div style="color:#475569;margin-bottom:8px;">
        Kejadian: <b>%s</b> (%s s.d. %s) | Total Sawah: %.1f ha
      </div>
      <table style="width:100%%;border-collapse:collapse;font-size:11.5px;margin-bottom:8px;">
        <thead><tr style="border-bottom:1px solid #cbd5e1;">
          <th style="text-align:left;">Metode</th>
          <th style="text-align:right;">Bal.Acc</th>
          <th style="text-align:right;">Luas</th>
        </tr></thead>
        <tbody>%s</tbody>
      </table>
      <div style="font-size:11px;color:#475569;">
        Gunakan kontrol layer di kanan atas untuk membandingkan hasil Fase 1 (indeks tunggal)
        dengan Fase 2 (K-Means & Random Forest).
      </div>
    </div>
    """ % (event, event_range[0], event_range[1], total_ha, table_rows)
    fmap.get_root().html.add_child(folium.Element(legend_html))
    fmap.save(out_html)


def build_phase2_png(event, event_range, rows, event_comp, f1_clean, rf_clean, geom, out_png):
    """Buat peta PNG perbandingan Fase 1 vs Fase 2 (Random Forest) untuk petani."""
    bounds = geom.bounds().getInfo()["coordinates"][0]
    min_lon = min(c[0] for c in bounds) - 0.0012
    max_lon = max(c[0] for c in bounds) + 0.0012
    min_lat = min(c[1] for c in bounds) - 0.0012
    max_lat = max(c[1] for c in bounds) + 0.0012
    region = ee.Geometry.Rectangle([min_lon, min_lat, max_lon, max_lat])

    rgb_vis = event_comp.visualize(bands=[config.RED, config.GREEN, "B2"], min=0, max=2800)
    f1_img = ee.ImageCollection([rgb_vis, f1_clean.selfMask().visualize(palette=["f77f00"], opacity=0.82)]).mosaic()
    rf_img = ee.ImageCollection([rgb_vis, rf_clean.selfMask().visualize(palette=["d90429"], opacity=0.82)]).mosaic()

    def _fetch(img):
        url = img.getThumbURL({"region": region, "dimensions": 900, "format": "png"})
        resp = requests.get(url, timeout=120)
        resp.raise_for_status()
        return Image.open(io.BytesIO(resp.content))

    img1, img2 = _fetch(f1_img), _fetch(rf_img)
    r_f1 = next(r for r in rows if "Fase 1" in r["metode"])
    r_rf = next(r for r in rows if "Random Forest" in r["metode"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 6.8), sharey=True)
    ring_lons = [p[0] for p in config.AOI_RING]
    ring_lats = [p[1] for p in config.AOI_RING]

    panels = [
        (ax1, img1, "#f77f00",
         "Fase 1: Delta MNDWI > 0.05 + Morfologi\nLuas: %.1f ha | Bal. Acc: %.3f"
         % (r_f1["luas_bersih_ha"], r_f1["balanced_acc"] or 0.0)),
        (ax2, img2, "#d90429",
         "Fase 2: Random Forest (10 Fitur) + Morfologi\nLuas: %.1f ha | Bal. Acc (LOPO-CV): %.3f"
         % (r_rf["luas_bersih_ha"], r_rf["balanced_acc"] or 0.0)),
    ]

    for ax, im, color, title in panels:
        ax.imshow(im, extent=[min_lon, max_lon, min_lat, max_lat], aspect="auto", zorder=1)
        ax.plot(ring_lons, ring_lats, color="#00f5d4", lw=2.0, zorder=3)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Bujur (Longitude)")
        ax.set_aspect(1.0 / math.cos(math.radians(-6.39)))

    ax1.set_ylabel("Lintang (Latitude)")
    handles = [
        mpatches.Patch(color="#f77f00", label="Genangan Fase 1 (Indeks Tunggal)"),
        mpatches.Patch(color="#d90429", label="Genangan Fase 2 (Random Forest Multi-Band)"),
        mpatches.Patch(facecolor="none", edgecolor="#00f5d4", lw=2, label="Batas Sawah Desa Citrajaya"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=9, framealpha=0.95)
    fig.suptitle(
        "Perbandingan Peta Genangan Fase 1 vs Fase 2 — Desa Citrajaya (%s: %s s.d. %s)"
        % (event, event_range[0], event_range[1]),
        fontsize=12, fontweight="bold", y=0.98,
    )
    plt.tight_layout(rect=[0, 0.06, 1, 0.94])
    plt.savefig(out_png, dpi=300)
    plt.close(fig)


def main():
    args = parse_args()
    os.makedirs(FIG_DIR, exist_ok=True)
    os.makedirs(RES_DIR, exist_ok=True)
    sentinel.init()

    geom = sentinel.aoi()
    event_range = config.EVENTS[args.event][args.window]
    base_name = config.EVENTS[args.event]["baseline"]
    base_range = config.BASELINES[base_name]

    print("Menjalankan Fase 2 (v3): ML Multi-Band + Morfologi...")
    print("  Kejadian  : %s (%s: %s..%s)" % (args.event, args.window, *event_range))
    print("  Referensi : %s (%s..%s)" % (base_name, *base_range))

    event_comp = sentinel.composite(*event_range, geom=geom)
    cov = float(sentinel.coverage(event_comp, geom).getInfo() or 0.0)
    if cov <= 0.0:
        print("PERINGATAN: Cakupan awan 100% pada jendela ini. Gunakan event/window lain.")
        sys.exit(1)

    base_comp = sentinel.composite(*base_range, geom=geom)
    features = build_feature_stack(event_comp, base_comp)

    event_unclipped = sentinel.composite(*event_range, geom=geom, clip=False)
    base_unclipped = sentinel.composite(*base_range, geom=geom, clip=False)
    features_unclipped = build_feature_stack(event_unclipped, base_unclipped)

    total_ha = _area_ha(ee.Image.constant(1).clip(geom), geom)

    # 1. Baseline Fase 1 (delta MNDWI > 0.05)
    f1_raw = features.select("delta_MNDWI").gt(config.CALIBRATED_DELTA_THRESHOLD)
    f1_clean = morphology.clean(f1_raw, length=15)
    f1_unclipped = features_unclipped.select("delta_MNDWI").gt(config.CALIBRATED_DELTA_THRESHOLD)
    f1_m, _ = _score_binary_mask(f1_unclipped, args.event)

    # 2. Fase 2 Unsupervised: K-Means
    km_raw, km_stats, wet_ids = run_kmeans(features, geom, n_clusters=args.clusters)
    km_clean = morphology.clean(km_raw, length=15)
    km_unclipped = features_unclipped.cluster(
        ee.Clusterer.wekaKMeans(args.clusters).train(
            features.sample(region=geom, scale=10, numPixels=2000, seed=42, geometries=False),
            FEATURE_BANDS,
        )
    )
    km_mask_unclipped = ee.Image.constant(0)
    for cid in wet_ids:
        km_mask_unclipped = km_mask_unclipped.Or(km_unclipped.eq(cid))
    km_m, _ = _score_binary_mask(km_mask_unclipped, args.event)

    # 3. Fase 2 Supervised: Decision Tree (CART) & Random Forest (LOPO-CV)
    plot_samples, observed_plots = _labeled_samples(features_unclipped, args.event)
    print("  Blok validasi teramati untuk LOPO-CV: %d blok" % len(observed_plots))

    cart_fn = lambda: ee.Classifier.smileCart()
    rf_fn = lambda: ee.Classifier.smileRandomForest(numberOfTrees=args.trees, seed=42)

    cart_m, _ = run_supervised_lopo(features_unclipped, plot_samples, cart_fn, "Decision Tree")
    rf_m, _ = run_supervised_lopo(features_unclipped, plot_samples, rf_fn, "Random Forest")

    cart_raw, _ = train_full_classifier(features, plot_samples, cart_fn)
    cart_clean = morphology.clean(cart_raw, length=15)

    rf_raw, rf_clf = train_full_classifier(features, plot_samples, rf_fn)
    rf_clean = morphology.clean(rf_raw, length=15)

    rows = [
        {
            "metode": "Fase 1 (delta MNDWI > 0.05)",
            **f1_m,
            "luas_mentah_ha": round(_area_ha(f1_raw.selfMask(), geom), 2),
            "luas_bersih_ha": round(_area_ha(f1_clean.selfMask(), geom), 2),
        },
        {
            "metode": "Fase 2 K-Means (k=%d)" % args.clusters,
            **km_m,
            "luas_mentah_ha": round(_area_ha(km_raw.selfMask(), geom), 2),
            "luas_bersih_ha": round(_area_ha(km_clean.selfMask(), geom), 2),
        },
        {
            "metode": "Fase 2 Decision Tree (CART)",
            **cart_m,
            "luas_mentah_ha": round(_area_ha(cart_raw.selfMask(), geom), 2),
            "luas_bersih_ha": round(_area_ha(cart_clean.selfMask(), geom), 2),
        },
        {
            "metode": "Fase 2 Random Forest (%d trees)" % args.trees,
            **rf_m,
            "luas_mentah_ha": round(_area_ha(rf_raw.selfMask(), geom), 2),
            "luas_bersih_ha": round(_area_ha(rf_clean.selfMask(), geom), 2),
        },
    ]

    tag = "%s_%s" % (args.event, args.window)
    out_csv = os.path.join(RES_DIR, "perbandingan_fase1_vs_fase2_%s.csv" % tag)
    with open(out_csv, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "metode", "tp", "fn", "fp", "tn",
            "recall", "specificity", "balanced",
            "luas_mentah_ha", "luas_bersih_ha",
        ])
        writer.writeheader()
        for r in rows:
            writer.writerow({
                **r,
                "recall": round(r["recall"], 3) if r["recall"] is not None else "",
                "specificity": round(r["specificity"], 3) if r["specificity"] is not None else "",
                "balanced": round(r["balanced"], 3) if r["balanced"] is not None else "",
            })

    # Simpan feature importance Random Forest
    imp_dict = rf_clf.explain().get("importance").getInfo() or {}
    out_imp = os.path.join(RES_DIR, "feature_importance_%s.csv" % tag)
    with open(out_imp, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fitur", "importance"])
        for feat_name, score in sorted(imp_dict.items(), key=lambda kv: kv[1], reverse=True):
            writer.writerow([feat_name, round(float(score), 4)])

    # Format untuk panel HTML/PNG
    panel_rows = [{**r, "balanced_acc": r["balanced"]} for r in rows]
    out_html = os.path.join(FIG_DIR, "peta_fase2_petani_%s.html" % tag)
    build_phase2_html(
        args.event, args.window, event_range, panel_rows,
        event_comp, f1_clean, km_clean, rf_clean, total_ha, out_html,
    )

    if not args.no_png:
        out_png = os.path.join(FIG_DIR, "peta_fase2_petani_%s.png" % tag)
        build_phase2_png(
            args.event, event_range, panel_rows, event_comp, f1_clean, rf_clean, geom, out_png
        )
        print("  Peta PNG perbandingan : %s" % out_png)

    print("  Tabel perbandingan    : %s" % out_csv)
    print("  Feature importance    : %s" % out_imp)
    print("  Peta interaktif HTML  : %s" % out_html)
    print("Selesai.")


if __name__ == "__main__":
    main()
