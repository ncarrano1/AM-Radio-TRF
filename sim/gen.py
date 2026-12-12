"""SPICE model of the as-built AM TRF radio (hardware/am_trf_radio.kicad_sch, REV A).

Node names follow the schematic nets: tank, bias, q1_b, q1_c, q1_e, det_in, det_out,
vol_top, aud_in, amp_out, spk, vrf, vcc.

The same netlist text runs in ngspice (used by run_sims.py) and in LTspice
(the decks written to sim/netlists/ open directly with File > Open).
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- antenna
# As built: rectangular air-core frame loop, 40 cm x 22 cm, 24 turns of 18 AWG
# enamelled wire (main) + 2 turns alongside it (link). L and k are from a
# turn-by-turn filament calculation (see docs/design.md); Q0 is an assumption.
LOOP = dict(
    L1=421e-6,      # main winding, H
    L2=4.9e-6,      # link winding, H  (n = sqrt(L1/L2) ~ 9.3)
    k=0.59,         # main-to-link coupling
    Q0=250,         # assumed unloaded Q of the loop at 1 MHz (not measured)
    Cstray=20e-12,  # loop self-capacitance + leads + board, F
    turns=24,
    area=0.40 * 0.22,  # m^2
)
CPOLY_MIN, CPOLY_MAX = 15e-12, 195e-12   # PTT-223P, both AM sections paralleled


def rloss(f0=1e6):
    return 2 * math.pi * f0 * LOOP["L1"] / LOOP["Q0"]


def cpoly_for(f):
    """Polyvaricon setting that tunes the tank to f (Hz)."""
    return 1 / ((2 * math.pi * f) ** 2 * LOOP["L1"]) - LOOP["Cstray"]


def f0_for(cpoly):
    return 1 / (2 * math.pi * math.sqrt(LOOP["L1"] * (cpoly + LOOP["Cstray"])))


def emf_per_field(f):
    """Loop EMF (V) per 1 V/m of incident field at frequency f: 2*pi*N*A/lambda."""
    lam = 3e8 / f
    return 2 * math.pi * LOOP["turns"] * LOOP["area"] / lam


MODELS = r"""
* ---------- device models ----------
* MMBT3904 = 2N3904 die (standard Fairchild/ON model)
.model MMBT3904 NPN(IS=6.734f XTI=3 EG=1.11 VAF=74.03 BF=416.4 NE=1.259 ISE=6.734f IKF=66.78m XTB=1.5
+ BR=.7371 NC=2 ISC=0 IKR=0 RC=1 CJC=3.638p MJC=.3085 VJC=.75 FC=.5 CJE=4.493p MJE=.2593 VJE=.75
+ TR=239.5n TF=301.2p ITF=.4 VTF=4 XTF=2 RB=10)
* 1N4148W (same die as 1N4148)
.model D1N4148 D(IS=4.352n N=1.906 BV=110 IBV=0.0001 RS=0.6458 CJO=0.7048p VJ=0.869 M=0.03 FC=0.5 TT=3.48n)

* ---------- LM386 behavioral macromodel ----------
* Pins: inp inn g1(pin1) g8(pin8) out vs(pin6)   (pin4 = global ground)
* Gain = 2*15k / (150 + 1.35k||Z_pin1-8)  ->  20 open, 200 with a large cap across pins 1-8
* 50k input resistors to ground, output self-biases to Vs/2, swing limited ~0.9 V from rails,
* 300 kHz bandwidth pole, 4 mA quiescent, supply current follows sourced output current.
.subckt LM386 inp inn g1 g8 out vs
Rinp inp 0 50k
Rinn inn 0 50k
E1 ea 0 inp inn 1
R150 ea g1 150
R1350 g1 g8 1350
Vsen g8 0 0
B1 x 0 V=30000*I(Vsen)
Rp x xp 1k
Cp xp 0 530p
B2 o1 0 V=min(max(V(vs)/2+V(xp),0.9),V(vs)-0.9)
Vo o1 o2 0
Ro o2 out 0.4
Iq vs 0 4m
Bsup vs 0 I=max(I(Vo),0)
.ends LM386
"""


def radio(cpoly, r8=2.2e6, vol=1.0, source="Vant ant 0 0", audio=True):
    """Full radio netlist body (no analysis card).

    cpoly : polyvaricon capacitance, F
    r8    : detector trickle-bias resistor, ohms (None = not fitted)
    vol   : volume wiper position, 0..1 (fraction of the 10k track below the wiper)
    source: the element that drives node 'ant' (EMF in series with the loop)
    """
    rtop = max(10e3 * (1 - vol), 1e-3)
    rbot = max(10e3 * vol, 1e-3)
    r8_line = f"R8 vrf det_in {r8:g}" if r8 else "* R8 not fitted"
    s = f"""
* ---------- power input ----------
Vbat vbat 0 9
Rbat vbat vcc 1.5
C10 vcc c10e 100u
Rc10 c10e 0 0.3
C11 vcc 0 100n
* ---------- supply filter ----------
R7 vcc vrf 100
C12 vrf c12e 100u
Rc12 c12e 0 0.3
* ---------- antenna / tuning: 40x22 cm frame loop, 24 + 2 turns ----------
{source}
Rloop ant n1 {rloss():.3f}
L1 n1 tank {LOOP['L1']:g}
Cstray tank 0 {LOOP['Cstray']:g}
Cpoly tank 0 {cpoly:.4g}
L2 bias lk {LOOP['L2']:g}
Rlink lk q1_b 0.05
K1 L1 L2 {LOOP['k']}
* ---------- RF amplifier ----------
R1 vrf bias 47k
R2 bias 0 10k
C1 bias 0 100n
Q1 q1_c q1_b q1_e MMBT3904
R3 q1_e 0 1k
C2 q1_e 0 100n
R4 vrf q1_c 4.7k
C3 q1_c det_in 10n
* ---------- envelope detector (voltage doubler) ----------
{r8_line}
D1 0 det_in D1N4148
D2 det_in det_out D1N4148
R5 det_out 0 10k
C4 det_out 0 2.2n
C5 det_out vol_top 1u
"""
    if audio:
        s += f"""* ---------- volume + audio amplifier ----------
RV1a vol_top aud_in {rtop:g}
RV1b aud_in 0 {rbot:g}
XU1 aud_in 0 gain1 gain8 amp_out vcc LM386
C7 gain1 gain8 10u
C6 byp 0 10u
Rbyp vcc byp 15k
R6 amp_out zobel 10
C9 zobel 0 47n
C8 amp_out spk 220u
* ---------- speaker: 8 ohm, ~0.1 mH voice coil ----------
Rspk spk spkl 8
Lspk spkl 0 0.1m
"""
    else:
        s += "RV1 vol_top 0 10k\n"
    return s


def am_source(vant, fc, m=0.5, ftone=1e3):
    return (f"Bant ant 0 V={vant:g}*(1+{m}*sin(2*pi*{ftone:g}*time))"
            f"*sin(2*pi*{fc:g}*time)")


def deck(title, body, analysis, control=None):
    out = f"* {title}\n" + MODELS + body + analysis + "\n"
    if control:
        out += ".control\n" + control + "\n.endc\n"
    return out + ".end\n"


def write_ltspice_decks(outdir=os.path.join(HERE, "netlists")):
    """LTspice-compatible decks (use .step), mirroring what run_sims.py runs in ngspice."""
    os.makedirs(outdir, exist_ok=True)
    hdr = ("Generated by sim/gen.py. Opens directly in LTspice (File > Open); run_sims.py runs the same circuit in ngspice.\n"
           "* Antenna = 40x22 cm frame loop, 24 + 2 turns (L1=421u, L2=4.9u, k=0.59, Q0 ~250 assumed).\n")
    tunings = [550e3, 1000e3, 1300e3]
    steps = " ".join(f"{cpoly_for(f) * 1e12:.1f}p" for f in tunings)
    body = radio(0, source="Vant ant 0 0 AC 1").replace("Cpoly tank 0 0", "Cpoly tank 0 {Cp}")
    open(os.path.join(outdir, "tuning_ac.cir"), "w").write(deck(
        "AM TRF radio - tuning / selectivity AC sweep. " + hdr + "* Plot V(tank) and V(q1_c) per volt of loop EMF.",
        ".param Cp=66p\n" + body,
        f".step param Cp list {steps}\n.ac dec 2000 300k 3Meg"))
    f = 1e6
    body = radio(cpoly_for(f), source=am_source(300e-6, f))
    open(os.path.join(outdir, "full_chain_tran.cir"), "w").write(deck(
        "AM TRF radio - full chain, 1 MHz station, 300 uV EMF, 50% AM at 1 kHz. " + hdr +
        "* Plot V(q1_c), V(det_out), V(spk); look at 30-40 ms after the coupling caps settle.",
        body, ".tran 20n 40m 0 20n"))
    body = radio(cpoly_for(f), source=am_source(1, f).replace("V=1*", "V={Vant}*"))
    open(os.path.join(outdir, "sensitivity_tran.cir"), "w").write(deck(
        "AM TRF radio - detector sensitivity sweep (R8 = 2.2M fitted; comment it out to compare). " + hdr +
        "* Plot V(det_out) for each step.",
        ".param Vant=100u\n" + body,
        ".step param Vant list 20u 50u 100u 200u 500u 1m 2m\n.tran 20n 6m 0 20n"))
    return outdir


if __name__ == "__main__":
    for fr in (530e3, 1000e3, 1700e3):
        print(f"{fr/1e3:.0f} kHz -> Cpoly {cpoly_for(fr)*1e12:.1f} pF")
    print(f"band with {CPOLY_MIN*1e12:.0f}-{CPOLY_MAX*1e12:.0f} pF: "
          f"{f0_for(CPOLY_MAX)/1e3:.0f}-{f0_for(CPOLY_MIN)/1e3:.0f} kHz")
    print(f"loop loss {rloss():.1f} ohm, EMF per mV/m at 1 MHz: {emf_per_field(1e6)*1e3:.1f} uV")
    print("wrote", write_ltspice_decks())
