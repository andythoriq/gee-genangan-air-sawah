# Definisi Selesai — Fase 1 (`v2`, Full PCD Klasik) Capstone Praktikum PCD

Dokumen kendali penutupan **Fase 1 (`v2` — Paruh Semester Awal: Full PCD Klasik)** untuk Capstone
Project Praktikum Pengolahan Citra Digital. Ditulis 2026-12-04, diselaraskan 2026-12-05.
Rujukan: `docs/agent-reports/2026-11-05-data-availability-and-threshold.md`,
`docs/agent-reports/laporan-2026-11-06.md`, `docs/Glossarium.md`.

---

## 0. Kalimat "sudah"

> Proyek ini selesai ketika seorang reviewer dapat membuka repositori, menjalankan satu
> rangkaian perintah, memperoleh angka yang **sama persis** dengan yang tertulis di laporan,
> dan setiap kalimat di laporan dapat ditunjuk buktinya: satu angka, satu tabel, atau satu
> pernyataan batasan.

Selesai **bukan** berarti hasilnya positif. Selesai berarti setiap pertanyaan punya jawaban
yang didukung bukti — termasuk jawaban "tidak bisa dijawab dengan data ini". Proyek yang
menyimpulkan "luas banjir tidak dapat dibuktikan" dan menuliskan alasannya dengan angka
adalah proyek yang selesai; proyek yang menyimpulkan "43,4 ha tergenang" tanpa kontrol
adalah proyek yang belum.

---

## 1. Batas

### 1.1 Dalam lingkup

| Aspek | Batas yang dipakai |
|---|---|
| Wilayah | Satu AOI, Desa Citrajaya, 172,7 ha, poligon 28 verteks di `config.AOI_RING` |
| Data | Sentinel-2 L2A `S2_SR_HARMONIZED`, B2/B3/B4/B8/B11 + SCL |
| Metode | Pengolahan citra digital klasik: indeks spektral, ambang, morfologi, komponen terhubung |
| Besaran | MNDWI delta terhadap jendela referensi |
| Kejadian | Hanya yang punya cakupan ≥50% di minimal satu jendela |
| Validasi | Titik lapangan yang sudah ada + tambahan yang dapat dipertanggungjawabkan |
| Luaran | Peta indikasi, statistik luas, matriks validasi, laporan + aplikasi Streamlit |

### 1.2 Di luar lingkup Fase 1 (`v2`) — jangan dikerjakan di fase ini

| Hal | Alasan |
|---|---|
| Machine learning / CNN | Di luar lingkup **Fase 1 (`v2`)** yang fokus penuh pada operasi PCD klasik; dijadwalkan sebagai ekstensi ML sederhana di **Fase 2 (`v3` — akhir Desember / awal Januari)** sesuai silabus praktikum |
| Sentinel-1 SAR | Mengubah basis data penelitian; perlu persetujuan dosen pengampu lebih dulu |
| Desa atau AOI lain | Satu kasus, bukan survei regional; menambah AOI menuntut validasi baru |
| Deret waktu bulanan / komposit bergulir | Sudah dihapus atas keputusan pemilik proyek; jangan dihidupkan kembali |
| Koreksi atmosferik sendiri | L2A sudah terkoreksi; menurunkan SR dari L1C menambah sumber galat tanpa menambah bukti |
| DEM / hidrogeomorfik | Rentang elevasi AOI hanya 5,4 m, sehingga pendekatan berbasis relief tidak transferable |
| Sampel acak 100 titik + interval kepercayaan | Hanya jika ingin memakai kata "akurasi"; bukan syarat kelulusan proyek |

### 1.3 Terblokir oleh data — ditulis sebagai batasan, bukan pekerjaan tertunda

| Hal | Sebab | Cara menutupnya |
|---|---|---|
| Kejadian 2026-01-29 | 0% cakupan di t1 dan t2 | Tulis di batasan: tidak ada citra, kejadian tidak dinilai |
| Referensi setahap (Februari tahun lain) | Januari–Februari hampir selalu 0% di lokasi ini | Tulis sebagai keterbatasan desain, bukan tugas |
| 46% AOI pada 2026-01-24 | Piksel berawan di seluruh jendela | Titik di area itu bernilai `None`; laporkan jumlahnya, jangan diisi |

---

## 2. Gerbang D — keputusan yang harus diambil

Keputusan, bukan pekerjaan teknis. Tidak butuh data baru; butuh satu kalimat yang jujur.

| ID | Yang harus ada | Kriteria lulus (terukur) | Verifikasi | Status |
|---|---|---|---|---|
| D1 | Klaim inti | Tidak ada kalimat yang menyebut hasil analisis sebagai area banjir definitif tanpa kualifikasi; ringkasan memuat batasan p90 null model (64,4 ha) dan peringkat 10/14 | `grep -rn "luas banjir\|luas genangan" docs/` lalu periksa setiap temuan | ✅ |
| D2 | Tabel kejadian final | Kejadian hanya dinilai bila ≥50% cakupan di satu jendela; yang dikeluarkan punya alasan angka | `preview_event.py --diagnose` | ✅ |
| D3 | Ambang operasional | 0,05 berada di plateau −0,32…0,05; \|Otsu − 0,05\| ≤ 0,02; disebut "titik operasi", bukan hasil optimasi | `calibrate_threshold.py --event 2025-02-17 --mode delta` | ✅ |

**D1 dan D2 sudah ditutup di `laporan-2026-11-06.md`.** Null model menempatkan 43,4 ha pada
peringkat 10 dari 14 jendela tenang (`p90 = 64,4 ha`). Ringkasan dan bagian klaim kini menyebut
eksplisit angka p90 dan peringkat tersebut, serta memisahkan dua event yang dinilai (`2025-02-17`
99%, `2026-01-24` 54%) dari `2026-01-29` (0%, dikeluarkan).

---

## 3. Gerbang M — data dan metode terkunci

| ID | Yang harus ada | Kriteria lulus (terukur) | Verifikasi | Status |
|---|---|---|---|---|
| M1 | `config.py` sebagai satu sumber | Angka bounding box awal yang sudah diganti tidak muncul lagi di dokumen; setiap komentar pengukuran di config punya tanggal | `grep -rn --include="*.md" "550\|277\|130 ha" docs/` | ✅ |
| M2 | Tabel cakupan per jendela | Enam jendela; selisih angka dokumen vs perintah = 0 | `preview_event.py --diagnose` | ✅ |
| M3 | Parameter morfologi final | Retensi kanal ≥90%, retensi blob = 0%, perubahan luas nyata ≤5% | `evaluate_morphology.py` | ✅ |

Status M3 terpenuhi: `clean(len=15)` memberi retensi sungai 100%, blob 0%, dan **43,7 ha**
berbanding 43,4 ha mentah (+0,7%). Perhatikan bahwa yang mencapainya adalah
`preserve_linear` (path opening + dilate/erode 1 px), bukan path opening sendirian —
path opening len=15 hanya mempertahankan 35% kanal.

**M1 dan M2 sudah disinkronkan:** angka bounding box eksplorasi awal pada
`2026-11-05-data-availability-and-threshold.md` telah diperbarui ke poligon survei 172,7 ha
(55% cakupan irisan, 43,4 ha mentah, 43,7 ha setelah morfologi), dan cakupan `2026-01-24 t2`
diseragamkan ke **54%** di seluruh dokumen serta `config.py`.

---

## 4. Gerbang V — validasi

Satu-satunya bagian yang butuh masukan dari luar kode.

| ID | Yang harus ada | Kriteria lulus (terukur) | Verifikasi | Status |
|---|---|---|---|---|
| V1 | Ground truth minimal | Per jendela yang dinilai: ≥3 positif dan ≥10 negatif yang **punya nilai**; semua negatif di dalam poligon AOI; jarak antar titik ≥60 m; setiap titik punya `observed_on` dan `source` | `calibrate_threshold.py` baris "n of m points have data" | ☐ |
| V2 | Matriks final | TP+FN+FP+TN = jumlah titik berlabel yang punya nilai; ditampilkan per titik sehingga satu FN dapat dilacak | keluaran "Sel per titik pada ambang …" | ☐ |
| V3 | Metrik dan aturan bahasa | Recall, specificity, balanced accuracy dilaporkan; dokumen menyatakan "bukan sampel acak, tanpa interval kepercayaan"; kata "akurasi" hanya muncul dengan kualifikasi | baca laporan | ☐ |

**Mengapa ≥10 negatif.** Dengan satu negatif, specificity hanya bisa bernilai 0 atau 1 —
bukan pengukuran, melainkan satu bit. Sepuluh negatif memberi resolusi 0,1 dan cukup untuk
mendeteksi masalah besar (misalnya model menandai sawah kering sebagai air).

**Mengapa ≥3 positif ber-nilai.** Hari ini Sawah PU & Keprak tidak punya nilai di jendela
referensi 2024, sehingga hanya dua positif yang masuk matriks. Dua positif tidak dapat
membedakan "model bekerja" dari "kebetulan".

**Alur pengumpulan titik bebas *label leakage* (di `src/app.py`):** Tab **Kelola titik (blind)**
menyimpan ground truth (`safe` / `inundated`) ke `src/validation_points.json` tanpa menampilkan
nilai MNDWI, delta, maupun mask air (hanya basemap, poligon AOI, dan opsional area bebas awan).
Sistem otomatis memvalidasi titik baru berada di dalam AOI, berjarak `>= 60 m` dari titik lain,
dan memiliki `observed_on` + `source`, lalu menghitung ulang TP/TN/FP/FN secara otomatis saat
tombol **Hitung** dijalankan.

**Jalur keluar bila V1 tidak terpenuhi.** Nyatakan jendela itu **tidak dinilai**, tulis
jumlah titik yang punya data, dan hentikan klaim akurasi. Proyek tetap selesai; yang
gagal adalah validasinya, dan itu dilaporkan sebagai hasil.

---

## 5. Gerbang K — kontrol dan sensitivitas

| ID | Yang harus ada | Kriteria lulus (terukur) | Verifikasi | Status |
|---|---|---|---|---|
| K1 | Null model dengan konfigurasi final | 17 jendela dijalankan, 14 ber-nilai; luas kejadian dibandingkan p90 null (64,4 ha); keputusan lulus/gagal ditulis eksplisit | `null_model.py --flood-ha 43.4 --csv` | ✅ |
| K2 | Sensitivitas urutan komposit | Selisih rata-rata <5 ha dan peringkat jendela tidak berubah | dua kali `null_model.py --order` | ✅ |
| K3 | Sensitivitas ambang | Luas air di kedua ujung plateau dilaporkan (84 ha vs 43 ha) | `calibrate_threshold.py` blok sweep | ✅ |

K1 sudah ditutup di `laporan-2026-11-06.md`: median 17,9 ha, p90 64,4 ha, maksimum 88,7 ha,
kejadian 43,4 ha (peringkat 10/14, gagal melampaui p90).

---

## 6. Gerbang A — angka terkunci

| ID | Yang harus ada | Kriteria lulus (terukur) | Verifikasi | Status |
|---|---|---|---|---|
| A1 | Satu run tersimpan | `outputs/runs/<timestamp>/` berisi `run.json`, `points.csv`, `sweep.csv`, `summary.md`, `water_mask.png`; angka di `summary.md` identik dengan laporan | `ls outputs/runs` lalu bandingkan | ☐ |
| A2 | Tidak ada angka basi | Setiap angka di dokumen dapat dilacak ke run, CSV, atau perintah; grep angka lama = 0 | telusuri tabel §8 | ☐ |

Hari ini `outputs/runs/` belum ada. Tanpa itu, angka di laporan hanya hidup di laporan.

---

## 7. Gerbang P — dokumen dan reproduksi

| ID | Yang harus ada | Kriteria lulus (terukur) | Verifikasi | Status |
|---|---|---|---|---|
| P1 | README sesuai metode aktual | Menyebut MNDWI + delta + `preserve_linear`; NDWI tidak lagi disebut metode utama | baca `README.md` | ✅ |
| P2 | Glossarium lengkap | Setiap istilah teknis di laporan punya entri; tambahan minimal: *frekuensi awan*, *label per event*, *plateau*, *p90 null* | `grep` istilah | ✅ |
| P3 | Daftar klaim terlarang | Setiap larangan disertai angka pendukungnya | baca laporan | ✅ |
| P4 | Reproduksi satu perintah | Satu skrip menghasilkan semua tabel angka yang dipakai laporan | jalankan skrip itu dari clone bersih | ☐ |

P1 dan P2 sudah diselesaikan di `README.md` dan `docs/Glossarium.md` (termasuk perbaikan path
`docs/agent-reports/laporan-2026-11-06.md` serta entri *blind labeling*).

---

## 8. Angka kanonik

Semua dokumen harus memakai angka ini. Kalau berbeda, dokumen yang salah.

| Besaran | Nilai | Sumber |
|---|---|---|
| Luas AOI | 172,7 ha | `config.AOI_RING` |
| Cakupan 2025-02-17 t2 | 99% | `preview_event.py --diagnose` |
| Cakupan 2026-01-24 t2 | 54% | idem |
| Cakupan 2026-01-29 t1/t2 | 0% / 0% | idem |
| Ambang operasional | 0,05 | `config.CALIBRATED_DELTA_THRESHOLD` |
| Plateau balanced accuracy 1,00 | −0,32 … 0,05 | `calibrate_threshold.py` |
| Luas air pada 0,05 | 43,4 ha | idem |
| Luas air di ujung bawah plateau | 84 ha | idem |
| Otsu jendela banjir | 0,045 | idem |
| Null: median / p90 / maks | 17,9 / 64,4 / 88,7 ha | `outputs/null_model.csv` |
| Selisih urutan komposit | 1,3 ha rata-rata, 3,6 ha maksimum | `null_model.py --order` |
| Morfologi: kanal / blob / luas nyata | 100% / 0% / 43,7 ha | `evaluate_morphology.py` |

Dua angka di tabel ini belum ada di dokumen mana pun: **p90 = 64,4 ha** dan **peringkat
kejadian 10 dari 14**. Keduanya dihitung dari `outputs/null_model.csv` (14 jendela ber-nilai,
diurutkan: 1,4 · 2,5 · 3,2 · 10,5 · 10,6 · 14,5 · 16,4 · 19,3 · 22,9 · 41,3 · 56,7 · 58,2 ·
64,4 · 88,7). Itu sebabnya K1 masih ◐, bukan ✅.

---

## 9. Urutan pengerjaan

Ketergantungan: **V2 → V1**, **A1 → V2 + K1**, **A2 → A1**, **P4 → A2**.
Selain itu bebas dijalankan paralel.

1. **D1 dan D2** — keputusan, tidak butuh data baru, bisa selesai lebih dulu.
2. **V1** — satu-satunya yang butuh masukan lapangan; kerjakan paralel dengan yang lain.
3. **V2, V3** — otomatis begitu V1 ada.
4. **K1** — tulis kriteria p90, angkanya sudah tersedia.
5. **A1, A2** — kunci angka setelah V dan K final.
6. **P1–P4** — dokumen terakhir, karena harus memakai angka yang sudah terkunci.

---

## 10. Checklist penutupan

- [x] D1 — ringkasan memuat batasan p90; hasil tidak disebut area banjir definitif
- [x] D2 — tabel kejadian final (dua dinilai, satu dikeluarkan)
- [x] D3 — ambang 0,05 dengan justifikasi plateau + Otsu
- [x] M1 — tidak ada angka bounding box lama di dokumen
- [x] M2 — cakupan per jendela konsisten dengan perintah
- [x] M3 — parameter morfologi terverifikasi
- [ ] V1 — ≥3 positif dan ≥10 negatif ber-nilai per jendela *(alat input blind siap di `src/app.py`)*
- [ ] V2 — matriks final dengan sel per titik
- [ ] V3 — metrik + aturan bahasa
- [x] K1 — null model dengan kriteria p90 tertulis
- [x] K2 — sensitivitas urutan komposit
- [x] K3 — sensitivitas ambang
- [ ] A1 — run final tersimpan di `outputs/runs/`
- [ ] A2 — semua angka terlacak
- [x] P1 — README sesuai metode aktual
- [x] P2 — Glossarium lengkap
- [x] P3 — daftar klaim terlarang
- [ ] P4 — reproduksi satu perintah

**12 selesai · 6 belum (V1–V3, A1–A2, P4).**

---

## 11. Yang tidak boleh dilakukan untuk mempercepat penutupan

| Tindakan | Mengapa dilarang |
|---|---|
| Menambah titik setelah melihat nilai indeks di titik itu | Label leakage; seluruh angka akurasi menjadi bias ke atas |
| Menggeser jendela setelah melihat jendela mana yang cerah | Memilih hasil, bukan menguji hipotesis |
| Menyebut 43,4 ha area banjir definitif | Bertentangan dengan p90 null model (64,4 ha) |
| Melaporkan balanced accuracy 1,00 tanpa menyebut 3 titik | Menyembunyikan bahwa matriks dibangun dari 3 sampel |
| Mengisi titik berawan dengan nilai interpolasi | Menciptakan data yang tidak diukur |
| Menghapus jendela 2026-01-29 dari laporan | Kejadian itu bagian dari hasil: datanya tidak ada |

---

## 12. Ringkasan

Yang benar-benar tersisa ada tiga kelompok:

1. **Satu keputusan penulisan** (D1, D2) — tidak butuh data, hanya kejujuran soal klaim.
2. **Satu blok data lapangan** (V1) — sisanya mengalir otomatis.
3. **Satu blok kerapian** (A1, A2, P1–P4) — mekanis, bisa dikerjakan kapan saja.

Kontrol sudah selesai dan hasilnya negatif. Itu bukan pekerjaan yang tertunda; itu temuan.
