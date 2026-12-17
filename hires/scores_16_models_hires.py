# Validation score of model 16 (hires, quits and openings together) beside the earlier fifteen. Run once.
import contextlib, io
import numpy as np
import pandas as pd
import joint_hires as j
with contextlib.redirect_stdout(io.StringIO()):
    import models_13_15_hires as n
k, s = n.k, n.s
saved = np.load(j.folder / "joint_hires_settings.npz"); version, p = str(saved["version"]), saved["p"]

# Code check: no links between the series + model 15's settings = model 15's hires forecasts
twin = n.results["15: Kalman twin, no inputs + season"]
a, _, Q, R, th = n.unpack(twin["fit"].x)
q = p.copy(); q[0], q[3] = np.log(R), np.arctanh(np.clip(th, -1 + 1e-12, 1)); q[6:15] = np.diag([a, .9, .9]).ravel(); q[15:21] = [np.log(Q**.5), 0, 0, 0, 0, 0]
full = j.cov; j.cov = np.diag(np.diag(full))             # the starting guess must be unlinked too, for this check only
assert np.allclose(j.forecasts(q, "B")["hires"], twin["yearly"], atol=1e-4); j.cov = full; print("code check passed: links off = model 15")

actual = k.log_hires.diff(); v = k.valid; calm = v[v <= "2020-02-01"]; back = k.log_hires.shift(12) - k.log_hires.shift(1)
name = "16: Kalman, hires + quits + openings"
E = pd.DataFrame({name: (actual - j.forecasts(p, version)["hires"] - back)[v], "15 (hires only)": (actual - twin["yearly"] - back)[v],
                  "leader": (s.m.y - s.m.forecasts["SARIMAX with S&P 500"])[v]})
assert len(E.dropna()) == 62
e = E[name]
row = {"model": name, "MSE all": (e**2).mean(), "RMSE all": (e**2).mean()**.5, "MAE all": e.abs().mean(), "RMSE before COVID": (e[calm]**2).mean()**.5, "MAE before COVID": e[calm].abs().mean()}
table = pd.concat([pd.read_csv(j.folder / "scores_hires_validation_15_models.csv"), pd.DataFrame([row])]).sort_values("MSE all")
table.round(2).to_csv(j.folder / "scores_hires_validation_16_models.csv", index=False); print(table.round(2).to_string(index=False))
rng = np.random.default_rng(0)
for b in ("15 (hires only)", "leader"):
    g = e**2 - E[b]**2; N, L = 62, 6
    d = [np.concatenate([np.take(g.to_numpy(), range(i, i + L), mode="wrap") for i in rng.integers(0, N, N // L + 1)])[:N].mean() for _ in range(10000)]
    print(f"minus {b}: {g.mean():.2f}, 95% {np.percentile(d, 2.5):.2f} to {np.percentile(d, 97.5):.2f}; better in {(g < 0).sum()} of 62; before COVID {g[calm].mean():.2f}, {(g[calm] < 0).sum()} of 44; biggest", {str(i.date())[:7]: round(x) for i, x in g.reindex(g.abs().sort_values(ascending=False).index).head(5).items()})
print("without May 2020", E.drop(pd.Timestamp("2020-05-01")).pow(2).mean().pow(.5).round(2).to_dict())
print(E["2020-03":"2020-09"].round(1))
