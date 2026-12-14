
## Milestone 4.3 — AI Verification of xv6 Scheduler Locking, `sched()`, and `forkret()`

### Prompt Evaluated
> "Explain how `p->lock` is acquired and released during a context switch in xv6-riscv, what invariants `sched()` checks, what happens on a child process's first run in `forkret()`, and which kernel function copies tickets during `fork`."

### Source-Tree Verification & Imprecise/Wrong Claims Caught (`kernel/proc.c`)

1. **Imprecise Claim 1 — "`scheduler()` acquires `p->lock` and `sched()` releases it across `swtch()`":**
   - **Why this is wrong/imprecise:** `sched()` never calls `release(&p->lock)`. Ownership of `p->lock` transfers *across* `swtch()` between two different execution contexts:
     - **Entering a process (`scheduler()` $\rightarrow$ process):** In `kernel/proc.c:501`, `scheduler()` calls `acquire(&p->lock)` before calling `swtch(&c->context, &p->context)` at `kernel/proc.c:515`. When the process resumes inside `sched()` at `kernel/proc.c:554` (`swtch(&p->context, &mycpu()->context)`), `sched()` returns to its caller (such as `yield()` at `kernel/proc.c:565`), which calls `release(&p->lock)` at `kernel/proc.c:566`.
     - **Leaving a process (process $\rightarrow$ `scheduler()`):** `yield()` acquires `p->lock` (`kernel/proc.c:563`), sets `p->state = RUNNABLE` (`kernel/proc.c:564`), and calls `sched()` (`kernel/proc.c:565`). Inside `sched()`, `swtch()` (`kernel/proc.c:554`) switches back to `scheduler()` right after line `515`, where `scheduler()` clears `c->proc = 0` (`kernel/proc.c:517`) and calls `release(&p->lock)` (`kernel/proc.c:518`).

2. **Imprecise Claim 2 — "On a newly forked child's first run, `swtch()` returns into `sched()` and `yield()` releases `p->lock`":**
   - **Verified source evidence:** On a child's first run, `allocproc()` sets its return address (`ra`) to `forkret`, so `swtch(&c->context, &p->context)` (`kernel/proc.c:515`) jumps directly to `forkret()` (`kernel/proc.c:572`) rather than returning into `sched()`. `forkret()` immediately calls `release(&p->lock)` at `kernel/proc.c:579` (with the explicit comment at line `578`: `// Still holding p->lock from scheduler.`), initializes the filesystem via `fsinit(ROOTDEV)` (`kernel/proc.c:585`) only on the first boot process (`first` atomic flag at lines `581–588`), and returns to user space via `usertrapret()`.

3. **Imprecise Claim 3 — "Tickets are inherited in `fork()` inside `kernel/proc.c`":**
   - **Verified source evidence:** Older xv6 documentation names the kernel function `fork()`, whereas this `xv6-riscv` tree defines `int kfork(void)` at `kernel/proc.c:272`, which allocates `np = allocproc()` (`kernel/proc.c:279`) and copies parent state and ticket counts (`np->tickets = p->tickets`) before releasing `np->lock`.

4. **Verified Claim — The Four Invariants Enforced by `sched()` (`kernel/proc.c:539–556`):**
   - `if (!holding(&p->lock)) panic("sched p->lock");` (`kernel/proc.c:544–545`) — caller must already hold `p->lock`.
   - `if (mycpu()->noff != 1) panic("sched locks");` (`kernel/proc.c:546–547`) — no other spinlocks may be held (`noff == 1` accounts solely for `p->lock`).
   - `if (p->state == RUNNING) panic("sched RUNNING");` (`kernel/proc.c:548–549`) — caller must have transitioned `p->state` away from `RUNNING` (`RUNNABLE`, `SLEEPING`, or `ZOMBIE`).
   - `if (intr_get()) panic("sched interruptible");` (`kernel/proc.c:550–551`) — device interrupts must be disabled while holding a spinlock.
