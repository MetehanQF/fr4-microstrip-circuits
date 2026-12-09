"""Kayipli mikroserit hat modeli (ABCD, Zin) ve olcum okuma yardimcilari; olcum_uydurma.py bunu kullanir."""
import math, sys, json
from pathlib import Path
import numpy as np


C0, MU0, SIG, TAND, H = 2.99792458e8, 4e-7 * math.pi, 5.8e7, 0.02, 1.6e-3
Z0P = 50.0


def read_s2p(p):
    rows = []
    for ln in p.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln[0] in "!#":
            continue
        rows.append([float(x) for x in ln.split()])
    a = np.array(rows)
    f = a[:, 0] * 1e9
    S = {}
    for i, k in enumerate(("S11", "S21", "S12", "S22")):
        S[k] = a[:, 1 + 2 * i] + 1j * a[:, 2 + 2 * i]
    return f, S


def ms(W, er):
    u = W / H
    ee = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 / u)
    if u <= 1:
        z0 = 60 / math.sqrt(ee) * math.log(8 / u + u / 4)
    else:
        z0 = 120 * math.pi / (math.sqrt(ee) * (u + 1.393 + 0.667 * math.log(u + 1.444)))
    return z0, ee


def line(f, W, er=4.7):
    w = 2 * np.pi * f
    z0, ee = ms(W, er)
    ad = w / C0 * er * (ee - 1) * TAND / (2 * math.sqrt(ee) * (er - 1))
    ac = np.sqrt(w * MU0 / (2 * SIG)) / (z0 * W)
    Zs = 2 * ac * z0 + 1j * w * z0 * math.sqrt(ee) / C0
    Yp = 2 * ad / z0 + 1j * w * math.sqrt(ee) / (z0 * C0)
    return np.sqrt(Zs * Yp), np.sqrt(Zs / Yp), z0, ee


def s2(f, W, l, er=4.7, Ls=0.0):
    g, zc, _, _ = line(f, W, er)
    A = np.cosh(g * l); B = zc * np.sinh(g * l); C = np.sinh(g * l) / zc; Dd = A
    Z = 1j * 2 * np.pi * f * Ls                       # her uca seri L
    A2 = A + Z * C; B2 = (A + Z * C) * Z + B + Z * Dd; D2 = C * Z + Dd
    den = A2 + B2 / Z0P + C * Z0P + D2
    return (A2 + B2 / Z0P - C * Z0P - D2) / den, 2 / den


def zin(f, W, l, ZL, er=4.7):
    g, zc, _, _ = line(f, W, er)
    t = np.tanh(g * l)
    if ZL is None:
        return zc / t
    return zc * (ZL + zc * t) / (zc + ZL * t)


def g2z(G):
    return Z0P * (1 + G) / (1 - G)


def ext(y, x, kind, lo=20e6, hi=1.5e9, k=3):
    """Yumusatilmis egride yerel tepe/cukur (olcum gurultusu icin)."""
    s = np.convolve(y, np.ones(k) / k, mode="same")
    m = (x >= lo) & (x <= hi)
    out = []
    for i in range(1, len(s) - 1):
        if not m[i]:
            continue
        if kind == "max" and s[i] > s[i - 1] and s[i] >= s[i + 1]:
            out.append(i)
        if kind == "min" and s[i] < s[i - 1] and s[i] <= s[i + 1]:
            out.append(i)
    return out


def db(x):
    return 20 * np.log10(np.abs(x))


def at(f, y, fx):
    return np.interp(fx, f, y)




