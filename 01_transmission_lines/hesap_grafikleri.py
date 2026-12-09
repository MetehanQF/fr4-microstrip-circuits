"""EEE453 - Hesap (teori) sonuclari ve AWR simulasyonu ayni grafikte.

Model: ders notlarindaki (Pozar) quasi-static mikroserit formulleri,
kayipli hat (alfa_d + alfa_c), ABCD matrisi ile S-parametreleri.
AWR verisi: awr_results/*.csv (export_awr.ps1 ile uretilir).
Cikti: plots/*.png
"""
import csv
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
AWR = HERE / "awr_results"
OUT = HERE / "plots"
OUT.mkdir(exist_ok=True)

# Substrat (FR4, odev metni)
ER, H, TAND = 4.7, 1.6e-3, 0.02
SIGMA = 5.8e7                      # bakir iletkenligi (S/m)
C0, MU0 = 299_792_458.0, 4e-7 * math.pi
Z_REF = 50.0                       # olcum sistemi / port empedansi

f = np.logspace(math.log10(10e6), math.log10(1.5e9), 2001)
w = 2 * np.pi * f

# Renkler: miktar = renk, kaynak = cizgi stili (hesap duz, AWR kesikli)
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "font.size": 10, "legend.frameon": False,
    "lines.linewidth": 2,
})


def microstrip(W):
    """Z0 ve ε_e, ders notlarindaki quasi-static formuller (iletken kalinligi ihmal)."""
    u = W / H
    ee = (ER + 1) / 2 + (ER - 1) / 2 / math.sqrt(1 + 12 / u)
    if u <= 1:
        z0 = 60 / math.sqrt(ee) * math.log(8 / u + u / 4)
    else:
        z0 = 120 * math.pi / (math.sqrt(ee) * (u + 1.393 + 0.667 * math.log(u + 1.444)))
    return z0, ee


def gamma(W):
    """Kayipli hat: γ = √((R+jωL)(G+jωC)) ve kompleks Zc = √((R+jωL)/(G+jωC)).

    R ve G, Pozar'in α_c ve α_d ifadelerinden: R = 2·α_c·Z0, G = 2·α_d/Z0.
    """
    z0, ee = microstrip(W)
    k0 = w / C0
    alpha_d = k0 * ER * (ee - 1) * TAND / (2 * math.sqrt(ee) * (ER - 1))   # Np/m
    alpha_c = np.sqrt(w * MU0 / (2 * SIGMA)) / (z0 * W)                     # Np/m
    Lp, Cp = z0 * math.sqrt(ee) / C0, math.sqrt(ee) / (z0 * C0)              # H/m, F/m
    Zs = 2 * alpha_c * z0 + 1j * w * Lp
    Yp = 2 * alpha_d / z0 + 1j * w * Cp
    return np.sqrt(Zs * Yp), np.sqrt(Zs / Yp), ee


def line_s(W, L):
    """Iki portlu hattin S-parametreleri (50 Ω portlar arasinda)."""
    g, z0, _ = gamma(W)                 # z0: kompleks Zc
    A = D = np.cosh(g * L)
    B = z0 * np.sinh(g * L)
    C = np.sinh(g * L) / z0
    den = A + B / Z_REF + C * Z_REF + D
    s11 = (A + B / Z_REF - C * Z_REF - D) / den
    s22 = (-A + B / Z_REF - C * Z_REF + D) / den
    s21 = 2 / den
    s12 = 2 * (A * D - B * C) / den
    return s11, s21, s12, s22


def awr(name):
    path = AWR / f"{name}.csv"
    with path.open() as fh:
        rows = list(csv.DictReader(fh))
    return (np.array([float(r["f_Hz"]) for r in rows]),
            np.array([float(r["value"]) for r in rows]))


def mhz_axis(ax, log=True):
    ax.set_xlim(10, 1500)
    if log:
        ax.set_xscale("log")
        ax.set_xticks([10, 20, 50, 100, 200, 500, 1500])
        ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_xlabel("Frekans (MHz)")


# --------------------------------------------------------------------------
# #1-#3: S-parametreleri, log-log
LINES = [("C1_50ohm", "#1 · 50 Ω hat", 2.91e-3),
         ("C2_75ohm", "#2 · 75 Ω hat", 1.34e-3),
         ("C3_35ohm", "#3 · 35 Ω hat", 5.07e-3)]
L_LINE = 0.200

for key, title, W in LINES:
    s11, s21, s12, s22 = line_s(W, L_LINE)
    z0, ee = microstrip(W)              # gercek (kayipsiz) Z0, baslik icin
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
    fM = f / 1e6
    mark = dict(markevery=0.08, marker="o", ms=5, mfc="white", lw=0)

    for ax, (pa, pb), (ca, cb), lab in [
            (ax1, ("S_1_1", "S_2_2"), (s11, s22), ("|S11|", "|S22|")),
            (ax2, ("S_2_1", "S_1_2"), (s21, s12), ("|S21|", "|S12|"))]:
        ax.plot(fM, np.abs(ca), color=BLUE, label=f"{lab[0]} hesap")
        ax.plot(fM, np.abs(cb), color=BLUE, mec=BLUE, label=f"{lab[1]} hesap", **mark)
        fa, ya = awr(f"{key}_{pa}")
        fb, yb = awr(f"{key}_{pb}")
        ax.plot(fa / 1e6, ya, color=ORANGE, ls="--", label=f"{lab[0]} AWR")
        ax.plot(fb / 1e6, yb, color=ORANGE, mec=ORANGE, label=f"{lab[1]} AWR",
                **{**mark, "marker": "s", "markevery": (0.04, 0.08)})
        ax.set_yscale("log")
        mhz_axis(ax)
        ax.set_ylabel("Genlik (lineer, log ölçek)")
        ax.legend(loc="lower left" if ax is ax1 else "lower left", ncol=2, fontsize=9)
    ax1.set_title("Yansıma: |S11|, |S22|", loc="left", fontsize=10, color=INK2)
    ax2.set_title("İletim: |S21|, |S12|", loc="left", fontsize=10, color=INK2)
    ax2.set_ylim(0.8, 1.01)
    ax2.set_yticks([0.8, 0.85, 0.9, 0.95, 1.0])
    ax2.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax2.get_yaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
    fig.suptitle(f"{title}  —  W = {W*1e3:.2f} mm, L = {L_LINE*1e3:.0f} mm, "
                 f"hesap Z0 = {z0:.1f} Ω, ε_eff = {ee:.3f}", x=0.01, ha="left",
                 fontsize=12, fontweight="bold")
    fig.savefig(OUT / f"{key}_S.png", dpi=160)
    plt.close(fig)

# --------------------------------------------------------------------------
# #4: Ceyrek dalga trafo SWR
F0, ZL, W_Q = 625e6, 27.0, 4.73e-3
gq, z1, ee_q = gamma(W_Q)            # z1: kompleks Zc
L_Q_CALC = C0 / (4 * F0 * math.sqrt(ee_q))          # elle tasarim boyu
L_Q_AWR = 63.57e-3                                    # AWR'de ayarlanan (yapilacak) boy
t = np.tanh(gq * L_Q_CALC)
zin = z1 * (ZL + z1 * t) / (z1 + ZL * t)
gam = np.abs((zin - Z_REF) / (zin + Z_REF))
swr = (1 + gam) / (1 - gam)

fig, ax = plt.subplots(figsize=(9, 4.2), constrained_layout=True)
ax.plot(f / 1e6, swr, color=BLUE, label=f"Hesap (L = {L_Q_CALC*1e3:.2f} mm)")
fa, ya = awr("C4_QWT_VSWR_1")
ax.plot(fa / 1e6, ya, color=ORANGE, ls="--", label=f"AWR (L = {L_Q_AWR*1e3:.2f} mm)")
ax.axvline(F0 / 1e6, color=INK2, lw=1, ls=":")
ax.annotate(f"f0 = {F0/1e6:.0f} MHz", (F0 / 1e6, 1.75), xytext=(8, 0),
            textcoords="offset points", color=INK2, fontsize=9)
ax.axhline(ZL and Z_REF / ZL, color=GRID, lw=1)
ax.annotate("SWR = 50/27 = 1.85 (eşleşmesiz)", (1490, Z_REF / ZL), xytext=(0, 4),
            textcoords="offset points", ha="right", color=INK2, fontsize=9)
mhz_axis(ax, log=False)
ax.set_ylim(1, 2)
ax.set_ylabel("SWR")
ax.legend(loc="lower right")
fig.suptitle(f"#4 · λ/4 trafo  —  27 Ω → 50 Ω, Z1 = √(50·27) = {math.sqrt(50*27):.2f} Ω, "
             f"W = {W_Q*1e3:.2f} mm", x=0.01, ha="left", fontsize=12, fontweight="bold")
fig.savefig(OUT / "C4_QWT_SWR.png", dpi=160)
plt.close(fig)

# --------------------------------------------------------------------------
# #5 / #6: Kisa ve acik devre hatlarin giris empedansi
W50 = 2.91e-3
g50, z50, ee50 = gamma(W50)
STUBS = [("C5_Short", "#5 · Kısa devre hat", 0.105, z50 * np.tanh(g50 * 0.105),
          "Zin = Z0·tanh(γl)"),
         ("C6_Open", "#6 · Açık devre hat", 0.100, z50 / np.tanh(g50 * 0.100),
          "Zin = Z0·coth(γl) (ideal açık uç)")]

for key, title, L, zin, formula in STUBS:
    fig, (axm, axp) = plt.subplots(2, 1, figsize=(9, 6.4), sharex=True,
                                   constrained_layout=True)
    fa, ma = awr(f"{key}_Z_1_1")
    _, pa = awr(f"{key}_Ang_Z_1_1")
    axm.plot(f / 1e6, np.abs(zin), color=BLUE, label="Hesap")
    axm.plot(fa / 1e6, ma, color=ORANGE, ls="--", label="AWR")
    axm.set_yscale("log")
    axm.set_ylabel("|Zin| (Ω)")
    axm.legend(loc="upper right")
    axp.plot(f / 1e6, np.degrees(np.angle(zin)), color=BLUE, label="Hesap")
    axp.plot(fa / 1e6, np.degrees(pa), color=ORANGE, ls="--", label="AWR")
    axp.set_ylim(-100, 100)
    axp.set_yticks([-90, -45, 0, 45, 90])
    axp.set_ylabel("∠Zin (derece)")
    mhz_axis(axp, log=False)
    # λ/4 katlari (rezonanslar) - hesap modeli
    Leff = L
    fq = C0 / (4 * Leff * math.sqrt(ee50))
    for n in range(1, 5):
        if n * fq < 1.5e9:
            for ax in (axm, axp):
                ax.axvline(n * fq / 1e6, color=GRID, lw=1, zorder=0)
            axm.annotate(f"{n}λ/4\n{n*fq/1e6:.0f} MHz", (n * fq / 1e6, axm.get_ylim()[0]),
                         xytext=(4, 4), textcoords="offset points", color=INK2, fontsize=8)
    fig.suptitle(f"{title}  —  Z0 = 50 Ω, L = {L*1e3:.0f} mm, W = {W50*1e3:.2f} mm",
                 x=0.01, ha="left", fontsize=12, fontweight="bold")
    axm.set_title(formula, loc="left", fontsize=10, color=INK2)
    fig.savefig(OUT / f"{key}_Zin.png", dpi=160)
    plt.close(fig)

# --------------------------------------------------------------------------
# Ozet
print(f"50 Ω: Z0={microstrip(W50)[0]:.2f}, ee={ee50:.3f}")
print(f"λ/4 trafo: Z1={microstrip(W_Q)[0]:.2f} Ω, ee={ee_q:.3f}, L_hesap={L_Q_CALC*1e3:.2f} mm, "
      f"SWR(f0)={np.interp(F0, f, swr):.4f}, min SWR={swr.min():.4f} @ {f[swr.argmin()]/1e6:.1f} MHz")
for key, _, W in LINES:
    s11, s21, _, _ = line_s(W, L_LINE)
    print(f"{key}: max|S11|={np.abs(s11).max():.4f}, |S21|@1.5GHz={abs(s21[-1]):.4f}")
for key, _, L, zin, _ in STUBS:
    print(f"{key}: |Zin| max={np.abs(zin).max():.1f} Ω @ {f[np.abs(zin).argmax()]/1e6:.0f} MHz, "
          f"min={np.abs(zin).min():.2f} Ω @ {f[np.abs(zin).argmin()]/1e6:.0f} MHz")
print("Grafikler:", OUT)
