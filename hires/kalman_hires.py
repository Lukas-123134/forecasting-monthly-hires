# Models 11 and 12 for hires: a Kalman filter with four inputs, and its twin without them.
#   trend:  x[t] = a*x[t-1] + b'u[t] + w[t],  variance of w = Q      (u = the four delayed inputs)
#   data:   y[t] = x[t] + v[t],               variance of v = R      (y = yearly change in hires, minus its average)
# Rules, fixed before any score was seen: settings from training months only, then frozen; each forecast uses
# hires up to the month before; main score = squared error over all 62 validation months.
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize
from statsmodels.stats.diagnostic import acorr_ljungbox

folder = Path(__file__).parent
read = lambda f: pd.read_csv(folder / f, parse_dates=["month"], index_col="month")
hires = pd.concat([read("1_hires.csv"), read("1_hires_validation.csv")])["hires_thousands"].asfreq("MS")
log_hires = 100 * np.log(hires)
names = ["interest_rate", "real_pay", "china_imports", "house_prices"]
inputs = pd.concat([read("inputs_hires_training.csv")[names], read("inputs_hires_validation.csv")]).asfreq("MS")
yearly = log_hires.diff(12)[inputs.index]
train, valid = inputs.index[inputs.index <= "2016-06-01"], inputs.index[inputs.index >= "2016-07-01"]

# Averages and spreads from training months only
y_mean, y_var = yearly[train].mean(), yearly[train].var()
Y = yearly - y_mean
U = (inputs - inputs.loc[train].mean()) / inputs.loc[train].std()


def kalman(y, u, a, b, Q, R):
    """One pass through the months. Returns forecasts, their variances and the gains K."""
    x, P = 0.0, y_var                                    # before the first month: average trend, wide uncertainty
    forecast, variance, gain = [], [], []
    for t in range(len(y)):
        x, P = a * x + b @ u[t], a * a * P + Q           # predict (last month's trend plus this month's inputs)
        forecast.append(x); variance.append(P + R)
        K = P / (P + R); gain.append(K)
        x, P = x + K * (y[t] - x), (1 - K) * P           # correct with the real number
    return np.array(forecast), np.array(variance), np.array(gain)


def unpack(p):
    return np.tanh(p[0]), p[3:], np.exp(p[1]), np.exp(p[2])     # keeps |a| < 1 and Q, R > 0


def minus_loglik(p, y, u):
    f, S, _ = kalman(y, u, *unpack(p))
    return 0.5 * np.sum(np.log(2 * np.pi * S) + (y - f) ** 2 / S)


def fit(u):
    """Maximum likelihood on training months, from several starting points."""
    y = Y[train].to_numpy(); n = u.shape[1]; best = None
    for a0 in (0.3, 0.8, 0.97):
        for share in (0.1, 0.5, 0.9):
            start = np.r_[np.arctanh(a0), np.log(y_var * share / 2), np.log(y_var * (1 - share) / 2), np.zeros(n)]
            r = minimize(minus_loglik, start, args=(y, u[: len(train)]), method="BFGS")
            r = minimize(minus_loglik, r.x, args=(y, u[: len(train)]), method="Nelder-Mead", options=dict(maxiter=20000, maxfev=20000, xatol=1e-7, fatol=1e-9))
            if best is None or r.fun < best.fun: best = r
    return best


def std_errors(p, u):
    """Standard errors of a and b from the curvature of the likelihood."""
    y, u = Y[train].to_numpy(), u[: len(train)]
    n, h = len(p), 1e-3; H = np.zeros((n, n)); I = np.eye(n) * h
    f = lambda q: minus_loglik(q, y, u)
    for i in range(n):
        for j in range(n):
            H[i, j] = (f(p + I[i] + I[j]) - f(p + I[i] - I[j]) - f(p - I[i] + I[j]) + f(p - I[i] - I[j])) / (4 * h * h)
    return np.sqrt(np.diag(np.linalg.pinv(H)))


u_full = U.to_numpy(); u_none = np.zeros((len(U), 0))
fits, forecasts = {}, {}
for name, u in {"Kalman with inputs": u_full, "Kalman twin, no inputs": u_none}.items():
    r = fit(u); fits[name] = (r, u)
    f, S, K = kalman(Y.to_numpy(), u, *unpack(r.x))
    forecasts[name] = pd.DataFrame({"yearly": f + y_mean, "gain": K}, index=U.index)
    # back to the target: the change from last month
    forecasts[name]["monthly"] = forecasts[name]["yearly"] + log_hires.shift(12) - log_hires.shift(1)

if __name__ == "__main__":
    print("TRAINING,", len(train), "months; average of y %.3f" % y_mean)
    for name, (r, u) in fits.items():
        a, b, Q, R = unpack(r.x); k = len(r.x); se = std_errors(r.x, u)
        print(f"\n{name}: a = {a:.3f}, Q = {Q:.2f}, R = {R:.2f}, last K = {forecasts[name].gain.iloc[-1]:.3f}")
        for n, bi, s in zip(names, b, se[3:]):
            print(f"   b {n}: {bi:+.2f} (standard error {s:.2f}, p = {2*stats.norm.sf(abs(bi/s)):.3f})")
        print(f"   log-likelihood {-r.fun:.2f}, AIC {2*r.fun+2*k:.1f}, BIC {2*r.fun+k*np.log(len(train)):.1f}")
        miss = (yearly - forecasts[name].yearly)[train]
        lb = acorr_ljungbox(miss, lags=[6, 12, 24])["lb_pvalue"]
        ac = [miss.autocorr(i) for i in (1, 12)]
        print("   training RMSE %.2f; misses: lag 1 %.2f, lag 12 %.2f; Ljung-Box p" % (np.sqrt((miss**2).mean()), *ac), {i: float(f"{p:.2g}") for i, p in lb.items()})
    lr = 2 * (fits["Kalman twin, no inputs"][0].fun - fits["Kalman with inputs"][0].fun)
    print(f"\nlikelihood ratio test, all four inputs together: {lr:.2f}, p = {stats.chi2.sf(lr, 4):.3f}")
