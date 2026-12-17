"""Match the script's sentences and clauses to the voice recordings by their pauses.

    python video/align_voice.py WAV_FOLDER      (1.wav ... 8.wav, mono, 16 kHz)

Finds where the voice stops, then chooses the pauses that best fit the length of each clause. Writes
video/voice_times.json. Times inside a clause are estimated from the number of letters.
"""
import json, re, sys, wave
from pathlib import Path
import numpy as np

here = Path(__file__).parent
text = (here / "speaking_script.md").read_text(); text = text[text.index("## 1."):]
out = []
for n, part in enumerate(re.split(r"^## ", text, flags=re.M)[1:], 1):
    words = " ".join(l for l in part.splitlines()[1:] if l and l[0] not in ">#*")
    clauses = [c.strip() for c in re.findall(r".+?(?:[.?!,:](?=\s|$)|$)", words) if c.strip()]
    with wave.open(f"{sys.argv[1]}/{n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; sr = w.getframerate()
    hop = sr // 100; e = np.sqrt(np.add.reduceat(x**2, range(0, len(x) // hop * hop, hop)) / hop + 1e-12); db = 20 * np.log10(e)
    lo, hi = np.percentile(db, 8), np.percentile(db, 85); loud = db > lo + 0.35 * (hi - lo)
    idx = np.flatnonzero(loud); start, end = idx[0] / 100, idx[-1] / 100 + .01
    gaps, k = [], idx[0]
    for a, b in zip(idx[:-1], idx[1:]):
        if b - a > 12: gaps.append(((a + 1) / 100, b / 100))
    size = np.array([len(re.sub(r"\W", "", re.sub(r"\d+", lambda m: "x" * 5 * len(m[0]), c))) + 2 for c in clauses], float)
    # voiced time up to each point, so that long pauses do not count as speech
    voiced = np.cumsum(loud) / 100; V = lambda t: voiced[min(int(t * 100), len(voiced) - 1)]
    rate = V(end) / size.sum(); m, G = len(clauses), len(gaps)
    # dynamic programme: clause j ends at gap g; an end may also have no pause (then it is interpolated)
    ends = [-1] + list(range(G)) + [G]; pos = [0.0] + [V(g[0]) for g in gaps] + [V(end)]; plen = [0] + [g[1] - g[0] for g in gaps] + [9]
    cost = np.full((m + 1, G + 2), 1e9); back = {}; cost[0, 0] = 0
    for j in range(1, m + 1):
        for g in range(1, G + 2):
            for s in (1, 2, 3):                       # up to three clauses spoken without a pause
                if j - s < 0: continue
                want = size[j - s:j].sum() * rate
                for h in range(g):
                    if cost[j - s, h] >= 1e9: continue
                    got = pos[g] - pos[h]; miss = (got - want)**2 / (0.12 * want + .1)
                    strong = 0.9 if clauses[j - 1][-1] in ".?!" else 0.3
                    skipped = sum(max(0, p - .25) for p in plen[h + 1:g])
                    c = cost[j - s, h] + miss + 0.45 * (s - 1) + sum(.8 for q in clauses[j - s:j - 1] if q[-1] in ".?!") - strong * min(plen[g], .7) + .9 * skipped
                    if c < cost[j, g]: cost[j, g] = c; back[j, g] = (s, h)
    j, g, rows = m, G + 1, []
    while j > 0:
        s, h = back[j, g]; a = start if h == 0 else gaps[h - 1][1]; b = end if g == G + 1 else gaps[g - 1][0]
        cut = a + (b - a) * np.r_[0, np.cumsum(size[j - s:j])] / size[j - s:j].sum()
        rows = [dict(section=n, start=round(float(cut[q]), 2), end=round(float(cut[q + 1]), 2), text=clauses[j - s + q], pause_after=bool(q == s - 1)) for q in range(s)] + rows
        j, g = j - s, h
    out.append(dict(section=n, length=round(len(x) / sr, 3), clauses=rows))
    print(f"\n{n}: {len(x)/sr:.1f}s, speech {start:.2f}-{end:.2f}, {G} pauses, {size.sum()/V(end):.1f} letters/s, fit {cost[m, G+1]/m:.2f}")
    for r in rows: d = r['end'] - r['start']; print(f"  {r['start']:6.2f} {r['end']:6.2f} {len(r['text'])/max(d,.01):5.1f}/s {'' if r['pause_after'] else '~'} {r['text'][:80]}")
(here / "voice_times.json").write_text(json.dumps(out, indent=1))
