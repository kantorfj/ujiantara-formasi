"""Cocokkan formasi 2026 dengan ringkasan seleksi 2024 (skrip/data2024.json).

Hasilnya array `d24` sejajar dengan `r` di formasi.json. Tiap elemen 0 (tidak ada data) atau
[tingkat, rasio, skd_aman, kuota, peserta, n, catatan]:
  tingkat 1 = formasi yang sama (jabatan + jenis + lokasi mirip + pendidikan beririsan)
  tingkat 2 = gabungan jabatan yang sama di instansi sumber (lokasi berubah sejak 2024)
  rasio     = peserta SKD / kuota (dipakai situs untuk label Longgar/Sedang/Ketat)
  skd_aman  = nilai SKD terendah yang masih lolos ke SKB (tingkat 2: nilai tengahnya)
"""
import json, re, collections, statistics

# instansi 2026 -> sumber data 2024
PETA = {"Kementerian Kesehatan": "kemenkes", "Kementerian Kehutanan": "klhk", "Kementerian Agama": "kemenag",
        "Kejaksaan Republik Indonesia": "kejaksaan", "Badan Pemeriksa Keuangan": "bpk",
        "Badan Pengawasan Keuangan dan Pembangunan": "bpkp", "Mahkamah Agung RI": "ma", "Kementerian Pertanian": "kementan",
        "Kementerian Keuangan": "kemenkeu", "Badan Intelijen Negara": "bin", "Badan Pusat Statistik": "bps",
        "Kementerian Kelautan dan Perikanan": "kkp", "Kementerian Koperasi": "kemenkop"}
CATATAN = {"klhk": "gabungan KLHK (sebelum dipecah)", "kemenkop": "Kemenkop UKM", "kementan": "sebagian formasi Kementan"}
STOP = {"DAN", "LINGKUNGAN", "HIDUP", "KEMENTERIAN", "DIREKTORAT", "JENDERAL", "BALAI", "BAGIAN", "KANTOR", "PUSAT", "UNIT"}


def nj(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", (s or "").upper())).strip()


def tok_lok(s):
    seg = [nj(x) for x in (s or "").split("|")]
    ok = lambda w: (len(w) > 2 or w.isdigit() or re.fullmatch(r"[IVX]+", w)) and w not in STOP
    return set(w for x in seg[1:] for w in x.split() if ok(w)) or set(w for x in seg for w in x.split() if ok(w))


def jenis_norm(j):
    j = (j or "").upper()
    return "PUTRA/PUTRI PAPUA" if "PAPUA" in j else j


def ringkas(xs, tingkat):
    kuota = sum(x["kuota"] or 0 for x in xs)
    pes = [x["peserta"] for x in xs if x["peserta"] is not None]
    rasio = round(sum(pes) / kuota, 1) if pes and len(pes) == len(xs) and kuota else None
    am = [x["skd"] for x in xs if x["skd"]]
    aman = (min(am) if tingkat == 1 else int(statistics.median(am))) if am else None
    if rasio is None and not aman:
        return 0
    return [tingkat, rasio, aman, kuota, sum(pes) if rasio is not None else None, len(xs), CATATAN.get(xs[0]["src"], "")]


def tambah_d24(hasil, path):
    M = json.load(open(path, encoding="utf-8"))
    idx = collections.defaultdict(list)
    for src, jab, lok, jen, pend, kuota, pes, skd, lulus in M["data"]:
        idx[(src, nj(jab))].append(dict(src=src, lok=tok_lok(lok), jenis=jenis_norm(jen), pend=set(pend), kuota=kuota, peserta=pes, skd=skd))
    K = hasil["kamus"]
    out = []
    for row in hasil["r"]:
        src = PETA.get(K["instansi"][row[1]])
        cands = idx.get((src, nj(K["jabatan"][row[2]])), []) if src else []
        if not cands:
            out.append(0)
            continue
        jen = K["jenis"][row[3]].upper()
        tl = tok_lok(K["lokasi"][row[5]])
        pend = {nj(K["pend"][p]) for p in row[7]}
        best = None
        for c in cands:
            if c["jenis"] != jen:
                continue
            j = len(tl & c["lok"]) / len(tl | c["lok"]) if tl and c["lok"] else 0
            s = j if (len(tl ^ c["lok"]) <= 2 or j >= 0.75) else 0
            po = len(pend & c["pend"]) / len(pend) if pend and c["pend"] else 0.5
            if s >= 0.6 and po > 0 and (best is None or s + 0.5 * po > best[0]):
                best = (s + 0.5 * po, c)
        out.append(ringkas([best[1]], 1) if best else ringkas(cands, 2))
    hasil["d24"] = out
    hasil["d24_info"] = {"keterangan": "Persaingan seleksi CPNS 2024, diolah dari pengumuman resmi hasil SKD/integrasi instansi.",
                         "ada": sum(1 for x in out if x)}
    return hasil
