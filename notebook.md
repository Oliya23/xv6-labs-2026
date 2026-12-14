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