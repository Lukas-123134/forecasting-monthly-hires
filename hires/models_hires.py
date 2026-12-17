# Steps 6 and 7: fit models on training, compare one-month-ahead forecasts on validation.
# Rules, fixed before any score was seen:
#   - every setting comes from the training months only and then stays fixed
#   - each forecast for month t uses the real values up to month t-1
#   - winner = lowest mean squared error over all 62 validation months
#   - the months before COVID (to February 2020) are also shown, as extra information
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import acf
from statsmodels.tsa.statespace.sarimax import SARIMAX

folder = Path(__file__).parent
read = lambda f: pd.read_csv(folder / f, parse_dates=["month"], index_col="month")["percent_change"].dropna()
train, valid = read("1_hires.csv"), read("1_hires_validation.csv")
y = pd.concat([train, valid]).asfreq("MS")

# Month averages, from training months only
average = train.groupby(train.index.month).mean()
season = pd.Series(average[y.index.month].to_numpy(), index=y.index)
left = y - season                                # what the season does not explain


def month_average_plus_lags(p):
    """forecast = month average + phi_1 * (last month's leftover) + phi_2 * (the one before) ..."""
    lags = pd.concat([left.shift(k) for k in range(1, p + 1)], axis=1)
    fit = lags.loc[train.index].dropna()
    phi = np.linalg.lstsq(fit.to_numpy(), left[fit.index].to_numpy(), rcond=None)[0]
    print(f"month average + {p} lag(s): phi =", phi.round(2))
    return season + pd.Series(lags.to_numpy() @ phi, index=y.index)


def sarima(order, seasonal):
    fit = SARIMAX(train.asfreq("MS"), order=order, seasonal_order=(*seasonal, 12)).fit(disp=False)
    print("SARIMA", order, seasonal, "converged:", fit.mle_retvals["converged"], fit.params.round(2).to_dict())
    return fit.apply(y, refit=False).predict()   # same settings, history updated month by month


forecasts = {
    "Zero": y * 0,
    "Same month last year": y.shift(12),
    "Month average": season,
    "B1: month average + lag 1": month_average_plus_lags(1),
    "B2: month average + lags 1, 2": month_average_plus_lags(2),
    "SARIMA (1,0,0)(1,0,0)12": sarima((1, 0, 0), (1, 0, 0)),
    "SARIMA (1,0,0)(0,1,1)12": sarima((1, 0, 0), (0, 1, 1)),
    "SARIMA (0,0,1)(0,1,1)12": sarima((0, 0, 1), (0, 1, 1)),
}

calm = valid.index[valid.index <= "2020-02-01"]
rows = []
for name, f in forecasts.items():
    e = y - f
    rows.append({"model": name, "MSE all": (e[valid.index] ** 2).mean(), "RMSE all": (e[valid.index] ** 2).mean() ** 0.5,
                 "MAE all": e[valid.index].abs().mean(), "RMSE before COVID": (e[calm] ** 2).mean() ** 0.5,
                 "MAE before COVID": e[calm].abs().mean()})
table = pd.DataFrame(rows).sort_values("MSE all")
table.round(2).to_csv(folder / "scores_hires_validation.csv", index=False)

if __name__ == "__main__":
    print(table.round(2).to_string(index=False))
    for name in ("Month average", "B1: month average + lag 1", "B2: month average + lags 1, 2"):
        e = (y - forecasts[name])[train.index].dropna()
        r, band = acf(e, nlags=24)[1:], 1.96 / len(e) ** 0.5
        print("training residuals,", name, "outside band:", {k: round(float(r[k - 1]), 2) for k in range(1, 25) if abs(r[k - 1]) > band})

    fig, (a, b) = plt.subplots(2, 1, figsize=(13, 8), constrained_layout=True)
    for ax, months, title in [(a, calm, "Before COVID: July 2016 to February 2020"), (b, valid.index, "All validation months")]:
        ax.plot(months, y[months], color="black", marker="o", ms=3, lw=1.2, label="what happened")
        ax.plot(months, forecasts["B1: month average + lag 1"][months], color="#c0392b", lw=1.4, label="B1 forecast")
        ax.axhline(0, color="grey", lw=0.7)
        ax.set(title=title, ylabel="percent change (log)")
        ax.legend(frameon=False)
    fig.savefig(folder / "forecasts_hires_validation.png", dpi=130)
