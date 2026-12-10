# Analisis genangan — 2025-02-17-t2

Disimpan: 2026-12-11 01:59:08  
Catatan: canonical Phase-1 reproduction (15 validation blocks)

## Konfigurasi

| Parameter | Nilai |
|---|---|
| Jendela kejadian | 2025-02-22..2025-03-04 |
| Jendela referensi | 2024-11-01..2024-12-31 |
| Besaran | MNDWI delta |
| Masker awan | scl |
| Ambang | 0.05 |
| Panjang morfologi | 15 piksel |

## Hasil

| Ukuran | Nilai |
|---|---|
| Cakupan AOI | 55% |
| Cakupan jendela kejadian | 100% |
| Cakupan jendela referensi | 55% |
| Luas AOI | 172.0 ha |
| Air mentah | 43.4 ha |
| Air setelah morfologi | 43.2 ha |

## Titik validasi

| Titik | Ground truth | Nilai | Observed on | Source |
|---|---|---|---|---|
| Sawah Kontrak 1 | inundated | 0.058 | 2025-02-17 | survei awal 2025 |
| Sawah Impres | safe | -0.329 | 2025-02-17 | survei awal 2025 |
| Sawah PU & Keprak | inundated | - | 2025-02-17 | survei awal 2025 |
| Sawah Kontrak 2 | inundated | 0.237 | 2025-02-17 | survei awal 2025 |
| Blok Utara Tengah (N1) | safe | 0.103 | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Blok Barat Laut (N2) | safe | - | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Blok Tengah Utara (N3) | safe | 0.384 | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Blok Barat Tengah (N4) | safe | -0.371 | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Blok Tengah Timur (N5) | safe | - | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Blok Tengah Tenggara (N6) | safe | 0.188 | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Blok Barat Daya 1 (N7) | safe | 0.099 | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Blok Barat Daya 2 (N8) | safe | -0.041 | 2025-02-17 | wawancara warga lokal 2026-11-06 (verifikasi peta MNDWI awal) |
| Lekukan Kali Tengah (P1) | inundated | 0.082 | 2026-12-10 | wawancara warga lokal 2026-12-10 (blind Google Maps, langganan musim hujan) |
| Koridor Jalan Selatan (P2) | inundated | 0.366 | 2026-12-10 | wawancara warga lokal 2026-12-10 (blind Google Maps, langganan musim hujan) |
| Bantaran Kali Tenggara (P3) | inundated | -0.061 | 2026-12-10 | wawancara warga lokal 2026-12-10 (blind Google Maps, langganan musim hujan) |

## Confusion matrix pada ambang 0.05

| | prediksi air | prediksi kering |
|---|---|---|
| tergenang | 4 | 1 |
| aman | 4 | 3 |

Balanced accuracy: 0.61  
Luas air pada ambang ini: 43.4 ha (25% AOI)
Ambang Otsu (pembanding): 0.045 (43.4 ha)

> Ambang di dalam plateau bersifat sembarang. Dengan satu titik kontrol, matrix ini tidak membuktikan ambangnya benar.
