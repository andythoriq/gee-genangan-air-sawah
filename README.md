# Deteksi Genangan Sawah — Desa Citrajaya, Kabupaten Subang

**Topik:** Capstone Project Praktikum Pengolahan Citra Digital (PCD) — Analisis Perubahan Sebaran Genangan Air Berbasis Citra Satelit Sentinel-2.

**Masalah Nyata:** Genangan berlebih atau yang bertahan lebih dari 3–4 hari dapat merusak padi muda. Sistem ini menghasilkan peta indikasi kebasahan/genangan antarwaktu, statistik luas (ha), validasi titik lapangan, serta prioritas petak yang perlu diperiksa.

---

## Roadmap Capstone (2 Tahap)

1. **Fase 1 (`v2`, Saat Ini) — Full Pengolahan Citra Digital Klasik:**
   Seluruh rantai pemrosesan menggunakan operator PCD yang dapat dijelaskan per langkah (tanpa pelatihan model ML):
   - **Masking Awan & Komposit:** Penyaringan per piksel berbasis **SCL** (Scene Classification Layer) + komposit median (`src/sentinel.py`). *QA60 ditolak secara empiris karena membuang piksel cerah di AOI ini.*
   - **Ekstraksi Fitur & Operasi Titik Multitemporal:** **MNDWI** (Hijau − SWIR1) / (Hijau + SWIR1) untuk air keruh/bersedimen, dibandingkan dengan **NDWI** sebagai baseline pembanding (`src/indices.py`), lalu dihitung **delta MNDWI** (`kejadian − referensi`).
   - **Segmentasi / Thresholding:** Sapuan 121 ambang terhadap titik validasi (`0,05` sebagai titik operasi) dengan **Otsu thresholding** bebas label sebagai pembanding independen (`src/calibrate_threshold.py`).
   - **Morfologi Pelestarian Sungai:** *Path opening* 17 arah (`preserve_linear`, panjang 15 piksel) + *closing* (`src/morphology.py`) untuk membersihkan noise dan pematang tanpa menghapus sungai sempit (retensi kanal sintetis 100% vs *opening* lingkaran 0%).
   - **Kontrol Null-Model & Visualisasi:** Uji lantai musiman pada 17 jendela tenang (`src/null_model.py`) serta dashboard interaktif Streamlit dengan perbandingan *side-by-side* citra mentah vs olahan dan menu pelabelan titik *blind* (`src/app.py`).

2. **Fase 2 (`v3`, Akhir Desember / Awal Januari) — + Machine Learning Sederhana:**
   Temuan kontrol *null-model* menunjukkan bahwa satu indeks tunggal (`delta MNDWI`) belum mampu memisahkan genangan banjir dari sawah olah tanah berlumpur (`43,4 ha` berada pada peringkat 10/14 di bawah `p90 = 64,4 ha`). Pada paruh kedua praktikum, fitur multi-band (`B2, B3, B4, B8, B11, B12, MNDWI, NDWI, NDVI, delta MNDWI`) akan digabungkan dengan ML sederhana (*K-Means* / *Decision Tree* / *Random Forest*) dan tetap dibersihkan dengan `morphology.clean()`.

---

## Struktur Repositori

```text
deteksi-genangan-sawah/
├── src/
│   ├── config.py                # AOI poligon (172,7 ha), event, baseline, loader & validator titik
│   ├── validation_points.json   # Sumber tunggal titik validasi (sinkron CLI & Streamlit)
│   ├── sentinel.py              # Akses Sentinel-2 L2A, masker SCL/QA60, komposit median, cakupan
│   ├── indices.py               # MNDWI (utama) & NDWI (pembanding)
│   ├── calibrate_threshold.py   # Sapuan ambang, confusion matrix, dan Otsu
│   ├── morphology.py            # Path opening 17 arah, preserve_linear, closing, circular baseline
│   ├── evaluate_morphology.py   # Uji geometri sintetis & penerapan ke mask nyata
│   ├── null_model.py            # Kontrol lantai variasi musiman pada jendela tenang
│   ├── compare_baseline.py      # Eksplorasi MNDWI absolut kejadian vs referensi
│   ├── preview_event.py         # Diagnostik cakupan awan & pratinjau satu jendela
│   ├── runs.py                  # Simpan hasil run ke outputs/runs/
│   ├── reproduce.py             # Reproduksi satu perintah: 4 eksperimen, tabel CSV, 5 figur, & arsip run
│   ├── farmer_map.py            # Pembangkit peta prioritas petak untuk petani (HTML & PNG Fase 1/2)
│   ├── phase2_ml.py             # Evaluasi Fase 2 ML multi-band (K-Means, CART, Random Forest LOPO-CV)
│   ├── build_paper_docx.py      # Pembangkit diagram alur & kompilator DOCX (1-kolom draft-2 & 2-kolom draft-3)
│   └── app.py                   # Dashboard Streamlit (peta, validasi, kalibrasi, Fase 2 ML, kelola titik blind)
├── docs/
│   ├── AGENTS.md                # Konteks proyek & panduan pengembangan
│   ├── Glossarium.md            # Daftar istilah teknis proyek
│   ├── agent-reports/           # Laporan teknis, laporan proses, dan Definition of Done Fase 1
│   ├── dari-dosen/              # Arahan praktikum & contoh artikel acuan
│   ├── paper-draft/             # Bundel draft artikel ilmiah (draft-1/, draft-2/ 1-kolom, draft-3/ 2-kolom jurnal)
│   └── paper-references*/       # Literatur acuan (PDF di-gitignore)
├── data/                        # Data lokal / ekspor fitur (Fase 2, di-gitignore)
├── notebooks/                   # Eksperimen notebook (Fase 2)
├── outputs/                     # Peta HTML, CSV, PNG, dan arsip runs (di-gitignore)
└── environment.yml              # Spesifikasi environment Conda (ee)
```

---

## Cara Menjalankan

```bash
# 1. Setup environment dan autentikasi Google Earth Engine
conda env create -f environment.yml
conda activate ee
earthengine authenticate

# 2. Jalankan dashboard Streamlit (termasuk tab Kelola titik blind)
python -m streamlit run src/app.py

# 3. Reproduksi satu perintah seluruh eksperimen, tabel CSV, figur PNG, dan arsip run final
python src/reproduce.py

# 4. Atau jalankan modul evaluasi per tahap secara terpisah
python src/preview_event.py --diagnose
python src/calibrate_threshold.py --event 2025-02-17 --mode delta
python src/evaluate_morphology.py
python src/null_model.py --flood-start 2025-02-22 --flood-end 2025-03-04 --flood-ha 43.4 --csv
```
