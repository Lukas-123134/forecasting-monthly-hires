# Step 5 (prompt card 3.3): does the monthly change in hires look weakly stationary?
# Training part only. Three versions of the series are checked in the same way.
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import acf, pacf

folder = Path(__file__).parent
x = pd.read_csv(folder / "1_hires.csv", parse_dates=["month"], index_col="month")["percent_change"].dropna()
versions = {
    "A. As it is": x,
    "B. Minus the average for that month": x - x.groupby(x.index.month).transform("mean"),
    "C. Minus the same month last year": x.diff(12).dropna(),
}

fig, axes = plt.subplots(3, 3, figsize=(15, 10), constrained_layout=True)
for row, (name, s) in zip(axes, versions.items()):
    half = len(s) // 2
    a, b = s.iloc[:half], s.iloc[half:]
    month = s.groupby(s.index.month).mean()
    r = acf(s, nlags=36)[1:]
    p = pacf(s, nlags=36, method="ywm")[1:]
    ra, rb = acf(a, nlags=24)[1:], acf(b, nlags=24)[1:]
    band = 1.96 / np.sqrt(len(s))
    print(f"\n{name}: n = {len(s)}, band +-{band:.2f}")
    print(f"  mean   first half {a.mean():+.2f}, second half {b.mean():+.2f}; month averages from {month.min():+.1f} to {month.max():+.1f}")
    print(f"  spread first half {a.std():.1f}, second half {b.std():.1f}, ratio {b.std() / a.std():.2f}; by thirds",
          [round(float(q.std()), 1) for q in np.array_split(s, 3)])
    print("  ACF  ", {k: round(float(r[k - 1]), 2) for k in (1, 2, 3, 6, 11, 12, 13, 24)}, "lags outside band:", [k for k in range(1, 37) if abs(r[k - 1]) > band])
    print("  PACF ", {k: round(float(p[k - 1]), 2) for k in (1, 2, 3, 6, 11, 12, 13, 24)}, "lags outside band:", [k for k in range(1, 37) if abs(p[k - 1]) > band])
    print(f"  ACF first vs second half: lag 1 {ra[0]:+.2f} / {rb[0]:+.2f}, lag 12 {ra[11]:+.2f} / {rb[11]:+.2f}, "
          f"largest gap {np.abs(ra - rb).max():.2f} at lag {np.abs(ra - rb).argmax() + 1}")
    row[0].plot(s.index, s, color="#2a78d6", lw=1.1)
    row[0].axhline(0, color="black", lw=0.8)
    row[0].set(title=name, ylabel="percentage points", ylim=(-36, 36))
    for ax, values, label in [(row[1], r, "ACF"), (row[2], p, "PACF")]:
        lags = np.arange(1, 37)
        ax.axhspan(-band, band, color="#dddddd")
        ax.axhline(0, color="black", lw=0.8)
        ax.vlines(lags, 0, values, color=["#c0392b" if k % 12 == 0 else "#2a78d6" for k in lags], lw=3)
        ax.set(title=label, ylim=(-1, 1), xlabel="lag (months)", xticks=[1, 6, 12, 18, 24, 30, 36])
fig.savefig(folder / "stationarity_hires.png", dpi=130)
