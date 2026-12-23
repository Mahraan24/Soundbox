import argparse
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from instrument_store import InstrumentStore
from note_creator import Note

SR = 44100
F0 = 440.0
DURATION = 2.0
ANALYSIS_START = 0.5
ANALYSIS_LENGTH = 0.5


def envelope_curve(instrument, duration=DURATION):
    return InstrumentStore.get(instrument).to_adsr(duration, SR).envelope()


def harmonic_amplitudes(
    instrument,
    duration=DURATION,
    start=ANALYSIS_START,
    length=ANALYSIS_LENGTH,
    f0=F0,
):
    audio = Note(
        f0, 0.5, duration, SR, vibrato_rate=0.0, vibrato_depth=0.0
    ).build(instrument)
    start_sample = int(start * SR)
    end_sample = int((start + length) * SR)
    segment = audio[start_sample:end_sample] * np.hanning(end_sample - start_sample)
    spectrum = np.abs(np.fft.rfft(segment))
    freqs = np.fft.rfftfreq(end_sample - start_sample, 1 / SR)
    amplitudes = np.array(
        [spectrum[np.argmin(np.abs(freqs - f0 * n))] for n in range(1, 17)]
    )
    return amplitudes / amplitudes[0]


def plot_envelopes(output_path):
    t = np.arange(int(SR * DURATION)) / SR
    fig, ax = plt.subplots(figsize=(10, 5))

    for name in InstrumentStore.PRESETS:
        ax.plot(
            t,
            envelope_curve(name),
            linewidth=1.8,
            label=name.replace("_", " ").title(),
        )

    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    ax.set_title("ADSR envelopes for a 2-second note")
    ax.set_ylim(-0.05, 1.05)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_harmonic_spectra(output_path):
    harmonics = np.arange(1, 17)
    fig, ax = plt.subplots(figsize=(10, 5))

    for name in InstrumentStore.PRESETS:
        ax.plot(
            harmonics,
            harmonic_amplitudes(name),
            marker="o",
            markersize=3,
            linewidth=1.5,
            label=name.replace("_", " ").title(),
        )

    ax.set_xlabel("Harmonic number")
    ax.set_ylabel("Amplitude relative to fundamental")
    ax.set_title("Harmonic spectra for A4 (0.5-1.0 s)")
    ax.set_xticks(harmonics)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Plot instrument envelopes and spectra.")
    parser.add_argument("--output-dir", type=Path, default=Path("docs/plots"))
    args = parser.parse_args(argv)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    envelopes_path = args.output_dir / "envelopes.png"
    spectra_path = args.output_dir / "harmonic_spectra.png"

    plot_envelopes(envelopes_path)
    plot_harmonic_spectra(spectra_path)

    print(f"Wrote {envelopes_path}")
    print(f"Wrote {spectra_path}")


if __name__ == "__main__":
    main()