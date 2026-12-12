# Build guide

The PCB comes back from JLCPCB fully assembled. Finishing the radio means winding the antenna
and clamping four off-board parts into the screw terminals. **No soldering iron is needed.**
A printable version with a full-page wiring diagram is in
[AM_TRF_Radio_Assembly_Manual.pdf](AM_TRF_Radio_Assembly_Manual.pdf). The manual describes a
30 cm square loop; the 40 × 22 cm rectangle below is what was built, and it is electrically
equivalent.

![Assembled board](images/photo_assembled_board.jpg)

## 1. Order the board

1. Upload [`fab/am_trf_radio_gerbers.zip`](../fab/am_trf_radio_gerbers.zip) to JLCPCB: 2 layers,
   1.6 mm, any colour.
2. Turn on **PCB Assembly** for the top side and upload
   [`fab/am_trf_radio_JLC_BOM.csv`](../fab/am_trf_radio_JLC_BOM.csv) and
   [`fab/am_trf_radio_JLC_CPL.csv`](../fab/am_trf_radio_JLC_CPL.csv).
3. Make sure the five screw terminals (J1–J5) and RV1 are included. They are through-hole, so
   JLC adds a small THT assembly fee.
4. If JLC asks about terminal orientation in the 3D preview: wire entry faces outward over the
   board edge and the screws are on top.

## 2. Gather the off-board parts

| Item | Qty | Notes |
|---|---|---|
| 18 AWG enamelled (magnet) wire | ≈ 33 m | ≈ 30 m main loop + ≈ 3 m link |
| PTT-223P polyvaricon (60 + 140 pF) | 1 | Or any AM polyvaricon of ≈ 200 pF total |
| Wago 221-412 lever clamps | 2 | Join the polyvaricon tabs to wire |
| 22 AWG solid hookup wire | ≈ 30 cm | Two short jumpers, polyvaricon to J2 |
| 8 Ω speaker, 0.5 W, with wire leads | 1 | 4 Ω also works |
| 9 V battery snap (bare leads) + 9 V battery | 1 + 1 | |
| Knob for the 6 mm pot shaft | 1 | Optional |
| Tools | | Small flat screwdriver (2–2.5 mm), cutters, craft knife or 400-grit paper, tape |

Full list with sources: [bom.md](bom.md) and
[am_trf_radio_offboard_parts.xlsx](am_trf_radio_offboard_parts.xlsx). The spreadsheet's
*Build notes* sheet has a loop-inductance calculator.

## 3. Wind the frame loop antenna

![Frame loop antenna](images/photo_frame_loop_antenna.jpg)

1. Mark out a **40 × 22 cm** rectangle. A frame of four sticks, a piece of cardboard, or (as
   built) just tape at each side to hold a self-supporting bundle all work. Use nothing metallic.
2. Leave a **25 cm free end** and wind **24 turns** of 18 AWG around the rectangle, keeping the
   turns together. Count them on paper.
3. Leave another 25 cm free end. This is the **main coil** (≈ 421 µH).
4. Right beside the main turns, wind **2 more turns** with 25 cm ends at both start and finish.
   This is the **link coil**. Tape it so it stays against the main bundle.
5. Twist each pair of ends loosely together and label them **MAIN** and **LINK**.
6. Scrape the last **8–10 mm** of all four ends until bright copper shows all the way round. The
   enamel is an insulator and the terminals won't make contact through it.

Other loop sizes and the formula are in [design.md](design.md#sizing-the-loop). Fewer turns
moves the whole tuning band up; more turns moves it down.

## 4. Identify the polyvaricon tabs

![Polyvaricon tabs](images/photo_polyvaricon_tabs.jpg)

On the PTT-223P the three tabs sit in a row along one edge:

- **Middle tab = rotor/frame → J2 GND.** It has continuity to the shaft.
- **Two outer tabs = the stators** (one per section). Clamp **both** in one Wago with a jumper
  wire, and run that jumper to **J2 TUNE**.

A continuity meter confirms it: rotor to shaft beeps; the stators beep to nothing. The brass
screws marked C3/C4 are trimmers. Leave them alone for the first power-up.

## 5. Wire it up

Loosen a terminal screw, push the bare end fully into the side opening, tighten, then tug to check
it is held. One wire per opening.

| Terminal | Pin | Connect to | Polarity matters? |
|---|---|---|---|
| J1 | GND | One end of the MAIN coil | No |
| J1 | ANT | Other end of the MAIN coil | No |
| J5 | LK1 | One end of the LINK coil | No |
| J5 | LK2 | Other end of the LINK coil | No |
| J2 | GND | Polyvaricon rotor (middle tab) | — |
| J2 | TUNE | Polyvaricon stators (both outer tabs) | — |
| J3 | SPK+ | Speaker lead | No |
| J3 | GND | Speaker lead | No |
| J4 | GND | Battery snap **black** | **Yes** |
| J4 | +9V | Battery snap **red** | **Yes** |

**Connect the battery last.** The board has no reverse-polarity protection.

## 6. First power-up and tuning

1. Turn RV1 fully anticlockwise, then snap on the battery.
2. Bring the volume up slowly. A soft hiss means the amplifiers are alive. Touching a bare
   terminal screw gives a burst of hum, which is a quick check of the audio chain.
3. Stand the loop **upright** (plane vertical), at least 30 cm from the board, the battery and any
   metal.
4. Turn the polyvaricon slowly. Stations appear over a narrow arc of the knob.
5. **Rotate the loop.** It is loudest edge-on to a transmitter and has a deep null face-on. Use
   the peak for weak stations and the null to reject an interfering one.
6. If the lowest station you want won't tune in with the capacitor fully meshed, add a turn. If
   the top of the band is missing, remove one. Fine adjustments: the C3/C4 trimmers, or slide
   the link turns a few mm away from the main bundle (sharper, quieter) or tighter against it
   (louder, broader).

Expected current: ≈ 5 mA idle, tens of mA at high volume.

## 7. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Nothing at all, no hiss | Battery reversed or not seated; volume at minimum | Check red → +9V and black → GND; turn RV1 clockwise |
| Hiss but no stations | Enamel still on a lead; link coil not connected | Re-scrape until bright; check both LINK ends are held in J5 |
| Stations bunched at one end of the dial | Loop inductance off | Add or remove main turns |
| Tuning drifts when you touch the knob | Rotor and stator swapped on J2 | Middle tab → GND, outer tabs → TUNE |
| Loud hum or howl | Loop lying on the board or near the battery/speaker leads | Move the loop 30 cm+ away and keep leads apart |
| Weak and muffled | Link too loosely coupled | Push the link turns tight against the main bundle |
| Distorted on a strong station | Detector overdriven | Turn the loop edge away from the station or lower the volume |

## Safety

Everything runs from a 9 V battery, so there is no shock hazard and touching the antenna while it
is powered is safe. Disconnect the battery before changing wiring, and during a nearby
thunderstorm. See [design.md](design.md#robustness-notes).
