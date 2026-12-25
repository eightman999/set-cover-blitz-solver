# set-cover-blitz-solver

[![make.fun u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/eightman999/set-cover-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/eightman999/set-cover-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

An entry for [make.fun's u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499).

`main.py` reads the batch in the single file in `/input` (MAKEFUN_INPUT_DIR): a count T, then per instance a line `U M` and M subset lines. For every instance it prints the minimum number of subsets covering the universe, or -1 when some element is in no subset. A greedy cover sets a first best; a depth-first branch and bound then looks only for smaller covers, pruning with a size bound and a packing bound and remembering the cheapest visit to each uncovered remainder, and writes the answers to the matching `.out` file in `/output` (MAKEFUN_OUTPUT_DIR).
