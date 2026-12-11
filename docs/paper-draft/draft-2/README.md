# Draft 2 — Bundel Artikel Ilmiah Terpadu (Perbaikan Dokumen & Word Publisher)

- **Versi:** `draft-2` (11 Desember 2026) — arsip versi sebelumnya tetap utuh di `../draft-1/`.
- **Lingkup:** Fase 1 PCD klasik (utama) beserta uji pendahuluan pembanding Fase 2 (*machine learning* multi-pita) pada Desa Citrajaya (`172,7 ha`, 15 blok validasi).
- **Naskah utama:** [draft-artikel-pcd.md](draft-artikel-pcd.md)
- **Dokumen Word siap baca/kumpul:** [laporan-artikel-pcd.docx](laporan-artikel-pcd.docx)

---

## Ringkasan Perbaikan dari `draft-1` ke `draft-2`

1. **Diagram alur arsitektur (Gambar 2) terender penuh:** Blok kode Mermaid pada Subbab 3.2 diganti menjadi diagram resolusi 300 DPI [fig2_pipeline_architecture.png](figures/fig2_pipeline_architecture.png) yang memetakan alur Fase 1 (PCD klasik) dan cabang pembanding Fase 2 (ML multi-pita).
2. **Persamaan matematis & tipografi Word bersih:** Seluruh 8 persamaan terpusat ditulis menggunakan persamaan Word asli (*OMML*), seluruh simbol matematika sebaris dirender menjadi Unicode/subskrip/superskrip Word, dan seluruh sisa sintaks Markdown (`backtick`, tanda bintang `*`, atau `\` LaTeX) dihilangkan dari isi paragraf, *caption*, serta sel tabel.
3. **Sterilisasi nama berkas internal & istilah repositori:** Penyebutan berkas/variabel kode internal (`config.AOI_RING`, `src/*.py`, `src/*.json`, `outputs/runs/...`, `morphology.clean()`, `ee.Image.pixelArea()`, `connectedPixelCount`, `earthengine-api`, `Conda ee`, `streamlit-folium`) diubah menjadi narasi ilmiah baku.
4. **Penyeragaman nama variabel & jendela:**
   - `pre_event_2025_02` → `Ref Nov–Des 2024`, `pre_event_2026_01` → `Ref Des 2025–Jan 2026`, `dry_season_2024` → `Ref Kemarau 2024` (selaras dengan sumbu Gambar 3).
   - `delta_MNDWI` pada Tabel 10 diseragamkan menjadi $\Delta\text{MNDWI}$; label `inundated`/`safe` pada Tabel 4 diseragamkan menjadi `Tergenang`/`Aman`.
   - Nama operator morfologi diseragamkan di Tabel 1, Tabel 5, Tabel 6, dan teks (`Circular r=1/2`, `Small Objects (≥ 12 px)`, `Path opening (L=9/15)`, `Preserve-linear (L=15)`, `Clean (L=15, diusulkan)`).
   - Penjelasan selisih luas bersih Fase 1 (`43,71 ha` pada Tabel 9 vs `43,16 ha` pada Tabel 6) ditambahkan eksplisit di bawah Tabel 9.
   - Penomoran gambar dirapikan berurutan dari **Gambar 1** hingga **Gambar 8** (10 berkas gambar tertanam penuh).

---

## Struktur Folder & Pemetaan ke Naskah

```text
draft-2/
├── README.md                              # Manifes & catatan perbaikan versi 2
├── draft-artikel-pcd.md                   # Naskah Markdown bersih (Bab 1–5, 10 tabel, Gambar 1–8)
├── laporan-artikel-pcd.docx               # Dokumen Word hasil kompilasi otomatis (OMML + gambar 300 DPI + tabel booktabs)
├── figures/                               # 10 gambar tersemat berurutan (Gambar 1 s.d. Gambar 8)
│   ├── fig1_study_area_and_points.png     # Gambar 1 (Bab 3.1) — Poligon AOI 172,7 ha & 15 blok validasi
│   ├── fig2_pipeline_architecture.png     # Gambar 2 (Bab 3.2) — Diagram alur Fase 1 & Fase 2 (pengganti Mermaid)
│   ├── fig3_monthly_coverage.png          # Gambar 3 (Bab 4.1) — Cakupan bulanan & masker awan SCL/QA60/Strict
│   ├── fig4_threshold_sweep_and_otsu.png  # Gambar 4 (Bab 4.2) — Sapuan ambang ΔMNDWI, Otsu, & per blok
│   ├── fig5_morphology_comparison.png     # Gambar 5 (Bab 4.3) — Morfologi sintetis, citra nyata, & retensi
│   ├── fig6_null_model_control.png        # Gambar 6 (Bab 4.4) — Kontrol null-model 2025 vs banjir
│   ├── fig7a_peta_fase1_mndwi.jpg         # Gambar 7a (Bab 4.5) — Peta interaktif Fase 1 (ΔMNDWI > 0,05)
│   ├── fig7b_peta_fase2_rf.jpg            # Gambar 7b (Bab 4.5) — Peta interaktif Fase 2 (Random Forest)
│   ├── fig7c_peta_fase2_kmeans.jpg        # Gambar 7c (Bab 4.5) — Peta interaktif Fase 2 (K-Means k=4)
│   └── fig8_perbandingan_fase1_vs_fase2.png # Gambar 8 (Bab 4.5) — Perbandingan spasial Fase 1 vs Fase 2
├── tables/                                # 12 berkas CSV & ringkasan kanonis Tabel 2–10
└── run/                                   # Snapshot arsip run terkunci 2025-02-17 & validation_points.json
```

---

## Membangun Ulang Diagram & Dokumen Word

```bash
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 src/build_paper_docx.py
```
