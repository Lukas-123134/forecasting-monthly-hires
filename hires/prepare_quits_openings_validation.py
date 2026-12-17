# Quits and job openings for the validation months (to August 2021), from the project's raw BLS files.
import glob, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
v = {}
for f in glob.glob(sys.argv[1] + "/data/raw/jolts/*.json") + glob.glob(sys.argv[1] + "/data/raw/bls/bls_national*.json"):
    for s in json.load(open(f))["Results"]["series"]:
        if s["seriesID"].startswith("JTU"):
            for o in s["data"]:
                if o["period"] != "M13" and o["value"] not in ("-", ""):
                    v.setdefault(s["seriesID"], {})[f"{o['year']}-{o['period'][1:]}"] = float(o["value"])
folder = Path(__file__).parent
for name in ("2_quits", "3_job_openings"):
    old = pd.read_csv(folder / f"{name}.csv", index_col="month").iloc[:, 0]
    # the series whose training months equal the ones already in use
    match = [i for i, d in v.items() if all(d.get(m) == x for m, x in old.items())]
    assert len(match) == 1, match
    s = pd.Series(v[match[0]]).sort_index().loc[:"2021-08"]; new = s.loc["2016-07":]; new.index.name = "month"
    assert len(new) == 62
    pd.DataFrame({old.name: new.astype(int), "percent_change": (100 * np.log(s).diff()).loc["2016-07":].round(2)}).to_csv(folder / f"{name}_validation.csv", index_label="month")
    print(name, match[0], new.index[0], new.index[-1])
