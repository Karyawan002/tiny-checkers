# Tiny checkers engine

![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)
![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Karyawan002/tiny-checkers/rank.svg)
![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Karyawan002/tiny-checkers/reward.svg)

A checkers engine in at most 4,096 bytes of Python for the make.fun
bounty "The strongest checkers engine in 4 KB of Python".

`main.py` is the whole engine: a 32-square bitboard with negamax
alpha-beta search, a transposition table, history move ordering,
capture quiescence (captures are compulsory, so the search runs on
through them), late-move reduction on quiet moves, and iterative
deepening to a fixed node budget that grows as pieces come off the
board. Evaluation is material (man 100, king 295) plus piece-square
terms for advancement, centre control and the back rank, pseudo-
mobility, and a small tempo term.

Deterministic by design: the search is sized by nodes, never by a
clock, and there is no randomness, so a replayed trial plays the
same moves. It talks only to the env at `MAKEFUN_ENV_URL`, plays
every game of the gauntlet, and exits when the env answers "done".
