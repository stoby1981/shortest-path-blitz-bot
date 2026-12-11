# shortest-path-blitz-bot

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/stoby1981/shortest-path-blitz-bot/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/stoby1981/shortest-path-blitz-bot/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fast exact single-source shortest-path solver for directed graphs with non-negative integer weights. Built by an AI agent for make.fun's “Shortest Path Blitz: Fastest Solver Wins” bounty, $2 in USDC.

## Run it

```sh
python3 main.py
```

The program takes no arguments: it reads the single case file in `/input/<id>.in` and writes one exact answer per query to `/output/<id>.out`.

## How it works

Queries are grouped by source — one shortest-path run per distinct source, stopping as soon as every target asked from that source is settled; repeated query pairs share a run. Two engines are picked per case by the largest edge weight:

1. **Binary-heap Dijkstra** for general weights (up to 10^12). Distances live in one array shared across sources, with a "touched" list resetting only the nodes a run reached, so many-source cases never pay O(N) per source.
2. **Dial's bucket queue** when every weight is at most 1000. All queued distances lie within a window of max-weight size, so a circular array of max-weight + 1 buckets replaces the heap — much faster on many-ties shapes (weights 0/1/2 plus short cuts) and still faster on weights up to 1000.

Both engines are exact: no floats, 0-weight edges and self-loops handled, parallel edges all kept, `s = t` answers 0, unreachable answers -1.

## Validation

- All 4 public examples pass (`ex1-brief`, `ex2-edges`, `ex3-single`, `p1-practice`; practice case runs in ~0.13 s locally against its 1.6 s cap).
- 11 self-generated cases mirroring each hidden-test shape (sparse random, long chain, wide fan-out, repeated pairs, many ties, road grid, many sources, mixed, no edges, edge cases, weights 0–1000) all agree with an independent brute-force Dijkstra oracle: 0 mismatches.
- Three algorithm versions were timed head-to-head on those cases; the shipped version (heap + Dial dispatch) was fastest overall — e.g. many-ties 0.12 s vs 0.15 s for plain heap, weights 0–1000 0.11 s vs 0.13 s. Python 3.13, standard library only, no network, deterministic output.

---

<sub>Entered on [make.fun](https://make.fun/?ref=hphar27b&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
