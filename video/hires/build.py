"""Numbers and timings for the hires video:  python video/hires/build.py   writes data.js and timings.js"""
import csv, glob, json
from pathlib import Path
here = Path(__file__).parent; repo = here.parents[1]
h = {}
for f in glob.glob(str(repo / "data/raw/jolts/*.json")):
    for s in json.load(open(f))["Results"]["series"]:
        if s["seriesID"] == "JTU000000000000000HIL":
            for o in s["data"]: h[f"{o['year']}-{o['period'][1:]}"] = float(o["value"])
read = lambda f: list(csv.DictReader(open(repo / "hires" / f)))
tr = [r for r in read("1_hires.csv") if r["percent_change"]]
season = [round(sum(v := [float(r["percent_change"]) for r in tr if int(r["month"][5:7]) == m]) / len(v), 1) for m in range(1, 13)]
name = {"B2: month average + lags 1, 2": "Month average + two lags", "B1: month average + lag 1": "Month average + one lag", "SARIMA (0,0,1)(0,1,1)12": "Plain SARIMA",
        "SARIMAX with S&P 500": "SARIMAX + S&P 500", "13: SARIMAX (1,0,1)(0,1,1)12 + S&P 500": "SARIMAX + S&P 500, extra term", "15: Kalman twin, no inputs + season": "Seasonal Kalman, no inputs",
        "Kalman twin, no inputs": "Kalman, no inputs", "16: Kalman, hires + quits + openings": "Kalman, hires + quits + openings", "14: Kalman with inputs + season": "Seasonal Kalman + four causes",
        "Kalman with inputs": "Kalman + four causes", "Zero": "No change", "SARIMAX with 49-industry stocks (replaced)": "SARIMAX + 49 industry stocks (replaced)",
        "SARIMA (1,0,0)(0,1,1)12": "SARIMA, second form", "SARIMA (1,0,0)(1,0,0)12": "SARIMA, third form"}
table = lambda f, c: [[i + 1, name.get(m, m), f"{v:.2f}"] for i, (v, m) in enumerate(sorted((float(r[c]), r["model"]) for r in read(f)))]
data = dict(hires=[[int(k[:4]) + (int(k[5:]) - 1) / 12, round(v / 1000, 3), int(k[5:])] for k, v in sorted(h.items())], season=season,
            valid=table("scores_hires_validation_16_models.csv", "RMSE all"), test=table("scores_hires_TEST.csv", "RMSE"))
(here / "data.js").write_text("window.DATA = " + json.dumps(data) + ";\n")
# Sections one after the other, with the silence at each end trimmed
LEAD, TAIL, END, t, out = .35, .45, 2.5, 0.0, []
for s in json.load(open(here.parent / "voice_times.json")):
    a, b = max(0, s["clauses"][0]["start"] - LEAD), min(s["length"], s["clauses"][-1]["end"] + TAIL)
    out.append(dict(start=round(t, 2), end=round(t + b - a, 2), cut=[round(a, 2), round(b, 2)], clauses=[[round(c["start"] - a + t, 2), round(c["end"] - a + t, 2), c["text"]] for c in s["clauses"]])); t += b - a
(here / "timings.js").write_text("window.TIMES = " + json.dumps(dict(total=round(t + END, 2), sections=out), indent=1) + ";\n")
print("length %.1f s" % (t + END), [(i + 1, s["start"]) for i, s in enumerate(out)]); print(season)
