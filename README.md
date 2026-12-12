# AM TRF Radio Receiver

A tuned-radio-frequency (TRF) AM broadcast receiver on a 66 × 42 mm two-layer PCB. A hand-wound
frame-loop antenna and a polyvaricon tune the station, one transistor amplifies it, a diode
voltage doubler recovers the audio, and an LM386 drives a speaker from a 9 V battery.

The board was designed so that **nothing needs soldering**: JLCPCB assembles every part, the
through-hole screw terminals and volume pot included, and the antenna, tuning capacitor, speaker
and battery all clamp into screw terminals.

**Status: REV A built and working.** It receives local AM stations. Rotating the loop peaks one
station or nulls another.

![Assembled REV A board wired to the speaker, battery snap and tuning capacitor](docs/images/photo_assembled_board.jpg)

## At a glance

| | |
|---|---|
| Architecture | Loop antenna + tuned tank → common-emitter RF amp (MMBT3904) → voltage-doubler envelope detector (2 × 1N4148W) → LM386 audio amp (gain 200) → 8 Ω speaker |
| Antenna | Air-core frame loop, 40 × 22 cm: 24 turns of 18 AWG main winding (≈ 421 µH) plus a 2-turn link |
| Tuning | PTT-223P polyvaricon, both AM sections in parallel; ≈ 530–1310 kHz (simulated) |
| Selectivity | −3 dB bandwidth 4.5–11 kHz across the band (simulated, unloaded loop Q of 250 assumed) |
| Audio | ≈ 58 mW into 8 Ω from a 6.8 mV/m station (simulated) |
| Supply | 9 V battery, ≈ 5 mA idle |
| PCB | 66 × 42 mm, 2 layers, solid bottom ground plane, 4 × M3 holes, fully JLCPCB-assembled |

## Block diagram

![Block diagram](docs/images/block_diagram.svg)

## Photos

| Assembled board | Frame loop antenna | Polyvaricon terminals |
|---|---|---|
| ![Assembled board](docs/images/photo_assembled_board.jpg) | ![Frame loop antenna](docs/images/photo_frame_loop_antenna.jpg) | ![Polyvaricon tabs](docs/images/photo_polyvaricon_tabs.jpg) |

## Schematic and layout

![Schematic](docs/images/schematic.png)

| Top | Bottom (mirrored) |
|---|---|
| ![PCB top](docs/images/pcb_top_layout.png) | ![PCB bottom](docs/images/pcb_bottom_layout.png) |

The full schematic is in [`hardware/am_trf_radio_schematic.pdf`](hardware/am_trf_radio_schematic.pdf).

## Documentation

| Document | Contents |
|---|---|
| [Design decisions](docs/design.md) | Every block, the equations behind each value, alternatives considered, known limitations |
| [Simulation results](docs/simulation.md) | ngspice model, tuning and selectivity, transient waveforms, detector sensitivity, audio response (regenerate with `python3 sim/run_sims.py`) |
| [Bill of materials](docs/bom.md) | On-board parts (JLCPCB/LCSC) and off-board parts |

## Repository layout

```
hardware/   KiCad project (schematic, PCB, project file), schematic PDF, DRC report
fab/        JLCPCB production files: Gerber zip (+ unzipped), BOM, CPL, assembly drawing
sim/        ngspice model of the as-built radio, run script, LTspice-compatible netlists, results
docs/       Design notes, simulation write-up, BOM, images, off-board parts spreadsheet
tools/      Python helpers used during layout (per-pad GND vias, silkscreen block frames)
```
