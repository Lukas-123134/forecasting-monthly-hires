# AI-use log: forecasting monthly hires

Record of the work done with Claude Code on this topic. It is the hires part of the full project log, copied
unchanged; earlier entries cover a different question. Some entries name files that are not in this folder.

## 2026-12-15: practice data for learning the workflow

- Lukas chose a 60 / 20 / 20 split in time order for the practice series (national hires, quits,
  job openings), following the worked examples in chapters 5 and 6: training 2001-01 to 2016-06,
  validation 2016-07 to 2021-08, test 2021-09 to 2026-10. Fixed before any practice model was
  fitted. The studies in this repository keep their own splits.

## 2026-12-16: hires practice, validation and outside variables

- Scripts and scores are in the Desktop practice folder, not in this repository. Eight models were
  compared on validation (2016-07 to 2021-08); lowest squared error: SARIMA (0,0,1)(0,1,1)12.
  Its training residuals are not white noise (Ljung-Box p = 0.03 at 12 lags). The test is not run.
- Looked at the hires trend against stock returns and the federal funds rate, training months only.
  Downloaded `data/raw/fred/FEDFUNDS.csv` from FRED with Lukas's approval.
- Ninth hires model: SARIMA (0,0,1)(0,1,1)12 plus the past 12-month stock return, form chosen by AIC
  on training. Validation RMSE 9.38 against 9.64; the gain rests on May 2020 and its interval covers zero.
- Downloaded `data/raw/fred/ICNSA.csv` (weekly initial unemployment claims) from FRED at Lukas's request; not used in a model yet.
- Downloaded TEMPHELPN and GDPC1 from FRED at Lukas's request; training-only copies of all related series are in the Desktop practice folder.
- Saved Abraham and Kearney (2020, JEL 58(3)) in the Desktop readings folder; listed possible data sources for its factors. No data downloaded for them.
- Saved Haltiwanger, Jarmin and Miranda (August 2011 version) and Murray and Vidangos (FEDS Notes, 2026) in the Desktop readings folder.
- Downloaded eight FRED series and two BJS tables for the causes named in the papers (training-only copies in the Desktop folder). Series starting after January 2001 left out, as Lukas decided. Social Security data not obtained.
- Added the S&P 500 index (Yahoo Finance, ^GSPC, to June 2016); raw file is git-ignored.
- Lukas chose the S&P 500 as the only stock measure for hires; decision fixed before its score was seen.
  Tenth model: SARIMAX (0,0,1)(0,1,1)12 + S&P 500, validation RMSE 9.31 (plain SARIMA 9.64; interval for
  the squared-error gap covers zero; worse than plain SARIMA without May 2020, 7.01 against 6.87). Test not run.
- Checked publication dates (FHFA and Census schedules, FRED update stamps, BLS calendar through web search) and set
  input delays for the hires Kalman filter: interest rate and real pay 1 month before the forecast month, China imports
  and house prices 2 months. Built a training-only input table with a check that no later month is used. No model fitted.
- Built hires models 11 and 12 (Desktop practice folder): Kalman filter on the yearly change with four delayed inputs, and a
  twin without inputs. Fitted on 2002-02 to 2016-06 only; likelihood matches statsmodels; future check passed.
  Training: inputs jointly p = 0.068, none significant alone; misses are not white noise (lag 12 about -0.3).
  Validation RMSE 12.55 with inputs, 12.91 twin, 9.31 for the leader; gap interval covers zero and rests on
  April and May 2020 and 2021; before COVID the inputs do not help (3.25 against 3.22). Leader unchanged. Test not run.
- White noise test of the training misses (2003-03 to 2016-06) for four hires models: none passes at all lags. Averages and
  spreads are fine, links between months remain. SARIMAX with S&P 500 is closest (Ljung-Box p 0.03/0.075/0.0015/0.012 at
  6/12/24/36 lags; lags 6, 15 and 16 outside the band); the Kalman filters keep a lag-12 link of about -0.3.
- Size of the leftover pattern in the training misses, against 5000 shuffles (lags 1-24): typical link 0.105 for SARIMAX with
  S&P 500 (pure noise 0.075, 95% limit 0.095); past 15 misses explain about 8% of variance (adjusted), 22% for the Kalman filter.
- Hires models 13 to 15, rule agreed with Lukas before fitting (pass on training, one validation score, then stop).
  13 SARIMAX (1,0,1)(0,1,1)12 + S&P 500: passed narrowly (AIC 929.4 to 929.2), phi -0.18, opposite sign to the reason given;
  validation RMSE 9.66, worse than the leader. 14 and 15 Kalman filters with theta*v[t-12]: theta reached -1.00, AIC down
  about 36, lag-12 link gone, other links remain; RMSE 12.55 to 9.63 (inputs) and 12.91 to 9.84 (twin). Inputs against twin:
  training p = 0.074, validation interval covers zero, worse before COVID. Leader unchanged at 9.31. Test not run.
- Hires model 16 at Lukas's request: one Kalman filter for hires, quits and openings. Two versions fitted on training: one
  shared trend (AIC 3101.6) and three linked trends (AIC 2966.7); only the second was scored on validation.
  With the links off it reproduces model 15. Validation RMSE 10.84 (11th of 16) against 9.84 for hires alone and 9.31 for the leader;
  before COVID 2.64 against 2.69 and 2.46. The loss comes from May and June 2020; intervals cover zero. Leader unchanged.
  Validation quits and openings now used for this model; hires test not run.
- Hires models FROZEN at Lukas's request to test (16 December 2026), before any test month was looked at. Chosen model:
  SARIMAX (0,0,1)(0,1,1)12 with the S&P 500. Test: September 2021 to October 2026, run once. Main result: all models refitted on
  training plus validation (chapter 6, p. 20); secondary: training-only settings. Main comparisons: plain SARIMA and same month
  last year. October 2025 consumer prices were never published; September is carried forward. The script reproduces the
  validation table in rehearsal. Script: test_hires.py, sha256 2bf8512609918b769d1d8de0ff0f753ca041ab5a149e803cc3e15593445c3fc3
- First test attempt stopped on a missing input row before any score was computed (house prices end September 2026, so the
  two-month delay had no row for October 2026 although the August value exists). Only the calendar was extended; models and
  rules unchanged; rehearsal passed again. New sha256 f08e693a42d637c4757467866d9e07bd7c0625cc5d8cc8ca1d4d7772cbd3ad56
- HIRES TEST RUN ONCE (September 2021 to October 2026, 62 months). Main result, refitted to August 2021, RMSE: chosen SARIMAX with
  S&P 500 4.36 (6th of 15); plain SARIMA 4.20; same month last year 4.95; best B2 (month average + two lags) 3.49.
  Chosen minus plain SARIMA in squared error 1.36, interval -2.47 to 6.15; minus same month last year -5.57, interval -15.66 to 3.51.
  Secondary, training-only settings: chosen 4.18, plain SARIMA 4.26, B2 3.64. The S&P 500 gain was not confirmed.
  Filters with the four causes did worse than their twins (5.71 against 4.51; 7.07 against 4.88). Nothing changed after the scores.

## 17 December 2026: script for the project video
- Claude wrote `video/speaking_script.md` for Lukas to read in their own voice (the assignment requires it). Numbers come from
  `video.build_data` and the paper. It adds a limitations section, which the AI-voice draft lacked. Not yet reviewed by Lukas.
- Same day: Lukas changed the final project topic to forecasting monthly hires. Claude replaced `video/speaking_script.md` with a script
  for that topic; scores recomputed from `forecasts_hires_TEST.csv` and match. `paper/paper.tex` still covers the supply-chain topic.
- Script sections 1 and 2 extended at Lukas's request: jobs news (unemployment rate from a web search of the BLS 4 December 2026 release;
  payroll change from the project's own BLS file), four papers behind the four inputs, and a breakdown of the hires data. Claude has read
  only parts of the papers (Mian and Sufi: summary only; Ramey and Foroni: 2015 drafts). Lukas should check them before citing.
- Paper rewritten for the hires topic at Lukas's request; the supply-chain paper moved to `paper_supply_chain/`. Hires scripts and public data
  copied from the Desktop practice folder to `hires/` (test script unchanged, same sha256). New: `hires/prepare_sp500.py`, `hires/paper_outputs.py`.
  The test was not run again: paper scores are recomputed from the saved test forecasts. New exploratory intervals on saved forecasts, labelled so in
  the paper: the four causes raise the test MSE by 110% (filter) and 60% (seasonal filter), both intervals exclude zero; B2 against chosen -36%.
  Earlier correction now recorded: Claude first assumed import data come out with hires; they come a week later, so the delay is 2 months.
  Cited papers: Claude read abstracts or parts only. Lukas must check the citations and add their own checks to the AI-use paragraph.
- Show notes in `video/speaking_script.md` rewritten from Lukas's directions; spoken words unchanged. Headlines come from web search results and were not opened.

## 17 Dec 2026: storyboard for the hires video
- Claude wrote `video/align_voice.py` (matches script clauses to pauses in Lukas's recordings), `video/hires/` (data, timings, drawing code, storyboard) and made a 27-image storyboard.
- Not done: speech recognition. The words actually spoken were not checked; clause times are estimates from pauses and letter counts. Section 4 is much faster than the others, so words may be missing.
- The October/November facts come from the sources noted in the script. The BLS headline card was not opened on the BLS site.
- To be checked by Lukas: the storyboard, and section 4 of the recording.

## 17 Dec 2026: hires video built
- Lukas asked for the full animation. Claude smoothed the transitions, joined Lukas's recordings (`video/hires/make_audio.py`: trimmed ends, evened loudness) and exported a 4:42 video (1920x1080, 30 frames per second).
- Checked by Claude: length, frames taken from the finished file, and that its sound matches the joined recordings. Claude cannot listen to it.
- Not checked: the exact spoken words, and how well each visual matches them. Lukas needs to watch it in full.

## 17 Dec 2026: video link and code folder
- Video link supplied by Lukas added to page 1 of the paper; the AI-use paragraph now says the animation was coded with Claude.
- Claude made a folder with only the hires code and public data, and tested a copy with a fresh Python environment: the README commands ran, the rehearsal
  passed and the paper's numbers came out the same. The one-time test was not run again. Lukas has not yet looked through the folder.
