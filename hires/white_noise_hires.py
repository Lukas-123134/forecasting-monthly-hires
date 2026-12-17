# Is it white noise? Training months only.
# White noise = average zero, steady spread, no link between months.
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.statespace.sarimax import SARIMAX

folder = Path(__file__).parent
train = pd.read_csv(folder / "1_hires.csv", parse_dates=["month"], index_col="month")["percent_change"].dropna().asfreq("MS")
fit = SARIMAX(train, order=(0, 0, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
misses = fit.resid.iloc[13:]

lags = [6, 12, 24, 36]
table = pd.DataFrame({
    "hires change (before model)": acorr_ljungbox(train, lags=lags)["lb_pvalue"],
    "model misses": acorr_ljungbox(misses, lags=lags, model_df=2)["lb_pvalue"],   # 2 settings were estimated
    "size of misses (squared)": acorr_ljungbox(misses ** 2, lags=lags)["lb_pvalue"],
})
print("Ljung-Box p-values (below 0.05 = not white noise)")
print(table.to_string(float_format=lambda v: f"{v:.2g}"))
print("average miss %.2f, p = %.2f" % (misses.mean(), stats.ttest_1samp(misses, 0).pvalue))
half = len(misses) // 2
print("spread %.2f then %.2f, Levene p = %.2f" % (misses.iloc[:half].std(), misses.iloc[half:].std(),
                                                stats.levene(misses.iloc[:half], misses.iloc[half:]).pvalue))
