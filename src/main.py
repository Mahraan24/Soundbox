import numpy as np
import sounddevice as sd
from note_creator import Note
from score import NOTES, SEQUENCE

SAMPLE = 44100

def make_note(freq, duration, instrument="piano"):
    return Note(freq, 0.5, duration, SAMPLE).build(instrument)

def rest(duration):
    return np.zeros(int(SAMPLE * duration), dtype=np.float32)

def main():
    piece = []
    for name, dur in SEQUENCE:
        if name is None:
            piece.append(rest(dur))
        else:
            piece.append(make_note(NOTES[name], dur, "piano"))

    output = np.concatenate(piece)
    sd.play(output, SAMPLE)
    sd.wait()


if __name__ == "__main__":
    main()