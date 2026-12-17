# Makes every figure, table and extra number in the paper from saved results. It never runs the test again:
# test scores are computed from forecasts_hires_TEST.csv, written by the single test run.
#   python hires/paper_outputs.py
import contextlib, io, json, glob
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    import white_noise_models_hires as w
    import joint_hires as j
    import models_13_15_hires as n
k, s = n.k, n.s; folder = Path(__file__).parent; repo = folder.parent; paper = repo / "paper"
BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": GREY, "ytick.color": GREY, "axes.titlesize": 8.5, "axes.titlelocation": "left"})
SP, PLAIN, JOINT = "SARIMAX with S&P 500", "SARIMA (0,0,1)(0,1,1)12", "16: Kalman, hires + quits + openings"
K, KT, KS, KTS = "Kalman with inputs", "Kalman twin, no inputs", "14: Kalman with inputs + season", "15: Kalman twin, no inputs + season"
B2 = "B2: month average + lags 1, 2"; LAST = "Same month last year"

# ---- errors, month by month
T = pd.read_csv(folder / "forecasts_hires_TEST.csv", parse_dates=["month"], index_col="month")
test = T.drop(columns="actual").rsub(T["actual"], axis=0)
saved = pd.read_csv(folder / "scores_hires_TEST.csv", index_col="model")
assert (np.sqrt((test**2).mean()) - saved["RMSE"]).abs().max() < 0.002 and len(test) == 62
back = k.log_hires.shift(12) - k.log_hires.shift(1); actual = k.log_hires.diff()
F = {m: f for m, f in s.m.forecasts.items()}
F.update({K: k.forecasts[K].monthly, KT: k.forecasts[KT].monthly, KS: n.results[KS]["yearly"] + back, KTS: n.results[KTS]["yearly"] + back})
d13 = "13: SARIMAX (1,0,1)(0,1,1)12 + S&P 500"; f13 = n.results[d13]["fit"]
F[d13] = f13.apply(s.dy, exog=n.X, refit=False).predict() + s.m.y.shift(12)
z = np.load(folder / "joint_hires_settings.npz"); F[JOINT] = j.forecasts(z["p"], str(z["version"]))["hires"] + back
valid = pd.DataFrame(F).rsub(actual, axis=0).loc[k.valid]
old = pd.read_csv(folder / "scores_hires_validation_16_models.csv", index_col="model")
assert (np.sqrt((valid**2).mean()) - old["RMSE all"]).abs().max() < 0.02 and len(valid) == 62


def gap(E, a, b):
    """Change in mean squared error of model a against model b, percent of b, with a 95% block bootstrap (6 months)."""
    g = E[a]**2 - E[b]**2; N, L = len(g), 6; rng = np.random.default_rng(0)
    draws = [np.concatenate([np.take(g.to_numpy(), range(i, i + L), mode="wrap") for i in rng.integers(0, N, N // L + 1)])[:N].mean() for _ in range(10000)]
    base = (E[b]**2).mean()
    return dict(gap=g.mean(), lo=np.percentile(draws, 2.5), hi=np.percentile(draws, 97.5), pct=100*g.mean()/base,
                plo=100*np.percentile(draws, 2.5)/base, phi=100*np.percentile(draws, 97.5)/base, better=int((g < 0).sum()))


pairs = [("S&P 500 in SARIMAX", SP, PLAIN), ("Four causes in Kalman filter", K, KT), ("Four causes in seasonal Kalman", KS, KTS), ("Quits and openings in Kalman", JOINT, KTS)]
rows = [dict(pair=p, split=n_, **gap(E, a, b)) for p, a, b in pairs for n_, E in (("validation", valid), ("test", test))]
rows += [dict(pair="chosen vs same month last year", split="test", **gap(test, SP, LAST)), dict(pair="B2 vs chosen", split="test", **gap(test, B2, SP)),
         dict(pair="B2 vs plain SARIMA", split="test", **gap(test, B2, PLAIN)), dict(pair="B2 vs same month last year", split="test", **gap(test, B2, LAST))]
G = pd.DataFrame(rows); G.round(3).to_csv(folder / "paper_gaps.csv", index=False); print(G.round(2).to_string())

# ---- Figure 1: the data
bls = {}
for f in glob.glob(str(repo / "data/raw/jolts/*.json")):
    for x in json.load(open(f))["Results"]["series"]:
        if x["seriesID"] == "JTU000000000000000HIL":
            for o in x["data"]: bls[pd.Timestamp(int(o["year"]), int(o["period"][1:]), 1)] = float(o["value"])
hires = pd.Series(bls).sort_index(); change = 100 * np.log(hires).diff()
assert (change.loc[test.index] - T["actual"]).abs().max() < 0.01
fig, (a, b) = plt.subplots(2, 1, figsize=(5.5, 2.9), sharex=True, constrained_layout=True)
a.plot(hires.index, hires / 1000, color=BLUE, lw=1.1); a.set(title="Hires per month", ylabel="million people", ylim=(2, 9.6))
b.plot(change.index, change, color=BLUE, lw=1.1); b.axhline(0, color=GREY, lw=.6); b.set(title="Change from the month before (the target)", ylabel="100 x log change", xlabel="year")
for ax in (a, b):
    ax.axvspan(pd.Timestamp("2016-07-01"), pd.Timestamp("2021-08-31"), color="#efefef", lw=0); ax.axvline(pd.Timestamp("2021-08-31"), color=GREY, lw=.6)
for d, t in (("2008-10-01", "training"), ("2019-01-15", "validation"), ("2024-04-01", "test")): a.text(pd.Timestamp(d), 9.0, t, ha="center", color=GREY)
fig.savefig(paper / "figures/data.pdf"); plt.close(fig)

# ---- Figure 2: does each outside input help? (same model with and without it)
fig, ax = plt.subplots(figsize=(5.5, 2.1), constrained_layout=True)
for i, (p, *_ ) in enumerate(pairs[::-1]):
    for split, c, dy_, mk in (("validation", BLUE, .16, "o"), ("test", ORANGE, -.16, "s")):
        r = G[(G.pair == p) & (G.split == split)].iloc[0]
        ax.plot([r.plo, r.phi], [i + dy_] * 2, color=c, lw=2, solid_capstyle="round")
        ax.plot(r.pct, i + dy_, mk, color=c, ms=6, mec="white", mew=.8, label=split if i == 0 else None)
        ax.text(r.phi + 3, i + dy_, f"{r.pct:+.0f}%", va="center", fontsize=7)
ax.axvline(0, color=INK, lw=.8); ax.set_yticks(range(4), [p[0] for p in pairs[::-1]]); ax.tick_params(axis="y", length=0, labelcolor=INK)
ax.set_xlabel("change in mean squared error from adding the input (%)")
ax.legend(frameon=False, loc="upper right"); ax.set_xlim(-85, 225)
fig.savefig(paper / "figures/inputs.pdf"); plt.close(fig)

# ---- Figure 3: test months, chosen model
fig, ax = plt.subplots(figsize=(5.5, 1.9), constrained_layout=True)
ax.plot(T.index, T["actual"], color=INK, lw=1.2, label="what happened"); ax.plot(T.index, T[SP], color=BLUE, lw=1.2, label="chosen SARIMAX with S&P 500")
ax.plot(T.index, T[B2], color=ORANGE, lw=1.2, ls="--", label="month average + two lags"); ax.axhline(0, color=GREY, lw=.6)
ax.set(ylabel="100 x log change", xlabel="test month", ylim=(-32, 46)); ax.legend(frameon=False, ncol=3, loc="upper center", fontsize=7)
fig.savefig(paper / "figures/forecasts.pdf"); plt.close(fig)

# ---- Figure 4: what is left in the training misses
fig, axes = plt.subplots(1, 3, figsize=(5.5, 1.7), sharey=True, constrained_layout=True)
for ax, (t, e) in zip(axes, (("SARIMAX with S&P 500", w.misses[SP][0]), ("Kalman with inputs", w.misses[K][0]), ("... with season term", n.results[KS]["miss"][w.months]))):
    r = w.acf(e, nlags=24)[1:]; ax.axhspan(-w.band, w.band, color="#e4e4e4", lw=0)
    ax.vlines(range(1, 25), 0, r, color=[ORANGE if abs(v) > w.band else BLUE for v in r], lw=2); ax.axhline(0, color=GREY, lw=.6)
    ax.set(title=t, xlabel="lag (months)", xticks=[1, 6, 12, 18, 24], ylim=(-.42, .42))
axes[0].set_ylabel("autocorrelation"); fig.savefig(paper / "figures/residuals.pdf"); plt.close(fig)

# ---- Tables
label = {"Zero": "No change (zero)", LAST: "Same month last year", "Month average": "Month average", "B1: month average + lag 1": "Month average + 1 lag", B2: "Month average + 2 lags",
         "SARIMA (1,0,0)(1,0,0)12": "SARIMA $(1,0,0)(1,0,0)_{12}$", "SARIMA (1,0,0)(0,1,1)12": "SARIMA $(1,0,0)(0,1,1)_{12}$", PLAIN: "SARIMA $(0,0,1)(0,1,1)_{12}$ (``plain'')",
         SP: "\\textbf{SARIMAX $(0,0,1)(0,1,1)_{12}$ + S\\&P 500}", d13: "SARIMAX $(1,0,1)(0,1,1)_{12}$ + S\\&P 500",
         KT: "Kalman, no inputs", K: "Kalman + four causes", KTS: "Seasonal Kalman, no inputs", KS: "Seasonal Kalman + four causes", JOINT: "Seasonal Kalman, joint with quits, openings"}
groups = [list(label)[:5], list(label)[5:10], list(label)[10:]]
rv, rt = old["RMSE all"][list(label)].rank().astype(int), saved["RMSE"].rank().astype(int)
L = ["\\begin{tabular}{lrrrrrrr}", "\\toprule", " & \\multicolumn{3}{c}{Validation} & \\multicolumn{4}{c}{Test} \\\\", "\\cmidrule(lr){2-4}\\cmidrule(lr){5-8}",
     "Model & RMSE & pre-COVID & rank & RMSE & MAE & rank & not refitted \\\\", "\\midrule"]
for g in groups:
    for m in g: L.append(f"{label[m]} & {old.loc[m,'RMSE all']:.2f} & {old.loc[m,'RMSE before COVID']:.2f} & {rv[m]} & {saved.loc[m,'RMSE']:.2f} & {saved.loc[m,'MAE']:.2f} & {rt[m]} & {saved.loc[m,'RMSE, training-only settings']:.2f} \\\\")
    if g is not groups[-1]: L.append("\\addlinespace")
(paper / "tables/main.tex").write_text("\n".join(L + ["\\bottomrule", "\\end{tabular}"]) + "\n")
y = (test[[SP, PLAIN, B2, LAST]]**2).groupby(test.index.year).mean().pow(.5)
L = ["\\begin{tabular}{lrrrrr}", "\\toprule", "Year & Months & Chosen SARIMAX & Plain SARIMA & Month average + 2 lags & Same month last year \\\\", "\\midrule"]
L += [f"{i} & {(test.index.year == i).sum()} & " + " & ".join(f"{v:.2f}" for v in r) + " \\\\" for i, r in zip(y.index, y.to_numpy())]
(paper / "tables/by_year.tex").write_text("\n".join(L + ["\\bottomrule", "\\end{tabular}"]) + "\n"); print(y.round(2))

# ---- Other numbers quoted in the text
tr = s.m.train; avg = tr.groupby(tr.index.month).transform("mean")
print("share of training variance explained by the month: %.3f" % (1 - ((tr - avg)**2).sum() / ((tr - tr.mean())**2).sum()))
print("month averages", tr.groupby(tr.index.month).mean().round(1).to_dict())
no = valid.drop(pd.Timestamp("2020-05-01")); print("validation RMSE without May 2020", np.sqrt((no**2).mean()).round(2).to_dict())
print("May 2020 share of squared error, chosen: %.2f" % (valid.loc["2020-05-01", SP]**2 / (valid[SP]**2).sum()))
print("validation gap sum, May 2020 and total:", round(float((valid[SP]**2 - valid[PLAIN]**2)["2020-05-01"])), round(float((valid[SP]**2 - valid[PLAIN]**2).sum())))
hy = hires.groupby(hires.index.year).mean(); print("hires 2007, 2009", hy[2007], hy[2009], "ratio", hy[2009] / hy[2007], "May/April 2020", hires["2020-05-01"] / hires["2020-04-01"])
print("chosen, typical miss (median |error|)", test[SP].abs().median().round(2), "rank correlation validation/test", round(rv.corr(rt.reindex(rv.index), method="spearman"), 2))
# One hand-checkable forecast
t = pd.Timestamp("2022-03-01"); print("B2 example", T.loc[t, ["actual", "Month average", B2, SP, LAST]].to_dict())

# ---- Were the four causes outside their training range during the test? (raw files, same delays as the test script)
import inputs_hires as inp
idx = pd.date_range("2000-01-01", "2026-10-01", freq="MS")
fred = lambda c: pd.read_csv(repo / f"data/raw/fred/{c}.csv", parse_dates=[0], index_col=0).iloc[:, 0].reindex(idx)
cpi = {}
for f in glob.glob(str(repo / "data/raw/bls/bls_national*.json")):
    for x in json.load(open(f))["Results"]["series"]:
        if x["seriesID"] == "CUUR0000SA0":
            for o in x["data"]:
                if o["period"] != "M13" and o["value"] not in ("-", ""): cpi[pd.Timestamp(int(o["year"]), int(o["period"][1:]), 1)] = float(o["value"])
X = inp.build(fred("FEDFUNDS"), fred("CEU0500000008"), pd.Series(cpi).sort_index().reindex(idx).ffill(), fred("IMPCH"), fred("HPIPONM226N"))
fitm = X["2002-02":"2021-08"]; tm = X["2021-09":"2026-10"]; assert tm.notna().all().all()
print("range in the fitting months and in the test months:\n", pd.DataFrame({"fit min": fitm.min(), "fit max": fitm.max(), "test min": tm.min(), "test max": tm.max(),
      "months outside": ((tm < fitm.min()) | (tm > fitm.max())).sum()}).round(1).to_string())
print("average miss (actual - forecast) by year:\n", test[[KS, KTS]].groupby(test.index.year).mean().round(2).to_string())
print("RMSE by year:\n", (test[[KS, KTS]]**2).groupby(test.index.year).mean().pow(.5).round(2).to_string())
