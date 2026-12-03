# ujiantara-formasi

Mengambil daftar formasi CPNS dari API publik SSCASN BKN tiap 30 menit, lalu menyimpannya di `docs/` untuk halaman
**Cari Formasi** di ujiantara.com/cpns/formasi/.

- `docs/formasi.json` – data ringkas yang dibaca halaman. Tidak ditimpa kalau pengambilan gagal.
- `docs/status.json` – hasil percobaan terakhir (dibaca Admin UJIANTARA untuk notifikasi gagal).
- `docs/pelamar.json` – jumlah pelamar dari infografis BKN, **diisi manual** tiap ada infografis baru. Format:
  `{"per": "2026-12-01T09:49:00+07:00", "sumber": "...", "total": {"pelamar": 0, "submit": 0}, "instansi": [{"nama": "Kementerian Kesehatan", "pelamar": 0, "submit": 0}]}`.
  Nama instansi harus sama dengan di SSCASN. `instansi` boleh kosong; halaman hanya menampilkan total.
- `skrip/data2024.json` – ringkasan hasil SKD/integrasi CPNS 2024 per formasi (angka saja, tanpa data pribadi), diolah dari
  pengumuman resmi instansi. `skrip/cocok2024.py` mencocokkannya ke formasi 2026 tiap pengambilan dan menaruh hasilnya
  di `formasi.json` (`d24`). Kalau langkah ini gagal, data formasi tetap diperbarui tanpa `d24`.
- `skrip/koreksi.json` – tambahan nama tempat ke provinsi (misalnya nama taman nasional). Boleh ditambah.
- `skrip/wilayah.json` – daftar provinsi dan kabupaten/kota (Kepmendagri 300.2.2-2138/2025) dari
  github.com/cahyadsn/wilayah, lisensi MIT (lihat `skrip/LISENSI_wilayah_cahyadsn.txt`).

Pengaturan sekali saja: **Settings → Pages → Build and deployment → Source: Deploy from a branch → `main` / `/docs`**.
Menjalankan manual: tab **Actions → Ambil formasi SSCASN → Run workflow**.

UJIANTARA bukan situs resmi BKN. Formasi final dan pendaftaran hanya di https://sscasn.bkn.go.id.
