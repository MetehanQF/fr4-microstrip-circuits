"""VNA olcum dosyalarini okur (Touchstone .s1p/.s2p veya CSV).

Dosyalar measurements/ klasorune su adlarla konur (uzanti .s1p, .s2p ya da .csv):
    C1_50ohm  C2_75ohm  C3_35ohm   -> 2 port (S11, S21, S12, S22)
    C4_QWT    C5_Short  C6_Open    -> 1 port (S11)
Baska bir klasor icin EEE453_MEAS_DIR ortam degiskeni kullanilabilir.

CSV bicimi: ilk satir baslik. Frekans sutunu adinda "freq" ya da "hz" gecmeli
(MHz/GHz baslikta yaziyorsa ona gore olceklenir, yoksa Hz kabul edilir). Her
S-parametresi icin su ciftlerden biri: S11_re/S11_im, S11_dB/S11_deg,
S11_mag/S11_deg. Ayrac virgul ya da noktali virgul; noktali virgulde ondalik
virgul kabul edilir.
"""
import csv
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MEAS_DIR = Path(os.environ.get("EEE453_MEAS_DIR", HERE / "measurements"))
CIRCUITS = {"C1_50ohm": 2, "C2_75ohm": 2, "C3_35ohm": 2,
            "C4_QWT": 1, "C5_Short": 1, "C6_Open": 1}
UNITS = {"HZ": 1.0, "KHZ": 1e3, "MHZ": 1e6, "GHZ": 1e9}
NAMES = {1: ["S11"], 2: ["S11", "S21", "S12", "S22"]}   # Touchstone v1 2-port sirasi


def _pair(a, b, fmt):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if fmt == "RI":
        return a + 1j * b
    mag = 10 ** (a / 20) if fmt == "DB" else a
    return mag * np.exp(1j * np.radians(b))


def read_touchstone(path, nports):
    unit, fmt, r0 = 1e9, "MA", 50.0          # Touchstone varsayilanlari
    nums = []
    for line in Path(path).read_text(errors="replace").splitlines():
        line = line.split("!")[0].strip()
        if not line:
            continue
        if line.startswith("#"):
            tok = iter(line[1:].upper().split())
            for t in tok:
                if t in UNITS:
                    unit = UNITS[t]
                elif t in ("RI", "MA", "DB"):
                    fmt = t
                elif t == "R":
                    r0 = float(next(tok))
                elif t != "S":
                    raise ValueError(f"{path}: yalnizca S-parametre dosyasi desteklenir ({t})")
            continue
        nums.extend(float(v) for v in line.split())
    k = 1 + 2 * nports * nports
    if not nums or len(nums) % k:
        raise ValueError(f"{path}: {nports}-port veri satirlari eksik ya da bozuk")
    d = np.array(nums).reshape(-1, k)
    out = {"f": d[:, 0] * unit, "R0": r0}
    for i, name in enumerate(NAMES[nports]):
        out[name] = _pair(d[:, 1 + 2 * i], d[:, 2 + 2 * i], fmt)
    return out


def read_csv(path, nports):
    text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    delim = ";" if text.splitlines()[0].count(";") > text.splitlines()[0].count(",") else ","
    rows = list(csv.reader(text.splitlines(), delimiter=delim))
    head = [h.strip().lower() for h in rows[0]]
    data = [[float(v.replace(",", ".")) if delim == ";" else float(v) for v in r]
            for r in rows[1:] if r and any(c.strip() for c in r)]
    data = np.array(data)

    fcol = next((i for i, h in enumerate(head) if "freq" in h or "hz" in h), None)
    if fcol is None:
        raise ValueError(f"{path}: frekans sutunu bulunamadi")
    scale = 1e9 if "ghz" in head[fcol] else 1e6 if "mhz" in head[fcol] else 1.0
    out = {"f": data[:, fcol] * scale, "R0": 50.0}

    def col(name, keys):
        for i, h in enumerate(head):
            if name in h.replace("(", "").replace(")", "") and any(k in h for k in keys):
                return i
        return None

    for name in NAMES[nports]:
        n = name.lower()
        for a_keys, b_keys, fmt in ((("re",), ("im",), "RI"),
                                    (("db", "log"), ("deg", "ang", "phase"), "DB"),
                                    (("mag", "lin"), ("deg", "ang", "phase"), "MA")):
            a, b = col(n, a_keys), col(n, b_keys)
            if a is not None and b is not None:
                out[name] = _pair(data[:, a], data[:, b], fmt)
                break
        else:
            if name == "S11" or name == "S21":
                raise ValueError(f"{path}: {name} sutunlari bulunamadi (bkz. olcum.py basligi)")
    return out


def load(key):
    """Olcumu dondurur ya da dosya yoksa None. Sifir olan S12/S22 (tek yonlu
    VNA, ornegin NanoVNA) atilir."""
    nports = CIRCUITS[key]
    # tek portlu devreler iki portlu VNA'dan .s2p olarak da gelebilir (yalniz S11 kullanilir)
    for ext in (f".s{nports}p", ".s2p", ".csv"):
        path = MEAS_DIR / f"{key}{ext}"
        if path.exists():
            if ext == ".csv":
                d = read_csv(path, nports)
            else:
                d = read_touchstone(path, int(ext[2]))
                if nports == 1:
                    for name in ("S21", "S12", "S22"):
                        d.pop(name, None)
            for name in ("S12", "S22"):
                # sifir ya da frekansla hic degismeyen (yer tutucu) degerler olculmemistir
                if name in d and np.all(np.abs(d[name] - d[name][0]) < 1e-12):
                    del d[name]
            order = np.argsort(d["f"])
            for k_, v in d.items():
                if isinstance(v, np.ndarray):
                    d[k_] = v[order]
            d["file"] = path.name
            return d
    return None


def swr(gamma):
    g = np.minimum(np.abs(gamma), 0.999999)
    return (1 + g) / (1 - g)


def zin(gamma, r0=50.0):
    return r0 * (1 + gamma) / (1 - gamma)


def _extrema(f, y, kind):
    s = 1 if kind == "max" else -1
    idx = [i for i in range(1, len(y) - 1)
           if s * y[i] > s * y[i - 1] and s * y[i] >= s * y[i + 1]]
    return [float(f[i] / 1e6) for i in idx]


def metrics(key, d):
    """Rapordaki Tablo III icin olculen ozet degerler (10 MHz - 1.5 GHz)."""
    band = (d["f"] >= 9.9e6) & (d["f"] <= 1.5e9)   # 9.994 MHz noktasi dahil
    f = d["f"][band]
    m = {"file": d["file"], "points": int(band.sum()),
         "f_lo": float(f.min() / 1e6), "f_hi": float(f.max() / 1e6)}
    s11 = d["S11"][band]
    if key in ("C1_50ohm", "C2_75ohm", "C3_35ohm"):
        s21 = d["S21"][band]
        m["s11max"] = float(np.abs(s11).max())
        m["s21_end_dB"] = float(20 * np.log10(abs(s21[-1])))
        m["has_reverse"] = "S12" in d and "S22" in d
        # |S11| cukurlari (-15 dB'den derin olanlar)
        s11db = 20 * np.log10(np.abs(s11))
        sm = np.convolve(s11db, np.ones(3) / 3, mode="same")
        m["nulls"] = [float(f[i] / 1e6) for i in range(5, len(f) - 5)
                      if sm[i] < sm[i - 1] and sm[i] <= sm[i + 1] and s11db[i] < -15]
        if "S12" in d:
            m["dS21S12_dB"] = float(np.max(np.abs(20 * np.log10(np.abs(s21))
                                                  - 20 * np.log10(np.abs(d["S12"][band])))))
    elif key == "C4_QWT":
        s = swr(s11)
        m["swr_min"] = float(s.min())
        m["f_swr_min"] = float(f[s.argmin()] / 1e6)
        m["swr_625"] = float(np.interp(625e6, f, s))
    else:
        z = np.abs(zin(s11, d["R0"]))
        # gurultuye karsi hafif yumusatma (5 nokta), sadece tepe/cukur yeri icin
        zs = np.convolve(np.log(z), np.ones(5) / 5, mode="same")
        # bant kenarindaki (ilk/son 5 nokta) sahte tepe/cukurlar atilir
        ic = slice(5, len(f) - 5)
        m["peaks"] = _extrema(f[ic], zs[ic], "max")
        m["valleys"] = _extrema(f[ic], zs[ic], "min")
    return m


def available():
    return {k: d for k in CIRCUITS if (d := load(k)) is not None}


if __name__ == "__main__":
    print("Olcum klasoru:", MEAS_DIR)
    for k in CIRCUITS:
        try:
            d = load(k)
        except ValueError as e:
            print(f"  {k}: HATA - {e}")
            continue
        if d is None:
            print(f"  {k}: dosya yok")
        else:
            params = [n for n in ("S11", "S21", "S12", "S22") if n in d]
            print(f"  {k}: {d['file']}, {len(d['f'])} nokta, "
                  f"{d['f'].min()/1e6:.1f}-{d['f'].max()/1e6:.1f} MHz, {', '.join(params)}")
