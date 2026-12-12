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

```mermaid
flowchart LR
    A["Frame loop<br/>24 t, 421 µH"] -->|"tank"| T["Polyvaricon<br/>15–195 pF"]
    A -->|"2-turn link<br/>≈ 9 : 1 step-down"| Q["RF amp<br/>MMBT3904, ≈ 44 dB"]
    Q --> D["Envelope detector<br/>voltage doubler + R8 bias"]
    D --> V["Volume<br/>RV1 10 k"]
    V --> U["LM386<br/>gain 200"]
    U --> S["Speaker 8 Ω"]
    B["9 V battery"] --> F["R7 / C12<br/>RF supply filter"] --> Q
    B --> U
```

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
| [Simulation results](docs/simulation.md) | ngspice model, tuning and selectivity, transient waveforms, detector sensitivity, audio response |
| [Build guide](docs/build.md) | Ordering, winding the loop, wiring the terminals, first power-up, troubleshooting |
| [Bill of materials](docs/bom.md) | On-board parts (JLCPCB/LCSC) and off-board parts |
| [Assembly manual (PDF)](docs/AM_TRF_Radio_Assembly_Manual.pdf) | Printable 7-page build manual with wiring diagram |

## Repository layout

```
hardware/   KiCad project (schematic, PCB, project file), schematic PDF, DRC report
fab/        JLCPCB production files: Gerber zip (+ unzipped), BOM, CPL, assembly drawing
sim/        ngspice model of the as-built radio, run script, LTspice-compatible netlists, results
docs/       Design notes, simulation write-up, build guide, BOM, images, assembly manual,
            off-board parts spreadsheet
tools/      Python helpers used during layout (per-pad GND vias, silkscreen block frames)
```

## Ordering boards

Upload `fab/am_trf_radio_gerbers.zip` to JLCPCB (2 layers, 1.6 mm), turn on PCB assembly for the
top side, then upload `fab/am_trf_radio_JLC_BOM.csv` and `fab/am_trf_radio_JLC_CPL.csv`. The five
screw terminals and RV1 are through-hole, so JLC's THT assembly option has to be on. See
[docs/bom.md](docs/bom.md) for part numbers and substitutes.

## Re-running the simulations

```bash
sudo apt install ngspice          # or: brew install ngspice
pip install numpy matplotlib
python3 sim/run_sims.py           # about 30 s; rewrites sim/results/ and docs/images/sim_*.png
```

The decks in `sim/netlists/` also open directly in LTspice.
