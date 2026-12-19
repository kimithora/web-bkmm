# Rekomendasi Model ML / DL / NLP — LAREH (WEB-BKMM)

**Versi:** 1.0 · **Tanggal:** 15 Desember 2026
**Konteks:** penambahan komponen Machine Learning (ML), Deep Learning (DL), dan/atau Natural Language Processing (NLP) pada sistem LAREH — Sistem Informasi Layanan dan Manajemen Kebudayaan BKMM Jawa Barat.

---

## 1. Ringkasan Eksekutif

Dari seluruh fitur yang sudah ada di backend (booking, pembayaran, inventaris, jadwal, galeri, laporan), ada **tiga kandidat yang paling layak dikerjakan** karena datanya sudah tersedia, labelnya bisa diturunkan otomatis dari data historis, dan hasilnya bisa langsung terlihat di UI:

| Peringkat | Kode | Fitur | Jenis | Model utama |
| --------- | ---- | ----- | ----- | ----------- |
| 1 | **ML-01** | Prediksi risiko pembatalan booking | ML (tabular klasifikasi) | LightGBM / XGBoost + baseline Logistic Regression |
| 2 | **NLP-01** | Triase otomatis catatan booking (kategori + urgensi) | NLP (klasifikasi teks) | TF-IDF + LinearSVC → IndoBERT |
| 3 | **REC-01** | Rekomendasi layanan/paket | ML (hybrid recommender) | TF-IDF cosine + popularitas + item-item CF |

Ketiganya **CPU-only**, tidak butuh GPU, tidak butuh API berbayar, dan tetap bisa berjalan dengan fallback berbasis aturan jika data latih masih sedikit. Jika dosen meminta komponen **DL** secara eksplisit, tambahkan **DL-01 (auto-tag foto galeri dengan EfficientNet-B0)** sebagai pelengkap — bukan sebagai fokus utama.

> **Prinsip yang dipakai:** nilai akademik ≠ model paling canggih. Yang dinilai biasanya adalah *problem framing*, *kualitas data & label*, *evaluasi yang jujur*, dan *integrasi ke sistem*. Model sederhana yang terintegrasi dan dievaluasi dengan benar lebih kuat daripada BERT besar yang hanya ada di notebook.

---

## 2. Bahan Latih yang Sudah Tersedia

Ini bagian terpenting: rekomendasi di bawah tidak mengarang data baru, tetapi memetakan field yang **sudah ada** di `backend/*/models.py`.

| Sumber data | Field kunci | Jenis | Potensi tugas |
| ----------- | ----------- | ----- | ------------- |
| `accounts.User`, `UserProfile` | `role`, `campus_name`, `birth_date`, `created_at` | Tabular + kategorikal | Segmentasi pelanggan, fitur konteks pemesan |
| `accounts.SecurityAuditLog` | `event_type`, `ip_address`, `user_agent`, `metadata`, `created_at` | Log / tabular | Deteksi anomali login (unsupervised) |
| `services.ServiceCategory`, `Service` | `name`, `description`, `price`, `duration_minutes`, `is_active` | Teks + tabular | Klasifikasi teks, rekomendasi, saran harga |
| `packages.ServicePackage`, `PackageItem` | `name`, `description`, `price`, komposisi layanan | Teks + relasi | Rekomendasi paket, market basket |
| `bookings.Booking` | `status`, `event_start_at`, `event_end_at`, `event_location`, `notes`, `total_price`, `created_at` | Tabular + teks | **Prediksi pembatalan**, forecasting, triase teks |
| `bookings.BookingItem` | `service`/`package`, `quantity`, `unit_price`, `subtotal` | Tabular + relasi | Association rules, rekomendasi |
| `bookings.BookingStatusHistory` | `status`, `changed_at`, `note` | Event log | Lead time, survival analysis |
| `schedules.Schedule`, `ArtistGroup` | `start_at`, `end_at`, `location`, `status`, `group_type` | Tabular + waktu | Prediksi no-show, deteksi bentrok jadwal |
| `inventory.InventoryItem`, `InventoryReservation` | `stock_total`, `condition_status`, `rental_price_per_day`, `reserved_from/to`, `returned_at`, `status` | Tabular + waktu | Prediksi keterlambatan kembali, risiko kerusakan, anomaly stok |
| `payments.Payment` | `amount`, `payment_type`, `method`, `status`, `proof_image`, `paid_at`, `verified_at` | Tabular + gambar | **Risiko pembayaran**, OCR bukti transfer, deteksi bukti duplikat |
| `galleries.GalleryAlbum`, `GalleryImage` | `image`, `caption`, `location`, `activity_date`, `is_published` | Gambar + teks | Auto-tagging, moderasi, image–text matching |
| `reports.Report` | `report_type`, `summary`, `period_start/end`, `file` | Teks + tabular | Ringkasan otomatis, klasifikasi laporan |

### 2.1 Label yang bisa diturunkan tanpa anotasi manual

Ini alasan utama kenapa proyek ini **bisa** dikerjakan tanpa dataset eksternal:

| Tugas | Label | Cara menurunkan |
| ----- | ----- | --------------- |
| Risiko pembatalan | `1 = cancelled`, `0 = completed` | Langsung dari `Booking.status` (buang `pending`) |
| Risiko pembayaran | `1 = rejected/expired`, `0 = verified` | Langsung dari `Payment.status` |
| Keterlambatan pengembalian barang | `1 = returned_at > reserved_to`, `0 = tepat waktu` | Turunan dari `InventoryReservation` |
| Kondisi barang | `baik` / `rusak` / `maintenance` | Langsung dari `InventoryItem.condition_status` |
| Kategori catatan booking | kategori layanan / jenis kebutuhan | Bootstrap keyword + review manual ±150–200 baris |
| Relevansi rekomendasi | interaksi user–item | Pasangan `Booking` + `BookingItem` |

### 2.2 Realita volume data

Database pengembangan saat ini berbasis SQLite dan kemungkinan besar berisi puluhan hingga ratusan baris. Konsekuensinya:

- **Wajib punya baseline berbasis aturan** (mis. skor heuristik) sebagai pembanding. Jika model tidak mengalahkan baseline, yang dipakai baseline.
- **Wajib ada generator data demo** (lihat §7.4) agar model bisa dilatih dan dievaluasi untuk keperluan demonstrasi. Data sintetis harus diberi tanda jelas dan **tidak boleh** dipakai untuk klaim performa produksi.
- Gunakan **validasi silang berurutan (time-series split)**, bukan `train_test_split` acak, karena booking punya dimensi waktu.

---

## 3. Definisi Tier

Tier di sini menilai **kelayakan untuk proyek LAREH**, bukan kemutakhiran model.

| Tier | Arti | Kriteria |
| ---- | ---- | -------- |
| **S** | Prioritas utama | Dampak tinggi, data & label siap, effort ≤ 1 minggu, bisa didemokan langsung |
| **A** | Layak dikerjakan | Dampak tinggi, tetapi butuh data tambahan, anotasi, atau pipeline lebih panjang |
| **B** | Nilai tambah / opsional | Berguna tapi niche, atau bergantung pada volume data yang belum ada |
| **C** | Riset / jangan dijadikan target | Butuh GPU besar, data masif, atau manfaatnya tidak jelas untuk sistem ini |

Skor tiap kandidat: **Nilai (1–5)**, **Kesiapan data (1–5)**, **Effort (S/M/L)**, **Risiko**.

---

## 4. Katalog Lengkap Kandidat

### 4.1 NLP — Natural Language Processing

| Kode | Use case | Model kandidat | Input | Output | Tier | Effort |
| ---- | -------- | -------------- | ----- | ------ | ---- | ------ |
| **NLP-01** | Triase catatan booking: kategori kebutuhan + urgensi | TF-IDF (word+char n-gram) + LinearSVC / Logistic Regression; pembanding IndoBERT | `Booking.notes` | label + confidence | **S** | M |
| NLP-02 | Analisis sentimen & keluhan pelanggan | IndoBERT fine-tune; baseline leksikon InSet + Sastrawi | `notes`, `Report.summary` | positif/netral/negatif | A | M |
| NLP-03 | Pencarian semantik layanan + chatbot FAQ | `sentence-transformers` multilingual (`paraphrase-multilingual-MiniLM-L12-v2` / `multilingual-e5-small`) + FAISS | nama & deskripsi layanan, FAQ | ranking dokumen relevan | A | M |
| NLP-04 | Ringkasan otomatis laporan operasional | Ekstraktif TextRank (ringan) atau mT5/IndoBART (berat) | `Report.summary`, data agregat | ringkasan 3–5 kalimat | B | M |
| NLP-05 | Normalisasi & deduplikasi nama layanan/barang | Fuzzy matching (RapidFuzz) + embedding similarity | `Service.name`, `InventoryItem.name` | klaster duplikat | B | S |
| NLP-06 | Klasifikasi intent chat bantuan | TF-IDF + LinearSVC (intent terbatas) | pesan pengguna | intent + jawaban | B | M |
| NLP-07 | OCR + parsing bukti transfer | PaddleOCR/EasyOCR + regex nominal/tanggal + fuzzy match nama pengirim | `Payment.proof_image` | nominal, bank, tanggal, status cocok | A | L |
| NLP-08 | Deteksi bahasa & normalisasi slang Indonesia | fastText `lid.176` + kamus slang | teks bebas | teks ternormalisasi | B | S |

### 4.2 ML — Tabular / Klasik

| Kode | Use case | Model kandidat | Input | Output | Tier | Effort |
| ---- | -------- | -------------- | ----- | ------ | ---- | ------ |
| **ML-01** | Prediksi risiko pembatalan booking | Logistic Regression (baseline) → LightGBM/XGBoost, `class_weight=balanced` | fitur booking saat dibuat | skor 0–1 + faktor utama (SHAP) | **S** | M |
| ML-02 | Prediksi risiko pembayaran ditolak/kedaluwarsa | LightGBM / Random Forest | nominal, metode, jenis, jeda bayar, riwayat user | skor risiko | A | M |
| ML-03 | Forecasting permintaan booking per bulan/kategori | Prophet, SARIMA, atau regresi musiman | agregat historis `created_at` | ramalan 1–3 bulan | A | M |
| ML-04 | Segmentasi pelanggan (RFM) | KMeans / DBSCAN + normalisasi | recency, frequency, monetary | segmen + label | A | S |
| **REC-01** | Rekomendasi layanan/paket | Hybrid: TF-IDF cosine + prior popularitas (Bayesian average) + item-item CF | katalog + riwayat booking | Top-N rekomendasi | **S** | M |
| ML-05 | Market basket: layanan yang sering dipesan bersama | Apriori / FP-Growth (`mlxtend`) | `BookingItem` | aturan asosiasi (support, confidence, lift) | A | S |
| ML-06 | Estimasi durasi acara / saran harga paket | Gradient Boosting Regressor | kategori, jumlah item, jumlah peserta (jika ada) | durasi/harga estimasi | B | M |
| ML-07 | Deteksi anomali login & aktivitas | Isolation Forest / LOF | `SecurityAuditLog` | skor anomali | B | M |
| ML-08 | Prediksi keterlambatan pengembalian inventaris | LightGBM klasifikasi | item, durasi sewa, riwayat | probabilitas terlambat | B | M |
| ML-09 | Prediksi risiko kerusakan barang | Random Forest / LightGBM | kategori, umur pakai, frekuensi sewa | skor risiko | B | M |
| ML-10 | Prediksi no-show jadwal grup | Logistic Regression | grup, hari/jam, riwayat status | probabilitas tidak hadir | B | M |

### 4.3 DL — Deep Learning

| Kode | Use case | Model kandidat | Input | Output | Tier | Effort |
| ---- | -------- | -------------- | ----- | ------ | ---- | ------ |
| **DL-01** | Auto-tag & klasifikasi foto galeri | Transfer learning EfficientNet-B0 / MobileNetV3 / ResNet50 (`timm`) | `GalleryImage.image` | tag/kelas + confidence | **B** | M |
| DL-02 | Moderasi gambar (NSFW/konten tidak layak) | CLIP zero-shot atau classifier NSFW ringan | `GalleryImage.image` | skor kelayakan | B | S |
| DL-03 | OCR berbasis deep learning untuk bukti bayar | PaddleOCR (deteksi + pengenalan) | `Payment.proof_image` | teks terstruktur | A | L |
| DL-04 | Image–text matching (caption ↔ foto) | CLIP / SigLIP | gambar + caption | skor kecocokan | C | M |
| DL-05 | Deteksi duplikat / manipulasi bukti bayar | Perceptual hash (pHash) + ELA; opsional CNN | `proof_image` | skor duplikat/manipulasi | B | M |
| DL-06 | Klasifikasi genre audio tari/musik | YAMNet / AST (transfer learning) | rekaman audio (belum ada di sistem) | genre | C | L |
| DL-07 | Analisis gerak tari (pose estimation) | MediaPipe Pose / YOLOv8-pose | video latihan (belum ada) | keypoint & skor gerak | C | L |

### 4.4 Yang sebaiknya **tidak** dijadikan target

| Ide | Alasan |
| --- | ------ |
| Fine-tune LLM 7B (Llama/Mistral) untuk chatbot | Butuh GPU, biaya besar, tidak sebanding dengan kebutuhan FAQ sederhana |
| GAN untuk generasi gambar kegiatan | Tidak ada masalah nyata yang diselesaikan |
| Prediksi kondisi psikologis/mental mahasiswa dari teks | Berisiko etis, butuh validasi klinis, di luar ruang lingkup sistem |
| Auto-approve pembayaran tanpa verifikasi manusia | Risiko finansial; ML hanya boleh memberi *skor saran* |
| Face recognition untuk absensi | Isu privasi berat (UU PDP), butuh dasar hukum & consent eksplisit |
| Realtime streaming inference | Volume transaksi tidak butuh; batch/on-demand sudah cukup |

---

## 5. Spesifikasi Tier S

### 5.1 ML-01 — Risiko Pembatalan Booking

**Problem framing.** Saat booking dibuat, staf ingin tahu seberapa besar kemungkinan booking tersebut berakhir `cancelled`, agar bisa memprioritaskan follow-up dan mengelola slot jadwal.

**Label.** `1` jika `status == cancelled`, `0` jika `status == completed`. Baris `pending` dan `confirmed` yang belum selesai **dikeluarkan** dari training (status belum final) atau diberi label via aturan waktu.

**Fitur (hanya yang tersedia saat booking dibuat — hindari kebocoran data).**

| Fitur | Sumber |
| ----- | ------ |
| `lead_time_days` = `event_start_at − created_at` | Booking |
| durasi acara (`event_end_at − event_start_at`, null → 0 + flag) | Booking |
| `total_price` (log1p), jumlah item, jumlah paket vs layanan | Booking + BookingItem |
| kategori layanan dominan (one-hot) | ServiceCategory |
| `event_location` → frekuensi historis / target encoding | Booking |
| bulan, hari dalam minggu, jam mulai, hari libur | `event_start_at` |
| role pemesan (`client` / `pic_kampus`), ada `campus_name` | User + UserProfile |
| riwayat pemesan: jumlah booking sebelumnya, rasio pembatalan (expanding window) | Booking |
| jarak hari ke tanggal booking terdekat di masa depan | turunan |

**Model.** Baseline `LogisticRegression` + `StandardScaler` + `OneHotEncoder` di `Pipeline`. Pembanding `LGBMClassifier` (`n_estimators≈300`, `learning_rate=0.05`, `num_leaves≈15`, `class_weight="balanced"`). Untuk data < 300 baris, baseline sering menang — itu temuan yang sah dan justru bagus untuk laporan.

**Evaluasi.** Time-series split (latih data lama → uji data baru). Metrik utama **PR-AUC** dan **recall pada precision ≥ 0.7** (data pembatalan umumnya imbalance), pelengkap ROC-AUC, F1, dan kalibrasi (Brier score). Laporkan juga confusion matrix dan perbandingan dengan baseline aturan.

**Output & integrasi.** `GET /api/bookings/{booking_code}/risk/` (khusus staf) → `{score, level, top_factors[]}`. `top_factors` diambil dari SHAP `TreeExplainer` (atau koefisien model untuk baseline). Di dashboard admin tampil sebagai badge: *Risiko Tinggi / Sedang / Rendah*.

**Fallback.** Jika artifact belum ada atau data latih < 300, pakai skor aturan: `lead_time` sangat pendek + nominal besar + pemesan baru → risiko naik. Fallback ini juga dipakai sebagai pembanding di laporan.

---

### 5.2 NLP-01 — Triase Catatan Booking

**Problem framing.** `Booking.notes` berisi teks bebas (kebutuhan kostum, alat musik, venue, dsb.). Staf perlu mengelompokkannya otomatis dan menandai yang mendesak.

**Label.** Dua tugas terpisah:

1. **Kategori** (mengikuti `ServiceCategory`, mis. tari / musik / rias / venue / lain-lain).
2. **Urgensi** (`tinggi` / `normal`) — kata kunci seperti "segera", "minggu ini", "mendesak", tanggal dekat.

Bootstrap label: aturan kata kunci untuk ±200 baris pertama, lalu **review manual** oleh satu anggota tim. Simpan hasil review sebagai data latih (dan nanti sebagai data evaluasi).

**Praproses.** Lowercase → hapus karakter non-alfabet → normalisasi slang → stemming Sastrawi (opsional; untuk TF-IDF char n-gram sering tidak perlu). Jangan buang angka/tanggal karena relevan untuk urgensi.

**Model.** `TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True, min_df=2)` + `LinearSVC` (cepat, kuat untuk data kecil) dan pembanding `LogisticRegression`. Jika data ≥ 1.000 baris dan ada waktu, bandingkan dengan fine-tune **IndoBERT** (`indobenchmark/indobert-base-p2`, atau varian *lite* agar ringan).

**Evaluasi.** Stratified split + **macro-F1** (karena kelas tidak seimbang), confusion matrix per kelas, dan error analysis 20 contoh salah prediksi. Untuk IndoBERT vs TF-IDF, laporkan juga waktu inferensi dan ukuran model — sering kali TF-IDF menang secara praktis.

**Output & integrasi.** `POST /api/ml/classify-note/` → `{category, confidence, urgency}`. Dipakai untuk: (a) auto-isi kategori saat staf membuat booking, (b) mengurutkan antrean booking berdasarkan urgensi, (c) filter di dashboard.

**Catatan penting.** `notes` bisa memuat data pribadi. Jangan pernah mengirim teks ke API pihak ketiga tanpa persetujuan; model harus berjalan lokal.

---

### 5.3 REC-01 — Rekomendasi Layanan & Paket

**Problem framing.** Saat pelanggan memilih layanan, tampilkan 3 rekomendasi relevan untuk menaikkan nilai booking.

**Pendekatan hybrid (dari yang paling sederhana).**

1. **Content-based (selalu aktif).** TF-IDF dari `name + description + category` setiap `Service`/`ServicePackage`, lalu cosine similarity terhadap item yang sedang dilihat / pernah dipesan.
2. **Prior popularitas.** Bayesian average rating/pemesanan: `(n/(n+m))·avg + (m/(n+m))·global_avg` agar item dengan 1 pemesanan tidak mendominasi.
3. **Collaborative item-item (aktif jika ≥ 50 booking).** Cosine similarity antar item berdasarkan ko-okurensi di `BookingItem`.

Skor akhir: `0.6·content + 0.3·CF + 0.1·popularitas` (bobot divalidasi, bukan angka sakral).

**Evaluasi.** Leave-one-out per pelanggan: sembunyikan item terakhir, ukur **precision@3** dan **NDCG@5**. Bandingkan dengan baseline "paling populer" — jika hybrid tidak menang, laporkan apa adanya.

**Output & integrasi.** `GET /api/recommendations/?service_id=...&limit=3` → daftar item + alasan singkat ("sering dipesan bersama", "kategori serupa"). Fallback: tampilkan item terpopuler.

**Kenapa bukan deep recommender (NCF/NeuMF)?** Jumlah interaksi belum cukup; neural recommender akan overfit dan sulit dijelaskan. Itu justru poin diskusi yang bagus di laporan.

---

## 6. Tier A — Catatan Implementasi Ringkas

| Kode | Yang perlu disiapkan | Catatan teknis |
| ---- | -------------------- | -------------- |
| ML-02 | Data pembayaran historis | Fitur: nominal, metode, jenis DP/pelunasan, jeda `created_at → paid_at`, riwayat user. Jangan pakai `verified_at` (bocor). |
| ML-03 | Minimal 12–24 bulan data agregat | Prophet butuh ≥ 2 siklus musiman. Jika data < 12 bulan, ganti ke regresi tren sederhana + interval kepercayaan lebar. |
| ML-04 | RFM per `customer` | Normalisasi `log1p` + `StandardScaler`; pilih `k` via silhouette. Beri nama segmen manual ("baru", "loyal", "pasif"). |
| ML-05 | `BookingItem` | `mlxtend.frequent_patterns.apriori`; filter `lift > 1.2`, `support ≥ 0.03`. Tampilkan sebagai "sering dipesan bersama". |
| NLP-02 | Leksikon InSet + Sastrawi; atau ±500 label manual | Untuk domain budaya, sentimen umum sering meleset — validasi manual wajib. |
| NLP-03 | Daftar FAQ + deskripsi layanan | Embedding di-cache ke file `.npy`; FAISS `IndexFlatIP` cukup untuk < 10 ribu dokumen. |
| NLP-07 / DL-03 | Contoh bukti transfer | Pipeline: OCR → regex nominal & tanggal → fuzzy match nama pengirim → bandingkan dengan `Payment.amount`. Output **saran**, bukan keputusan otomatis. |
| DL-01 | ±300–500 foto berlabel (atau label dari album) | Transfer learning, `freeze` backbone, `ImageNet` weights, augmentasi ringan. Evaluasi macro-F1 + confusion matrix. |

---

## 7. Arsitektur Integrasi di Django

### 7.1 Struktur aplikasi baru

```text
backend/
├── intelligence/                 # aplikasi Django baru
│   ├── models.py                 # MLModel, Prediction, TrainingRun, LabelFeedback
│   ├── serializers.py
│   ├── views.py                  # endpoint inferensi
│   ├── urls.py
│   ├── permissions.py            # staf-only untuk skor risiko
│   ├── inference.py              # loader artifact + fallback aturan
│   ├── features.py               # query ORM -> DataFrame
│   ├── explain.py                # SHAP / koefisien -> faktor utama
│   ├── management/commands/
│   │   ├── seed_ml_demo_data.py
│   │   ├── train_cancellation_model.py
│   │   ├── train_note_classifier.py
│   │   └── evaluate_models.py
│   └── tests.py
├── ml_artifacts/                 # *.joblib + metadata.json (gitignored)
└── requirements-ml.txt           # dependency ML terpisah
```

### 7.2 Model database

| Model | Field inti | Fungsi |
| ----- | ---------- | ------ |
| `MLModel` | `name`, `version`, `algorithm`, `metrics` (JSON), `artifact` (FileField), `trained_at`, `is_active` | Registry model + versi |
| `TrainingRun` | `model_name`, `dataset_hash`, `rows`, `params` (JSON), `metrics` (JSON), `started_at`, `finished_at` | Reproduksibilitas |
| `Prediction` | `model` (FK), `target_type`, `target_id`, `score`, `payload` (JSON), `created_at` | Audit inferensi |
| `LabelFeedback` | `prediction` (FK), `corrected_label`, `note`, `created_by` | Loop perbaikan label dari staf |

`artifact` disimpan di `MEDIA_ROOT`/`ml_artifacts/`, **jangan** di-commit. `metadata.json` menyimpan hash dataset, versi library, dan daftar fitur agar hasil bisa direproduksi.

### 7.3 Alur inferensi

```text
Request API
   │
   ├─ artifact aktif ada? ── tidak ──> fallback aturan (selalu tersedia)
   │        │ ya
   │        ▼
   ├─ load joblib (cache di memori, lru_cache)
   ├─ bangun fitur dari ORM (features.py)
   ├─ predict_proba
   ├─ simpan Prediction (audit)
   └─ kembalikan {score, level, top_factors}
```

Aturan keras: **inferensi tidak boleh memblokir pembuatan booking**. Jika model error/timeout, endpoint mengembalikan `null` dan UI menyembunyikan badge — jangan sampai fitur inti ikut mati.

### 7.4 Data demo untuk pelatihan

`python manage.py seed_ml_demo_data --rows 3000` membuat booking, pembayaran, dan reservasi sintetis dengan pola yang wajar (mis. pembatalan lebih sering pada `lead_time` pendek dan nominal besar). Wajib:

- diberi prefix penanda (`DEMO-`) dan flag `is_demo` bila perlu;
- **tidak** dicampur dengan data asli saat evaluasi;
- dihapus dengan `--flush` sebelum demo dengan data nyata.

### 7.5 Dependency

`backend/requirements.txt` tetap ringan. ML dipisah:

```text
# backend/requirements-ml.txt
scikit-learn==1.7.*
pandas==2.2.*
numpy==2.1.*
joblib==1.4.*
lightgbm==4.5.*
shap==0.46.*
# opsional, hanya jika memilih NLP-03 / DL-01
sentence-transformers==3.2.*
faiss-cpu==1.9.*
```

PyTorch/Transformers **jangan** dimasukkan ke requirement utama — ukurannya besar dan memperlambat setup anggota tim lain.

### 7.6 Endpoint yang diusulkan

| Endpoint | Akses | Keterangan |
| -------- | ----- | ---------- |
| `GET /api/bookings/{code}/risk/` | Staf | Skor risiko pembatalan + faktor |
| `POST /api/ml/classify-note/` | Staf | Kategori + urgensi catatan |
| `GET /api/recommendations/` | Login | Rekomendasi layanan/paket |
| `GET /api/ml/models/` | Superadmin | Daftar model + metrik versi aktif |
| `POST /api/ml/feedback/` | Staf | Koreksi label untuk retraining |

---

## 8. Roadmap 4 Minggu

| Minggu | Fokus | Keluaran |
| ------ | ----- | -------- |
| 1 | Fondasi data | `intelligence` app, `features.py`, generator data demo, notebook eksplorasi + baseline aturan |
| 2 | ML-01 + NLP-01 | Dua model terlatih, metrik + confusion matrix, endpoint + test |
| 3 | REC-01 + UI | Rekomendasi, badge risiko di dashboard, panel triase catatan |
| 4 | Evaluasi & dokumentasi | Model card, laporan perbandingan baseline vs model, skrip demo, README |

Jika waktu mepet: **selesaikan ML-01 saja dengan benar** (framing → data → baseline → model → evaluasi → integrasi → dokumentasi). Satu studi kasus utuh lebih bernilai daripada tiga notebook setengah jadi.

---

## 9. Evaluasi & Dokumentasi (Model Card)

Setiap model wajib punya model card singkat di `docs/model-cards/<kode>.md`:

| Bagian | Isi |
| ------ | --- |
| Tujuan | Keputusan apa yang dibantu model ini |
| Data | Sumber, rentang tanggal, jumlah baris, proses label |
| Fitur | Daftar fitur + alasan (dan fitur yang sengaja dibuang karena leakage) |
| Model | Algoritma, hyperparameter, versi library |
| Baseline | Aturan/heuristik pembanding dan hasilnya |
| Metrik | PR-AUC / F1 / MAE / NDCG sesuai tugas, plus interval kepercayaan bila ada |
| Keterbatasan | Ukuran data, bias kampus/wilayah, kelas jarang |
| Penggunaan | Di mana dipakai, siapa yang melihat, apakah hanya saran |
| Pemeliharaan | Kapan retraining, siapa penanggung jawab |

**Aturan pelaporan:** selalu tampilkan angka baseline di sebelah angka model. Jangan melaporkan akurasi saja pada data imbalance. Jangan menyebut "akurasi 95%" jika yang diuji hanya 20 baris.

---

## 10. Etika, Privasi, dan Batasan

- **UU No. 27 Tahun 2022 (PDP).** `notes`, `UserProfile`, dan `SecurityAuditLog` mengandung data pribadi. Simpan model & data latih di lingkungan lokal; jangan unggah dataset ke layanan publik.
- **Human-in-the-loop.** Skor risiko dan OCR hanya **saran**. Keputusan membatalkan booking atau menolak pembayaran tetap oleh staf.
- **Transparansi.** Tampilkan faktor utama, bukan hanya angka. Staf berhak tahu kenapa booking ditandai berisiko.
- **Bias.** Data dari satu organisasi/kampus tidak mewakili populasi luas. Sebutkan ini di laporan.
- **Keamanan artifact.** File `.joblib` bisa mengeksekusi kode saat dimuat — hanya muat artifact yang dibuat sendiri, dan verifikasi hash.
- **Tanpa PII di fitur.** Jangan jadikan nama orang, email, atau nomor telepon sebagai fitur model; gunakan ID ter-hash atau statistik agregat.

---

## 11. Checklist Demonstrasi

1. Tunjukkan tabel sumber data + jumlah baris + distribusi label.
2. Tunjukkan baseline aturan dan metriknya.
3. Tunjukkan model terlatih, hyperparameter, dan metrik pembanding (tabel + confusion matrix).
4. Panggil endpoint langsung (`curl`/Postman) → tunjukkan JSON respons.
5. Tunjukkan hasilnya di UI (badge risiko / rekomendasi / label catatan).
6. Demonstrasikan **fallback**: matikan artifact, tunjukkan sistem tetap berjalan.
7. Tutup dengan keterbatasan dan rencana retraining.

---

## 12. Referensi

- Wilie et al. (2020). *IndoNLU: Benchmark and Resources for Evaluating Indonesian Natural Language Understanding* — dasar IndoBERT (`indobenchmark/indobert-base-p2`).
- Koto & Rahmaningtyas (2017). *InSet: Lexicon and Sentiment Analysis for Indonesian*.
- Reimers & Gurevych (2019). *Sentence-BERT*; model multibahasa `paraphrase-multilingual-MiniLM-L12-v2`, `multilingual-e5-small`.
- Ke et al. (2017). *LightGBM: A Highly Efficient Gradient Boosting Decision Tree*.
- Chen & Guestrin (2016). *XGBoost: A Scalable Tree Boosting System*.
- Lundberg & Lee (2017). *A Unified Approach to Interpreting Model Predictions* (SHAP).
- Taylor & Letham (2018). *Forecasting at Scale* (Prophet).
- Tan & Le (2019). *EfficientNet*; Howard et al. (2019). *MobileNetV3*.
- Radford et al. (2021). *CLIP: Learning Transferable Visual Models From Natural Language Supervision*.
- Du et al. (2020). *PP-OCR: A Practical Ultra Lightweight OCR System*.
- Agrawal & Srikant (1994). *Fast Algorithms for Mining Association Rules* (Apriori).
- Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi.

---

*Dokumen ini adalah rekomendasi teknis, bukan spesifikasi final. Setiap model yang dipilih tetap harus melalui evaluasi pada data aktual sebelum dipakai.*
