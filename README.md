# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/YuanAmioIo/make-fun-entries/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/YuanAmioIo/make-fun-entries/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entered in the make.fun bounty: [https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

make.fun bounty: https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

`main.py` (Python standard library only) solves Futoshiki puzzles.
Input: line 1 is `T` (1..32); each puzzle is `N K` (4<=N<=8), N lines of
N ints (0 = empty), then K lines `r1 c1 r2 c2` (0-indexed) meaning
`grid[r1][c1] < grid[r2][c2]`. Output: N lines of space-separated ints per
puzzle, no separator line between puzzles.

I/O: `python3 main.py < in.txt` (stdin->stdout), `python3 main.py in.txt out.txt`,
or no args for batch `/input/*.in` -> `/output/*.out`.

Algorithm: bitmask domains, inequality-chain bound seeding, worklist
constraint propagation (singleton elimination, inequality arc pruning,
hidden singles), MRV branching; board structures cached per N.
