# THE ONE-TIME TEST OF THE HIRES MODELS.   python test_hires.py REPO rehearse   or   python test_hires.py REPO TEST
# Rules, frozen before the test months were looked at:
#   - test months: September 2021 to October 2026 (62); one month ahead; settings frozen, history updated monthly
#   - chosen model: SARIMAX (0,0,1)(0,1,1)12 with the S&P 500 (lowest validation error of 16)
#   - main result: every model refitted the same way on training plus validation (to August 2021), chapter 6 p. 20
#   - main score: squared error over all 62 months (shown as RMSE). MAE is also shown.
#   - main comparison: chosen model against plain SARIMA (0,0,1)(0,1,1)12 and against same month last year
#   - secondary, for information: the same table with settings from training only (to June 2016)
#   - left out: the 49-industry version, replaced by the S&P 500 before
#   - consumer prices for October 2025 were never published: September 2025 is carried forward
#   - nothing is changed after the scores are seen
# "rehearse" refits on training only and must give back the validation table. It does not load any test month.
import contextlib, glob, io, json, sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX
warnings.filterwarnings("ignore")
with contextlib.redirect_stdout(io.StringIO()):
    import joint_hires as j
    import kalman_hires as k
    import models_13_15_hires as n
    import inputs_hires as inp

repo, mode = Path(sys.argv[1]), sys.argv[2]
assert mode in ("rehearse", "TEST")
END = "2021-08" if mode == "rehearse" else "2026-10"
folder = Path(__file__).parent

bls = {}
for f in glob.glob(str(repo / "data/raw/jolts/*.json")) + glob.glob(str(repo / "data/raw/bls/bls_national*.json")):
    for s in json.load(open(f))["Results"]["series"]:
        for o in s["data"]:
            if o["period"] != "M13" and o["value"] not in ("-", ""):
                bls.setdefault(s["seriesID"], {})[pd.Timestamp(int(o["year"]), int(o["period"][1:]), 1)] = float(o["value"])
get = lambda i: pd.Series(bls[i]).sort_index().asfreq("MS")[:END]
fred = lambda c: pd.read_csv(repo / f"data/raw/fred/{c}.csv", parse_dates=[0], index_col=0).iloc[:, 0].reindex(pd.date_range("2000-01-01", END + "-01", freq="MS"))   # empty months stay empty
level = pd.DataFrame({"hires": get("JTU000000000000000HIL"), "quits": get("JTU000000000000000QUL"), "openings": get("JTU000000000000000JOL")})
X_all = inp.build(fred("FEDFUNDS"), fred("CEU0500000008"), get("CUUR0000SA0").ffill(), fred("IMPCH"), fred("HPIPONM226N"))
sp = [pd.read_csv(repo / f"data/raw/etf/{f}.csv", parse_dates=["Date"], index_col="Date")["Close"] for f in ("GSPC", "GSPC_2021_2026")]
sp = pd.concat([sp[0], sp[1][sp[1].index > sp[0].index[-1]]]).resample("MS").last()[:END]
past_year = 100 * np.log(sp).diff(12).shift(1)                   # S&P 500 over the 12 months ending the month before
logs = 100 * np.log(level)
y = logs["hires"].diff().dropna().round(2).asfreq("MS")          # the target; rounded as in the earlier files
dy = y.diff(12).dropna()
back = logs["hires"].shift(12) - logs["hires"].shift(1)


def run(last):
    """Fit all models on months up to `last`; return one-month-ahead forecasts of the monthly change for every month."""
    F = {}; tr = y[:last]
    F["Zero"] = y * 0
    F["Same month last year"] = y.shift(12)
    avg = tr.groupby(tr.index.month).mean(); season = pd.Series(avg[y.index.month].to_numpy(), index=y.index); left = y - season
    F["Month average"] = season
    for p, nm in ((1, "B1: month average + lag 1"), (2, "B2: month average + lags 1, 2")):
        lags = pd.concat([left.shift(i) for i in range(1, p + 1)], axis=1); a = lags[:last].dropna()
        phi = np.linalg.lstsq(a.to_numpy(), left[a.index].to_numpy(), rcond=None)[0]
        F[nm] = season + pd.Series(lags.to_numpy() @ phi, index=y.index)
    for o, S in (((1, 0, 0), (1, 0, 0)), ((1, 0, 0), (0, 1, 1)), ((0, 0, 1), (0, 1, 1))):
        nm = f"SARIMA ({o[0]},{o[1]},{o[2]})({S[0]},{S[1]},{S[2]})12"
        F[nm] = SARIMAX(tr, order=o, seasonal_order=(*S, 12)).fit(disp=False, maxiter=500).apply(y, refit=False).predict()
    x = past_year.diff(12).reindex(dy.index)
    for nm, o in (("SARIMAX with S&P 500", (0, 0, 1)), ("13: SARIMAX (1,0,1)(0,1,1)12 + S&P 500", (1, 0, 1))):
        f = SARIMAX(dy[:last], exog=x[:last], order=o, seasonal_order=(0, 0, 1, 12)).fit(disp=False, maxiter=500)
        F[nm] = f.apply(dy, exog=x, refit=False).predict() + y.shift(12)
        print("  ", nm, f.params.round(3).to_dict(), "converged", f.mle_retvals["converged"])
    # the Kalman filters: give the earlier code the longer data, keep its equations
    yearly = logs.diff(12)["2002-02":]; tm = yearly[:last].index
    k.yearly, k.train = yearly["hires"], tm
    k.y_mean, k.y_var = yearly.loc[tm, "hires"].mean(), yearly.loc[tm, "hires"].var()
    k.Y = k.yearly - k.y_mean; inputs = X_all.loc[yearly.index, k.names]; assert inputs.notna().all().all()
    U = ((inputs - inputs.loc[tm].mean()) / inputs.loc[tm].std()).to_numpy(); none = np.zeros((len(U), 0))
    for nm, num, u in (("Kalman with inputs", 14, U), ("Kalman twin, no inputs", 15, none)):
        r = k.fit(u); F[nm] = pd.Series(k.kalman(k.Y.to_numpy(), u, *k.unpack(r.x))[0] + k.y_mean, index=yearly.index) + back
        r2 = n.fit(r.x, u); F[f"{num}: {nm} + season"] = pd.Series(n.kalman_season(k.Y.to_numpy(), u, *n.unpack(r2.x))[0] + k.y_mean, index=yearly.index) + back
        print("  ", num, "b", n.unpack(r2.x)[1].round(2), "theta", round(float(n.unpack(r2.x)[4]), 3))
    j.yearly, j.train, j.mean, j.cov = yearly, tm, yearly.loc[tm].mean(), yearly.loc[tm].cov().to_numpy(); j.Y = yearly - j.mean
    with contextlib.redirect_stdout(io.StringIO()): r = j.fit("B")
    F["16: Kalman, hires + quits + openings"] = j.forecasts(r.x, "B")["hires"] + back
    return pd.DataFrame(F)


def score(F, months):
    E = -F.loc[months].sub(y[months], axis=0); assert E.notna().all().all() and len(E) == 62
    t = pd.DataFrame({"MSE": (E**2).mean(), "RMSE": (E**2).mean()**.5, "MAE": E.abs().mean()}).sort_values("MSE")
    return E, t


if mode == "rehearse":
    E, t = score(run("2016-06"), y["2016-07":"2021-08"].index)
    old = pd.read_csv(folder / "scores_hires_validation_16_models.csv", index_col="model")
    t["RMSE in old table"] = old["RMSE all"]; print(t.round(2).to_string())
    assert (t["RMSE"] - t["RMSE in old table"]).abs().max() < 0.03, "rehearsal does not match"
    print("rehearsal passed")
else:
    out = folder / "scores_hires_TEST.csv"
    assert not out.exists(), "the test has already been run"
    months = y["2021-09":"2026-10"].index
    print("MAIN: settings from January 2001 to August 2021"); main = run("2021-08"); E, t = score(main, months)
    print("\nSECONDARY: settings from January 2001 to June 2016"); E2, t2 = score(run("2016-06"), months)
    t["RMSE, training-only settings"], t["MAE, training-only settings"] = t2["RMSE"], t2["MAE"]
    t.round(3).to_csv(out, index_label="model"); print("\n", t.round(2).to_string())
    pd.concat([y[months].rename("actual"), main.loc[months]], axis=1).round(3).to_csv(folder / "forecasts_hires_TEST.csv", index_label="month")
    lead = "SARIMAX with S&P 500"; rng = np.random.default_rng(0)
    for b, A in (("SARIMA (0,0,1)(0,1,1)12", E), ("Same month last year", E), ("SARIMA (0,0,1)(0,1,1)12", E2)):
        g = A[lead]**2 - A[b]**2; N, L = 62, 6
        d = [np.concatenate([np.take(g.to_numpy(), range(i, i + L), mode="wrap") for i in rng.integers(0, N, N // L + 1)])[:N].mean() for _ in range(10000)]
        print(("main" if A is E else "secondary"), f"chosen minus {b}: {g.mean():.2f}, 95% {np.percentile(d, 2.5):.2f} to {np.percentile(d, 97.5):.2f}; better in {(g < 0).sum()} of 62")
    print("by year, RMSE:\n", (E[[lead, "SARIMA (0,0,1)(0,1,1)12", "Same month last year"]]**2).groupby(E.index.year).mean().pow(.5).round(2).to_string())
