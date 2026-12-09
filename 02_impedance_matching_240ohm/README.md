# Part 2: Matching a 240 Ω Load to 50 Ω

The same 240 Ω chip resistor is matched to a 50 Ω source in two ways: a **lumped LC network at 100 MHz** and a
**single open-circuited stub at 600 MHz**. Each was solved by formula and on a ZY Smith chart, then verified in AWR
Microwave Office with the FR4 microstrip parasitics included. Full write-up (Turkish):
[report/240_Ohm_Esleme_Raporu.pdf](report/240_Ohm_Esleme_Raporu.pdf).

<p>
  <img src="media/board_matching_1.jpg" width="45%" alt="Matching board">
  <img src="media/board_matching_2.jpg" width="45%" alt="Matching board during assembly">
</p>

Unmatched, the load reflects 43 % of the power: Γ = (240 − 50)/(240 + 50) = 0.655, SWR = 4.8.

## On the board

| # | Network | Values | Target |
|---|---|---|---|
| 1 | LC | 10 + 2.7 = 12.7 pF, coil 5 turns | L = 156.7 nH, 100 MHz |
| 2 | LC | 10 + 3.3 = 13.3 pF, coil 5.5 turns | L = 152.5 nH, 100 MHz |
| 3 | LC | 10 + 3.3 = 13.3 pF, coil 4.5 turns | L = 152.5 nH, 100 MHz |
| 4 | Open stub, option B | d = 45.8 mm, stub 90.3 mm | 600 MHz |
| 5 | Open stub, option A | d = 85.0 mm, stub 42.8 mm | 600 MHz |

Three LC versions were built because the hand-wound coils could not be made to an exact inductance in advance; the
one whose |S11| null lands closest to 100 MHz has the right number of turns.

## LC network, 100 MHz

Shunt C across the load (the larger resistance), series L toward the source:

```text
Q   = sqrt(RL/R0 − 1) = sqrt(240/50 − 1) = 1.949
C   = Q / (RL · ω)    = 12.93 pF
L   = Q · R0 / ω      = 155.1 nH
```

On the ZY chart the shunt C moves the load along the g = 0.21 circle to y = 0.21 + j0.41 (z = 1 − j1.95); the series
L then moves it along r = 1 to the centre. With the capacitors on hand (12.7 pF or 13.3 pF) the coil is recomputed
from the parallel RC: 156.7 nH or 152.5 nH, SWR 1.028 or 1.046 at 100 MHz.

Coils: 0.4 mm wire on a 5 mm former. Wheeler's formula `L ≈ 39.4 D² N² / (18 D + 40 ℓ)` (mm, nH) gives about 162,
188 and 137 nH for 5, 5.5 and 4.5 close-wound turns; half a turn changes L by about 20 %.

**AWR (12.7 pF, 156.7 nH):** VSWR 1.028 at 100 MHz, |S11| minimum −38 dB, SWR < 1.5 from 88 to 112 MHz.

![LC Smith chart](figures/smith_lc.svg)

## Single open-stub tuner, 600 MHz

λg = c / (f √εe) = 266.3 mm for the 2.91 mm, 50 Ω line (εe = 3.521). Moving from the load toward the source,
`y(d) = (yL + j t) / (1 + j yL t)` with `t = tan βd`; Re{y} = 1 needs `t = ±√(RL/Z0) = ±2.191`:

| Option | d | y at d | Stub must add | Open stub l |
|---|---|---|---|---|
| A | 0.318 λ = 84.7 mm | 1 − j1.73 | +j1.73 | 0.167 λ = 44.4 mm |
| B | 0.182 λ = 48.4 mm | 1 + j1.73 | −j1.73 | 0.333 λ = 88.7 mm |

The ideal-line answer ignores the T-junction and the fringing field at the open end. Modelling both in AWR (MTEE,
MLEF, 35 µm copper) and re-optimising for minimum |S11| at 600 MHz gives the built dimensions:

| Option | d ideal | d on FR4 (from stub edge) | l ideal | l on FR4 (from line edge) |
|---|---|---|---|---|
| A | 84.7 mm | 85.0 mm | 44.4 mm | 42.8 mm |
| B | 48.4 mm | 45.8 mm | 88.7 mm | 90.3 mm |

**AWR:** VSWR 1.002 at 600 MHz for both, |S11| −61 dB (A) and −62 dB (B); SWR < 1.5 from 576 to 621 MHz (A) and
581 to 625 MHz (B).

A common shortcut pairs d = 0.183 λ with a 0.168 λ stub. That stub is capacitive and adds +j1.75 to y = 1 + j1.75
instead of cancelling it; AWR shows VSWR ≈ 12 at 600 MHz for that pair. Either option above is the correct pairing.

![Stub options on FR4, AWR](figures/grafik_StubAB_VSWR.png)

## Measured results (LibreVNA, 1–1500 MHz)

At 1 MHz, where the matching networks have no effect, both boards read |S11| = 0.652: the bare 240 Ω load
(Γ = 0.655).

| Network | Target | Measured null | At target frequency | VSWR < 1.5 band |
|---|---|---|---|---|
| Open stub, option B | 600 MHz | **600.6 MHz, −26.2 dB** (VSWR 1.10) | Zin = 54.7 + j1.9 Ω, VSWR 1.10 | 586–622 MHz (ideal model 587–628) |
| LC, circuit 3 (13.3 pF, 4.5 turns) | 100 MHz | 108.9 MHz, −16.3 dB (VSWR 1.36) | Zin = 42.0 − j16.8 Ω, VSWR 1.50 | 100–115 MHz |

![Open stub: measured vs ideal model](figures/olcum_stub.png)

**Stub:** the measurement lands on the design frequency and follows the ideal-line model over the whole
400–800 MHz span. The measured file was identified as option B from its second null at 1149 MHz (ideal model: B
1154 MHz, A 1243 MHz) and its bandwidth. The −26 dB null instead of the model's very deep one is most likely line and connector
loss, which the ideal model leaves out.

![LC network: measured vs design](figures/olcum_LC.png)

**LC:** circuit 3 (10 + 3.3 = 13.3 pF, 4.5-turn coil) was measured. The match works (VSWR 1.36 at the null, ≤ 1.5
from 100 to 115 MHz) but the null sits 9 % high. With 13.3 pF, a null at 108.9 MHz corresponds to a series inductance
of about 126 nH instead of the 152.5 nH needed. This is the direction predicted before measuring: Wheeler's formula
gave about 137 nH for 4.5 close-wound turns and a null near 105 MHz; the real coil came out a further ~8 % lower,
within the stated ±10 % of the estimate plus lead effects. Circuits 1 (5 turns, 12.7 pF) and 2 (5.5 turns) were
built with more inductance for exactly this reason. Pressing the turns closer together or adding turns raises L and
moves the null down to 100 MHz. The shallower null also points to coil and capacitor loss that the ideal lumped model
does not include.

## Files

| Path | Contents |
|---|---|
| `smith_ciz.py` | ZY Smith chart constructions and the numbers in `hesap.json` |
| `kart_cizim_hoca.py`, `kart_olcu_detay.py` | Dimensioned board drawings for the stub options (read `stub_olculer.json`, `stub_B_olculer.json`) |
| `awr/Eslestirme.emp` | AWR Microwave Office project (ideal and FR4 models of every network) |
| `measurements/` | LibreVNA `.s2p` files: `LC_matching.s2p`, `TL_matching_stub_B.s2p` |
| `olcum_grafik.py` | Measured vs design plots (`figures/olcum_*.png`) |
| `figures/` | Smith charts, AWR schematics and results, board drawings, measurement plots |
| `report/` | Full report (Turkish) |

```bash
pip install numpy matplotlib
python smith_ciz.py
python kart_cizim_hoca.py
```
