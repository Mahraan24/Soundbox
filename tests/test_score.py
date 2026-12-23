if __name__ == "__main__":
    import _bootstrap

import numpy as np
import pytest

import main as cli
from score import NOTES, SEQUENCE


def build_piece(instrument):
    pieces = []
    for name, duration in SEQUENCE:
        if name is None:
            pieces.append(cli.rest(duration))
        else:
            pieces.append(cli.make_note(NOTES[name], duration, instrument))
    return np.concatenate(pieces)


@pytest.mark.parametrize("instrument", ["piano", "acoustic_guitar", "violin", "flute"])
def test_full_score_builds_for_every_instrument(instrument):
    audio = build_piece(instrument)
    expected = sum(int(cli.SAMPLE * duration) for _, duration in SEQUENCE)

    assert len(audio) == expected
    assert np.all(np.isfinite(audio))
    assert 0.9 < float(np.max(np.abs(audio))) <= 1.0 + 1e-6


def test_cli_main_builds_default_score_without_playing(monkeypatch):
    captured = {}

    def fake_play(data, sample_rate):
        captured["data"] = data
        captured["sample_rate"] = sample_rate

    monkeypatch.setattr(cli.sd, "play", fake_play)
    monkeypatch.setattr(cli.sd, "wait", lambda: None)
    cli.main()

    audio = captured["data"]
    expected = sum(int(cli.SAMPLE * duration) for _, duration in SEQUENCE)

    assert captured["sample_rate"] == cli.SAMPLE
    assert len(audio) == expected
    assert np.all(np.isfinite(audio))
    assert 0.9 < float(np.max(np.abs(audio))) <= 1.0 + 1e-6


def test_unknown_instrument_raises():
    with pytest.raises(ValueError):
        cli.make_note(440.0, 0.1, "theremin")


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))