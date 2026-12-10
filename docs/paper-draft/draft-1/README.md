# Draft 1 — Bundel Artikel Ilmiah Fase 1 (PCD Klasik)

- **Versi:** `draft-1` (11 Desember 2026)
- **Lingkup:** Fase 1 Pengolahan Citra Digital (PCD) klasik tanpa *machine learning* (branch `v2`)
- **Naskah utama:** [draft-artikel-pcd.md](draft-artikel-pcd.md)
- **Run kanonis:** `20261211-015908_2025-02-17-t2` (15 blok validasi pada [run/validation_points.json](run/validation_points.json))

Bundel ini bersifat mandiri (*self-contained*) dan berisi salinan beku (*snapshot*) seluruh figur, tabel CSV, serta arsip *run* kanonis yang dipanggil oleh `draft-artikel-pcd.md`, sehingga naskah tetap terbaca utuh tanpa bergantung pada folder `outputs/` yang di-gitignore.

---

## Struktur Folder & Pemetaan ke Naskah

```text
draft-1/
├── README.md                              # Manifes bundel ini
├── draft-artikel-pcd.md                   # Naskah lengkap (Judul ID/EN, Abstrak, Bab 1–5, 8 tabel, 5 gambar)
├── figures/                               # 5 figur publikasi 300 DPI (tautan relatif langsung di naskah)
│   ├── fig1_study_area_and_points.png     # Gambar 1 (Bab 3.1) — AOI 172,7 ha & 15 blok validasi
│   ├── fig2_monthly_coverage.png          # Gambar 2 (Bab 4.1) — Cakupan bulanan & masker awan
│   ├── fig3_threshold_sweep_and_otsu.png  # Gambar 3 (Bab 4.2) — Sapuan ambang ΔMNDWI, Otsu, & per blok
│   ├── fig4_morphology_comparison.png     # Gambar 4 (Bab 4.3) — Morfologi sintetis, citra nyata, & retensi
│   └── fig5_null_model_control.png        # Gambar 5 (Bab 4.4) — Kontrol null-model 2025 vs banjir
├── tables/                                # Sumber data kanonis seluruh tabel di Bab 4
│   ├── results_summary.md                 # Ringkasan kanonis terverifikasi seluruh angka eksperimen
│   ├── table1_cloud_masking.csv           # Sumber Tabel 2 — Cakupan SCL vs QA60 vs Strict
│   ├── monthly_coverage.csv               # Sumber Gambar 2a — Cakupan bulanan Jan 2024–Okt 2026
│   ├── table2_index_baselines.csv         # Sumber Tabel 3 — Perbandingan NDWI, MNDWI, ΔNDWI, ΔMNDWI, Otsu
│   ├── table2b_validation_points.csv      # Sumber Tabel 4 — Nilai per blok validasi (15 blok)
│   ├── sweep_delta_mndwi.csv              # Sumber Gambar 3a — Sapuan 121 ambang ΔMNDWI
│   ├── table3_morphology_synthetic.csv    # Sumber Tabel 5 — Retensi per kelas geometri sintetis
│   ├── table3b_morphology_real.csv        # Sumber Tabel 6 — Dampak morfologi pada mask nyata 2025-02-17
│   ├── table4_null_model.csv              # Sumber Tabel 7 — Sebaran 17 jendela tenang 2025 & komposit
│   └── table4b_threshold_sensitivity.csv  # Sumber Tabel 8 — Sensitivitas ambang ΔMNDWI (0,03–0,10)
└── run/                                   # Snapshot arsip run terkunci & titik validasi
    ├── run.json                           # Parameter, metrik, & statistik Otsu run 2025-02-17 t2
    ├── points.csv                         # Nilai & sel klasifikasi tiap blok pada run terkunci
    ├── sweep.csv                          # Sapuan ambang lengkap pada run terkunci
    ├── summary.md                         # Ringkasan otomatis run
    ├── water_mask.png                     # Pratinjau mask air mentah
    └── validation_points.json             # Snapshot 15 blok validasi dari src/validation_points.json
```

> **Catatan diagram Bab 3.2:** Diagram alur arsitektur sistem pada Subbab 3.2 ditulis menggunakan blok kode `mermaid`. Diagram tersebut langsung terender di GitHub atau pratinjau Markdown modern; jika naskah akan dikonversi ke `.docx` atau LaTeX untuk template jurnal, render blok Mermaid tersebut menjadi gambar PNG terlebih dahulu.

---

## Reproduksi dari Kode Sumber

Untuk menghasilkan ulang seluruh angka, tabel CSV, lima figur 300 DPI, dan arsip *run* terbaru ke `outputs/` dari repositori utama:

```bash
/opt/miniconda3/envs/ee/bin/python src/reproduce.py
```
