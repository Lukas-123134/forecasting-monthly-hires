# Are the misses white noise? Four models, training months only (same months for all: 2003-03 to 2016-06).
# White noise = average zero, steady spread, no link between months.
import contextlib, io
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
with contextlib.redirect_stdout(io.StringIO()):
    import kalman_hires as k
    import sarimax_sp500_hires as s

months = k.train[k.train >= "2003-03-01"]
plain, stocks = s.forms["no stocks"][0], s.forms[s.best][0]
# Misses, and how many time-pattern settings were estimated (Ljung-Box subtracts these)
misses = {"SARIMAX with S&P 500": (stocks.resid[months], 2), "SARIMA (0,0,1)(0,1,1)12": (plain.resid[months], 2),
          "Kalman with inputs": ((k.yearly - k.forecasts["Kalman with inputs"].yearly)[months], 2),
          "Kalman twin, no inputs": ((k.yearly - k.forecasts["Kalman twin, no inputs"].yearly)[months], 2)}
fig, axes = plt.subplots(2, 2, figsize=(13, 7), sharex=True, sharey=True, constrained_layout=True)
band = 1.96 / np.sqrt(len(months)); print(len(months), "months, band +/-%.3f" % band)
for ax, (n, (e, df)) in zip(axes.flat, misses.items()):
    assert e.notna().all()
    lb = acorr_ljungbox(e, lags=[6, 12, 24, 36], model_df=df)["lb_pvalue"]
    sq = acorr_ljungbox(e**2, lags=[12])["lb_pvalue"].iloc[0]
    h = len(e) // 2; r = acf(e, nlags=36)[1:]
    print(f"\n{n}\n  average {e.mean():.2f} (p = {stats.ttest_1samp(e, 0).pvalue:.2f}); spread {e[:h].std():.2f} then {e[h:].std():.2f} (Levene p = {stats.levene(e[:h], e[h:]).pvalue:.2f}); squared misses lag 12 p = {sq:.2g}")
    print("  Ljung-Box p:", {i: float(f"{p:.2g}") for i, p in lb.items()})
    print("  lags outside band:", {i + 1: round(float(v), 2) for i, v in enumerate(r) if abs(v) > band})
    ax.axhspan(-band, band, color="#d9dde3", label="white-noise band (95%)")
    ax.vlines(range(1, 37), 0, r, color=["#d1495b" if abs(v) > band else "#2a78d6" for v in r], lw=3)
    ax.axhline(0, color="black", lw=.6); ax.set_title(n); ax.set_xticks(range(0, 37, 6))
    ax.spines[["top", "right"]].set_visible(False)
for ax in axes[1]: ax.set_xlabel("lag (months)")
for ax in axes[:, 0]: ax.set_ylabel("link between misses (ACF)")
axes[0, 0].legend(frameon=False, loc="upper right")
fig.suptitle("Misses on the training months: red bars are outside the white-noise band")
fig.savefig(k.folder / "white_noise_models_hires.png", dpi=130)
