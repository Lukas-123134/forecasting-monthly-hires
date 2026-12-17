"""Join Lukas's eight recordings into video/out/hires_audio.wav, cut as in timings.js.

    python video/hires/make_audio.py

Only trims the silence at the ends, evens out the loudness of the sections and adds 20 ms fades. No effects.
"""
import json, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
here = Path(__file__).parent; R = 44100
T = json.loads((here / "timings.js").read_text()[len("window.TIMES = "):-2])
files = sorted((here.parent / "voice").glob("*.m4a")); assert len(files) == len(T["sections"]) == 8
out = np.zeros(round(T["total"] * R)); parts = []
with tempfile.TemporaryDirectory() as d:
    for f, s in zip(files, T["sections"]):
        subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{R}", "-c", "1", str(f), f"{d}/a.wav"], check=True)
        with wave.open(f"{d}/a.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
        x = x[round(s["cut"][0] * R):round(s["cut"][1] * R)].copy(); n = R // 50
        x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        b = np.sqrt(np.mean(x[:len(x) // 4410 * 4410].reshape(-1, 4410)**2, axis=1)); level = np.sqrt(np.mean(b[b > .3 * np.percentile(b, 90)]**2))
        parts.append((round(s["start"] * R), x / level)); print(f"{f.name}: speech level {20 * np.log10(level):.1f} dB, {len(x) / R:.1f} s")
for a, x in parts: out[a:a + len(x)] += x[:len(out) - a]
out *= .09                                          # about -21 dB speech level
peak = np.abs(out); over = peak > .7; out[over] = np.sign(out[over]) * (.7 + .25 * np.tanh((peak[over] - .7) / .25)); print("peak", np.abs(out).max().round(2), "share softened", over.mean().round(6))
(here.parent / "out").mkdir(exist_ok=True)
with wave.open(str(here.parent / "out/hires_audio.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((out * 32767).astype(np.int16).tobytes())
