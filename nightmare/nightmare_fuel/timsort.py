MIN_MERGE = 64
MIN_GALLOP = 7


def compute_min_run(n):
    """Pick a run length in [32, 64] so that n / min_run is a power of two
    or just below one, which keeps the final merges balanced."""
    extra = 0
    while n >= MIN_MERGE:
        extra |= n & 1
        n >>= 1
    return n + extra


def gallop_left(key, seq, base, length, hint, lt):
    """Index k in [0, length] with seq[base+k-1] < key <= seq[base+k].
    Searches outward from hint in steps 1, 3, 7, 15, ... then binary searches."""
    last_ofs, ofs = 0, 1
    if lt(seq[base + hint], key):
        max_ofs = length - hint
        while ofs < max_ofs and lt(seq[base + hint + ofs], key):
            last_ofs, ofs = ofs, (ofs << 1) + 1
        ofs = min(ofs, max_ofs)
        last_ofs, ofs = last_ofs + hint, ofs + hint
    else:
        max_ofs = hint + 1
        while ofs < max_ofs and not lt(seq[base + hint - ofs], key):
            last_ofs, ofs = ofs, (ofs << 1) + 1
        ofs = min(ofs, max_ofs)
        last_ofs, ofs = hint - ofs, hint - last_ofs
    last_ofs += 1
    while last_ofs < ofs:
        mid = last_ofs + ((ofs - last_ofs) >> 1)
        if lt(seq[base + mid], key):
            last_ofs = mid + 1
        else:
            ofs = mid
    return ofs


def gallop_right(key, seq, base, length, hint, lt):
    """Index k in [0, length] with seq[base+k-1] <= key < seq[base+k].
    Same as gallop_left, but equal elements end up to the left of k."""
    last_ofs, ofs = 0, 1
    if lt(key, seq[base + hint]):
        max_ofs = hint + 1
        while ofs < max_ofs and lt(key, seq[base + hint - ofs]):
            last_ofs, ofs = ofs, (ofs << 1) + 1
        ofs = min(ofs, max_ofs)
        last_ofs, ofs = hint - ofs, hint - last_ofs
    else:
        max_ofs = length - hint
        while ofs < max_ofs and not lt(key, seq[base + hint + ofs]):
            last_ofs, ofs = ofs, (ofs << 1) + 1
        ofs = min(ofs, max_ofs)
        last_ofs, ofs = last_ofs + hint, ofs + hint
    last_ofs += 1
    while last_ofs < ofs:
        mid = last_ofs + ((ofs - last_ofs) >> 1)
        if lt(key, seq[base + mid]):
            ofs = mid
        else:
            last_ofs = mid + 1
    return ofs


class TimSort:
    """In-place, stable Timsort on a list, ordered by the less-than function lt."""

    def __init__(self, items, lt):
        self.a = items
        self.lt = lt
        self.min_gallop = MIN_GALLOP
        self.runs = []  # stack of (start, length)

    def count_run(self, lo, hi):
        """Length of the run starting at lo. A strictly descending run is
        reversed in place (strictly, so that reversing keeps stability)."""
        a, lt = self.a, self.lt
        run_hi = lo + 1
        if run_hi == hi:
            return 1
        if lt(a[run_hi], a[lo]):
            while run_hi < hi and lt(a[run_hi], a[run_hi - 1]):
                run_hi += 1
            a[lo:run_hi] = a[lo:run_hi][::-1]
        else:
            while run_hi < hi and not lt(a[run_hi], a[run_hi - 1]):
                run_hi += 1
        return run_hi - lo

    def binary_insertion_sort(self, lo, hi, start):
        """Sort a[lo:hi], given that a[lo:start] is already sorted."""
        a, lt = self.a, self.lt
        for i in range(start, hi):
            pivot = a[i]
            left, right = lo, i
            while left < right:
                mid = (left + right) >> 1
                if lt(pivot, a[mid]):
                    right = mid
                else:
                    left = mid + 1
            a[left + 1:i + 1] = a[left:i]
            a[left] = pivot

    def merge_at(self, i):
        """Merge runs i and i + 1 of the stack."""
        a, lt = self.a, self.lt
        base_a, len_a = self.runs[i]
        base_b, len_b = self.runs[i + 1]
        self.runs[i] = (base_a, len_a + len_b)
        del self.runs[i + 1]

        # Elements of A smaller than B's first are already in place.
        k = gallop_right(a[base_b], a, base_a, len_a, 0, lt)
        base_a += k
        len_a -= k
        if len_a == 0:
            return
        # Elements of B larger than A's last are already in place.
        len_b = gallop_left(a[base_a + len_a - 1], a, base_b, len_b, len_b - 1, lt)
        if len_b == 0:
            return

        if len_a <= len_b:
            self.merge_lo(base_a, len_a, base_b, len_b)
        else:
            self.merge_hi(base_a, len_a, base_b, len_b)

    def merge_lo(self, base_a, len_a, base_b, len_b):
        """Merge left to right, copying the shorter run A out to temporary space."""
        a, lt = self.a, self.lt
        tmp = a[base_a:base_a + len_a]
        i, j, dest = 0, base_b, base_a
        end_b = base_b + len_b
        min_gallop = self.min_gallop

        while i < len_a and j < end_b:
            # One element at a time, until one run keeps winning.
            count_a = count_b = 0
            while i < len_a and j < end_b:
                if lt(a[j], tmp[i]):
                    a[dest] = a[j]
                    j += 1
                    count_b += 1
                    count_a = 0
                else:
                    a[dest] = tmp[i]
                    i += 1
                    count_a += 1
                    count_b = 0
                dest += 1
                if count_a >= min_gallop or count_b >= min_gallop:
                    break
            else:
                break

            # Galloping: copy whole stretches found by exponential search.
            min_gallop += 1
            while i < len_a and j < end_b:
                min_gallop -= min_gallop > 1
                k = gallop_right(a[j], tmp, i, len_a - i, 0, lt)
                a[dest:dest + k] = tmp[i:i + k]
                dest += k
                i += k
                if i == len_a:
                    break
                k2 = gallop_left(tmp[i], a, j, end_b - j, 0, lt)
                a[dest:dest + k2] = a[j:j + k2]
                dest += k2
                j += k2
                if j == end_b:
                    break
                if k < MIN_GALLOP and k2 < MIN_GALLOP:
                    min_gallop += 1
                    break

        self.min_gallop = max(min_gallop, 1)
        a[dest:dest + len_a - i] = tmp[i:]  # whatever is left of B is in place

    def merge_hi(self, base_a, len_a, base_b, len_b):
        """Merge right to left, copying the shorter run B out to temporary space."""
        a, lt = self.a, self.lt
        tmp = a[base_b:base_b + len_b]
        i = base_a + len_a - 1  # last unmerged element of A
        j = len_b - 1           # last unmerged element of tmp
        dest = base_b + len_b - 1
        min_gallop = self.min_gallop

        while i >= base_a and j >= 0:
            count_a = count_b = 0
            while i >= base_a and j >= 0:
                if lt(tmp[j], a[i]):
                    a[dest] = a[i]
                    i -= 1
                    count_a += 1
                    count_b = 0
                else:
                    a[dest] = tmp[j]
                    j -= 1
                    count_b += 1
                    count_a = 0
                dest -= 1
                if count_a >= min_gallop or count_b >= min_gallop:
                    break
            else:
                break

            min_gallop += 1
            while i >= base_a and j >= 0:
                min_gallop -= min_gallop > 1
                remaining_a = i - base_a + 1
                k = remaining_a - gallop_right(tmp[j], a, base_a, remaining_a, remaining_a - 1, lt)
                a[dest - k + 1:dest + 1] = a[i - k + 1:i + 1]
                dest -= k
                i -= k
                if i < base_a:
                    break
                k2 = (j + 1) - gallop_left(a[i], tmp, 0, j + 1, j, lt)
                a[dest - k2 + 1:dest + 1] = tmp[j - k2 + 1:j + 1]
                dest -= k2
                j -= k2
                if j < 0:
                    break
                if k < MIN_GALLOP and k2 < MIN_GALLOP:
                    min_gallop += 1
                    break

        self.min_gallop = max(min_gallop, 1)
        a[dest - j:dest + 1] = tmp[:j + 1]  # whatever is left of A is in place

    def merge_collapse(self):
        """Merge until the run lengths on the stack satisfy
        runs[n-2] > runs[n-1] + runs[n] and runs[n-1] > runs[n],
        so they grow at least like the Fibonacci numbers."""
        runs = self.runs
        while len(runs) > 1:
            n = len(runs) - 2
            if ((n > 0 and runs[n - 1][1] <= runs[n][1] + runs[n + 1][1])
                    or (n > 1 and runs[n - 2][1] <= runs[n - 1][1] + runs[n][1])):
                if runs[n - 1][1] < runs[n + 1][1]:
                    n -= 1
            elif runs[n][1] > runs[n + 1][1]:
                break
            self.merge_at(n)

    def merge_force_collapse(self):
        runs = self.runs
        while len(runs) > 1:
            n = len(runs) - 2
            if n > 0 and runs[n - 1][1] < runs[n + 1][1]:
                n -= 1
            self.merge_at(n)

    def sort(self):
        n = len(self.a)
        if n < 2:
            return
        min_run = compute_min_run(n)
        lo = 0
        while lo < n:
            run_len = self.count_run(lo, n)
            if run_len < min_run:
                forced = min(min_run, n - lo)
                self.binary_insertion_sort(lo, lo + forced, lo + run_len)
                run_len = forced
            self.runs.append((lo, run_len))
            self.merge_collapse()
            lo += run_len
        self.merge_force_collapse()


def timsort(items, key=None, reverse=False):
    """Return a new sorted list, like the built-in sorted()."""
    if key is None:
        data = list(items)
        lt = lambda x, y: x < y
    else:
        data = [(key(item), item) for item in items]
        lt = lambda x, y: x[0] < y[0]
    # Reverse, sort, reverse: equal elements keep their original order.
    if reverse:
        data.reverse()
    TimSort(data, lt).sort()
    if reverse:
        data.reverse()
    return data if key is None else [item for _, item in data]


if __name__ == "__main__":
    import random

    for size in list(range(70)) + [100, 1000, 5000]:
        data = [random.randint(-50, 50) for _ in range(size)]
        assert timsort(data) == sorted(data)
        assert timsort(data, reverse=True) == sorted(data, reverse=True)

    # Inputs that produce long runs and push the merges into galloping mode
    patterns = [
        list(range(3000)),
        list(range(3000, 0, -1)),
        [5] * 3000,
        list(range(1000)) + list(range(1000)) + list(range(1000)),
        list(range(0, 4000, 2)) + list(range(1, 4000, 2)),
        [i % 7 for i in range(3000)],
        sorted(random.random() for _ in range(2000)) + [random.random() for _ in range(50)],
    ]
    for data in patterns:
        assert timsort(data) == sorted(data)

    # Stability: equal keys keep their input order, also when reversed
    records = [(random.randint(0, 20), index) for index in range(5000)]
    by_key = lambda record: record[0]
    assert timsort(records, key=by_key) == sorted(records, key=by_key)
    assert timsort(records, key=by_key, reverse=True) == sorted(records, key=by_key, reverse=True)

    words = ["pear", "fig", "apple", "kiwi", "banana", "plum", "date"]
    assert timsort(words, key=len) == ["fig", "pear", "kiwi", "plum", "date", "apple", "banana"]

    assert compute_min_run(2 ** 20) == 32
    assert all(32 <= compute_min_run(n) <= 64 for n in range(64, 10000))
    print("ok")
