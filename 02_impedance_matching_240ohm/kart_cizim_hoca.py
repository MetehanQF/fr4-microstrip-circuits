"""Hocanin duzenine gore kurulacak kartlarin olculu ustten gorunusu (chip direncli).

  kart_A_stub.png : hocanin duzeni, AWR FR4'te dogrulanmis olculer (cozum 2)
  kart_B_stub.png : hocanin d = 4.9 cm'si korunur, stub uzun (cozum 1) - olculer tahmini
  kart_LC.png     : 100 MHz LC, eldeki kondansatorlerle (10 pF + 2.7 pF paralel)
"""
import json
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Rectangle, RegularPolygon

matplotlib.rcParams["font.family"] = "Arial"
HERE = Path(__file__).resolve().parent
olc = json.loads((HERE / "stub_olculer.json").read_text(encoding="utf-8-sig"))
W = 2.91
LAM = 266.27                              # lambda_g, 600 MHz (mm)

FR4 = "#9aa383"; FR4_EDGE = "#6f7759"
CU = "#d08a4b"; CU_EDGE = "#9c5a22"; CU_HI = "#e9b27e"
DIM = "#1f3b73"; RED = "#c62828"


def board(ax, w, h):
    ax.add_patch(FancyBboxPatch((0, 0), w, h, boxstyle="round,pad=0,rounding_size=1.5",
                                fc=FR4, ec=FR4_EDGE, lw=2, zorder=0))


def strip(ax, x, y, w, h, **kw):
    ax.add_patch(Rectangle((x, y), w, h, fc=CU, ec=CU_EDGE, lw=0.8, zorder=2, **kw))
    if w >= h:
        ax.add_patch(Rectangle((x, y + h * 0.62), w, h * 0.18, fc=CU_HI, ec="none", alpha=0.8, zorder=2.1))
    else:
        ax.add_patch(Rectangle((x + w * 0.62, y), w * 0.18, h, fc=CU_HI, ec="none", alpha=0.8, zorder=2.1))


def sma(ax, x, y):
    ax.add_patch(Rectangle((x - 9, y - 4.2), 7, 8.4, fc="#d9b23f", ec="#8a6d12", lw=0.8, zorder=3))
    ax.add_patch(RegularPolygon((x - 11, y), 6, radius=4.6, orientation=0.52, fc="#e2c25a",
                                ec="#8a6d12", lw=0.8, zorder=3))
    ax.add_patch(Rectangle((x - 2, y - 3.2), 4.5, 6.4, fc="#c9a22e", ec="#8a6d12", lw=0.6, zorder=3))
    ax.add_patch(Rectangle((x + 1, y - 0.5), 4, 1.0, fc="#f1e3a6", ec="#8a6d12", lw=0.5, zorder=4))
    ax.add_patch(Circle((x + 4.5, y), 1.1, fc="#c0c0c0", ec="#777", lw=0.5, zorder=4.2))
    ax.text(x - 11, y + 7, "SMA", ha="center", fontsize=8, fontweight="bold", color="#5a4a10")


def hole(ax, x, y, txt=None, dx=4, dy=-6):
    ax.add_patch(Circle((x, y), 1.1, fc="#3a3a3a", ec="#c0c0c0", lw=1.2, zorder=5))
    if txt:
        ax.annotate(txt, (x, y), (x + dx, y + dy), fontsize=7.2, color="#222",
                    arrowprops=dict(arrowstyle="-", color="#444", lw=0.6), zorder=6)


def chip(ax, x, y, horiz=True, code="241", label="240 Ω chip"):
    """SMD direnc (1206): siyah govde, kalayli uclar; (x, y) merkez."""
    L, Wc = 3.2, 1.6
    w, h = (L, Wc) if horiz else (Wc, L)
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="#1d1d1d", ec="#000", lw=0.6, zorder=7))
    if horiz:
        for sx in (x - w / 2, x + w / 2 - 0.55):
            ax.add_patch(Rectangle((sx, y - h / 2), 0.55, h, fc="#d0d0d0", ec="#888", lw=0.4, zorder=7.2))
    else:
        for sy in (y - h / 2, y + h / 2 - 0.55):
            ax.add_patch(Rectangle((x - w / 2, sy), w, 0.55, fc="#d0d0d0", ec="#888", lw=0.4, zorder=7.2))
    ax.text(x, y, code, ha="center", va="center", fontsize=4.5, color="white", zorder=7.5)
    return label


def disc_cap(ax, x, y, label, side="left"):
    ax.add_patch(Ellipse((x, y), 5.0, 3.4, fc="#e07b24", ec="#9c4a0a", lw=0.8, zorder=7))
    ax.text(x + (-3.4 if side == "left" else 3.4), y, label, ha="right" if side == "left" else "left",
            va="center", fontsize=8, fontweight="bold", color="#7a3604")


def dim(ax, x0, y0, x1, y1, text, side="above", fs=8.5, col=DIM):
    ax.annotate("", (x0, y0), (x1, y1),
                arrowprops=dict(arrowstyle="<|-|>", color=col, lw=1.0, shrinkA=0, shrinkB=0,
                                mutation_scale=8), zorder=8)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    if abs(x1 - x0) >= abs(y1 - y0):
        ax.text(mx, my + 1.3, text, ha="center", va="bottom", fontsize=fs, color=col, fontweight="bold",
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1), zorder=9)
    else:
        ax.text(mx - 1.4 if side == "left" else mx + 1.4, my, text,
                ha="right" if side == "left" else "left", va="center", fontsize=fs, color=col,
                fontweight="bold", bbox=dict(fc="white", ec="none", alpha=0.8, pad=1), zorder=9)


def ext(ax, x0, y0, x1, y1):
    ax.plot([x0, x1], [y0, y1], color=DIM, lw=0.5, ls=(0, (2, 2)), zorder=7.5)


def stub_board(fname, title, d_c, l_e, extra, BW, BH, notes, warn=None):
    """d_c: direncin lehim noktasi -> stub orta cizgisi; l_e: stub, ana hattin kenarindan."""
    fig = plt.figure(figsize=(BW / 14.5 + 1.2, (BH + 14) / 14.5 + 0.4), dpi=170)
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
    board(ax, BW, BH)
    yl = BH - 22.0
    feed = 20.0
    x_tee = feed
    x_c = x_tee + W / 2
    x_end = x_c + d_c                                    # direncin lehim noktasi
    strip(ax, 0, yl - W / 2, x_end + 0.6, W)
    y_cut = yl - W / 2 - l_e
    strip(ax, x_tee, y_cut, W, l_e)
    ax.add_patch(Rectangle((x_tee, y_cut - extra), W, extra, fc=CU, ec=CU_EDGE, lw=0.8,
                           ls=(0, (2, 1.5)), alpha=0.55, zorder=2))
    ax.plot([x_tee - 1.5, x_tee + W + 1.5], [y_cut, y_cut], color=RED, lw=1.3, zorder=6)
    ax.text(x_tee + W + 2.5, y_cut - extra / 2 - 0.3,
            f"önce {l_e + extra:.0f} mm kes, VNA'da 600 MHz'e\nbakarak kırmızı çizgiye ({l_e:.1f} mm) doğru kırp",
            fontsize=7.3, color=RED, va="center")
    ax.text(x_tee + W / 2, y_cut - extra - 1.4, "açık uç", ha="center", va="top", fontsize=7.3, color="#333")
    sma(ax, 0, yl)
    # chip direnc: hattin ucunda, diger ucu kucuk pede ve delikten topraga
    cx = x_end + 2.2
    chip(ax, cx, yl)
    strip(ax, x_end + 3.6, yl - 2.2, 3.4, 4.4)              # toprak pedi
    hole(ax, x_end + 5.3, yl, "delik/tel → arka yüz toprak", dx=-6, dy=-12)
    ax.text(cx + 1.5, yl + 4.2, "240 Ω chip direnç (kod 241)", ha="center", fontsize=8.2,
            fontweight="bold", color="#3b2a00")
    # olculer (yesil = kesilecek/yapistirilacak olculer)
    GRN = "#1b7f3a"
    x_se = x_tee + W                                     # stub'in direnc tarafindaki kenari
    ext(ax, x_se, yl + 2, x_se, yl + 15); ext(ax, x_end, yl + 2, x_end, yl + 15)
    dim(ax, x_se, yl + 13.5, x_end, yl + 13.5,
        f"ÖLÇ: {x_end - x_se:.1f} mm  (stub'ın direnç tarafındaki kenarı → şeridin ucu)", col=GRN, fs=8.3)
    ax.text((x_se + x_end) / 2, yl + 8.4, f"(stub ortasından ölçersen {d_c:.1f} mm)", ha="center",
            fontsize=7, color=DIM)
    ext(ax, 0, yl + 2, 0, yl + 9); ext(ax, x_tee, yl + 2, x_tee, yl + 9)
    dim(ax, 0, yl + 7.5, x_tee, yl + 7.5, "serbest (~20)", col="#555", fs=7)
    ax.text(x_tee / 2, yl + 2.6, "SMA pini dahil değil", ha="center", fontsize=5.8, color="#444")
    ext(ax, x_tee - 1, yl - W / 2, x_tee - 9, yl - W / 2); ext(ax, x_tee - 1, y_cut, x_tee - 9, y_cut)
    dim(ax, x_tee - 7, yl - W / 2, x_tee - 7, y_cut,
        f"ÖLÇ: {l_e:.1f} mm\nana şeridin alt\nkenarından\nstub ucuna", side="left", col=GRN, fs=8.3)
    # lehim: T birlesimi
    ax.add_patch(Rectangle((x_tee - 0.2, yl - W / 2 - 1.0), W + 0.4, 1.8, fc="#c9c9c9", ec="#777",
                           lw=0.6, alpha=0.95, zorder=4))
    ax.annotate("birleşimi LEHİMLE\n(bant yapışkanı iletmez)", (x_tee + W, yl - W / 2 - 0.5),
                (x_tee + W + 10, yl - 11), fontsize=7.3, color="#222",
                arrowprops=dict(arrowstyle="->", color="#333", lw=0.7), zorder=9)
    ax.annotate(f"stub genişliği = {W} mm\n(ana şeritle AYNI)", (x_tee + W, yl - 22),
                (x_tee + W + 10, yl - 24), fontsize=7.3, color=DIM, va="center",
                arrowprops=dict(arrowstyle="-", color=DIM, lw=0.6))
    ax.text(-16, BH + 11, title, fontsize=12, fontweight="bold", color="#1b1b1b", va="top")
    for i, t in enumerate(notes):
        ax.text(BW - 2, 3 + i * 3.6, t, ha="right", fontsize=7.4, color="#2b2f22")
    if warn:
        ax.text(BW - 2, BH - 3, warn, ha="right", va="top", fontsize=8, color=RED, fontweight="bold",
                bbox=dict(fc="#fff3f3", ec=RED, lw=0.8, pad=3), zorder=10)
    ax.set_xlim(-18, BW + 2); ax.set_ylim(-2, BH + 12); ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(HERE / fname, dpi=170, facecolor="white")
    plt.close(fig)
    print(fname, round(d_c, 2), round(l_e, 2))


# A) hocanin duzeni + AWR FR4'te dogrulanmis olculer (cozum 2)
dA = olc["d"] * 1e3 + W / 2                # 86.46
lA = olc["l"] * 1e3                        # 42.80
stub_board("kart_A_stub.png", "Seçenek A — Stub, 600 MHz (hocanın düzeni, doğrulanmış ölçüler)",
           dA, lA, 3.5, 135, 82,
           ["arka yüz tamamen bakır (toprak)  ·  FR4 1.6 mm  ·  kart ≈ 135 × 82 mm",
            "SMA ile stub arası 50 Ω, boyu önemli değil (20 mm çizildi)",
            "AWR (FR4, T-birleşimi + açık uç dahil): 600 MHz'te VSWR = 1.002",
            "Teori: d = 0.318 λ, l = 0.167 λ  (λg = 266.3 mm)"])

# B) hocanin d = 0.183 lambda'si korunur; stub 0.333 lambda (cozum 1), AWR FR4'te ayarlandi
olcB = json.loads((HERE / "stub_B_olculer.json").read_text(encoding="utf-8-sig"))
dB = olcB["d"] * 1e3 + W / 2
lB = olcB["l"] * 1e3
stub_board("kart_B_stub.png", "Seçenek B — Stub, 600 MHz (hocanın d'si korunur, uzun stub)",
           dB, lB, 4.0, 105, 142,
           ["arka yüz tamamen bakır (toprak)  ·  FR4 1.6 mm  ·  kart ≈ 105 × 142 mm",
            "SMA ile stub arası 50 Ω, boyu önemli değil (20 mm çizildi)",
            "AWR (FR4, T-birleşimi + açık uç dahil): 600 MHz'te VSWR = 1.002",
            "Teori: d = 0.182 λ = 48.4 mm, l = 0.333 λ = 88.7 mm  (λg = 266.3 mm)"])

# C) LC, 100 MHz: 10 pF + 2.7 pF paralel = 12.7 pF, L ~ 157 nH
fig = plt.figure(figsize=(9.6, 4.9), dpi=170)
ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
BW2, BH2 = 112.0, 56.0
board(ax, BW2, BH2)
y = 36.0
strip(ax, 0, y - W / 2, 14, W)
strip(ax, 12, y - 3, 5, 6)
strip(ax, 34, y - 3, 7, 6)
strip(ax, 41, y - W / 2, 26.5, W)
sma(ax, 0, y)
ax.plot([16.5, 19], [y, y], color="#b8692e", lw=1.6, zorder=6)
ax.plot([31.5, 34.5], [y, y], color="#b8692e", lw=1.6, zorder=6)
for k in range(8):
    cx = 19.6 + k * 1.6
    ax.add_patch(Ellipse((cx, y), 1.8, 7.0, fc="none", ec="#a85a20", lw=1.6, zorder=6.5))
    ax.add_patch(Ellipse((cx, y), 1.8, 7.0, fc="none", ec="#e9a66b", lw=0.6, zorder=6.6))
ax.text(25.5, y + 6.0, "L ≈ 157 nH", ha="center", fontsize=9.5, fontweight="bold", color="#5b3a00")
ax.text(22, y - 7.5, "elle sarım: ~8 tur, çap 5 mm,\nboy ~8 mm (sık/aç → ayar)", ha="center",
        fontsize=7.2, color="#333", va="top")
# 10 pF ve 2.7 pF paralel: ikisi de ayni noktadan delige
for xc, lab, side in ((45.0, "10 pF", "left"), (52.0, "2.7 pF", "right")):
    ax.plot([xc, xc], [y - W / 2, y - 16], color="#9e9e9e", lw=1.4, zorder=6)
    disc_cap(ax, xc, y - 8.5, lab, side)
    hole(ax, xc, y - 16)
ax.text(48.5, y - 21.5, "paralel = 12.7 pF", ha="center", fontsize=7.8, color="#7a3604", fontweight="bold")
# 240 ohm chip: seritin ucunda, kucuk pede ve delige
chip(ax, 66.0, y - 5.0, horiz=False)
ax.plot([66.0, 66.0], [y - W / 2, y - 3.4], color="#bdbdbd", lw=1.0, zorder=6)
strip(ax, 64.3, y - 11.2, 3.4, 3.6)
hole(ax, 66.0, y - 9.4)
ax.text(68.5, y - 5.0, "240 Ω chip\n(kod 241)", ha="left", va="center", fontsize=8, fontweight="bold",
        color="#3b2a00")
ax.text(40, 5.5, "delikler/teller → arka yüz toprak (kısa tut)", fontsize=7.2, color="#222")
lines = ["Bağlantı:",
         "SMA → kısa şerit → bobin L",
         "→ ortak nokta:",
         "   • 10 pF → toprak",
         "   • 2.7 pF → toprak",
         "   • 240 Ω → toprak",
         "",
         "Hesap: C = 12.7 pF, L = 156.7 nH",
         "VSWR(100 MHz) ≈ 1.03",
         "Ayar: VNA'da 100 MHz'e marker,",
         "bobini sık/aç."]
for i, t in enumerate(lines):
    ax.text(85, BH2 - 6 - i * 3.9, t, fontsize=7.8, color="#1b1b1b", va="top",
            fontweight="bold" if i == 0 else "normal")
ax.text(-16, BH2 + 11, "LC ile eşleme — 100 MHz (240 Ω → 50 Ω, eldeki kondansatörlerle)", fontsize=12,
        fontweight="bold", color="#1b1b1b", va="top")
ax.set_xlim(-18, BW2 + 2); ax.set_ylim(-2, BH2 + 12); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(HERE / "kart_LC.png", dpi=170, facecolor="white")
print("kart_LC.png")
