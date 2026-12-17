# Model 16 for hires: hires, quits and job openings forecast together by one Kalman filter. TRAINING MONTHS ONLY here.
#   y_i[t] = trend part of series i + v_i[t] + theta_i*v_i[t-12]      (y = change from a year earlier, minus its average)
#   Version A, one shared trend:  trend part = c_i * x[t],  x[t] = a*x[t-1] + w[t],  c for hires = 1
#   Version B, linked trends:     trend part = x_i[t],      x[t] = A x[t-1] + w[t],  A is 3 by 3
# Rule, set before fitting: the version with the lower AIC on training goes to validation, once. Same news, same months.
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.linalg import block_diag
from scipy.optimize import minimize
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf
from statsmodels.tsa.statespace.mlemodel import MLEModel

folder = Path(__file__).parent
read = lambda f: pd.read_csv(folder / f, parse_dates=["month"], index_col="month").iloc[:, 0]
names = ["hires", "quits", "openings"]
level = pd.concat({n: pd.concat([read(f + ".csv"), read(f + "_validation.csv")]) for n, f in
                   zip(names, ["1_hires", "2_quits", "3_job_openings"])}, axis=1).asfreq("MS")
logs = 100 * np.log(level)
yearly = logs.diff(12)["2002-02":]
train, valid = yearly[:"2016-06"].index, yearly["2016-07":].index
mean, cov = yearly.loc[train].mean(), yearly.loc[train].cov().to_numpy()
Y = yearly - mean
SHIFT = np.zeros((13, 13)); SHIFT[1:, :-1] = np.eye(12)          # noise now, 1 month ago, ..., 12 months ago


def parts(p, version):
    """Turn the list of numbers into: trend matrix A, loadings c, trend shocks Q, noise R, theta."""
    R, theta = np.exp(p[:3]), np.tanh(p[3:6]); q = p[6:]
    if version == "A":
        return np.array([[np.tanh(q[0])]]), np.r_[1, q[2:4]][:, None], np.array([[np.exp(q[1])]]), R, theta
    L = np.zeros((3, 3)); L[np.tril_indices(3)] = q[9:15]; L[np.diag_indices(3)] = np.exp(np.diag(L))
    return q[:9].reshape(3, 3), np.eye(3), L @ L.T, R, theta


def build(p, version, y):
    A, c, Q, R, theta = parts(p, version); k = len(A); n = k + 39
    m = MLEModel(y, k_states=n, k_posdef=k + 3)
    T = block_diag(A, SHIFT, SHIFT, SHIFT); Z = np.zeros((3, n)); Z[:, :k] = c
    sel = np.zeros((n, k + 3)); sel[:k, :k] = np.eye(k)
    for i in range(3):
        j = k + 13 * i; Z[i, j] = 1; Z[i, j + 12] = theta[i]; sel[j, k + i] = 1
    W = block_diag(Q, np.diag(R))
    m["transition"], m["design"], m["selection"], m["state_cov"] = T, Z, sel, W
    P0 = block_diag(cov[:1, :1] if version == "A" else cov, *[r * np.eye(13) for r in R])
    m.ssm.initialize_known(np.zeros(n), T @ P0 @ T.T + sel @ W @ sel.T)
    m.ssm.loglikelihood_burn = 0
    return m


def loss(p, version):
    if version == "B" and abs(np.linalg.eigvals(p[6:15].reshape(3, 3))).max() > 0.999: return 1e6
    try: v = -build(p, version, Y.loc[train].to_numpy()).ssm.loglike()
    except np.linalg.LinAlgError: return 1e6
    return v if np.isfinite(v) else 1e6


def fit(version):
    s = np.diag(cov); best = None
    for share in (0.15, 0.4):
        for th in (-0.5, -0.95):
            noise = np.r_[np.log(s * share / 2), np.full(3, np.arctanh(th))]
            trend = np.r_[np.arctanh(0.95), np.log(s[0] * 0.08), np.sqrt(s[1:] / s[0])] if version == "A" else \
                np.r_[(0.93 * np.eye(3)).ravel(), np.log(np.sqrt(s[0] * 0.08)), 0, np.log(np.sqrt(s[1] * 0.08)), 0, 0, np.log(np.sqrt(s[2] * 0.08))]
            p = np.r_[noise, trend]
            for _ in range(3): r = minimize(loss, p, args=(version,), method="BFGS", options=dict(maxiter=400)); p = r.x
            print(f"   {version} start ({share}, {th}): {-r.fun:.3f}", flush=True)
            if best is None or r.fun < best.fun: best = r
    return best


def forecasts(p, version, y=None):
    """One-month-ahead forecasts of the yearly changes, settings frozen."""
    y = Y if y is None else y
    f = build(p, version, y.to_numpy()).ssm.filter().forecasts.T
    return pd.DataFrame(f, index=y.index, columns=names) + mean


if __name__ == "__main__":
    out = {}
    for v in "AB":
        r = fit(v); n = len(r.x); aic, bic = 2 * r.fun + 2 * n, 2 * r.fun + n * np.log(len(train))
        out[v] = (aic, r.x); A, c, Q, R, th = parts(r.x, v)
        print(f"\nVersion {v}: {n} numbers, log-likelihood {-r.fun:.2f}, AIC {aic:.1f}, BIC {bic:.1f}\n A {A.round(2).tolist()}  c {c.round(2).tolist()}\n Q {Q.round(2).tolist()}\n R {R.round(2)} theta {th.round(3)}")
        e = (yearly - forecasts(r.x, v)).loc["2003-03":"2016-06"]
        for s in names:
            lb = acorr_ljungbox(e[s], lags=[6, 12, 24], model_df=2)["lb_pvalue"]
            print(f"   {s}: training RMSE {np.sqrt((yearly - forecasts(r.x, v)).loc[train, s].pow(2).mean()):.2f}, lag 12 {acf(e[s], nlags=12)[12]:.2f}, Ljung-Box", {i: float(f'{q:.2g}') for i, q in lb.items()})
        y2 = Y.copy(); y2.iloc[150:] += 50
        a, b = forecasts(r.x, v), forecasts(r.x, v, y2)
        assert np.allclose(a.iloc[:151], b.iloc[:151]) and not np.allclose(a.iloc[151], b.iloc[151]); print("   future check passed")
    w = min(out, key=lambda v: out[v][0]); print("\nGOES TO VALIDATION: version", w)
    np.savez(folder / "joint_hires_settings.npz", version=w, p=out[w][1])
