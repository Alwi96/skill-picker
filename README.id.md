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
| `/skill-picker audit proyek ini` | Teknologi mana yang sudah dan belum punya skill |

## Cara memilihnya

1. Menentukan hasil yang Anda inginkan, bukan sekadar mencocokkan kata.
2. Menyaring sampai lima skill, termasuk satu yang tidak langsung terpikir.
3. Membaca isi tiap kandidat. Skill gugur kalau kemampuannya kurang dari yang dijanjikan, atau diam-diam butuh layanan berbayar, API key, atau login.
4. Menjalankan yang terbaik, atau beberapa skill berurutan kalau satu tidak cukup.

Kalau tidak ada yang cocok, ia bilang begitu dan mengerjakan tugasnya tanpa skill.

Hasil uji lengkap, batasannya, kebutuhan, dan pengaturan keamanan ada di [README bahasa Inggris](README.md#results).

Gratis, berlisensi MIT, dan tidak butuh API key. Kalau pilihannya salah, [laporkan di Issues](https://github.com/Alwi96/skill-picker/issues). Boleh dalam bahasa Indonesia.
