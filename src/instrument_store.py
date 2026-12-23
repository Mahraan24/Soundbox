from dataclasses import dataclass
from ADSR import ADSR
from wave_generator import Wave

@dataclass(frozen=True)
class InstrumentPreset:
    attack: float
    decay: float
    sustain: float
    release: float
    wave_type: Wave
    harmonic: int
    filter_a: float
    vibrato_rate: float = 5.0
    vibrato_depth: float = 0.0
    decay_curve: float = 1.0

    def to_adsr(self, duration: float, sample_rate: int = 44100) -> ADSR:
        return ADSR(
            duration,
            self.attack,
            self.decay,
            self.sustain,
            self.release,
            sample_rate,
            self.decay_curve,
        )


class InstrumentStore:

    PRESETS: dict[str, InstrumentPreset] = {
        "piano": InstrumentPreset(
            attack=0.005,
            decay=1.50,
            sustain=0.00,
            release=0.10,
            wave_type=Wave.triangle,
            harmonic=8,
            filter_a=0.80,
            decay_curve=2.0
        ),

        "acoustic_guitar": InstrumentPreset(
            attack=0.01,
            decay=1.20,
            sustain=0.00,
            release=0.10,
            wave_type=Wave.sawtooth,
            harmonic=6,
            filter_a=0.50,
            decay_curve=2.0
        ),

        "violin": InstrumentPreset(
            attack=0.08,
            decay=0.10,
            sustain=0.90,
            release=0.12,
            wave_type=Wave.sawtooth,
            harmonic=15,
            filter_a=0.5,
            vibrato_rate=5.0,
            vibrato_depth=0.005
        ),

        "flute": InstrumentPreset(
            attack=0.10,
            decay=0.20,
            sustain=0.80,
            release=0.10,
            wave_type=Wave.sine,
            harmonic=1,
            filter_a=0.35
        ),
    }

    @classmethod
    def get(cls, instrument: str) -> InstrumentPreset:
        key = instrument.lower().replace(" ", "_")
        if key not in cls.PRESETS:
            available = list(cls.PRESETS.keys())
            raise ValueError(f"Unknown instrument '{instrument}'. Available: {available}")
        return cls.PRESETS[key]
