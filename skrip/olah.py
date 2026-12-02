"""Olah data formasi SSCASN (API publik) menjadi berkas ringkas untuk halaman Cari Formasi UJIANTARA."""
import json, re, sys, collections

JENJANG = [("SLTA", r"^(SLTA|SMA|SMK|SMU|SUPM|SPP|MADRASAH|MA )"), ("D-III", r"^(D-III|AKADEMI)"), ("D-IV", r"^D-IV"),
           ("S-1", r"^S-1"), ("S-2", r"^S-2"), ("S-3", r"^S-3"), ("Profesi", r"^(PROFESI|DOKTER|NERS|SPESIALIS|SUBSPESIALIS)")]
SYARAT = {  # penanda syarat tambahan (dicari di teks persyaratan)
    "bahasa": r"TOEFL|IELTS|TOEIC|BAHASA ASING|SERTIFIKAT BAHASA",
    "nikah": r"BELUM PERNAH MENIKAH|BELUM MENIKAH|TIDAK PERNAH MENIKAH",
    "keahlian": r"SERTIFIKAT KOMPETENSI|BASIC SAFETY|\bBST\b|ANKAPIN|ATKAPIN|SCRB|RATING DEK|BELA DIRI|SERTIFIKAT KEAHLIAN|SERTIFIKAT KETERAMPILAN",
    "skck": r"\bSKCK\b|CATATAN KEPOLISIAN",
    "fisik": r"TINGGI BADAN|BODY MASS|\bBMI\b|BUTA WARNA",
}
BIT = {k: 1 << i for i, k in enumerate(list(SYARAT) + ["str"])}


def wilayah(path):
    rows = list(json.load(open(path, encoding="utf-8"))["wilayah"].items())
    prov = {k: v for k, v in rows if "." not in k}
    kab = {k: v for k, v in rows if k.count(".") == 1}
    kota, umum = {}, {}
    for k, v in kab.items():
        nama = re.sub(r"^(KABUPATEN|KAB\.|KOTA ADMINISTRASI|KOTA ADM\.|KOTA)\s+", "", v.upper()).strip()
        p = prov[k.split(".")[0]]
        (kota if v.upper().startswith("KOTA") else umum).setdefault(nama, set()).add(p)
    for nama, ps in kota.items():
        umum.setdefault(nama, set()).update(ps)
    for v in prov.values():
        umum.setdefault(v.upper(), set()).add(v)
    return kota, umum


def pemeta(path, koreksi):
    kota, umum = wilayah(path)
    semua = {p for ps in umum.values() for p in ps}
    for k, v in json.load(open(koreksi, encoding="utf-8")).items():
        if k.startswith("_"):
            continue
        assert set(v) <= semua, (k, set(v) - semua)
        umum.setdefault(k, set()).update(v)
    rx_kota = re.compile(r"\bKOTA\s+(" + "|".join(re.escape(k) for k in sorted(kota, key=len, reverse=True)) + r")\b")
    rx = re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(umum, key=len, reverse=True) if len(k) >= 4) + r")\b")
    cache = {}

    def peta(lok):
        if lok in cache:
            return cache[lok]
        L = lok.upper()
        hasil = set()
        for m in rx_kota.findall(L):
            hasil |= kota[m]
        sisa = rx_kota.sub(" ", L)
        for m in rx.findall(sisa):
            hasil |= umum[m]
        cache[lok] = sorted(hasil)
        return cache[lok]
    return peta


def jenjang(item):
    for j, r in JENJANG:
        if re.match(r, item):
            return j
    return "Lainnya"


def olah(events, formasi, wil, koreksi, diambil):
    peta = pemeta(wil, koreksi)
    D = collections.defaultdict(dict)

    def idx(kind, v):
        d = D[kind]
        if v not in d:
            d[v] = len(d)
        return d[v]
    rows = []
    for x in formasi:
        items = [s.strip() for s in (x.get("nama_pendidikan") or "").split("|") if s.strip()]
        teks_syarat = " ".join((p.get("nama") or "") for p in x.get("persyaratan") or []).upper()
        flag = sum(b for k, b in BIT.items() if k != "str" and re.search(SYARAT[k], teks_syarat))
        if str(x.get("is_butuh_str")) == "1" or "SURAT TANDA REGIST" in teks_syarat:
            flag |= BIT["str"]
        syr = tuple(idx("syarat", json.dumps([p.get("nama"), p.get("mandatory"), p.get("jenis_formasi_nama")], ensure_ascii=False))
                    for p in x.get("persyaratan") or [])
        rows.append([
            idx("event", x.get("nama_event") or ""), idx("instansi", x.get("instansi") or ""), idx("jabatan", x.get("nama_jabatan") or ""),
            idx("jenis", x.get("jenis_formasi") or ""), int(x.get("jumlah") or 0), idx("lokasi", x.get("lokasi_formasi") or ""),
            [idx("prov", p) for p in peta(x.get("lokasi_formasi") or "")], [idx("pend", s) for s in items],
            x.get("usia_min"), x.get("usia_max"), x.get("penghasilan_min") or 0, x.get("penghasilan_max") or 0,
            flag, idx("set", json.dumps(syr)), idx("desk", x.get("jobdesc") or ""), 1 if str(x.get("is_butuh_str")) == "1" else 0])
    kamus = {k: list(v) for k, v in D.items()}
    kamus["set"] = [json.loads(s) for s in kamus.get("set", [])]
    kamus["syarat"] = [json.loads(s) for s in kamus.get("syarat", [])]
    kamus["pendJ"] = [jenjang(s) for s in kamus.get("pend", [])]
    return {"v": 1, "diambil": diambil, "kolom": ["event", "instansi", "jabatan", "jenis", "jumlah", "lokasi", "prov", "pend", "usia_min", "usia_max",
            "gaji_min", "gaji_max", "flag", "set", "desk", "str"], "bit": BIT, "events": events, "kamus": kamus, "r": rows,
            "total": len(rows), "kebutuhan": sum(r[4] for r in rows)}
