# Video script: read this aloud

Read only the plain paragraphs. The boxes marked **SHOW** say what is on screen; words in "quotes" are the moment to change it.
Change any wording to how you would say it. Limit: 5 minutes.

## 1. The question
> **SHOW: job news, then the title**
> - Start: two or three real headlines slide in one after another, each with its source and date visible:
>   - "U.S. jobs report shows payrolls down 6,000 as unemployment dips to 4%" (FinChannel, December 2026): https://finchannel.com/u-s-jobs-report-shows-payrolls-down-6000-as-unemployment-dips-to-4/144199/americas/2026/12/
>   - "Labor market shows signs of life" (KPMG, on the October 2026 hiring data): https://kpmg.com/us/en/articles/2026/october-2026-jolts-national.html
>   - The official November 2026 jobs report (Bureau of Labor Statistics): https://www.bls.gov/news.release/empsit.nr0.htm
> - "4 percent" and "6,000": the two numbers appear large over the headlines.
> - "more than 5 million": two wide arrows, 5.4 million hired going in and nearly as many leaving going out, with the small -6,000 between them. Label the months: hires are October, -6,000 is November.
> - "Can we forecast": everything clears and the title "Forecasting Monthly Hires" appears with your name.

Hi, I'm Lukas. Jobs have been in the news a lot this year. In November, unemployment was down to 4 percent, yet the number of jobs fell by about 6,000. But that small number hides a lot of movement. In October, employers hired more than 5 million people, while almost as many left their jobs. So I looked at hiring itself. Can we forecast next month's change in hires?

> **SHOW: the four papers, then a table underneath**
> - "I used four papers": the first pages of the four papers appear side by side along the top.
> - Build the table below them, one row at a time, as you explain each cause. Highlight the matching paper each time.
>
> | Cause | Why it moves employment | Paper |
> |---|---|---|
> | Interest rates | Borrowing costs more, so firms hire less | Ramey (2016) |
> | Wages | Hiring gets more costly | Foroni and others (2018) |
> | Imports from China | Replaced factory jobs | Abraham and Kearney (2020) |
> | House prices | Families spend less, local businesses cut jobs | Mian and Sufi (2014) |
>
> - "S&P 500": a fifth row appears in another colour, marked "my own addition", with no paper beside it.
> - Transition: the table shrinks into a single line, and that line becomes the hires chart in section 2.

First, we need to know what moves employment. I used four papers, and each one points to a different force. Higher interest rates make borrowing expensive, so firms hire less. When workers can push for higher wages, hiring gets more costly. Imports from China replaced factory jobs. And when house prices fall, families spend less, and local businesses cut jobs. I turned each one into a monthly input, using pay after inflation for wages. I also tried the S&P 500, because stock prices react quickly to news.

## 2. The data
> **SHOW: the hires chart, 2001 to 2026**
> - Use the top panel of Figure 1 in the paper (`paper/figures/data.pdf`). Not `plot_hires.png`: it stops in 2016, so May 2020 is missing.
> - "JOLTS": the line draws itself from left to right, with the survey's name and "Bureau of Labor Statistics" above it.
> - "between 2007 and 2009": zoom in slightly and draw a circle around the fall. Label: 5.3 million a month in 2007, 3.9 million in 2009.
> - "May 2020": slide across and circle the spike. Label: 4.2 million in April, 8.7 million in May.
> - "The second is the season": zoom back out to the full chart.
> - "jump in January", "fall in November and December": mark each January in one colour and each November and December in another, so the repeating pattern stands out.
> - "92 percent": the number appears large beside the chart.

My main data set is called JOLTS, a monthly survey of employers by the Bureau of Labor Statistics. It counts everyone added to a payroll that month, including part-time, seasonal and rehired workers. I use January 2001 to October 2026.

Two things stand out. The first is the economy. Hires fell by about a quarter between 2007 and 2009. And in May 2020, as businesses reopened, they doubled in a single month.

The second is the season. Hires usually jump in January and fall in November and December. In the years I used to fit the models, the month alone explains about 92 percent of the variation in the monthly changes. So the real challenge is to beat the calendar.

## 3. A fair test
> **SHOW: one timeline, built up piece by piece**
> - Start with an empty line from 2001 to 2026, with the hires chart faint behind it. Labels sit above the line.
> - "first 60 percent": the **Training** block fills in, January 2001 to June 2016, "fit the models".
> - "next 20 percent": the **Validation** block fills in, July 2016 to August 2021, "choose between them".
> - "last 20 percent": the **Test** block fills in, September 2021 to October 2026, "final test".
> - "ran that test once": a lock opens on the test block, with the label "once".
> - "delayed each input": small arrows show each input arriving late: 1 month for interest rates, pay and the S&P 500; 2 months for imports and house prices.

I split the data by time. The first 60 percent is for fitting the models, the next 20 percent is for choosing between them, and the last 20 percent is the final test. I ran that test once, with the rules written down first. I also delayed each input to match when it's published, so the models never see the future.

## 4. The models
> **SHOW: four cards, one for each kind of model**
> - Bring up one card at a time as you name it, with its equation. Dim the others, and finish with all four side by side.
>
> | Card | Equation | Small picture |
> |---|---|---|
> | 1. Simple averages | forecast = average for that month + φ₁ × last month's miss + φ₂ × the miss before | twelve bars, one per month |
> | 2. SARIMA | (1 − B¹²) yₜ = (1 + θB)(1 + ΘB¹²) εₜ | an arrow back 1 month and one back 12 months |
> | 3. SARIMAX + S&P 500 | the same, plus β (1 − B¹²) sₜ₋₁ | the SARIMA card with a stock line plugged in |
> | 4. Kalman filter | trend: xₜ = a xₜ₋₁ + b·uₜ + wₜ, data: gₜ = xₜ + vₜ | a smooth hidden line under noisy dots |
>
> - In card 1, "miss" means how far hires were from that month's average.
> - "SARIMAX adds": only the new part, β (1 − B¹²) sₜ₋₁, lights up in colour.
> - "four inputs": the four causes from section 1 flow into uₜ.
> - "a twin without the inputs": the Kalman card splits in two, and b·uₜ is crossed out in the copy.

I compared four kinds of model. The simplest uses the average change for each month of the year. Next is SARIMA, which learns from its own recent errors and from the same month last year.

SARIMAX adds the S&P 500's change over the past year.

Last are the Kalman filters. They treat the true trend in hiring as something hidden, and update their estimate every month. I gave them the four inputs from the papers. Each filter has a twin without the inputs, so I can see what the inputs add.

## 5. Choosing a model
> **SHOW: the validation table, with circles**
>
> | Rank of 16 | Model | Validation error |
> |---|---|---|
> | 1 | SARIMAX + S&P 500 | 9.31 |
> | 2 | SARIMAX + 49-industry stocks (replaced) | 9.38 |
> | 3 | Seasonal Kalman + four causes | 9.63 |
> | 4 | Plain SARIMA | 9.64 |
> | 15 | Same month last year | 15.13 |
>
> - "9.3": circle 9.31. "9.6": circle 9.64.
> - "COVID": a small copy of the hires chart appears with the May 2020 spike marked.
> - "this was my choice": the SARIMAX + S&P 500 row is highlighted and the rest fade.

On the validation years, SARIMAX with the S&P 500 came first, with an error of 9.3, against 9.6 for plain SARIMA. These errors are large because those years include COVID. The lead was small, but this was my choice.

## 6. The final test
> **SHOW: the final test table, zooming in on each number**
> - Show all 15 models, ranked, so that "sixth" is visible (Table 2 in the paper, sorted by test error). These are the rows you mention:
>
> | Rank of 15 | Model | Test error |
> |---|---|---|
> | 1 | Month average + two lags | 3.49 |
> | 5 | Plain SARIMA | 4.20 |
> | 6 | SARIMAX + S&P 500 (my choice) | 4.36 |
> | 9 | Seasonal Kalman, no inputs | 4.51 |
> | 10 | Kalman, no inputs | 4.88 |
> | 13 | Seasonal Kalman + four causes | 5.71 |
> | 14 | Kalman + four causes | 7.07 |
>
> - "4.4": zoom in and circle 4.36. "sixth out of fifteen": circle the rank.
> - "4.2": move up one row and circle 4.20.
> - "worse than their twins": circle the two pairs: 5.71 and 4.51, then 7.07 and 4.88.
> - "3.5": move to the top and circle 3.49.
> - "I only saw that after the test": zoom out, and stamp "not confirmed" on the top row.

On the final test, it didn't hold up. My chosen model had an error of 4.4 percentage points, and came sixth out of fifteen. Plain SARIMA did slightly better, at 4.2, but that gap is small enough to be luck.

The Kalman filters with economic inputs did worse than their twins without them. And the lowest error, 3.5, came from one of the simplest models: the average for each month, plus the last two months.

I only saw that after the test, so I'd need new data to call it the winner.

## 7. Limitations
> **SHOW: three bullet points, one at a time**
> - "one series": **One series, 62 test months**, with a single line icon.
> - "revised numbers": **Revised data, not first releases**, with an "updated" stamp.
> - "COVID": **COVID shaped the choice**, with the May 2020 spike.
> - Keep the earlier points on screen, slightly dimmed, as each new one appears.

There are limits to this. I tested one series over 62 months. I used today's revised numbers, not the ones first published. And COVID had a big influence on which model I chose.

## 8. What I take away
> **SHOW: the year as a circle**
> - Twelve months in a ring, like a clock, in winter, spring, summer and autumn colours. Each month has a bar for its average change in hires: pointing out for a rise, in for a fall.
> - Average change in the training years, in points: Jan +27, Feb -17, Mar +14, Apr +16, May +1, Jun +3, Jul -4, Aug 0, Sep -4, Oct +2, Nov -17, Dec -20.
> - "the season": the ring turns once, with January and December lit up.
> - "no confirmed improvement": the four causes and the S&P 500 appear outside the ring and fade to grey.
> - "That's why the final test matters": the ring stays, with the line "The season helped most. The extra inputs gave no confirmed gain."

So, the season was the most useful thing to know. The forces in those papers may well shape employment over years, but they gave no confirmed improvement one month ahead, and neither did the stock market.

What I learned is that a model can look best when you choose it, and still lose on new data. That's why the final test matters. Thanks for watching.
