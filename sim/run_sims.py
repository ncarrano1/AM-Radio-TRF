"""Run every simulation of the as-built radio in ngspice and write the results.

    python3 sim/run_sims.py          # needs ngspice on PATH, numpy, matplotlib

Outputs
    sim/results/summary.json, sim/results/summary.md   numbers quoted in docs/simulation.md
    docs/images/sim_*.png                              figures
    sim/netlists/*.cir                                 LTspice-compatible decks (via gen.py)
"""
import json
import math
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gen

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
IMG = os.path.join(HERE, "..", "docs", "images")
TMP = tempfile.mkdtemp(prefix="am_trf_")
os.makedirs(RES, exist_ok=True)
os.makedirs(IMG, exist_ok=True)

TUNINGS = [550e3, 1000e3, 1300e3]          # Hz, low / mid / high band
EMFS = [20e-6, 50e-6, 100e-6, 200e-6, 500e-6, 1e-3, 2e-3]
R8_CASES = {"R8 = 2.2 MΩ (as built)": 2.2e6, "R8 = 1 MΩ": 1e6, "No R8": None}
F_STATION = 1e6
EMF_FULL = 300e-6


def ngspice(name, text):
    path = os.path.join(TMP, name + ".cir")
    open(path, "w").write(text)
    r = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=TMP)
    if r.returncode != 0:
        raise RuntimeError(name + "\n" + r.stdout[-2000:] + r.stderr[-2000:])
    return r.stdout


def load(name, ncols):
    """wrdata file: [x, y] pairs per vector -> x, (y1, y2, ...)"""
    a = np.loadtxt(os.path.join(TMP, name + ".dat"))
    return a[:, 0], [a[:, 2 * i + 1] for i in range(ncols)]


def tone(t, y, f=1e3, nh=5):
    """Least-squares fit of DC + f + harmonics on a uniform grid: (dc, amp_pk, thd%)."""
    cols = [np.ones_like(t)]
    for k in range(1, nh + 1):
        cols += [np.sin(2 * np.pi * k * f * t), np.cos(2 * np.pi * k * f * t)]
    c = np.linalg.lstsq(np.array(cols).T, y, rcond=None)[0]
    amp = np.hypot(c[1::2], c[2::2])
    return c[0], amp[0], 100 * np.sqrt((amp[1:] ** 2).sum()) / amp[0]


def bw3(f, m_db):
    k = int(np.argmax(m_db))
    lvl = m_db[k] - 3
    lo = k
    while lo > 0 and m_db[lo] > lvl:
        lo -= 1
    hi = k
    while hi < len(m_db) - 1 and m_db[hi] > lvl:
        hi += 1
    fl = np.interp(lvl, [m_db[lo], m_db[lo + 1]], [f[lo], f[lo + 1]])
    fh = np.interp(lvl, [m_db[hi], m_db[hi - 1]], [f[hi], f[hi - 1]])
    return f[k], m_db[k], fh - fl


# ---------------------------------------------------------------- jobs
def job_op():
    body = gen.radio(gen.cpoly_for(F_STATION))
    out = ngspice("op", gen.deck("op", body, ".op", control=(
        "run\nprint v(vcc) v(vrf) v(bias) v(q1_b) v(q1_e) v(q1_c) v(det_in) v(det_out) v(amp_out) i(vbat)")))
    vals = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            try:
                vals[k.strip()] = float(v.split()[0])
            except ValueError:
                pass
    return vals


def job_ac(f):
    body = gen.radio(gen.cpoly_for(f), source="Vant ant 0 0 AC 1")
    name = f"ac_{int(f / 1e3)}k"
    ngspice(name, gen.deck(name, body, ".ac dec 4000 300k 3Meg", control=(
        f"run\nwrdata {name}.dat vm(tank) vm(q1_c)")))
    fr, (tank, col) = load(name, 2)
    return f, fr, tank, col


def job_full():
    body = gen.radio(gen.cpoly_for(F_STATION), source=gen.am_source(EMF_FULL, F_STATION))
    ngspice("full", gen.deck("full", body, ".tran 20n 40m 30m 20n\n.options interp", control=(
        "run\nwrdata full.dat v(ant) v(q1_c) v(det_out) v(aud_in) v(spk) i(vbat)")))
    t, (ant, col, dout, aud, spk, ibat) = load("full", 6)
    return t, ant, col, dout, aud, spk, ibat


def job_sens(label, r8, emf):
    body = gen.radio(gen.cpoly_for(F_STATION), r8=r8, source=gen.am_source(emf, F_STATION))
    name = f"sens_{'none' if r8 is None else int(r8)}_{int(emf * 1e6)}u"
    ngspice(name, gen.deck(name, body, ".tran 20n 6m 4m 20n\n.options interp", control=(
        f"run\nwrdata {name}.dat v(det_out) v(q1_c)")))
    t, (dout, col) = load(name, 2)
    dc, amp, thd = tone(t, dout)
    return label, emf, dc, amp, thd, (col.max() - col.min()) / 2


def job_audio():
    full = gen.radio(gen.cpoly_for(F_STATION))
    power = full.split("* ---------- antenna")[0]
    audio = full.split("* ---------- volume")[1]
    body = power + "Vin det_out 0 DC 0 AC 1\nC5 det_out vol_top 1u\n* ---------- volume" + audio
    ngspice("audio", gen.deck("audio", body, ".ac dec 200 10 200k", control=(
        "run\nwrdata audio.dat vm(spk)")))
    f, (spk,) = load("audio", 1)
    return f, spk


# ---------------------------------------------------------------- run
def main():
    gen.write_ltspice_decks()
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        f_full = ex.submit(job_full)
        f_op = ex.submit(job_op)
        f_ac = [ex.submit(job_ac, f) for f in TUNINGS]
        f_audio = ex.submit(job_audio)
        f_sens = [ex.submit(job_sens, lab, r8, e) for lab, r8 in R8_CASES.items() for e in EMFS]
        op = f_op.result()
        ac = [x.result() for x in f_ac]
        audio = f_audio.result()
        sens = [x.result() for x in f_sens]
        full = f_full.result()

    S = {"assumptions": {
        "L1_uH": gen.LOOP["L1"] * 1e6, "L2_uH": gen.LOOP["L2"] * 1e6, "k": gen.LOOP["k"],
        "Q0_unloaded": gen.LOOP["Q0"], "Cstray_pF": gen.LOOP["Cstray"] * 1e12,
        "Cpoly_range_pF": [gen.CPOLY_MIN * 1e12, gen.CPOLY_MAX * 1e12],
        "emf_uV_per_mV_per_m_at_1MHz": gen.emf_per_field(1e6) * 1e3}}
    S["tuning_range_kHz"] = [gen.f0_for(gen.CPOLY_MAX) / 1e3, gen.f0_for(gen.CPOLY_MIN) / 1e3]

    ic = (op["v(vrf)"] - op["v(q1_c)"]) / 4.7e3
    S["operating_point"] = {
        "Vcc_V": op["v(vcc)"], "Vrf_V": op["v(vrf)"], "Vb_V": op["v(q1_b)"], "Ve_V": op["v(q1_e)"],
        "Vc_V": op["v(q1_c)"], "Ic_mA": ic * 1e3, "det_in_bias_V": op["v(det_in)"],
        "det_out_V": op["v(det_out)"], "amp_out_V": op["v(amp_out)"], "I_battery_mA": -op["i(vbat)"] * 1e3}

    S["selectivity"] = []
    for f, fr, tank, col in ac:
        g = 20 * np.log10(col)
        f0, pk, bw = bw3(fr, g)
        f0t, pkt, bwt = bw3(fr, 20 * np.log10(tank))
        adj = {}
        for d in (10e3, 20e3, 50e3):
            adj[f"{int(d / 1e3)}k"] = pk - 0.5 * (np.interp(f0 - d, fr, g) + np.interp(f0 + d, fr, g))
        S["selectivity"].append({
            "f0_kHz": f0 / 1e3, "Cpoly_pF": gen.cpoly_for(f) * 1e12, "tank_gain_dB": pkt,
            "collector_gain_dB": pk, "bw3_kHz": bw / 1e3, "Q_loaded": f0 / bw,
            "rejection_dB": adj})

    t, ant, col, dout, aud, spk, ibat = full
    w = t >= 30e-3
    _, a_spk, thd_spk = tone(t[w], spk[w])
    _, a_det, thd_det = tone(t[w], dout[w])
    S["full_chain_1MHz_300uV"] = {
        "emf_uV": EMF_FULL * 1e6, "field_mV_per_m": EMF_FULL / gen.emf_per_field(1e6) * 1e3,
        "q1c_carrier_mVpk": (col[w].max() - col[w].min()) / 2 * 1e3,
        "det_out_1k_mVpk": a_det * 1e3, "det_out_thd_pct": thd_det,
        "spk_1k_Vpk": a_spk, "spk_thd_pct": thd_spk, "spk_power_mW": a_spk ** 2 / 2 / 8 * 1e3,
        "I_battery_mA_avg": float(-np.mean(ibat[w]) * 1e3)}

    S["sensitivity"] = [dict(case=l, emf_uV=e * 1e6, det_out_dc_mV=dc * 1e3, det_out_1k_mVpk=a * 1e3,
                             thd_pct=thd, q1c_carrier_mVpk=c * 1e3) for l, e, dc, a, thd, c in sens]

    fa, spk_a = audio
    g = 20 * np.log10(spk_a)
    mid = float(np.interp(1e3, fa, g))
    lo = fa[np.argmax(g > mid - 3)]
    hi = fa[len(g) - 1 - np.argmax(g[::-1] > mid - 3)]
    S["audio_path"] = {"gain_1k_dB": mid, "gain_1k_VV": 10 ** (mid / 20), "f_low_3dB_Hz": float(lo),
                       "f_high_3dB_Hz": float(hi)}

    json.dump(S, open(os.path.join(RES, "summary.json"), "w"), indent=1, default=float)
    write_md(S)
    import plots
    plots.make_all(S, ac, full, audio)
    print(open(os.path.join(RES, "summary.md")).read())


def write_md(S):
    o = S["operating_point"]
    L = ["# Simulation summary (generated by sim/run_sims.py)", "",
         "## DC operating point", "",
         "| Quantity | Value |", "|---|---|",
         f"| Supply after R7 filter (VRF) | {o['Vrf_V']:.2f} V |",
         f"| Q1 base / emitter / collector | {o['Vb_V']:.2f} / {o['Ve_V']:.2f} / {o['Vc_V']:.2f} V |",
         f"| Q1 collector current | {o['Ic_mA']:.2f} mA |",
         f"| Detector bias at det_in (via R8) | {o['det_in_bias_V']*1e3:.0f} mV |",
         f"| LM386 output (self-bias) | {o['amp_out_V']:.2f} V |",
         f"| Battery current, no signal | {o['I_battery_mA']:.1f} mA |", "",
         f"Tuning range with {S['assumptions']['Cpoly_range_pF'][0]:.0f}–{S['assumptions']['Cpoly_range_pF'][1]:.0f} pF: "
         f"{S['tuning_range_kHz'][0]:.0f}–{S['tuning_range_kHz'][1]:.0f} kHz", "",
         "## Selectivity (antenna EMF → Q1 collector)", "",
         "| Tuned to | Cpoly | Tank gain | Collector gain | −3 dB BW | Loaded Q | Rejection ±10 kHz | ±20 kHz | ±50 kHz |",
         "|---|---|---|---|---|---|---|---|---|"]
    for s in S["selectivity"]:
        r = s["rejection_dB"]
        L.append(f"| {s['f0_kHz']:.0f} kHz | {s['Cpoly_pF']:.0f} pF | {s['tank_gain_dB']:.1f} dB | "
                 f"{s['collector_gain_dB']:.1f} dB | {s['bw3_kHz']:.1f} kHz | {s['Q_loaded']:.0f} | "
                 f"{r['10k']:.1f} dB | {r['20k']:.1f} dB | {r['50k']:.1f} dB |")
    fc = S["full_chain_1MHz_300uV"]
    L += ["", f"## Full chain: 1 MHz, {fc['emf_uV']:.0f} µV EMF (≈ {fc['field_mV_per_m']:.1f} mV/m), 50 % AM at 1 kHz", "",
          "| Quantity | Value |", "|---|---|",
          f"| Q1 collector carrier | {fc['q1c_carrier_mVpk']:.1f} mV pk |",
          f"| Detector 1 kHz output | {fc['det_out_1k_mVpk']:.2f} mV pk (THD {fc['det_out_thd_pct']:.1f} %) |",
          f"| Speaker 1 kHz | {fc['spk_1k_Vpk']:.2f} V pk (THD {fc['spk_thd_pct']:.1f} %) |",
          f"| Speaker power | {fc['spk_power_mW']:.1f} mW |",
          f"| Average battery current | {fc['I_battery_mA_avg']:.1f} mA |", "",
          "## Detector sensitivity (1 kHz at det_out, mV pk)", ""]
    cases = list(dict.fromkeys(s["case"] for s in S["sensitivity"]))
    L.append("| Loop EMF | " + " | ".join(cases) + " |")
    L.append("|---|" + "---|" * len(cases))
    for e in sorted(set(s["emf_uV"] for s in S["sensitivity"])):
        row = [next(s for s in S["sensitivity"] if s["case"] == c and s["emf_uV"] == e) for c in cases]
        L.append(f"| {e:.0f} µV | " + " | ".join(f"{r['det_out_1k_mVpk']:.3g}" for r in row) + " |")
    a = S["audio_path"]
    L += ["", "## Audio path (detector output → speaker, volume at max)", "",
          f"Gain at 1 kHz {a['gain_1k_dB']:.1f} dB ({a['gain_1k_VV']:.0f} V/V); "
          f"lower −3 dB corner {a['f_low_3dB_Hz']:.0f} Hz; upper corner "
          + (f"{a['f_high_3dB_Hz']/1e3:.0f} kHz" if a['f_high_3dB_Hz'] < 199e3 else "above the 200 kHz sweep limit")
          + ". (The detector's R5·C4 filter, 7.2 kHz, sets the real audio bandwidth ahead of this.)", ""]
    open(os.path.join(RES, "summary.md"), "w").write("\n".join(L))


if __name__ == "__main__":
    main()
