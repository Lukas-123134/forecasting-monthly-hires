# Downloads the S&P 500 (Yahoo Finance, ^GSPC) and makes the two monthly files used by the hires models.
# The index is not ours to redistribute, so these files are git-ignored. Run from the repository root:
#   python hires/prepare_sp500.py            downloads only the raw files that are missing
from pathlib import Path
import numpy as np
import pandas as pd

repo = Path(__file__).resolve().parents[1]; raw = repo / "data/raw/etf"; raw.mkdir(parents=True, exist_ok=True)
for name, start, end in (("GSPC", "1998-12-01", "2021-09-01"), ("GSPC_2021_2026", "2021-07-01", "2026-11-01")):
    if not (raw / f"{name}.csv").exists():
        import yfinance as yf
        d = yf.download("^GSPC", start=start, end=end, auto_adjust=False, progress=False)
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
        d.to_csv(raw / f"{name}.csv", index_label="Date")
close = pd.read_csv(raw / "GSPC.csv", parse_dates=["Date"], index_col="Date")["Close"].resample("MS").last()
table = pd.DataFrame({"sp500_month_end": close.round(2), "percent_change": (100 * np.log(close).diff()).round(2)})
table.index = table.index.strftime("%Y-%m"); table.index.name = "month"
table["1999-12":"2016-06"].to_csv(Path(__file__).parent / "extra_sp500.csv")
table["2016-07":"2021-08"].to_csv(Path(__file__).parent / "extra_sp500_validation.csv")
print("S&P 500 monthly files written")
