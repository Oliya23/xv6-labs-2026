import csv
import re
import sys
from pathlib import Path
from collections import defaultdict

import matplotlib.pyplot as plt

ROW = re.compile(
    r"^\s*(\d+)\s+(spin)\s+(\d+)\s+(\d+)\s+(\d+)\s*$"
)
CMD = re.compile(r"schedtest\s+(\d+)\s+spin:10\s+spin:20\s+spin:40")

def parse_log(filename, output_csv):
    lines = Path(filename).read_text(errors="replace").splitlines()
    trials = []
    current_t = None
    i = 0

    while i < len(lines):
        command = CMD.search(lines[i])
        if command:
            current_t = int(command.group(1))

        if "PID" in lines[i] and "TICKETS" in lines[i] and "RTICKS" in lines[i]:
            rows = []
            j = i + 1

            while j < len(lines) and len(rows) < 3:
                match = ROW.match(lines[j])
                if match:
                    pid, name, tickets, rticks, nsched = match.groups()
                    rows.append({
                        "pid": int(pid),
                        "name": name,
                        "tickets": int(tickets),
                        "rticks": int(rticks),
                        "nsched": int(nsched),
                    })
                j += 1

            if len(rows) == 3 and current_t is not None:
                trials.append((current_t, rows))
            i = j
        else:
            i += 1

    if len(trials) != 9:
        raise SystemExit(
            f"{filename}: expected 9 complete trials, found {len(trials)}. "
            "Check that the QEMU log captured the commands and output."
        )

    output = []
    for trial_number, (t, rows) in enumerate(trials, 1):
        total_tickets = sum(r["tickets"] for r in rows)
        total_rticks = sum(r["rticks"] for r in rows)

        if total_rticks == 0:
            raise SystemExit(f"Trial {trial_number}: total rticks is zero")

        for r in rows:
            expected = r["tickets"] / total_tickets
            observed = r["rticks"] / total_rticks
            output.append({
                "trial": trial_number,
                "T": t,
                **r,
                "expected_share": expected,
                "observed_share": observed,
            })

    with open(output_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=output[0].keys())
        writer.writeheader()
        writer.writerows(output)

    print(f"{output_csv}: {len(output)} rows from 9 trials")
    return output

cpus1 = parse_log("run4_1.log", "data/lottery.csv")
cpus3 = parse_log("run4_2_cpus3.log", "data/lottery_cpus3.csv")

# Plot 1: observed mean shares and expected shares.
groups = defaultdict(list)
for r in cpus1:
    groups[(r["T"], r["tickets"])].append(r["observed_share"])

tickets = [10, 20, 40]
expected = {10: 1/7, 20: 2/7, 40: 4/7}
fig, ax = plt.subplots()

for ticket in tickets:
    xs = [50, 200, 1000]
    means = [sum(groups[(t, ticket)]) / len(groups[(t, ticket)]) for t in xs]
    mins = [min(groups[(t, ticket)]) for t in xs]
    maxs = [max(groups[(t, ticket)]) for t in xs]
    lower = [m - lo for m, lo in zip(means, mins)]
    upper = [hi - m for m, hi in zip(means, maxs)]

    ax.errorbar(
        xs, means, yerr=[lower, upper],
        marker="o", capsize=4, label=f"{ticket} tickets observed"
    )
    ax.axhline(
        expected[ticket], linestyle="--", alpha=0.6,
        label=f"{ticket} tickets expected ({expected[ticket]:.3f})"
    )

ax.set_xscale("log")
ax.set_xticks([50, 200, 1000])
ax.set_xticklabels(["50", "200", "1000"])
ax.set_xlabel("Experiment duration T (ticks)")
ax.set_ylabel("Runtime share")
ax.set_title("Lottery Scheduler: Observed vs Expected Shares (CPUS=1)")
ax.legend(fontsize="small")
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig("plots/4_1_shares.png", dpi=200)
fig.savefig("plots/4_1_shares.pdf")
plt.close(fig)

# Plot 2: mean absolute error and 1/sqrt(T) reference.
errors = defaultdict(list)
for r in cpus1:
    errors[r["T"]].append(
        abs(r["observed_share"] - r["expected_share"])
    )

Ts = [50, 200, 1000]
mean_errors = [sum(errors[t]) / len(errors[t]) for t in Ts]
reference = [
    mean_errors[0] * (Ts[0] / t) ** 0.5 for t in Ts
]

fig, ax = plt.subplots()
ax.plot(Ts, mean_errors, marker="o", label="Measured mean absolute error")
ax.plot(Ts, reference, linestyle="--", marker="s",
        label="Reference: c / sqrt(T)")
ax.set_xscale("log")
ax.set_xticks(Ts)
ax.set_xticklabels([str(t) for t in Ts])
ax.set_xlabel("Experiment duration T (ticks)")
ax.set_ylabel("Mean absolute share error")
ax.set_title("Lottery Scheduler: Error vs Experiment Duration (CPUS=1)")
ax.legend()
ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig("plots/4_1_error.png", dpi=200)
fig.savefig("plots/4_1_error.pdf")
plt.close(fig)

print("Created plots/4_1_shares.png and plots/4_1_shares.pdf")
print("Created plots/4_1_error.png and plots/4_1_error.pdf")

# CPUS=3 summary.
print("\nCPUS=3 mean runtime shares:")
for ticket in tickets:
    values = [r["observed_share"] for r in cpus3 if r["tickets"] == ticket]
    print(f"{ticket} tickets: {sum(values)/len(values):.4f}")
