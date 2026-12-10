# Knapsack Blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/adheyusuf230801-ship-it/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-codex/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/adheyusuf230801-ship-it/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313-codex/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

This entry competes in the [Knapsack Blitz bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

Exact 0/1 knapsack in pure Python 3.13, using only the standard library.

- Remove overweight and zero-value items; return the total value immediately when everything fits.
- For small capacity, discard excess items of each weight and use capacity DP with a growing reachable range.
- For small total value, use minimum-weight value DP.
- For at most 30 items with large dimensions, use meet-in-the-middle with Pareto-pruned halves and a linear join.

Before DP on larger cases, a feasible greedy solution and an integer fractional-knapsack dual bound certify items that must be selected or excluded. Floating-point ratios only choose an ordering; every exclusion and inclusion uses exact integer inequalities. The smaller remaining DP dimension is chosen automatically. If bounding fixes nothing, the promised bounds still limit the work.

Run `python3.13 main.py`. Input/output discovery tries these locations in order:

1. `KNAP_IN` / `KNAP_OUT` file paths.
2. `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` directories.
3. `/input/<id>.in` / `/output/<id>.out`.
4. `./input/<id>.in` / `./output/<id>.out`.

Missing or inaccessible locations fall through to the next option. Output directories are created when needed. `KNAP_OUT`, when set, overrides the output filename for any input location. If only `KNAP_IN` is set, the output directory defaults to `MAKEFUN_OUTPUT_DIR` or `/output`; if only `MAKEFUN_INPUT_DIR` is set, it defaults to `./output`. The normal server path uses one directory listing. Each output line is one case's exact optimum; standard input and output are unused.
