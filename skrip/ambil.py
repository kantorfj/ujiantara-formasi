"""Ambil daftar formasi dari API publik SSCASN, olah, lalu simpan ke docs/ (disajikan GitHub Pages).

Aturan:
- Kalau pengambilan gagal atau datanya tidak wajar, docs/formasi.json TIDAK ditimpa (data lama tetap dipakai).
- Hasil setiap percobaan dicatat di docs/status.json (dibaca Admin UJIANTARA).
- Skrip selalu keluar dengan kode 0 supaya GitHub tidak mengirim email kegagalan.
"""
import gzip, hashlib, json, os, re, sys, time, urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(__file__))
from olah import olah
from cocok2024 import tambah_d24

API = "https://api-rekrutmen.bkn.go.id/portal/api"
POLA_EVENT = re.compile(os.environ.get("POLA_EVENT", r"casn nasional"), re.I)   # seleksi yang diambil
BATAS_TURUN = 0.7          # jumlah formasi tidak boleh anjlok lebih dari 30% dibanding data terakhir
WIB = timezone(timedelta(hours=7))
DIR = os.path.dirname(__file__)
DOCS = os.path.join(DIR, "..", "docs")
F_DATA, F_STATUS = os.path.join(DOCS, "formasi.json"), os.path.join(DOCS, "status.json")


def get(url, coba=3):
    for i in range(coba):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "UJIANTARA-formasi/1.0 (+https://ujiantara.com/cpns/formasi/)",
                                                       "Accept": "application/json", "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=120) as r:
                b = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    b = gzip.decompress(b)
                d = json.loads(b)
            if not isinstance(d, dict) or d.get("error") is not False or not isinstance(d.get("data"), list):
                raise ValueError("format respons tidak dikenal: " + str(d)[:200])
            return d["data"]
        except Exception as e:
            if i == coba - 1:
                raise
            time.sleep(10 * (i + 1))


def baca(path, bawaan):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return bawaan


def main():
    sekarang = datetime.now(WIB).isoformat(timespec="seconds")
    st = baca(F_STATUS, {})
    lama = baca(F_DATA, None)
    try:
        events = [{"id": e["event_id"], "nama": e["nama_event"]} for e in get(API + "/event") if e.get("event_id") and POLA_EVENT.search(e.get("nama_event") or "")]
        if not events:
            raise ValueError("seleksi yang cocok dengan pola tidak ditemukan di daftar event")
        formasi = []
        for e in events:
            formasi += get(API + "/spf/" + e["id"])
        if not formasi:
            raise ValueError("data formasi kosong")
        if lama and lama.get("total") and len(formasi) < BATAS_TURUN * lama["total"]:
            raise ValueError(f"jumlah formasi turun tajam: {len(formasi)} dari sebelumnya {lama['total']}")
        hasil = olah(events, formasi, os.path.join(DIR, "wilayah.json"), os.path.join(DIR, "koreksi.json"), sekarang)
        try:  # data persaingan 2024; kalau gagal, formasi tetap jalan tanpa d24
            tambah_d24(hasil, os.path.join(DIR, "data2024.json"))
        except Exception as e:
            print("Data 2024 dilewati:", e)
        # tulis hanya kalau isinya berubah (waktu ambil tidak dihitung)
        sidik = hashlib.sha256(json.dumps({**hasil, "diambil": ""}, sort_keys=True).encode()).hexdigest()
        berubah = sidik != st.get("sidik")
        if berubah:
            tmp = F_DATA + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(hasil, f, ensure_ascii=False, separators=(",", ":"))
            os.replace(tmp, F_DATA)
        st.update({"ok": True, "terakhir_coba": sekarang, "terakhir_berhasil": sekarang, "gagal_beruntun": 0, "pesan": "",
                   "total": hasil["total"], "kebutuhan": hasil["kebutuhan"], "sidik": sidik,
                   "data_berubah_terakhir": sekarang if berubah else st.get("data_berubah_terakhir", sekarang)})
        print("Berhasil:", hasil["total"], "formasi", "(berubah)" if berubah else "(sama)")
    except Exception as e:
        st.update({"ok": False, "terakhir_coba": sekarang, "gagal_beruntun": int(st.get("gagal_beruntun", 0)) + 1, "pesan": str(e)[:300]})
        print("Gagal, data lama tetap dipakai:", e)
    os.makedirs(DOCS, exist_ok=True)
    with open(F_STATUS, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # jangan sampai workflow merah
        print("Kesalahan tak terduga:", e)
    sys.exit(0)
