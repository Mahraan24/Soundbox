if __name__ == "__main__":
    import _bootstrap

import numpy as np
import pytest

from ADSR import ADSR

SR = 44100


def make_adsr(duration, curve=1.0, **kwargs):
    params = {
        "attack": 0.005,
        "decay": 1.5,
        "sustain": 0.0,
        "release": 0.1,
    }
    params.update(kwargs)
    return ADSR(
        duration,
        params["attack"],
        params["decay"],
        params["sustain"],
        params["release"],
        SR,
        curve,
    )


@pytest.mark.parametrize("duration", [0.25, 0.5, 1.0, 2.0])
def test_envelope_length_stages_and_endpoint(duration):
    adsr = make_adsr(duration)
    env = adsr.envelope()

    assert len(env) == int(SR * duration)
    assert (
        adsr.attack_samples
        + adsr.decay_samples
        + adsr.sustain_samples
        + adsr.release_samples
    ) == len(env)
    assert env[-1] == 0.0
    assert np.all(env >= 0.0)
    assert np.all(env <= 1.0)


@pytest.mark.parametrize("duration", [0.0, 1 / SR, 0.001, 0.01, 0.05])
def test_short_and_zero_duration_envelopes_are_valid(duration):
    adsr = make_adsr(duration)
    env = adsr.envelope()

    assert len(env) == max(1, int(SR * duration))
    assert np.all(np.isfinite(env))
    assert env[-1] == 0.0


@pytest.mark.parametrize("duration", [0.0003, 0.0005, 0.001, 0.01])
def test_very_short_envelopes_fit_within_note_length(duration):
    adsr = make_adsr(duration)
    env = adsr.envelope()

    assert len(env) == max(1, int(SR * duration))
    assert (
        adsr.attack_samples
        + adsr.decay_samples
        + adsr.sustain_samples
        + adsr.release_samples
    ) == len(env)
    assert min(
        adsr.attack_samples,
        adsr.decay_samples,
        adsr.sustain_samples,
        adsr.release_samples,
    ) >= 0
    assert env[-1] == 0.0


def test_sustain_stage_holds_level():
    env = make_adsr(2.0, decay=0.2, sustain=0.8).envelope()
    assert np.any(env == 0.8)


def test_default_decay_is_linear():
    adsr = make_adsr(2.0, curve=1.0)
    expected = np.linspace(1.0, 0.0, adsr.decay_samples, endpoint=False)
    np.testing.assert_allclose(adsr.decay_state(), expected)


def test_curved_decay_falls_more_quickly_at_first():
    linear = make_adsr(2.0, curve=1.0).envelope()
    curved = make_adsr(2.0, curve=2.0).envelope()
    midpoint = int(0.5 * SR)

    assert curved[midpoint] < linear[midpoint]
    assert curved[-1] == 0.0


def test_decay_curve_is_clamped_at_zero():
    assert make_adsr(2.0, curve=-1.0).decay_curve == 0.0


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))