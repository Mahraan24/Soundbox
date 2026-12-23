if __name__ == "__main__":
    import _bootstrap

import numpy as np
import pytest

from ADSR import ADSR
from instrument_store import InstrumentStore
from note_creator import Note

SR = 44100
F0 = 440.0


def relative_harmonics(instrument, duration=2.0, start=0.5, length=0.5):
    audio = Note(
        F0, 0.5, duration, SR, vibrato_rate=0.0, vibrato_depth=0.0
    ).build(instrument)
    start_sample = int(start * SR)
    end_sample = int((start + length) * SR)
    segment = audio[start_sample:end_sample] * np.hanning(end_sample - start_sample)
    spectrum = np.abs(np.fft.rfft(segment))
    freqs = np.fft.rfftfreq(end_sample - start_sample, 1 / SR)
    amplitudes = np.array(
        [spectrum[np.argmin(np.abs(freqs - F0 * n))] for n in range(1, 17)]
    )
    return amplitudes / amplitudes[0]


def test_piano_uses_odd_inverse_square_harmonics():
    harmonics = relative_harmonics("piano")

    assert np.all(harmonics[1::2] < 0.02)
    assert harmonics[2] == pytest.approx(1 / 9, abs=0.02)
    assert harmonics[4] == pytest.approx(1 / 25, abs=0.02)


def test_guitar_uses_inverse_harmonics_through_sixth():
    harmonics = relative_harmonics("acoustic_guitar")

    for n in range(1, 7):
        assert harmonics[n - 1] == pytest.approx(1 / n, abs=0.05)
    assert harmonics[6] < 0.02


def test_violin_uses_inverse_harmonics_through_fifteenth():
    harmonics = relative_harmonics("violin")

    for n in range(1, 16):
        assert harmonics[n - 1] == pytest.approx(1 / n, abs=0.08)
    assert harmonics[15] < 0.02


def test_flute_is_fundamental_only():
    harmonics = relative_harmonics("flute")

    assert harmonics[0] == pytest.approx(1.0)
    assert np.max(harmonics[1:]) < 0.01


def test_presets_are_valid():
    for preset in InstrumentStore.PRESETS.values():
        assert preset.attack >= 0
        assert preset.decay >= 0
        assert preset.release >= 0
        assert 0.0 <= preset.sustain <= 1.0
        assert preset.harmonic >= 1
        assert 0.0 < preset.filter_a <= 1.0
        assert preset.vibrato_rate >= 0.0
        assert preset.vibrato_depth >= 0.0
        assert preset.decay_curve >= 0.0


def test_only_violin_has_vibrato():
    for name, preset in InstrumentStore.PRESETS.items():
        has_vibrato = preset.vibrato_rate > 0 and preset.vibrato_depth > 0
        assert has_vibrato is (name == "violin")


@pytest.mark.parametrize("instrument", ["piano", "acoustic_guitar", "flute"])
def test_non_violin_instruments_do_not_vibrate(instrument):
    with_vibrato = Note(F0, 0.5, 1.0, SR).build(instrument)
    without_vibrato = Note(
        F0, 0.5, 1.0, SR, vibrato_rate=0.0, vibrato_depth=0.0
    ).build(instrument)

    np.testing.assert_array_equal(with_vibrato, without_vibrato)


def test_violin_has_vibrato_in_the_middle_and_in_short_notes():
    long_with = Note(F0, 0.5, 1.0, SR).build("violin")
    long_without = Note(
        F0, 0.5, 1.0, SR, vibrato_rate=0.0, vibrato_depth=0.0
    ).build("violin")
    middle = slice(int(0.25 * SR), int(0.75 * SR))
    assert np.max(np.abs(long_with[middle] - long_without[middle])) > 0.05

    short_with = Note(F0, 0.5, 0.1, SR).build("violin")
    short_without = Note(
        F0, 0.5, 0.1, SR, vibrato_rate=0.0, vibrato_depth=0.0
    ).build("violin")
    assert np.max(np.abs(short_with - short_without)) > 1e-3


def test_violin_attack_is_reasonably_fast():
    env = InstrumentStore.get("violin").to_adsr(1.0, SR).envelope()
    assert env[int(0.1 * SR)] > 0.9


@pytest.mark.parametrize(
    "instrument,curve",
    [
        ("piano", 2.0),
        ("acoustic_guitar", 2.0),
        ("violin", 1.0),
        ("flute", 1.0),
    ],
)
def test_plucked_instruments_use_curved_decay(instrument, curve):
    preset = InstrumentStore.get(instrument)
    assert preset.decay_curve == pytest.approx(curve)

    linear = ADSR(
        2.0,
        preset.attack,
        preset.decay,
        preset.sustain,
        preset.release,
        SR,
        1.0,
    ).envelope()
    curved = preset.to_adsr(2.0).envelope()
    midpoint = int(0.5 * SR)

    if curve > 1.0:
        assert curved[midpoint] < linear[midpoint]
    else:
        np.testing.assert_allclose(curved, linear)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))