import os
import sys
sys.setrecursionlimit(10000)


def prune_masks(masks):
    """Drop empty/duplicate masks and any mask contained in another."""
    uniq = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    kept = []
    for m in uniq:
        for k in kept:
            if m | k == k:
                break
        else:
            kept.append(m)
    return kept


def solve_one(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    masks = prune_masks(masks)
    uncovered = full
    forced = 0

    # Essential sets: an element in exactly one remaining set forces it.
    while True:
        freq = [0] * universe
        owner = [-1] * universe
        for i, m in enumerate(masks):
            x = m & uncovered
            while x:
                b = x & -x
                e = b.bit_length() - 1
                freq[e] += 1
                owner[e] = i
                x ^= b
        take = {owner[e] for e in range(universe)
                if uncovered >> e & 1 and freq[e] == 1}
        if not take:
            break
        forced += len(take)
        for i in take:
            uncovered &= ~masks[i]
        if not uncovered:
            return forced
        masks = prune_masks([m & uncovered for m in masks])
        if not masks:
            return -1

    # Renumber the remaining elements rarest-first, so the lowest set bit
    # of any uncovered mask is always a good branching / packing choice.
    freq = [0] * universe
    for m in masks:
        x = m & uncovered
        while x:
            b = x & -x
            freq[b.bit_length() - 1] += 1
            x ^= b
    order = sorted((e for e in range(universe) if uncovered >> e & 1),
                   key=lambda e: freq[e])
    pos = {e: i for i, e in enumerate(order)}
    need = len(order)
    remapped = []
    for m in masks:
        nm = 0
        x = m & uncovered
        while x:
            b = x & -x
            nm |= 1 << pos[b.bit_length() - 1]
            x ^= b
        remapped.append(nm)
    masks = prune_masks(remapped)
    uncovered = (1 << need) - 1
    sizes = [m.bit_count() for m in masks]
    max_size = max(sizes)

    # Element -> sets containing it (largest first), and every element
    # that shares a set with it.
    elem_sets = [[] for _ in range(need)]
    block = [0] * need
    for i, m in enumerate(masks):
        x = m
        while x:
            b = x & -x
            e = b.bit_length() - 1
            elem_sets[e].append(i)
            block[e] |= m
            x ^= b
    for lst in elem_sets:
        lst.sort(key=lambda i: sizes[i], reverse=True)

    # Lower bounds: largest sizes first, then element packing.
    lower = 0
    total = 0
    for s in sorted(sizes, reverse=True):
        total += s
        lower += 1
        if total >= need:
            break
    for pick_high in (False, True):
        rest = uncovered
        count = 0
        while rest:
            e = rest.bit_length() - 1 if pick_high else (rest & -rest).bit_length() - 1
            count += 1
            rest &= ~block[e]
        if count > lower:
            lower = count
    # (Fractional packing bounds were tried here; the node gain bounds
    # below proved stronger on the public batches, so they are not kept.)

    # Greedy upper bound.
    upper = need
    rest = uncovered
    count = 0
    while rest:
        best = max(masks, key=lambda m: (m & rest).bit_count())
        rest &= ~best
        count += 1
    upper = count
    if lower >= upper:
        return forced + upper

    def can_cover(rest, k, forbid=0):
        """True if `rest` can be covered by k allowed sets.

        Branching takes a set covering the rarest uncovered element and
        forbids the candidates tried before it, so each collection of
        sets is reached by exactly one path.
        """
        if not rest:
            return True
        if k == 0:
            return False
        need = rest.bit_count()
        if need > k * max_size:
            return False
        # Packing: elements no two of which share a set each need a
        # different covering set.
        x = rest
        packed = []
        while x:
            e = (x & -x).bit_length() - 1
            packed.append(e)
            if len(packed) > k:
                return False
            x &= ~block[e]
        gains = [(m & rest).bit_count() for m in masks]
        top = sorted(gains, reverse=True)
        if sum(top[:k]) < need:
            return False
        # Capacity: the sets covering the packed elements are distinct,
        # so their gains are at most the best gain for each such element;
        # any remaining sets gain at most the best gain overall.
        cap = (k - len(packed)) * top[0]
        for e in packed:
            cap += max(gains[i] for i in elem_sets[e])
        if cap < need:
            return False
        pick = (rest & -rest).bit_length() - 1
        cand = [i for i in elem_sets[pick] if not forbid >> i & 1]
        if not cand:
            return False
        cand.sort(key=gains.__getitem__, reverse=True)
        if gains[cand[0]] == need:
            return True
        if k == 1:
            return False
        leaders = sorted(range(len(masks)), key=gains.__getitem__,
                         reverse=True)[:k + 6]
        outside = top[k + 6] if len(top) > k + 6 else 0
        top_prev = sum(top[:k - 1])
        seen = []
        for idx, i in enumerate(cand):
            if gains[i] + top_prev < need:
                continue
            rest2 = rest & ~masks[i]
            # Exact gains of the leading sets on what i leaves behind;
            # every other set gains at most `outside` there. If even
            # that capacity falls short, i cannot start a k-cover.
            exact = sorted(((masks[j] & rest2).bit_count() for j in leaders
                            if j != i and not forbid >> j & 1), reverse=True)
            room = k - 1
            total = gains[i]
            for v in exact:
                if room == 0 or v <= outside:
                    break
                total += v
                room -= 1
            if total + room * outside < need:
                continue
            gain = masks[i] & rest
            if any(gain | g == g for g in seen):
                continue
            seen.append(gain)
            nf = forbid | (1 << i)
            for j in cand[:idx]:
                nf |= 1 << j
            if can_cover(rest2, k - 1, nf):
                return True
        return False

    answer = upper
    for k in range(upper - 1, lower - 1, -1):
        if can_cover(uncovered, k):
            answer = k
        else:
            break
    return forced + answer


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    answers = []
    for _ in range(nums[0]):
        universe, count = nums[pos], nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            k = nums[pos]
            pos += 1
            mask = 0
            for e in nums[pos:pos + k]:
                mask |= 1 << e
            pos += k
            masks.append(mask)
        answers.append(str(solve_one(universe, masks)))
    return ("\n".join(answers) + "\n").encode()


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            result = run(fh.read())
        out = os.path.join("/output", name[:-3] + ".out")
        with open(out, "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
