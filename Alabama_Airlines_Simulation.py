"""
Libraries:
"""
#import
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

# --- ADDED FOR PYCHARM (not in the original notebook) ---
# display() only exists inside Colab/Jupyter. Outside a notebook, print the full table instead.
try:
    get_ipython  # this name exists only inside Colab/Jupyter
    from IPython.display import display
except NameError:
    def display(obj):
        print(obj.to_string() if hasattr(obj, "to_string") else obj)
# --- END OF ADDITION ---

"""
Data:
"""
#Data from Textbook

#Table 13.15: Incoming Call Distribution (Time between calls, Current Demand)
current_call_values = np.array([1, 2, 3, 4, 5, 6])
current_call_probs = np.array([0.11, 0.21, 0.22, 0.20, 0.16, 0.10])

#Table 13.17: Incoming Call Distribution (Time between calls, Post-Campaign Demand)
post_call_values = np.array([1, 2, 3, 4, 5, 6])
post_call_probs = np.array([0.22, 0.25, 0.19, 0.15, 0.12, 0.07])

#Table 13.16: Service Time Distribution
service_values = np.array([1, 2, 3, 4, 5, 6, 7])
service_probs = np.array([0.20, 0.19, 0.18, 0.17, 0.13, 0.10, 0.03])

current_interrarival_times = np.sum(current_call_values * current_call_probs)
post_interarrival_times = np.sum(post_call_values * post_call_probs)
service_times = np.sum(service_values * service_probs)

#print(current_interrarival_times)
#print(post_interarrival_times)
#print(service_times)

print("*** Current State for 1 server ***")
print(f"Current interarrival times: {current_interrarival_times:.2f} min, converted to {60/current_interrarival_times:.2f} calls/hr")
print(f"Post-campaign interarrival times: {post_interarrival_times:.2f} min, converted to {60/post_interarrival_times:.2f} calls/hr")
print(f"Service times {service_times:.2f} min, converted to {60/service_times:.2f} calls/hr per server")
print(f"Traffic intensity for 1 server: {service_times/current_interrarival_times:.3f}")
print(f"Traffic intensity for 1 server post-campaign: {service_times/post_interarrival_times:.3f} (>1.0 = exceeds possible workload)")

"""
Simulation Controls:
"""
#total minutes to simulate (360 = 6 hour overnight window between midnight and 6 am - do not change)
shift_minutes = 360

#number of simulated 6 hour shifts (ok to change)
num_simulations = 1000

#random seed for reproducibility (do not change)
random_seed = 1234

"""
Model: 1 Server with Current Demand:
"""
rng = np.random.default_rng(random_seed)
#reset current records holding dataset
curr_1_records = []

for _ in range(num_simulations):
    #generate call arrival timestamps for the entire shift
    t = 0
    arrivals = []
    while True:
        t += rng.choice(current_call_values, p=current_call_probs)
        if t <= shift_minutes:
            arrivals.append(t)
        else:
            break

    n_calls = len(arrivals)
    services = rng.choice(service_values, size=n_calls, p=service_probs)

    #track when server 1 becomes free after each call
    server1_free = 0
    wait_times = np.zeros(n_calls)
    system_times = np.zeros(n_calls)

    for i in range(n_calls):
        arr = arrivals[i]
        srv = services[i]

        start_time = max(arr, server1_free)
        wait = start_time - arr
        end_time = start_time + srv

        server1_free = end_time
        wait_times[i] = wait
        system_times[i] = wait + srv

    actual_end = max(shift_minutes, server1_free)
    total_busy = np.sum(services)
    total_idle = actual_end - total_busy

    #append data from each run to the dataset
    curr_1_records.append({
        "calls_served": n_calls,
        "avg_wait": np.mean(wait_times),
        "max_wait": np.max(wait_times),
        "pct_immediate": np.mean(wait_times == 0) * 100.0,
        "pct_over_3min": np.mean(wait_times > 3.0) * 100.0,
        "pct_over_4min": np.mean(wait_times > 4.0) * 100.0,
        "avg_system_time": np.mean(system_times),
        "utilization_pct": (total_busy / actual_end) * 100.0,
        "idle_per_server": total_idle,
        "shift_clear_min": actual_end
    })

df_curr_1 = pd.DataFrame(curr_1_records)
df_curr_1.head(10)

"""
Model: 1 Server with Post-Campaign Demand:
"""
#same code as above but for the post-campaign probabilities
rng = np.random.default_rng(random_seed)
#reset post campaign records holding dataset
post_1_records = []

for _ in range(num_simulations):
    t = 0
    arrivals = []
    while True:
        t += rng.choice(post_call_values, p=post_call_probs)
        if t <= shift_minutes:
            arrivals.append(t)
        else:
            break

    n_calls = len(arrivals)
    services = rng.choice(service_values, size=n_calls, p=service_probs)

    server1_free = 0
    wait_times = np.zeros(n_calls)
    system_times = np.zeros(n_calls)

    for i in range(n_calls):
        arr = arrivals[i]
        srv = services[i]

        start_time = max(arr, server1_free)
        wait = start_time - arr
        end_time = start_time + srv

        server1_free = end_time
        wait_times[i] = wait
        system_times[i] = wait + srv

    actual_end = max(shift_minutes, server1_free)
    total_busy = np.sum(services)
    total_idle = actual_end - total_busy

    #append data from each run to the dataset
    post_1_records.append({
        "calls_served": n_calls,
        "avg_wait": np.mean(wait_times),
        "max_wait": np.max(wait_times),
        "pct_immediate": np.mean(wait_times == 0) * 100.0,
        "pct_over_3min": np.mean(wait_times > 3.0) * 100.0,
        "pct_over_4min": np.mean(wait_times > 4.0) * 100.0,
        "avg_system_time": np.mean(system_times),
        "utilization_pct": (total_busy / actual_end) * 100.0,
        "idle_per_server": total_idle,
        "shift_clear_min": actual_end
    })

df_post_1 = pd.DataFrame(post_1_records)
df_post_1.head(10)

"""
Compare Simulations for 1 Server:
"""
print(f"*** 1 Server Simulation for {num_simulations:,} shifts (Current -> Post-Campaign) ***")
print(f"Avg Calls / Shift: {df_curr_1['calls_served'].mean():.2f}  ->  {df_post_1['calls_served'].mean():.2f}")
print(f"Avg Wait Time: {df_curr_1['avg_wait'].mean():.2f} min  ->  {df_post_1['avg_wait'].mean():.2f} min")
print(f"Avg Max Wait: {df_curr_1['max_wait'].mean():.2f} min  ->  {df_post_1['max_wait'].mean():.2f} min")
print(f"% Immediate Service: {df_curr_1['pct_immediate'].mean():.1f}%  ->  {df_post_1['pct_immediate'].mean():.1f}%")
print(f"% Wait > 3 min: {df_curr_1['pct_over_3min'].mean():.2f}%  ->  {df_post_1['pct_over_3min'].mean():.2f}%")
print(f"% Wait > 4 min: {df_curr_1['pct_over_4min'].mean():.2f}%  ->  {df_post_1['pct_over_4min'].mean():.2f}%")
print(f"Avg System Time: {df_curr_1['avg_system_time'].mean():.2f} min  ->  {df_post_1['avg_system_time'].mean():.2f} min")
print(f"Server Utilization: {df_curr_1['utilization_pct'].mean():.1f}%  ->  {df_post_1['utilization_pct'].mean():.1f}%")
print(f"Idle Per Server: {df_curr_1['idle_per_server'].mean():.1f} min -> {df_post_1['idle_per_server'].mean():.1f} min")
print(f"Shift Clear Time: {df_curr_1['shift_clear_min'].mean():.1f} min  ->  {df_post_1['shift_clear_min'].mean():.1f} min")

"""
Model: 2 Servers with Current Demand:
"""
rng = np.random.default_rng(random_seed)
curr_2_records = []

for _ in range(num_simulations):
    t = 0
    arrivals = []
    while True:
        t += rng.choice(current_call_values, p=current_call_probs)
        if t <= shift_minutes:
            arrivals.append(t)
        else:
            break

    n_calls = len(arrivals)
    services = rng.choice(service_values, size=n_calls, p=service_probs)

    #track when each of the 2 servers becomes free
    server1_free = 0
    server2_free = 0
    wait_times = np.zeros(n_calls)
    system_times = np.zeros(n_calls)

    for i in range(n_calls):
        arr = arrivals[i]
        srv = services[i]

        #assign caller to whichever server is available earliest
        if server1_free <= server2_free:
            start_time = max(arr, server1_free)
            end_time = start_time + srv
            server1_free = end_time
        else:
            start_time = max(arr, server2_free)
            end_time = start_time + srv
            server2_free = end_time

        wait = start_time - arr
        wait_times[i] = wait
        system_times[i] = wait + srv

    actual_end = max(shift_minutes, server1_free, server2_free)
    total_available = 2 * actual_end
    total_busy = np.sum(services)
    total_idle = total_available - total_busy

    #append data from each run to the dataset
    curr_2_records.append({
        "calls_served": n_calls,
        "avg_wait": np.mean(wait_times),
        "max_wait": np.max(wait_times),
        "pct_immediate": np.mean(wait_times == 0) * 100.0,
        "pct_over_3min": np.mean(wait_times > 3.0) * 100.0,
        "pct_over_4min": np.mean(wait_times > 4.0) * 100.0,
        "avg_system_time": np.mean(system_times),
        "utilization_pct": (total_busy / total_available) * 100.0,
        "idle_per_server": total_idle / 2.0,
        "shift_clear_min": actual_end
    })

df_curr_2 = pd.DataFrame(curr_2_records)

"""
Model: 2 Servers with Post-Campaign Demand:
"""
rng = np.random.default_rng(random_seed)
post_2_records = []

for _ in range(num_simulations):
    t = 0
    arrivals = []
    while True:
        t += rng.choice(post_call_values, p=post_call_probs)
        if t <= shift_minutes:
            arrivals.append(t)
        else:
            break

    n_calls = len(arrivals)
    services = rng.choice(service_values, size=n_calls, p=service_probs)

    #track when each of the 2 servers becomes free
    server1_free = 0
    server2_free = 0
    wait_times = np.zeros(n_calls)
    system_times = np.zeros(n_calls)

    for i in range(n_calls):
        arr = arrivals[i]
        srv = services[i]

        #assign caller to whicever server is available earlist
        if server1_free <= server2_free:
            start_time = max(arr, server1_free)
            end_time = start_time + srv
            server1_free = end_time
        else:
            start_time = max(arr, server2_free)
            end_time = start_time + srv
            server2_free = end_time

        wait = start_time - arr
        wait_times[i] = wait
        system_times[i] = wait + srv

    actual_end = max(shift_minutes, server1_free, server2_free)
    total_available = 2 * actual_end
    total_busy = np.sum(services)
    total_idle = total_available - total_busy

    #append data from each run to the dataset
    post_2_records.append({
        "calls_served": n_calls,
        "avg_wait": np.mean(wait_times),
        "max_wait": np.max(wait_times),
        "pct_immediate": np.mean(wait_times == 0) * 100.0,
        "pct_over_3min": np.mean(wait_times > 3.0) * 100.0,
        "pct_over_4min": np.mean(wait_times > 4.0) * 100.0,
        "avg_system_time": np.mean(system_times),
        "utilization_pct": (total_busy / total_available) * 100.0,
        "idle_per_server": total_idle / 2.0,
        "shift_clear_min": actual_end
    })

df_post_2 = pd.DataFrame(post_2_records)

"""
Compare Simulations for 2 Servers:
"""
print(f"*** 2 Server Simulation for {num_simulations:,} shifts (Current -> Post-Campaign) ***")
print(f"Avg Calls / Shift: {df_curr_2['calls_served'].mean():.2f}  ->  {df_post_2['calls_served'].mean():.2f}")
print(f"Avg Wait Time: {df_curr_2['avg_wait'].mean():.2f} min  ->  {df_post_2['avg_wait'].mean():.2f} min")
print(f"Avg Max Wait: {df_curr_2['max_wait'].mean():.2f} min  ->  {df_post_2['max_wait'].mean():.2f} min")
print(f"% Immediate Service: {df_curr_2['pct_immediate'].mean():.1f}%  ->  {df_post_2['pct_immediate'].mean():.1f}%")
print(f"% Wait > 3 min: {df_curr_2['pct_over_3min'].mean():.2f}%  ->  {df_post_2['pct_over_3min'].mean():.2f}%")
print(f"% Wait > 4 min: {df_curr_2['pct_over_4min'].mean():.2f}%  ->  {df_post_2['pct_over_4min'].mean():.2f}%")
print(f"Avg System Time: {df_curr_2['avg_system_time'].mean():.2f} min  ->  {df_post_2['avg_system_time'].mean():.2f} min")
print(f"Server Utilization: {df_curr_2['utilization_pct'].mean():.1f}%  ->  {df_post_2['utilization_pct'].mean():.1f}%")
print(f"Idle Per Server: {df_curr_2['idle_per_server'].mean():.1f} min -> {df_post_2['idle_per_server'].mean():.1f} min")
print(f"Shift Clear Time: {df_curr_2['shift_clear_min'].mean():.1f} min  ->  {df_post_2['shift_clear_min'].mean():.1f} min")

"""
Compare Simulations for 1 and 2 Server Scenarios:
"""
#Current Demand - 1 Server
curr_1_mean = df_curr_1["avg_wait"].mean()

curr_1_summary = {
    "Scenario":  "Current Demand - 1 Server",
    "Avg Calls / Shift": round(df_curr_1["calls_served"].mean(), 2),
    "Avg Wait Time (min)": round(curr_1_mean, 2),
    "Avg Max Wait (min)": round(df_curr_1["max_wait"].mean(), 2),
    "% Immediate Service": round(df_curr_1["pct_immediate"].mean(), 1),
    "% Wait > 3 min": round(df_curr_1["pct_over_3min"].mean(), 2),
    "% Wait > 4 min": round(df_curr_1["pct_over_4min"].mean(), 2),
    "Avg Time in System (min)": round(df_curr_1["avg_system_time"].mean(), 2),
    "Server Utilization (%)": round(df_curr_1["utilization_pct"].mean(), 1),
    "Idle Time / Server (min)": round(df_curr_1["idle_per_server"].mean(), 1),
    "Shift Clear Time (min)": round(df_curr_1["shift_clear_min"].mean(), 1),
}

#Current Demand - 2 Servers
curr_2_mean = df_curr_2["avg_wait"].mean()

curr_2_summary = {
    "Scenario": "Current Demand - 2 Servers",
    "Avg Calls / Shift": round(df_curr_2["calls_served"].mean(), 2),
    "Avg Wait Time (min)": round(curr_2_mean, 2),
    "Avg Max Wait (min)": round(df_curr_2["max_wait"].mean(), 2),
    "% Immediate Service": round(df_curr_2["pct_immediate"].mean(), 1),
    "% Wait > 3 min": round(df_curr_2["pct_over_3min"].mean(), 2),
    "% Wait > 4 min": round(df_curr_2["pct_over_4min"].mean(), 2),
    "Avg Time in System (min)": round(df_curr_2["avg_system_time"].mean(), 2),
    "Server Utilization (%)": round(df_curr_2["utilization_pct"].mean(), 1),
    "Idle Time / Server (min)": round(df_curr_2["idle_per_server"].mean(), 1),
    "Shift Clear Time (min)": round(df_curr_2["shift_clear_min"].mean(), 1),
}

#Post-Campaign - 1 Server
post_1_mean = df_post_1["avg_wait"].mean()

post_1_summary = {
    "Scenario": "Post-Campaign - 1 Server",
    "Avg Calls / Shift": round(df_post_1["calls_served"].mean(), 2),
    "Avg Wait Time (min)": round(post_1_mean, 2),
    "Avg Max Wait (min)": round(df_post_1["max_wait"].mean(), 2),
    "% Immediate Service": round(df_post_1["pct_immediate"].mean(), 1),
    "% Wait > 3 min": round(df_post_1["pct_over_3min"].mean(), 2),
    "% Wait > 4 min": round(df_post_1["pct_over_4min"].mean(), 2),
    "Avg Time in System (min)": round(df_post_1["avg_system_time"].mean(), 2),
    "Server Utilization (%)": round(df_post_1["utilization_pct"].mean(), 1),
    "Idle Time / Server (min)": round(df_post_1["idle_per_server"].mean(), 1),
    "Shift Clear Time (min)": round(df_post_1["shift_clear_min"].mean(), 1),
}

#Post-Campaign - 2 Servers
post_2_mean = df_post_2["avg_wait"].mean()

post_2_summary = {
    "Scenario": "Post-Campaign - 2 Servers",
    "Avg Calls / Shift": round(df_post_2["calls_served"].mean(), 2),
    "Avg Wait Time (min)": round(post_2_mean, 2),
    "Avg Max Wait (min)": round(df_post_2["max_wait"].mean(), 2),
    "% Immediate Service": round(df_post_2["pct_immediate"].mean(), 1),
    "% Wait > 3 min": round(df_post_2["pct_over_3min"].mean(), 2),
    "% Wait > 4 min": round(df_post_2["pct_over_4min"].mean(), 2),
    "Avg Time in System (min)": round(df_post_2["avg_system_time"].mean(), 2),
    "Server Utilization (%)": round(df_post_2["utilization_pct"].mean(), 1),
    "Idle Time / Server (min)": round(df_post_2["idle_per_server"].mean(), 1),
    "Shift Clear Time (min)": round(df_post_2["shift_clear_min"].mean(), 1),
}

#dataframe of all 4 scenarios combined
results_df = pd.DataFrame([
    curr_1_summary,
    curr_2_summary,
    post_1_summary,
    post_2_summary
]).set_index("Scenario")

print(f"*** Compare all scenarios for {num_simulations:,} simulated shifts ***")
display(results_df.T)

"""
Simple Summary Graphs:
"""
demand_labels = ["Current Demand", "Post-Campaign Demand"]
x = np.arange(len(demand_labels))
bar_width = 0.35

wait_1_server  = [curr_1_summary["Avg Wait Time (min)"], post_1_summary["Avg Wait Time (min)"]]
wait_2_servers = [curr_2_summary["Avg Wait Time (min)"], post_2_summary["Avg Wait Time (min)"]]

fig, ax = plt.subplots(figsize=(9, 5.5))

bars_1 = ax.bar(x - bar_width/2, wait_1_server,  width=bar_width, label="1 Server",  color="#d9534f", edgecolor="black")
bars_2 = ax.bar(x + bar_width/2, wait_2_servers, width=bar_width, label="2 Servers", color="#2b6cb0", edgecolor="black")

# Shaded 3-4 minute hold-time ceiling
ax.axhspan(3, 4, color="gold", alpha=0.35, label="Target Hold Limit (3–4 min)")

ax.set_xticks(x)
ax.set_xticklabels(demand_labels, fontsize=11, fontweight="bold")
ax.set_ylabel("Average Wait Time (Minutes)", fontsize=11)
ax.set_title(f"Average Customer Wait Time ({num_simulations:,} Simulated Shifts)", fontsize=13, fontweight="bold")
ax.set_ylim(0, max(wait_1_server) * 1.18)
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.legend(loc="upper left")

for bar in bars_1:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 0.5, f"{h:.2f} min", ha="center", fontweight="bold")

for bar in bars_2:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 0.5, f"{h:.2f} min", ha="center", fontweight="bold")

plt.tight_layout()
plt.show()

scenario_labels = [
    "Current\n(1 Server)",
    "Current\n(2 Servers)",
    "Post-Campaign\n(1 Server)",
    "Post-Campaign\n(2 Servers)"
]
x = np.arange(len(scenario_labels))
bar_width = 0.35

pct_immediate = [
    curr_1_summary["% Immediate Service"],
    curr_2_summary["% Immediate Service"],
    post_1_summary["% Immediate Service"],
    post_2_summary["% Immediate Service"]
]

pct_over_4 = [
    curr_1_summary["% Wait > 4 min"],
    curr_2_summary["% Wait > 4 min"],
    post_1_summary["% Wait > 4 min"],
    post_2_summary["% Wait > 4 min"]
]

fig, ax = plt.subplots(figsize=(10, 5.5))

bars_imm = ax.bar(x - bar_width/2, pct_immediate, width=bar_width, label="Answered Immediately (0 min wait)", color="#5cb85c", edgecolor="black")
bars_ov4 = ax.bar(x + bar_width/2, pct_over_4, width=bar_width, label="Exceeded 4-Min Hold Limit", color="#d9534f", edgecolor="black")

ax.set_xticks(x)
ax.set_xticklabels(scenario_labels, fontsize=10, fontweight="bold")
ax.set_ylabel("Percentage of Callers (%)", fontsize=11)
ax.set_title(f"Customer Service by Scenario ({num_simulations:,} Simulated Shifts)", fontsize=13, fontweight="bold")
ax.set_ylim(0, 112)
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.legend(loc="upper center", ncol=2)

for bar in bars_imm:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{h:.1f}%", ha="center", fontweight="bold", fontsize=9.5)

for bar in bars_ov4:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{h:.1f}%", ha="center", fontweight="bold", fontsize=9.5)

plt.tight_layout()
plt.savefig("chart2_customer_experience.png", dpi=300)
plt.show()

scenario_labels = [
    "Current\n(1 Server)",
    "Current\n(2 Servers)",
    "Post-Campaign\n(1 Server)",
    "Post-Campaign\n(2 Servers)"
]

util_values = [
    curr_1_summary["Server Utilization (%)"],
    curr_2_summary["Server Utilization (%)"],
    post_1_summary["Server Utilization (%)"],
    post_2_summary["Server Utilization (%)"]
]

bar_colors = ["#d9534f", "#5cb85c", "#a94442", "#2b6cb0"]

fig, ax = plt.subplots(figsize=(9.5, 5.5))

bars_util = ax.bar(scenario_labels, util_values, width=0.55, color=bar_colors, edgecolor="black")
ax.axhline(80, color="gray", linestyle="--", linewidth=1.3, label="High Utilization Target (80%)")

ax.set_title(f"Operator Phone Utilization by Scenario ({num_simulations:,} Simulated Shifts)", fontsize=13, fontweight="bold")
ax.set_ylabel("Utilization (%)", fontsize=11)
ax.set_ylim(0, 112)
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.legend(loc="lower right")

for bar in bars_util:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 1.8, f"{h:.1f}%", ha="center", fontweight="bold")

plt.tight_layout()
plt.show()

scenario_labels = [
    "Current\n(1 Server)",
    "Current\n(2 Servers)",
    "Post-Campaign\n(1 Server)",
    "Post-Campaign\n(2 Servers)"
]

idle_values = [
    curr_1_summary["Idle Time / Server (min)"],
    curr_2_summary["Idle Time / Server (min)"],
    post_1_summary["Idle Time / Server (min)"],
    post_2_summary["Idle Time / Server (min)"]
]

bar_colors = ["#d9534f", "#5cb85c", "#a94442", "#2b6cb0"]

fig, ax = plt.subplots(figsize=(9.5, 5.5))

bars_idle = ax.bar(scenario_labels, idle_values, width=0.55, color=bar_colors, edgecolor="black")

ax.set_title(f"Average Idle Time per Server ({num_simulations:,} Simulated Shifts)", fontsize=13, fontweight="bold")
ax.set_ylabel("Idle Minutes per 6-Hour Shift", fontsize=11)
ax.set_ylim(0, max(idle_values) * 1.18)
ax.grid(axis="y", linestyle="--", alpha=0.4)

for bar in bars_idle:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 3.5, f"{h:.1f} min", ha="center", fontweight="bold")

plt.tight_layout()
plt.show()

shift_numbers = range(1, num_simulations + 1)

fig, ax = plt.subplots(figsize=(9.5, 5.5))

ax.plot(shift_numbers, df_curr_1["avg_wait"].expanding().mean(), color="#d9534f", linewidth=1.8, label="Current (1 Server)")
ax.plot(shift_numbers, df_post_1["avg_wait"].expanding().mean(), color="#8b0000", linewidth=1.8, linestyle="--", label="Post-Campaign (1 Server)")

ax.set_title(f"Monte Carlo Convergence: Running Mean Wait Time ({num_simulations:,} Simulated Shifts)", fontsize=13, fontweight="bold")
ax.set_xlabel("Number of Simulated Shifts", fontsize=11)
ax.set_ylabel("Running Average Wait Time (Minutes)", fontsize=11)
ax.grid(alpha=0.35)
ax.legend()

plt.tight_layout()
plt.show()

shift_numbers = range(1, num_simulations + 1)

fig, ax = plt.subplots(figsize=(9.5, 5.5))

ax.plot(shift_numbers, df_curr_2["avg_wait"].expanding().mean(), color="#5cb85c", linewidth=1.8, label="Current (2 Servers)")
ax.plot(shift_numbers, df_post_2["avg_wait"].expanding().mean(), color="#2b6cb0", linewidth=1.8, linestyle="--", label="Post-Campaign (2 Servers)")

ax.set_title(f"Monte Carlo Convergence: Running Mean Wait Time ({num_simulations:,} Simulated Shifts)", fontsize=13, fontweight="bold")
ax.set_xlabel("Number of Simulated Shifts", fontsize=11)
ax.set_ylabel("Running Average Wait Time (Minutes)", fontsize=11)
ax.grid(alpha=0.35)
ax.legend()

plt.tight_layout()
plt.show()


