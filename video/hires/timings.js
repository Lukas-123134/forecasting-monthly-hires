window.TIMES = {
 "total": 281.92,
 "sections": [
  {
   "start": 0.0,
   "end": 73.51,
   "cut": [
    0.75,
    74.26
   ],
   "clauses": [
    [
     0.35,
     0.79,
     "Hi,"
    ],
    [
     1.19,
     1.97,
     "I'm Lukas."
    ],
    [
     2.45,
     4.59,
     "Jobs have been in the news a lot this year."
    ],
    [
     5.05,
     5.79,
     "In November,"
    ],
    [
     6.2,
     9.22,
     "unemployment was down to 4 percent,"
    ],
    [
     9.59,
     15.06,
     "yet the number of jobs fell by about 6,000."
    ],
    [
     15.24,
     18.33,
     "But that small number hides a lot of movement."
    ],
    [
     18.45,
     19.38,
     "In October,"
    ],
    [
     19.38,
     22.94,
     "employers hired more than 5 million people,"
    ],
    [
     23.47,
     25.5,
     "while almost as many left their jobs."
    ],
    [
     25.97,
     28.05,
     "So I looked at hiring itself."
    ],
    [
     28.05,
     31.21,
     "Can we forecast next month's change in hires?"
    ],
    [
     31.34,
     32.18,
     "First,"
    ],
    [
     32.34,
     35.51,
     "we need to know what moves employment."
    ],
    [
     35.51,
     37.15,
     "I used four papers,"
    ],
    [
     37.15,
     40.51,
     "and each one points to a different force."
    ],
    [
     40.87,
     44.22,
     "Higher interest rates make borrowing expensive,"
    ],
    [
     44.37,
     45.86,
     "so firms hire less."
    ],
    [
     46.08,
     48.84,
     "When workers can push for higher wages,"
    ],
    [
     49.0,
     50.83,
     "hiring gets more costly."
    ],
    [
     51.62,
     54.92,
     "Imports from China replaced factory jobs."
    ],
    [
     55.17,
     57.06,
     "And when house prices fall,"
    ],
    [
     57.18,
     58.56,
     "families spend less,"
    ],
    [
     58.75,
     61.03,
     "and local businesses cut jobs."
    ],
    [
     61.23,
     63.89,
     "I turned each one into a monthly input,"
    ],
    [
     64.1,
     66.93,
     "using pay after inflation for wages."
    ],
    [
     67.29,
     69.97,
     "I also tried the S&P 500,"
    ],
    [
     70.17,
     73.06,
     "because stock prices react quickly to news."
    ]
   ]
  },
  {
   "start": 73.51,
   "end": 133.9,
   "cut": [
    0,
    60.39
   ],
   "clauses": [
    [
     73.52,
     78.79,
     "My main data set is called JOLTS,"
    ],
    [
     79.0,
     84.54,
     "a monthly survey of employers by the Bureau of Labor Statistics."
    ],
    [
     84.92,
     88.84,
     "It counts everyone added to a payroll that month,"
    ],
    [
     89.06,
     90.52,
     "including part-time,"
    ],
    [
     90.52,
     92.59,
     "seasonal and rehired workers."
    ],
    [
     92.9,
     98.7,
     "I use January 2001 to October 2026."
    ],
    [
     98.98,
     100.95,
     "Two things stand out."
    ],
    [
     101.16,
     102.58,
     "The first is the economy."
    ],
    [
     103.25,
     109.26,
     "Hires fell by about a quarter between 2007 and 2009."
    ],
    [
     109.74,
     111.29,
     "And in May 2020,"
    ],
    [
     111.68,
     113.1,
     "as businesses reopened,"
    ],
    [
     113.66,
     115.46,
     "they doubled in a single month."
    ],
    [
     116.11,
     118.01,
     "The second is the season."
    ],
    [
     118.43,
     122.33,
     "Hires usually jump in January and fall in November and December."
    ],
    [
     122.56,
     124.56,
     "In the years I used to fit the models,"
    ],
    [
     124.83,
     130.12,
     "the month alone explains about 92 percent of the variation in the monthly changes."
    ],
    [
     130.81,
     133.45,
     "So the real challenge is to beat the calendar."
    ]
   ]
  },
  {
   "start": 133.9,
   "end": 157.45,
   "cut": [
    0.04,
    23.59
   ],
   "clauses": [
    [
     134.25,
     136.35,
     "I split the data by time."
    ],
    [
     136.69,
     139.38,
     "The first 60 percent is for fitting the models,"
    ],
    [
     139.66,
     142.83,
     "the next 20 percent is for choosing between them,"
    ],
    [
     143.05,
     146.35,
     "and the last 20 percent is the final test."
    ],
    [
     147.27,
     148.68,
     "I ran that test once,"
    ],
    [
     148.68,
     151.03,
     "with the rules written down first."
    ],
    [
     151.34,
     154.77,
     "I also delayed each input to match when it's published,"
    ],
    [
     154.77,
     157.0,
     "so the models never see the future."
    ]
   ]
  },
  {
   "start": 157.45,
   "end": 180.11,
   "cut": [
    0.15,
    22.81
   ],
   "clauses": [
    [
     157.8,
     159.1,
     "I compared four kinds of model."
    ],
    [
     159.69,
     161.34,
     "The simplest uses the average change for each month of the year."
    ],
    [
     162.1,
     162.75,
     "Next is SARIMA,"
    ],
    [
     162.75,
     165.62,
     "which learns from its own recent errors and from the same month last year."
    ],
    [
     165.82,
     169.09,
     "SARIMAX adds the S&P 500's change over the past year."
    ],
    [
     170.38,
     171.5,
     "Last are the Kalman filters."
    ],
    [
     171.5,
     173.66,
     "They treat the true trend in hiring as something hidden,"
    ],
    [
     173.66,
     175.19,
     "and update their estimate every month."
    ],
    [
     175.35,
     176.65,
     "I gave them the four inputs from the papers."
    ],
    [
     176.81,
     178.15,
     "Each filter has a twin without the inputs,"
    ],
    [
     178.36,
     179.66,
     "so I can see what the inputs add."
    ]
   ]
  },
  {
   "start": 180.11,
   "end": 200.5,
   "cut": [
    0.98,
    21.37
   ],
   "clauses": [
    [
     180.46,
     182.58,
     "On the validation years,"
    ],
    [
     182.78,
     185.84,
     "SARIMAX with the S&P 500 came first,"
    ],
    [
     186.09,
     188.17,
     "with an error of 9.3,"
    ],
    [
     188.17,
     190.91,
     "against 9.6 for plain SARIMA."
    ],
    [
     191.33,
     196.78,
     "These errors are large because those years include COVID."
    ],
    [
     197.22,
     198.41,
     "The lead was small,"
    ],
    [
     198.79,
     200.05,
     "but this was my choice."
    ]
   ]
  },
  {
   "start": 200.5,
   "end": 235.22,
   "cut": [
    0.08,
    34.8
   ],
   "clauses": [
    [
     200.85,
     202.45,
     "On the final test,"
    ],
    [
     202.6,
     203.51,
     "it didn't hold up."
    ],
    [
     204.47,
     208.52,
     "My chosen model had an error of 4.4 percentage points,"
    ],
    [
     208.76,
     210.87,
     "and came sixth out of fifteen."
    ],
    [
     211.19,
     213.51,
     "Plain SARIMA did slightly better,"
    ],
    [
     213.51,
     214.6,
     "at 4.2,"
    ],
    [
     214.6,
     217.15,
     "but that gap is small enough to be luck."
    ],
    [
     217.78,
     222.15,
     "The Kalman filters with economic inputs did worse than their twins without them."
    ],
    [
     222.37,
     223.63,
     "And the lowest error,"
    ],
    [
     223.87,
     224.61,
     "3.5,"
    ],
    [
     224.61,
     226.59,
     "came from one of the simplest models:"
    ],
    [
     226.59,
     228.07,
     "the average for each month,"
    ],
    [
     228.31,
     229.9,
     "plus the last two months."
    ],
    [
     230.15,
     231.58,
     "I only saw that after the test,"
    ],
    [
     232.0,
     234.77,
     "so I'd need new data to call it the winner."
    ]
   ]
  },
  {
   "start": 235.22,
   "end": 251.5,
   "cut": [
    0.44,
    16.72
   ],
   "clauses": [
    [
     235.57,
     237.7,
     "There are limits to this."
    ],
    [
     237.88,
     241.0,
     "I tested one series over 62 months."
    ],
    [
     241.16,
     243.72,
     "I used today's revised numbers,"
    ],
    [
     244.6,
     246.72,
     "not the ones first published."
    ],
    [
     247.24,
     251.05,
     "And COVID had a big influence on which model I chose."
    ]
   ]
  },
  {
   "start": 251.5,
   "end": 279.42,
   "cut": [
    1.47,
    29.39
   ],
   "clauses": [
    [
     251.85,
     252.27,
     "So,"
    ],
    [
     252.27,
     256.28,
     "the season was the most useful thing to know."
    ],
    [
     256.58,
     261.23,
     "The forces in those papers may well shape employment over years,"
    ],
    [
     261.23,
     265.29,
     "but they gave no confirmed improvement one month ahead,"
    ],
    [
     265.47,
     268.67,
     "and neither did the stock market."
    ],
    [
     268.89,
     273.25,
     "What I learned is that a model can look best when you choose it,"
    ],
    [
     273.41,
     275.15,
     "and still lose on new data."
    ],
    [
     275.29,
     277.72,
     "That's why the final test matters."
    ],
    [
     278.13,
     278.97,
     "Thanks for watching."
    ]
   ]
  }
 ]
};
