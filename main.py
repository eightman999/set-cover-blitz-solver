# Minimum set cover, solved exactly over integer bitmasks.
#
# Per instance the solver:
#   * canonicalises the family — empties and duplicates are dropped,
#     then any subset contained in a kept superset is removed;
#   * answers -1 when the union misses an element of the universe;
#   * takes a greedy cover as the incumbent and runs a depth-first
#     branch-and-bound that only looks for strictly smaller covers.
#     Pruning uses the larger of two lower bounds (a size bound and a
#     packing bound) plus a memo of the shallowest visit to each
#     still-uncovered bitmask.
import os
import sys

sys.setrecursionlimit(10000)

UNSEEN = 1 << 30


def minimum_cover(universe_size, subset_masks):
    """Smallest number of subsets covering 0..universe_size-1, or -1."""
    goal = (1 << universe_size) - 1

    # Unique non-empty masks, first occurrence order.
    unique = list(dict.fromkeys(m for m in subset_masks if m))

    union = 0
    for m in unique:
        union |= m
    if union != goal:
        return -1

    # Process largest first; a subset absorbed by an already-kept one
    # (at least as large) is never strictly required.
    unique.sort(key=lambda m: -m.bit_count())
    family = []
    for m in unique:
        absorbed = False
        for kept in family:
            if m & kept == m:
                absorbed = True
                break
        if not absorbed:
            family.append(m)

    # holders[e] -> family indices of the subsets containing e.
    holders = [[] for _ in range(universe_size)]
    for idx, m in enumerate(family):
        walk = m
        while walk:
            bit = walk & -walk
            holders[bit.bit_length() - 1].append(idx)
            walk ^= bit

    # span[e] -> all elements coverable by one subset that covers e.
    span = [0] * universe_size
    for e in range(universe_size):
        blob = 0
        for idx in holders[e]:
            blob |= family[idx]
        span[e] = blob

    largest = family[0].bit_count()

    # Scan elements from fewest to most candidate subsets, so the
    # branch picks the most constrained uncovered element.
    scan_order = sorted(range(universe_size), key=lambda e: len(holders[e]))

    # Greedy incumbent.
    uncovered = goal
    incumbent = 0
    while uncovered:
        pick = max(family, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~pick
        incumbent += 1

    best_visit = {}

    def optimistic(left, room):
        # Fewest further subsets that could possibly finish: a size
        # bound first, then a packing bound; either may quit early.
        by_size = -(-left.bit_count() // largest)
        if by_size > room:
            return by_size
        packed = 0
        rem = left
        while rem:
            bit = rem & -rem
            packed += 1
            if packed > room:
                return packed
            rem &= ~span[bit.bit_length() - 1]
        return by_size if by_size > packed else packed

    def search(left, depth):
        nonlocal incumbent
        if left == 0:
            incumbent = depth
            return
        room = incumbent - depth - 1
        if room < 0 or optimistic(left, room) > room:
            return
        if best_visit.get(left, UNSEEN) <= depth:
            return
        best_visit[left] = depth
        for e in scan_order:
            if left >> e & 1:
                break
        choices = holders[e]
        if len(choices) == 1:
            search(left & ~family[choices[0]], depth + 1)
            return
        for idx in sorted(
            choices, key=lambda i: -(family[i] & left).bit_count()
        ):
            search(left & ~family[idx], depth + 1)

    search(goal, 0)
    return incumbent


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    src = os.listdir(in_dir)[0]
    nums = list(map(int, open(os.path.join(in_dir, src), "rb").read().split()))

    at = 0

    def take():
        nonlocal at
        value = nums[at]
        at += 1
        return value

    results = []
    for _ in range(take()):
        u, m = take(), take()
        masks = []
        for _ in range(m):
            mask = 0
            for _ in range(take()):
                mask |= 1 << take()
            masks.append(mask)
        results.append(str(minimum_cover(u, masks)))

    if src.endswith(".in"):
        dst = src[:-3] + ".out"
    else:
        dst = src + ".out"
    with open(os.path.join(out_dir, dst), "w") as out:
        out.write("\n".join(results) + "\n")


if __name__ == "__main__":
    main()
