## Entry 2 — Milestone 2 Baseline

### Predictions (before experiments)

**Scenario 1: CPUS=1, three spin**

Three CPU-bound processes compete for one CPU. I predict that they will receive approximately equal CPU time, around 33% each.

**Scenario 2: CPUS=1, two spin + one iobound**

The two spin processes should receive most of the CPU time, approximately splitting the available CPU time between themselves. The iobound process should receive a smaller share because it voluntarily sleeps using pause(1).

**Scenario 3: CPUS=3, three spin**

Three CPUs are available for three CPU-bound processes. I predict that each spin process can run on a separate CPU and accumulate approximately T runtime ticks.

**Scenario 4: CPUS=3, two spin + one iobound**

Each spin process should receive approximately T runtime ticks because separate CPUs are available. The iobound process should receive relatively little CPU time because it repeatedly sleeps.

### Scheduler explanation

xv6's scheduler scans the process table and selects RUNNABLE processes in round-robin order. A spin process continuously consumes CPU and is preempted by timer interrupts. An iobound process voluntarily sleeps using pause(1), so it spends most of its time sleeping and competes for CPU only briefly after waking up.

### Timer accounting

rticks is incremented when a timer interrupt causes a running process to yield. It is tracked per process rather than calculated using ticks_now - ticks_at_schedule because clockintr() increments the global ticks variable only on CPU 0. Using the global tick difference would therefore undercount runtime on a multiprocessor system such as CPUS=3.

### Measurements

## Entry 2: Baseline scheduler experiment

### Predictions (before experiments)
- **CPUS=1, three `spin` (`spin spin spin`):** Each CPU-bound process will receive roughly 33% of the CPU time (~167 ticks each).
- **CPUS=1, two `spin` + one `iobound` (`spin spin iobound`):** The two `spin` processes will split almost all CPU time (~250 ticks each), while `iobound` will get very few runtime ticks because it voluntarily sleeps (`pause(1)`).
- **CPUS=3, three `spin` (`spin spin spin`):** With three CPUs available, each `spin` process will run concurrently on its own CPU and accumulate roughly `T` (~500) runtime ticks.
- **CPUS=3, two `spin` + one `iobound` (`spin spin iobound`):** Each `spin` process will accumulate roughly `T` (~500) runtime ticks on its own CPU, while `iobound` will accumulate minimal runtime ticks.

### Actual measurements

| Scenario | CPUs | Process | PID | RTICKS | NSCHED |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `spin_spin_spin` | 1 | `spin` 1 | 5 | 167 | 172 |
| `spin_spin_spin` | 1 | `spin` 2 | 6 | 167 | 168 |
| `spin_spin_spin` | 1 | `spin` 3 | 7 | 167 | 168 |
| `spin_spin_iobound` | 1 | `spin` 1 | 12 | 250 | 250 |
| `spin_spin_iobound` | 1 | `spin` 2 | 13 | 250 | 250 |
| `spin_spin_iobound` | 1 | `iobound` | 14 | 0 | 250 |
| `spin_spin_spin` | 3 | `spin` 1 | 4 | 499 | 503 |
| `spin_spin_spin` | 3 | `spin` 2 | 5 | 500 | 502 |
| `spin_spin_spin` | 3 | `spin` 3 | 6 | 500 | 502 |
| `spin_spin_iobound` | 3 | `spin` 1 | 8 | 531 | 532 |
| `spin_spin_iobound` | 3 | `spin` 2 | 9 | 530 | 531 |
| `spin_spin_iobound` | 3 | `iobound` | 10 | 2 | 509 |

### Prediction vs. observation & analysis

- **Three-process `CPUS=3` concurrency (`spin:10 spin:20 spin:30`):** With 3 CPU-bound processes across 3 cores, each process claimed a dedicated CPU (`500`, `501`, and `500` `rticks`), showing that lottery ticket ratios govern scheduling only when runnable demand exceeds available cores. Similarly, in `spin:10 spin:30 iobound:20` on `CPUS=3`, the two `spin` processes ran concurrently (`631` and `665` `rticks`) while `iobound` logged `506` `nsched` dispatches and `0` `rticks`.
- **Invalid ticket validation:** Passing `spin:0` (`schedtest 100 spin:0`) cleanly printed `Invalid tickets: 0` and rejected the invalid ticket count without entering the scheduler or panicking the kernel.
- **CPUS=1 behavior:** With three `spin` processes, all three received exactly `167` `rticks` (~33.3% each) and ~168–172 `nsched` events, confirming fair round-robin sharing on a single core. With two `spin` and one `iobound`, the two `spin` processes split the runtime (`250` `rticks` each), while `iobound` had `0` `rticks` despite `250` `nsched` events.
- **CPUS=3 behavior:** With three cores available, all three `spin` processes ran simultaneously without competing for a single core, each reaching ~`500` `rticks` (`499`, `500`, `500`). In the `spin_spin_iobound` run, the two `spin` processes each ran continuously on dedicated cores (`531` and `530` `rticks`), while `iobound` accumulated only `2` `rticks` across `509` `nsched` dispatches.
- **Round-robin `iobound` behavior:** `scheduler()` scans the process table and selects the next `RUNNABLE` process in round-robin order. Because `iobound` voluntarily sleeps (`pause(1)`) right after waking, it gets scheduled frequently (`nsched` increments on every dispatch) but yields the CPU almost immediately before a timer interrupt fires—keeping `rticks` near zero while `spin` processes run continuously until preempted by timer interrupts.
- **Timer accounting note:** `rticks` is incremented per process when a timer interrupt catches it actively running, rather than computing `ticks_now - ticks_at_schedule`. In xv6, only CPU 0 increments the global `ticks` counter inside `clockintr()`, so using a global tick difference would miscount runtime across multiple cores on `CPUS=3`.

#entry 3
| Lottery | 3 | `spin:10 spin:20 spin:30` | `spin` | 7 | 10 | 500 | 500 |
| Lottery | 3 | `spin:10 spin:20 spin:30` | `spin` | 8 | 20 | 501 | 504 |
| Lottery | 3 | `spin:10 spin:20 spin:30` | `spin` | 9 | 30 | 500 | 502 |
| Lottery | 3 | `spin:10 spin:30 iobound:20` | `spin` | 11 | 10 | 631 | 632 |
| Lottery | 3 | `spin:10 spin:30 iobound:20` | `spin` | 12 | 30 | 665 | 668 |
| Lottery | 3 | `spin:10 spin:30 iobound:20` | `iobound` | 13 | 20 | 0 | 506 |

## Milestone 4.1 — CPUS=1 predictions

Ticket allocation: 10:20:40
Expected runtime shares:
- 10 tickets: 1/7 = 14.29%
- 20 tickets: 2/7 = 28.57%
- 40 tickets: 4/7 = 57.14%

Prediction:
At T=50, random variation should be relatively noticeable.
At T=200, observed shares should move closer to expected shares.
At T=1000, observed shares should generally be closer still.
Absolute error should decrease approximately with 1/sqrt(T).

## Milestone 4.2 — CPUS=3 predictions

With three continuously runnable spinning processes and three CPUs,
each process should be able to run concurrently.

Prediction:
Each process should receive approximately one-third of total runtime,
regardless of its ticket count. This differs from CPUS=1 because
there is no persistent competition among these three processes for
a single CPU.

### Milestone 4.1 — Results & Findings (`10:40:60`, `CPUS=1`)

#### Summary of Observed Shares & Error Across Durations ($T \in \{50, 200, 1000\}$)

| Duration ($T$) | Tickets | Expected Share | Trial 1 Share | Trial 2 Share | Trial 3 Share | Mean Observed Share | Mean Absolute Error |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **50** | 10 | 9.09% | 10.00% (`7/70`) | 6.90% (`4/58`) | 3.51% (`2/57`) | **6.80%** | **2.90%** |
| **50** | 40 | 36.36% | 30.00% (`21/70`) | 31.03% (`18/58`) | 35.09% (`20/57`) | **32.04%** | **4.32%** |
| **50** | 60 | 54.55% | 60.00% (`42/70`) | 62.07% (`36/58`) | 61.40% (`35/57`) | **61.16%** | **6.61%** |
| **200** | 10 | 9.09% | 9.61% (`22/229`) | 12.08% (`25/207`) | 9.71% (`20/206`) | **10.47%** | **1.38%** |
| **200** | 40 | 36.36% | 37.99% (`87/229`) | 36.71% (`76/207`) | 38.35% (`79/206`) | **37.68%** | **1.32%** |
| **200** | 60 | 54.55% | 52.40% (`120/229`) | 51.21% (`106/207`) | 51.94% (`107/206`) | **51.85%** | **2.70%** |
| **1000** | 10 | 9.09% | 8.25% (`83/1006`) | 8.43% (`85/1008`) | 10.00% (`100/1000`) | **8.89%** | **0.80%** |
| **1000** | 40 | 36.36% | 36.18% (`364/1006`) | 38.69% (`390/1008`) | 34.30% (`343/1000`) | **36.39%** | **1.52%** |
| **1000** | 60 | 54.55% | 55.57% (`559/1006`) | 52.88% (`533/1008`) | 55.70% (`557/1000`) | **54.72%** | **1.28%** |

#### Key Conclusions
1. **Proportional CPU Allocation:** Across all 9 trials, the lottery scheduler consistently allocated CPU runtime in proportion to process ticket counts (`10 : 40 : 60`, expected `9.09% : 36.36% : 54.55%`). At $T = 1000$, the three-trial average shares reached **8.89%**, **36.39%**, and **54.72%**—within `0.36` percentage points of theoretical expectations.
2. **Convergence with Increasing Duration ($T$):** Overall mean absolute error across all processes decreased substantially as $T$ increased:
   - **$T = 50$:** `0.0461` (`4.61%` mean absolute error) — small sample sizes exhibit noticeable trial-to-trial variance (e.g., `spin:10` ranged from `3.51%` to `10.00%`).
   - **$T = 200$:** `0.0180` (`1.80%` mean absolute error) — a ~61% error reduction compared to $T = 50$.
   - **$T = 1000$:** `0.0120` (`1.20%` mean absolute error) — a ~74% error reduction compared to $T = 50$, with tight clustering around the expected horizontal reference lines in `plots/4_1_shares.png`.
3. **Comparison to Theoretical $O(1/\sqrt{T})$ Scaling:** As shown in `plots/4_1_error.png`, the measured mean absolute error closely tracks the theoretical $c/\sqrt{T}$ decay curve (`4.61%` $\rightarrow$ `1.80%` $\rightarrow$ `1.20%` vs. theoretical `4.61%` $\rightarrow$ `2.31%` $\rightarrow$ `1.03%`), confirming that sampling variance diminishes inversely with $\sqrt{T}$ as the number of lottery draws grows.
4. **Methodology Note:** An initial $T = 1000$ run (`PID 28–34`) accidentally launched two concurrent `schedtest 1000` instances due to multi-line terminal paste and was excluded from the 27-observation dataset in favor of three isolated, single-instance $T = 1000$ runs (`PID 36–38`, `40–42`, and `44–46`).

## Milestone 4.1 — Lottery Scheduler Proportionality & Convergence (`10:40:60`, `CPUS=1`)

### Ticket Calculation
- **Student ID:** `31539` ($K = 39$)
- **Ticket counts:**
  - $a = 10$
  - $b = 10 \times (1 + 39 \bmod 4) = 10 \times (1 + 3) = 40$
  - $c = 10 \times (2 + 39 \bmod 7) = 10 \times (2 + 4) = 60$
- **Total tickets:** $10 + 40 + 60 = 110$
- **Expected CPU shares:**
  - Process A (`10` tickets): $10 / 110 = 9.09\%$
  - Process B (`40` tickets): $40 / 110 = 36.36\%$
  - Process C (`60` tickets): $60 / 110 = 54.55\%$

### Summary of Observed Shares & Error Across Durations ($T \in \{50, 200, 1000\}$)

| Duration ($T$) | Tickets | Expected Share | Trial 1 Share | Trial 2 Share | Trial 3 Share | Mean Observed Share | Mean Absolute Error |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **50** | 10 | 9.09% | 10.00% (`7/70`) | 6.90% (`4/58`) | 3.51% (`2/57`) | **6.80%** | **2.90%** |
| **50** | 40 | 36.36% | 30.00% (`21/70`) | 31.03% (`18/58`) | 35.09% (`20/57`) | **32.04%** | **4.32%** |
| **50** | 60 | 54.55% | 60.00% (`42/70`) | 62.07% (`36/58`) | 61.40% (`35/57`) | **61.16%** | **6.61%** |
| **200** | 10 | 9.09% | 9.61% (`22/229`) | 12.08% (`25/207`) | 9.71% (`20/206`) | **10.47%** | **1.38%** |
| **200** | 40 | 36.36% | 37.99% (`87/229`) | 36.71% (`76/207`) | 38.35% (`79/206`) | **37.68%** | **1.32%** |
| **200** | 60 | 54.55% | 52.40% (`120/229`) | 51.21% (`106/207`) | 51.94% (`107/206`) | **51.85%** | **2.70%** |
| **1000** | 10 | 9.09% | 8.25% (`83/1006`) | 8.43% (`85/1008`) | 10.00% (`100/1000`) | **8.89%** | **0.80%** |
| **1000** | 40 | 36.36% | 36.18% (`364/1006`) | 38.69% (`390/1008`) | 34.30% (`343/1000`) | **36.39%** | **1.52%** |
| **1000** | 60 | 54.55% | 55.57% (`559/1006`) | 52.88% (`533/1008`) | 55.70% (`557/1000`) | **54.72%** | **1.28%** |

### Key Conclusions & Analysis
1. **Proportional CPU Allocation:** Across all 9 trials (27 observations in `data/lottery.csv`), the lottery scheduler allocated CPU runtime proportionally to each process's ticket count (`10 : 40 : 60`, expected `9.09% : 36.36% : 54.55%`). At $T = 1000$, the three-trial average shares reached **8.89%**, **36.39%**, and **54.72%**—within `0.36` percentage points of theoretical expectations (`plots/4_1_shares.png`).
2. **Convergence with Increasing Duration ($T$):** Overall mean absolute error across all processes decreased monotonically as $T$ grew:
   - **$T = 50$:** `0.0461` (`4.61%` mean absolute error) — small sample sizes exhibit higher trial-to-trial variance (`spin:10` ranged from `3.51%` to `10.00%`).
   - **$T = 200$:** `0.0180` (`1.80%` mean absolute error) — a ~61% error reduction relative to $T = 50$.
   - **$T = 1000$:** `0.0120` (`1.20%` mean absolute error) — a ~74% error reduction relative to $T = 50$.
3. **Comparison to Theoretical $O(1/\sqrt{T})$ Scaling:** As plotted in `plots/4_1_error.png`, the measured mean absolute error closely tracks the theoretical $c/\sqrt{T}$ decay curve (`4.61%` $\rightarrow$ `1.80%` $\rightarrow$ `1.20%`), confirming that probabilistic sampling variance diminishes inversely with $\sqrt{T}$ as the number of scheduling draws increases.
4. **Data Hygiene Note:** An initial $T = 1000$ run (`PID 28–34`) accidentally launched two concurrent `schedtest 1000` instances due to multi-line terminal input and was excluded in favor of three isolated, single-instance $T = 1000$ runs (`PID 36–38`, `40–42`, and `44–46`).
