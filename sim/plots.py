"""Figures for docs/simulation.md (called by run_sims.py)."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

import gen

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "images")

# Categorical slots 1-3 (validated together for CVD + contrast); text never uses series colors.
SERIES = ["#257de0", "#f47230", "#00b894"]
TEXT, TEXT2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
    "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "axes.titlecolor": TEXT,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "grid.linestyle": "-",
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "xtick.direction": "out", "ytick.direction": "out",
    "lines.linewidth": 1.6, "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
    "legend.frameon": False, "legend.labelcolor": TEXT,
})


def khz(x, _):
    return f"{x / 1e3:g}"


def subtitle(ax, text):
    ax.text(0, 1.02, text, transform=ax.transAxes, color=TEXT2, fontsize=9, va="bottom")


def selectivity(S, ac):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for i, ((f, fr, tank, col), s) in enumerate(zip(ac, S["selectivity"])):
        g = 20 * np.log10(col)
        ax.plot(fr, g, color=SERIES[i], label=f"Tuned to {s['f0_kHz']:.0f} kHz")
        k = int(np.argmax(g))
        ax.plot(fr[k], g[k], "o", ms=6, color=SERIES[i], mec=SURFACE, mew=1.5, zorder=5)
        off, ha = [((0, 10), "center"), ((-9, 0), "right"), ((9, 0), "left")][i]
        ax.annotate(f"{s['f0_kHz']:.0f} kHz\nBW {s['bw3_kHz']:.1f} kHz, Q {s['Q_loaded']:.0f}",
                    (fr[k], g[k]), xytext=off, textcoords="offset points", ha=ha,
                    va="bottom" if i == 0 else "center", fontsize=8.5, color=TEXT)
    ax.set_xscale("log")
    ax.set_xlim(300e3, 3e6)
    ax.set_ylim(0, 80)
    ax.xaxis.set_major_formatter(FuncFormatter(khz))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xticks([300e3, 500e3, 700e3, 1e6, 1.5e6, 2e6, 3e6])
    ax.set_xlabel("Frequency (kHz)")
    ax.set_ylabel("Gain, loop EMF → Q1 collector (dB)")
    ax.set_title("Tuning and selectivity", pad=22)
    subtitle(ax, "AC sweep at three polyvaricon settings; 40×22 cm loop, 24+2 turns, unloaded Q 250 assumed")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "sim_selectivity.png"), dpi=150)
    plt.close(fig)


def waveforms(S, full):
    t, ant, col, dout, aud, spk, ibat = full
    w = (t >= 30e-3) & (t <= 35e-3)
    tm = (t[w] - 30e-3) * 1e3
    panels = [
        (ant[w] * 1e6, "Loop EMF (µV)", "Station: 1 MHz carrier, 50 % AM at 1 kHz, 300 µV EMF"),
        ((col[w] - col[w].mean()) * 1e3, "Q1 collector, AC (mV)", "After the tuned loop and RF amplifier"),
        (dout[w] * 1e3, "Detector out (mV)", "Voltage-doubler envelope detector (D1/D2, R5/C4)"),
        (spk[w], "Speaker (V)", "LM386 output into 8 Ω"),
    ]
    fig, axs = plt.subplots(4, 1, figsize=(9, 8.2), sharex=True)
    for ax, (y, lab, note) in zip(axs, panels):
        ax.plot(tm, y, color=SERIES[0], lw=0.9 if "EMF" in lab or "collector" in lab else 1.6,
                rasterized=True)
        ax.set_ylabel(lab)
        ax.text(0.005, 0.97, note, transform=ax.transAxes, fontsize=8.5, color=TEXT2, va="top",
                bbox=dict(fc=SURFACE, ec="none", pad=1.5))
        lo, hi = y.min(), y.max()
        ax.set_ylim(lo - 0.08 * (hi - lo), hi + 0.30 * (hi - lo))
    axs[-1].set_xlabel("Time (ms), after 30 ms of settling")
    axs[0].set_title("Antenna to speaker, transient", pad=10)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "sim_waveforms.png"), dpi=150)
    plt.close(fig)


def sensitivity(S):
    fig, ax = plt.subplots(figsize=(9, 5))
    cases = list(dict.fromkeys(s["case"] for s in S["sensitivity"]))
    for i, c in enumerate(cases):
        pts = sorted((s["emf_uV"], s["det_out_1k_mVpk"]) for s in S["sensitivity"] if s["case"] == c)
        x, y = zip(*pts)
        ax.plot(x, y, "-o", color=SERIES[i], ms=6, mec=SURFACE, mew=1.5, label=c)
        ax.annotate(c, (x[2], y[2]), xytext=(8, -2 if i else 6), textcoords="offset points",
                    fontsize=8.5, color=TEXT, va="top" if i else "bottom")
    ax.set_xscale("log")
    ax.set_yscale("log")
    plain = FuncFormatter(lambda v, _: f"{v:g}")
    ax.xaxis.set_major_formatter(plain)
    ax.yaxis.set_major_formatter(plain)
    ax.set_xlabel("Loop EMF at 1 MHz (µV)")
    ax.set_ylabel("1 kHz audio at detector output (mV pk)")
    ax.legend(loc="lower right")
    conv = S["assumptions"]["emf_uV_per_mV_per_m_at_1MHz"]
    top = ax.secondary_xaxis("top", functions=(lambda e: e / conv, lambda E: E * conv))
    top.set_xlabel("Equivalent field strength (mV/m)", color=TEXT2)
    top.tick_params(colors=TEXT2)
    top.xaxis.set_major_formatter(plain)
    top.spines["top"].set_visible(False)
    ax.set_title("Why R8 is there: detector sensitivity", pad=58)
    ax.text(0, 1.165, "Transient sweep, 50 % AM. R8 trickle-biases D2 to its knee so weak stations are detected",
            transform=ax.transAxes, color=TEXT2, fontsize=9, va="bottom")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "sim_sensitivity.png"), dpi=150)
    plt.close(fig)


def audio(S, aud):
    f, spk = aud
    g = 20 * np.log10(spk)
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.plot(f, g, color=SERIES[0])
    fc = 1 / (2 * np.pi * 10e3 * 2.2e-9)
    ax.axvline(fc, color=TEXT2, lw=1.2, ls=(0, (6, 4)))
    ax.text(fc * 1.06, g.max() - 14, f"Detector R5·C4 corner\n{fc / 1e3:.1f} kHz", fontsize=8.5,
            color=TEXT2, va="top")
    a = S["audio_path"]
    ax.annotate(f"{a['gain_1k_dB']:.1f} dB at 1 kHz", (1e3, a["gain_1k_dB"]), xytext=(0, -18),
                textcoords="offset points", ha="center", fontsize=8.5, color=TEXT)
    ax.plot(1e3, a["gain_1k_dB"], "o", ms=6, color=SERIES[0], mec=SURFACE, mew=1.5, zorder=5)
    ax.set_xscale("log")
    ax.set_xlim(10, 200e3)
    ax.set_ylim(g.max() - 40, g.max() + 6)
    ax.xaxis.set_major_locator(LogLocator(base=10))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}" if x < 1e3 else f"{x / 1e3:g}k"))
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Gain, detector out → speaker (dB)")
    ax.set_title("Audio path response, volume at maximum", pad=22)
    subtitle(ax, "AC sweep: C5, RV1, LM386 (gain set to 200 by C7), C8 into an 8 Ω / 0.1 mH speaker")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "sim_audio_response.png"), dpi=150)
    plt.close(fig)


def make_all(S, ac, full, aud):
    selectivity(S, ac)
    waveforms(S, full)
    sensitivity(S)
    audio(S, aud)
