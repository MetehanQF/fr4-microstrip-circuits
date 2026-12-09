"""LibreVNA olcumleri (measurements/*.s2p) ile tasarim modelini ayni grafikte cizer.

LC: seri L + (C || 240 ohm), toplu elemanlar. Stub: kayipsiz ideal hat, eps_e = 3.521,
ideal d ve l (T-birlesimi ve acik uc sacaklanmasi yok).
Cikti: figures/olcum_LC.png, figures/olcum_stub.png
Kullanim: python olcum_grafik.py
"""
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RL, Z0, EPS_E, C0 = 240.0, 50.0, 3.521, 2.998e8


def read_s11(path):
    unit, rows = 1e9, []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line[0] == "!":
            continue
        if line[0] == "#":
            unit = {"HZ": 1, "KHZ": 1e3, "MHZ": 1e6, "GHZ": 1e9}[line.upper().split()[1]]
            continue
        rows.append([float(x) for x in line.split()])
    a = np.array(rows)
    return a[:, 0] * unit, a[:, 1] + 1j * a[:, 2]


def gamma(z):
    return (z - Z0) / (z + Z0)


def lc_model(f, L, C):
    w = 2 * np.pi * f
    return gamma(1 / (1 / RL + 1j * w * C) + 1j * w * L)


def stub_model(f, d, l):
    beta = 2 * np.pi * f * np.sqrt(EPS_E) / C0
    t = np.tan(beta * d)
    y = (Z0 / RL + 1j * t) / (1 + 1j * (Z0 / RL) * t) + 1j * np.tan(beta * l)
    return (1 - y) / (1 + y)


def plot(ax_db, ax_swr, f, g_meas, models, f0):
    """models: (label, f_model, gamma_model, style); the model is drawn on its own fine grid."""
    for label, fx, g, style in models + [("Measured (LibreVNA)", f, g_meas, "-")]:
        a = np.abs(g)
        ax_db.plot(fx / 1e6, 20 * np.log10(a), style, label=label)
        ax_swr.plot(fx / 1e6, (1 + a) / (1 - a), style, label=label)
    for ax in (ax_db, ax_swr):
        ax.axvline(f0 / 1e6, color="gray", lw=0.8, ls=":")
        ax.grid(True, alpha=0.3)
    ax_db.set_ylabel("|S11| (dB)")
    ax_swr.set_ylabel("VSWR")
    ax_swr.set_ylim(1, 5)
    ax_swr.set_xlabel("Frequency (MHz)")
    ax_db.legend(fontsize=8)


def main():
    meas = HERE / "measurements"
    out = HERE / "figures"

    f, s11 = read_s11(meas / "LC_matching.s2p")
    k = (f >= 50e6) & (f <= 150e6)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True, constrained_layout=True)
    fm = np.linspace(50e6, 150e6, 2001)
    plot(a1, a2, f[k], s11[k], [("Design: 155.1 nH, 12.93 pF", fm, lc_model(fm, 155.1e-9, 12.93e-12), "--")], 100e6)
    a1.set_title("LC match, 240 Ω → 50 Ω at 100 MHz")
    fig.savefig(out / "olcum_LC.png", dpi=130)

    f, s11 = read_s11(meas / "TL_matching_stub_B.s2p")
    k = (f >= 400e6) & (f <= 800e6)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True, constrained_layout=True)
    fm = np.linspace(400e6, 800e6, 2001)
    plot(a1, a2, f[k], s11[k], [("Ideal line: d = 48.4 mm, l = 88.7 mm", fm, stub_model(fm, 48.4e-3, 88.7e-3), "--")], 600e6)
    a1.set_title("Open-stub match (option B), 240 Ω → 50 Ω at 600 MHz")
    fig.savefig(out / "olcum_stub.png", dpi=130)
    print("yazildi:", out / "olcum_LC.png", out / "olcum_stub.png")


if __name__ == "__main__":
    main()
