# Soundbox

An audio synthesiser built from scratch in Python, exploring the fundamentals of digital audio synthesis: additive harmonics, ADSR envelopes, and digital filtering.

---

## What it does

Soundbox generates musical notes programmatically by approximating how real instruments produce sound. Given a frequency, amplitude, and duration, it builds an audio signal by:

1. **Summing harmonic overtones**: real instruments don't produce a single frequency but a series of overtones. Soundbox replicates this using additive synthesis, stacking harmonics weighted by a waveform-specific profile (`1/n` for sawtooth, `1/n²` for triangle, odd harmonics only for square/triangle, and a single fundamental for sine).
2. **Shaping with an ADSR envelope**: attack, decay, sustain, and release control the life cycle of a note, giving each instrument its characteristic feel.
3. **Filtering**: a one-pole low-pass filter that removes harsh high frequencies, adding warmth to the sound.
4. **Vibrato**: a slow, subtle frequency modulation on sustained notes (violin) keeps them alive; the other instruments stay steady.

---

## Project structure

```
soundbox/
├── src/
│   ├── ADSR.py               # ADSR envelope generator (optional curved decay)
│   ├── filter.py             # Low-pass filter
│   ├── instrument_store.py   # Instrument presets (wave, harmonics, filter, vibrato, ADSR)
│   ├── main.py               # CLI entry point: plays the default sequence
│   ├── note_creator.py       # Orchestrates the full synthesis pipeline
│   ├── score.py              # Note frequencies and the default Für Elise sequence
│   └── wave_generator.py     # Raw oscillators: sine, square, sawtooth, triangle
├── requirements.txt          # Runtime, test, and plot dependencies for pip
├── scripts/
│   ├── plot_timbres.py       # Generates envelope and spectrum plots
│   └── setup.py              # One-command setup (uv or pip venv)
├── tests/                    # pytest test suite
├── docs/
│   └── plots/                # Example plots
├── streamlit_app.py          # Browser-based score editor and synth
├── pyproject.toml
└── .gitignore
```

---

## How the pipeline works

```
Oscillator → Harmonic summation → Normalize → Vibrato → Filter → ADSR → Audio output
```

Each stage is a separate, independently testable module. No stage knows about the others: they communicate only through numpy arrays.

---

## Instrument presets

| Instrument      | Wave type | Harmonics | Filter (`a`) | Character                    |
| --------------- | --------- | --------- | -------------- | ---------------------------- |
| Piano           | Triangle  | 8         | 0.80           | Curved decay, no vibrato     |
| Acoustic guitar | Sawtooth  | 6         | 0.50           | Curved decay, no vibrato     |
| Violin          | Sawtooth  | 15        | 0.50           | 5 Hz vibrato, 0.5% depth     |
| Flute           | Sine      | 1         | 0.35           | Fundamental only, no vibrato |

---

## Fidelity and limitations

This is an additive synthesis approximation, not a physical model of an instrument. It can imitate the pitch, rough harmonic content, and general envelope of a note, but it cannot reproduce an exact instrumental sound.

A lot of what makes an instrument recognizable comes from things this model does not synthesize: the excitation (bow, pick, breath, hammer), noise-like and transient attacks, the instrument's material and body/soundboard resonances, inharmonicity, and subtle variation between performances. The presets here use fixed harmonic profiles, one filter, and an ADSR envelope per note, so they capture the general family of a sound rather than a specific instrument or recording.

Exact duplication would generally require physical modeling (string/modal/reed models), noise and transient layers, time-varying resonant filters, or sampled/granular audio; even then, the "same" instrument changes with player, registration, room, and touch.

---

## Installation

Requires Python 3.12+. uv is recommended: one command installs the runtime and test/plot dependencies and locks versions.

```bash
uv sync
```

You do not need to run separate pip install commands.

If you prefer a single setup command, run the included setup script; it uses uv when available and otherwise creates `.venv` and installs everything with pip:

```bash
python scripts/setup.py
```

Or install manually with pip. For everything (app, tests, plots):

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

`requirements.txt` includes the runtime and test/plot dependencies, so installing it is enough for the CLI, app, tests, and plots. `uv.lock` is the exact lock used by uv.

The CLI plays audio through the default sound device, so an output device is needed; the web app runs in a browser.

Then run the CLI or the web app. With uv:

```bash
uv run python src/main.py
uv run streamlit run streamlit_app.py
```

With the pip venv activated:

```bash
python src/main.py
streamlit run streamlit_app.py
```

---

## Score format

The CLI plays the built-in Für Elise score. The Streamlit app accepts a list of notes, one per line:

```text
C4 0.5
E4 0.5
G4 1.0
rest 0.25
```

- `NOTE` is a note name such as `C4`, `D#4`, or `Eb3`; `#` is sharp and `b` is flat.
- The optional duration is in seconds; omitting it uses 0.25 seconds.
- `rest`, `r`, `~`, or `-` adds silence (for example, `rest 0.25`).
- A `#` after whitespace starts a comment; blank lines and lines starting with `#` are ignored. A `#` inside a note name is a sharp (`D#4`), so put a space before a comment.
- The Streamlit tempo slider scales every duration; higher values play faster.

---

## Tests

Run from the project root with `uv run pytest` so the project environment (including pytest, Streamlit, numpy, and matplotlib) is used:

```bash
uv sync
uv run pytest
```

The suite covers ADSR envelopes (including short notes and curved decay), harmonic profiles, filter brightness, vibrato isolation, full-score builds, the CLI, the Streamlit app, and plot generation.

### Individual files

Run one file with `uv run pytest tests/test_filter.py`, or execute it directly:

```bash
python -u tests/test_filter.py
```

Direct runs add `src/` to `sys.path` and invoke pytest. For `test_app.py` and `test_plots.py`, use the project environment because they import Streamlit/matplotlib:

```bash
uv run python tests/test_app.py
# or
.venv\Scripts\python.exe tests/test_app.py
```

### Troubleshooting

- `ModuleNotFoundError: No module named 'streamlit'` (or another project dependency): you ran `pytest` with a global/system Python. Use `uv run pytest` from the project root, or on Windows `.venv\Scripts\python.exe -m pytest`. Run `uv sync` first if `.venv` is missing or out of date.
- `ModuleNotFoundError: No module named 'streamlit'` or `'matplotlib'` when running `test_app.py`/`test_plots.py` directly: use `uv run python tests/test_app.py` or `.venv\Scripts\python.exe ...` so the file runs under the project interpreter. The direct-run bootstrap fixes local imports, not missing third-party packages.
- `ModuleNotFoundError: No module named 'ADSR'` or `'src'`: run from the project root. Tests import modules flat from `src/`; there is no `src/__init__.py`, and `tests/conftest.py`, `tests/_bootstrap.py`, and `pythonpath = ["src"]` add `src/` to `sys.path`. In VS Code, select the project environment (`.venv\Scripts\python.exe` or the uv environment) before using the Testing panel.
- Run a single file with `uv run pytest tests/test_adsr.py`.

---

## Plots

```bash
uv run python scripts/plot_timbres.py
```

This writes `docs/plots/envelopes.png` and `docs/plots/harmonic_spectra.png`.

![ADSR envelopes](docs/plots/envelopes.png)

![Harmonic spectra](docs/plots/harmonic_spectra.png)

---

## What I learned

- How digital audio works at the sample level
- Additive synthesis and the Fourier basis of timbre
- ADSR envelope design using the idea of a deterministic state machine and sample-accurate phase budgeting
- Filter design and the Nyquist limit
- How instrument character emerges from the combination of wave shape, harmonics, filtering, and envelope
- Testing synthesis output with pytest, including spectral and envelope assertions

---

## Planned improvements

- FM synthesis for more realistic timbres
- More realistic instrument models: physical/string/modal modeling, noise and transient layers, and body resonance (or sampled/granular sources)
- Reverb and stereo
- A melody generator based on group theory (mapping algebraic structures to musical sequences)
- To turn this to a backend server that sends audio as numpy arrays via API calls to help in building my future webapps based on audios.
