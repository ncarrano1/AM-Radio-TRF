# Design decisions

This document walks through the radio block by block: what each part does, how the values were
picked, and what was considered and rejected. Simulation numbers are from
[simulation.md](simulation.md). Reference designators match
[`hardware/am_trf_radio.kicad_sch`](../hardware/am_trf_radio.kicad_sch).

![Schematic](images/schematic.png)

- [Goals](#goals)
- [Why a TRF receiver](#why-a-trf-receiver)
- [Antenna and tuning](#antenna-and-tuning)
- [RF amplifier](#rf-amplifier)
- [Envelope detector and R8](#envelope-detector-and-r8)
- [Audio amplifier](#audio-amplifier)
- [Power](#power)
- [Zero-solder build](#zero-solder-build)
- [PCB layout](#pcb-layout)
- [Robustness notes](#robustness-notes)
- [Known limitations and REV B ideas](#known-limitations-and-rev-b-ideas)

## Goals

1. Receive the AM broadcast band (530–1700 kHz) through a speaker, tunable by hand.
2. Keep the circuit simple: one transistor, one IC, no oscillator to align.
3. Every on-board part must be in stock at JLCPCB/LCSC.
4. **No hand soldering at all**: JLCPCB assembles the whole board, and everything off-board
   attaches without solder.
5. A board that looks like a finished product: tidy block layout, labelled terminals.

## Why a TRF receiver

The starting idea was *antenna → band-pass filter → amplifier → speaker*. A bare amplifier
cannot work, because an AM signal has to be **demodulated**: the audio lives in the carrier's
envelope, and a speaker cannot follow a 1 MHz carrier. The smallest complete receiver is
therefore:

| Option | Why not / why |
|---|---|
| Crystal set (tuned circuit + diode + earphone) | No power and no gain. It needs a long outdoor antenna and a high-impedance earphone, so it cannot drive a speaker. |
| Superheterodyne | Best selectivity, but it needs a local oscillator, mixer, IF filter and alignment. Far more parts than the goal allows. |
| **TRF (chosen)** | One tuned circuit sets the station, an RF stage lifts the signal above the detector's diode knee, then audio gain drives a speaker. Nothing to align. |

The cost of a TRF is selectivity: one tuned circuit cannot fully separate stations 10 kHz apart.
That trade is accepted for REV A. The loop's directivity helps in practice (see below).

## Antenna and tuning

### The tuned circuit

The main winding of the loop (L1) and the polyvaricon (J2) form a parallel resonant tank:

$$f_0 = \frac{1}{2\pi\sqrt{L\ (C_\text{poly} + C_\text{stray})}}$$

The PTT-223P polyvaricon has two AM sections (≈ 60 pF and ≈ 140 pF). Both are paralleled for
the widest swing, ≈ 15–195 pF, plus about 20 pF of loop self-capacitance and wiring. That
capacitance ratio of about 6:1 gives a frequency ratio of only about 2.5:1, so **no single
inductance covers 530–1700 kHz with this capacitor**. The inductance was chosen to put the
range where most stations are:

| L1 | Tuning range (simulated) |
|---|---|
| 421 µH (as built, 24 turns) | ≈ 530–1310 kHz |
| ≈ 290 µH (20 turns) | ≈ 640–1580 kHz |

A 365 pF air-variable (or a 2 × 365 pF dual-gang in parallel) would cover the whole band in one
sweep and needs only about 120 µH. That is a REV B option.

The C3/C4 trimmers on the back of the polyvaricon add up to ≈ 15 pF each and can nudge the
bottom of the band down slightly without rewinding the loop.

### Ferrite loopstick → air-core frame loop

The first design used a ferrite loopstick: ≈ 330 µH on a rod with a 10:1 link winding. The
LTspice/ngspice decks were built around it, and the schematic's text notes still describe that
version. For the build, an **air-core frame loop** wound from 18 AWG enamelled wire already on
hand replaced it:

- **More signal.** The induced EMF of a loop is

  $$\mathcal{E} = 2\pi\ \frac{N A}{\lambda}\ E \approx 44\ \mu\text{V per mV/m at 1 MHz}$$

  for 24 turns on 40 × 22 cm (A = 0.088 m²).
- **Higher Q.** An air-core loop of thick wire has lower loss than a small ferrite coil, and Q
  sets selectivity.
- **No parts to buy.**

The cost is size, and a pickup pattern that is strongly directional. The pattern is a figure-8
that peaks when the loop's edge points at the transmitter and nulls when its face does. That
turned out to be useful: rotating the loop picks one station and rejects another.

### Sizing the loop

The inductance of an N-turn single-layer band on a frame was computed turn by turn: the
self-inductance of each rectangular turn plus the mutual inductance of every pair of turns at
1.3 mm pitch. For a square of side *a* with winding width w = N·p, the closed form

$$L \approx \frac{2\mu_0 N^2 a}{\pi}\left(\ln\frac{a}{w} + 0.73\right)$$

agrees with the turn-by-turn result within about 2 %. It is the calculator in
[`am_trf_radio_offboard_parts.xlsx`](am_trf_radio_offboard_parts.xlsx).

Shapes considered for 18 AWG:

| Loop | Turns for ≈ 410–420 µH | Wire | Signal vs 30 cm square |
|---|---|---|---|
| 30 × 30 cm square | 24 | ≈ 30 m | reference |
| **40 × 22 cm rectangle (built)** | **24** | **≈ 30 m** | **≈ same (98 % of the area)** |
| 21.6 cm (8.5″) circle | 35 (+3 link) | ≈ 24 m | ≈ −4 dB |
| 8.5 cm circle (solenoid, 98 mm long) | 89 (+5 link over the middle) | ≈ 24 m | ≈ −13 dB |

Shape barely matters up to about 2:1 sides. Past 3:1 you spend wire for nothing.

![Frame loop antenna as built](images/photo_frame_loop_antenna.jpg)

The as-built loop is a self-supporting taped bundle rather than a single neat layer on a frame.
That raises its self-capacitance a little and shifts L by a few percent from the calculated
single-layer value. Both effects only move the tuning range slightly.

### Why a main winding *and* a link winding

It is one antenna wound as a transformer:

- The **main winding** with the polyvaricon is the frequency-selective tank. At resonance its
  impedance is very high: $R_p = Q_0\ \omega L \approx 250 \times 2.6\ \text{k}\Omega \approx 660\ \text{k}\Omega$.
- Q1's base and bias network look like about 2.5 kΩ. Connected straight across the tank, that
  would collapse the loaded Q to about 1, and every station would arrive at once.
- The **2-turn link** steps the impedance down by
  $n = \sqrt{L_1/L_2} \approx 9.3$ (k ≈ 0.59). The transistor then appears to the tank as about
  $n^2 \times 2.5\ \text{k}\Omega \approx 215\ \text{k}\Omega$, so the loaded Q stays around
  120–145 in simulation.

The link also isolates the tank from Q1's input capacitance and keeps the tank out of the bias
path. Changing the link from 2 turns to 3 trades selectivity for signal.

## RF amplifier

A common-emitter MMBT3904 fed from the link winding.

| Item | Value | Reasoning |
|---|---|---|
| Base bias R1/R2 | 47 k / 10 k | $V_B = V_\text{RF}\ \frac{R_2}{R_1+R_2} \approx 1.6\ \text{V}$. Stiff enough that β spread doesn't move the operating point. C1 (100 nF) grounds the cold end of the link at RF. |
| Emitter R3 | 1 k | $I_C \approx (V_B - 0.65)/R_3 \approx 0.9\ \text{mA}$ (simulated 0.84 mA) |
| Emitter bypass C2 | 100 nF | 1.6 Ω at 1 MHz, so full gain at RF while R3 still stabilises DC |
| Collector load R4 | 4.7 k | Puts the collector near mid-rail (4.9 V simulated) for maximum swing |
| Gain | ≈ 44 dB | $A_v \approx g_m R_4 = (I_C/V_T)\ R_4 \approx 160$ |
| Output coupling C3 | 10 nF | 16 Ω at 1 MHz into the detector |

The RF gain exists to lift the signal above the silicon diodes' ≈ 0.3–0.6 V knee. Without it,
the detector would only respond to very strong stations.

## Envelope detector and R8

A **voltage-doubler** detector: D1 clamps the RF swing at det_in so it sits above ground, and D2
peak-detects into R5 ‖ C4. The output is about twice the RF envelope amplitude, which doubles
the audio compared with a single-diode detector.

The R5·C4 time constant has to smooth the carrier but still follow the modulation without
"diagonal clipping":

$$\frac{1}{f_c} \ll \tau \le \frac{\sqrt{1-m^2}}{2\pi f_m m}, \qquad \tau = R_5 C_4 = 10\ \text{k}\Omega \times 2.2\ \text{nF} = 22\ \mu\text{s}$$

1 µs ≪ 22 µs ≤ 24 µs (m = 0.8, f_m = 5 kHz). The same RC is also the audio's 7.2 kHz low-pass
corner. C5 (1 µF) blocks the detector's DC from the volume pot.

### R8: the decision that mattered most

Simulating the first version showed a cliff: below a few hundred µV of loop EMF, the 1N4148s
never reach their knee and the detector output collapses (square-law, then nothing). **R8
(2.2 MΩ from the filtered rail to det_in)** trickle-biases D2 to the edge of conduction,
≈ 0.37 V at det_in. Small RF swings then modulate an already-conducting diode.

| Loop EMF at 1 MHz | 1 kHz detector output, with R8 = 2.2 MΩ | without R8 | Gain from R8 |
|---|---|---|---|
| 50 µV (≈ 1.1 mV/m) | 0.23 mV | 0.0006 mV | ≈ 350× |
| 100 µV (≈ 2.3 mV/m) | 0.85 mV | 0.0027 mV | ≈ 310× |
| 500 µV (≈ 11 mV/m) | 9.8 mV | 0.31 mV | ≈ 30× |
| 2 mV (≈ 45 mV/m) | 133 mV | 140 mV | none (strong signal) |

![Detector sensitivity with and without R8](images/sim_sensitivity.png)

1 MΩ and 2.2 MΩ perform within about 10–20 % of each other in the current model. 2.2 MΩ was
picked when the design was run against the ferrite antenna, to keep the bias current and the
detector's DC loading low. Either value works. Remove R8 and the radio only hears the very
strongest local stations.

## Audio amplifier

| Part | Value | Reasoning |
|---|---|---|
| RV1 | 10 kΩ, RK09K vertical | Volume, between C5 and the LM386 input. The fitted JLC part (C202373) is linear taper. A log taper would feel more even. |
| U1 | LM386MX-1 | Simple, rail-friendly 9 V audio amp in SOIC-8, in stock at LCSC |
| C7 | 10 µF, pins 1–8 | Bypasses the internal 1.35 kΩ, so gain goes from 20 to 200 (46 dB). Simulated: 45.6 dB. |
| C6 | 10 µF on BYPASS (pin 7) | Improves supply rejection, which matters with a 9 V battery feeding both stages |
| R6 + C9 | 10 Ω + 47 nF Zobel | Keeps the LM386 stable into the speaker's inductive load |
| C8 | 220 µF | Output coupling: $f_{-3\ \text{dB}} = 1/(2\pi \cdot 8\ \Omega \cdot 220\ \mu\text{F}) \approx 90\ \text{Hz}$. Together with C7 the simulated low-end corner is 160 Hz, fine for a small speaker. |

Total gain from the antenna EMF to the speaker is roughly 60 dB of RF gain (tank Q plus Q1) and
46 dB of audio gain, with the detector between them.

## Power

| Part | Reasoning |
|---|---|
| 9 V battery on J4 | One cell, no regulator needed. The LM386 runs from 4–12 V. |
| C10 100 µF + C11 100 nF | Bulk and HF decoupling where the battery enters. A tired 9 V battery has several ohms of internal resistance. |
| R7 100 Ω + C12 100 µF | RC low-pass (16 Hz) feeding the RF stage. The LM386 pulls large audio currents from the shared battery, and without this filter the ripple would feed back into Q1 and the detector bias and cause motorboating. The drop is only ≈ 0.1 V at 1 mA. |

Current draw: about 5 mA idle (≈ 4 mA LM386 quiescent + ≈ 1 mA RF stage), rising with volume.

## Zero-solder build

The constraint was no soldering anywhere. On the board:

- Every part, the through-hole ones included (five screw terminals and RV1), is in the JLCPCB
  BOM/CPL. JLC assembles THT parts for a small extra fee.
- Off-board connections all use **3.5 mm screw terminals**: one part, KF350-3.5-2P (LCSC
  C474892), for all five positions. The antenna needs four contacts. The 4-way KF350 went out of
  stock during ordering, so J1 (GND/ANT) and J5 (LK1/LK2) are two 2-way blocks side by side.
  They gang into one 4-way strip.
- The polyvaricon's solder tabs connect through **Wago 221 lever clamps** with a short solid-wire
  jumper to J2. Both stator tabs (the outer ones) go in one clamp; the rotor tab (the middle one)
  goes to GND.

![Polyvaricon tabs: outer two are the stators, middle is the rotor](images/photo_polyvaricon_tabs.jpg)

- Enamelled wire is stripped by scraping and clamps directly in the terminals.

During ordering, JLCPCB asked to confirm the orientation of J1–J5 in the 3D render. The intended
orientation is wire entry facing outward over the board edge, screws on top.

## PCB layout

![PCB top](images/pcb_top_layout.png)

| Decision | Reason |
|---|---|
| 66 × 42 mm, 2 layers, 3 mm corner radius, 4 × M3 holes | Compact enough to mount in a small box, big enough for a clean block layout and terminals along the edges |
| Silkscreen block frames matching the schematic (Envelope detector, RF amplifier, Volume, Power, Audio amplifier) | Readable board, "looks like a product" goal |
| All off-board terminals on the bottom edge (antenna, tuning, battery) and the speaker on the right edge | Wires leave the board in one direction. Every pin is labelled on the silkscreen. |
| RF section (antenna terminals → Q1 → detector) kept short and on the left, away from the LM386 | Short RF path, less audio-to-RF coupling |
| Solid GND pour on B.Cu, and every top-side GND pad gets its own via to it | Low-impedance ground, no long ground traces on top |
| No thermal reliefs on the pour | Solid pad connections. All soldering is done by machine, so heat-sinking into the pour isn't a problem. |
| Net classes: power nets (+9V, GND, VRF, LM386 output) 0.5 mm; signal 0.25 mm | Current capacity where it matters, density elsewhere |
| Reference designators moved to the fab layer | Cleaner silkscreen. The assembly drawing (`fab/am_trf_radio_assembly_top.pdf`) still has them. |

![PCB bottom (mirrored)](images/pcb_bottom_layout.png)

DRC ([`hardware/drc_report.txt`](../hardware/drc_report.txt)): **0 errors, 0 unconnected
items**. The 9 warnings are cosmetic: 5 terminal-block silkscreen outlines clipped at the board
edge (the blocks deliberately overhang it), and 4 mounting-hole footprints flagged as differing
from the library copy.

The helper scripts in [`tools/`](../tools) did the repetitive layout work: per-pad GND vias
(`gndvia.py`) and silkscreen block frames (`silk.py`).

## Robustness notes

- **Touching the antenna** is safe. The loop is a passive LC circuit that never sees the 9 V
  rail, and the link transformer isolates Q1. A hand on the loop adds a few pF and detunes it
  slightly. Touching a bare terminal adds 60 Hz hum.
- **Nearby lightning**: no mains connection and no outdoor wire, so the only coupling is magnetic
  through the loop:
  $V \approx N A \frac{\mu_0}{2\pi r}\frac{dI}{dt} \approx \frac{42\ \text{kV·m}}{r}$
  (rough upper bound). That is harmless at 1 km and a risk to Q1 within about 100 m. Optional
  cheap protection is two 1N4148s anti-parallel across J5. A direct hit damages anything.

## Known limitations and REV B ideas

| Limitation | REV B option |
|---|---|
| A single tuned circuit gives ≈ 10 dB rejection at ±10 kHz, so strong locals spread across the dial | Second tuned stage, or a regenerative detector |
| The 223P can't cover 530–1700 kHz in one sweep | 365 pF air-variable, or varactor tuning |
| No reverse-polarity protection on J4 | Series Schottky or P-FET |
| The schematic's text notes still describe the ferrite-loopstick version (330 µH, JST-PH battery connector) | Update the notes to the frame loop and screw terminals |
| RV1 is linear taper | Log-taper RK09K |
| Loop Q is assumed (250), not measured | Measure the loop's resonance and bandwidth with a signal generator and update `sim/gen.py` |
