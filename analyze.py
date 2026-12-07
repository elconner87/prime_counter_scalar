"""
Combine the results of all runs, make the speedup table and plot,
and compare with Amdahl's Law. Run after all jobs finish:  python analyze.py

Written by Claude and modified by Eleanor Conner.
"""
import csv
import glob
import statistics

import matplotlib
matplotlib.use("Agg")              # save plots to a file; no screen needed
import matplotlib.pyplot as plt

N_SCALING = 50_000_000

# 1. Read every results/timing_*.csv file into one list of rows
runs = []
for path in glob.glob("results/timing_*.csv"):
    with open(path) as f:
        runs.extend(csv.DictReader(f))

# 2. Keep the scaling runs and group their total times by core count
times = {}                                   # {cores: [time, time, time]}
for r in runs:
    if int(r["N"]) == N_SCALING:
        cores = int(r["n_cores"])
        times.setdefault(cores, []).append(float(r["time_total_s"]))

# 3. Parallel fraction f from the 1-core runs: counting time / total time
serial = [r for r in runs if int(r["N"]) == N_SCALING and int(r["n_cores"]) == 1]
f = statistics.mean(float(r["time_count_s"]) / float(r["time_total_s"]) for r in serial)
print(f"Parallel fraction f = {f:.7f}, Amdahl max speedup = {1 / (1 - f):,.0f}")

# 4. Table: mean, spread, speedup, efficiency, Amdahl prediction
t1 = statistics.mean(times[1])
cores_list = sorted(times)
speedups, amdahl = [], []
print("cores  mean_s   std_s  speedup  efficiency  amdahl")
for p in cores_list:
    mean_t = statistics.mean(times[p])
    std_t = statistics.stdev(times[p])
    s = t1 / mean_t
    a = 1 / ((1 - f) + f / p)
    speedups.append(s)
    amdahl.append(a)
    print(f"{p:5d} {mean_t:7.1f} {std_t:7.2f} {s:8.2f} {s / p:11.3f} {a:7.2f}")

# 5. Problem size: 1-core time for each N
print("\nN, 1-core time (s), primes found")
for r in sorted(runs, key=lambda r: int(r["N"])):
    if int(r["n_cores"]) == 1:
        print(f"{int(r['N']):,}, {float(r['time_total_s']):.1f}, {int(r['prime_count']):,}")

# 6. Speedup plot: measured vs ideal vs Amdahl
plt.plot(cores_list, cores_list, "k--", label="Ideal (linear)")
plt.plot(cores_list, amdahl, "s-", label=f"Amdahl (f = {f:.5f})")
plt.plot(cores_list, speedups, "o-", label="Measured (mean of 3)")
plt.xlabel("Number of cores")
plt.ylabel("Speedup T(1) / T(p)")
plt.title("Counting primes below 50 million on Great Lakes")
plt.legend()
plt.grid(alpha=0.3)
plt.savefig("results/speedup.png", dpi=150)
print("\nSaved results/speedup.png")
