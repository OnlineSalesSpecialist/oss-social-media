"""Sound for the New Year video (holiday_video.py, 9 s): a clock ticking down
while 2026 rolls to 2027 (roll at 3.4 s), a big firework at 3.9 s on the
spark burst, more fireworks after, over the music bed. All synthesised.

Usage: python3 nieuwjaar_sfx.py out.wav [duration]
"""
import sys, wave
import numpy as np
from sfx import SR, tick, firework, music

dur = float(sys.argv[2]) if len(sys.argv) > 2 else 9.0
rng = np.random.default_rng(27)
n = int(SR * dur)
L = np.zeros(n)
# music bed fades in after the bang
m = music(dur) * 0.6
fade_in = np.clip((np.arange(n) / SR - 3.7) / 0.4, 0, 1)
L += m * fade_in
R = L.copy()

def add(s, t0, g, pan=0.0):
    i = int(t0 * SR)
    if i < 0 or i >= n: return
    k = min(len(s), n - i)
    L[i:i + k] += s[:k] * g * (1 - pan); R[i:i + k] += s[:k] * g * (1 + pan)

for j, t0 in enumerate([0.9, 1.4, 1.9, 2.4, 2.9, 3.4]):
    add(tick(rng), t0, 2.2 + j * 0.4)
# fireworks: firework() starts its launch whistle 0.7 s before the boom
for t0, g in [(3.9, 1.3), (4.7, 0.9), (5.4, 1.0), (6.2, 0.8), (7.0, 0.9), (7.6, 0.7)]:
    add(firework(rng), t0 - 0.7, g, rng.uniform(-0.6, 0.6))

fade = np.clip((dur - np.arange(n) / SR) / 0.8, 0, 1)
L *= fade; R *= fade
peak = max(np.percentile(np.abs(L), 99.8), np.percentile(np.abs(R), 99.8), 1e-6)
st = np.stack([np.tanh(L / peak * 0.9), np.tanh(R / peak * 0.9)], axis=1) * 0.9
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
