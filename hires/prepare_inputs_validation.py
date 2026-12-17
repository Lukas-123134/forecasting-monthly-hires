# Same inputs, same delays, for the validation months. Raw values after August 2021 are cut off before anything is computed.
import json, sys
from pathlib import Path
import pandas as pd
import inputs_hires as k

repo = Path(sys.argv[1]); END = "2021-08"
fred = lambda c: pd.read_csv(repo / f"data/raw/fred/{c}.csv", parse_dates=[0], index_col=0).iloc[:, 0].asfreq("MS")["2000-01":END]
v = {}
for f in (repo / "data/raw/bls").glob("bls_national*"):
    for s in json.load(open(f))["Results"]["series"]:
        if s["seriesID"] == "CUUR0000SA0":
            for o in s["data"]:
                if o["period"] != "M13" and o["value"] not in ("-", ""):
                    v[pd.Timestamp(int(o["year"]), int(o["period"][1:]), 1)] = float(o["value"])
cpi = pd.Series(v).sort_index().asfreq("MS")[:END]
X = k.build(fred("FEDFUNDS"), fred("CEU0500000008"), cpi, fred("IMPCH"), fred("HPIPONM226N"))
old = pd.read_csv(k.folder / "inputs_hires_training.csv", parse_dates=["month"], index_col="month")
assert (X.loc[old.index, old.columns[1:]] - old.iloc[:, 1:]).abs().max().max() < 0.001, "training months differ"
new = X["2016-07":END]; new.index.name = "month"
assert len(new) == 62 and new.notna().all().all()
new.round(3).to_csv(k.folder / "inputs_hires_validation.csv"); print(len(new), new.index[0].date(), new.index[-1].date())
