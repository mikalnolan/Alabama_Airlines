"""
Supplementary Analysis:

What this program does, in plain words:
  1. Runs the team's simulation (Alabama_Airlines_Simulation.py) exactly as written.
  2. Checks that its inputs and results are correct.
  3. Adds 95% confidence intervals and tests whether 1,000 simulated shifts are enough.
  4. Saves the results as spreadsheets (CSV folder) and three charts (Figures folder).

It does not change the simulation.
To run it: keep both .py files in the same folder and run this one. It takes about a minute.
It needs numpy, pandas, scipy, matplotlib and seaborn.
"""

"""
Setup and Settings:
Loads the tools and sets the choices used below (95% confidence, 5% precision test).
"""
import runpy
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
from scipy import stats

project_folder = Path(__file__).resolve().parent
original_program = project_folder / "Alabama_Airlines_Simulation.py"
csv_folder = project_folder / "CSV"
figure_folder = project_folder / "Figures"
csv_folder.mkdir(exist_ok=True)
figure_folder.mkdir(exist_ok=True)

confidence = 0.95
relative_precision = 0.05

extra_seeds = [1, 2, 3, 4, 5]

ci_metrics = {
    "avg_wait": ("Average Wait Time", "min", 0.10),
    "avg_system_time": ("Average Time in System", "min", 0.10),
    "idle_per_server": ("Idle Time per Server", "min", 1.00),
    "utilization_pct": ("Server Utilization", "%", 0.50),
    "pct_immediate": ("Callers Answered Immediately", "%", 0.50),
    "pct_over_4min": ("Callers Waiting More Than 4 Minutes", "%", 0.50),
}

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", None)

checks = []


def record_check(area, description, passed, detail=""):
    checks.append({"Area": area, "Check": description, "Result": "PASS" if passed else "REVIEW", "Detail": detail})
    print(f"  [{'PASS' if passed else 'REVIEW'}] {description}" + (f" ({detail})" if detail else ""))


def heading(text):
    print("\n" + "=" * 90 + f"\n{text}\n" + "=" * 90)


"""
Run Michael T.'s Simulation (unchanged):
Runs the simulation and picks up its four results tables.
"""
heading("OUTPUT OF MICHAEL T.'S ORIGINAL PROGRAM (run exactly as written)")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    original = runpy.run_path(str(original_program))
plt.close("all")

df_curr_1, df_curr_2 = original["df_curr_1"], original["df_curr_2"]
df_post_1, df_post_2 = original["df_post_1"], original["df_post_2"]
current_call_values, current_call_probs = original["current_call_values"], original["current_call_probs"]
post_call_values, post_call_probs = original["post_call_values"], original["post_call_probs"]
service_values, service_probs = original["service_values"], original["service_probs"]
shift_minutes = original["shift_minutes"]
num_simulations = original["num_simulations"]
random_seed = original["random_seed"]

scenarios = [
    ("Current Demand - 1 Server", "Current Demand", 1, df_curr_1),
    ("Current Demand - 2 Servers", "Current Demand", 2, df_curr_2),
    ("Post-Campaign - 1 Server", "Post-Campaign Demand", 1, df_post_1),
    ("Post-Campaign - 2 Servers", "Post-Campaign Demand", 2, df_post_2),
]
demand_inputs = {
    "Current Demand": (current_call_values, current_call_probs),
    "Post-Campaign Demand": (post_call_values, post_call_probs),
}

"""
Verification 1 - Textbook Inputs, Call Rates and Service Capacity:
Checks the three textbook tables and works out how many calls arrive, and can be handled, per hour.
"""
heading("VERIFICATION 1 - Textbook inputs, call rates and service capacity")

textbook_tables = [
    ("Table 13.15", "Time between calls - current demand", [1, 2, 3, 4, 5, 6],
     [0.11, 0.21, 0.22, 0.20, 0.16, 0.10], current_call_values, current_call_probs),
    ("Table 13.16", "Time to process a customer inquiry (service time)", [1, 2, 3, 4, 5, 6, 7],
     [0.20, 0.19, 0.18, 0.17, 0.13, 0.10, 0.03], service_values, service_probs),
    ("Table 13.17", "Time between calls - post-campaign demand", [1, 2, 3, 4, 5, 6],
     [0.22, 0.25, 0.19, 0.15, 0.12, 0.07], post_call_values, post_call_probs),
]

input_rows = []
expected_minutes = {}
for table, description, minutes, probabilities, program_values, program_probs in textbook_tables:
    matches = np.array_equal(program_values, minutes) and np.allclose(program_probs, probabilities)
    record_check("Inputs", f"{table} in the program matches the textbook", matches)
    record_check("Inputs", f"{table} probabilities sum to 1.00", bool(np.isclose(sum(probabilities), 1.0)),
                 f"sum = {sum(probabilities):.2f}")
    expected_minutes[table] = float(np.dot(minutes, probabilities))
    cumulative = np.cumsum(probabilities)
    for value, probability, cum in zip(minutes, probabilities, cumulative):
        first, last = int(round((cum - probability) * 100)) + 1, int(round(cum * 100))
        input_rows.append({
            "Table": table,
            "Description": description,
            "Minutes": value,
            "Probability": probability,
            "Cumulative Probability": round(float(cum), 2),
            "Random Number Interval": f"{first:02d} to {last % 100:02d}",
        })
inputs_table = pd.DataFrame(input_rows)

mean_service = expected_minutes["Table 13.16"]
rate_rows = []
for demand, table in [("Current Demand", "Table 13.15"), ("Post-Campaign Demand", "Table 13.17")]:
    mean_gap = expected_minutes[table]
    for servers in (1, 2):
        rate_rows.append({
            "Demand Scenario": demand,
            "Number of Servers": servers,
            "Avg Minutes Between Calls": round(mean_gap, 2),
            "Calls Arriving per Hour": round(60 / mean_gap, 2),
            "Avg Service Minutes": round(mean_service, 2),
            "Calls the Staff Can Handle per Hour": round(servers * 60 / mean_service, 2),
            "Traffic Intensity": round(mean_service / (servers * mean_gap), 3),
        })
rates_table = pd.DataFrame(rate_rows)
print()
print(rates_table.to_string(index=False))

record_check("Inputs", "Expected time between calls: 3.39 min (current), 2.91 min (post-campaign)",
             bool(np.isclose(expected_minutes["Table 13.15"], 3.39) and np.isclose(expected_minutes["Table 13.17"], 2.91)))
record_check("Inputs", "Expected service time: 3.26 min", bool(np.isclose(mean_service, 3.26)))
record_check("Inputs", "Simulation window is 360 minutes (12:00 a.m. to 6:00 a.m.)", shift_minutes == 360,
             f"shift_minutes = {shift_minutes}")
record_check("Inputs", "Every scenario has the planned number of replications",
             all(len(df) == num_simulations for _, _, _, df in scenarios), f"{num_simulations:,} shifts each")

"""
Verification 2 - Independent Recalculation of Every Simulated Shift:
Recalculates every simulated shift a second, separate way and compares the answers.
"""
heading("VERIFICATION 2 - Independent recalculation of every simulated shift")


def resimulate(call_values, call_probs, seed, n_shifts, original_draw_order=True):
    """Work out the waits again for one demand level, for 1 and 2 servers, with separately written steps."""
    rng = np.random.default_rng(seed)
    rows = {1: [], 2: []}
    for _ in range(n_shifts):
        if original_draw_order:
            t, arrivals = 0, []
            while True:
                t += int(rng.choice(call_values, p=call_probs))
                if t > shift_minutes:
                    break
                arrivals.append(t)
        else:
            times = np.cumsum(rng.choice(call_values, size=shift_minutes, p=call_probs))
            arrivals = times[times <= shift_minutes].tolist()
        services = rng.choice(service_values, size=len(arrivals), p=service_probs).tolist()

        for n_servers in (1, 2):
            free_at = [0] * n_servers
            waits, busy_inside_shift = [], 0
            for arrive, service in zip(arrivals, services):
                k = free_at.index(min(free_at))
                start = max(arrive, free_at[k])
                end = start + service
                free_at[k] = end
                waits.append(start - arrive)
                busy_inside_shift += max(0, min(end, shift_minutes) - min(start, shift_minutes))
            waits = np.array(waits, dtype=float)
            total_service = float(sum(services))
            clear_time = max([shift_minutes] + free_at)
            rows[n_servers].append({
                "calls_served": len(arrivals),
                "avg_wait": waits.mean(),
                "max_wait": waits.max(),
                "pct_immediate": (waits == 0).mean() * 100.0,
                "pct_over_3min": (waits > 3).mean() * 100.0,
                "pct_over_4min": (waits > 4).mean() * 100.0,
                "avg_system_time": (waits + np.array(services)).mean(),
                "utilization_pct": total_service / (n_servers * clear_time) * 100.0,
                "idle_per_server": (n_servers * clear_time - total_service) / n_servers,
                "shift_clear_min": clear_time,
                "utilization_6h_pct": busy_inside_shift / (n_servers * shift_minutes) * 100.0,
                "idle_6h_per_server": (n_servers * shift_minutes - busy_inside_shift) / n_servers,
            })
    return {n: pd.DataFrame(r) for n, r in rows.items()}


original_columns = ["calls_served", "avg_wait", "max_wait", "pct_immediate", "pct_over_3min", "pct_over_4min",
                    "avg_system_time", "utilization_pct", "idle_per_server", "shift_clear_min"]
recalculated = {}
for demand, (values, probs) in demand_inputs.items():
    result = resimulate(values, probs, random_seed, num_simulations)
    recalculated[(demand, 1)], recalculated[(demand, 2)] = result[1], result[2]

for label, demand, servers, df in scenarios:
    mine = recalculated[(demand, servers)]
    largest_gap = max(float(np.max(np.abs(mine[c].to_numpy(float) - df[c].to_numpy(float)))) for c in original_columns)
    record_check("Queue logic", f"{label}: all {len(df):,} shifts x 10 measures recalculated independently",
                 largest_gap < 1e-9, f"largest difference = {largest_gap:.1e}")

for label, demand, servers, df in scenarios:
    avg_service = (df["utilization_pct"] / 100 * servers * df["shift_clear_min"]) / df["calls_served"]
    gap = float(np.max(np.abs(df["avg_system_time"] - df["avg_wait"] - avg_service)))
    record_check("Queue logic", f"{label}: time in system = wait + service time", gap < 1e-9,
                 f"largest difference = {gap:.1e}")

"""
Verification 3 - Scheduled Six Hours vs. Time Needed to Clear the Line:
Compares results measured up to 6:00 a.m. with results measured until the last caller is served.
"""
heading("VERIFICATION 3 - Scheduled six hours vs. time needed to clear the line")
window_rows = []
for label, demand, servers, df in scenarios:
    mine = recalculated[(demand, servers)]
    window_rows.append({
        "Scenario": label,
        "Avg Overtime After 6 AM (min)": round(float(df["shift_clear_min"].mean() - shift_minutes), 1),
        "Shifts Running Past 6 AM (%)": round(float((df["shift_clear_min"] > shift_minutes).mean() * 100), 1),
        "Utilization - Original, to Line Clear (%)": round(float(df["utilization_pct"].mean()), 1),
        "Utilization - Within 6 Hours (%)": round(float(mine["utilization_6h_pct"].mean()), 1),
        "Idle per Server - Original (min)": round(float(df["idle_per_server"].mean()), 1),
        "Idle per Server - Within 6 Hours (min)": round(float(mine["idle_6h_per_server"].mean()), 1),
    })
window_table = pd.DataFrame(window_rows)
print(window_table.T.to_string(header=False))
largest_util_gap = float(np.max(np.abs(window_table["Utilization - Original, to Line Clear (%)"]
                                       - window_table["Utilization - Within 6 Hours (%)"])))
record_check("Six-hour window", "Utilization changes by less than 1 percentage point if limited to six hours",
             largest_util_gap < 1.0, f"largest change = {largest_util_gap:.1f} points; no change to the model needed")

"""
Verification 4 - Reproducibility and Arrival Check:
Checks that the results match the team's notebook and that the number of calls is as expected.
"""
heading("VERIFICATION 4 - Reproducibility and arrival check")
colab_table = {
    "Current Demand - 1 Server": [105.46, 7.76, 21.04, 19.2, 60.52, 54.45, 11.01, 92.1, 29.2, 372.4],
    "Current Demand - 2 Servers": [105.46, 0.08, 2.36, 94.5, 0.15, 0.03, 3.34, 47.4, 190.6, 362.2],
    "Post-Campaign - 1 Server": [123.45, 27.02, 55.85, 4.9, 89.03, 86.83, 30.28, 97.8, 8.9, 412.4],
    "Post-Campaign - 2 Servers": [123.45, 0.24, 3.59, 86.5, 0.90, 0.29, 3.51, 55.6, 160.9, 362.6],
}
if (shift_minutes, num_simulations, random_seed) == (360, 1000, 1234):
    results_df = original["results_df"]
    same = all(np.allclose(results_df.loc[name].to_numpy(float), numbers) for name, numbers in colab_table.items())
    record_check("Reproducibility", "This run reproduces all 40 values of the Colab comparison table", same,
                 f"fixed seed {random_seed}")
else:
    print("  Settings differ from the Colab notebook, so the comparison with its saved table is skipped.")


def expected_calls(values, probs, horizon):
    """Exact expected number of calls arriving in minutes 1..horizon (whole-minute gaps)."""
    chance_of_call = np.zeros(horizon + 1)
    chance_of_call[0] = 1.0
    for t in range(1, horizon + 1):
        chance_of_call[t] = sum(p * chance_of_call[t - v] for v, p in zip(values, probs) if t - v >= 0)
    return float(chance_of_call[1:].sum())


def confidence_interval(values):
    """Mean, standard deviation, standard error and t-based confidence interval of per-shift values."""
    values = np.asarray(values, dtype=float)
    n = len(values)
    mean, sd = values.mean(), values.std(ddof=1)
    se = sd / np.sqrt(n)
    half = stats.t.ppf(1 - (1 - confidence) / 2, df=n - 1) * se
    return {"n": n, "mean": mean, "sd": sd, "se": se, "low": mean - half, "high": mean + half, "half": half}


arrival_flags = {}
for demand, df in [("Current Demand", df_curr_1), ("Post-Campaign Demand", df_post_1)]:
    values, probs = demand_inputs[demand]
    exact = expected_calls(values, probs, shift_minutes)
    ci = confidence_interval(df["calls_served"])
    inside = ci["low"] <= exact <= ci["high"]
    arrival_flags[demand] = inside
    record_check("Arrivals", f"{demand}: exact expected calls per shift lies inside the simulated 95% CI", inside,
                 f"simulated {ci['mean']:.2f} +/- {ci['half']:.2f}, exact {exact:.2f}")

"""
Confidence Intervals and Whether 1,000 Replications Are Enough:
Works out how precise each average is, and whether 1,000 simulated shifts are enough.
"""
heading("95% CONFIDENCE INTERVALS (each simulated shift = one replication, Student's t)")
stat_rows = []
for label, demand, servers, df in scenarios:
    for column, (metric, unit, tolerance) in ci_metrics.items():
        ci = confidence_interval(df[column])
        relative = 100 * ci["half"] / ci["mean"] if ci["mean"] > 0 else np.nan
        target = max(relative_precision * abs(ci["mean"]), tolerance)
        t_crit = ci["half"] / ci["se"] if ci["se"] > 0 else 0.0
        needed = int(np.ceil((t_crit * ci["sd"] / target) ** 2)) if ci["sd"] > 0 else 1
        stat_rows.append({
            "Scenario": label,
            "Demand Scenario": demand,
            "Number of Servers": servers,
            "Metric": metric,
            "Unit": unit,
            "Replications": ci["n"],
            "Mean": ci["mean"],
            "Standard Deviation": ci["sd"],
            "Standard Error": ci["se"],
            "CI Lower (95%)": max(ci["low"], 0.0),
            "CI Upper (95%)": ci["high"],
            "CI Half-Width": ci["half"],
            "Relative Half-Width (%)": relative,
            "Absolute Tolerance": tolerance,
            "Precision Criterion Met": "Yes" if ci["half"] <= target else "No",
            "Replications Needed for Criterion": max(needed, 2),
        })
stats_table = pd.DataFrame(stat_rows)

display_table = stats_table.assign(**{
    "Mean +/- Half-Width": [f"{m:.3f} +/- {h:.3f}" if abs(m) < 1 else f"{m:.2f} +/- {h:.2f}"
                            for m, h in zip(stats_table["Mean"], stats_table["CI Half-Width"])]})
print(display_table.pivot(index="Metric", columns="Scenario", values="Mean +/- Half-Width")
      .loc[[m for m, _, _ in ci_metrics.values()], [s[0] for s in scenarios]].to_string())
print()
print("Replications needed for a half-width within 5% of the mean (or the absolute tolerance):")
print(stats_table.pivot(index="Metric", columns="Scenario", values="Replications Needed for Criterion")
      .loc[[m for m, _, _ in ci_metrics.values()], [s[0] for s in scenarios]].to_string())
all_precise = bool((stats_table["Precision Criterion Met"] == "Yes").all())
record_check("Replications", f"{num_simulations:,} replications meet the precision criterion for every metric and scenario",
             all_precise, f"largest requirement = {int(stats_table['Replications Needed for Criterion'].max()):,} shifts")

"""
Effect of the Second Server (paired comparison):
Measures what changes when a second server is added, using the same callers on the same nights.
"""
heading("EFFECT OF ADDING THE SECOND SERVER (same callers, compared shift by shift)")
effect_rows = []
for demand, one, two in [("Current Demand", df_curr_1, df_curr_2), ("Post-Campaign Demand", df_post_1, df_post_2)]:
    paired = np.array_equal(one["calls_served"].to_numpy(), two["calls_served"].to_numpy())
    record_check("Pairing", f"{demand}: 1-server and 2-server runs contain the same callers", paired)
    for column, (metric, unit, _) in ci_metrics.items():
        ci = confidence_interval(two[column] - one[column])
        effect_rows.append({
            "Demand Scenario": demand,
            "Metric": metric,
            "Unit": unit,
            "One Server Mean": one[column].mean(),
            "Two Servers Mean": two[column].mean(),
            "Change (Two minus One)": ci["mean"],
            "Change CI Lower (95%)": ci["low"],
            "Change CI Upper (95%)": ci["high"],
            "Percent Change (%)": 100 * ci["mean"] / one[column].mean(),
        })
effect_table = pd.DataFrame(effect_rows)
print(effect_table.round(2).to_string(index=False))

"""
Seed Check (is seed 1234 a typical sample?):
Repeats the simulation with five other random starting points to see whether the results hold.
"""
heading("SEED CHECK - is the original seed a typical sample?")
seed_rows = [{"Source": "Original program", "Seed": random_seed, "Scenario": label, "Replications": len(df),
              "Avg Calls per Shift": df["calls_served"].mean(), "Avg Wait (min)": df["avg_wait"].mean(),
              "Server Utilization (%)": df["utilization_pct"].mean()} for label, _, _, df in scenarios]
pooled = {label: [] for label, _, _, _ in scenarios}
for seed in extra_seeds:
    for demand, (values, probs) in demand_inputs.items():
        result = resimulate(values, probs, seed, num_simulations, original_draw_order=False)
        for label, scenario_demand, servers, _ in scenarios:
            if scenario_demand == demand:
                df = result[servers]
                pooled[label].append(df["avg_wait"])
                seed_rows.append({"Source": "Seed check", "Seed": seed, "Scenario": label, "Replications": len(df),
                                  "Avg Calls per Shift": df["calls_served"].mean(), "Avg Wait (min)": df["avg_wait"].mean(),
                                  "Server Utilization (%)": df["utilization_pct"].mean()})
seed_table = pd.DataFrame(seed_rows)

seed_summary_rows = []
if extra_seeds:
    for label, _, _, df in scenarios:
        other = seed_table[(seed_table["Scenario"] == label) & (seed_table["Source"] == "Seed check")]["Avg Wait (min)"]
        pooled_ci = confidence_interval(pd.concat(pooled[label]))
        original_ci = confidence_interval(df["avg_wait"])
        seed_summary_rows.append({
            "Scenario": label,
            f"Avg Wait, Seed {random_seed} (min)": round(original_ci["mean"], 3),
            f"95% CI, Seed {random_seed}": f"{original_ci['low']:.3f} to {original_ci['high']:.3f}",
            "Lowest of Other Seeds": round(float(other.min()), 3),
            "Highest of Other Seeds": round(float(other.max()), 3),
            f"Pooled Other Seeds ({pooled_ci['n']:,} shifts)": round(pooled_ci["mean"], 3),
            "Pooled Value Inside Original CI": "Yes" if original_ci["low"] <= pooled_ci["mean"] <= original_ci["high"] else "No",
        })
    seed_summary = pd.DataFrame(seed_summary_rows)
    print(seed_summary.T.to_string(header=False))
    for _, row in seed_summary.iterrows():
        record_check("Seed", f"{row['Scenario']}: average wait from other seeds falls inside the original 95% CI",
                     row["Pooled Value Inside Original CI"] == "Yes",
                     f"seed {random_seed}: {row[f'Avg Wait, Seed {random_seed} (min)']}, other seeds: "
                     f"{row['Lowest of Other Seeds']} to {row['Highest of Other Seeds']}")
else:
    print("  Skipped (extra_seeds is empty).")

"""
CSV Export:
Saves the results as spreadsheet files in the CSV folder.
"""
heading("CSV EXPORT")
column_labels = {
    "calls_served": "Calls Served",
    "avg_wait": "Avg Wait (min)",
    "max_wait": "Longest Wait (min)",
    "pct_immediate": "Answered Immediately (%)",
    "pct_over_3min": "Waited Over 3 min (%)",
    "pct_over_4min": "Waited Over 4 min (%)",
    "avg_system_time": "Avg Time in System (min)",
    "utilization_pct": "Server Utilization (%)",
    "idle_per_server": "Idle Time per Server (min)",
    "shift_clear_min": "Shift Clear Time (min)",
}
frames = []
for label, demand, servers, df in scenarios:
    mine = recalculated[(demand, servers)]
    frame = df[original_columns].rename(columns=column_labels)
    frame.insert(0, "Replication", np.arange(1, len(df) + 1))
    frame.insert(1, "Scenario", label)
    frame.insert(2, "Demand Scenario", demand)
    frame.insert(3, "Number of Servers", servers)
    frame["Overtime After 6 AM (min)"] = df["shift_clear_min"].to_numpy() - shift_minutes
    frame["Utilization Within 6 Hours (%)"] = mine["utilization_6h_pct"].to_numpy()
    frame["Idle Time Within 6 Hours per Server (min)"] = mine["idle_6h_per_server"].to_numpy()
    frames.append(frame)
shift_results = pd.concat(frames, ignore_index=True)

metric_columns = [c for c in shift_results.columns if c not in ("Replication", "Scenario", "Demand Scenario", "Number of Servers")]
summary_rows = []
for label, demand, servers, _ in scenarios:
    part = shift_results[shift_results["Scenario"] == label]
    row = {"Scenario": label, "Demand Scenario": demand, "Number of Servers": servers, "Replications": len(part)}
    row.update({c: round(float(part[c].mean()), 3) for c in metric_columns})
    row["Shifts with Any Wait Over 4 min (%)"] = round(float((part["Longest Wait (min)"] > 4).mean() * 100), 1)
    row["Longest Single Wait in Any Shift (min)"] = float(part["Longest Wait (min)"].max())
    summary_rows.append(row)
scenario_summary = pd.DataFrame(summary_rows)

exports = {
    "textbook_input_distributions.csv": inputs_table,
    "simulation_shift_results.csv": shift_results,
    "scenario_summary.csv": scenario_summary,
    "statistical_summary.csv": stats_table,
    "second_server_effect.csv": effect_table,
    "seed_check.csv": seed_table,
    "verification_checks.csv": pd.DataFrame(checks),
}
for filename, table in exports.items():
    table.to_csv(csv_folder / filename, index=False)
    print(f"  Saved CSV/{filename}: {len(table):,} rows x {len(table.columns)} columns")

"""
Figures:
Draws the three charts and saves them in the Figures folder.
"""
heading("FIGURES")
ink, ink_soft, grid_color, axis_color = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"
demand_colors = {"Current Demand": "#2a78d6", "Post-Campaign Demand": "#eb6834"}
demand_order = list(demand_colors)
sns.set_theme(style="whitegrid", rc={
    "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
    "text.color": ink, "axes.labelcolor": ink_soft, "xtick.color": ink_soft, "ytick.color": ink_soft,
    "axes.edgecolor": axis_color, "grid.color": grid_color, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
    "figure.facecolor": "white", "savefig.facecolor": "white", "svg.fonttype": "none",
})
legend_handles = [Patch(facecolor=demand_colors["Current Demand"], label="Current demand"),
                  Patch(facecolor=demand_colors["Post-Campaign Demand"], label="Post-campaign demand")]


def save_figure(fig, name):
    fig.savefig(figure_folder / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(figure_folder / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved Figures/{name}.png and .svg")


def finish_layout(fig, title, note):
    fig.suptitle(title, fontsize=14, fontweight="bold", x=0.5, y=0.99)
    fig.text(0.5, 0.925, note, ha="center", va="top", fontsize=9.5, color=ink_soft)
    fig.legend(handles=legend_handles, loc="lower center", ncol=2, frameon=False, fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))


wait_stats = stats_table[stats_table["Metric"] == "Average Wait Time"]
fig, axes = plt.subplots(1, 2, figsize=(10, 5.4))
for ax, servers in zip(axes, (1, 2)):
    part = wait_stats[wait_stats["Number of Servers"] == servers].set_index("Demand Scenario").loc[demand_order]
    means, halves = part["Mean"].to_numpy(), part["CI Half-Width"].to_numpy()
    ax.bar(range(2), means, width=0.5, color=[demand_colors[d] for d in demand_order], linewidth=0, zorder=2,
           yerr=halves, error_kw={"ecolor": ink, "elinewidth": 1.4, "capsize": 7, "capthick": 1.4})
    decimals = 3 if means.max() < 1 else 2
    for x, (mean, half) in enumerate(zip(means, halves)):
        ax.text(x, mean + half + means.max() * 0.03, f"{mean:.{decimals}f} ± {half:.{decimals}f} min",
                ha="center", va="bottom", fontsize=10.5, fontweight="bold", color=ink)
    ax.set_xticks(range(2))
    ax.set_xticklabels(["Current demand", "Post-campaign demand"], fontsize=10.5)
    ax.set_ylim(0, (means + halves).max() * 1.22)
    ax.set_ylabel("Average wait per caller (minutes)", fontsize=10.5)
    ax.set_title("One server" if servers == 1 else "Two servers", fontsize=12)
    ax.grid(axis="x", visible=False)
finish_layout(fig, "Average customer waiting time with 95% confidence intervals",
              f"Bars show the mean of {num_simulations:,} simulated shifts; error bars show the 95% confidence interval.\n"
              "The two panels use different vertical scales.")
save_figure(fig, "confidence_intervals")

fig, axes = plt.subplots(1, 2, figsize=(10, 5.4))
for ax, servers in zip(axes, (1, 2)):
    part = shift_results[shift_results["Number of Servers"] == servers]
    sns.boxplot(data=part, x="Demand Scenario", y="Avg Wait (min)", hue="Demand Scenario", order=demand_order,
                hue_order=demand_order, palette=demand_colors, dodge=False, width=0.5, linewidth=1.1, fliersize=2.5,
                showmeans=True, meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": ink,
                                           "markersize": 6}, ax=ax)
    if ax.get_legend() is not None:
        ax.get_legend().remove()
    ax.set_xticks(range(2))
    ax.set_xticklabels(["Current demand", "Post-campaign demand"], fontsize=10.5)
    ax.set_xlabel("")
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Average wait in one simulated shift (minutes)", fontsize=10.5)
    ax.set_title("One server" if servers == 1 else "Two servers", fontsize=12)
    ax.grid(axis="x", visible=False)
finish_layout(fig, "How the average waiting time varies from shift to shift",
              f"Each box summarizes {num_simulations:,} simulated shifts. Values are shift-level averages, not individual callers' waits.\n"
              "Box = middle half of shifts, line = median, diamond = mean, dots = unusual shifts. Vertical scales differ.")
save_figure(fig, "waiting_time_distributions")

heatmap_rows = [
    ("avg_wait", "Average wait (min)", "{:.2f}"),
    ("avg_system_time", "Average time in system (min)", "{:.2f}"),
    ("utilization_pct", "Server utilization (%)", "{:.1f}%"),
    ("idle_per_server", "Idle time per server (min)", "{:.1f}"),
    ("pct_immediate", "Answered immediately (%)", "{:.1f}%"),
    ("pct_over_4min", "Waited over 4 minutes (%)", "{:.2f}%"),
]
heat_values = np.array([[df[column].mean() for _, _, _, df in scenarios] for column, _, _ in heatmap_rows])
row_min, row_max = heat_values.min(axis=1, keepdims=True), heat_values.max(axis=1, keepdims=True)
heat_scaled = (heat_values - row_min) / (row_max - row_min)
heat_labels = np.array([[fmt.format(v) for v in row] for (_, _, fmt), row in zip(heatmap_rows, heat_values)])
blue_scale = LinearSegmentedColormap.from_list("blue_scale", ["#cde2fb", "#6da7ec", "#256abf", "#0d366b"])
fig, ax = plt.subplots(figsize=(10, 5.6))
sns.heatmap(pd.DataFrame(heat_scaled, index=[label for _, label, _ in heatmap_rows],
                         columns=["Current demand\n1 server", "Current demand\n2 servers",
                                  "Post-campaign\n1 server", "Post-campaign\n2 servers"]),
            annot=heat_labels, fmt="", cmap=blue_scale, vmin=0, vmax=1, linewidths=2, linecolor="white",
            annot_kws={"fontsize": 12, "fontweight": "bold"}, cbar_kws={"ticks": [0, 1], "shrink": 0.75}, ax=ax)
ax.collections[0].colorbar.set_ticklabels(["Lowest\nin row", "Highest\nin row"])
ax.xaxis.tick_top()
ax.tick_params(axis="both", length=0, labelsize=10.5)
plt.setp(ax.get_yticklabels(), rotation=0)
fig.suptitle("Performance of the four scenarios", fontsize=14, fontweight="bold", x=0.5, y=0.99)
fig.text(0.5, 0.925, f"Numbers are averages over {num_simulations:,} simulated shifts. Color compares the four scenarios within each row;\n"
         "every measure has its own scale, so colors cannot be compared between rows.",
         ha="center", va="top", fontsize=9.5, color=ink_soft)
fig.tight_layout(rect=(0, 0, 1, 0.91))
save_figure(fig, "performance_heatmap")

"""
Run Summary:
Prints how many checks passed and where the files were saved.
"""
heading("VERIFICATION SUMMARY")
check_table = pd.DataFrame(checks)
print(f"  {int((check_table['Result'] == 'PASS').sum())} of {len(check_table)} checks passed.")
for _, row in check_table[check_table["Result"] != "PASS"].iterrows():
    print(f"  REVIEW -> {row['Check']} ({row['Detail']})")
print(f"\n  CSV files: {csv_folder}")
print(f"  Figures:   {figure_folder}")
print("  Alabama_Airlines_Simulation.py was run as written and was not changed.")
