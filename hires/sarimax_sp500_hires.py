# Tenth model: the validation winner plus the S&P 500 (SARIMAX). Replaces the 49-industry version by choice, not by score.
# Stock input for month t = return over the 12 months ending in month t-1.
# Stocks enter the same way as in sarimax_hires.py (change in the past-year return from a year before).
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

import models_hires as m

read = lambda f: pd.read_csv(m.folder / f, parse_dates=["month"], index_col="month")["percent_change"]
stocks = pd.concat([read("extra_sp500.csv"), read("extra_sp500_validation.csv")]).asfreq("MS")
x = stocks.rolling(12).sum().shift(1)
dy = m.y.diff(12).dropna()                      # hires change minus the same month last year (D = 1)
last_train = m.train.index[-1]


def fit(inputs):
    X = None if inputs is None else inputs.reindex(dy.index)
    part = lambda z: None if z is None else z[:last_train]
    return SARIMAX(dy[:last_train], exog=part(X), order=(0, 0, 1), seasonal_order=(0, 0, 1, 12)).fit(disp=False), X


forms = {"no stocks": fit(None), "level: past-year return": fit(x), "standard: its change from a year before": fit(x.diff(12))}
print("TRAINING ONLY")
for name, (f, _) in forms.items():
    print(f"  {name}: AIC {f.aic:.1f}, BIC {f.bic:.1f}", f.params.round(3).to_dict(), "p:", f.pvalues.round(4).to_dict())
best = "standard: its change from a year before"     # fixed beforehand
print("used:", best)

f, X = forms[best]
m.forecasts["SARIMAX with S&P 500"] = f.apply(dy, exog=X, refit=False).predict() + m.y.shift(12)
print("VALIDATION")
winner = "SARIMA (0,0,1)(0,1,1)12"
v, calm = m.valid.index, m.calm
for n in [winner, "SARIMAX with S&P 500"]:
    e = (m.y - m.forecasts[n])
    print(f"  {n}: RMSE all {np.sqrt((e[v]**2).mean()):.2f}, MAE all {e[v].abs().mean():.2f} | before COVID RMSE {np.sqrt((e[calm]**2).mean()):.2f}, MAE {e[calm].abs().mean():.2f}")
gap = ((m.y - m.forecasts["SARIMAX with S&P 500"])**2 - (m.y - m.forecasts[winner])**2)[v]
print("squared error gap (minus = stocks help): mean %.2f" % gap.mean(), "| months where stocks help:", int((gap < 0).sum()), "of", len(gap))
print("by year", gap.groupby(gap.index.year).sum().round(0).to_dict())
show = pd.DataFrame({"actual": m.y, "plain": m.forecasts[winner], "stocks": m.forecasts["SARIMAX with S&P 500"], "stock input": x})["2020-03":"2020-08"]
print(show.round(1))
