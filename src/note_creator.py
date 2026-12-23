import numpy as np
from filter import Filter
from instrument_store import InstrumentStore

HARMONIC_AMPLITUDES = {
    "sine": lambda n: 1.0 if n == 1 else 0.0,
    "square": lambda n: 1.0 / n if n % 2 == 1 else 0.0,
    "triangle": lambda n: 1.0 / (n * n) if n % 2 == 1 else 0.0,
    "sawtooth": lambda n: 1.0 / n,
}


def harmonic_amplitude(wave_type, n: int) -> float:
    profile = HARMONIC_AMPLITUDES.get(wave_type.__name__)
    if profile is None:
        raise ValueError(f"Unsupported waveform: {wave_type.__name__}")
    return profile(n)


class Note:
    def __init__(
        self,
        freq: float,
        amp: float,
        duration: float,
        sample_rate: int=44100,
        vibrato_rate: float | None=None,
        vibrato_depth: float | None=None,
    ):
        self.freq = freq
        self.amp = amp
        self.sample_rate = sample_rate
        self.duration = duration
        self.vibrato_rate = vibrato_rate
        self.vibrato_depth = vibrato_depth

    def build(self, instrument="piano") -> np.ndarray:
        preset = InstrumentStore.get(instrument)
        num_samples = int(self.sample_rate * self.duration)
        if num_samples <= 0:
            return np.zeros(0, dtype=np.float32)

        t = np.arange(num_samples, dtype=np.float64) / self.sample_rate

        rate = self.vibrato_rate
        if rate is None:
            rate = preset.vibrato_rate
        depth = self.vibrato_depth
        if depth is None:
            depth = preset.vibrato_depth

        if rate > 0 and depth > 0:
            fade_in_time = min(preset.attack, self.duration * 0.25)
            fade_out_time = min(preset.release, self.duration * 0.25)
            fade_in = np.clip(t / max(fade_in_time, 1e-6), 0.0, 1.0)
            fade_out = np.clip(
                (self.duration - t) / max(fade_out_time, 1e-6), 0.0, 1.0
            )
            vibrato_gain = np.minimum(fade_in, fade_out)
            phase = 2 * np.pi * self.freq * t
            phase += (
                (self.freq * depth / rate)
                * (1 - np.cos(2 * np.pi * rate * t))
                * vibrato_gain
            )
        else:
            phase = 2 * np.pi * self.freq * t

        samples = np.zeros(num_samples, dtype=np.float64)
        for n in range(1, preset.harmonic + 1):
            amplitude = harmonic_amplitude(preset.wave_type, n)
            if amplitude == 0:
                continue
            samples += amplitude * np.sin(n * phase)

        max_val = np.max(np.abs(samples))
        if max_val > 0:
            samples = samples / max_val

        samples = Filter(preset.filter_a).low_pass(samples)

        env = preset.to_adsr(self.duration, self.sample_rate).envelope()
        samples = samples[:len(env)] * env

        return samples.astype(np.float32)




