# skill-picker

> **English:** A free Claude Code skill that picks the best skill you already have for a task, shows its spec and a short plan, then runs it. It can also inspect a skill for risks and check GitHub for updates. Install it, then type `/skill-picker <your task>`. It replies in your language.

Punya banyak skill tetapi lupa mana yang harus dipakai? Tulis tugasnya, `skill-picker` yang memilih.

## Cara pakai

| Anda ketik | Hasilnya |
|---|---|
| `/skill-picker buatkan judul video kopi` | Memilih skill, menampilkan spesifikasi dan rencana, lalu mengerjakan |
| `/skill-picker rapikan CSV ini, rekomendasikan saja` | Hanya memberi rekomendasi |
| `/skill-picker cek skill hyperframes` | Memeriksa asal, lisensi, skrip, dan risikonya |
| `/skill-picker cek update` | Membandingkan skill terpasang dengan versi di GitHub |

## Pasang

```bash
npx skills add Alwi96/skill-picker -g -a claude-code
```

Atau salin folder ini ke `~/.claude/skills/skill-picker/`. Setelah itu buka sesi Claude Code baru.

## Kebutuhan

- Claude Code
- Python 3.8 atau lebih baru, hanya untuk memeriksa skill
- Node.js, hanya untuk mengecek pembaruan

Skill ini gratis, berlisensi MIT, dan tidak butuh API key. Pemakaian Claude tetap mengikuti paket Anda, dan skill lain yang dipilih bisa punya biaya sendiri.

## Keamanan dan privasi

- Skrip pemeriksa bekerja offline dan hanya membaca folder skill yang ditunjuk. Isi rahasia yang ditemukan tidak pernah ditampilkan, hanya nama file dan nomor barisnya.
- Tidak ada skill yang dipasang, diperbarui, atau dihapus tanpa persetujuan Anda.
- Cek pembaruan memakai `npx skills`, alat pihak ketiga yang mengirim telemetri. Matikan dengan variabel lingkungan `DISABLE_TELEMETRY=1`.

Aturan di dalam skill adalah instruksi untuk Claude, bukan kunci pengaman. Untuk memblokir file sensitif, tambahkan ini ke `~/.claude/settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Read(//**/.env)",
      "Read(~/.ssh/**)",
      "Read(~/.aws/**)"
    ]
  }
}
```

Aturan ini memblokir alat baca Claude dan perintah umum seperti `cat`. Skrip yang membuka file sendiri tidak ikut terblokir, jadi tetap periksa skill sebelum dipakai.

## Batasan

- Versi awal (`v0.1.0`), baru diuji di Windows. Laporkan masalah lewat Issues.
- Pemeriksaan mencari pola yang dikenal. Hasil bersih bukan jaminan aman, dan temuan belum tentu berbahaya.
- Repo besar dipindai sampai 2 MB. Sisanya dilaporkan sebagai `INCOMPLETE SCAN`.
- Skill yang disalin manual tidak punya catatan asal, jadi pembaruannya tidak bisa dicek.

## Pengembangan

```bash
python scripts/test_inspect_skill.py
```

## Lisensi

[MIT](LICENSE)
