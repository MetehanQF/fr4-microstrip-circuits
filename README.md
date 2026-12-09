# Microstrip Circuits on FR4: Transmission Lines and Impedance Matching

Planar microwave circuits designed by hand, verified in Cadence AWR Microwave Office, built with copper tape,
SMA connectors and hand-wound coils on 1.6 mm FR4, and measured with a **LibreVNA** vector network analyzer.
Work for **EEE453 Microwave Techniques**, Fall 2026.

| Part | What | Status |
|---|---|---|
| [`01_transmission_lines`](01_transmission_lines) | Term project: 50/75/35 Ω lines, a quarter-wave transformer and short/open stubs, 10 MHz–1.5 GHz | Designed, simulated, built and **measured** |
| [`02_impedance_matching_240ohm`](02_impedance_matching_240ohm) | Matching a 240 Ω load to 50 Ω: an LC network at 100 MHz and single open-stub tuners at 600 MHz | Designed, simulated, built and **measured**: stub null at 600.6 MHz (−26 dB), LC (4.5-turn coil) null at 108.9 MHz |

<p>
  <img src="01_transmission_lines/media/board_transmission_lines.jpg" width="32%" alt="Transmission line board">
  <img src="02_impedance_matching_240ohm/media/board_matching_1.jpg" width="32%" alt="Matching board">
</p>

Common substrate: FR4, εr = 4.7, tan δ = 0.02, h = 1.6 mm, 35 µm copper; a 50 Ω line is 2.91 mm wide.

## Tools

- **Calculation:** MATLAB/Octave scripts and Python (NumPy, Matplotlib) implementing the quasi-static microstrip
  equations, a lossy ABCD-matrix line model and Smith chart constructions.
- **Simulation:** Cadence AWR Microwave Office (`*.emp` projects included).
- **Measurement:** LibreVNA, Touchstone `.s2p` files included.

## License

MIT ([LICENSE](LICENSE)).
