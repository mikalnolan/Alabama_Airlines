# Alabama Airlines Case Study: Supplementary Analysis

MGMT-6185 Quantitative Methods for Decision Making, Group 6

This repository holds the supporting material for one part of a team assignment: checking
the team's simulation of the Alabama Airlines reservations line, measuring how precise its
results are, and saving those results as data files and charts.

The programs here work in the background. They check numbers and build files; they do not
produce a readable report on their own. The findings themselves are written up separately.

## What the assignment asked for

The team simulated a telephone reservations line from midnight to 6:00 a.m. with one server
and with two servers, under current demand and under the higher demand expected after an
advertising campaign. Each of the four scenarios was simulated for 1,000 nights ("shifts").

This part of the work answers three questions about that simulation:

1. Is it correct?
2. Are 1,000 simulated shifts enough to trust the averages?
3. What does adding a second server change?

## Files

### Programs

| File | What it is | How it is used |
|---|---|---|
| `Alabama_Airlines_Simulation.py` | The team's simulation, written by Michael Trapani. | It is the starting point. Nothing in it is changed. The program below runs it. |
| `Supplementary_Analysis.py` | The supplementary analysis that checks the simulation, measures the precision of its results with 95% confidence intervals, and exports the data files and charts, written by Michael Nolan. | It runs the simulation, checks it, calculates 95% confidence intervals, and writes every file in the `CSV` and `Figures` folders. |

### Data files (`CSV` folder)

All of these are written by `Supplementary_Analysis.py`. They open in Excel.

| File | What it contains | What it supports |
|---|---|---|
| `textbook_input_distributions.csv` | The three probability tables from the textbook case (time between calls, service time). | The inputs to the simulation. |
| `simulation_shift_results.csv` | One row for each simulated shift: 4,000 rows (4 scenarios x 1,000 shifts). | The source of every average and chart. |
| `scenario_summary.csv` | One row per scenario with the average of each measure. | The results table. |
| `statistical_summary.csv` | For each measure and scenario: mean, standard deviation, standard error and 95% confidence interval. | The claim that 1,000 shifts are enough. |
| `second_server_effect.csv` | The change from one server to two, with its confidence interval and percent change. | The comparison of one server with two. |
| `verification_checks.csv` | The 29 checks that were run and whether each passed. | The claim that the simulation is correct. |
| `seed_check.csv` | The four scenarios repeated with five other random starting points. | Explains the two checks that did not pass (see "Known limitation"). |

### Charts (`Figures` folder)

Each chart is saved as a `.png` (for documents) and a `.svg` (for editing).

| File | What it shows |
|---|---|
| `confidence_intervals` | Average waiting time in the four scenarios, with 95% confidence intervals. |
| `waiting_time_distributions` | How much the average wait differs from one simulated shift to the next. |
| `performance_heatmap` | The four scenarios compared on six measures at once. |

## How to reproduce the results

1. Install Python 3.9 or later with `numpy`, `pandas`, `scipy`, `matplotlib` and `seaborn`.
2. Keep both `.py` files in the same folder.
3. Run `Supplementary_Analysis.py`. It takes about one minute and opens no windows.

The program rewrites the `CSV` and `Figures` folders. Because the simulation uses a fixed
random seed, every run gives exactly the same numbers. The run ends with
"27 of 29 checks passed".

Running it also creates `chart2_customer_experience.png`. That file comes from the
simulation program, not from this analysis, and it is left out of the repository.

## How the results were checked

- The three probability tables match the textbook, and each adds up to 1.00.
- Every one of the 4,000 simulated shifts was calculated a second time with separately
  written steps. All ten measures matched in every shift.
- The results match the values saved in the team's original notebook.

## Known limitation

Two of the 29 checks are marked "REVIEW" instead of "PASS". Both come from the same cause:
the random seed used by the simulation (1234) happens to produce slightly fewer calls than
expected at current demand. As a result, the one-server average wait at current demand
(7.76 minutes) is a little lower than other seeds give (7.83 to 8.64 minutes). The other
three scenarios are not affected, and no conclusion changes.

## What is not here

- No costs, savings or revenue figures. The case does not provide them.
- No data on individual callers. The files stop at one row per simulated shift.


