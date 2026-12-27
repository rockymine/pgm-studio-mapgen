"""The piece that plays while the board is built: G major, 120 beats a minute, as long as the part it is made for.

A beat is one blow of the mascot's hammer. The tune comes round every eight bars with more instruments each time, a
chapter starts on a crash and a run of bells, and the last four bars climb to the chord it ends on, which rings into the flight.
"""
import numpy as np

BEAT, BAR, TAIL = 0.5, 2.0, 3.5              # and how long the last chord rings, in seconds
CHORDS = {"G": ("G2", ["G3", "B3", "D4", "G4"]), "D/F#": ("F#2", ["A3", "D4", "F#4", "A4"]), "Em": ("E2", ["G3", "B3", "E4", "G4"]),
          "C": ("C3", ["G3", "C4", "E4", "G4"]), "Am": ("A2", ["A3", "C4", "E4", "A4"]), "D": ("D3", ["A3", "D4", "F#4", "A4"])}
VERSE = (["G", "D/F#", "Em", "C", "G", "C", "Am", "D"],
         [("D5", 1), ("G5", 1), ("B5", 1.5), ("A5", .5), ("A5", 1), ("F#5", 1), ("D5", 2),
          ("E5", 1), ("G5", 1), ("B5", 1.5), ("A5", .5), ("G5", 3), ("E5", 1),
          ("D5", 1), ("G5", 1), ("B5", 1.5), ("D6", .5), ("C6", 1), ("B5", .5), ("A5", .5), ("G5", 2),
          ("A5", 1), ("G5", .5), ("E5", .5), ("C5", 1), ("E5", 1), ("F#5", 2), ("A5", 2)])
BRIDGE = (["Em", "C", "G", "D/F#", "Em", "C", "Am", "D"],
          [("B5", 1.5), ("G5", .5), ("E5", 2), ("E5", 1), ("G5", 1), ("C6", 2),
           ("B5", 1.5), ("A5", .5), ("G5", 2), ("A5", 1), ("F#5", 1), ("A5", 2),
           ("B5", 1.5), ("D6", .5), ("E6", 2), ("D6", 1), ("C6", 1), ("G5", 2),
           ("A5", 1), ("B5", 1), ("C6", 1), ("E6", 1), ("D6", 3), ("A5", 1)])
CLIMB = (["Am", "C", "D", "D"], [("A5", 1), ("C6", 1), ("E6", 2), ("G5", 1), ("C6", 1), ("E6", 2),
                                  ("F#5", 1), ("A5", 1), ("D6", 1), ("F#6", 1), ("A5", 1), ("D6", 1), ("F#6", 2)])


def form(length):
    """[(bars, tune, how full, 0 to 1)]: an opening, verses and bridges by turns, and the climb."""
    bars = max(1, int(length / BAR))
    if bars < 6:
        return [(["G", "C", "Am", "D", "D"][-bars:], [], 0.5)]
    rounds, opening = divmod(bars - 4, 8)
    parts = [(["G", "C"] * 4)[:opening]] if opening else []
    made = [(part, [], 0.0) for part in parts]
    for n in range(rounds):
        chords, tune = BRIDGE if n % 2 and n + 1 < rounds else VERSE
        made.append((chords, tune, (n + 1) / rounds))
    return made + [(*CLIMB, 1.0)]


def workshop(synth, length, first=0.0, chapters=()):
    """The piece as stereo sound: the first beat falls on `first`, and the chapters start at the stated seconds."""
    nn, hz, rng = synth.nn, synth.hz, np.random.default_rng(1575)
    whole = length + TAIL
    pads, bass, arp, lead, drums, shine, tools = (synth.Mix(whole) for _ in range(7))
    kicks = [synth.kick(rng, dur=0.24, f0=130, f1=50, tp=0.022, ta=0.09, click=0.2) for _ in range(3)]
    hats, snares = [synth.hat(rng) for _ in range(6)], [synth.snare(rng) for _ in range(4)]
    knocks = [synth.bell(f, 0.12, tau=0.022) + 0.25 * synth.bell(f * 2.76, 0.12, tau=0.012) for f in (620, 540, 660, 500)]
    parts, at = form(length - first), first
    last = first + sum(len(part[0]) for part in parts) * BAR
    for number, (chords, tune, full) in enumerate(parts):
        climb = tune is CLIMB[1]
        for bar, name in enumerate(chords):
            root, notes = CHORDS[name]
            start, end = at + bar * BAR, at + (bar + 1) * BAR
            held = (length if end >= last else end) - start
            lift = (bar + 1) / len(chords) if climb else 0.0
            for note in notes:
                pads.add(synth.pad_note(nn(note), held, a=0.25, r=0.5, cutoff=1200 + 1600 * full + 1200 * lift, rng=rng), start,
                         0.12 + 0.10 * full + 0.05 * lift)
            for step in range(4):
                if number or step % 2 == 0:
                    bass.add(synth.bass_note(nn(root) + (12 if step == 3 and full > 0.3 else 0), 0.4, 0.5 + 0.5 * full),
                             start + step * BEAT, 0.26 + 0.06 * full)
            order = [0, 2, 1, 3, 2, 1, 3, 2]
            for step in range(16 if full > 0.6 else 8):
                every = BAR / (16 if full > 0.6 else 8)
                note = nn(notes[order[step % 8]]) + (12 if step % 8 in (3, 6) or climb and bar > 1 else 0)
                arp.add(synth.pluck(note, 0.5, decay=0.14, bright=0.7 + 0.5 * full), start + step * every,
                        (0.20 if step % 4 == 0 else 0.14) + 0.04 * full)
            for step in range(4):
                time = start + step * BEAT
                tools.add(knocks[step], time, 0.30 if step % 2 == 0 else 0.22, 0.25)
                if full > 0.3 and (step % 2 == 0 or climb):
                    drums.add(kicks[step % 3], time, 0.42)
                if full > 0.6 and step % 2 == 1:
                    drums.add(snares[step], time, 0.17, -0.1)
                if number:
                    drums.add(hats[step], time + BEAT / 2, 0.20 + 0.14 * full, 0.3)
            if climb and bar > 1:
                for step in range(16):
                    share = (step + 16 * (bar - 2)) / 32
                    drums.add(snares[step % 4], start + step * BAR / 16, 0.04 + 0.15 * share, 0.2 * (-1) ** step)
        time = at
        for note, beats in tune:
            long = beats * BEAT
            lead.add(synth.epiano(nn(note), long, 0.75, release=0.4), time, 0.34)
            if full > 0.4:
                lead.add(synth.pluck(nn(note), long + 0.3, decay=0.4, bright=1.0), time, 0.22)
            if full > 0.8:
                lead.add(synth.brass(nn(note) - 12, long * 0.95, 0.7, a=0.03, bright=0.8, rng=rng), time, 0.16)
            time += long
        at += len(chords) * BAR
    for chapter in chapters:
        time = first + round((chapter - first) / BEAT) * BEAT
        if first <= time < last - BAR:
            chord = [name for part in parts for name in part[0]][int((time - first) / BAR)]
            for n, note in enumerate(CHORDS[chord][1]):
                shine.add(synth.bell(hz(nn(note) + 24), 1.2, tau=0.3), time + n * BEAT / 4, 0.17, 0.5 * (-1) ** n)
            shine.add(synth.crash(rng, dur=1.6), time, 0.09)
    for step in range(int(np.ceil((length - last) / (BEAT / 4)))):
        drums.add(snares[step % 4], last + step * BEAT / 4, 0.2, 0.2 * (-1) ** step)
        if step % 4 == 0:
            drums.add(kicks[0], last + step * BEAT / 4, 0.42)
            bass.add(synth.bass_note(nn("D3"), 0.4, 1.0), last + step * BEAT / 4, 0.32)
    for note in ("G3", "B3", "D4", "G4", "B4", "D5"):
        pads.add(synth.pad_note(nn(note), 0.8, a=0.02, r=TAIL - 1, cutoff=2600, rng=rng), length, 0.24)
        lead.add(synth.piano(nn(note), TAIL - 0.5, 0.8, rng), length, 0.4)
    bass.add(synth.bass_sus(nn("G2"), 1.0, a=0.02, r=TAIL - 1.2), length, 0.3)
    shine.add(synth.crash(rng, dur=TAIL), length, 0.2)
    drums.add(kicks[0], length, 0.5)
    rise = np.arange(int(2 * BAR * synth.SR)) / (2 * BAR * synth.SR)
    for side in (-0.6, 0.6):
        shine.add(synth.hp(rng.standard_normal(len(rise)), 3500) * rise ** 3, length - 2 * BAR, 0.09, side)
    dry = pads.b + bass.b + arp.b + lead.b + drums.b + shine.b + tools.b
    wet_of = pads.b + 0.7 * arp.b + lead.b + shine.b + 0.5 * tools.b
    sound = dry + 0.24 * (synth.reverb(wet_of, t60=1.6, mix=1.0, seed=11)[:len(dry)] - wet_of)
    return synth.master_music(sound, drive=1.2, fin=0.01, fout=2.0, ref=0.6)
