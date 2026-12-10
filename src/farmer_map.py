"""Eksperimen mandiri (tanpa Streamlit) untuk menghasilkan peta genangan bagi petani.

Menjalankan alur lengkap Pengolahan Citra Digital (PCD) terkalibrasi:
1. Masking awan SCL & komposit median Sentinel-2 L2A (kejadian vs referensi).
2. Ekstraksi MNDWI dan delta MNDWI (perubahan kebasahan terhadap kondisi awal).
3. Segmentasi ambang terkalibrasi (delta MNDWI > 0.05) + pembersihan morfologi
   pelestarian sungai (path opening 17 arah + closing).
4. Pemisahan zona prioritas untuk petani:
   - Genangan Tinggi (delta MNDWI > 0.15) -> prioritas pemeriksaan drainase
   - Genangan Sedang (0.05 < delta MNDWI <= 0.15) -> pantau kondisi petak

Output (di outputs/farmer_maps/):
- peta_petani_<event>_<window>.html : Peta interaktif (bisa dibuka di browser/HP).
- peta_petani_<event>_<window>.png  : Peta statis siap cetak / kirim WhatsApp.
- ringkasan_petani_<event>_<window>.csv : Tabel ringkasan luas & titik pantau.

Contoh penggunaan:
    python src/farmer_map.py --event 2025-02-17 --window t2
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


def parse_args():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--event", default="2025-02-17", choices=sorted(config.EVENTS),
                   help="tanggal kejadian banjir")
    p.add_argument("--window", default="t2", choices=("t1", "t2"),
                   help="jendela pengamatan: t1 (puncak) atau t2 (surut)")
    p.add_argument("--threshold", type=float, default=config.CALIBRATED_DELTA_THRESHOLD,
                   help="ambang delta MNDWI untuk genangan (default: 0.05)")
    p.add_argument("--high-threshold", type=float, default=0.15,
                   help="ambang delta MNDWI untuk genangan tinggi (default: 0.15)")
    p.add_argument("--no-png", action="store_true",
                   help="lewati pembuatan gambar PNG statis")
    return p.parse_args()


def _area_ha(mask, geom):
    """Hitung luas piksel bernilai 1 pada mask dalam satuan hektar."""
    sq_m = (
        ee.Image.pixelArea()
        .updateMask(mask)
        .reduceRegion(ee.Reducer.sum(), geom, 10, maxPixels=int(1e9), bestEffort=True)
        .get("area")
        .getInfo()
    )
    return (sq_m or 0.0) / 10000.0


def _tile_url(image, vis_params):
    """Ambil URL tile Earth Engine untuk dipasang ke Folium."""
    return image.getMapId(vis_params)["tile_fetcher"].url_format


def _status_petani(value, threshold, high_threshold):
    """Terjemahkan nilai delta MNDWI menjadi status yang mudah dipahami petani."""
    if value is None:
        return "Tertutup Awan", "#6c757d"
    if value > high_threshold:
        return "Genangan Tinggi (Cek Segera)", "#d90429"
    if value > threshold:
        return "Genangan Sedang (Pantau)", "#f77f00"
    return "Aman / Tidak Tergenang", "#2b8a3e"


def build_interactive_map(event, window, event_range, base_range, stats,
                          points, event_comp, mod_water, high_water, out_html):
    """Bangun peta HTML interaktif dengan legenda & ringkasan Bahasa Indonesia."""
    lats = [p[1] for p in config.AOI_RING]
    lons = [p[0] for p in config.AOI_RING]
    center = [(min(lats) + max(lats)) / 2.0, (min(lons) + max(lons)) / 2.0]

    fmap = folium.Map(location=center, zoom_start=15, tiles=None, control_scale=True)

    folium.TileLayer(
        tiles=("https://server.arcgisonline.com/ArcGIS/rest/services/"
               "World_Imagery/MapServer/tile/{z}/{y}/{x}"),
        attr="Esri, Maxar, Earthstar Geographics",
        name="Citra Satelit (Esri)",
        overlay=False,
        control=True,
    ).add_to(fmap)
    folium.TileLayer("OpenStreetMap", name="Peta Jalan (OSM)", overlay=False, control=True).add_to(fmap)

    rgb_url = _tile_url(event_comp, {"bands": [config.RED, config.GREEN, "B2"], "min": 0, "max": 3000})
    folium.raster_layers.TileLayer(
        tiles=rgb_url, attr="Google Earth Engine",
        name="Sentinel-2 Kejadian (%s..%s)" % event_range,
        overlay=True, control=True, show=False,
    ).add_to(fmap)

    mod_url = _tile_url(mod_water, {"palette": ["f77f00"]})
    folium.raster_layers.TileLayer(
        tiles=mod_url, attr="Google Earth Engine",
        name="Genangan Sedang (Pantau)",
        overlay=True, control=True, show=True, opacity=0.75,
    ).add_to(fmap)

    high_url = _tile_url(high_water, {"palette": ["d90429"]})
    folium.raster_layers.TileLayer(
        tiles=high_url, attr="Google Earth Engine",
        name="Genangan Tinggi (Prioritas Cek)",
        overlay=True, control=True, show=True, opacity=0.85,
    ).add_to(fmap)

    folium.Polygon(
        locations=[(p[1], p[0]) for p in config.AOI_RING],
        color="#1d3557", weight=2.5, fill=False,
        name="Batas Sawah Desa Citrajaya (%.1f ha)" % stats["total_ha"],
    ).add_to(fmap)

    for pt in points:
        spec = config.VALIDATION_POINTS[pt["name"]]
        lon, lat = spec["lonlat"]
        status, color = _status_petani(pt["value"], stats["threshold"], stats["high_threshold"])
        val_txt = "%.3f" % pt["value"] if pt["value"] is not None else "n/a"
        lap_txt = "Tergenang" if pt["expected"] == "inundated" else ("Aman" if pt["expected"] == "safe" else "Belum diamati")
        popup_html = (
            "<div style='font-family:sans-serif;font-size:12px;min-width:190px'>"
            "<b>%s</b><br>"
            "Status Peta: <b style='color:%s'>%s</b><br>"
            "Perubahan Kebasahan (&Delta;MNDWI): %s<br>"
            "Catatan Lapangan: %s"
            "</div>"
        ) % (pt["name"], color, status, val_txt, lap_txt)

        folium.CircleMarker(
            location=[lat, lon], radius=6, color="#111111", weight=1.2,
            fill=True, fill_color=color, fill_opacity=0.95,
            tooltip="%s — %s" % (pt["name"], status),
            popup=folium.Popup(popup_html, max_width=260),
        ).add_to(fmap)

    folium.LayerControl(collapsed=False).add_to(fmap)

    pct_clean = (100.0 * stats["clean_ha"] / stats["total_ha"]) if stats["total_ha"] else 0.0
    legend_html = """
    <div style="
        position: fixed; bottom: 20px; left: 20px; z-index: 9999;
        background: rgba(255, 255, 255, 0.94); padding: 12px 14px;
        border: 1px solid #cbd5e1; border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.18);
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        font-size: 12px; color: #1e293b; max-width: 310px; line-height: 1.45;">
      <div style="font-weight:700;font-size:13px;margin-bottom:4px;">
        Peta Indikasi Genangan Sawah — Desa Citrajaya
      </div>
      <div style="color:#475569;margin-bottom:8px;">
        Kejadian: <b>%s</b> (%s s.d. %s)<br>
        Pembanding awal: %s s.d. %s | Cakupan bersih: %.0f%%
      </div>
      <div style="margin-bottom:8px;">
        <div><span style="display:inline-block;width:12px;height:12px;background:#d90429;margin-right:6px;vertical-align:middle;border-radius:2px;"></span>
          <b>Genangan Tinggi:</b> %.1f ha (prioritas cek drainase)</div>
        <div><span style="display:inline-block;width:12px;height:12px;background:#f77f00;margin-right:6px;vertical-align:middle;border-radius:2px;"></span>
          <b>Genangan Sedang:</b> %.1f ha (pantau petak)</div>
        <div><span style="display:inline-block;width:12px;height:12px;border:2px solid #1d3557;margin-right:6px;vertical-align:middle;"></span>
          <b>Total Sawah:</b> %.1f ha (Tergenang: <b>%.1f ha / %.1f%%</b>)</div>
      </div>
      <div style="background:#fff7ed;border-left:3px solid #f77f00;padding:6px 8px;font-size:11px;color:#7c2d12;">
        <b>Saran untuk Petani:</b> Periksa saluran pembuangan pada zona merah.
        Genangan yang bertahan lebih dari 3–4 hari berisiko merusak padi muda.
      </div>
    </div>
    """ % (
        event, event_range[0], event_range[1],
        base_range[0], base_range[1], 100.0 * stats["coverage"],
        stats["high_ha"], stats["mod_ha"],
        stats["total_ha"], stats["clean_ha"], pct_clean,
    )
    fmap.get_root().html.add_child(folium.Element(legend_html))
    fmap.save(out_html)


def build_static_png(event, window, event_range, stats, points,
                     event_comp, mod_water, high_water, geom, out_png):
    """Buat peta PNG statis siap cetak / kirim WhatsApp menggunakan getThumbURL."""
    bounds = geom.bounds().getInfo()["coordinates"][0]
    min_lon = min(c[0] for c in bounds) - 0.0012
    max_lon = max(c[0] for c in bounds) + 0.0012
    min_lat = min(c[1] for c in bounds) - 0.0012
    max_lat = max(c[1] for c in bounds) + 0.0012
    region = ee.Geometry.Rectangle([min_lon, min_lat, max_lon, max_lat])

    rgb_vis = event_comp.visualize(bands=[config.RED, config.GREEN, "B2"], min=0, max=2800)
    mod_vis = mod_water.visualize(palette=["f77f00"], opacity=0.78)
    high_vis = high_water.visualize(palette=["d90429"], opacity=0.88)
    blended = ee.ImageCollection([rgb_vis, mod_vis, high_vis]).mosaic()

    url = blended.getThumbURL({"region": region, "dimensions": 1200, "format": "png"})
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    img = Image.open(io.BytesIO(resp.content))

    fig, ax = plt.subplots(figsize=(9.5, 8.2))
    ax.imshow(img, extent=[min_lon, max_lon, min_lat, max_lat], aspect="auto", zorder=1)

    ring_lons = [p[0] for p in config.AOI_RING]
    ring_lats = [p[1] for p in config.AOI_RING]
    ax.plot(ring_lons, ring_lats, color="#00f5d4", lw=2.2, label="Batas Sawah Desa Citrajaya", zorder=3)

    for pt in points:
        spec = config.VALIDATION_POINTS[pt["name"]]
        lon, lat = spec["lonlat"]
        _, color = _status_petani(pt["value"], stats["threshold"], stats["high_threshold"])
        ax.scatter([lon], [lat], s=55, color=color, edgecolors="white", linewidths=1.0, zorder=5)
        short = pt["name"].replace("Sawah ", "")
        ax.annotate(
            short, xy=(lon, lat), xytext=(5, 4), textcoords="offset points",
            fontsize=7.5, fontweight="bold", color="#111111",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=color, alpha=0.88, lw=0.7),
            zorder=6,
        )

    pct_clean = (100.0 * stats["clean_ha"] / stats["total_ha"]) if stats["total_ha"] else 0.0
    ax.set_title(
        "Peta Indikasi Genangan Sawah — Desa Citrajaya, Subang\n"
        "Kejadian %s (%s s.d. %s) | Total Tergenang: %.1f ha dari %.1f ha (%.1f%%)"
        % (event, event_range[0], event_range[1], stats["clean_ha"], stats["total_ha"], pct_clean),
        fontsize=11, fontweight="bold", pad=10,
    )
    ax.set_xlabel("Bujur (Longitude)")
    ax.set_ylabel("Lintang (Latitude)")
    ax.set_aspect(1.0 / math.cos(math.radians(-6.39)))

    legend_handles = [
        mpatches.Patch(color="#d90429", label="Genangan Tinggi (%.1f ha) — Cek Drainase" % stats["high_ha"]),
        mpatches.Patch(color="#f77f00", label="Genangan Sedang (%.1f ha) — Pantau Petak" % stats["mod_ha"]),
        mpatches.Patch(facecolor="none", edgecolor="#00f5d4", lw=2, label="Batas Sawah (%.1f ha)" % stats["total_ha"]),
    ]
    ax.legend(handles=legend_handles, loc="upper left", fontsize=8.5, framealpha=0.92)

    fig.text(
        0.5, 0.015,
        "Catatan untuk Petani: Zona merah adalah area dengan peningkatan genangan tertinggi. "
        "Segera periksa saluran pembuangan bila air menggenang > 3-4 hari.",
        ha="center", fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.4", fc="#fff7ed", ec="#f77f00", lw=1.0),
    )
    plt.tight_layout(rect=[0, 0.045, 1, 1])
    plt.savefig(out_png, dpi=300)
    plt.close(fig)


def write_summary_csv(event, window, stats, points, out_csv):
    """Simpan ringkasan titik pantau & luas ke CSV."""
    with open(out_csv, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["# Ringkasan Peta Petani", event, window])
        writer.writerow(["# Total Sawah (ha)", round(stats["total_ha"], 2)])
        writer.writerow(["# Genangan Bersih (ha)", round(stats["clean_ha"], 2)])
        writer.writerow(["# Genangan Tinggi (ha)", round(stats["high_ha"], 2)])
        writer.writerow(["# Genangan Sedang (ha)", round(stats["mod_ha"], 2)])
        writer.writerow([])
        writer.writerow(["titik_pantau", "delta_mndwi", "status_peta", "catatan_lapangan"])
        for pt in points:
            status, _ = _status_petani(pt["value"], stats["threshold"], stats["high_threshold"])
            val = round(pt["value"], 4) if pt["value"] is not None else ""
            writer.writerow([pt["name"], val, status, pt["expected"] or ""])


def main():
    args = parse_args()
    os.makedirs(FIG_DIR, exist_ok=True)
    os.makedirs(RES_DIR, exist_ok=True)
    sentinel.init()

    geom = sentinel.aoi()
    event_range = config.EVENTS[args.event][args.window]
    base_name = config.EVENTS[args.event]["baseline"]
    base_range = config.BASELINES[base_name]

    print("Menjalankan eksperimen peta petani (tanpa Streamlit)...")
    print("  Kejadian  : %s (%s: %s..%s)" % (args.event, args.window, *event_range))
    print("  Referensi : %s (%s..%s)" % (base_name, *base_range))

    event_comp = sentinel.composite(*event_range, geom=geom)
    cov = float(sentinel.coverage(event_comp, geom).getInfo() or 0.0)
    print("  Cakupan bersih AOI: %.0f%%" % (100.0 * cov))
    if cov <= 0.0:
        print("PERINGATAN: Cakupan awan 100% pada jendela ini. Pilih event/window lain (mis. 2025-02-17 t2).")
        sys.exit(1)

    base_comp = sentinel.composite(*base_range, geom=geom)
    delta = indices.mndwi(event_comp).subtract(indices.mndwi(base_comp)).rename("delta_mndwi")

    raw_water = delta.gt(args.threshold).rename("raw_water")
    clean_water = morphology.clean(raw_water, length=15).rename("clean_water")
    high_water = clean_water.And(delta.gt(args.high_threshold)).selfMask()
    mod_water = clean_water.And(delta.lte(args.high_threshold)).selfMask()

    total_ha = _area_ha(ee.Image.constant(1).clip(geom), geom)
    raw_ha = _area_ha(raw_water.selfMask(), geom)
    clean_ha = _area_ha(clean_water.selfMask(), geom)
    high_ha = _area_ha(high_water, geom)
    mod_ha = _area_ha(mod_water, geom)

    stats = {
        "total_ha": total_ha,
        "raw_ha": raw_ha,
        "clean_ha": clean_ha,
        "high_ha": high_ha,
        "mod_ha": mod_ha,
        "coverage": cov,
        "threshold": args.threshold,
        "high_threshold": args.high_threshold,
    }

    # Sampel titik pantau pada layer tanpa clip agar titik di luar AOI tetap terbaca
    event_unclipped = sentinel.composite(*event_range, geom=geom, clip=False)
    base_unclipped = sentinel.composite(*base_range, geom=geom, clip=False)
    delta_unclipped = indices.mndwi(event_unclipped).subtract(indices.mndwi(base_unclipped))
    points = cal.sample_points(delta_unclipped, args.event)

    tag = "%s_%s" % (args.event, args.window)
    out_html = os.path.join(FIG_DIR, "peta_petani_%s.html" % tag)
    out_png = os.path.join(FIG_DIR, "peta_petani_%s.png" % tag)
    out_csv = os.path.join(RES_DIR, "ringkasan_petani_%s.csv" % tag)

    build_interactive_map(
        args.event, args.window, event_range, base_range, stats,
        points, event_comp, mod_water, high_water, out_html,
    )
    print("  Peta interaktif HTML : %s" % out_html)

    if not args.no_png:
        build_static_png(
            args.event, args.window, event_range, stats, points,
            event_comp, mod_water, high_water, geom, out_png,
        )
        print("  Peta gambar PNG      : %s" % out_png)

    write_summary_csv(args.event, args.window, stats, points, out_csv)
    print("  Ringkasan CSV        : %s" % out_csv)
    print("Selesai. Total indikasi genangan: %.1f ha (Tinggi: %.1f ha, Sedang: %.1f ha)."
          % (clean_ha, high_ha, mod_ha))


if __name__ == "__main__":
    main()
