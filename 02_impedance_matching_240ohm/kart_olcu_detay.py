"""Secenek A stub kartinda olculerin NEREDEN NEREYE alinacagini gosteren detay cizimi.
Olcekli degil: uzun bolumler kesik cizgiyle kisaltildi. Cikti: kart_olcu_detay.png
"""
import json
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

matplotlib.rcParams["font.family"] = "Arial"
HERE = Path(__file__).resolve().parent
olc = json.loads((HERE / "stub_olculer.json").read_text(encoding="utf-8-sig"))
W = 2.91
D_EDGE = olc["d"] * 1e3            # stub'in direnc tarafindaki kenari -> serit ucu (85.0)
D_CENTER = D_EDGE + W / 2          # stub ortasi -> serit ucu (86.5)
L_STUB = olc["l"] * 1e3            # 42.8

FR4 = "#9aa383"; CU = "#d08a4b"; CU_E = "#9c5a22"; DIM = "#1f3b73"; RED = "#c62828"; GRN = "#1b7f3a"

fig, ax = plt.subplots(figsize=(13, 8.2), dpi=160)
ax.add_patch(Rectangle((0, 0), 100, 62, fc=FR4, ec="#6f7759", lw=2))
yl, h = 44.0, 4.0                  # ana serit (cizimde genisligi abartili)
# ana serit: SMA -> T -> (kesik) -> direnc
ax.add_patch(Rectangle((0, yl - h / 2), 30, h, fc=CU, ec=CU_E))
ax.add_patch(Rectangle((30, yl - h / 2), 8, h, fc=CU, ec=CU_E))          # T bolgesi
ax.add_patch(Rectangle((38, yl - h / 2), 14, h, fc=CU, ec=CU_E))
ax.add_patch(Rectangle((60, yl - h / 2), 22, h, fc=CU, ec=CU_E))
for x in (52, 60):                 # kisaltma isareti
    ax.plot([x - 1, x + 1], [yl - 4, yl + 4], color="#333", lw=1.2)
ax.text(56, yl, "· · ·", ha="center", va="center", fontsize=14)
# stub (kesik)
xs0, xs1 = 32, 36                  # stub kenarlari (cizimde 4 birim = 2.91 mm)
ax.add_patch(Rectangle((xs0, 24), xs1 - xs0, yl - h / 2 - 24, fc=CU, ec=CU_E))
ax.add_patch(Rectangle((xs0, 6), xs1 - xs0, 12, fc=CU, ec=CU_E))
for y in (18, 24):
    ax.plot([xs0 - 2, xs1 + 2], [y - 1, y + 1], color="#333", lw=1.2)
ax.text(34, 21, "· · ·", ha="center", va="center", fontsize=12, rotation=90)
ax.plot([xs0 - 2, xs1 + 2], [8.5, 8.5], color=RED, lw=1.6)
ax.text(xs1 + 3, 8.5, "kırp", color=RED, fontsize=9, va="center")
ax.text(34, 4.4, "açık uç (boşta)", ha="center", fontsize=9)
# lehim yeri (T birlesimi)
ax.add_patch(Rectangle((xs0, yl - h / 2 - 1.2), xs1 - xs0, 2.4, fc="#c0c0c0", ec="#777", alpha=0.85))
ax.annotate("burayı LEHİMLE\n(bant yapışkanı iletmez)", (35, yl - h / 2), (54, 35), fontsize=9,
            color="#333", arrowprops=dict(arrowstyle="->", color="#333"))
# SMA
ax.add_patch(Rectangle((-9, yl - 5), 7, 10, fc="#d9b23f", ec="#8a6d12"))
ax.add_patch(Rectangle((-2, yl - 0.6), 5, 1.2, fc="#f1e3a6", ec="#8a6d12"))
ax.text(-5.5, yl + 7, "SMA", ha="center", fontweight="bold", color="#5a4a10")
# chip direnc ve toprak
ax.add_patch(Rectangle((82, yl - 1.6), 5, 3.2, fc="#1d1d1d", ec="black"))
ax.add_patch(Rectangle((82, yl - 1.6), 0.9, 3.2, fc="#d0d0d0", ec="#888"))
ax.add_patch(Rectangle((86.1, yl - 1.6), 0.9, 3.2, fc="#d0d0d0", ec="#888"))
ax.add_patch(Rectangle((87, yl - 3), 5, 6, fc=CU, ec=CU_E))
ax.add_patch(Circle((89.5, yl), 1.2, fc="#333", ec="#ccc"))
ax.text(84.5, yl + 4.5, "240 Ω chip", ha="center", fontsize=9, fontweight="bold")
ax.text(89.5, yl - 6.5, "delik → arka yüz\ntoprak", ha="center", fontsize=8)


def dim_h(x0, x1, y, txt, col=DIM, fs=10):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<|-|>", color=col, lw=1.3,
                                                       shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + 0.8, txt, ha="center", va="bottom", fontsize=fs, color=col,
            fontweight="bold", bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))


def vline(x, y0, y1, col=DIM):
    ax.plot([x, x], [y0, y1], color=col, lw=0.8, ls=(0, (3, 2)))


# 1) SMA -> stub: serbest
vline(0, yl + 2, yl + 9, "#555"); vline(xs0, yl + 2, yl + 9, "#555")
dim_h(0, xs0, yl + 8, "serbest (~20 mm)\nSMA pini dahil değil", col="#555", fs=9)
# 2) asil olcu: stub'in SAG kenari -> seridin UCU (direncin basladigi yer)
vline(xs1, yl + 2, yl + 16, GRN); vline(82, yl + 2, yl + 16, GRN)
dim_h(xs1, 82, yl + 15, f"ÖLÇ: {D_EDGE:.1f} mm  (stub'ın direnç tarafındaki kenarı → şeridin ucu)", col=GRN, fs=11)
# 2b) ayni olcu stub ortasindan
vline(34, yl + 2, yl + 11, DIM)
dim_h(34, 82, yl + 10.5, f"(aynı şey stub ortasından: {D_CENTER:.1f} mm)", fs=9)
# 3) stub boyu: ana seridin ALT kenari -> stub ucu
ax.plot([20, xs0], [yl - h / 2, yl - h / 2], color=GRN, lw=0.8, ls=(0, (3, 2)))
ax.plot([20, xs0], [8.5, 8.5], color=GRN, lw=0.8, ls=(0, (3, 2)))
ax.annotate("", (22, yl - h / 2), (22, 8.5), arrowprops=dict(arrowstyle="<|-|>", color=GRN, lw=1.3,
                                                             shrinkA=0, shrinkB=0))
ax.text(21, 26, f"ÖLÇ: {L_STUB:.1f} mm\nana şeridin alt\nkenarından\nstub ucuna\n\n(önce 46 mm kes)",
        ha="right", va="center", fontsize=10.5, color=GRN, fontweight="bold",
        bbox=dict(fc="white", ec="none", alpha=0.85, pad=2))
# genislik
ax.annotate("", (xs0, 28), (xs1, 28), arrowprops=dict(arrowstyle="<|-|>", color=DIM, lw=1, shrinkA=0, shrinkB=0))
ax.text(37, 28,"stub genişliği = 2.91 mm\n(ana şeritle AYNI)", fontsize=9, color=DIM, va="center")
ax.text(66, yl - 6, "ana şerit 2.91 mm", fontsize=9, color=DIM)

ax.text(-10, 68, "Seçenek A — ölçüler nereden nereye alınır (ölçekli değil)", fontsize=14, fontweight="bold")
ax.text(-10, 64.6, "Yeşil ölçüler kesilecek/yapıştırılacak ölçüler. SMA tarafındaki uzunluk sonucu etkilemez.",
        fontsize=9.5, color="#333")
ax.set_xlim(-12, 102); ax.set_ylim(0, 70); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(HERE / "kart_olcu_detay.png", dpi=160, bbox_inches="tight", facecolor="white")
print("ok", D_EDGE, D_CENTER, L_STUB)
