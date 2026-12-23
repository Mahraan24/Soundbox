if __name__ == "__main__":
    import _bootstrap

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"
SCORE = "C4 0.25\nE4 0.25\nG4 0.25\nC5 0.5\nrest 0.25"


def run_session(instrument=None, score=SCORE, submit=True):
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()

    if score is not None:
        at.text_area(key="notes_text").set_value(score)
    if instrument is not None:
        at.selectbox(key="instrument").set_value(instrument)
    if submit:
        at.button(key="play_audio").click().run()

    return at


def assert_generated(at):
    assert len(at.get("audio")) == 1
    assert list(at.exception) == []
    assert list(at.error) == []


@pytest.mark.parametrize("instrument", ["Piano", "Acoustic Guitar", "Violin", "Flute"])
def test_app_generates_audio_for_each_instrument(instrument):
    assert_generated(run_session(instrument))


def test_app_plays_default_score():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    at.button(key="play_audio").click().run()

    assert_generated(at)
    assert any("91 events" in caption.value for caption in at.caption)


def test_app_shows_error_for_invalid_score():
    at = run_session(score="C4 xyz\nNOT A NOTE 0.5")

    assert len(at.get("audio")) == 0
    assert list(at.exception) == []
    assert len(at.error) == 1


def test_app_supports_sharp_flat_notes_and_comments():
    score = "# leading comment\nD#4 0.25\nEb3 0.25   # trailing comment\nC4 0.5"
    assert_generated(run_session(score=score))


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))