# Deteksi Anomali Genangan Air pada Lahan Sawah Datar Menggunakan Pengolahan Citra Digital Klasik Sentinel-2 dengan Pelestarian Fitur Sungai

**English Title:** *Rice Field Inundation Anomaly Detection on Flat Agricultural Plains Using Classical Sentinel-2 Digital Image Processing with River Feature Preservation*

---

## Abstrak

Genangan air yang bertahan melebihi 3–4 hari pada fase vegetatif awal berisiko merusak tanaman padi muda, sehingga petani membutuhkan informasi spasial petak prioritas yang perlu diperiksa terlebih dahulu. Penelitian ini mengevaluasi rantai pengolahan citra digital (PCD) klasik berbasis Sentinel-2 Level-2A serta membandingkannya dengan pendekatan *machine learning* ringan multi-pita (*K-Means*, *Decision Tree*, dan *Random Forest*) pada lahan sawah datar seluas 172,7 ha di Desa Citrajaya, Kabupaten Subang (rentang elevasi total 5,4 m) yang melingkupi Kali Cigadung dan Kali Anyar berair keruh. Empat kendala utama yang ditangani ialah tutupan awan monsun yang persisten pada seluruh puncak banjir (`t1 = 0%`), penolakan berlebih masker `QA60` pada citra cerah, tingginya kemiripan spektral antara air keruh dan tanah sawah basah, serta terhapusnya saluran sungai selebar 1–2 piksel oleh operasi *morphological opening* konvensional. Rantai metode yang diusulkan memadukan masker awan per piksel berbasis *Scene Classification Layer* (`SCL`), selisih *Modified Normalized Difference Water Index* multitemporal ($\Delta\text{MNDWI}$), kalibrasi ambang operasi yang dikonfirmasi metode Otsu bebas label, pembersihan morfologi *preserve-linear path opening* 17 arah sepanjang 15 piksel diikuti *closing*, serta kontrol *null-model* pada 17 jendela tenang 16-hari untuk memisahkan sinyal genangan dari variasi musiman. Hasil eksperimen menunjukkan bahwa masker `SCL` mempertahankan cakupan 99,4% pada jendela referensi `pre_event_2026_01` saat `QA60` dan `Strict` gugur menjadi 0,0%. Pada evaluasi 15 blok validasi (12 blok teramati pada `2025-02-17`), $\Delta\text{MNDWI}$ pada ambang operasi `0,05` (berdekatan dengan ambang Otsu `0,045`) mencapai *recall* 0,80, *specificity* 0,429, dan *balanced accuracy* 0,614 (`TP=4, FN=1, FP=4, TN=3`), mengungguli `NDWI absolut` (`recall` 0,00; *balanced accuracy* 0,50), `MNDWI absolut` (`recall` 0,00; *balanced accuracy* 0,389), serta $\Delta\text{NDWI}$ (`recall` 0,40; *balanced accuracy* 0,557). Pada uji morfologi geometri sintetis, operator `clean len=15` mencapai retensi kanal 1 piksel sebesar 100,0% sambil mengeleminasi 100% pematang dan blok *noise* (retensi 0,0%), berbanding terbalik dengan `circular opening r=2` yang menghapus 100% kanal (retensi 0,0%) dan memuai pada tepi masker nyata hingga 111,7% (`48,43 ha`), sementara `clean len=15` menjaga luas citra nyata pada 99,5% (`43,37 ha` menjadi `43,16 ha`). Meskipun demikian, kontrol *null-model* pada 14 jendela tenang yang layak menunjukkan bahwa luas anomali `43,37 ha` berada pada peringkat 10 dari 14 jendela tenang dan masih di bawah batas persentil ke-90 (`p90 = 64,41 ha`, median `17,86 ha`, puncak olah tanah Agustus `88,68 ha`), dengan selisih antar-urutan komposit hanya `1,31 ha` rata-rata. Temuan ini menegaskan bahwa pipeline PCD klasik yang diusulkan efektif melestarikan sungai sempit dan mendeteksi perubahan kebasahan pada tingkat petak; sementara pada uji pembanding multi-pita (*10 fitur*), *K-Means* (*unsupervised*, `44,73 ha`) mencapai *specificity* tertinggi (`0,571`), sedangkan *Random Forest* mengalami *overfitting* pada *Leave-One-Plot-Out CV* (*Balanced Accuracy* `0,200`) akibat keterbatasan 12 blok sampel teramati.

**Kata Kunci:** *Sentinel-2, MNDWI, deteksi perubahan multitemporal, path opening, pelestarian sungai, null-model, pengolahan citra digital klasik.*

---

## Abstract

Water inundation persisting beyond 3–4 days during early vegetative stages threatens young rice crops, requiring spatial prioritization of paddy plots for field inspection. This study evaluates a classical digital image processing (DIP) pipeline using Sentinel-2 Level-2A imagery—alongside a multi-band comparison with *K-Means*, *Decision Tree*, and *Random Forest*—over a 172.7 ha flat paddy plain in Citrajaya Village, Subang Regency (total elevation relief 5.4 m), traversed by the sediment-laden Kali Cigadung and Kali Anyar channels. Four technical constraints are addressed: persistent monsoon cloud cover during all peak flood dates (`t1 = 0%`), over-rejection by the `QA60` cloud mask on clear scenes, spectral confusion between turbid floodwater and saturated paddy soil, and the erasure of 1–2 pixel-wide river channels by conventional circular morphological opening. The proposed pipeline integrates per-pixel Scene Classification Layer (`SCL`) cloud masking, multitemporal Modified Normalized Difference Water Index differencing ($\Delta\text{MNDWI}$), threshold calibration corroborated by label-free Otsu thresholding, 17-orientation *preserve-linear path opening* (length 15 pixels) followed by morphological closing, and a null-model control across 17 quiet 16-day windows. Experimental results demonstrate that `SCL` retains 99.4% area-of-interest (AOI) coverage in the `pre_event_2026_01` reference window where both `QA60` and `Strict` drop to 0.0%. Across 15 validation blocks (12 observed on `2025-02-17`), $\Delta\text{MNDWI}$ at the `0.05` operating point (corroborated by Otsu at `0.045`) achieves a recall of 0.80, specificity of 0.429, and balanced accuracy of 0.614 (`TP=4, FN=1, FP=4, TN=3`), outperforming absolute `NDWI` (recall 0.00, balanced accuracy 0.50), absolute `MNDWI` (recall 0.00, balanced accuracy 0.389), and $\Delta\text{NDWI}$ (recall 0.40, balanced accuracy 0.557). In synthetic morphological benchmarks, `clean len=15` achieves 100.0% retention of a 1-pixel meandering channel while completely removing field bunds and noise blobs (0.0% retention), whereas `circular r=2` retains 0.0% of the channel and inflates real masked edges to 111.7% (`48.43 ha`); `clean len=15` preserves 99.5% of the real mask (`43.37 ha` to `43.16 ha`). However, the null-model control across 14 valid quiet windows reveals that the `43.37 ha` anomaly ranks 10th of 14 and remains below the 90th percentile (`p90 = 64.41 ha`, median `17.86 ha`, August tillage peak `88.68 ha`), with a mean compositing-order difference of only `1.31 ha`. These findings confirm that while the proposed classical DIP pipeline preserves narrow rivers and separates local wetness increases, single-index spatial extent cannot yet be separated from seasonal agricultural cycles; in the 10-feature multi-band comparison, unsupervised *K-Means* (`44.73 ha`) achieves the highest specificity (`0.571`), whereas supervised *Random Forest* overfits under Leave-One-Plot-Out CV (balanced accuracy `0.200`) due to the small sample size (`n=12` observed blocks).

**Keywords:** *Sentinel-2, MNDWI, multitemporal change detection, path opening, river preservation, null model, classical digital image processing.*

---

## 1. Pendahuluan

Genangan air berlebih di kawasan persawahan irigasi menimbulkan risiko langsung terhadap ketahanan pangan lokal apabila durasi rendaman melampaui batas toleransi fisiologis tanaman padi muda selama 3–4 hari. Di Desa Citrajaya, Kabupaten Subang, Jawa Barat, hamparan sawah seluas 172,7 ha berada pada dataran aluvial yang sangat datar dengan rentang ketinggian total hanya 5,4 m serta dilintasi oleh Kali Cigadung dan Kali Anyar di tepi timur. Ketika curah hujan puncak musim hujan memicu luapan saluran dan genangan lokal, petani serta pengelola irigasi membutuhkan peta indikasi sebaran air yang cepat dan dapat ditelusuri untuk memprioritaskan petak mana yang memerlukan pemeriksaan maupun pengurangan air terlebih dahulu.

Penginderaan jauh optik resolusi menengah seperti Sentinel-2 MultiSpectral Instrument (MSI) beresolusi spasial 10 m menawarkan pemantauan bebas biaya dengan waktu kunjung ulang sekitar 5 hari [1]. Meskipun demikian, penerapan langsung metode pemetaan air standar di wilayah persawahan monsun tropis menghadapi empat celah teknis yang saling terkait:

1. **Kegagalan penyaringan awan pada musim hujan:** Awan tebal kerap menutup lokasi tepat pada tanggal puncak banjir, sementara algoritma masker awan bawaan berbasis aturan spektral memiliki *trade-off* antara kelalaian (*omission*) awan tipis dan penolakan berlebih (*commission*) permukaan cerah [2], [3], [4]. Di lokasi studi, masker bit `QA60` membuang seluruh pengamatan pada jendela pra-kejadian yang sebenarnya cerah menurut *Scene Classification Layer* (`SCL`).
2. **Kerancuan spektral air keruh dan tanah sawah basah:** Indeks air klasik *Normalized Difference Water Index* (NDWI) berbasis kanal Hijau dan *Near-Infrared* (NIR) sensitif terhadap kandungan sedimen tersuspensi [5], sedangkan MNDWI berbasis *Short-Wave Infrared* (SWIR) [6] pun mengalami penurunan performa tajam pada lahan sawah irigasi yang heterogen. Sebagai contoh, Goffi dkk. [7] melaporkan penurunan *F-score* dari $>0{,}90$ pada genangan umum menjadi $<0{,}75$ pada petak sawah teririgasi karena air dangkal, lumpur olah tanah, dan kanopi padi bercampur dalam satu piksel.
3. **Ketidakterapan fitur hidrogeomorfologi berbasis DEM pada dataran sangat datar:** Studi pemetaan banjir dan jaringan sungai mutakhir seperti Samela dkk. [8] serta Yi dkk. [9] mengandalkan model elevasi digital (DEM) dan indeks *Height Above Nearest Drainage* (HAND) untuk memisahkan sungai dari daratan. Namun pada dataran sawah berelief total hanya 5,4 m, gradien topografi tidak mampu membedakan tubuh sungai dari petak sawah di sebelahnya.
4. **Erosi saluran sungai sempit pada tahap pembersihan spasial:** Untuk membuang bintik *noise* dan pematang sawah basah, operasi *morphological opening* berbentuk cakram (*circular opening*) lazim diterapkan setelah segmentasi. Karena Kali Cigadung dan Kali Anyar serta pematang sawah sama-sama memiliki lebar 1–2 piksel pada grid 10 m, erosi cakram yang cukup besar untuk menghapus pematang turut menghapus jaringan sungai secara keseluruhan.

Untuk menjawab keempat celah tersebut dalam kerangka Pengolahan Citra Digital (PCD) klasik yang transparan pada setiap operatornya (tanpa model *black-box* maupun ketergantungan pada data latih dalam jumlah besar), penelitian ini mengusulkan alur proses terpadu yang terdiri atas penyaringan awan per piksel `SCL`, selisih indeks air berbasis SWIR antarwaktu ($\Delta\text{MNDWI}$) dengan dukungan ambang otomatis Otsu [10], operator morfologi *preserve-linear path opening* 17 arah berbasis teori Heijmans dkk. [11], serta kontrol *null-model* pada jendela tenang sepanjang musim tanam untuk menguji spesifisitas sinyal banjir secara jujur.

Penelitian ini dirumuskan untuk menjawab tiga pertanyaan penelitian (*Research Questions*):

- **RQ1:** Bagaimana perbandingan efektivitas masker awan `SCL`, `QA60`, dan `Strict` dalam mempertahankan ketersediaan piksel bebas awan Sentinel-2 selama periode kejadian banjir dan jendela referensi di wilayah monsun tropis?
- **RQ2:** Sejauh mana $\Delta\text{MNDWI}$ multitemporal yang didukung ambang Otsu mampu memisahkan blok sawah tergenang dan blok sawah aman dibandingkan indeks absolut (`NDWI`, `MNDWI`) serta $\Delta\text{NDWI}$, dan faktor apa yang memicu kesalahan klasifikasi di lapangan?
- **RQ3:** Apakah operator morfologi *preserve-linear path opening* mampu mempertahankan kontinuitas sungai selebar 1 piksel sekaligus membersihkan *noise* pematang lebih baik dibandingkan *circular opening* dan filter komponen terhubung, serta apakah luas genangan hasil deteksi melampaui variasi musiman pada kontrol *null-model*?

Hipotesis awal yang diuji adalah bahwa kombinasi `SCL`, $\Delta\text{MNDWI}$, dan *preserve-linear path opening* akan meningkatkan retensi kanal sungai dan kemampuan pemisahan blok basah-aman secara signifikan dibandingkan metode baseline konvensional, meskipun variasi fase olah tanah pada siklus padi tetap menjadi faktor perancu utama yang harus dikuantifikasi oleh kontrol *null-model*.

Kontribusi utama dari penelitian ini meliputi: (1) dokumentasi empiris berbasis bukti mengenai kegagalan komposit puncak banjir (`t1`) dan penolakan berlebih `QA60` pada lahan sawah monsun tropis; (2) implementasi dan evaluasi terukur operator *preserve-linear path opening* 17 arah di Google Earth Engine yang mencapai retensi kanal sintetis 100% tanpa ketergantungan pada DEM; (3) protokol validasi 15 blok yang memisahkan secara ketat sumber verifikasi korektif dan pelabelan *blind* warga lokal; serta (4) protokol kontrol *null-model* 17 jendela tenang yang menyingkap batas klaim spasial akibat perancu siklus olah tanah.

---

## 2. Tinjauan Pustaka

### 2.1 Penyaringan Awan pada Citra Sentinel-2

Keandalan analisis deret waktu citra optik sangat bergantung pada akurasi deteksi awan dan bayangan awan karena kesalahan kelalaian (*omission*) maupun penolakan berlebih (*commission*) secara langsung menggeser nilai reflektan permukaan dan memutus seri pengamatan [2], [3]. Tarrio dkk. [2] membandingkan lima algoritma deteksi awan Sentinel-2 (`Sen2Cor`, `MAJA`, `LaSRC`, `Fmask`, dan `Tmask`) pada 6 *tile* (28 citra) lintas belahan bumi timur menggunakan metrik *overall accuracy* (OA) serta kesalahan *omission*/*commission*. Mereka menemukan bahwa tidak ada satu algoritma pun yang unggul mutlak untuk awan sekaligus bayangan awan, sedangkan penggabungan ansambel hanya memberi peningkatan OA rata-rata sebesar $+2{,}7\%$ dengan biaya komputasi lebih tinggi.

Pada skala evaluasi global, Skakun dkk. [3] melalui proyek *Cloud Mask Intercomparison eXercise* (CMIX) mengevaluasi 10 algoritma masker awan dari sembilan tim riset terhadap beragam dataset referensi pada Landsat-8 dan Sentinel-2. Hasil CMIX menunjukkan bahwa algoritma umumnya selaras pada awan tebal, tetapi kinerjanya sangat bervariasi pada awan tipis, tepi awan, dan tergantung protokol pelabelan referensi. Hal serupa dipertegas oleh Aybar dkk. [4] yang menyusun dataset global `CloudSEN12` (49.400 *patch* multispektral Sentinel-2 L1C/L2A dan Sentinel-1) untuk mengevaluasi delapan algoritma mutakhir. Mereka mencatat bahwa algoritma berbasis aturan fisis seperti `Sen2Cor` (penghasil band `SCL` pada produk Sentinel-2 Level-2A) dan `Fmask` cenderung mengalami *omission* pada awan tipis serta *commission* pada permukaan terang bertekstur halus, sementara model pembelajaran mesin seperti `s2cloudless` mengalami penurunan performa di wilayah hutan dan awan tropis. Oleh karena itu, perbandingan langsung antara masker bawaan Sentinel-2—yakni `SCL`, bit flag lama `QA60`, serta irisan ketat keduanya (`Strict`)—menjadi prasyarat penting sebelum menyusun komposit di daerah pertanian tropis yang lembap.

### 2.2 Indeks Spektral Air, Deteksi Perubahan Multitemporal, dan Thresholding

Ekstraksi badan air secara klasik memanfaatkan kontras absorpsi air pada panjang gelombang inframerah terhadap reflektan kanal tampak. McFeeters [5] memperkenalkan `NDWI` menggunakan kanal Hijau dan NIR untuk memisahkan air terbuka dari vegetasi dan tanah kering. Namun, air banjir dan saluran sungai di kawasan pertanian membawa muatan sedimen tinggi yang memantulkan energi NIR cukup kuat, sehingga Xu [6] mengganti kanal NIR dengan kanal SWIR1 pada `MNDWI` untuk menekan sinyal tanah terbuka serta memisahkan air keruh secara lebih tegas.

Untuk menentukan batas pemisahan (*threshold*) tanpa ketergantungan penuh pada label, metode Otsu [10] memilih ambang yang memaksimalkan varians antar-kelas dari histogram citra. Kordelas dkk. [12] mengembangkan metode ambang otomatis tak terawasi berbasis pita SWIR dan `MNDVI` pada citra Sentinel-2 untuk memetakan area tergenang di Taman Nasional Doñana (termasuk petak sawah, rawa, dan kolam sementara), lalu membandingkannya dengan *baseline* terawasi *Random Forest*. Mereka memperoleh OA sebesar $97{,}71\%$ ($\kappa = 0{,}8827$) untuk metode tak terawasi dan $98{,}95\%$ ($\kappa = 0{,}9477$) untuk *Random Forest*. Sementara itu, Li dkk. [13] mengombinasikan `MNDWI` dan *Independent Component Analysis* (ICA) pada citra Sentinel-2 pra- dan pascabanjir di dataran banjir Río Colorado (Bolivia), mencapai OA $96\%$ ($\kappa = 0{,}90$) untuk pemisahan air–daratan serta OA $83\%$ ($\kappa = 0{,}65$) untuk pemisahan tanah basah–tanah kering.

Walaupun demikian, studi multitemporal menunjukkan bahwa ambang indeks air absolut pada lahan basah dan sawah sering kali bergeser ke nilai negatif dan sensitif terhadap fase hidrologi maupun vegetasi. Pena-Regueiro dkk. [14] merekonstruksi genangan jangka panjang (2000–2021) di lahan basah Tablas de Daimiel menggunakan Landsat dan Sentinel-2 ($R^2 = 0{,}87$ antar-sensor) dan menemukan bahwa akurasi terbaik justru dicapai pada ambang negatif (`NDWI` $-0{,}20$ pada Sentinel-2 serta `MNDWI` $-0{,}15$ hingga $-0{,}25$ pada Landsat). Senada dengan itu, Goffi dkk. [7] mengusulkan integrasi lunak berbasis *Ordered Weighted Averaging* (OWA) atas berbagai indeks spektral dan komponen warna HSV pada Sentinel-2; meski mencapai *F-score* $>0{,}90$ pada kondisi air terbuka dan banjir besar, performa turun hingga $<0{,}75$ pada kondisi heterogen seperti petak sawah irigasi. Keterbatasan inilah yang melandasi pemilihan selisih multitemporal ($\Delta\text{MNDWI}$) pada penelitian ini untuk mengukur anomali kebasahan relatif terhadap periode referensi, sambil menguji ulang seluruh baseline spektral (`NDWI absolut`, `MNDWI absolut`, $\Delta\text{NDWI}$, dan $\Delta\text{MNDWI}$ dengan pembanding Otsu) pada metrik validasi yang seragam (*Recall*, *Specificity*, dan *Balanced Accuracy*).

### 2.3 Morfologi Spasial dan Pelestarian Jaringan Sungai

Masker air biner hasil *thresholding* umumnya menyisakan *noise* terisolasi dan struktur garis pendek berupa pematang sawah basah. Operasi *morphological opening* standar menggunakan *structuring element* berbentuk cakram efektif menghapus bintik dan pematang, tetapi sekaligus menghancurkan saluran sungai sempit selebar 1–2 piksel. Untuk mengatasinya, Heijmans, Buckley, dan Talbot [11] merumuskan *path openings and closings* yang mempertahankan struktur kurvilinear panjang berdasarkan lintasan berorientasi, alih-alih luas lingkaran lokal.

Di sisi penginderaan jauh sungai dan banjir, beberapa studi terkini menggabungkan indeks spektral dengan informasi hidrogeomorfologi dari DEM. Samela dkk. [8] mengintegrasikan indeks spektral (`MNDWI`, `NDWI`, dan `NDTI`) dari Sentinel-2 dengan fitur DEM untuk mendeteksi banjir di Sungai Piave (Italia), mencapai akurasi rata-rata $0{,}90$ dengan pengurangan *false positive* yang signifikan dibanding *thresholding* indeks tunggal. Selanjutnya, Yi dkk. [9] memadukan `MNDWI` Sentinel-2 dengan indeks topografi `HAND` dari Copernicus DEM dan peningkatan fitur linier untuk memetakan jaringan sungai kontinu pada 16 lokasi global, memperoleh $\kappa = 0{,}840 \pm 0{,}114$, *F1-score* $= 0{,}868 \pm 0{,}111$, dan OA $= 0{,}961 \pm 0{,}022$ yang mengungguli empat produk tutupan lahan global 10 m (`FROM-GLC10`, `ESA WorldCover`, `Esri Land Cover`, dan `Dynamic World`).

Meski efektif di wilayah berlembah dan berelief nyata, ketergantungan pada DEM/HAND tersebut menjadi celah di dataran persawahan sangat datar seperti Desa Citrajaya (rentang elevasi total 5,4 m). Oleh sebab itu, penelitian ini mengadaptasi pendekatan *path opening* murni berbasis citra dari Heijmans dkk. [11] melalui pendekatan gabungan orientasi garis 17 arah dengan penebalan sementara 1 piksel (`preserve_linear`), lalu membandingkannya secara kuantitatif terhadap baseline *circular opening* ($r=1, 2$), filter ukuran komponen terhubung (`connectedPixelCount`), serta *path opening* tanpa penebalan pada metrik retensi kelas geometri sintetis dan perubahan luas citra nyata.

Tabel 1 merangkum posisi penelitian terdahulu beserta metode *baseline* yang diturunkan untuk dievaluasi pada Bab 4.

| Klaster Studi                  | Referensi Kunci                                                                                             | Metode / Temuan Utama                                                             | Metrik Dilaporkan                          | Keterbatasan di Konteks Studi                                                             | Baseline Diturunkan di Penelitian Ini                                                                                |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- | ------------------------------------------ | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Penyaringan Awan               | Tarrio dkk. [2], Skakun dkk. [3], Aybar dkk. [4]                                                            | Evaluasi `Sen2Cor/SCL`, `Fmask`, `MAJA`, `s2cloudless`, ansambel          | OA, *omission*, *commission*           | Awan monsun tebal & *commission* pada masker berbasis aturan di tropis                  | `QA60` vs `SCL` vs `Strict` (cakupan AOI %)                                                                    |
| Indeks & Thresholding          | McFeeters [5], Xu [6], Otsu [10], Kordelas dkk. [12], Li dkk. [13], Goffi dkk. [7], Pena-Regueiro dkk. [14] | `NDWI`, `MNDWI`, Otsu, `ICA`, integrasi `OWA`, ambang negatif lahan basah | OA, $\kappa$, *F-score*, $R^2$       | Air keruh dan sawah teririgasi menurunkan akurasi ($F < 0{,}75$ [7])                    | `NDWI abs`, `MNDWI abs`, $\Delta\text{NDWI}$, $\Delta\text{MNDWI}$ + Otsu (*Recall*, *Spec*, *BalAcc*) |
| Pelestarian Sungai & Morfologi | Heijmans dkk. [11], Samela dkk. [8], Yi dkk. [9]                                                            | *Path opening*, integrasi `DEM/HAND` + peningkatan linier                     | Akurasi, $\kappa$, *F1-score*, retensi | DEM tidak *transferable* pada relief datar 5,4 m; *circular opening* menghapus sungai | `Circular r=1/2`, `Small Objects`, `Path len=15` polos vs `Clean/Preserve-Linear len=15`                     |

---

## 3. Metodologi

### 3.1 Wilayah Studi dan Akuisisi Data

Lokasi penelitian berada di kawasan pesawahan Desa Citrajaya, Kabupaten Subang, Jawa Barat. Batas kajian (*Area of Interest*, AOI) didefinisikan oleh poligon survei lapangan tertutup sebanyak 28 verteks (`config.AOI_RING`) dengan luas geodesik **172,7 ha** (sekitar 1,9 km utara–selatan dan 1,7 km timur–barat). Lanskap di dalam AOI tersusun atas mosaik petak sawah irigasi, permukiman kecil di tepi barat, serta aliran Kali Cigadung dan Kali Anyar di tepi timur, dengan relief datar total hanya 5,4 m. Peta wilayah studi beserta sebaran 15 blok validasi disajikan pada **Gambar 1**.

![Wilayah studi Desa Citrajaya dan sebaran 15 blok validasi](figures/fig1_study_area_and_points.png)
*Gambar 1. Wilayah studi poligon survei Desa Citrajaya (172,7 ha) dan sebaran 15 blok validasi dari tiga sumber pengamatan.*

Citra satelit yang digunakan adalah koleksi permukaan reflektan Sentinel-2 Level-2A yang telah diseragamkan (`COPERNICUS/S2_SR_HARMONIZED`) melalui Google Earth Engine (GEE). Kanal spektral yang dimanfaatkan meliputi pita tampak Merah (`B4`, 10 m), Hijau (`B3`, 10 m), Biru (`B2`, 10 m), inframerah dekat NIR (`B8`, 10 m), inframerah gelombang pendek SWIR1 (`B11`, resolusi asli 20 m yang di-*resample* GEE ke grid 10 m saat operasi antar-pita), serta pita klasifikasi awan *Scene Classification Layer* (`SCL`) dan `QA60`. Karena hampir seluruh rekaman di lokasi ini memiliki atribut tutupan awan per *scene* sebesar 70–100%, penyaringan awal `CLOUDY_PIXEL_PERCENTAGE` ditetapkan pada batas 100% agar tidak membuang *scene* yang sebagian piksel AOI-nya masih cerah; penyaringan awan sepenuhnya dijalankan per piksel.

Tiga kejadian banjir yang dilaporkan warga lokal dianalisis beserta jendela *baseline* pra-kejadian masing-masing sebagai berikut:

- **Kejadian `2025-02-17`:** puncak `t1` (`2025-02-15..2025-02-19`), resesi `t2` (`2025-02-22..2025-03-04`), referensi `pre_event_2025_02` (`2024-11-01..2024-12-31`).
- **Kejadian `2026-01-24`:** puncak `t1` (`2026-01-22..2026-01-26`), resesi `t2` (`2026-01-29..2026-02-08`), referensi `pre_event_2026_01` (`2025-12-15..2026-01-15`).
- **Kejadian `2026-01-29`:** puncak `t1` (`2026-01-27..2026-01-31`), resesi `t2` (`2026-02-03..2026-02-13`), referensi `pre_event_2026_01`.
  Sebagai pembanding tambahan dampak musim tanam, disiapkan pula referensi musim kemarau `dry_season_2024` (`2024-06-01..2024-08-31`). Suatu kejadian dinilai hanya apabila minimal salah satu jendela pengamatannya memiliki cakupan piksel valid $\ge 50\%$ dari luas AOI.

### 3.2 Arsitektur Alur Proses dan Lingkungan Komputasi

Seluruh alur kerja penelitian disusun secara modular agar setiap tahapan dapat diaudit, dijalankan ulang melalui satu perintah reproduksi (`src/reproduce.py`), serta dieksplorasi secara interaktif melalui aplikasi web Streamlit (`src/app.py`). Alur pemrosesan ditunjukkan pada diagram berikut:

![Diagram alur proses penelitian](figures/fig0_alur_proses.png)
*Diagram alur pemrosesan citra digital Sentinel-2 dan pembandingan metode ML pada penelitian ini.*

Seluruh pemrosesan citra dieksekusi di server Google Earth Engine (`earthengine-api >= 1.7`) menggunakan Python 3.12 pada environment Conda `ee` dengan pustaka pendukung `geemap`, `streamlit`, `streamlit-folium`, `folium`, `pandas`, `numpy`, `scipy`, dan `matplotlib`. Seluruh parameter kanonik, tabel eksperimen, lima figur publikasi 300 DPI, serta arsip *run* final (`outputs/runs/20261211-015908_2025-02-17-t2`) dibangkitkan secara deterministik oleh skrip `src/reproduce.py` (snapshot beku figur, tabel CSV, dan arsip *run* dibundel langsung di folder `figures/`, `tables/`, dan `run/`).

### 3.3 Formulasi Matematis Operator PCD Klasik

#### a. Masker Awan dan Komposit Median

Pada strategi `SCL`, suatu piksel dinyatakan valid ($V_{\text{SCL}} = 1$) apabila kelas `SCL` tidak termasuk bayangan awan (kelas 3), awan probabilitas sedang (8), awan probabilitas tinggi (9), *cirrus* tipis (10), maupun salju/es (11):

$$
V_{\text{SCL}}(p) = \mathbb{I}\left[\text{SCL}(p) \notin \{3, 8, 9, 10, 11\}\right]
$$

Sebagai pembanding, `QA60` menolak bit awan opak (bit 10) dan *cirrus* (bit 11), sedangkan `Strict` mensyaratkan irisan keduanya ($V_{\text{Strict}} = V_{\text{SCL}} \land V_{\text{QA60}}$). Piksel valid dalam satu jendela waktu digabungkan memakai **median** agar satu *scene* yang masih menyisakan kabut tidak menarik nilai reflektan. Komposit utama menggunakan urutan *index-of-median* (median reflektan tiap pita terlebih dahulu sebelum dihitung indeksnya), lalu diuji sensitivitasnya terhadap urutan *median-of-index*.

#### b. Indeks Spektral dan Perubahan Multitemporal

Nilai `NDWI` [5] dan `MNDWI` [6] per piksel dihitung dari reflektan pita Hijau ($B_3$), NIR ($B_8$), dan SWIR1 ($B_{11}$):

$$
\text{NDWI} = \frac{B_3 - B_8}{B_3 + B_8}, \qquad \text{MNDWI} = \frac{B_3 - B_{11}}{B_3 + B_{11}}
$$

Karena bentuk selisih ternormalisasi saling meniadakan faktor skala 10.000 pada Sentinel-2 Level-2A, tidak diperlukan pembagian skala sebelum perhitungan indeks. Perubahan kebasahan antarwaktu ($\Delta\text{MNDWI}$) didefinisikan sebagai selisih antara jendela kejadian ($t_{\text{ev}}$) dan jendela referensi ($t_{\text{ref}}$) pada irisan piksel yang sama-sama bebas awan:

$$
\Delta\text{MNDWI}(p) = \text{MNDWI}_{t_{\text{ev}}}(p) - \text{MNDWI}_{t_{\text{ref}}}(p)
$$

Nilai positif menunjukkan peningkatan kebasahan relatif terhadap kondisi normal jendela referensi.

#### c. Kalibrasi Ambang dan Metode Otsu

Untuk memperoleh masker air biner awal $M_0(p) = \mathbb{I}[\Delta\text{MNDWI}(p) > \tau]$, dilakukan sapuan 121 nilai ambang $\tau \in [-0{,}60, +0{,}60]$ dengan langkah $0{,}01$ terhadap titik validasi lapangan. Bila terdapat rentang *plateau* dengan nilai *balanced accuracy* maksimum yang identik, dipilih ujung paling konservatif (luas air terkecil yang tetap mempertahankan pemisahan kelas). Sebagai pembanding independen bebas label, algoritma Otsu [10] diterapkan pada histogram 400 *bin* pada rentang $[-2{,}0, +2{,}0]$ (dan 200 *bin* pada $[-1{,}0, +1{,}0]$ untuk indeks absolut) dengan memaksimalkan varians antar-kelas:

$$
\sigma_B^2(\tau) = \omega_0(\tau)\,\omega_1(\tau)\left[\mu_0(\tau) - \mu_1(\tau)\right]^2
$$

dengan $\omega_0, \omega_1$ adalah probabilitas kumulatif kelas kering dan basah serta $\mu_0, \mu_1$ adalah rata-rata masing-masing kelas.

#### d. Morfologi Pelestarian Sungai (*Preserve-Linear Path Opening*)

Agar pematang sawah pendek dan bintik *noise* terhapus tanpa memutus saluran sungai berkelok selebar 1–2 piksel, digunakan aproksimasi *path opening* [11] berbasis gabungan *morphological opening* garis lurus pada 17 orientasi sudut $\Theta = \{0^\circ, 11^\circ, 22^\circ, \dots, 176^\circ\}$. Untuk setiap sudut $\theta \in \Theta$ dan panjang $L = 15$ piksel ($150\text{ m}$ pada grid $10\text{ m}$), *line kernel* selebar 1 piksel $K_{L,\theta}$ didefinisikan sebagai himpunan piksel $(u, v)$ berjarak tegak lurus $\le 0{,}5$ piksel terhadap garis bersudut $\theta$ yang melewati pusat kernel:

$$
K_{L,\theta}(u, v) = \mathbb{I}\left[\left|u \sin\theta - v \cos\theta\right| \le 0{,}5\right], \quad u, v \in \left\{-\frac{L-1}{2}, \dots, \frac{L-1}{2}\right\}
$$

Karena garis lurus kaku tidak dapat mengikuti kelokan sungai selebar 1 piksel secara langsung, masker biner $M_0$ terlebih dahulu didilasikan dengan elemen cakram berjari-jari 1 piksel ($D_1$) agar saluran menjadi selebar 3 piksel sehingga elemen garis dapat melintasi kelokan, dikenai gabungan *opening* garis di seluruh 17 arah, dierosikan kembali dengan $D_1$, dirapikan dengan *closing* cakram radius 1 piksel ($C_1$), dan akhirnya dipulihkan jejak *mask* awan aslinya agar lubang awan tidak ikut terisi oleh operasi fokal:

$$
\text{preserve}(M_0) = \left(\bigcup_{\theta \in \Theta} (M_0 \oplus D_1) \circ K_{L,\theta}\right) \ominus D_1
$$

$$
M_{\text{clean}} = \Big(\big(\text{preserve}(M_0) \oplus D_1\big) \ominus D_1\Big) \odot \text{mask}(M_0)
$$

di mana $\oplus$, $\ominus$, dan $\circ$ berturut-turut menyatakan dilasi, erosi, dan *opening*, sedangkan $\odot \text{mask}(M_0)$ adalah pemulihan batas piksel valid bebas awan. Luas total dihitung secara geodesik menggunakan penjumlahan `ee.Image.pixelArea()` di dalam poligon AOI.

### 3.4 Protokol Validasi 15 Blok Lapangan

Untuk menghindari bias akibat hanya bertumpu pada empat titik awal (yang hanya memiliki satu kontrol negatif di luar AOI), basis data validasi diperluas menjadi **15 blok sawah** dalam berkas tunggal terstruktur (`src/validation_points.json`) yang disinkronkan antara antarmuka CLI dan menu **Kelola titik (blind)** pada aplikasi Streamlit (`src/app.py`). Menu *blind* dirancang dengan menyembunyikan seluruh layer nilai MNDWI, $\Delta\text{MNDWI}$, dan masker air saat pelabelan berlangsung guna mencegah *label leakage*.

Setiap titik mewakili satu plot lingkaran berjari-jari $30\text{ m}$ (`VALIDATION_BUFFER_M = 30`, luas $\approx 0{,}28\text{ ha}$ atau $\approx 28$ piksel Sentinel-2 ukuran 10 m) dengan jarak minimal antar-pusat titik $\ge 60\text{ m}$ (`MIN_POINT_SPACING_M = 60`) agar tidak ada piksel yang terhitung ganda. Nilai pada titik dihitung sebagai rata-rata piksel bebas awan di dalam lingkaran tersebut.

Ke-15 blok validasi dikelompokkan secara transparan berdasarkan asal pengamatannya:

1. **Empat titik survei awal (2025):** tiga titik tergenang di dalam AOI (`Sawah Kontrak 1`, `Sawah PU & Keprak`, `Sawah Kontrak 2`) serta satu kontrol negatif (`Sawah Impres`) yang terletak 1.051 m di luar batas barat daya AOI.
2. **Delapan blok aman hasil verifikasi peta (wawancara warga lokal 6 November 2026 — `N1` hingga `N8`):** diekstrak dari tanda silang hijau pada peta aplikasi awal yang dinyatakan warga **tidak terkena banjir** saat kejadian Februari 2025. Karena pengamatan ini bersifat verifikasi korektif atas peta awal `2025-02-17`, seluruh blok `N1..N8` diberi *override* `None` (tidak dinilai) untuk event Januari 2026 dan dilaporkan terbuka sebagai verifikasi non-*blind*.
3. **Tiga blok tergenang *blind* (wawancara warga lokal 10 Desember 2026 — `P1` hingga `P3`):** diekstrak dari coretan merah *blind* di atas citra satelit Google Maps (tanpa layer indeks) yang dinyatakan warga hampir selalu pasti tergenang setiap musim hujan (`Lekukan Kali Tengah P1`, `Koridor Jalan Selatan P2`, dan `Bantaran Kali Tenggara P3`). Zona hijau/cyan pada catatan wawancara yang dinyatakan *tidak yakin* oleh warga serta satu coretan ujung selatan (`R5`, $\sim 75\text{ m}$ di luar poligon AOI) sengaja dikeluarkan dari perhitungan matriks.

Kinerja klasifikasi pada ambang $\tau$ dievaluasi menggunakan *Recall*, *Specificity*, dan *Balanced Accuracy*:

$$
\text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}, \qquad \text{Specificity} = \frac{\text{TN}}{\text{TN} + \text{FP}}, \qquad \text{Balanced Accuracy} = \frac{\text{Recall} + \text{Specificity}}{2}
$$

### 3.5 Kontrol Null-Model dan Uji Sensitivitas

Untuk menguji apakah luas wilayah yang terdeteksi pada jendela banjir benar-benar spesifik terhadap kejadian banjir atau muncul pula akibat perubahan siklus tanam padi, dijalankan kontrol *null-model* menggunakan rantai yang identik persis (masker `SCL`, jendela referensi `pre_event_2025_02`, ambang $\Delta\text{MNDWI} > 0{,}05$) pada **17 jendela tenang berurutan berdurasi 16 hari** sepanjang `2025-03-01` hingga `2025-11-30` saat tidak ada laporan banjir. Agar angka luas tidak terdistorsi oleh jendela setengah berawan, hanya jendela yang memiliki cakupan irisan $\ge 90\%$ dari cakupan referensi yang dimasukkan ke dalam perhitungan sebaran lantai (*median*, *p90* peringkat terdekat, dan *maksimum*). Suatu deteksi luas banjir dinyatakan melampaui variasi musiman hanya apabila berada di atas nilai batas *p90 null-model*. Selain itu, seluruh 17 jendela tenang dan jendela banjir dijalankan ulang menggunakan urutan *median-of-index*, serta diuji sensitivitas luas dan performansinya pada rentang ambang $0{,}03\text{--}0{,}10$.

---

## 4. Hasil dan Pembahasan

### 4.1 Ketersediaan Data dan Perbandingan Masker Awan

Hasil pemindaian cakupan awan pada seluruh jendela kejadian, jendela referensi, dan deret bulanan 2024–2026 dirangkum pada **Tabel 2** dan divisualisasikan pada **Gambar 2**.

**Tabel 2.** Perbandingan cakupan piksel AOI bebas awan (%) antara masker `SCL`, `QA60`, dan `Strict` pada seluruh jendela kejadian dan referensi.

| Jendela               | Rentang Tanggal          | Jumlah *Scene* |    `SCL` (%) |  `QA60` (%) | `Strict` (%) | Status Evaluasi                            |
| --------------------- | ------------------------ | ---------------: | -------------: | ------------: | -------------: | ------------------------------------------ |
| `2025-02-17 t1`     | 2025-02-15 .. 2025-02-19 |                2 |            0,0 |           0,0 |            0,0 | Dikeluarkan (puncak tertutup awan)         |
| `2025-02-17 t2`     | 2025-02-22 .. 2025-03-04 |                8 | **99,4** |          99,4 |           99,4 | **Dinilai penuh** ($\ge 50\%$)     |
| `2026-01-24 t1`     | 2026-01-22 .. 2026-01-26 |                4 |            0,0 |           0,0 |            0,0 | Dikeluarkan (puncak tertutup awan)         |
| `2026-01-24 t2`     | 2026-01-29 .. 2026-02-08 |                6 | **54,1** |          87,0 |           48,2 | **Dinilai sebagian** (45,9% berawan) |
| `2026-01-29 t1`     | 2026-01-27 .. 2026-01-31 |                4 |            0,0 |           0,0 |            0,0 | Dikeluarkan (0% cakupan)                   |
| `2026-01-29 t2`     | 2026-02-03 .. 2026-02-13 |                6 |            0,0 |           0,0 |            0,0 | Dikeluarkan (0% cakupan)                   |
| `dry_season_2024`   | 2024-06-01 .. 2024-08-31 |               72 |           99,4 |          99,4 |           99,4 | Pembanding kemarau                         |
| `pre_event_2025_02` | 2024-11-01 .. 2024-12-31 |               52 | **54,2** |          57,8 |           11,7 | Referensi event 2025-02-17                 |
| `pre_event_2026_01` | 2025-12-15 .. 2026-01-15 |               28 | **99,4** | **0,0** |  **0,0** | Referensi event 2026-01-24                 |

![Cakupan bulanan Sentinel-2 dan perbandingan masker awan](figures/fig2_monthly_coverage.png)
*Gambar 2. (a) Cakupan bulanan AOI bebas awan sepanjang Januari 2024–Oktober 2026 yang menunjukkan kekosongan rutin pada Januari, dan (b) perbandingan cakupan `SCL`, `QA60`, serta `Strict` pada empat jendela kunci.*

Dua temuan krusial muncul dari **Tabel 2** dan **Gambar 2** untuk menjawab **RQ1**. Pertama, **seluruh jendela puncak banjir (`t1`) memiliki cakupan 0,0%**, dan cakupan bulanan Januari 2025 maupun Januari 2026 juga tercatat 0,0%. Hal ini memaksa desain perbandingan bergeser dari *"puncak banjir vs sebelum banjir"* menjadi *"kondisi resesi pascahujan (`t2`) vs periode normal pra-kejadian"*. Kejadian `2026-01-29` dikeluarkan sepenuhnya karena baik `t1` maupun `t2` bernilai 0,0%. Kedua, perbandingan masker awan membuktikan kegagalan `QA60` pada kondisi tropis lembap: pada jendela referensi `pre_event_2026_01` yang terdiri atas 28 *scene*, masker **`SCL` mempertahankan 99,4% wilayah AOI**, sedangkan **`QA60` dan `Strict` membuang 100% piksel hingga menjadi 0,0%**. Pada `pre_event_2025_02`, `Strict` pun menggerus cakupan irisan hingga hanya tersisa 11,7% karena perbedaan definisi *cirrus* tipis antara `QA60` dan `SCL`. Temuan ini sejalan dengan evaluasi CMIX [3] dan CloudSEN12 [4] mengenai sensitivitas tinggi bit *cirrus* berbasis aturan pada atmosfer lembap, sehingga pemilihan `SCL` sebagai masker default memiliki pembenaran empiris yang kuat.

### 4.2 Perbandingan Indeks Spektral, Kalibrasi Ambang, dan Analisis Kesalahan per Blok

Kinerja komparatif seluruh baseline indeks spektral (`NDWI absolut`, `MNDWI absolut`, $\Delta\text{NDWI}$, dan $\Delta\text{MNDWI}$) pada titik operasi masing-masing serta pembanding bebas label Otsu disajikan pada **Tabel 3**, sementara rincian nilai setiap dari 15 blok validasi ditunjukkan pada **Tabel 4** dan **Gambar 3**.

**Tabel 3.** Perbandingan performa baseline indeks spektral dan kalibrasi ambang pada 15 blok validasi (`2025-02-17` dan `2026-01-24`).

| Metode                           | Event          | Pengaturan Ambang                      |   Teramati (%) | $n$ Terukur |          TP |          FN |          FP |          TN |      *Recall* | *Specificity* | *Balanced Acc.* | Luas Air (ha / % AOI)   | Otsu (ha)               |
| -------------------------------- | -------------- | -------------------------------------- | -------------: | ------------: | ----------: | ----------: | ----------: | ----------: | --------------: | --------------: | ----------------: | ----------------------- | ----------------------- |
| `NDWI absolut`                 | `2025-02-17` | Titik operasi ($0{,}00$)             |          100,0 |            15 |           0 |           6 |           0 |           9 |           0,000 |           1,000 |             0,500 | 1,29 (0,7%)             | $-0{,}415$ (88,33)    |
| `NDWI absolut`                 | `2025-02-17` | Terbaik plateau ($-0{,}45$)          |          100,0 |            15 |           4 |           2 |           2 |           7 |           0,667 |           0,778 |             0,722 | 101,89 (59,2%)          | $-0{,}415$ (88,33)    |
| `MNDWI absolut`                | `2025-02-17` | Titik operasi ($0{,}00$)             |          100,0 |            15 |           0 |           6 |           2 |           7 |           0,000 |           0,778 |             0,389 | 49,19 (28,6%)           | $-0{,}115$ (80,04)    |
| `MNDWI absolut`                | `2025-02-17` | Terbaik plateau ($-0{,}20$)          |          100,0 |            15 |           4 |           2 |           3 |           6 |           0,667 |           0,667 |             0,667 | 103,87 (60,4%)          | $-0{,}115$ (80,04)    |
| $\Delta\text{NDWI}$            | `2025-02-17` | Titik operasi ($0{,}05$)             |           54,6 |            12 |           2 |           3 |           2 |           5 |           0,400 |           0,714 |             0,557 | 19,35 (11,3%)           | $-0{,}125$ (39,77)    |
| $\Delta\text{NDWI}$            | `2025-02-17` | Terbaik plateau ($0{,}06$)           |           54,6 |            12 |           2 |           3 |           1 |           6 |           0,400 |           0,857 |             0,629 | 18,27 (10,6%)           | $-0{,}125$ (39,77)    |
| **$\Delta\text{MNDWI}$** | `2025-02-17` | **Titik operasi ($0{,}05$)**   | **54,6** |  **12** | **4** | **1** | **4** | **3** | **0,800** | **0,429** |   **0,614** | **43,37 (25,2%)** | **0,045 (43,37)** |
| **$\Delta\text{MNDWI}$** | `2025-02-17` | Terbaik plateau ($-0{,}32..-0{,}07$) |           54,6 |            12 |           5 |           0 |           5 |           2 |           1,000 |           0,286 |             0,643 | 62,85 (36,5%)           | 0,045 (43,37)           |
| **$\Delta\text{MNDWI}$** | `2025-02-17` | Otsu bebas label ($0{,}045$)         |           54,6 |            12 |           4 |           1 |           4 |           3 |           0,800 |           0,429 |             0,614 | 43,37 (25,2%)           | 0,045 (43,37)           |
| $\Delta\text{MNDWI}$           | `2026-01-24` | Titik operasi ($0{,}05$)             |           54,3 |             4 |           3 |           1 |           0 |           0 |           0,750 |              — |                — | 69,08 (40,2%)           | 0,255 (47,66)           |

**Tabel 4.** Rincian nilai indeks spektral pada seluruh 15 blok validasi beserta sel klasifikasi $\Delta\text{MNDWI} > 0{,}05$ (`2025-02-17`).

| Blok Validasi                   | Sumber                       | Label         | `NDWI` Abs. | `MNDWI` Abs. | $\Delta\text{NDWI}$ | $\Delta\text{MNDWI}$ (2025) | Sel ($\tau=0{,}05$) | $\Delta\text{MNDWI}$ (2026) |
| ------------------------------- | ---------------------------- | ------------- | ------------: | -------------: | --------------------: | ----------------------------: | :-------------------: | ----------------------------: |
| `Sawah Kontrak 1`             | Survei awal 2025             | `inundated` |  $-0{,}563$ |   $-0{,}367$ |          $-0{,}052$ |                   $0{,}058$ |     **TP**     |                            — |
| `Sawah PU & Keprak`           | Survei awal 2025             | `inundated` |  $-0{,}415$ |   $-0{,}197$ |                    — |                            — |          —          |                            — |
| `Sawah Kontrak 2`             | Survei awal 2025             | `inundated` |  $-0{,}330$ |   $-0{,}148$ |           $0{,}114$ |                   $0{,}237$ |     **TP**     |                   $0{,}648$ |
| `Lekukan Kali Tengah (P1)`    | Wawancara 10 Des (*blind*) | `inundated` |  $-0{,}443$ |   $-0{,}170$ |          $-0{,}195$ |                   $0{,}082$ |     **TP**     |                   $0{,}601$ |
| `Koridor Jalan Selatan (P2)`  | Wawancara 10 Des (*blind*) | `inundated` |  $-0{,}324$ |   $-0{,}029$ |           $0{,}066$ |                   $0{,}366$ |     **TP**     |                   $0{,}108$ |
| `Bantaran Kali Tenggara (P3)` | Wawancara 10 Des (*blind*) | `inundated` |  $-0{,}534$ |   $-0{,}288$ |          $-0{,}330$ |                  $-0{,}061$ |     **FN**     |                   $0{,}011$ |
| `Sawah Impres` *(luar AOI)* | Survei awal 2025             | `safe`      |  $-0{,}772$ |   $-0{,}553$ |          $-0{,}313$ |                  $-0{,}329$ |     **TN**     |                            — |
| `Blok Utara Tengah (N1)`      | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}215$ |    $0{,}099$ |           $0{,}052$ |                   $0{,}103$ |     **FP**     |                            — |
| `Blok Barat Laut (N2)`        | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}573$ |   $-0{,}319$ |                    — |                            — |          —          |                            — |
| `Blok Tengah Utara (N3)`      | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}223$ |    $0{,}216$ |           $0{,}188$ |                   $0{,}384$ |     **FP**     |                   $0{,}348$ |
| `Blok Barat Tengah (N4)`      | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}468$ |   $-0{,}234$ |          $-0{,}470$ |                  $-0{,}371$ |     **TN**     |                            — |
| `Blok Tengah Timur (N5)`      | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}482$ |   $-0{,}217$ |                    — |                            — |          —          |                   $0{,}736$ |
| `Blok Tengah Tenggara (N6)`   | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}459$ |   $-0{,}200$ |           $0{,}020$ |                   $0{,}188$ |     **FP**     |                   $0{,}522$ |
| `Blok Barat Daya 1 (N7)`      | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}560$ |   $-0{,}327$ |          $-0{,}172$ |                   $0{,}099$ |     **FP**     |                  $-0{,}245$ |
| `Blok Barat Daya 2 (N8)`      | Wawancara 6 Nov (peta)       | `safe`      |  $-0{,}610$ |   $-0{,}402$ |          $-0{,}298$ |                  $-0{,}041$ |     **TN**     |                  $-0{,}038$ |

![Sapuan ambang dan sebaran Delta MNDWI per blok validasi](figures/fig3_threshold_sweep_and_otsu.png)
*Gambar 3. (a) Kurva sapuan ambang $\Delta\text{MNDWI}$ pada 12 blok teramati (`2025-02-17`) beserta titik operasi `0,05` dan Otsu `0,045`, serta (b) nilai $\Delta\text{MNDWI}$ per blok validasi.*

Menjawab **RQ2**, **Tabel 3** dan **Tabel 4** memperlihatkan tiga pola empiris penting:

1. **Kegagalan indeks absolut pada ambang baku (`0,00`):** Sepuluh hari setelah hujan (`2025-02-22..2025-03-04`), seluruh enam blok tergenang memiliki nilai `NDWI absolut` antara $-0{,}563$ hingga $-0{,}324$ dan `MNDWI absolut` antara $-0{,}367$ hingga $-0{,}029$. Akibatnya, baik `NDWI > 0,00` maupun `MNDWI > 0,00` menghasilkan **`Recall = 0,000`** (`TP = 0`). Menggeser ambang absolut ke rentang negatif terbaik ($-0{,}45$ pada `NDWI` dan $-0{,}20$ pada `MNDWI`, sebagaimana pola ambang negatif lahan basah yang ditemukan Pena-Regueiro dkk. [14]) justru menandai **59,2%–60,4% seluruh AOI** ($101{,}89\text{--}103{,}87\text{ ha}$) sebagai air, yang tidak realistis untuk peta prioritas lapangan.
2. **Keunggulan relatif $\Delta\text{MNDWI}$ dan konvergensi Otsu:** Penggunaan selisih multitemporal $\Delta\text{MNDWI}$ pada ambang operasi `0,05` meningkatkan *Recall* menjadi **`0,800`** (`4/5` blok tergenang teramati terdeteksi, termasuk dua blok *blind* baru `P1 = +0,082` dan `P2 = +0,366`) dengan luas anomali lebih terkendali (`43,37 ha` atau 25,2% AOI), mengungguli $\Delta\text{NDWI}$ pada ambang yang sama (`Recall = 0,400`; `Balanced Acc. = 0,557`). Menariknya, metode Otsu bebas label pada histogram $\Delta\text{MNDWI}$ menghasilkan ambang **`0,045`** yang hampir berimpit dengan titik operasi `0,05` dan menghasilkan matriks serta luas yang persis sama (`43,37 ha`). Namun, sebagaimana terlihat pada jendela `2026-01-24` (Otsu melompat ke `0,255`) dan sifat histogram unimodal berekor positif, Otsu hanya sah dipakai sebagai pembanding independen dan tidak layak dijadikan penentu ambang tunggal lintas jendela.
3. **Bedah kesalahan (*trade-off* spektral) pada 12 blok teramati:** Penambahan blok aman warga (`N1..N8`) menyingkap penurunan *Balanced Accuracy* dari angka semu `1,00` (ketika baru diuji pada 3 titik awal) menjadi angka yang lebih realistis **`0,614` (`Specificity = 0,429`)**. Empat blok aman menghasilkan *False Positive*: `N1` (`+0,103`), `N3` (`+0,384`), `N6` (`+0,188`), dan `N7` (`+0,099`). Nilai MNDWI absolut pada `N1` (`+0,099`) dan `N3` (`+0,216`) bahkan sudah bernilai positif kuat akibat genangan irigasi/olah tanah normal yang memang menyerupai banjir secara spektral—mengonfirmasi temuan Goffi dkk. [7] mengenai penurunan performa indeks air pada petak sawah irigasi. Di sisi lain, satu-satunya *False Negative* (`P3 = -0,061` pada 2025 dan `+0,011` pada 2026) terletak tepat di bawah kanopi pepohonan bantaran Kali Cigadung (terlihat jelas pada citra resolusi tinggi wawancara 10 Desember), sehingga reflektan daun menutupi air di bawah kanopi pada sensor optik Sentinel-2.

### 4.3 Evaluasi Morfologi Pelestarian Sungai

Hasil uji komparatif operator morfologi pada geometri sintetis (kanal berkelok selebar 1 piksel sepanjang 560 m, 5 pematang, 5 blok *noise*, dan 1 badan air) serta pada masker nyata $\Delta\text{MNDWI} > 0{,}05$ dirangkum pada **Tabel 5**, **Tabel 6**, dan **Gambar 4**.

**Tabel 5.** Retensi (%) per kelas geometri sintetis pada skala grid 10 m (`src/evaluate_morphology.py` / `src/reproduce.py`).

| Operator Morfologi                     | Retensi Kanal 1 px (%) | Retensi Pematang (%) | Retensi Blok *Noise* (%) | Retensi Badan Air (%) | Total Piksel Tersisa (%) |
| -------------------------------------- | ---------------------: | -------------------: | -------------------------: | --------------------: | -----------------------: |
| `circular r=1`                       |          **0,0** |                  0,0 |                       75,0 |                  99,0 |                     80,3 |
| `circular r=2`                       |          **0,0** |                  0,0 |                        0,0 |                  97,0 |                     68,3 |
| `small objects >= 12 px`             |                  100,0 |                  0,0 |            **100,0** |                 100,0 |                     94,5 |
| `path len=9`                         |                   50,9 |                  0,0 |                        0,0 |                 100,0 |                     75,5 |
| `path len=15`                        |                   35,1 |                  0,0 |                        0,0 |                 100,0 |                     73,9 |
| `preserve len=15`                    |        **100,0** |        **0,0** |              **0,0** |       **100,0** |                     80,5 |
| **`clean len=15` (diusulkan)** |        **100,0** |        **0,0** |              **0,0** |       **100,0** |           **80,5** |

**Tabel 6.** Dampak operator morfologi terhadap luas masker nyata (`2025-02-17`, $\Delta\text{MNDWI} > 0{,}05$).

| Operator Morfologi                     | Luas Air Nyata (ha) | Persentase Tersisa (%) | Perilaku Spasial Utama                                                                     |
| -------------------------------------- | ------------------: | ---------------------: | ------------------------------------------------------------------------------------------ |
| `none (raw)`                         |               43,37 |                  100,0 | Menyisakan bintik terisolasi dan celah kecil                                               |
| `circular r=1`                       |               46,20 |                  106,5 | Memuai ke tepi masker awan karena operasi fokal tanpa pemulihan masker                     |
| `circular r=2`                       |               48,43 |                  111,7 | Memuai ke tepi masker dan menghapus fitur garis sempit                                     |
| `path len=15` (polos)                |               81,50 |                  187,9 | Meluas drastis bila tidak dikembalikan ke batas valid piksel awal                          |
| **`clean len=15` (diusulkan)** |     **43,16** |         **99,5** | **Membersihkan bintik *noise*, mengisi lubang 1 piksel, dan menjaga batas masker** |

![Perbandingan visual morfologi sintetis dan nyata beserta retensi per kelas](figures/fig4_morphology_comparison.png)
*Gambar 4. Perbandingan visual morfologi pada geometri sintetis (a–c), citra nyata `2025-02-17` (d–e), dan grafik retensi per kelas geometri sintetis (f).*

Menjawab bagian pertama **RQ3**, **Tabel 5** dan **Gambar 4** menunjukkan keunggulan struktural yang tegas tanpa memerlukan data DEM eksternal [8], [9]. *Circular opening* standar (`r=1` maupun `r=2`) gagal total mempertahankan sungai sempit (**retensi kanal 0,0%**), sementara filter komponen terhubung (`small objects >= 12 px`) gagal membuang blok *noise* berukuran 16 piksel (**retensi blok 100,0%**). Sebaliknya, `path len=15` tanpa penebalan hanya mempertahankan **35,1%** kanal karena kelokan sungai memutus elemen garis lurus. Penambahan dilasi–erosi sementara 1 piksel (`preserve len=15` dan `clean len=15`) menaikkan retensi kanal menjadi **100,0%** sekaligus menekan pematang dan blok *noise* hingga **0,0%**. Pada citra nyata (**Tabel 6**), pemulihan jejak masker awan asli pada akhir `morphology.clean()` mencegah artefak pemuaian luas di tepi awan (berbeda dengan `circular r=2` yang membengkak menjadi `48,43 ha` / `111,7%`), sehingga luas bersih terjaga pada **`43,16 ha` (99,5%)** pada komposit penuh (atau `43,7 ha` apabila komposit telah dipotong ke poligon AOI sebelum operasi fokal pada `evaluate_morphology.py`).

### 4.4 Kontrol Null-Model, Uji Sensitivitas, dan Batasan Penelitian

Hasil kontrol *null-model* pada 17 jendela tenang 16-hari sepanjang Maret–November 2025 serta analisis sensitivitas ambang disajikan pada **Tabel 7**, **Tabel 8**, dan **Gambar 5**.

**Tabel 7.** Ringkasan sebaran luas kontrol *null-model* (17 jendela 16-hari, 14 jendela terpakai $\ge 90\%$ cakupan referensi) dan perbandingan urutan komposit.

| Ukuran Kontrol                           | *Index-of-Median* |    *Median-of-Index* | Keterangan                                                |
| ---------------------------------------- | ------------------: | ---------------------: | --------------------------------------------------------- |
| Jumlah jendela layak / total             |             14 / 17 |                14 / 17 | Jendela 17 Mar, 2 Apr, 12 Nov gugur cakupan               |
| Median jendela tenang                    |            17,86 ha |               15,70 ha | Lantai kebasahan normal terhadap ref. Nov–Des 2024       |
| Persentil ke-90 (*p90*) jendela tenang |  **64,41 ha** |                     — | Batas klaim signifikansi musiman                          |
| Maksimum jendela tenang                  |  **88,68 ha** |     **87,92 ha** | Terjadi pada `2025-08-08` (masa olah tanah tanam kedua) |
| Jendela banjir `2025-02-17`            |  **43,37 ha** |     **43,69 ha** | **Peringkat 10 dari 14 jendela tenang ($< p90$)** |
| Selisih rata-rata / maks antar-urutan    |   **1,31 ha** | maks **3,53 ha** | Urutan komposit bukan penyebab nilai tinggi               |

**Tabel 8.** Analisis sensitivitas ambang $\Delta\text{MNDWI}$ pada rentang $0{,}03\text{--}0{,}10$ (`2025-02-17`, $n=12$).

| Ambang ($\tau$) |          TP |          FN |          FP |          TN |      *Recall* | *Specificity* | *Balanced Acc.* | Luas Air (ha / % AOI)   |
| ----------------: | ----------: | ----------: | ----------: | ----------: | --------------: | --------------: | ----------------: | ----------------------- |
|              0,03 |           4 |           1 |           4 |           3 |           0,800 |           0,429 |             0,614 | 46,93 (27,3%)           |
|              0,04 |           4 |           1 |           4 |           3 |           0,800 |           0,429 |             0,614 | 45,22 (26,3%)           |
|    **0,05** | **4** | **1** | **4** | **3** | **0,800** | **0,429** |   **0,614** | **43,37 (25,2%)** |
|              0,06 |           3 |           2 |           4 |           3 |           0,600 |           0,429 |             0,514 | 41,81 (24,3%)           |
|              0,08 |           3 |           2 |           4 |           3 |           0,600 |           0,429 |             0,514 | 38,87 (22,6%)           |
|              0,10 |           2 |           3 |           3 |           4 |           0,400 |           0,571 |             0,486 | 36,31 (21,1%)           |

![Distribusi luas kontrol null-model 2025 versus jendela banjir](figures/fig5_null_model_control.png)
*Gambar 5. Kontrol null-model pada 14 jendela tenang 16-hari sepanjang Maret–November 2025 dibandingkan dengan luas jendela banjir `2025-02-17` (`43,37 ha`) dan batas `p90` (`64,41 ha`).*

Menjawab bagian kedua **RQ3**, **Tabel 7** dan **Gambar 5** menyingkap temuan pembatas yang paling krusial: kendati `43,37 ha` lebih tinggi daripada median jendela tenang (`17,86 ha`), angka tersebut hanya berada di **peringkat 10 dari 14 jendela tenang** dan **gagal melampaui batas `p90` (`64,41 ha`)**, bahkan jauh di bawah puncak Agustus 2025 sebesar **`88,68 ha`**. Puncak Agustus tersebut bukan kesalahan algoritma, melainkan periode olah tanah (*land preparation*) musim tanam kedua ketika petak sawah dibajak dan digenangi secara terencana sehingga memiliki nilai MNDWI lebih tinggi dibandingkan referensi vegetatif November–Desember 2024. Uji urutan komposit membuktikan bahwa *index-of-median* dan *median-of-index* hanya berselisih `1,31 ha` rata-rata dan menghasilkan peringkat yang sama. Sementara itu, **Tabel 8** menunjukkan kesimpulan stabil di rentang $\tau \in [0{,}03, 0{,}05]$ (`Balanced Acc. = 0,614`) dan turun tajam saat $\tau \ge 0{,}06$ akibat jatuhnya `Sawah Kontrak 1` (`+0,058`) ke kelas *False Negative*.

Berdasarkan seluruh temuan tersebut, terdapat empat batasan jujur yang harus ditegaskan:

1. **Klaim luas spasial terbatas:** Nilai `43,37 ha` hanya boleh dinyatakan sebagai **anomali kebasahan relatif terhadap November–Desember 2024**, bukan sebagai luas banjir definitif, karena tidak terpisahkan dari sinyal olah tanah musiman.
2. **Ketiadaan pengamatan puncak (`t1`) dan referensi sefase:** Seluruh puncak banjir tertutup awan, sedangkan referensi ideal (Februari tahun lain) tidak tersedia karena Januari–Februari selalu tertutup awan di AOI ini.
3. **Keterbatasan sampel validasi (Gerbang V1 sebagian):** Dari target minimal $\ge 10$ kontrol negatif ber-nilai di dalam AOI, hanya 6 kontrol negatif dalam AOI (ditambah 1 kontrol di luar AOI) yang teramati bebas awan pada irisan `2025-02-17`, dengan 8 titik `N1..N8` berasal dari verifikasi korektif peta 6 November (bukan *blind*), sehingga metrik klasifikasi bukanlah sampel acak berstrata dan dilaporkan tanpa interval kepercayaan.
4. **Oklusi kanopi optik:** Sensor optik tidak dapat melihat genangan di bawah tutupan tajuk pepohonan tepi sungai (`P3`).

### 4.5 Uji Pendahuluan Fase 2: Perbandingan *Machine Learning* Multi-Band

Sebagai langkah eksplorasi awal menuju Fase 2 untuk menguji apakah kombinasi fitur multi-pita dapat mengatasi keterbatasan indeks tunggal, dilakukan uji pendahuluan pada jendela `2025-02-17` (`t2`) menggunakan 10 fitur (`B2`, `B3`, `B4`, `B8`, `B11`, `B12`, `MNDWI`, `NDWI`, `NDVI`, dan $\Delta\text{MNDWI}$) pada Google Earth Engine. Tiga algoritma ringan diuji—*K-Means* (*unsupervised*, $k=4$), *Decision Tree* (CART), dan *Random Forest* (50 pohon)—dan seluruh hasil klasifikasinya tetap dibersihkan menggunakan operator morfologi `clean(len=15)`. Untuk mencegah *data leakage* pada jumlah blok yang terbatas ($n=12$ blok teramati), model *supervised* dievaluasi menggunakan *Leave-One-Plot-Out Cross-Validation* (LOPO-CV), sedangkan evaluasi mask biner Fase 1 pada tabel ini menggunakan aturan mayoritas piksel per blok ($\ge 0{,}5$) agar setara dengan keluaran biner model ML (**Tabel 9**).

**Tabel 9.** Perbandingan uji pendahuluan Fase 1 vs Fase 2 (*Machine Learning* multi-band) pada `2025-02-17` (`t2`, $n=12$ blok teramati, evaluasi mayoritas piksel per blok).

| Metode                                         | TP / FN / FP / TN | *Recall* | *Specificity* | *Balanced Acc.* | Luas Mentah (ha) | Luas Bersih (ha) |
| ---------------------------------------------- | ----------------- | ---------: | --------------: | ----------------: | ---------------: | ---------------: |
| Fase 1 ($\Delta\text{MNDWI} > 0{,}05$)       | 3 / 2 / 4 / 3     |      0,600 |           0,429 |   **0,514** |            43,37 |            43,71 |
| Fase 2 *K-Means* ($k=4$, *unsupervised*) | 2 / 3 / 3 / 4     |      0,400 | **0,571** |             0,486 |            43,61 |            44,73 |
| Fase 2 *Decision Tree* (CART, LOPO-CV)       | 3 / 2 / 5 / 2     |      0,600 |           0,286 |             0,443 |            55,05 |            62,55 |
| Fase 2 *Random Forest* (50 pohon, LOPO-CV)   | 2 / 3 / 7 / 0     |      0,400 |           0,000 |             0,200 |            50,38 |            54,79 |

Hasil pada **Tabel 9** dan **Tabel 10** menunjukkan dua temuan penting yang selaras dengan analisis Fase 1. Pertama, *feature importance* dari *Random Forest* (**Tabel 10**) menempatkan $\Delta\text{MNDWI}$ sebagai fitur paling berpengaruh (`22,01`), diikuti band `B12` (`18,96`), `B2` (`18,94`), dan `B11` (`18,12`), yang mengonfirmasi relevansi selisih indeks SWIR sebagai sinyal utama. Kedua, dengan hanya 12 blok validasi teramati untuk 10 fitur, model *supervised* berbasis pohon mengalami *overfitting* pada LOPO-CV (*Balanced Accuracy* turun menjadi `0,443` pada CART dan `0,200` pada *Random Forest* dengan *Specificity* `0,000`) serta memperlebar estimasi luas genangan bersih menjadi `54,79–62,55 ha` (**Gambar 6b**). Sebaliknya, *K-Means* tanpa label menjaga luas bersih pada `44,73 ha` dengan *Specificity* tertinggi (`0,571`) (**Gambar 6c**), mendekati kestabilan dan pola spasial metode PCD klasik Fase 1 (`43,71 ha`, **Gambar 6a** dan **Gambar 7**). Dengan demikian, pada kondisi data lapangan saat ini, peta Fase 1 dan *K-Means* tetap lebih layak digunakan sebagai acuan pemeriksaan petak bagi petani daripada model *supervised* yang belum didukung jumlah sampel lapangan memadai.

**Tabel 10.** Peringkat *feature importance* dari model *Random Forest* (50 pohon) pada 10 fitur spektral & indeks (`2025-02-17`, `t2`).

| Peringkat | Fitur           |    *Importance* | Keterangan                                                       |
| --------: | --------------- | ----------------: | ---------------------------------------------------------------- |
|         1 | `delta_MNDWI` | **22,0057** | Selisih MNDWI kejadian vs referensi (fitur paling dominan)       |
|         2 | `B12`         |           18,9589 | *Short-Wave Infrared 2* (SWIR2, sensitif kelembapan tanah/air) |
|         3 | `B2`          |           18,9421 | Band Biru (*Blue*)                                             |
|         4 | `B11`         |           18,1169 | *Short-Wave Infrared 1* (SWIR1)                                |
|         5 | `B4`          |           16,6976 | Band Merah (*Red*)                                             |
|         6 | `B8`          |           16,0308 | *Near-Infrared* (NIR)                                          |
|         7 | `B3`          |           15,8303 | Band Hijau (*Green*)                                           |
|         8 | `NDWI`        |           14,7345 | Indeks air berbasis Hijau–NIR                                   |
|         9 | `NDVI`        |           12,0644 | Indeks vegetasi kanopi padi                                      |
|        10 | `MNDWI`       |           11,5055 | MNDWI absolut pada jendela kejadian                              |

![Peta interaktif Fase 1 Delta MNDWI](figures/fig6a_peta_fase1_mndwi.jpg)
*Gambar 6a. Tangkapan layar peta interaktif Fase 1 ($\Delta\text{MNDWI} > 0{,}05$ + morfologi `clean len=15`, oranye, luas bersih `43,71 ha`) beserta 15 titik pantau.*

![Peta interaktif Fase 2 Random Forest](figures/fig6b_peta_fase2_rf.jpg)
*Gambar 6b. Tangkapan layar peta interaktif Fase 2 *Random Forest* (50 pohon + morfologi `clean len=15`, merah, luas bersih `54,79 ha`) yang menunjukkan pelebaran area prediksi (*over-prediction*).*

![Peta interaktif Fase 2 K-Means](figures/fig6c_peta_fase2_kmeans.jpg)
*Gambar 6c. Tangkapan layar peta interaktif Fase 2 *K-Means* ($k=4$ + morfologi `clean len=15`, biru, luas bersih `44,73 ha`) yang sebarannya konsisten dengan Fase 1.*

![Perbandingan peta genangan Fase 1 vs Fase 2](figures/fig7_perbandingan_fase1_vs_fase2.png)
*Gambar 7. Perbandingan spasial langsung antara peta Fase 1 ($\Delta\text{MNDWI} > 0{,}05$) dan Fase 2 (*Random Forest* 10 fitur) pada Desa Citrajaya (`2025-02-17`, `t2`).*

---

## 5. Kesimpulan

Penelitian ini mengevaluasi rantai pengolahan citra digital klasik berbasis Sentinel-2 untuk pemetaan anomali genangan sawah pada dataran aluvial datar di Desa Citrajaya serta membandingkannya dengan *K-Means*, *Decision Tree*, dan *Random Forest* berbasis 10 fitur spektral. Hasil eksperimen membuktikan bahwa pemilihan masker awan berbasis `SCL` jauh lebih tahan di atmosfer monsun tropis dibandingkan `QA60` maupun gabungan ketat keduanya karena tetap mempertahankan cakupan pengamatan pada jendela pra-kejadian yang sebenarnya cerah saat metode lain menggugurkan seluruh area kajian. Pada tahap ekstraksi kebasahan pascahujan, pergeseran formulasi dari indeks absolut menuju selisih multitemporal berbasis SWIR ($\Delta\text{MNDWI}$) melipatgandakan sensitivitas deteksi blok tergenang dibandingkan selisih berbasis NIR ($\Delta\text{NDWI}$) sekaligus menghindari kegagalan total indeks absolut pada tanah jenuh, dengan titik operasi yang selaras secara independen terhadap pemisahan Otsu.

Kontribusi metodologis yang paling kokoh pada penelitian ini terletak pada tahap pembersihan spasial: skema *preserve-linear path opening* multi-orientasi yang dipadukan dengan pemulihan masker awan berhasil mempertahankan keutuhan saluran sungai sempit berkelok secara penuh sambil menyingkirkan pematang pendek dan bintik *noise*, di mana operasi *opening* cakram konvensional justru melenyapkan saluran sungai sepenuhnya dan filter komponen terhubung meloloskan blok *noise*. Di sisi lain, perluasan uji validasi lapangan dan kontrol *null-model* menyingkap *trade-off* penting bahwa peningkatan nilai indeks air pada sawah irigasi dan fase olah tanah masih beririsan kuat dengan sinyal banjir, sehingga luas anomali yang terdeteksi belum melampaui ambang variasi musiman normal.

Untuk pengembangan lanjutan, hasil uji pendahuluan Fase 2 menunjukkan bahwa pengayaan jumlah sampel lapangan yang terstratifikasi dan bebas *label leakage* merupakan prasyarat utama agar model *supervised* seperti *Random Forest* tidak mengalami *overfitting* saat memisahkan sawah olah tanah tergenang dari banjir luapan, sambil tetap mempertahankan operator *preserve-linear path opening* sebagai pascapemrosesan spasial serta memadukan citra radar Sentinel-1 SAR guna menembus awan pada saat puncak banjir.

---

## Daftar Pustaka

[1] European Space Agency (ESA), *Sentinel-2 Level-2A Surface Reflectance Product (`COPERNICUS/S2_SR_HARMONIZED`)*, Copernicus Open Access / Google Earth Engine Catalog.

[2] K. Tarrio, X. Tang, J. G. Masek, M. Claverie, J. Ju, S. Qiu, Z. Zhu, dan C. E. Woodcock, "Comparison of Cloud Detection Algorithms for Sentinel-2 Imagery," *Science of Remote Sensing*, vol. 2, 100010, 2020. DOI: `10.1016/j.srs.2020.100010`.

[3] S. Skakun dkk., "Cloud Mask Intercomparison eXercise (CMIX): An evaluation of cloud masking algorithms for Landsat 8 and Sentinel-2," *Remote Sensing of Environment*, vol. 274, 112990, 2022. DOI: `10.1016/j.rse.2022.112990`.

[4] C. Aybar dkk., "CloudSEN12, a global dataset for semantic understanding of cloud and cloud shadow in Sentinel-2," *Scientific Data*, vol. 9, 782, 2022. DOI: `10.1038/s41597-022-01878-2`.

[5] S. K. McFeeters, "The use of the normalized difference water index (NDWI) in the delineation of open water features," *International Journal of Remote Sensing*, vol. 17, hlm. 1425–1432, 1996. DOI: `10.1080/01431169608948714`.

[6] H. Xu, "Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery," *International Journal of Remote Sensing*, vol. 27, hlm. 3025–3033, 2006. DOI: `10.1080/01431160600589179`.

[7] A. Goffi, D. Stroppiana, P. A. Brivio, G. Bordogna, dan M. Boschetti, "Towards an automated approach to map flooded areas from Sentinel-2 MSI data and soft integration of water spectral features," *International Journal of Applied Earth Observation and Geoinformation*, vol. 84, 101951, 2020. DOI: `10.1016/j.jag.2019.101951`.

[8] C. Samela, R. Coluzzi, V. Imbrenda, S. Manfreda, dan M. Lanfredi, "Satellite flood detection integrating hydrogeomorphic and spectral indices," *GIScience & Remote Sensing*, vol. 59, no. 1, hlm. 1997–2018, 2022. DOI: `10.1080/15481603.2022.2143670`.

[9] X. Yi, K. Yang, W. Mao, M. Man, D. Chen, dan J. Liu, "A hydrogeomorphology-informed method for mapping continuous river networks from satellite imagery," *GIScience & Remote Sensing*, vol. 62, no. 1, 2529620, 2025. DOI: `10.1080/15481603.2025.2529620`.

[10] N. Otsu, "A Threshold Selection Method from Gray-Level Histograms," *IEEE Transactions on Systems, Man, and Cybernetics*, vol. 9, hlm. 62–66, 1979.

[11] H. Heijmans, M. Buckley, dan H. Talbot, "Path openings and closings," *Journal of Mathematical Imaging and Vision*, vol. 22, hlm. 107–119, 2005.

[12] G. A. Kordelas, I. Manakos, D. Aragonés, R. Díaz-Delgado, dan J. Bustamante, "Fast and Automatic Data-Driven Thresholding for Inundation Mapping with Sentinel-2 Data," *Remote Sensing*, vol. 10, 910, 2018. DOI: `10.3390/rs10060910`.

[13] J. Li, X. Yang, C. Maffei, S. Tooth, dan G. Yao, "Applying Independent Component Analysis on Sentinel-2 Imagery to Characterize Geomorphological Responses to an Extreme Flood Event near the Non-Vegetated Río Colorado Terminus, Salar de Uyuni, Bolivia," *Remote Sensing*, vol. 10, 725, 2018. DOI: `10.3390/rs10050725`.

[14] J. Pena-Regueiro, J. Estornell, J. Aguilar-Maldonado, dan M.-T. Sebastiá-Frasquet, "Remote Sensing Temporal Reconstruction of the Flooded Area in 'Tablas de Daimiel' Inland Wetland 2000–2021," *Sensors*, vol. 23, 4096, 2023. DOI: `10.3390/s23084096`.
