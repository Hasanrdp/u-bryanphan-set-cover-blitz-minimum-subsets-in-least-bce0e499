# Set Cover Blitz: Minimum Subsets in Least CPU

[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/Hasanrdp/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/Hasanrdp/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact minimum set cover for batches of instances (T up to 64, universe up
to 40 elements, up to 64 subsets), in pure Python 3 standard library.
The program reads the batch from the single file in `/input` and writes
one answer per instance to the matching file in `/output` (`-1` when no
cover exists); with no `/input` file it falls back to stdin/stdout.

## Method

- Subsets are bit masks. Empty, duplicate and dominated subsets are
  dropped, and subsets forced by an element that occurs in only one
  subset are taken immediately, repeatedly.
- Remaining elements are renumbered rarest-first, so the lowest set bit
  of an uncovered mask is a good branching choice.
- A greedy cover gives an upper bound; largest-sizes-first and element
  packing (elements no two of which share a subset) give a lower bound.
- Between the bounds, a depth-first decision search tries k = upper-1,
  upper-2, ... Each node branches on the rarest uncovered element:
  taking a candidate subset forbids the candidates tried before it, so
  every collection is reached once. Nodes are pruned by the packing
  bound, by the sum of the k largest gains, by a capacity bound over
  the packed elements, and per candidate by the exact gains of the
  leading subsets on what that candidate leaves uncovered.

## Validation

All four public examples from the competition kit reproduce their
reference outputs byte for byte, and the solver agrees with brute force
on 3000 random small instances. Local timings on this machine (Python
3.12, whole run including interpreter start): practice batch about
0.35 s, large batch about 0.35 s, edges about 0.18 s, brief example
about 0.03 s, each well inside the 1.7 s per-test cap.
