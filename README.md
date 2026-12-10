# knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/3022167427-arch/knapsack-blitz-makefun/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/3022167427-arch/knapsack-blitz-makefun/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver for make.fun's "0/1 Knapsack Blitz: Fastest
Solver Wins" bounty. Python 3.13 standard library only. For each case it
picks the cheapest exact method for the case's shape:

- all usable items fit → sum of values;
- meet in the middle (Pareto-pruned halves) for small usable counts;
- DP over capacities or DP over values, both vectorized with
  `map(max/min, ...)` over plain lists;
- a Pareto-frontier DP as the always-exact fallback.

Items heavier than the capacity and zero-value items are dropped up front,
and among equal weights only the largest `floor(W/w)` values are kept (more
can never be taken). Every answer is the exact optimum.

## Run it

```sh
python3 main.py
```

The program reads the batch from the single file in `/input` (`<id>.in`) and
writes one answer per case to `/output/<id>.out`. For local testing,
`python3 main.py <input> <output>` uses explicit paths instead.

## Self-test results (2026-12-10)

- **Kit examples:** ex1-brief, ex2-brief, ex3-edges and p1-practice all
  reproduce the reference outputs exactly, in both argv mode and simulated
  `/input`→`/output` mode.
- **Brute-force cross-check:** 3,000 random small cases (including W=0,
  W=10^18, zero values, oversized weights) match exhaustive subset search
  with zero mismatches.
- **Hidden-test-shaped stress** (generated to the shapes and caps published
  in the bounty rules; local wall time, grader estimated at ~4.5×):

  | test shape | local | est. grader | cap |
  |---|---|---|---|
  | 1,500 small cases | 0.046s | 0.21s | 1.5s |
  | 3× 15,000 items, all fit | 0.092s | 0.41s | 1.5s |
  | N=20,000, 250 usable | 0.126s | 0.57s | 1.5s |
  | 40 mixed cases | 0.064s | 0.29s | 1.5s |
  | MITM N=26/28/30 | 0.119s | 0.53s | 1.6s |
  | N=150, W=8,000, correlated | 0.183s | 0.82s | 1.6s |
  | N=20,000, W=60 | 0.051s | 0.23s | 1.6s |
  | 20× N≈100, W≈650 | 0.213s | 0.96s | 1.6s |
  | 2× N=500, values 1–4 | 0.247s | 1.11s | 1.6s |

- **Determinism:** no randomness, no dict-order dependence in outputs; two
  runs write identical bytes.

## Known risks

- Timing rank depends on the grader's CPU speed relative to the local
  machine; the tightest shape (values 1–4, N=500) keeps roughly a 30%
  margin under the published cap at a 4.5× slowdown.
- Cases are guaranteed by the rules to meet one of four bounds (capacity
  DP, value DP, meet-in-the-middle, or all-fit); the frontier fallback
  keeps the solver exact even outside those bounds, at higher cost.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
