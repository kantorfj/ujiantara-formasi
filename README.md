# ujiantara-formasi

Mengambil daftar formasi CPNS dari API publik SSCASN BKN tiap 30 menit, lalu menyimpannya di `docs/` untuk halaman
**Cari Formasi** di ujiantara.com/cpns/formasi/.

- `docs/formasi.json` – data ringkas yang dibaca halaman. Tidak ditimpa kalau pengambilan gagal.
- `docs/status.json` – hasil percobaan terakhir (dibaca Admin UJIANTARA untuk notifikasi gagal).
- `skrip/koreksi.json` – tambahan nama tempat ke provinsi (misalnya nama taman nasional). Boleh ditambah.
- `skrip/wilayah.json` – daftar provinsi dan kabupaten/kota (Kepmendagri 300.2.2-2138/2025) dari
  github.com/cahyadsn/wilayah, lisensi MIT (lihat `skrip/LISENSI_wilayah_cahyadsn.txt`).

Pengaturan sekali saja: **Settings → Pages → Build and deployment → Source: Deploy from a branch → `main` / `/docs`**.
Menjalankan manual: tab **Actions → Ambil formasi SSCASN → Run workflow**.

UJIANTARA bukan situs resmi BKN. Formasi final dan pendaftaran hanya di https://sscasn.bkn.go.id.
