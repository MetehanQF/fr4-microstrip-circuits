"""Rapor icin Smith chart cizimleri (ZY chart, hocanin yontemiyle) ve kucuk hesap tablolari.

Cikti (ayni klasor): smith_lc.svg, smith_stub_A.svg, smith_stub_B.svg, hesap.json
"""
import json
import math
from pathlib import Path

import numpy as np
import matplotlib
import matplotlib.pyplot as plt

matplotlib.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none"})
HERE = Path(__file__).resolve().parent
Z0, RL = 50.0, 240.0
zL = RL / Z0
GL = (zL - 1) / (zL + 1)

ZGRID = "#a99bd6"; YGRID = "#e9b3d2"; RIM = "#3b2a63"
C1 = "#6a1fb0"; C2 = "#d6337a"; C3 = "#0f8f80"; GREY = "#8a8399"


def g_of_z(z):
    return (z - 1) / (z + 1)


def circle_pts(cx, cy, r, n=720):
    t = np.linspace(0, 2 * np.pi, n)
    return cx + r * np.cos(t), cy + r * np.sin(t)


def clip(x, y):
    m = x * x + y * y <= 1.0005
    x = np.where(m, x, np.nan); y = np.where(m, y, np.nan)
    return x, y


def smith(ax, title):
    rs = [0.2, 0.5, 1, 2, 5]
    xs = [0.2, 0.5, 1, 2, 5]
    for mirror, col, lw in ((1, ZGRID, 0.8), (-1, YGRID, 0.8)):
        for r in rs:
            x, y = circle_pts(r / (1 + r), 0, 1 / (1 + r))
            ax.plot(mirror * x, y, color=col, lw=lw, zorder=1)
        for xv in xs:
            for s in (1, -1):
                x, y = circle_pts(1, s / xv, 1 / xv)
                x, y = clip(x, y)
                ax.plot(mirror * x, y, color=col, lw=lw, zorder=1)
    ax.plot([-1, 1], [0, 0], color=ZGRID, lw=0.8, zorder=1)
    x, y = circle_pts(0, 0, 1)
    ax.plot(x, y, color=RIM, lw=1.6, zorder=2)
    for r in rs:                                    # direnc etiketleri
        ax.text((r - 1) / (r + 1), 0.015, f"{r:g}", fontsize=7, color="#6d5fa8", ha="center", va="bottom")
    ax.text(1.03, 0, "∞", fontsize=11, color=RIM, va="center")
    ax.text(-1.03, 0, "0", fontsize=9, color=RIM, va="center", ha="right")
    for xv in (0.5, 1, 2):                          # reaktans etiketleri (cevrede)
        for s in (1, -1):
            g = g_of_z(1j * s * xv)
            ax.text(1.07 * g.real, 1.07 * g.imag, f"{'+' if s > 0 else '−'}j{xv:g}", fontsize=7,
                    color="#6d5fa8", ha="center", va="center")
    ax.set_title(title, fontsize=12.5, color=RIM, fontweight="bold", pad=10)
    ax.set_xlim(-1.22, 1.22); ax.set_ylim(-1.18, 1.18); ax.set_aspect("equal"); ax.axis("off")
    ax.text(-1.2, -1.16, "mor ızgara: empedans (z)   ·   pembe ızgara: admitans (y)", fontsize=7.5, color=GREY)


def arrow_path(ax, gx, gy, col, lw=2.6, label=None):
    ax.plot(gx, gy, color=col, lw=lw, zorder=5, solid_capstyle="round")
    k = int(len(gx) * 0.55)
    ax.annotate("", (gx[k + 1], gy[k + 1]), (gx[k - 1], gy[k - 1]),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, mutation_scale=16), zorder=6)


def dot(ax, g, col, txt, dx, dy, ha="left"):
    ax.plot(g.real, g.imag, "o", ms=8, color=col, mec="white", mew=1.5, zorder=7)
    ax.annotate(txt, (g.real, g.imag), (g.real + dx, g.imag + dy), fontsize=9.3, color=col, ha=ha,
                fontweight="bold", zorder=8,
                bbox=dict(fc="white", ec=col, lw=0.8, boxstyle="round,pad=0.3", alpha=0.95),
                arrowprops=dict(arrowstyle="-", color=col, lw=0.8))


hesap = {}

# ------------------------------------------------------------------ LC, 100 MHz
w = 2 * math.pi * 100e6
Q = math.sqrt(zL - 1)
b = Q / zL                                   # normalize paralel suseptans
xL = Q                                       # normalize seri reaktans
C = b / (Z0 * w); L = xL * Z0 / w
hesap["lc"] = dict(Q=Q, yL=1 / zL, b=b, x=xL, C_pF=C * 1e12, L_nH=L * 1e9)
fig, ax = plt.subplots(figsize=(6.6, 6.6))
smith(ax, "LC eşleme, 100 MHz (seri L + paralel C)")
yv = 1 / zL + 1j * np.linspace(0, b, 300)                 # paralel C: sabit g dairesi
g1 = g_of_z(1 / yv)
arrow_path(ax, g1.real, g1.imag, C1)
z2 = 1 / (1 / zL + 1j * b)
zv = z2 + 1j * np.linspace(0, xL, 300)                   # seri L: r = 1 dairesi
g2 = g_of_z(zv)
arrow_path(ax, g2.real, g2.imag, C2)
x, y = circle_pts(-1 / zL / (1 + 1 / zL), 0, 1 / (1 + 1 / zL))     # g = 0.21 dairesi
ax.plot(-x * 1, y, color=C1, lw=0.9, ls=(0, (4, 3)), alpha=0.55, zorder=3) if False else None
dot(ax, GL + 0j, RIM, f"yük: zL = {zL:.1f}\nyL = {1/zL:.2f}", -0.05, 0.42, ha="right")
dot(ax, g_of_z(z2), C1, f"paralel C sonrası\ny = 0.21 + j{b:.2f}\nz = 1 − j{xL:.2f}", 0.1, -0.35)
dot(ax, 0j, C2, "merkez: z = 1\n(50 Ω, eşleşti)", -0.62, 0.3, ha="right")
ax.text(0.72, -0.30, f"① paralel C\n+j{b:.2f}\n(sabit g)", color=C1, fontsize=9.5, fontweight="bold",
        bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
ax.text(-0.62, -0.62, f"② seri L\n+j{xL:.2f}\n(r = 1 dairesi)", color=C2, fontsize=9.5, fontweight="bold",
        bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
fig.savefig(HERE / "smith_lc.svg", bbox_inches="tight", facecolor="white")
plt.close(fig)


# ------------------------------------------------------------------ STUB, 600 MHz
def stub_chart(fname, d_lam, l_lam, sign, title, wrong=False):
    fig, ax = plt.subplots(figsize=(6.6, 6.6))
    smith(ax, title)
    x, y = circle_pts(0, 0, abs(GL))                     # sabit SWR dairesi
    ax.plot(x, y, color=GREY, lw=1.2, ls=(0, (5, 3)), zorder=3)
    x, y = circle_pts(-0.5, 0, 0.5)                      # g = 1 dairesi
    ax.plot(x, y, color=C3, lw=1.4, zorder=3, alpha=0.8)
    ax.text(-0.98, 0.36, "g = 1 dairesi", color=C3, fontsize=8.5, fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
    ax.text(0.62, 0.70, f"SWR = {zL:.1f} dairesi\n(|Γ| = {abs(GL):.3f})", color=GREY, fontsize=8,
            bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
    # yukten kaynaga: saat yonunde 2*beta*d
    ph = np.linspace(0, 4 * math.pi * d_lam, 400)
    gd = GL * np.exp(-1j * ph)
    arrow_path(ax, gd.real, gd.imag, C1)
    yd = (1 / zL + 1j * math.tan(2 * math.pi * d_lam)) / (1 + 1j * (1 / zL) * math.tan(2 * math.pi * d_lam))
    # stub: g = 1 dairesi uzerinde merkeze
    bs = np.linspace(yd.imag, 0, 300)
    gs = g_of_z(1 / (1 + 1j * bs))
    arrow_path(ax, gs.real, gs.imag, C2)
    # acik stub: cevrede, acik devre noktasindan (Gamma = 1) saat yonunde 2*beta*l
    pl = np.linspace(0, 4 * math.pi * l_lam, 300)
    gr = 0.965 * np.exp(-1j * pl)
    ax.plot(gr.real, gr.imag, color=C3, lw=3.2, zorder=4, alpha=0.9)
    k = len(pl) - 3
    ax.annotate("", (gr.real[-1], gr.imag[-1]), (gr.real[k], gr.imag[k]),
                arrowprops=dict(arrowstyle="-|>", color=C3, lw=2.4, mutation_scale=15), zorder=6)
    end = np.exp(-1j * 4 * math.pi * l_lam)
    dot(ax, GL + 0j, RIM, f"yük: zL = {zL:.1f}\n(admitans yL = {1/zL:.2f})", 0.0, 0.45, ha="center")
    sgn = "+" if yd.imag > 0 else "−"
    dot(ax, g_of_z(1 / yd), C1, f"d = {d_lam:.3f}λ noktası\ny = 1 {sgn} j{abs(yd.imag):.2f}",
        0.12 if g_of_z(1 / yd).imag < 0 else 0.12, -0.32 if g_of_z(1 / yd).imag < 0 else 0.3)
    dot(ax, 0j, C2, "merkez: y = 1\n(50 Ω, eşleşti)", 0.32, 0.05)
    ax.plot(1, 0, "s", ms=8, color=C3, mec="white", zorder=7)
    ax.text(1.04, -0.12, "açık\nuç", color=C3, fontsize=8, fontweight="bold")
    ax.plot(end.real * 0.965, end.imag * 0.965, "o", ms=7, color=C3, mec="white", zorder=7)
    bst = math.tan(2 * math.pi * l_lam)
    ax.annotate(f"açık stub, l = {l_lam:.3f}λ\nstub admitansı: {'+' if bst > 0 else '−'}j{abs(bst):.2f}",
                (end.real * 0.965, end.imag * 0.965), (-1.2, -0.98 if end.imag < 0 else 0.66),
                fontsize=9, color=C3, fontweight="bold",
                bbox=dict(fc="white", ec=C3, lw=0.8, boxstyle="round,pad=0.3"),
                arrowprops=dict(arrowstyle="-", color=C3, lw=0.8), zorder=8)
    ax.text(-1.2, 1.1, f"① yükten kaynağa d = {d_lam:.3f}λ (saat yönünde)", color=C1, fontsize=9, fontweight="bold")
    ax.text(-1.2, 1.02, f"② stub {'+' if bst > 0 else '−'}j{abs(bst):.2f} ekler → merkeze", color=C2,
            fontsize=9, fontweight="bold")
    if wrong:
        bw = np.linspace(yd.imag, yd.imag * 2, 200)          # hocanin 0.168 lambda stub'i
        gw = g_of_z(1 / (1 + 1j * bw))
        ax.plot(gw.real, gw.imag, color=GREY, lw=1.8, ls=(0, (3, 2)), zorder=4)
        ax.annotate("0.168λ stub +j1.75 ekleseydi:\ny = 1 + j3.5 → merkezden uzaklaşır",
                    (gw.real[-1], gw.imag[-1]), (-1.18, -1.02), fontsize=8, color=GREY,
                    arrowprops=dict(arrowstyle="-", color=GREY, lw=0.7))
    fig.savefig(HERE / fname, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return yd


ydA = stub_chart("smith_stub_A.svg", 0.3181, 0.1668, 1, "Seçenek A: d = 0.318λ, kısa stub (600 MHz)")
ydB = stub_chart("smith_stub_B.svg", 0.1819, 0.3332, -1, "Seçenek B: d = 0.182λ, uzun stub (600 MHz)", wrong=True)
lam = 2.99792458e8 / (600e6 * math.sqrt(3.5212))
hesap["stub"] = dict(lam_mm=lam * 1e3, t=math.sqrt(zL), yA=[ydA.real, ydA.imag], yB=[ydB.real, ydB.imag],
                     bZ0=(RL - Z0) / math.sqrt(RL * Z0))

# ------------------------------------------------------------------ LC: sarim hassasiyeti
def swr(Lh, Cf, f):
    w = 2 * np.pi * f
    zin = 1j * w * Lh + 1 / (1j * w * Cf + 1 / RL)
    g = np.abs((zin - Z0) / (zin + Z0)); return (1 + g) / (1 - g)


fr = np.linspace(50e6, 160e6, 11001)
sens = []
for Cp, Ln in ((12.7, 156.7), (13.3, 152.5)):
    for k, lab in ((0.81, "−½ tur (≈ ×0.81)"), (1.0, "hedef"), (1.21, "+½ tur (≈ ×1.21)")):
        s = swr(Ln * k * 1e-9, Cp * 1e-12, fr); i = int(np.argmin(s))
        sens.append(dict(C=Cp, L=round(Ln * k, 1), tur=lab, fmin=round(fr[i] / 1e6, 1),
                         swrmin=round(float(s[i]), 3), swr100=round(float(swr(Ln * k * 1e-9, Cp * 1e-12, np.array([100e6]))[0]), 2)))
hesap["sens"] = sens
# Artifact yayini DOCTYPE'li SVG kabul etmiyor: matplotlib'in ekledigi DOCTYPE satirini sil
import re
for svg in HERE.glob("smith_*.svg"):
    svg.write_text(re.sub(r"<!DOCTYPE[^>]*>\s*", "", svg.read_text(encoding="utf-8")), encoding="utf-8")
(HERE / "hesap.json").write_text(json.dumps(hesap, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(hesap, indent=1, ensure_ascii=False))
