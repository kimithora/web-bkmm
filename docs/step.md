# Panduan Lengkap Git dan GitHub untuk Kerja Kelompok

Panduan ini menggunakan repository **WEB-BKMM**:

`https://github.com/kimithora/web-bkmm.git`

Kita akan menggunakan empat branch yang sudah tersedia:

| Branch    | Fungsi                             |
| --------- | ---------------------------------- |
| `main`    | Kode utama yang sudah stabil       |
| `develop` | Pengembangan fitur gabungan        |
| `fix`     | Perbaikan bug atau kesalahan       |
| `test`    | Pengujian kode sebelum digabungkan |

Panduan ini menggunakan **Git Bash atau terminal PowerShell di VS Code pada Windows**.

## 1. Memahami konsep dasar Git

Sebelum menjalankan perintah, pahami beberapa istilah berikut.

| Istilah           | Pengertian                                                                 |
| ----------------- | -------------------------------------------------------------------------- |
| Repository (Repo) | Tempat penyimpanan seluruh kode proyek                                     |
| Clone             | Mengunduh repository dari GitHub ke komputer                               |
| Pull              | Mengambil perubahan dari GitHub sekaligus menggabungkannya ke branch lokal |
| Fetch             | Mengambil informasi perubahan dari GitHub tanpa menggabungkannya           |
| Add               | Memasukkan perubahan ke staging area                                       |
| Commit            | Menyimpan perubahan ke riwayat Git lokal                                   |
| Push              | Mengirim commit lokal ke GitHub                                            |
| Branch            | Cabang pengembangan kode                                                   |
| Merge             | Menggabungkan perubahan dari satu branch ke branch lain                    |
| Origin            | Nama alias untuk repository GitHub                                         |
| HEAD              | Penanda posisi commit atau branch yang sedang aktif                        |

### Memahami alur kerja Git

| Tahap                         | Keterangan                                 | Arah / perintah berikutnya |
| ----------------------------- | ------------------------------------------ | -------------------------- |
| Working Directory             | Tempat kamu mengedit file proyek           | `git add .`                |
| Staging Area                  | Perubahan yang disiapkan untuk commit      | `git commit -m "pesan"`    |
| Local Repository              | Commit tersimpan di komputer               | `git push`                 |
| Remote Repository (GitHub)    | Perubahan tersedia di repository online    | —                          |

Ingat: `add` → `commit` → `push` adalah tiga proses yang berbeda. Melakukan commit belum berarti perubahan sudah terkirim ke GitHub.

## 2. Clone repository dari GitHub

**Clone** digunakan ketika kamu pertama kali ingin mengambil proyek dari GitHub ke komputer.

Misalnya, kamu ingin menyimpan proyek di folder:

`C:\Users\hp\OneDrive\PEMRO 1\TUBES PEMRO`

Buka terminal PowerShell, kemudian jalankan:

```
cd "C:\Users\hp\OneDrive\PEMRO 1\TUBES PEMRO"
```

Lalu jalankan:

```
git clone https://github.com/kimithora/web-bkmm.git
```

Setelah selesai, masuk ke folder proyek:

```
cd web-bkmm
```

Buka proyek menggunakan VS Code:

```
code .
```

**Apa yang dilakukan Git ketika clone?**

1. Mengunduh seluruh riwayat dan file repository.
2. Membuat repository lokal di komputer.
3. Membuat remote bernama `origin`.
4. Mengatur branch lokal awal sesuai branch default repository (umumnya `main`).

Periksa repository:

```
git remote -v
```

Contoh hasil:

```
origin  https://github.com/kimithora/web-bkmm.git (fetch)
origin  https://github.com/kimithora/web-bkmm.git (push)
```

Artinya, komputer kamu sudah terhubung dengan repository GitHub tersebut.

## 3. Melihat branch yang tersedia

Karena branch `main`, `develop`, `fix`, dan `test` sudah dibuat, kita perlu memeriksa keberadaannya.

Jalankan:

```
git branch
```

Perintah ini hanya menampilkan branch lokal.

Untuk melihat seluruh branch lokal dan remote:

```
git branch -a
```

Contoh:

```
* main
  remotes/origin/main
  remotes/origin/develop
  remotes/origin/fix
  remotes/origin/test
```

Keterangan:

- `main`: branch lokal.
- `origin/main`: branch main yang berada di GitHub.
- `origin/develop`: branch develop yang berada di GitHub.
- `origin/fix`: branch fix yang berada di GitHub.
- `origin/test`: branch test yang berada di GitHub.

Tanda `*` menunjukkan branch yang sedang aktif.

**Penting:** Branch remote seperti `origin/develop` tidak otomatis berarti kamu sudah mempunyai branch lokal `develop`.

Untuk membuat branch lokal yang mengikuti branch remote:

```
git switch --track origin/develop
```

Untuk branch lainnya:

```
git switch --track origin/fix
```

```
git switch --track origin/test
```

Lakukan seperlunya. Jangan menjalankan ketiganya secara berurutan tanpa berpindah kembali jika tujuanmu hanya menggunakan satu branch.

## 4. Cara berpindah branch

Untuk berpindah dari satu branch ke branch lainnya, gunakan:

```
git switch nama-branch
```

Contoh berpindah ke `develop`:

```
git switch develop
```

Berpindah ke `main`:

```
git switch main
```

Berpindah ke `fix`:

```
git switch fix
```

Berpindah ke `test`:

```
git switch test
```

Untuk memastikan branch yang sedang aktif:

```
git branch
```

Atau:

```
git status
```



> **Tips:** Biasakan memeriksa branch aktif sebelum mengedit, commit, atau push. Kesalahan branch merupakan salah satu masalah yang sering terjadi ketika bekerja dalam tim.



## 5. Cara menggunakan Git Pull

**Pull** digunakan untuk mengambil perubahan terbaru dari GitHub dan menggabungkannya ke branch lokal yang sedang aktif.

Misalnya, teman kamu sudah melakukan perubahan pada branch `main`, kemudian kamu ingin mengambil perubahan tersebut.

Pertama, pastikan berada di branch `main`:

```
git switch main
```

Kemudian:

```
git pull origin main
```

Penjelasan:

| Bagian     | Fungsi                                |
| ---------- | ------------------------------------- |
| `git pull` | Mengambil dan menggabungkan perubahan |
| `origin`   | Repository GitHub                     |
| `main`     | Branch yang ingin diambil             |

### Contoh penggunaan pada branch lain

Mengambil perubahan `develop`:

```
git switch develop
git pull origin develop
```

Mengambil perubahan `fix`:

```
git switch fix
git pull origin fix
```

Mengambil perubahan `test`:

```
git switch test
git pull origin test
```

**Perlu dipahami:** Pull pada `develop` tidak otomatis memperbarui `main`. Setiap branch memiliki riwayat perubahan masing-masing.

## 6. Cara Git Add, Commit, dan Push ke Main

Misalnya kamu melakukan perubahan konfigurasi Django, kemudian ingin mengirimkannya langsung ke branch `main`.

Ikuti tahapan berikut.

**Langkah 1 — Pastikan berada di main**

```
git switch main
```

**Langkah 2 — Ambil perubahan terbaru**

```
git pull origin main
```

**Langkah 3 — Periksa perubahan**

```
git status
```

**Langkah 4 — Masukkan perubahan ke staging area**

```
git add .
```

Keterangan:

- `git add .` memasukkan seluruh perubahan yang terdeteksi di direktori proyek.
- Jika hanya ingin menambahkan satu file, gunakan `git add nama_file`.

**Langkah 5 — Buat commit**

```
git commit -m "feat: configure initial Django project"
```

Commit message sebaiknya menjelaskan perubahan yang dilakukan.

**Langkah 6 — Kirim ke GitHub**

```
git push origin main
```

> **Selesai:** Perubahan lokal sekarang sudah dikirim ke branch `main` di GitHub.

> **Catatan:** Lakukan push langsung ke `main` hanya jika kamu memiliki izin dan prosedur tim mengizinkannya. Jika tidak, ajukan perubahan melalui Pull Request.

### Rangkaian perintah lengkap

```
git switch main
git pull origin main
git status
git add .
git commit -m "feat: configure initial Django project"
git push origin main
```

## 7. Cara Git Push ke Branch Develop

Misalnya kamu mendapatkan tugas membuat sistem autentikasi atau halaman dashboard. Sebaiknya pekerjaan tersebut dilakukan di branch `develop`, bukan langsung di `main`.

**Langkah 1 — Pindah ke develop**

```
git switch develop
```

**Langkah 2 — Ambil perubahan terbaru**

```
git pull origin develop
```

**Langkah 3 — Edit file proyek**

Misalnya kamu membuat:

```
backend/
├── accounts/
├── config/
└── manage.py
```

**Langkah 4 — Tambahkan perubahan**

```
git add .
```

**Langkah 5 — Commit**

```
git commit -m "feat: add accounts application"
```

**Langkah 6 — Push ke develop**

```
git push origin develop
```

Perintah `git push origin develop` akan mengirim commit ke branch `develop`, bukan `main`.

### Rangkaian lengkap

```
git switch develop
git pull origin develop
git add .
git commit -m "feat: add accounts application"
git push origin develop
```

## 8. Cara Git Push ke Branch Fix

Branch `fix` digunakan untuk memperbaiki bug atau kesalahan pada proyek.

Contohnya:

- Memperbaiki kesalahan konfigurasi Django.
- Memperbaiki error pada halaman login.
- Memperbaiki kesalahan validasi formulir.
- Memperbaiki bug pada API.

Langkah-langkahnya:

```
git switch fix
git pull origin fix
git status
git add .
git commit -m "fix: resolve login validation error"
git push origin fix
```

Perubahan tersebut akan dikirim ke branch `fix`.

## 9. Cara Git Push ke Branch Test

Branch `test` digunakan untuk melakukan pengujian terhadap kode atau fitur sebelum nantinya digabungkan ke branch pengembangan utama.

Contohnya:

- Menguji endpoint API.
- Menguji validasi login.
- Menguji fungsi booking.
- Menguji integrasi database.
- Memperbaiki pengujian yang gagal.

Langkah-langkah:

```
git switch test
git pull origin test
git status
git add .
git commit -m "test: add authentication test cases"
git push origin test
```

### Ringkasan push ke empat branch

| Branch    | Perintah push             |
| --------- | ------------------------- |
| `main`    | `git push origin main`    |
| `develop` | `git push origin develop` |
| `fix`     | `git push origin fix`     |
| `test`    | `git push origin test`    |

Ingat, perintah push harus sesuai dengan branch yang sedang kamu kerjakan.

## 10. Cara menggunakan Git Fetch

Ini bagian yang cukup penting karena `fetch` sering disalahartikan sebagai `pull`.

**Fetch** digunakan untuk mengambil informasi terbaru dari repository GitHub tanpa langsung menggabungkan perubahan tersebut ke branch lokal.

Misalnya, teman kamu sudah melakukan push ke GitHub. Kamu ingin mengetahui apakah ada perubahan terbaru tanpa langsung mengubah kode lokal.

Jalankan:

```
git fetch origin
```

Perintah ini akan memperbarui informasi branch remote, seperti `origin/main`, `origin/develop`, `origin/fix`, dan `origin/test`.

### Melihat perubahan setelah fetch

Jalankan:

```
git status
```

Untuk melihat daftar branch:

```
git branch -a
```

Untuk melihat commit terbaru dari GitHub:

```
git log origin/main --oneline -5
```

Untuk membandingkan branch lokal `main` dengan remote `origin/main`:

```
git diff main origin/main
```

### Perbedaan Fetch dan Pull

| Git Fetch                                            | Git Pull                                 |
| ---------------------------------------------------- | ---------------------------------------- |
| Mengambil informasi terbaru                          | Mengambil informasi terbaru              |
| Tidak langsung menggabungkan perubahan               | Menggabungkan perubahan ke branch lokal  |
| Lebih aman untuk memeriksa perubahan terlebih dahulu | Lebih praktis untuk memperbarui branch   |
| Bisa dilanjutkan dengan merge                        | Secara umum menjalankan fetch lalu merge |

Contoh:

```
git fetch origin
```

Setelah itu, kamu bisa memutuskan apakah perubahan dari GitHub akan digabungkan atau tidak.

## 11. Cara Merge Antar-Branch

Sekarang kita masuk ke bagian yang penting untuk kerja kelompok.

Misalnya:

- Kamu bekerja di branch `develop`.
- Teman kamu bekerja di branch `fix`.
- Setelah selesai, kalian ingin menggabungkan perubahan ke `main`.

Ada dua konsep yang harus dibedakan:

1. `origin/main` adalah branch remote yang berada di GitHub.
2. `main` adalah branch lokal yang berada di komputer.

Kita tidak mengedit `origin/main` secara langsung. Kita mengambil pembaruannya, menggabungkannya ke branch lokal, kemudian melakukan push.

### A. Menggabungkan `origin/main` → `develop`

Misalnya kamu sedang bekerja di `develop`, tetapi branch `main` di GitHub sudah mendapatkan perubahan terbaru.

Pertama, pindah ke develop:

```
git switch develop
```

Ambil informasi terbaru dari GitHub:

```
git fetch origin
```

Kemudian gabungkan perubahan dari `origin/main` ke `develop`:

```
git merge origin/main
```

Jika berhasil, branch `develop` sekarang memiliki perubahan dari `main` sekaligus perubahan sebelumnya di `develop`.

Selanjutnya, kirim hasil penggabungan ke GitHub:

```
git push origin develop
```

Rangkaian lengkap:

```
git switch develop
git fetch origin
git merge origin/main
git push origin develop
```

**Apa maksudnya?**

Kamu sedang memperbarui branch `develop` menggunakan perkembangan terbaru dari `main`. Kamu tidak sedang menggabungkan `develop` ke `main`.

### B. Menggabungkan `develop` → `main`

Jika fitur di `develop` sudah selesai dan sudah diuji, kamu dapat menggabungkannya ke `main`.

Pindah ke main:

```
git switch main
```

Ambil pembaruan terbaru:

```
git pull origin main
```

Gabungkan develop ke main lokal:

```
git merge develop
```

Kirim hasil penggabungan ke GitHub:

```
git push origin main
```

Rangkaian lengkap:

```
git switch main
git pull origin main
git merge develop
git push origin main
```

Hasilnya, perubahan yang sebelumnya berada di `develop` sekarang juga masuk ke `main`.

**Catatan kerja kelompok:** Untuk repository yang dikerjakan bersama, saya lebih menyarankan menggunakan Pull Request di GitHub daripada langsung melakukan push ke `main`. Dengan demikian, anggota tim dapat memeriksa kode sebelum perubahan digabungkan.

## 12. Cara Menggabungkan Branch Menggunakan Git Merge

Selain merge ke `main`, kamu juga bisa menggabungkan antarbranch.

Contoh arah penggabungan: dari branch sumber `fix` ke branch tujuan `develop` (`fix` → `develop`).

```
git switch develop
git pull origin develop
git merge fix
git push origin develop
```

Artinya:

1. Berpindah ke `develop`.
2. Memperbarui `develop` dari GitHub.
3. Menggabungkan isi branch `fix` ke `develop`.
4. Mengirim hasil penggabungan ke GitHub.

Contoh lainnya:

| Tujuan penggabungan | Perintah                                   |
| ------------------- | ------------------------------------------ |
| `fix` ke `develop`  | `git switch develop` lalu `git merge fix`  |
| `test` ke `develop` | `git switch develop` lalu `git merge test` |
| `develop` ke `main` | `git switch main` lalu `git merge develop` |
| `fix` ke `main`     | `git switch main` lalu `git merge fix`     |

Perlu diingat bahwa merge dilakukan saat kamu berada di branch tujuan. Jadi, untuk arah `fix` → `develop`, aktifkan `develop` terlebih dahulu. Perintah `git merge fix` kemudian mengambil perubahan dari branch lokal `fix` dan menggabungkannya ke `develop`.

## 13. Cara Mengatasi Merge Conflict

Merge conflict terjadi ketika Git tidak dapat menentukan perubahan mana yang harus digunakan secara otomatis.

Contohnya:

- Kamu mengubah `settings.py` pada branch `develop`.
- Teman kamu juga mengubah bagian yang sama pada branch `main`.
- Ketika dilakukan merge, Git menemukan perubahan yang bertentangan.

Biasanya muncul pesan:

```
CONFLICT (content): Merge conflict in config/settings.py
Automatic merge failed; fix conflicts and then commit the result.
```

### Langkah penyelesaian

**1. Buka file yang mengalami conflict.**

Contohnya `settings.py`.

Kamu akan menemukan format seperti:

```
<<<<<<< HEAD
DEBUG = True
=======
DEBUG = False
>>>>>>> origin/main
```

Keterangan:

- `<<<<<<< HEAD`: perubahan dari branch yang sedang aktif.
- `=======`: pemisah kedua perubahan.
- `>>>>>>> origin/main`: perubahan dari branch yang sedang digabungkan.

**2. Tentukan kode yang ingin dipertahankan.**

Misalnya hasil akhirnya:

```
DEBUG = True
```

Hapus semua penanda conflict.

**3. Tambahkan file yang sudah diperbaiki.**

```
git add config/settings.py
```

**4. Selesaikan merge dengan commit.**

```
git commit -m "fix: resolve merge conflict in settings"
```

**5. Push hasilnya.**

```
git push origin develop
```

Jika conflict terjadi saat merge ke `main`, sesuaikan branch tujuan dan perintah push-nya.

Jika ingin membatalkan proses merge yang sedang berlangsung:

```
git merge --abort
```

Perintah tersebut mengembalikan kondisi sebelum merge, selama proses merge masih dapat dibatalkan.

## 14. Alur Kerja Git yang Direkomendasikan untuk Tim WEB-BKMM

Untuk proyek kelompok, saya menyarankan pembagian fungsi branch seperti berikut.

| Branch    | Fungsi                        |
| --------- | ----------------------------- |
| `main`    | Kode utama dan stabil          |
| `develop` | Integrasi pengembangan fitur   |
| `fix`     | Perbaikan bug                  |
| `test`    | Pengujian fitur                |

Arah penggabungan yang disarankan: `fix` → `develop` dan `test` → `develop`, setelah perubahan diperiksa. Setelah fitur di `develop` stabil, ajukan `develop` → `main` melalui Pull Request.

### Contoh simulasi pekerjaan kelompok

Misalnya proyek WEB-BKMM memiliki tiga anggota.

| Anggota   | Tugas                            | Branch    |
| --------- | -------------------------------- | --------- |
| Anggota 1 | Konfigurasi Django dan integrasi | `develop` |
| Anggota 2 | Memperbaiki bug login            | `fix`     |
| Anggota 3 | Menguji endpoint API             | `test`    |

Alur kerjanya:

1. Anggota 1 mengerjakan konfigurasi Django di `develop`.
2. Anggota 2 memperbaiki bug di `fix`.
3. Anggota 3 menguji fitur di `test`.
4. Perubahan dari `fix` dan `test` diperiksa, kemudian digabungkan ke `develop`.
5. Setelah seluruh fitur berjalan dengan baik, `develop` diajukan untuk digabungkan ke `main`.

### Lebih baik menggunakan Pull Request

Untuk menggabungkan branch ke `main`, sebaiknya gunakan fitur Pull Request GitHub.

[Code Review Pull Request | Computer Systems Projects: Cloud Environments](https://images.openai.com/static-rsc-4/vyueLVn6ETXYPX3VI14aNHsu2SLpDLt3-eGlSK33yaTnpvlQuPXse0LEZuVwqKOfY6lvrHZM74-wbsDZDU-sV58a6auQEJ1dZIWsl6z_1DTi2Owqou6o_o78pRRW4yEJ9ae5zfdTxRZvPXER7QA7Plx9JZDE9nKZJxeRgK1YYNs?purpose=inline)

[seneca-ictoer.github.io](https://seneca-ictoer.github.io/CSP451/tutorials-github/code-review-pull-request?utm_source=chatgpt.com)

Tahapannya:

1. Push branch `develop` ke GitHub.
2. Buka repository WEB-BKMM.
3. Masuk ke menu **Pull requests**.
4. Klik **New pull request**.
5. Pilih:
   - Base: `main`
   - Compare: `develop`
6. Klik **Create pull request**.
7. Berikan deskripsi perubahan.
8. Minta anggota lain melakukan review.
9. Jika sudah disetujui, klik **Merge pull request**.

Dengan cara ini, perubahan tidak langsung masuk ke `main` tanpa pemeriksaan.

## 15. Kumpulan Perintah Git yang Wajib Dikuasai

Berikut rangkuman perintah yang bisa kamu jadikan contekan ketika mengerjakan WEB-BKMM.

| Perintah                  | Kegunaan                                  |
| ------------------------- | ----------------------------------------- |
| `git clone URL`           | Mengunduh repository                      |
| `git status`              | Memeriksa kondisi repository              |
| `git branch`              | Melihat branch lokal                      |
| `git branch -a`           | Melihat branch lokal dan remote           |
| `git switch main`         | Berpindah ke main                         |
| `git fetch origin`        | Mengambil informasi terbaru               |
| `git pull origin main`    | Memperbarui branch main                   |
| `git add .`               | Menambahkan seluruh perubahan ke staging  |
| `git commit -m "pesan"`   | Membuat commit                            |
| `git push origin main`    | Push ke main                              |
| `git push origin develop` | Push ke develop                           |
| `git push origin fix`     | Push ke fix                               |
| `git push origin test`    | Push ke test                              |
| `git merge develop`       | Menggabungkan develop ke branch aktif     |
| `git merge origin/main`   | Menggabungkan origin/main ke branch aktif |
| `git log --oneline`       | Melihat riwayat commit                    |
| `git diff`                | Melihat perbedaan perubahan               |
| `git remote -v`           | Melihat alamat repository remote          |

## 16. Checklist Sebelum Melakukan Push

Biasakan mengikuti urutan berikut setiap kali selesai mengerjakan tugas.

### Checklist sebelum push

- [ ] Memastikan berada di branch yang benar
- [ ] Mengambil perubahan terbaru dari GitHub
- [ ] Memeriksa perubahan dengan `git status`
- [ ] Memastikan tidak ada file sensitif yang ikut ditambahkan
- [ ] Menjalankan pengujian yang relevan
- [ ] Menambahkan perubahan menggunakan `git add`
- [ ] Membuat commit dengan pesan yang jelas
- [ ] Melakukan push ke branch yang sesuai

## 17. Hal-hal yang Harus Dihindari

Ada beberapa kesalahan umum ketika bekerja menggunakan Git:

1. **Jangan langsung push ke `main` setiap mengerjakan fitur.** Gunakan `develop` untuk integrasi pengembangan dan Pull Request untuk masuk ke `main`.
2. Jangan melakukan `git pull` ketika masih memiliki perubahan lokal yang belum disimpan tanpa memahami dampaknya. Commit atau simpan perubahan terlebih dahulu.
3. Jangan melakukan `git push --force` sembarangan karena dapat menimpa riwayat commit remote.
4. Jangan menggunakan `git add .` tanpa memeriksa apakah ada file rahasia seperti `.env`, password, atau database lokal yang ikut masuk.
5. Jangan menggabungkan branch tanpa memeriksa hasil pengujian.

## 18. Simulasi Paling Umum: Setiap Kali Mulai dan Selesai Mengerjakan Proyek

Ini pola yang paling praktis untuk dihafalkan.

### A. Ketika mulai mengerjakan tugas

```
git switch develop
git pull origin develop
```

### B. Setelah selesai mengerjakan tugas

```
git status
git add .
git commit -m "feat: add booking feature"
git push origin develop
```

### C. Ketika ingin memperbarui kode dari GitHub

Pastikan kamu berada di branch tujuan sebelum menjalankan `git merge`. Contoh berikut menggabungkan `origin/develop` ke branch lokal yang sedang aktif; untuk memperbarui `develop`, aktifkan `develop` terlebih dahulu.

```
git fetch origin
git merge origin/develop
```

### D. Ketika ingin memasukkan `develop` ke `main`

```
git switch main
git pull origin main
git merge develop
git push origin main
```

Bagian D merupakan alternatif merge langsung jika kamu memiliki izin dan tim menyetujui prosedur tersebut. Untuk kerja kelompok, Pull Request lebih direkomendasikan.

**Kesimpulan:** Kuasai terlebih dahulu `clone`, `switch`, `pull`, `add`, `commit`, dan `push`. Setelah itu, pelajari `fetch`, `merge`, dan Pull Request. Ketujuh konsep tersebut merupakan fondasi penting untuk kolaborasi pengembangan perangkat lunak menggunakan Git dan GitHub.