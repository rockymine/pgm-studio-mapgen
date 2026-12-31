"""The piece a film plays: slow pads, a soft tune over them and a quiet bell where a part begins, as long as the film.

It has no drums. The tune comes round every eight bars, fuller while the map is built and thinner towards the end, and the
last bars come to rest on the chord of its key.
"""
import numpy as np

BEAT = 60 / 69                              # seconds; a bar has four
BAR = 4 * BEAT
CHORDS = {"G": ("G2", ["D3", "B3", "F#4", "A4"]), "Em": ("E2", ["D3", "B3", "F#4", "G4"]), "C": ("C2", ["E3", "B3", "D4", "G4"]),
          "Am": ("A2", ["E3", "C4", "G4", "B4"]), "D": ("D2", ["A3", "D4", "E4", "G4"]), "Bm": ("B1", ["F#3", "A3", "D4", "F#4"])}
# (bar, beat, note, beats) of the two tunes, over their eight chords
FIRST = (["G", "Em", "C", "D", "G", "Bm", "C", "D"],
         [(0, 0, "B4", 2), (0, 2, "D5", 2), (1, 0, "A4", 3), (2, 0, "G4", 1.5), (2, 1.5, "A4", .5), (2, 2, "B4", 2), (3, 0, "A4", 4),
          (4, 0, "B4", 2), (4, 2, "D5", 1), (4, 3, "E5", 1), (5, 0, "D5", 3), (6, 0, "B4", 1.5), (6, 1.5, "A4", .5), (6, 2, "G4", 2), (7, 0, "A4", 4)])
SECOND = (["Em", "C", "G", "D", "Am", "Em", "C", "D"],
          [(0, 0, "G5", 3), (0, 3, "F#5", 1), (1, 0, "E5", 3), (2, 0, "D5", 2), (2, 2, "B4", 2), (3, 0, "A4", 4),
           (4, 0, "C5", 2), (4, 2, "E5", 2), (5, 0, "D5", 3), (5, 3, "B4", 1), (6, 0, "G4", 3), (7, 0, "A4", 2), (7, 2, "D5", 2)])


def calm(synth, length, parts=(), key=0, voice="piano"):
    """The piece as stereo sound, `key` half tones above G. A bell marks each of the stated seconds, and `voice` names
    what plays the tune: `piano`, `epiano` or `bell`."""
    nn, hz, rng = lambda name: synth.nn(name) + key, synth.hz, np.random.default_rng(1575)
    pads, keys, lead, low = (synth.Mix(length) for _ in range(4))
    bars = max(4, int(np.ceil(length / BAR)))
    close = bars - 2                        # the last two bars rest on the home chord

    def play(note, long, loud, at, gain, side=0.0):
        if voice == "bell":
            lead.add(synth.bell(hz(note + 12), min(3.5, long + 2.0), tau=0.7, bright=0.5), at, 0.30 * gain * loud, side)
        elif voice == "epiano":
            lead.add(synth.epiano(note, long + 0.5, 0.45 * loud + 0.1, release=1.2), at, 0.62 * gain, side)
        else:
            lead.add(synth.piano(note, long + 0.6, 0.35 + 0.25 * loud, rng, release=1.2), at, 1.3 * gain, side)

    for bar in range(bars):
        number, inside = divmod(bar, 8)
        chords, tune = SECOND if number % 2 else FIRST
        name = "G" if bar >= close else chords[inside]
        full = min(1.0, bar / 8) * min(1.0, max(0.25, (close - bar) / 6))
        root, notes = CHORDS[name]
        start = bar * BAR
        for note in notes:
            pads.add(synth.pad_note(nn(note), BAR, a=1.3, r=2.2, cutoff=620 + 420 * full, rng=rng), start, 0.20 + 0.06 * full)
        low.add(synth.bass_sus(nn(root) + (12 if synth.nn(root) < 40 else 0), BAR * 0.92, a=0.35, r=0.8), start, 0.10 + 0.05 * full)
        if 1 <= bar < close:
            for step, pick in enumerate((0, 2, 1, 3, 2, 1) if full > 0.6 else (0, 2, 1)):
                every = BAR / (6 if full > 0.6 else 3)
                late = rng.uniform(0, 0.02)
                keys.add(synth.epiano(nn(notes[pick]), every + 0.8, 0.3, release=1.0), start + step * every + late,
                         0.17 + 0.05 * full, 0.35 * (-1) ** step)
        if 2 <= bar < close:
            for at, beat, note, beats in tune:
                if at == inside:
                    play(nn(note), beats * BEAT, 0.6 + 0.4 * full, start + beat * BEAT + rng.uniform(0, 0.015), 0.5)
    for n, note in enumerate(("G3", "D4", "B4", "D5")):
        play(nn(note), 2 * BAR, 0.6, close * BAR + 0.12 * n, 0.4)
    for second in parts:
        for n, note in enumerate(("D6", "G6")):
            lead.add(synth.bell(hz(nn(note)), 2.6, tau=0.6, bright=0.4), second + 0.16 * n, 0.045, 0.4 * (-1) ** n)
    dry = synth.lp(0.9 * pads.b + low.b + keys.b + lead.b, 7500)
    room = 0.5 * pads.b + keys.b + lead.b
    sound = dry + 0.55 * (synth.reverb(room, t60=3.2, mix=1.0, damp=3200, seed=11)[:len(dry)] - room)
    return synth.master_music(sound, peak_db=-3.0, drive=0.6, fin=1.5, fout=4.0)
