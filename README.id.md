# skill-picker

[English](README.md)

**Punya terlalu banyak skill untuk diingat? Tulis apa yang ingin Anda kerjakan. Skill Claude Code ini mencari yang tepat, membaca isinya untuk memastikan cocok, lalu menjalankannya.**

**Memilih skill yang tepat 40 dari 40 kali, dibanding 26 dari 40 tanpa skill ini**, dalam uji dengan 173 skill terpasang yang sebagian deskripsinya menyesatkan. Soalnya kami buat sendiri, jadi baca juga [cara mengukurnya](README.md#results).

```bash
npx skills add Alwi96/skill-picker -g -a claude-code
```

Buka sesi Claude Code baru, lalu ketik `/skill-picker` dan tugas Anda.

## Yang bisa diminta

| Anda ketik | Hasilnya |
|---|---|
| `/skill-picker buatkan 3 judul untuk video kopi` | Skill terbaik, spesifikasi, rencana singkat, lalu hasil jadinya |
| `/skill-picker rapikan CSV ini, rekomendasikan saja` | Satu pilihan, maksimal dua alternatif, dan perintah siap salin |
| `/skill-picker cek skill hyperframes` | Asal, lisensi, skrip, hook, dan risikonya |
| `/skill-picker cek update` | Skill terpasang dibandingkan dengan GitHub, tanpa memasang apa pun |
| `/skill-picker ada yang lebih bagus di GitHub untuk bikin invoice?` | Tabel pembanding skill Anda dengan yang ada di GitHub, lengkap dengan persentase kecocokan dan alasannya |
| `/skill-picker audit proyek ini` | Teknologi mana yang sudah dan belum punya skill |

## Cara memilihnya

1. Menentukan hasil yang Anda inginkan, bukan sekadar mencocokkan kata.
2. Menyaring sampai lima skill, termasuk satu yang tidak langsung terpikir.
3. Membaca isi tiap kandidat. Skill gugur kalau kemampuannya kurang dari yang dijanjikan, atau diam-diam butuh layanan berbayar, API key, atau login.
4. Menjalankan yang terbaik, atau beberapa skill berurutan kalau satu tidak cukup.

Kalau tidak ada yang cocok, ia bilang begitu dan mengerjakan tugasnya tanpa skill.

Persentase dihitung dari empat hal: mengerjakan tugasnya (50), siap pakai tanpa key atau biaya (20), aman (15), dan terawat (15). Ini perkiraan setelah membaca isi skill, bukan hasil uji.

**Data Anda tetap di komputer Anda.** Tidak ada yang dikirim ke pembuat skill ini. Hanya fitur pembanding yang memakai internet, dan yang dikirim cuma beberapa kata pencarian umum. Skripnya menolak apa pun yang mirip key, email, nomor telepon, link, alamat file, atau nama pengguna komputer Anda. Nama orang atau perusahaan tidak bisa dikenali otomatis, jadi Claude diminta untuk tidak menyertakannya.

Hasil uji lengkap, batasannya, kebutuhan, dan pengaturan keamanan ada di [README bahasa Inggris](README.md#results).

Gratis, berlisensi MIT, dan tidak butuh API key. Kalau pilihannya salah, [laporkan di Issues](https://github.com/Alwi96/skill-picker/issues). Boleh dalam bahasa Indonesia.
