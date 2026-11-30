# Contributing Guide

Terima kasih telah berkontribusi pada pengembangan **WEB-BKMM**.

Dokumen ini menjelaskan standar kontribusi, penggunaan Git, penamaan commit, dan prosedur Pull Request agar pengembangan proyek dapat berjalan secara terstruktur.

## 1. Project Branch

Repository menggunakan empat branch utama:

| Branch | Fungsi |
|---|---|
| `main` | Menyimpan versi stabil proyek |
| `develop` | Branch integrasi pengembangan |
| `fix` | Menangani perbaikan bug |
| `test` | Menangani pengujian dan eksperimen |

**Ketentuan:**
- Jangan melakukan perubahan langsung pada `main`.
- Gunakan `develop` sebagai branch integrasi utama.
- Perubahan dari `fix` dan `test` harus ditinjau sebelum digabungkan ke `develop`.
- Perubahan yang sudah stabil dapat diajukan dari `develop` menuju `main`.
- Hindari melakukan force push pada branch bersama.

## 2. Development Workflow

Sebelum mulai bekerja:

```bash
git switch develop
git pull origin develop
```

Jika mengerjakan perbaikan bug:

```bash
git switch fix
git pull origin fix
```

Jika mengerjakan pengujian:

```bash
git switch test
git pull origin test
```

Setelah melakukan perubahan:

```bash
git status
git add .
git commit -m "fix: correct booking validation"
git push origin fix
```

Sesuaikan branch dan jenis commit dengan pekerjaan yang dilakukan.

## 3. Commit Convention

Gunakan format Conventional Commits:

```text
<type>: <description>
```

Jenis commit yang digunakan:

| Type | Penggunaan |
|---|---|
| `feat` | Menambahkan fitur baru |
| `fix` | Memperbaiki bug |
| `docs` | Mengubah dokumentasi |
| `style` | Perubahan format atau tampilan tanpa mengubah logika |
| `refactor` | Merapikan struktur kode |
| `test` | Menambahkan atau memperbaiki pengujian |
| `chore` | Konfigurasi dan pemeliharaan proyek |

Contoh:

```bash
git commit -m "feat: add costume rental feature"
git commit -m "fix: resolve booking validation"
git commit -m "docs: update project documentation"
git commit -m "chore: update dependencies"
```

Gunakan deskripsi commit yang singkat, jelas, dan menggambarkan perubahan.

## 4. Pull Request Guidelines

Setiap perubahan yang akan digabungkan ke branch lain harus melalui Pull Request.

Ketentuan:
1. Pastikan perubahan sudah diuji.
2. Pastikan tidak terdapat konflik yang belum diselesaikan.
3. Berikan judul Pull Request yang jelas.
4. Jelaskan perubahan yang dilakukan.
5. Sertakan informasi pengujian.
6. Tunggu pemeriksaan anggota tim sebelum melakukan merge.

Alur penggabungan:

```text
fix  ──────┐
           ├──> develop ───> main
test ──────┘
```

## 5. Code Guidelines

- Gunakan penamaan variabel dan fungsi yang deskriptif.
- Ikuti konvensi penulisan Python dan Django.
- Hindari duplikasi kode yang tidak diperlukan.
- Jangan mengunggah file rahasia seperti `.env`.
- Jangan mengunggah virtual environment.
- Pastikan aplikasi dapat dijalankan sebelum mengajukan Pull Request.

## 6. Reporting Issues

Jika menemukan bug atau memiliki usulan fitur:
- Gunakan GitHub Issues.
- Berikan judul yang spesifik.
- Jelaskan masalah atau kebutuhan.
- Sertakan langkah reproduksi jika melaporkan bug.

## 7. Final Notes

Seluruh anggota tim diharapkan mengikuti pedoman ini untuk menjaga konsistensi, kualitas kode, dan keteraturan pengembangan WEB-BKMM.

Terima kasih telah berkontribusi.