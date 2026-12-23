if __name__ == "__main__":
    import _bootstrap

import numpy as np
import pytest

from filter import Filter

SR = 44100


def test_filter_brightness_increases_with_coefficient():
    t = np.arange(SR, dtype=np.float64) / SR
    rich = np.sign(np.sin(2 * np.pi * 440 * t))
    high_energy = {}

    for a in (0.8, 0.6, 0.5, 0.35):
        spec = np.abs(np.fft.rfft(Filter(a).low_pass(rich))) ** 2
        freqs = np.fft.rfftfreq(SR, 1 / SR)
        high_energy[a] = spec[freqs > 6000].sum()

    assert high_energy[0.8] > high_energy[0.6] > high_energy[0.5] > high_energy[0.35]


def test_filter_preserves_length_and_finitude():
    rng = np.random.default_rng(0)
    samples = rng.normal(size=2000)

    filtered = Filter(0.5).low_pass(samples)

    assert len(filtered) == len(samples)
    assert np.all(np.isfinite(filtered))


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))