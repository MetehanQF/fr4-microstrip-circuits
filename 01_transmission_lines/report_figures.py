"""IEEE raporu icin tek sutun genisliginde (3.5 in), Ingilizce etiketli grafikler.

Model fonksiyonlari hesap_grafikleri.py'den alinir. Cikti: plots/report/*.png
ve rapor tablolari icin plots/report/numbers.json
"""
import io
import json
import math
from contextlib import redirect_stdout

import numpy as np
import matplotlib
import matplotlib.pyplot as plt

with redirect_stdout(io.StringIO()):
    import hesap_grafikleri as m

OUT = m.OUT / "report"
OUT.mkdir(exist_ok=True)
# MATLAB'in varsayilan gorunumu: kutulu eksen, ince izgara, varsayilan renk sirasi
matplotlib.rcdefaults()
plt.rcParams.update({
    "font.family": "Arial", "font.size": 8, "axes.titlesize": 8.5, "axes.titleweight": "bold",
    "legend.fontsize": 7, "lines.linewidth": 1.2, "axes.linewidth": 0.6,
    "axes.grid": True, "axes.grid.which": "both", "grid.color": "#d0d0d0", "grid.linewidth": 0.4,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "legend.fancybox": False, "legend.edgecolor": "#262626", "legend.framealpha": 1,
    "axes.prop_cycle": matplotlib.cycler(color=["#0072BD", "#D95319", "#EDB120", "#7E2F8E",
                                                "#77AC30"]),
})
C1_, C2_, C3_, C4_ = "#0072BD", "#D95319", "#EDB120", "#7E2F8E"
COLW = 3.4
f, fM = m.f, m.f / 1e6
num = {}


def xaxis(ax, log=True):
    ax.set_xlim(10, 1500)
    if log:
        ax.set_xscale("log")
    ax.set_xlabel("Frequency (MHz)")


def save(fig, name):
    fig.savefig(OUT / name, dpi=220)
    plt.close(fig)


# #1-#3 -------------------------------------------------------------------
for no, (key, _, W) in enumerate(m.LINES, 1):
    s11, s21, s12, s22 = m.line_s(W, m.L_LINE)
    z0, ee = m.microstrip(W)
    fig, ax = plt.subplots(figsize=(COLW, 2.6), constrained_layout=True)
    ax.loglog(fM, np.abs(s11), color=C1_, label="|S11|")
    ax.loglog(fM, np.abs(s21), color=C2_, label="|S21|")
    ax.loglog(fM, np.abs(s12), "--", color=C3_, label="|S12|")
    ax.loglog(fM, np.abs(s22), ":", color=C4_, lw=1.6, label="|S22|")
    xaxis(ax)
    ax.set_ylim(1e-4 if no == 1 else 1e-3, 2)
    ax.set_ylabel("Magnitude")
    ax.set_title(f"Circuit {no}: calculated S-parameters (Z0 = {z0:.2f} Ω)")
    ax.legend(loc="lower right", ncol=2)
    save(fig, f"{key}_S.png")
    fa, s11a = m.awr(f"{key}_S_1_1")
    _, s21a = m.awr(f"{key}_S_2_1")
    num[key] = dict(W=W * 1e3, Z0=z0, ee=ee,
                    s11max_calc=float(np.abs(s11).max()), s11max_awr=float(s11a.max()),
                    s21_15_calc_dB=float(20 * np.log10(abs(s21[-1]))),
                    s21_15_awr_dB=float(20 * np.log10(s21a[-1])),
                    f_s11max_calc=float(f[np.abs(s11).argmax()] / 1e6))

# #4 ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(COLW, 2.4), constrained_layout=True)
ax.plot(fM, m.swr, color=C1_, label=f"l = {m.L_Q_CALC*1e3:.2f} mm")
xaxis(ax, log=False)
ax.set_xticks([10, 250, 500, 625, 750, 1000, 1250, 1500])
ax.set_xticklabels(["10", "250", "500", "", "750", "1000", "1250", "1500"])
ax.axvline(625, color="k", lw=0.6, ls="--")
ax.text(632, 1.9, "625 MHz", fontsize=7)
ax.set_ylim(1, 2)
ax.set_ylabel("SWR")
ax.set_title("Circuit 4: calculated SWR (27 Ω load)")
ax.legend(loc="lower right")
save(fig, "C4_QWT_SWR.png")
fa, ya = m.awr("C4_QWT_VSWR_1")
band = f[m.swr < 1.5]
num["C4"] = dict(Z1=math.sqrt(50 * 27), W=m.W_Q * 1e3, ee=m.ee_q, L_calc=m.L_Q_CALC * 1e3,
                 L_awr=m.L_Q_AWR * 1e3, swr_f0_calc=float(np.interp(625e6, f, m.swr)),
                 swr_f0_awr=float(np.interp(625e6, fa, ya)), swr_dc=50 / 27,
                 bw15_lo=float(band.min() / 1e6), bw15_hi=float(band.max() / 1e6))

# #5 / #6 -----------------------------------------------------------------
for no, (key, _, L, zin, _) in zip((5, 6), m.STUBS):
    # genlik ve faz ayri sekillerde (rapor duzeni: once genlik, sonra faz)
    fig, am = plt.subplots(figsize=(COLW, 2.3), constrained_layout=True)
    am.semilogy(fM, np.abs(zin), color=C1_)
    am.set_ylabel("|Zin| (Ω)")
    am.set_title(f"Circuit {no}: calculated |Zin| (l = {L*1e3:.0f} mm)")
    xaxis(am, log=False)
    save(fig, f"{key}_Zmag.png")
    fig, ap = plt.subplots(figsize=(COLW, 2.3), constrained_layout=True)
    ap.plot(fM, np.degrees(np.angle(zin)), color=C2_)
    ap.set_ylim(-100, 100)
    ap.set_yticks([-90, -45, 0, 45, 90])
    ap.set_ylabel("Phase of Zin (deg)")
    ap.set_title(f"Circuit {no}: calculated phase of Zin")
    xaxis(ap, log=False)
    save(fig, f"{key}_Zph.png")
    fa, ma = m.awr(f"{key}_Z_1_1")
    mag = np.abs(zin)
    # yerel tepe/cukurlar (hesap) ve AWR
    def extrema(y, x):
        pk = [x[i] / 1e6 for i in range(1, len(y) - 1) if y[i] > y[i - 1] and y[i] > y[i + 1]]
        vl = [x[i] / 1e6 for i in range(1, len(y) - 1) if y[i] < y[i - 1] and y[i] < y[i + 1]]
        return pk, vl
    pc, vc = extrema(mag, f)
    pa_, va_ = extrema(ma, fa)
    num[key] = dict(L=L * 1e3, peaks_calc=pc, valleys_calc=vc, peaks_awr=pa_, valleys_awr=va_,
                    z10_calc=float(mag[0]), z10_awr=float(ma[0]), max_calc=float(mag.max()),
                    max_awr=float(ma.max()))
z50, ee50 = m.microstrip(m.W50)
g, zc, _ = m.gamma(m.W50)
num["loss50_dB_per_m_1500"] = float(8.686 * g[-1].real)
num["ee50"] = ee50

# Olcumler (varsa): hesap + olcum ayni grafikte, Test Results bolumu icin ---------
import olcum

AQUA = C2_
meas = {}
for key in olcum.CIRCUITS:
    png = OUT / f"meas_{key}.png"
    d = olcum.load(key)
    if d is None:
        png.unlink(missing_ok=True)
        continue
    meas[key] = olcum.metrics(key, d)
    fm = d["f"] / 1e6
    if key in ("C1_50ohm", "C2_75ohm", "C3_35ohm"):
        W = dict((k, w) for k, _, w in m.LINES)[key]
        s11, s21, _, _ = m.line_s(W, m.L_LINE)
        # olcumun en yuksek frekansindaki hesap degeri (tablo karsilastirmasi icin)
        meas[key]["calc_s21_end_dB"] = float(
            20 * np.log10(np.interp(meas[key]["f_hi"] * 1e6, f, np.abs(s21))))
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(COLW, 3.6), constrained_layout=True)
        for ax, calc, (pa, pb) in ((a1, s11, ("S11", "S22")), (a2, s21, ("S21", "S12"))):
            ax.plot(fM, np.abs(calc), color=C1_, label=f"|{pa}| calc.")
            fa, ya = m.awr(f"{key}_S_{pa[1]}_{pa[2]}")
            ax.plot(fa / 1e6, ya, color=C4_, ls=":", lw=1.4, label=f"|{pa}| AWR")
            ax.plot(fm, np.abs(d[pa]), color=AQUA, label=f"|{pa}| meas.")
            if pb in d:
                ax.plot(fm, np.abs(d[pb]), color=C3_, ls="--", label=f"|{pb}| meas.")
            ax.set_yscale("log")
            xaxis(ax)
            ax.legend(loc="lower left", ncol=2)
        a1.set_ylabel("|S11|, |S22|")
        a2.set_ylabel("|S21|, |S12|")
        band = (d["f"] >= 10e6) & (d["f"] <= 1.5e9)
        lo = min(0.8, 0.95 * np.abs(d["S21"][band]).min())
        a2.set_ylim(lo, 1.05)
        a2.set_yticks(np.round(np.arange(np.ceil(lo * 20) / 20, 1.0001, 0.05), 2))
        a2.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
        a2.get_yaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
    elif key == "C4_QWT":
        fig, ax = plt.subplots(figsize=(COLW, 2.5), constrained_layout=True)
        ax.plot(fM, m.swr, color=C1_, label=f"Calculated ({m.L_Q_CALC*1e3:.2f} mm)")
        fa, ya = m.awr("C4_QWT_VSWR_1")
        ax.plot(fa / 1e6, ya, color=C4_, ls=":", lw=1.4, label=f"AWR ({m.L_Q_AWR*1e3:.2f} mm)")
        ax.plot(fm, olcum.swr(d["S11"]), color=AQUA, label="Measured")
        ax.axvline(625, color="k", lw=0.8, ls=":")
        xaxis(ax, log=False)
        ax.set_ylim(1, max(2.0, min(3.0, 1.1 * olcum.swr(d["S11"]).max())))
        ax.set_ylabel("SWR")
        ax.legend(loc="lower right")
    else:
        zc = dict((k, z) for k, _, _, z, _ in m.STUBS)[key]
        zm = olcum.zin(d["S11"], d["R0"])
        fig, (am, ap) = plt.subplots(2, 1, figsize=(COLW, 3.6), sharex=True,
                                     constrained_layout=True)
        fa, ma = m.awr(f"{key}_Z_1_1")
        _, pa_ = m.awr(f"{key}_Ang_Z_1_1")
        am.plot(fM, np.abs(zc), color=C1_, label="Calculated")
        am.plot(fa / 1e6, ma, color=C4_, ls=":", lw=1.4, label="AWR")
        am.plot(fm, np.abs(zm), color=AQUA, label="Measured")
        am.set_yscale("log")
        am.set_ylabel("|Zin| (Ω)")
        am.legend(loc="upper right")
        ap.plot(fM, np.degrees(np.angle(zc)), color=C1_)
        ap.plot(fa / 1e6, np.degrees(pa_), color=C4_, ls=":", lw=1.4)   # AWR: radyan
        ap.plot(fm, np.degrees(np.angle(zm)), color=AQUA)
        ap.set_ylim(-100, 100)
        ap.set_yticks([-90, -45, 0, 45, 90])
        ap.set_ylabel("Phase of Zin (deg)")
        xaxis(ap, log=False)
    save(fig, png.name)


# Yalniz olcum (LibreVNA) grafikleri ve isaretci (marker) degerleri ------------------
def smith_grid(ax):
    q = np.linspace(0, 2 * np.pi, 400)
    for r in (0, 0.2, 0.5, 1, 2, 5):
        ax.plot(r / (1 + r) + np.cos(q) / (1 + r), np.sin(q) / (1 + r), color="#c8c8c8", lw=0.5)
    for x in (0.2, 0.5, 1, 2, 5, -0.2, -0.5, -1, -2, -5):
        p = 1 + 1j / x + np.exp(1j * q) / abs(x)
        p[np.abs(p) > 1.001] = np.nan
        ax.plot(p.real, p.imag, color="#c8c8c8", lw=0.5)
    ax.plot([-1, 1], [0, 0], color="#c8c8c8", lw=0.5)
    for r in (0.2, 0.5, 1, 2, 5):                # direnc degerleri (ohm, 50 ohm'a gore)
        ax.text((r - 1) / (r + 1), 0.02, f"{50 * r:.0f}", fontsize=5.5, color="#777777",
                ha="center", va="bottom")
    ax.text(-1.04, 0, "0", fontsize=6, ha="right", va="center")
    ax.text(1.04, 0, "∞", fontsize=7, ha="left", va="center")
    ax.set_xlim(-1.12, 1.12); ax.set_ylim(-1.08, 1.08)
    ax.set_aspect("equal"); ax.axis("off"); ax.grid(False)


def at(fr, y, fx):
    return np.interp(fx, fr, y)


TITLES = {"C1_50ohm": "Circuit 1 (50 Ω)", "C2_75ohm": "Circuit 2 (75 Ω)",
          "C3_35ohm": "Circuit 3 (35 Ω)", "C4_QWT": "Circuit 4 (λ/4)",
          "C5_Short": "Circuit 5 (short)", "C6_Open": "Circuit 6 (open)"}
markers = {}
for key in meas:
    d = olcum.load(key)
    b = (d["f"] >= 9.9e6) & (d["f"] <= 1.5e9)
    fr = d["f"][b]; fm = fr / 1e6
    G = d["S11"][b]; Z = olcum.zin(G, d["R0"])
    png = OUT / f"measonly_{key}.png"
    if key in ("C1_50ohm", "C2_75ohm", "C3_35ohm"):
        fig = plt.figure(figsize=(COLW, 5.2), constrained_layout=True)
        gs = fig.add_gridspec(2, 1, height_ratios=[1, 1.15])
        ax = fig.add_subplot(gs[0]); sm = fig.add_subplot(gs[1])
        for nm, col, ls in (("S11", C1_, "-"), ("S22", C2_, "--"), ("S21", C3_, "-"), ("S12", C4_, ":")):
            ax.semilogx(fm, 20 * np.log10(np.abs(d[nm][b])), color=col, ls=ls, label=nm)
        ax.set_xlim(10, 1500); ax.set_ylim(-50, 2)
        ax.set_xlabel("Frequency (MHz)"); ax.set_ylabel("Magnitude (dB)")
        ax.set_title(f"{TITLES[key]}: measured S-parameters")
        ax.legend(loc="lower left", ncol=2)
        smith_grid(sm)
        sm.plot(G.real, G.imag, color=C1_, label="S11")
        sm.plot(d["S22"][b].real, d["S22"][b].imag, color=C2_, ls="--", label="S22")
        sm.plot(G.real[0], G.imag[0], "o", color="k", ms=3)
        sm.set_title("Smith chart (● = 10 MHz)")
        sm.legend(loc="lower right", fontsize=6.5)
        nl, s11db = meas[key].get("nulls", []), 20 * np.log10(np.abs(G))
        if key == "C1_50ohm":
            fl = [10e6, 625e6, 1.5e9]
        else:
            first_max = fr[np.argmax(np.where(fm < 400, s11db, -99))]
            fl = [10e6, first_max, nl[0] * 1e6, 625e6, 1.5e9]
        rows = []
        for fx in fl:
            z = complex(at(fr, Z.real, fx), at(fr, Z.imag, fx))
            rows.append(dict(f=fx / 1e6, s11=float(at(fr, s11db, fx)),
                             s21=float(at(fr, 20 * np.log10(np.abs(d["S21"][b])), fx)),
                             zr=z.real, zi=z.imag))
    else:
        swr_m = olcum.swr(G)
        if key == "C4_QWT":
            fig = plt.figure(figsize=(COLW, 5.4), constrained_layout=True)
            gs = fig.add_gridspec(3, 1, height_ratios=[0.8, 0.8, 1.3])
            a1 = fig.add_subplot(gs[0]); a2 = fig.add_subplot(gs[1], sharex=a1)
            sm = fig.add_subplot(gs[2])
            a1.plot(fm, 20 * np.log10(np.abs(G)), color=C1_)
            a1.set_ylabel("|S11| (dB)"); a1.set_title(f"{TITLES[key]}: measured S11 and SWR")
            a1.tick_params(labelbottom=False)
            a2.plot(fm, swr_m, color=C2_); a2.set_ylim(1, 5); a2.set_ylabel("SWR")
            a2.axvline(625, color="k", lw=0.6, ls=":")
            xaxis(a2, log=False)
            i = np.argmin(np.where(fm < 1000, swr_m, 99))
            fl = [10e6, fr[i], 625e6, 1e9]
        else:
            fig = plt.figure(figsize=(COLW, 5.4), constrained_layout=True)
            gs = fig.add_gridspec(3, 1, height_ratios=[0.8, 0.8, 1.3])
            a1 = fig.add_subplot(gs[0]); a2 = fig.add_subplot(gs[1], sharex=a1)
            sm = fig.add_subplot(gs[2])
            a1.semilogy(fm, np.abs(Z), color=C1_); a1.set_ylabel("|Zin| (Ω)")
            a1.set_title(f"{TITLES[key]}: measured Zin")
            a1.tick_params(labelbottom=False)
            a2.plot(fm, np.degrees(np.angle(Z)), color=C2_)
            a2.set_ylim(-100, 100); a2.set_yticks([-90, -45, 0, 45, 90])
            a2.set_ylabel("Phase of Zin (deg)")
            xaxis(a2, log=False)
            pk, vl = meas[key]["peaks"], meas[key]["valleys"]
            fl = [10e6] + sorted([pk[0] * 1e6, vl[0] * 1e6])
        smith_grid(sm)
        sm.plot(G.real, G.imag, color=C1_)
        sm.plot(G.real[0], G.imag[0], "o", color="k", ms=3)
        sm.set_title("Smith chart, S11 (● = 10 MHz)")
        rows = []
        for fx in fl:
            z = complex(at(fr, Z.real, fx), at(fr, Z.imag, fx))
            rows.append(dict(f=fx / 1e6, s11=float(at(fr, 20 * np.log10(np.abs(G)), fx)),
                             swr=float(at(fr, swr_m, fx)), zr=z.real, zi=z.imag))
    save(fig, png.name)
    markers[key] = rows
if meas:
    num["meas"] = meas
    num["markers"] = markers


# Uc yonlu karsilastirma tablolari icin ek degerler (hesap / AWR / olcum) -----------
def first_ext(fr, y, kind, lo=20e6):
    for i in range(1, len(y) - 1):
        if fr[i] < lo:
            continue
        if kind == "min" and y[i] < y[i - 1] and y[i] <= y[i + 1]:
            return float(fr[i] / 1e6), float(y[i])
        if kind == "max" and y[i] > y[i - 1] and y[i] >= y[i + 1]:
            return float(fr[i] / 1e6), float(y[i])
    return None, None


tab = {}
for key, _, W in m.LINES:                       # ilk |S11| cukuru (AWR)
    fa, ya = m.awr(f"{key}_S_1_1")
    tab[key] = {"awr_null": first_ext(fa, ya, "min", 100e6)[0]}
i = int(np.argmin(m.swr))                       # #4 hesap ve AWR en kucuk SWR
fa, ya = m.awr("C4_QWT_VSWR_1")
j = int(np.argmin(ya))
bw_a = fa[ya < 1.5]
tab["C4"] = {"calc_min": float(m.swr[i]), "calc_fmin": float(f[i] / 1e6),
             "awr_min": float(ya[j]), "awr_fmin": float(fa[j] / 1e6),
             "awr_bw_lo": float(bw_a.min() / 1e6), "awr_bw_hi": float(bw_a.max() / 1e6)}
for key, _, L, zin, _ in m.STUBS:               # #5/#6 ilk tepe ve ilk cukur
    mag = np.abs(zin)
    fa, ma = m.awr(f"{key}_Z_1_1")
    tab[key] = {"calc_max": first_ext(f, mag, "max"), "calc_min": first_ext(f, mag, "min"),
                "awr_max": first_ext(fa, ma, "max"), "awr_min": first_ext(fa, ma, "min")}
    if key in meas:
        d = olcum.load(key)
        b = (d["f"] >= 9.9e6) & (d["f"] <= 1.5e9)
        zm = np.abs(olcum.zin(d["S11"][b], d["R0"]))
        fr = d["f"][b]
        pk, vl = meas[key]["peaks"][0] * 1e6, meas[key]["valleys"][0] * 1e6
        tab[key]["meas_max"] = (pk / 1e6, float(np.interp(pk, fr, zm)))
        tab[key]["meas_min"] = (vl / 1e6, float(np.interp(vl, fr, zm)))
num["tab"] = tab

(OUT / "numbers.json").write_text(json.dumps(num, indent=1))
print(json.dumps(num, indent=1))
