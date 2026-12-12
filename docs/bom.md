# Bill of materials

## On the PCB (assembled by JLCPCB)

Source files: [`fab/am_trf_radio_JLC_BOM.csv`](../fab/am_trf_radio_JLC_BOM.csv) and
[`fab/am_trf_radio_JLC_CPL.csv`](../fab/am_trf_radio_JLC_CPL.csv). LCSC part numbers were in
stock when the REV A order was placed. Check stock again before reordering.

| Ref | Value | Package | LCSC | Notes |
|---|---|---|---|---|
| C1, C2, C11 | 100 nF 50 V X7R | 0603 | C14663 | Bias bypass, emitter bypass, supply HF decoupling |
| C3 | 10 nF 50 V X7R | 0603 | C57112 | RF coupling to the detector |
| C4 | 2.2 nF 50 V X7R | 0603 | C1588 | Detector filter (τ = 22 µs with R5) |
| C5 | 1 µF 25 V X5R | 0603 | C15849 | Audio coupling to the volume pot |
| C9 | 47 nF 50 V X7R | 0603 | C1623 | Zobel |
| C6, C7 | 10 µF 16 V electrolytic | 5 × 5.4 mm | C335978 | LM386 bypass and gain-200 capacitor |
| C10, C12 | 100 µF 16 V electrolytic | 6.3 mm | C37308 | Battery bulk; RF supply filter. Alt: C3339 |
| C8 | 220 µF 16 V electrolytic | 6.3 × 7.7 mm | C3342 | Speaker output coupling |
| D1, D2 | 1N4148W | SOD-123 | C81598 | Voltage-doubler detector |
| Q1 | MMBT3904 | SOT-23 | C20526 | RF amplifier |
| U1 | LM386MX-1 | SOIC-8 | C23573 | Audio amplifier |
| R1 | 47 k 1 % | 0603 | C25819 | Q1 base bias |
| R2, R5 | 10 k 1 % | 0603 | C25804 | Q1 base bias; detector load |
| R3 | 1 k 1 % | 0603 | C21190 | Q1 emitter |
| R4 | 4.7 k 1 % | 0603 | C23162 | Q1 collector load |
| R6 | 10 Ω 1 % | 0603 | C22859 | Zobel |
| R7 | 100 Ω 1 % | 0603 | C22775 | RF supply filter |
| R8 | 2.2 MΩ 1 % | 0603 | matched by JLC | Detector trickle bias |
| J1–J5 | KF350-3.5-2P screw terminal, 3.5 mm | THT | C474892 | J1 + J5 together form the 4-way antenna terminal. Alt: C8421, Phoenix 1984617 |
| RV1 | 10 k potentiometer, 9 mm vertical | THT | C202373 | Alps RK09K1130 series, linear taper |

## Off the PCB (no soldering)

| Item | Connects to | Qty | Suggested part |
|---|---|---|---|
| Frame loop antenna, 40 × 22 cm, 24 + 2 turns | J1 + J5 | 1 | ≈ 33 m of 18 AWG enamelled wire |
| Tuning capacitor | J2 | 1 | ProTechTrader PTT-223P polyvaricon (60 + 140 pF) |
| Lever clamps | Polyvaricon tabs → J2 | 2 | Wago 221-412 |
| Solid hookup wire | J2 jumpers | ≈ 30 cm | 22 AWG solid |
| Speaker with wire leads | J3 | 1 | 8 Ω, 0.5 W, e.g. Adafruit 1313 |
| 9 V battery snap with bare leads | J4 | 1 | e.g. Adafruit 80 |
| 9 V battery | J4 | 1 | Alkaline |
| Knob | RV1 | 1 | Fits a 6 mm shaft |

### Antenna alternatives

The board takes any AM antenna with a main winding of ≈ 400–470 µH and a link winding of about
1/10 the turns:

- Pre-wound ferrite loopstick with a secondary coil, e.g. the "Crystal Radio L1: 350–570 µH,
  L2: 9–16 µH, 10 × 140 mm" two-pack sold on eBay.
- A flat 525 µH loopstick with a separate 10-turn coupling coil (sold on Etsy).
- A Mix-61 ferrite rod wound by hand: ≈ 102 turns for 470 µH plus a 10-turn link.

Prices, links and the loop calculator are in
[am_trf_radio_offboard_parts.xlsx](am_trf_radio_offboard_parts.xlsx).
