# Part 1: Microstrip Transmission Lines, Design to Measurement

Six microstrip circuits designed from quasi-static synthesis equations, checked against a lossy ABCD-matrix line
model and AWR Microwave Office, built on 1.6 mm FR4 and measured with a LibreVNA from 10 MHz to 1.5 GHz.
Full report: [English](report/EEE453_Report_EN.pdf), [Türkçe](report/EEE453_Rapor_TR.pdf) (IEEE format).

![The built board](media/board_transmission_lines.jpg)

## Circuits

| # | Circuit | Target Z0 | W (mm) | Length (mm) |
|---|---|---|---|---|
| 1 | Through line | 50 Ω | 2.91 | 200 |
| 2 | Through line | 75 Ω | 1.34 | 200 |
| 3 | Through line | 35 Ω | 5.07 | 200 |
| 4 | Quarter-wave transformer, 27 Ω load → 50 Ω at 625 MHz | 36.74 Ω | 4.73 | 62.57 (λg/4) |
| 5 | Short-circuited 50 Ω line | 50 Ω | 2.91 | 105 |
| 6 | Open-circuited 50 Ω line | 50 Ω | 2.91 | 100 |

## Method

1. **Synthesis:** W/d from the narrow-strip (W/d < 2) or wide-strip (W/d > 2) expressions, then εe and Z0
   recomputed for the rounded widths ([`matlab/boyut_hesabi.m`](matlab/boyut_hesabi.m)).
2. **Line model:** R, L, G, C per unit length from conductor and dielectric attenuation; the ABCD matrix of each
   section gives the S-parameters for 50 Ω ports, and terminated lines use
   `Zin = Z0 (ZL + Z0 tanh γl) / (Z0 + ZL tanh γl)` ([`hesap_grafikleri.py`](hesap_grafikleri.py),
   [`matlab/devre1.m`](matlab/devre1.m)…[`devre6.m`](matlab/devre6.m)).
3. **Simulation:** the same circuits in AWR Microwave Office ([`awr/EEE453_Proje.emp`](awr/EEE453_Proje.emp));
   exported traces in [`awr_results/`](awr_results).
4. **Measurement:** LibreVNA, 10–1500 MHz ([`measurements/`](measurements)).
5. **Fitting:** [`olcum_uydurma.py`](olcum_uydurma.py) fits the parasitics that explain the measured shifts.

![Circuit 3: measured vs calculated](plots/report/meas_C3_35ohm.png)

## Results

| Circuit | Quantity | Calculated | Measured |
|---|---|---|---|
| #1 50 Ω | max \|S11\| | 0.008 | 0.201 |
| #1 50 Ω | \|S21\| at 1.5 GHz | −1.05 dB | −0.95 dB |
| #2 75 Ω | first \|S11\| null | 411 MHz | 412 MHz |
| #3 35 Ω | first \|S11\| null | 390 MHz | 391 MHz |
| #4 transformer | SWR at 625 MHz | 1.016 | 1.601 |
| #4 transformer | frequency of minimum SWR | 625 MHz | 445 MHz |
| #5 short-circuited | first \|Zin\| peak | 380 MHz | 295 MHz |
| #6 open-circuited | first \|Zin\| null | 400 MHz | 373 MHz |

- Calculation and AWR agree to within 0.01 in peak |S11| and 1 % in resonance frequency.
- The mismatched lines (#2, #3) match the calculation to 2–5 % in their |S11| nulls.
- The open line resonates about 6 % low, as if it were ~6 mm longer: SMA centre pin, solder and fringing at the open
  end.
- The transformer and the short-circuited line shift the most. Both are explained by the wires that tie the load and
  the short to the ground plane: about 4 nH and 12 nH in series with the load reproduce the measurements. At a few
  hundred megahertz a short wire is already a circuit element.

## Files

| Path | Contents |
|---|---|
| `matlab/` | Per-circuit calculations and Smith chart sketches (run in MATLAB, MATLAB Mobile or Octave; no toolboxes) |
| `hesap_grafikleri.py` | Python line model; calculation vs AWR plots |
| `report_figures.py` | Report figures (calculated, AWR and measured on one plot) and `plots/report/numbers.json` |
| `olcum.py`, `olcum_model.py`, `olcum_uydurma.py` | Touchstone reader, line model helpers and the parasitic fit |
| `awr/`, `awr_results/` | AWR Microwave Office project and exported traces |
| `measurements/` | LibreVNA `.s2p` files (`C1_50ohm` … `C6_Open`) and LibreVNA-GUI screenshots |
| `plots/report/` | Every figure used in the report |
| `report/` | Final report, English and Turkish |

```bash
pip install numpy matplotlib
python report_figures.py              # regenerates plots/report/
python olcum_uydurma.py measurements  # parasitic fit
```

## References

1. D. M. Pozar, *Microwave Engineering*, 4th ed., Wiley, 2012.
2. EEE453 Microwave Techniques lecture notes 1–10, İstanbul Ticaret University, Fall 2026.
3. Cadence, *AWR Design Environment: Microwave Office*, v25.1.
