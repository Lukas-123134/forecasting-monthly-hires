# Forecasting Monthly Hires

Code for the ESE 4380/5380 final project (Fall 2026) by Lukas Sjoborg. It forecasts the monthly change in
U.S. hires one month ahead with seasonal averages, SARIMA(X) and Kalman filters, with and without outside inputs.

Video: https://youtu.be/pTfVLJqyM04

## Run it

Tested with Python 3.14 on macOS. From this folder:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python hires/prepare_sp500.py
python hires/test_hires.py . rehearse
python hires/paper_outputs.py
```

| Command | What it does |
|---|---|
| `prepare_sp500.py` | downloads the S&P 500 from Yahoo Finance (not redistributed here) and makes its monthly files. Run it first |
| `test_hires.py . rehearse` | refits the 15 tested models on training data and checks that they give the saved validation scores |
| `paper_outputs.py` | makes the paper's figures and tables in `paper/`; `results/hires_paper_numbers.txt` keeps what it printed |

## The final test

The test months (September 2021 to October 2026) were scored once, on 16 December 2026. `hires/forecasts_hires_TEST.csv` and
`hires/scores_hires_TEST.csv` hold that run and `hires/test_hires_output.txt` is what it printed. The test is not meant to be run
again, and the script refuses while the scores file exists. A first attempt stopped on a missing input row before any score was
computed; `hires/test_hires_before_fix.txt` is the script as it was then.

## Files

| Path | Contents |
|---|---|
| `hires/models_hires.py`, `sarimax_sp500_hires.py` | averages, SARIMA and SARIMAX |
| `hires/kalman_hires.py`, `models_13_15_hires.py`, `joint_hires.py` | Kalman filters |
| `hires/inputs_hires.py`, `delays_hires.csv` | outside inputs and their publication delays |
| `hires/check_kalman.py`, `white_noise_*.py`, `how_far_white_noise_hires.py`, `stationarity_hires.py` | checks on the training period |
| `hires/*.csv` | prepared data, forecasts and scores |
| `data/raw/` | original public downloads, never edited |
| `paper/figures/`, `paper/tables/` | the paper's figures and tables, made by `paper_outputs.py` |
| `video/` | code that draws the video (macOS, Node and Google Chrome). The voice recordings are not included |
| `AI_LOG.md` | record of the work done with Claude Code on this topic |

## Data

| Files | Source |
|---|---|
| `data/raw/jolts/` | U.S. Bureau of Labor Statistics, Job Openings and Labor Turnover Survey, through its public API |
| `data/raw/bls/` | U.S. Bureau of Labor Statistics, consumer prices, quits and other national series, through its public API |
| `data/raw/fred/FEDFUNDS.csv` | Federal funds rate (Federal Reserve), from FRED |
| `data/raw/fred/CEU0500000008.csv` | Average hourly pay (Bureau of Labor Statistics), from FRED |
| `data/raw/fred/IMPCH.csv` | Goods imports from China (Census Bureau), from FRED |
| `data/raw/fred/HPIPONM226N.csv` | House price index (Federal Housing Finance Agency), from FRED |
| downloaded by `prepare_sp500.py` | S&P 500 index, from Yahoo Finance; not redistributed |

All figures are as revised at download in December 2026, not as first published.

The project first studied another question, supply-chain links and industry returns. That code is not here because some of its data may not be redistributed.
