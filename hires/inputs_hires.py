# Builds the Kalman filter inputs for hires. Training months only (to June 2016).
# We forecast month t at the end of the day on which hires for month t-1 are published.
# Every input is a change over 12 months, then delayed so that it was already published.
from pathlib import Path
import numpy as np
import pandas as pd

folder = Path(__file__).parent
read = lambda f: pd.read_csv(folder / f, parse_dates=["month"], index_col="month").iloc[:, 0].asfreq("MS")
delay = pd.read_csv(folder / "delays_hires.csv", index_col="input")["months_older_than_forecast_month"]

log_change = lambda s: 100 * np.log(s).diff(12)          # percent change over 12 months


def build(rate, pay, prices, imports, houses):
    return pd.DataFrame({
        "interest_rate": rate.diff(12).shift(delay["interest_rate"]),     # percentage points: the rate gets close to 0
        "real_pay": log_change(pay / prices).shift(max(delay["pay"], delay["consumer_prices"])),
        "china_imports": log_change(imports).shift(delay["china_imports"]),
        "house_prices": log_change(houses).shift(delay["house_prices"]),
    })


if __name__ == "__main__":
    raw = [read(f"extra_{n}.csv") for n in ["interest_rate", "hourly_pay", "consumer_prices", "china_imports", "house_prices"]]
    X = build(*raw)
    y = log_change(read("1_hires.csv")).rename("hires_yearly_change")
    table = pd.concat([y, X], axis=1)[:"2016-06"].dropna()
    table.round(3).to_csv(folder / "inputs_hires_training.csv")
    print(len(table), "months,", table.index[0].strftime("%Y-%m"), "to", table.index[-1].strftime("%Y-%m"))
    print(table.describe().loc[["mean", "std", "min", "max"]].round(2))

    # Future check: change every raw value from a cut month on; inputs that should not see it must stay the same.
    t = pd.Timestamp("2010-06-01")
    names = {"interest_rate": [0], "real_pay": [1, 2], "china_imports": [3], "house_prices": [4]}
    for col, which in names.items():
        k = {"real_pay": 1}.get(col) or delay[col]
        cut = t - pd.DateOffset(months=int(k) - 1)        # first month that must NOT be used
        changed = [s.where(s.index < cut, s * 2) if i in which else s for i, s in enumerate(raw)]
        one_earlier = [s.where(s.index < cut - pd.DateOffset(months=1), s * 2) if i in which and i != 2 else s for i, s in enumerate(raw)]
        assert np.isclose(build(*changed).loc[t, col], X.loc[t, col]), col
        assert not np.isclose(build(*one_earlier).loc[t, col], X.loc[t, col]), col
    print("future check passed for", list(names))

    print("\nBY HAND, forecast month 2010-06")
    h = raw[4]; a, b = h["2010-04-01"], h["2009-04-01"]
    print(f"  house prices: April 2010 = {a}, April 2009 = {b}, 100*log({a}/{b}) = {100*np.log(a/b):.3f}, table = {X.loc[t,'house_prices']:.3f}")
    r = raw[0]; print(f"  interest rate: May 2010 {r['2010-05-01']} - May 2009 {r['2009-05-01']} = {X.loc[t,'interest_rate']:.2f}")
