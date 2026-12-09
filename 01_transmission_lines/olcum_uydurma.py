"""Olcume uydurma (build_report.py FIT degerleri buradan). Kullanim: python olcum_uydurma.py measurements
200 mm hatlar, #4 l=63.57 mm + toprak L, #5 105 mm + tel L, #6 100 mm + uc payi."""
import sys, math, importlib.util
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("a", Path(__file__).parent / "olcum_model.py")
a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
D = Path(sys.argv[1]); db, ext, zin, s2, at, g2z = a.db, a.ext, a.zin, a.s2, a.at, a.g2z
C0 = 2.99792458e8

for key, W in (("C1_50ohm", 2.91e-3), ("C2_75ohm", 1.34e-3), ("C3_35ohm", 5.07e-3)):
    f, S = a.read_s2p(D / f"{key}.s2p"); b = (f >= 10e6) & (f <= 1.5e9)
    m11 = db(S["S11"]); m21 = db(S["S21"])
    c11, c21 = s2(f, W, 0.200)
    print(f"\n{key}: hesap 200mm cukur {[round(f[i]/1e6) for i in ext(db(c11), f, 'min', k=1)]} "
          f"tepe {[round(f[i]/1e6) for i in ext(db(c11), f, 'max', k=1)]} |S11|max {np.abs(c11[b]).max():.3f} "
          f"S21@1.5G {db(c21)[-1]:.2f}  S21@625 {at(f, db(c21), 625e6):.2f}")
    nm = [round(f[i]/1e6) for i in ext(m11, f, "min") if m11[i] < -15]
    print(f"   olcum cukur {nm}, |S11|max {np.abs(S['S11'][b]).max():.3f} @ {f[b][np.abs(S['S11'][b]).argmax()]/1e6:.0f}, "
          f"S21@1.5G {m21[-1]:.2f} S21@625 {at(f, m21, 625e6):.2f}")
    best = (1e9, None)
    for er in np.arange(4.0, 5.01, 0.02):
        for Ls in np.arange(0, 2.51e-9, 0.1e-9):
            c, _ = s2(f[b], W, 0.200, er, Ls)
            e = np.mean((np.maximum(db(c), -40) - np.maximum(m11[b], -40))**2)
            if e < best[0]:
                best = (e, (er, Ls))
    er, Ls = best[1]
    c, _ = s2(f, W, 0.200, er, Ls)
    print(f"   UYDURMA er={er:.2f} Ls={Ls*1e9:.1f} nH rms {math.sqrt(best[0]):.1f} dB -> cukur {[round(f[i]/1e6) for i in ext(db(c), f, 'min', k=1)]}")
    # olculen tepelerdeki Zin -> hattin gercek Z0'i (Zin = Z0^2/50)
    pk = [i for i in ext(m11, f, "max") if m11[i] > -14 and f[i] < 800e6]
    for i in pk:
        z = g2z(S["S11"][i]).real
        print(f"   tepe {f[i]/1e6:.0f} MHz Zin {z:.1f} -> Z0 ~ {math.sqrt(z*50):.1f} ohm")
    for Wx in (W*0.9, W, W*1.1, W*1.2):
        print(f"     W={Wx*1e3:.2f} -> Z0 {a.ms(Wx, 4.7)[0]:.1f}")

f, S = a.read_s2p(D / "C4_QWT.s2p"); m = (f >= 10e6) & (f <= 1.2e9); G = abs(S["S11"][m])
for l in (62.57e-3, 63.57e-3):
    best = (1e9, None)
    for L in np.arange(0, 15.01e-9, 0.25e-9):
        c = zin(f[m], 4.73e-3, l, 27 + 1j*2*np.pi*f[m]*L)
        e = np.mean((abs((c-50)/(c+50)) - G)**2)
        if e < best[0]:
            best = (e, L)
    L = best[1]; c = zin(f, 4.73e-3, l, 27 + 1j*2*np.pi*f*L)
    sw = (1+abs((c-50)/(c+50)))/(1-abs((c-50)/(c+50))); mm = (f > 10e6) & (f < 1.2e9)
    j = np.argmin(np.where(mm, sw, 99))
    print(f"\nC4 l={l*1e3:.2f}: L={L*1e9:.2f} nH rms {math.sqrt(best[0]):.3f} -> SWR min {sw[j]:.2f} @ {f[j]/1e6:.0f}, SWR@625 {at(f, sw, 625e6):.2f}, X_L@625 {2*np.pi*625e6*L:.1f} ohm")

f, S = a.read_s2p(D / "C5_Short.s2p"); b = (f >= 10e6) & (f <= 1.5e9); zm = np.log(abs(g2z(S["S11"][b])))
best = (1e9, None)
for L in np.arange(0, 20.01e-9, 0.1e-9):
    c = zin(f[b], 2.91e-3, 0.105, 1j*2*np.pi*f[b]*L)
    e = np.mean((np.log(abs(c)) - zm)**2)
    if e < best[0]:
        best = (e, L)
L5 = best[1]; c = abs(zin(f, 2.91e-3, 0.105, 1j*2*np.pi*f*L5))
print(f"\nC5: L={L5*1e9:.1f} nH rms {math.sqrt(best[0]):.3f} -> tepe {[round(f[i]/1e6) for i in ext(c, f, 'max', k=1)]} cukur {[round(f[i]/1e6) for i in ext(c, f, 'min', k=1)]} X@380 {2*np.pi*380e6*L5:.0f} ohm")
z0, ee = a.ms(2.91e-3, 4.7)
print(f"   esdeger ek boy L*vp/Z0 = {L5*C0/math.sqrt(ee)/z0*1e3:.1f} mm")

f, S = a.read_s2p(D / "C6_Open.s2p"); b = (f >= 10e6) & (f <= 1.5e9); zm = np.log(abs(g2z(S["S11"][b])))
best = (1e9, None)
for dl in np.arange(0, 15.01e-3, 0.25e-3):
    c = zin(f[b], 2.91e-3, 0.100 + dl, None)
    e = np.mean((np.log(abs(c)) - zm)**2)
    if e < best[0]:
        best = (e, dl)
dl = best[1]; c = abs(zin(f, 2.91e-3, 0.100 + dl, None))
print(f"\nC6: ek boy {dl*1e3:.2f} mm rms {math.sqrt(best[0]):.3f} -> cukur {[round(f[i]/1e6) for i in ext(c, f, 'min', k=1)]} tepe {[round(f[i]/1e6) for i in ext(c, f, 'max', k=1)]}")
Zm = g2z(S["S11"]); print(f"   C(10 MHz) olcum {-1/(2*np.pi*10e6*at(f, Zm.imag, 10e6))*1e12:.1f} pF, hesap {0.100*math.sqrt(ee)/(z0*C0)*1e12:.1f} pF")

