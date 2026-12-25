# Approach: subsets are kept as integer bitmasks. A greedy cover
# supplies the first best answer, then a depth-first branch and bound
# accepts only strictly smaller covers, pruning on the larger of a
# size bound and a packing bound, and memoizing the cheapest visit
# to every uncovered remainder.
# A remainder already visited no dearer is skipped: dearer never helps.
import os
import sys


def minimum_cover(universe_size, raw_masks):
    """Exact minimum set cover, searched from above.

    A greedy pass sets a first best.  A depth-first search then looks
    only for covers smaller than the best known, pruning branches
    whose optimistic estimate cannot improve it, and remembering the
    cheapest visit to each uncovered remainder.
    """
    full = (1 << universe_size) - 1
    pool = []
    seen_masks = set()
    for m in raw_masks:
        if m and m not in seen_masks:
            seen_masks.add(m)
            pool.append(m)
    union = 0
    for m in pool:
        union |= m
    if union != full:
        return -1
    pool.sort(key=lambda m: -m.bit_count())
    masks = []
    for m in pool:
        if not any(m & other == m for other in masks):
            masks.append(m)
    holders = [[] for _ in range(universe_size)]
    for index, m in enumerate(masks):
        rest = m
        while rest:
            low = rest & -rest
            holders[low.bit_length() - 1].append(index)
            rest ^= low
    reach = [0] * universe_size
    for element in range(universe_size):
        spread = 0
        for index in holders[element]:
            spread |= masks[index]
        reach[element] = spread
    biggest = masks[0].bit_count()
    branch_order = sorted(range(universe_size), key=lambda e: len(holders[e]))

    uncovered = full
    best = 0
    while uncovered:
        pick = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~pick
        best += 1

    cheapest_visit = {}
    sys.setrecursionlimit(10000)

    def estimate(remaining, room):
        # Lower bound on the subsets still needed: the larger of the
        # size bound and a packing bound, both with early exits.
        need = -(-remaining.bit_count() // biggest)
        if need > room:
            return need
        packed = 0
        rest = remaining
        while rest:
            low = rest & -rest
            packed += 1
            if packed > room:
                return packed
            rest &= ~reach[low.bit_length() - 1]
        return max(need, packed)

    def search(remaining, used):
        nonlocal best
        if remaining == 0:
            best = used
            return
        room = best - used - 1
        if room < 0 or estimate(remaining, room) > room:
            return
        if cheapest_visit.get(remaining, 1 << 30) <= used:
            return
        cheapest_visit[remaining] = used
        for element in branch_order:
            if remaining >> element & 1:
                break
        options = holders[element]
        if len(options) == 1:
            search(remaining & ~masks[options[0]], used + 1)
            return
        options = sorted(
            options, key=lambda i: -(masks[i] & remaining).bit_count()
        )
        for index in options:
            search(remaining & ~masks[index], used + 1)

    search(full, 0)
    return best


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    tokens = list(map(int, open(os.path.join(input_dir, name), "rb").read().split()))
    cursor = 0
    batches = tokens[cursor]
    cursor += 1
    lines = []
    for _ in range(batches):
        universe_size = tokens[cursor]
        subset_count = tokens[cursor + 1]
        cursor += 2
        raw_masks = []
        for _ in range(subset_count):
            size = tokens[cursor]
            cursor += 1
            mask = 0
            for element in tokens[cursor:cursor + size]:
                mask |= 1 << element
            cursor += size
            raw_masks.append(mask)
        lines.append(str(minimum_cover(universe_size, raw_masks)))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
