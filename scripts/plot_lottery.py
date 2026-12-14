import csv
import math
import matplotlib.pyplot as plt

rows = []
with open("data/lottery.csv", newline="") as f:
    for r in csv.DictReader(f):
        rows.append({
            "T": int(r["T"]),
            "tickets": int(r["tickets"]),
            "expected": float(r["expected_share"]),
            "observed": float(r["observed_share"]),
        })

Ts = sorted(set(r["T"] for r in rows))
ticket_groups = [10, 40, 60]
expected_map = {10: 10 / 110.0, 40: 40 / 110.0, 60: 60 / 110.0}
colors = {10: "#1f77b4", 40: "#ff7f0e", 60: "#2ca02c"}

# Plot 1: Observed vs Expected Share
fig, ax = plt.subplots(figsize=(7, 4.5))
for tkt in ticket_groups:
    means, stds = [], []
    for T in Ts:
        vals = [r["observed"] for r in rows if r["T"] == T and r["tickets"] == tkt]
        m = sum(vals) / len(vals)
        s = math.sqrt(sum((v - m) ** 2 for v in vals) / len(vals))
        means.append(m)
        stds.append(s)
    ax.errorbar(Ts, means, yerr=stds, marker="o", capsize=4, color=colors[tkt], label=f"Observed ({tkt} tickets)")
    ax.axhline(expected_map[tkt], linestyle="--", color=colors[tkt], alpha=0.6, label=f"Expected ({expected_map[tkt]*100:.2f}%)")

ax.set_xscale("log")
ax.set_xticks(Ts)
ax.set_xticklabels([str(t) for t in Ts])
ax.set_xlabel("Experiment Duration T (ticks)")
ax.set_ylabel("CPU Runtime Share")
ax.set_title("Lottery Scheduler: Observed vs. Expected CPU Share (10:40:60)")
ax.set_ylim(0, 0.75)
ax.grid(True, linestyle=":", alpha=0.6)
ax.legend(fontsize=8, ncol=2)
plt.tight_layout()
plt.savefig("plots/4_1_shares.png", dpi=200)
plt.close()

# Plot 2: Mean Absolute Error vs T
mean_errors = [
    sum(abs(r["observed"] - r["expected"]) for r in rows if r["T"] == T) / 9.0
    for T in Ts
]
c = mean_errors[0] * math.sqrt(Ts[0])
ref_T = [50, 100, 200, 400, 700, 1000]
ref_err = [c / math.sqrt(t) for t in ref_T]

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(Ts, mean_errors, marker="o", linewidth=2, color="#d62728", label="Measured Mean Absolute Error")
ax.plot(ref_T, ref_err, linestyle="--", color="#555555", label=r"Theoretical $c / \sqrt{T}$ Reference")
ax.set_xscale("log")
ax.set_xticks(Ts)
ax.set_xticklabels([str(t) for t in Ts])
ax.set_xlabel("Experiment Duration T (ticks)")
ax.set_ylabel("Mean Absolute Error |Observed - Expected|")
ax.set_title("Lottery Scheduler Convergence: Mean Absolute Error vs. Duration T")
ax.grid(True, linestyle=":", alpha=0.6)
ax.legend()
plt.tight_layout()
plt.savefig("plots/4_1_error.png", dpi=200)
plt.close()

print("Saved plots/4_1_shares.png and plots/4_1_error.png")
for T, err in zip(Ts, mean_errors):
    print(f"T={T:4d}: Mean Absolute Error = {err:.4f} ({err*100:.2f}%)")
