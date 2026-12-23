import numpy as np


class ADSR:
    def __init__(
            self,
            duration: float,
            attack: float,
            decay: float,
            sustain: float,
            release: float,
            sample_rate=44100,
            decay_curve: float=1.0,
    ):
        self.duration = duration
        self.attack = attack
        self.decay = decay
        self.sustain = sustain
        self.release = release
        self.sample_rate = sample_rate
        self.decay_curve = max(0.0, decay_curve)

        self.N = max(1, int(sample_rate * duration))

        attack_time = max(0.0, attack)
        decay_time = max(0.0, decay)
        release_time = max(0.0, release)

        timed_time = attack_time + decay_time + release_time
        if 0 < duration < timed_time:
            scale = duration / timed_time
            attack_time *= scale
            decay_time *= scale
            release_time *= scale

        self.attack_samples = int(attack_time * sample_rate)
        self.decay_samples = int(decay_time * sample_rate)
        self.release_samples = int(release_time * sample_rate)

        if self.N == 1:
            self.attack_samples = 0
            self.decay_samples = 0
            self.release_samples = 0
            self.sustain_samples = 1
            return

        if release_time > 0:
            self.release_samples = max(self.release_samples, 2)

        self.sustain_samples = (
                self.N
                - self.attack_samples
                - self.decay_samples
                - self.release_samples
        )

        needed = max(0, 2 - self.release_samples)
        if needed > 0:
            take = min(needed, max(0, self.sustain_samples))
            self.release_samples += take
            self.sustain_samples -= take
        if self.release_samples < 2:
            take = min(2 - self.release_samples, self.decay_samples)
            self.decay_samples -= take
            self.release_samples += take
        if self.release_samples < 2:
            take = min(2 - self.release_samples, self.attack_samples)
            self.attack_samples -= take
            self.release_samples += take

        self.sustain_samples = (
                self.N
                - self.attack_samples
                - self.decay_samples
                - self.release_samples
        )

    def attack_state(self) -> np.ndarray:
        return np.linspace(0.0, 1.0, self.attack_samples, endpoint=False)

    def decay_state(self) -> np.ndarray:
        if self.decay_samples == 0:
            return np.empty(0)
        progress = np.arange(self.decay_samples, dtype=np.float64) / self.decay_samples
        curve = self.decay_curve
        return self.sustain + (1.0 - self.sustain) * (1.0 - progress) ** curve

    def sustain_state(self) -> np.ndarray:
        return np.full(self.sustain_samples, self.sustain)

    def release_state(self) -> np.ndarray:
        return np.linspace(self.sustain, 0.0, self.release_samples)

    def envelope(self) -> np.ndarray:
        if self.N == 1:
            return np.zeros(1)
        return np.concatenate([
            self.attack_state(),
            self.decay_state(),
            self.sustain_state(),
            self.release_state(),
        ])
