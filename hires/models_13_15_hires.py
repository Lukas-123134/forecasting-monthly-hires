# Models 13 to 15 for hires. Each is an earlier model plus ONE number.
#   13: SARIMAX (1,0,1)(0,1,1)12 with S&P 500      (adds phi, a slow trend)
#   14, 15: Kalman with inputs / twin, where  y[t] = x[t] + v[t] + theta*v[t-12]      (adds theta, the season)
# Rule agreed before fitting: go to validation only if, on training months, AIC falls and
#   13: the typical link between misses (lags 1-24) gets smaller;  14, 15: the lag-12 link is inside the white-noise band.
import contextlib, io
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf
from statsmodels.tsa.statespace.sarimax import SARIMAX
with contextlib.redirect_stdout(io.StringIO()):
    import kalman_hires as k
    import sarimax_sp500_hires as s

months = k.train[k.train >= "2003-03-01"]              # same months for every miss test
band = 1.96 / np.sqrt(len(months))


def kalman_season(y, u, a, b, Q, R, theta):
    """State = [trend, noise now, noise 1 month ago, ..., noise 12 months ago]."""
    n = 14
    T = np.zeros((n, n)); T[0, 0] = a
    T[2:, 1:-1] = np.eye(12)                            # each noise value gets one month older
    W = np.zeros((n, n)); W[0, 0] = Q; W[1, 1] = R       # new trend shock, new survey noise
    z = np.zeros(n); z[0] = z[1] = 1; z[13] = theta      # y = trend + noise now + theta * noise 12 months ago
    x = np.zeros(n); P = np.diag(np.r_[k.y_var, np.full(13, R)])
    f, S = np.empty(len(y)), np.empty(len(y))
    for t in range(len(y)):
        x = T @ x; x[0] += b @ u[t]; P = T @ P @ T.T + W
        f[t] = z @ x; Pz = P @ z; S[t] = z @ Pz
        K = Pz / S[t]; x = x + K * (y[t] - f[t]); P = P - np.outer(K, Pz)
    return f, S


def unpack(p):
    return np.tanh(p[0]), p[4:], np.exp(p[1]), np.exp(p[2]), np.tanh(p[3])


def loss(p, u):
    y = k.Y[k.train].to_numpy(); f, S = kalman_season(y, u[: len(y)], *unpack(p))
    return 0.5 * np.sum(np.log(2 * np.pi * S) + (y - f) ** 2 / S)


def fit(old, u):
    best = None
    for theta0 in (0.0, -0.4, -0.8):
        for shift in (0.0, 1.0, -1.0):
            p0 = np.r_[old[0], old[1] + shift, old[2] - shift, np.arctanh(theta0), old[3:]]
            r = minimize(loss, p0, args=(u,), method="BFGS")
            r = minimize(loss, r.x, args=(u,), method="Nelder-Mead", options=dict(maxiter=4000, maxfev=4000, xatol=1e-5, fatol=1e-7))
            if best is None or r.fun < best.fun: best = r
    return best


def describe(e):
    r = acf(e[months], nlags=24)[1:]
    lb = acorr_ljungbox(e[months], lags=[6, 12, 24, 36], model_df=2)["lb_pvalue"]
    return np.sqrt((r**2).mean()), r[11], {i: float(f"{p:.2g}") for i, p in lb.items()}


results = {}
X = s.x.diff(12).reindex(s.dy.index)
old = s.forms[s.best][0]
new = SARIMAX(s.dy[: s.last_train], exog=X[: s.last_train], order=(1, 0, 1), seasonal_order=(0, 0, 1, 12)).fit(disp=False, maxiter=500)
results["13: SARIMAX (1,0,1)(0,1,1)12 + S&P 500"] = dict(old_aic=old.aic, aic=new.aic, old_miss=old.resid, miss=new.resid, fit=new, ok=lambda o, n: n[0] < o[0])
for num, name in ((14, "Kalman with inputs"), (15, "Kalman twin, no inputs")):
    o, u = k.fits[name]; r = fit(o.x, u)
    f, _ = kalman_season(k.Y.to_numpy(), u, *unpack(r.x)); f = pd.Series(f + k.y_mean, index=k.Y.index)
    results[f"{num}: {name} + season"] = dict(old_aic=2*o.fun + 2*len(o.x), aic=2*r.fun + 2*len(r.x), old_miss=(k.yearly - k.forecasts[name].yearly)[k.train],
        miss=(k.yearly - f)[k.train], fit=r, yearly=f, u=u, ok=lambda o, n: abs(n[1]) < band)

passed = []
for n, d in results.items():
    o, w = describe(d["old_miss"]), describe(d["miss"])
    d["pass"] = bool(d["aic"] < d["old_aic"] and d["ok"](o, w))
    if d["pass"]: passed.append(n)
    d["text"] = f"\n{n}\n  AIC {d['old_aic']:.1f} -> {d['aic']:.1f}\n  typical link {o[0]:.3f} -> {w[0]:.3f}; lag 12 {o[1]:.2f} -> {w[1]:.2f}\n  Ljung-Box p {o[2]} -> {w[2]}\n  PASS: {d['pass']}"

if __name__ == "__main__":
    print("TRAINING ONLY; band +/-%.3f" % band)
    for n, d in results.items():
        print(d["text"])
        if n.startswith("13"): print("  settings", d["fit"].params.round(3).to_dict(), "p", d["fit"].pvalues.round(3).to_dict(), "converged", d["fit"].mle_retvals["converged"])
        else:
            a, b, Q, R, th = unpack(d["fit"].x); print(f"  a {a:.3f}, Q {Q:.2f}, R {R:.2f}, theta {th:.3f}, b", dict(zip(k.names, b.round(2))), "BIC %.1f" % (2*d["fit"].fun + len(d["fit"].x)*np.log(173)))
    r14, r15 = results["14: Kalman with inputs + season"]["fit"], results["15: Kalman twin, no inputs + season"]["fit"]
    from scipy.stats import chi2
    lr = 2 * (r15.fun - r14.fun); print(f"\ninputs together, with the season handled: LR {lr:.2f}, p = {chi2.sf(lr, 4):.3f}")
    # Checks: theta = 0 gives the old filter; statsmodels gives the same likelihood; the future cannot change a forecast
    import statsmodels.api as sm
    for name, d in list(results.items())[1:]:
        u = d["u"]; o = k.fits[name.split(": ")[1].replace(" + season", "")][0]
        assert abs(loss(np.r_[o.x[:3], 0, o.x[3:]], u) - o.fun) < 1e-6
        a, b, Q, R, th = unpack(d["fit"].x); y = k.Y[k.train].to_numpy(); n = len(y)
        m = sm.tsa.statespace.MLEModel(y, k_states=14, k_posdef=2)
        T = np.zeros((14, 14)); T[0, 0] = a; T[2:, 1:-1] = np.eye(12); z = np.zeros((1, 14)); z[0, [0, 1]] = 1; z[0, 13] = th
        sel = np.zeros((14, 2)); sel[0, 0] = sel[1, 1] = 1
        m["transition"], m["design"], m["selection"], m["state_cov"] = T, z, sel, np.diag([Q, R])
        c = u[:n] @ b; ic = np.zeros((14, n)); ic[0, :-1] = c[1:]; m.ssm["state_intercept"] = ic
        x0 = np.zeros(14); x0[0] = c[0]; P0 = T @ np.diag(np.r_[k.y_var, np.full(13, R)]) @ T.T + sel @ np.diag([Q, R]) @ sel.T
        m.ssm.initialize_known(x0, P0); assert abs(m.ssm.filter().llf_obs.sum() + d["fit"].fun) < 1e-5
        full = k.Y.to_numpy(); y2 = full.copy(); y2[150:] += 50
        g0, g1 = kalman_season(full, u, a, b, Q, R, th)[0], kalman_season(y2, u, a, b, Q, R, th)[0]
        assert np.allclose(g0[:151], g1[:151]) and not np.isclose(g0[151], g1[151])
    print("code checks passed")
