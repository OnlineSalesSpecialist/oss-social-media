"""Christmas sound for kerst_video.py: an instrumental Jingle Bells (James Lord
Pierpont, 1857, public domain) played by synthesised glockenspiel, piano bass
and pad, with sleigh bells, a chime per tree row as the lights switch on and a
sparkle when the star appears. Everything is synthesised, so there are no
recording rights involved.

Usage: python3 kerst_sfx.py out.wav [duration]
"""
import sys, wave
import numpy as np
from scipy.signal import fftconvolve

SR = 44100
BPM = 150
BEAT = 60 / BPM
START = 0.3  # first note


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def bell(m, dur=1.4, vel=1.0):
    """Glockenspiel-like tone: bright inharmonic partials, fast decay."""
    t = np.arange(int(SR * dur)) / SR
    f = hz(m)
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 7)
         + 0.2 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 14))
    return s * np.exp(-t * 2.4) * np.minimum(1, t / 0.002) * vel


def piano(m, dur=0.8, vel=1.0):
    t = np.arange(int(SR * dur)) / SR
    f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 for k in range(1, 6))
    return s * np.exp(-t * 4) * np.minimum(1, t / 0.004) * vel


def pad_chord(notes, dur):
    t = np.arange(int(SR * dur)) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 1.004 * t) for m in notes)
    e = np.minimum(1, t / 0.3) * np.minimum(1, np.maximum(0, dur - t) / 0.3)
    return s * e / len(notes)


def jingle(rng, dur=0.14):
    """One shake of sleigh bells."""
    t = np.arange(int(SR * dur)) / SR
    s = np.zeros_like(t)
    for _ in range(7):
        f = rng.uniform(4000, 9500)
        s += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t * rng.uniform(25, 55))
    s += rng.normal(0, 1, len(t)) * np.exp(-t * 60) * 0.5
    return s / 7


def sparkle(rng, dur=2.0):
    out = np.zeros(int(SR * dur))
    for k in range(16):
        n = bell(91 + int(rng.integers(0, 14)), 0.7, 0.3 * (1 - k / 18))
        i = int(SR * k * 0.055)
        m = min(len(n), len(out) - i)
        out[i:i + m] += n[:m]
    return out


def add(buf, s, t0, gain=1.0):
    i = int(SR * t0)
    if i >= len(buf) or i < 0:
        return
    m = min(len(s), len(buf) - i)
    buf[i:i + m] += s[:m] * gain


# Chorus in G: bars 1-4 ("jingle bells, jingle bells, jingle all the way")
# and bars 13-16 ("oh what fun it is to ride in a one horse open sleigh").
B, D5, G4, A4, C5 = 71, 74, 67, 69, 72
MELODY = [
    (B, 1), (B, 1), (B, 2), (B, 1), (B, 1), (B, 2),
    (B, 1), (D5, 1), (G4, 1.5), (A4, .5), (B, 4),
    (C5, 1), (C5, 1), (C5, 1), (C5, 1), (C5, 1), (B, 1), (B, 1), (B, .5), (B, .5),
    (D5, 1), (D5, 1), (C5, 1), (A4, 1), (G4, 4),
]
# one chord per bar: (bass, chord tones)
BARS = [(43, [59, 62, 67]), (43, [59, 62, 67]), (48, [60, 64, 67]), (43, [59, 62, 67]),
        (48, [60, 64, 67]), (43, [59, 62, 67]), (50, [57, 60, 66]), (43, [59, 62, 67])]


def build(duration, seed=11):
    rng = np.random.default_rng(seed)
    n = int(SR * duration)
    L, R = np.zeros(n), np.zeros(n)
    bar = 4 * BEAT

    # melody on glockenspiel, doubled an octave down softly
    t = START
    for m, d in MELODY:
        hold = 2.2 if d >= 4 else 1.4
        s1, s2 = bell(m + 12, hold, 0.42), piano(m, 0.9, 0.18)
        for s in (s1, s2):
            add(L, s, t, 0.95); add(R, s, t, 1.05)
        t += d * BEAT
    end = t

    # bass on 1 and 3, chord stabs on 2 and 4 (oom-pah), pad underneath
    for k, (bass, chord) in enumerate(BARS):
        t0 = START + k * bar
        last = k == len(BARS) - 1
        add(L, piano(bass, 0.9, 0.5), t0); add(R, piano(bass, 0.9, 0.5), t0)
        if not last:
            add(L, piano(bass + 7, 0.9, 0.4), t0 + 2 * BEAT); add(R, piano(bass + 7, 0.9, 0.4), t0 + 2 * BEAT)
            for b in (1, 3):
                for c in chord:
                    add(L, piano(c, 0.4, 0.12), t0 + b * BEAT, 0.8); add(R, piano(c, 0.4, 0.12), t0 + b * BEAT, 1.2)
        p = pad_chord(chord, bar * (1.6 if last else 1.0) + 0.3) * 0.08
        add(L, p, t0); add(R, p, t0)

    # sleigh bells on every eighth, accent on the beat, stop with the song
    k = 0
    while START + k * BEAT / 2 < end:
        g = 0.20 if k % 2 == 0 else 0.10
        s = jingle(rng)
        pan = 0.35 * np.sin(k * 0.9)
        add(L, s, START + k * BEAT / 2, g * (1 - pan)); add(R, s, START + k * BEAT / 2, g * (1 + pan))
        k += 1
    # final shake
    for j in range(10):
        add(L, jingle(rng), end + j * 0.03, 0.18 * (1 - j / 10)); add(R, jingle(rng), end + j * 0.03 + 0.01, 0.18 * (1 - j / 10))

    # tree lights switch on top to bottom (kerst_video: t = 1.4 + (12 - r) * 0.12)
    for r in range(12, -1, -1):
        t0 = 1.4 + (12 - r) * 0.12
        s = bell(96 - (12 - r) % 8 * 2, 0.6, 0.10)
        pan = (r - 6) / 10
        add(L, s, t0, 1 - pan); add(R, s, t0, 1 + pan)

    # star on top at 3.2 s, and a closing shimmer on the last note
    add(L, sparkle(rng), 3.2); add(R, sparkle(rng), 3.24)
    add(L, sparkle(rng) * 0.7, end); add(R, sparkle(rng) * 0.7, end + 0.04)

    fade = np.clip((duration - np.arange(n) / SR) / 1.0, 0, 1)
    L *= fade; R *= fade

    ir_t = np.arange(int(SR * 1.3)) / SR
    ir = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 4.5)
    ir /= np.sqrt(np.sum(ir ** 2))
    L = L + 0.22 * fftconvolve(L, ir)[:n]
    R = R + 0.22 * fftconvolve(R, ir)[:n]

    peak = max(np.percentile(np.abs(L), 99.9), np.percentile(np.abs(R), 99.9), 1e-6)
    return np.stack([np.tanh(L / peak), np.tanh(R / peak)], axis=1) * 0.85, end


if __name__ == "__main__":
    out = sys.argv[1]
    dur = float(sys.argv[2]) if len(sys.argv) > 2 else 14.0
    st, end = build(dur)
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print(f"song ends at {end:.2f}s of {dur:.1f}s")
