"""Synthesised sound bed and effects (no copyrighted music) for OSS videos.

make_audio(duration, events, out_wav) with events: list of (time, kind),
kind in bang, pop, whoosh, tick. A soft warm pad runs underneath.
"""
import numpy as np, wave

SR = 44100


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def bang(rng):
    n = int(SR * 1.8)
    noise = rng.standard_normal(n)
    boom = np.sin(2 * np.pi * 55 * np.arange(n) / SR) * env(n, 0.002, 0.18)
    burst = np.convolve(noise, np.ones(30) / 30, mode="same") * env(n, 0.001, 0.12)
    crackle = np.zeros(n)
    for _ in range(140):
        i = int(SR * (0.15 + rng.random() * 1.3))
        if i < n - 400:
            crackle[i:i + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40) * (0.25 + rng.random() * 0.35)
    crackle *= np.exp(-np.arange(n) / SR / 0.9)
    return 0.9 * boom + 0.8 * burst + 0.5 * crackle


def pop(rng):
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (900 - 500 * t) * t) * env(n, 0.001, 0.04) * 0.6
    c = np.zeros(n)
    for _ in range(25):
        i = int(SR * (0.03 + rng.random() * 0.35))
        if i < n - 200:
            c[i:i + 150] += rng.standard_normal(150) * np.exp(-np.arange(150) / 25) * 0.25
    return s + c


def whoosh(rng):
    n = int(SR * 0.6)
    noise = rng.standard_normal(n)
    k = np.hanning(n)
    f = np.convolve(noise, np.ones(60) / 60, mode="same")
    return f * k * 0.9


def tick(rng):
    n = int(SR * 0.08)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1800 * t) * env(n, 0.0005, 0.012) * 0.25


def pad(duration):
    n = int(SR * duration)
    t = np.arange(n) / SR
    chord = [220.0, 277.18, 329.63, 440.0]  # A major, warm and simple
    s = sum(np.sin(2 * np.pi * f * t + i) * (0.6 if i == 0 else 0.35) for i, f in enumerate(chord))
    s *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.1 * t) ** 2
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (duration - t) / 2.0)
    return s * fade * 0.05


def make_audio(duration, events, out_wav, seed=7):
    rng = np.random.default_rng(seed)
    n = int(SR * duration)
    mix = pad(duration)
    gens = {"bang": (bang, 0.55), "pop": (pop, 0.45), "whoosh": (whoosh, 0.18), "tick": (tick, 0.5)}
    for t0, kind in events:
        g, vol = gens[kind]
        s = g(rng) * vol
        i = int(t0 * SR)
        if i >= n:
            continue
        m = min(len(s), n - i)
        mix[i:i + m] += s[:m]
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.85
    st = np.stack([mix, mix], axis=1)
    data = (st * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


def _note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def music(duration, bpm=120, seed=3):
    """Upbeat festive bed: kick, clap, hats, bass, pluck arpeggio, pad (I V vi IV in A)."""
    rng = np.random.default_rng(seed)
    n = int(SR * duration)
    out = np.zeros(n)
    beat = 60 / bpm
    prog = [[57, 61, 64], [52, 56, 59], [54, 57, 61], [50, 54, 57]]  # A, E, F#m, D
    bars = int(duration / (4 * beat)) + 1

    def add(sig, t0, vol):
        i = int(t0 * SR)
        if i >= n: return
        m = min(len(sig), n - i); out[i:i + m] += sig[:m] * vol

    def tone(f, length, decay, harm=(1, 0.5, 0.25)):
        k = int(SR * length); t = np.arange(k) / SR
        s = sum(a * np.sin(2 * np.pi * f * (h + 1) * t) for h, a in enumerate(harm))
        return s * env(k, 0.004, decay)

    kick = (lambda k: np.sin(2 * np.pi * (50 + 90 * np.exp(-np.arange(k) / SR / 0.03)) * np.arange(k) / SR) * env(k, 0.001, 0.18))(int(SR * 0.4))
    clap = np.convolve(rng.standard_normal(int(SR * 0.25)), [1, -1], mode="same") * env(int(SR * 0.25), 0.001, 0.06)
    hat = np.diff(rng.standard_normal(int(SR * 0.06) + 1)) * env(int(SR * 0.06), 0.0005, 0.012)
    for b in range(bars):
        ch = prog[b % 4]
        t_bar = b * 4 * beat
        full = b >= 1
        # pad
        k = int(SR * 4 * beat); tt = np.arange(k) / SR
        padsig = sum(np.sin(2 * np.pi * _note(m) * tt) for m in ch) * np.minimum(1, tt / 0.3) * np.minimum(1, (4 * beat - tt) / 0.3)
        add(padsig, t_bar, 0.05)
        for q in range(4):
            tq = t_bar + q * beat
            if full:
                add(kick, tq, 0.55)
                if q in (1, 3): add(clap, tq, 0.22)
                add(tone(_note(ch[0] - 12), beat * 0.9, 0.25, (1, 0.3)), tq, 0.28)
            for e in range(2):
                if full: add(hat, tq + e * beat / 2, 0.12)
                m = ch[(q * 2 + e) % 3] + 12
                add(tone(_note(m), 0.5, 0.18), tq + e * beat / 2, 0.16)
    fade = np.minimum(1, np.arange(n) / SR / 0.5) * np.minimum(1, (duration - np.arange(n) / SR) / 1.5)
    return out * fade


def make_audio_music(duration, events, out_wav, seed=7):
    rng = np.random.default_rng(seed)
    n = int(SR * duration)
    mix = music(duration) * 0.9
    gens = {"bang": (bang, 0.8), "pop": (pop, 0.6), "whoosh": (whoosh, 0.35), "tick": (tick, 0.0)}
    for t0, kind in events:
        g, vol = gens[kind]
        if vol == 0: continue
        s = g(rng) * vol
        i = int(t0 * SR)
        if i >= n: continue
        m = min(len(s), n - i); mix[i:i + m] += s[:m]
    mix = np.tanh(mix / max(1e-6, np.percentile(np.abs(mix), 99.5)) * 0.9) * 0.9
    st = np.stack([mix, mix], axis=1)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())


def _lowpass(x, cutoff):
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


def _reverb(x, seconds=1.6, wet=0.3, rng=None):
    rng = rng or np.random.default_rng(1)
    n = int(SR * seconds)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (seconds / 4))
    ir /= np.sqrt(np.sum(ir ** 2))
    from scipy.signal import fftconvolve
    wetsig = fftconvolve(x, ir)
    dry = np.concatenate([x, np.zeros(len(wetsig) - len(x))])
    out = dry * (1 - wet) + wetsig * wet
    return out


def firework(rng):
    """Launch whistle, deep boom with crack, and a long crackling tail, with some reverb."""
    pre = 0.7
    n = int(SR * (pre + 2.6))
    t = np.arange(n) / SR
    out = np.zeros(n)
    # launch: thin rising whistle with air
    k = int(SR * pre)
    tw = np.arange(k) / SR
    f = 700 + 1500 * (tw / pre) ** 1.5
    whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.10 + rng.standard_normal(k) * 0.05
    whistle *= np.minimum(1, tw / 0.1) * (0.4 + 0.6 * tw / pre)
    out[:k] += whistle
    # boom: low noise thump plus sharp crack
    b = int(SR * 1.6)
    noise = rng.standard_normal(b)
    low = _lowpass(noise, 180) * 9 * env(b, 0.002, 0.35)
    thump = np.sin(2 * np.pi * 42 * np.arange(b) / SR) * env(b, 0.002, 0.25) * 0.9
    crack = noise * env(b, 0.0003, 0.018) * 0.9
    out[k:k + b] += low + thump + crack
    # crackle tail: many tiny bright pops, thinning out
    for _ in range(260):
        d = 0.25 + rng.exponential(0.55)
        i = k + int(SR * d)
        if i >= n - 200: continue
        L = int(SR * (0.002 + rng.random() * 0.004))
        click = rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 3))
        out[i:i + L] += click * (0.35 + rng.random() * 0.4) * np.exp(-d / 1.4)
    out = _reverb(out, 1.8, 0.28, rng)[:n]
    return out


def make_audio_music2(duration, events, out_wav, seed=7):
    """Music bed plus realistic fireworks (bang events start their launch 0.7 s early)."""
    rng = np.random.default_rng(seed)
    n = int(SR * duration)
    L = music(duration) * 0.75
    R = L.copy()
    for t0, kind in events:
        if kind == "bang":
            s = firework(rng) * 0.9; start = t0 - 0.7; pan = rng.uniform(-0.6, 0.6)
        elif kind == "pop":
            s = pop(rng) * 0.5; start = t0; pan = rng.uniform(-0.4, 0.4)
        elif kind == "whoosh":
            s = whoosh(rng) * 0.3; start = t0; pan = 0.0
        else:
            continue
        i = int(max(0, start) * SR)
        if i >= n: continue
        m = min(len(s), n - i)
        L[i:i + m] += s[:m] * (1 - pan) ; R[i:i + m] += s[:m] * (1 + pan)
    peak = max(np.percentile(np.abs(L), 99.7), np.percentile(np.abs(R), 99.7), 1e-6)
    st = np.stack([np.tanh(L / peak * 0.9), np.tanh(R / peak * 0.9)], axis=1) * 0.9
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
