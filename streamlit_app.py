import io
import re
import sys
import wave
from pathlib import Path

import numpy as np
import streamlit as st

SRC_DIR = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC_DIR))

from instrument_store import InstrumentStore
from note_creator import Note
from score import SEQUENCE

SAMPLE_RATE = 44100
DEFAULT_DURATION = 0.25
NOTE_PATTERN = re.compile(r"^([A-G])([#bB]?)(-?\d)$")
PITCH_CLASSES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
REST_NAMES = {"rest", "r", "~", "-"}


def score_to_text(sequence) -> str:
    lines = []
    for name, duration in sequence:
        if name is None:
            lines.append(f"rest {duration:g}")
        else:
            lines.append(f"{name} {duration:g}")
    return "\n".join(lines)


def note_to_frequency(name: str) -> float:
    match = NOTE_PATTERN.fullmatch(name.upper())
    if match is None:
        raise ValueError(f"unknown note '{name}' (try C4, D#4, or Eb3)")

    letter, accidental, octave = match.groups()
    pitch = PITCH_CLASSES[letter]
    if accidental.lower() == "#":
        pitch += 1
    elif accidental.lower() == "b":
        pitch -= 1

    midi = 12 * (int(octave) + 1) + pitch
    return 440.0 * 2 ** ((midi - 69) / 12)


def parse_score(text: str) -> tuple[list[tuple[float | None, float]], list[str]]:
    events: list[tuple[float | None, float]] = []
    errors: list[str] = []

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = re.sub(r"\s+#.*$", "", raw_line).strip()
        if not line or line.startswith("#"):
            continue

        parts = line.split()
        if len(parts) > 2:
            errors.append(f"Line {line_number}: expected 'NOTE [DURATION]'")
            continue

        try:
            token = parts[0].lower()
            frequency = None if token in REST_NAMES else note_to_frequency(parts[0])

            if len(parts) == 2:
                try:
                    duration = float(parts[1])
                except ValueError:
                    raise ValueError(
                        f"invalid duration '{parts[1]}' (use seconds, e.g. 0.5)"
                    ) from None
            else:
                duration = DEFAULT_DURATION

            if duration <= 0:
                raise ValueError("duration must be greater than 0")

            events.append((frequency, duration))
        except ValueError as exc:
            errors.append(f"Line {line_number}: {exc}")

    return events, errors


def synthesize(events, instrument: str, tempo: float) -> np.ndarray:
    pieces = []
    for frequency, duration in events:
        duration = duration / tempo
        if frequency is None:
            pieces.append(np.zeros(int(SAMPLE_RATE * duration), dtype=np.float32))
        else:
            pieces.append(Note(frequency, 0.5, duration, SAMPLE_RATE).build(instrument))
    return np.concatenate(pieces)


def to_wav(samples: np.ndarray, sample_rate: int) -> bytes:
    pcm = np.clip(samples, -1.0, 1.0)
    pcm = (pcm * 32767).astype(np.int16)

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm.tobytes())
    return buffer.getvalue()


DEFAULT_SCORE = score_to_text(SEQUENCE)


def reset_score() -> None:
    st.session_state.notes_text = DEFAULT_SCORE
    st.session_state.audio = None
    st.session_state.audio_label = ""


st.set_page_config(page_title="Soundbox", layout="wide")

if "notes_text" not in st.session_state:
    st.session_state.notes_text = DEFAULT_SCORE
if "audio" not in st.session_state:
    st.session_state.audio = None
    st.session_state.audio_label = ""

st.title("Soundbox")
st.caption("Write a note list, choose an instrument, and synthesize it.")

with st.sidebar:
    st.header("Score format")
    st.markdown(
        "One note per line: `NOTE DURATION` in seconds.\n\n"
        "- `C4 0.5` plays C4 for half a second\n"
        "- `rest 0.25` or `r 0.25` adds silence\n"
        "- `#` starts a comment (put a space before it); `#` in a note name is sharp\n"
        "- Omit the duration for 0.25 seconds"
    )
    st.divider()
    st.button(
        "Reset to Für Elise",
        on_click=reset_score,
        icon=":material/restart_alt:",
        key="reset_score",
    )

with st.form("synth_form"):
    st.subheader("Score")
    notes_text = st.text_area(
        "Note score",
        key="notes_text",
        height=320,
        placeholder="C4 0.5\nE4 0.5\nG4 1.0\nrest 0.5",
    )

    with st.container(horizontal=True):
        instrument = st.selectbox(
            "Instrument",
            options=list(InstrumentStore.PRESETS),
            format_func=lambda name: name.replace("_", " ").title(),
            key="instrument",
        )
        tempo = st.slider(
            "Tempo",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.1,
            help="Higher values play faster.",
            key="tempo",
        )

    submitted = st.form_submit_button(
        "Generate audio",
        type="primary",
        icon=":material/play_arrow:",
        key="play_audio",
    )

if submitted:
    events, errors = parse_score(notes_text)
    if errors:
        st.error("Fix the score before generating:\n\n" + "\n".join(errors))
    elif not events:
        st.warning("The score is empty.")
    else:
        with st.spinner("Synthesizing..."):
            samples = synthesize(events, instrument, tempo)
            audio = to_wav(samples, SAMPLE_RATE)
        duration = len(samples) / SAMPLE_RATE
        st.session_state.audio = audio
        st.session_state.audio_label = (
            f"{instrument.replace('_', ' ').title()} · "
            f"{tempo:.1f}x tempo · {len(events)} events · {duration:.1f}s"
        )

if st.session_state.audio is not None:
    st.divider()
    st.audio(
        st.session_state.audio,
        format="audio/wav",
        alt="Synthesized performance of the note score",
    )
    st.caption(f"Last generated: {st.session_state.audio_label}")
    st.download_button(
        "Download WAV",
        data=st.session_state.audio,
        file_name="soundbox.wav",
        mime="audio/wav",
        icon=":material/download:",
    )