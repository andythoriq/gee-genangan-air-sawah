# Ringkasan Hasil Reproduksi Fase 1 (Canonical)

Dibangkitkan otomatis oleh `src/reproduce.py`.  
Arsip run final (Gerbang A1): `outputs/runs/20261211-015908_2025-02-17-t2`

## Tabel 1 — Perbandingan Masker Awan (Cakupan AOI %)

| window | start | end | scenes | scl_pct | qa60_pct | strict_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 2025-02-17 t1 | 2025-02-15 | 2025-02-19 | 2 | 0.0 | 0.0 | 0.0 |
| 2025-02-17 t2 | 2025-02-22 | 2025-03-04 | 8 | 99.4 | 99.4 | 99.4 |
| 2026-01-24 t1 | 2026-01-22 | 2026-01-26 | 4 | 0.0 | 0.0 | 0.0 |
| 2026-01-24 t2 | 2026-01-29 | 2026-02-08 | 6 | 54.1 | 87.0 | 48.2 |
| 2026-01-29 t1 | 2026-01-27 | 2026-01-31 | 4 | 0.0 | 0.0 | 0.0 |
| 2026-01-29 t2 | 2026-02-03 | 2026-02-13 | 6 | 0.0 | 0.0 | 0.0 |
| dry_season_2024 | 2024-06-01 | 2024-08-31 | 72 | 99.4 | 99.4 | 99.4 |
| pre_event_2025_02 | 2024-11-01 | 2024-12-31 | 52 | 54.2 | 57.8 | 11.7 |
| pre_event_2026_01 | 2025-12-15 | 2026-01-15 | 28 | 99.4 | 0.0 | 0.0 |

## Tabel 2 — Perbandingan Baseline Indeks Spektral & Kalibrasi (15 Blok Validasi)

| method | event | setting | threshold | observed_pct | n_scored | tp | fn | fp | tn | recall | specificity | balanced_acc | water_ha | water_pct_aoi | otsu_thr | otsu_ha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NDWI absolut | 2025-02-17 | Titik operasi (0.00) | 0.0 | 100.0 | 15 | 0 | 6 | 0 | 9 | 0.0 | 1.0 | 0.5 | 1.29 | 0.7 | -0.415 | 88.33 |
| NDWI absolut | 2025-02-17 | Terbaik plateau (-0.45..-0.45) | -0.45 | 100.0 | 15 | 4 | 2 | 2 | 7 | 0.667 | 0.778 | 0.722 | 101.89 | 59.2 | -0.415 | 88.33 |
| MNDWI absolut | 2025-02-17 | Titik operasi (0.00) | 0.0 | 100.0 | 15 | 0 | 6 | 2 | 7 | 0.0 | 0.778 | 0.389 | 49.19 | 28.6 | -0.115 | 80.04 |
| MNDWI absolut | 2025-02-17 | Terbaik plateau (-0.21..-0.20) | -0.2 | 100.0 | 15 | 4 | 2 | 3 | 6 | 0.667 | 0.667 | 0.667 | 103.87 | 60.4 | -0.115 | 80.04 |
| Delta NDWI | 2025-02-17 | Titik operasi (0.05) | 0.05 | 54.6 | 12 | 2 | 3 | 2 | 5 | 0.4 | 0.714 | 0.557 | 19.35 | 11.3 | -0.125 | 39.77 |
| Delta NDWI | 2025-02-17 | Terbaik plateau (0.06..0.06) | 0.06 | 54.6 | 12 | 2 | 3 | 1 | 6 | 0.4 | 0.857 | 0.629 | 18.27 | 10.6 | -0.125 | 39.77 |
| Delta MNDWI | 2025-02-17 | Titik operasi (0.05) | 0.05 | 54.6 | 12 | 4 | 1 | 4 | 3 | 0.8 | 0.429 | 0.614 | 43.37 | 25.2 | 0.045 | 43.37 |
| Delta MNDWI | 2025-02-17 | Terbaik plateau (-0.32..-0.07) | -0.07 | 54.6 | 12 | 5 | 0 | 5 | 2 | 1.0 | 0.286 | 0.643 | 62.85 | 36.5 | 0.045 | 43.37 |
| Delta MNDWI | 2025-02-17 | Otsu bebas label (0.045) | 0.045 | 54.6 | 12 | 4 | 1 | 4 | 3 | 0.8 | 0.429 | 0.614 | 43.37 | 25.2 | 0.045 | 43.37 |
| Delta MNDWI | 2026-01-24 | Titik operasi (0.05) | 0.05 | 54.3 | 4 | 3 | 1 | 0 | 0 | 0.75 | - | - | 69.08 | 40.2 | 0.255 | 47.66 |

## Tabel 2b — Rincian Nilai per Blok Validasi (15 Titik)

| point | lon | lat | inside_aoi | expected | observed_on | source | ndwi_abs | mndwi_abs | delta_ndwi | delta_mndwi_2025 | cell_delta_005 | delta_mndwi_2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sawah Kontrak 1 | 107.83064 | -6.39555 | True | inundated | 2025-02-17 | survei awal 2025 | -0.563 | -0.367 | -0.052 | 0.058 | TP | - |
| Sawah Impres | 107.80748 | -6.3977 | False | safe | 2025-02-17 | survei awal 2025 | -0.772 | -0.553 | -0.313 | -0.329 | TN | - |
| Sawah PU & Keprak | 107.81818 | -6.38834 | True | inundated | 2025-02-17 | survei awal 2025 | -0.415 | -0.197 | - | - | - | - |
| Sawah Kontrak 2 | 107.82643 | -6.39678 | True | inundated | 2025-02-17 | survei awal 2025 | -0.33 | -0.148 | 0.114 | 0.237 | TP | 0.648 |
| Blok Utara Tengah (N1) | 107.821784 | -6.386208 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.215 | 0.099 | 0.052 | 0.103 | FP | - |
| Blok Barat Laut (N2) | 107.81889 | -6.388822 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.573 | -0.319 | - | - | - | - |
| Blok Tengah Utara (N3) | 107.823502 | -6.389116 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.223 | 0.216 | 0.188 | 0.384 | FP | 0.348 |
| Blok Barat Tengah (N4) | 107.818758 | -6.391461 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.468 | -0.234 | -0.47 | -0.371 | TN | - |
| Blok Tengah Timur (N5) | 107.825203 | -6.392173 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.482 | -0.217 | - | - | - | 0.736 |
| Blok Tengah Tenggara (N6) | 107.826465 | -6.393998 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.459 | -0.2 | 0.02 | 0.188 | FP | 0.522 |
| Blok Barat Daya 1 (N7) | 107.820046 | -6.394336 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.56 | -0.327 | -0.172 | 0.099 | FP | -0.245 |
| Blok Barat Daya 2 (N8) | 107.822747 | -6.395139 | True | safe | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) | -0.61 | -0.402 | -0.298 | -0.041 | TN | -0.038 |
| Lekukan Kali Tengah (P1) | 107.827984 | -6.389043 | True | inundated | 2026-12-10 | wawancara warga lokal 2026-12-10 (blind Google Maps, langganan musim hujan) | -0.443 | -0.17 | -0.195 | 0.082 | TP | 0.601 |
| Koridor Jalan Selatan (P2) | 107.827647 | -6.397281 | True | inundated | 2026-12-10 | wawancara warga lokal 2026-12-10 (blind Google Maps, langganan musim hujan) | -0.324 | -0.029 | 0.066 | 0.366 | TP | 0.108 |
| Bantaran Kali Tenggara (P3) | 107.830355 | -6.39656 | True | inundated | 2026-12-10 | wawancara warga lokal 2026-12-10 (blind Google Maps, langganan musim hujan) | -0.534 | -0.288 | -0.33 | -0.061 | FN | 0.011 |

## Tabel 3 — Benchmark Morfologi Geometri Sintetis (Retensi %)

| operator | river_pct | bunds_pct | blobs_pct | body_pct | all_px_pct |
| --- | --- | --- | --- | --- | --- |
| circular r=1 | 0.0 | 0.0 | 75.0 | 99.0 | 80.3 |
| circular r=2 | 0.0 | 0.0 | 0.0 | 97.0 | 68.3 |
| small objects >=12px | 100.0 | 0.0 | 100.0 | 100.0 | 94.5 |
| path len=9 | 50.9 | 0.0 | 0.0 | 100.0 | 75.5 |
| path len=15 | 35.1 | 0.0 | 0.0 | 100.0 | 73.9 |
| preserve len=15 | 100.0 | 0.0 | 0.0 | 100.0 | 80.5 |
| clean len=15 | 100.0 | 0.0 | 0.0 | 100.0 | 80.5 |

## Tabel 3b — Dampak Morfologi pada Mask Nyata (2025-02-17, Delta MNDWI > 0,05)

| operator | water_ha | kept_pct |
| --- | --- | --- |
| none (raw) | 43.37 | 100.0 |
| circular r=1 | 46.2 | 106.5 |
| circular r=2 | 48.43 | 111.7 |
| path len=15 | 81.5 | 187.9 |
| clean len=15 | 43.16 | 99.5 |

## Tabel 4 — Ringkasan Kontrol Null-Model & Urutan Komposit

| Ukuran | Nilai |
|---|---|
| Jendela tenang dijalankan / terpakai (>=90% irisan) | 17 / 14 |
| Median tenang (index-of-median) | 17.86 ha |
| p90 tenang (index-of-median) | 64.41 ha |
| Maksimum tenang (index-of-median) | 88.68 ha |
| Median tenang (median-of-index) | 15.70 ha |
| Maksimum tenang (median-of-index) | 87.92 ha |
| Jendela banjir 2025-02-17 (iom / moi) | 43.37 ha / 43.69 ha |
| Jendela tenang di bawah banjir | 10 / 14 |
| Selisih rata-rata / maks antar-urutan komposit | 1.31 ha / 3.53 ha |

## Tabel 4b — Sensitivitas Ambang Delta MNDWI (2025-02-17)

| threshold | tp | fn | fp | tn | recall | specificity | balanced_acc | water_ha | water_pct_aoi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.03 | 4.0 | 1.0 | 4.0 | 3.0 | 0.8 | 0.429 | 0.614 | 46.93 | 27.3 |
| 0.04 | 4.0 | 1.0 | 4.0 | 3.0 | 0.8 | 0.429 | 0.614 | 45.22 | 26.3 |
| 0.05 | 4.0 | 1.0 | 4.0 | 3.0 | 0.8 | 0.429 | 0.614 | 43.37 | 25.2 |
| 0.06 | 3.0 | 2.0 | 4.0 | 3.0 | 0.6 | 0.429 | 0.514 | 41.81 | 24.3 |
| 0.08 | 3.0 | 2.0 | 4.0 | 3.0 | 0.6 | 0.429 | 0.514 | 38.87 | 22.6 |
| 0.1 | 2.0 | 3.0 | 3.0 | 4.0 | 0.4 | 0.571 | 0.486 | 36.31 | 21.1 |
