# Exact minimum set cover over integer bitmasks.
#
# Pipeline per instance:
#   1. Normalize the family: drop empty subsets and duplicates, then
#      discard any subset fully contained in a larger kept one.
#   2. If the union is not the whole universe the answer is -1.
#   3. A greedy cover supplies an incumbent; depth-first branch and
#      bound then hunts only for strictly smaller covers, pruning on a
#      lower bound (max of a size bound and a packing bound) and on a
#      memo of the cheapest visit to each remaining-uncovered bitmask.
import os
import sys

sys.setrecursionlimit(10000)


def smallest_cover(universe_size, raw_masks):
    """Minimum number of subsets covering 0..universe_size-1, else -1."""
    target = (1 << universe_size) - 1

    # Drop empty subsets and duplicates, preserving first-seen order.
    distinct = list(dict.fromkeys(m for m in raw_masks if m))

    union = 0
    for m in distinct:
        union |= m
    if union != target:
        return -1

    # Biggest subsets first; a subset absorbed by an already-kept one
    # (which is at least as large) can never be strictly needed.
    distinct.sort(key=lambda m: -m.bit_count())
    masks = []
    for m in distinct:
        if all(m & kept != m for kept in masks):
            masks.append(m)

    # contain[e] -> indices of subsets holding element e.
    contain = [[] for _ in range(universe_size)]
    for idx, m in enumerate(masks):
        bits = m
        while bits:
            low = bits & -bits
            contain[low.bit_length() - 1].append(idx)
            bits ^= low

    # reach[e] -> every element a single subset can cover alongside e.
    reach = [0] * universe_size
    for element in range(universe_size):
        spread = 0
        for idx in contain[element]:
            spread |= masks[idx]
        reach[element] = spread

    widest = masks[0].bit_count()
    # Branch on the uncovered element with the fewest candidate subsets.
    pick_order = sorted(range(universe_size), key=lambda e: len(contain[e]))

    # Greedy incumbent.
    open_bits = target
    best = 0
    while open_bits:
        take = max(masks, key=lambda m: (m & open_bits).bit_count())
        open_bits &= ~take
        best += 1

    cheapest_seen = {}

    def lower_bound(remaining, room):
        # Optimistic count of subsets still required: the size bound
        # first, then a packing bound; both bail out early.
        size_need = -(-remaining.bit_count() // widest)
        if size_need > room:
            return size_need
        packed = 0
        rest = remaining
        while rest:
            low = rest & -rest
            packed += 1
            if packed > room:
                return packed
            rest &= ~reach[low.bit_length() - 1]
        return max(size_need, packed)

    def dfs(remaining, chosen):
        nonlocal best
        if remaining == 0:
            best = chosen
            return
        slack = best - chosen - 1
        if slack < 0 or lower_bound(remaining, slack) > slack:
            return
        if cheapest_seen.get(remaining, 1 << 30) <= chosen:
            return
        cheapest_seen[remaining] = chosen
        for element in pick_order:
            if remaining >> element & 1:
                break
        options = contain[element]
        if len(options) == 1:
            dfs(remaining & ~masks[options[0]], chosen + 1)
            return
        for idx in sorted(
            options, key=lambda i: -(masks[i] & remaining).bit_count()
        ):
            dfs(remaining & ~masks[idx], chosen + 1)

    dfs(target, 0)
    return best


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    entry = os.listdir(input_dir)[0]
    data = list(map(int, open(os.path.join(input_dir, entry), "rb").read().split()))

    pos = 0
    cases = data[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        universe_size, subset_count = data[pos], data[pos + 1]
        pos += 2
        raw_masks = []
        for _ in range(subset_count):
            size = data[pos]
            pos += 1
            mask = 0
            for element in data[pos:pos + size]:
                mask |= 1 << element
            pos += size
            raw_masks.append(mask)
        answers.append(str(smallest_cover(universe_size, raw_masks)))

    out_name = entry[:-3] + ".out" if entry.endswith(".in") else entry + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
