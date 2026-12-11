# Draft 3 — Bundel Artikel Ilmiah Tata Letak 2 Kolom (Jurnal IEEE / SINTA)

- **Versi:** `draft-3` (11 Desember 2026) — arsip versi sebelumnya tetap utuh di `../draft-1/` dan `../draft-2/`.
- **Lingkup:** Isi naskah, tabel, persamaan, dan 10 gambar identik dengan `draft-2`, disusun ulang dalam format jurnal akademik **2 kolom** (`8,15 cm` per kolom) untuk badan artikel dan daftar pustaka, sambil mempertahankan **1 kolom penuh** (`17,0 cm`) pada judul, abstrak, serta tabel/gambar/persamaan lebar melalui *continuous section break* Word.
- **Naskah sumber:** [draft-artikel-pcd.md](draft-artikel-pcd.md)
- **Dokumen Word siap baca/kumpul (2 kolom):** [laporan-artikel-pcd.docx](laporan-artikel-pcd.docx)

---

## Pemetaan Tata Letak 1 Kolom vs 2 Kolom pada DOCX

- **1 Kolom penuh (`17,0 cm`):**
  - Judul Indonesia & Inggris, **Abstrak**, **Kata Kunci**, **Abstract**, dan **Keywords** (ditutup garis pemisah tipis sebelum Bab 1).
  - Seluruh tabel (**Tabel 1–10**) beserta judul tabel dan catatan di bawah Tabel 9.
  - Figur lebar / multi-panel (**Gambar 1–6** dan **Gambar 8**).
  - Persamaan panjang multi-sukubanyak (**Persamaan 5** dan **Persamaan 8**).
- **2 Kolom jurnal (`2 × 8,15 cm`, jarak kolom `0,7 cm`):**
  - Seluruh isi teks **Bab 1–5** (`10 pt` *Times New Roman*, *justified*) dan **Daftar Pustaka** (`9 pt`, *hanging indent*).
  - Persamaan ringkas (**Persamaan 1–4, 6, 7**) terpusat rapi di dalam kolom `8,15 cm`.
  - Peta interaktif berasio tegak (**Gambar 7a, 7b, 7c** dengan lebar `7,8 cm` pas di dalam kolom).

---

## Membangun Ulang Dokumen Word (2 Kolom)

```bash
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 src/build_paper_docx.py --draft draft-3 --two-column --skip-flowchart
```
