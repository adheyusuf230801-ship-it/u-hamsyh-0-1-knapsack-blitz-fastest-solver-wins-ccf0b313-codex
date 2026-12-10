"""Exact 0/1 knapsack; Python standard library only."""
import os


def frontier(items, capacity):
    states = [(0, 0)]
    for weight, value in items:
        shifted = [(w + weight, v + value) for w, v in states if w + weight <= capacity]
        merged = []
        i = j = 0
        best = -1
        a, b = len(states), len(shifted)
        while i < a and j < b:
            w, v = states[i]
            x, y = shifted[j]
            if w < x:
                i += 1
            elif x < w:
                w, v = x, y
                j += 1
            else:
                if y > v:
                    v = y
                i += 1
                j += 1
            if v > best:
                merged.append((w, v))
                best = v
        while i < a:
            w, v = states[i]
            if v > best:
                merged.append((w, v))
                best = v
            i += 1
        while j < b:
            w, v = shifted[j]
            if v > best:
                merged.append((w, v))
                best = v
            j += 1
        states = merged
    return states


def small_solve(items, capacity):
    # Each half has at most 15 items under the promised small-n bound.
    items.sort(key=lambda p: p[0])
    middle = len(items) // 2
    left = frontier(items[:middle], capacity)
    right = frontier(items[middle:], capacity)
    j = len(right) - 1
    answer = 0
    for w, v in left:
        remaining = capacity - w
        while right[j][0] > remaining:
            j -= 1
        candidate = v + right[j][1]
        if candidate > answer:
            answer = candidate
    return answer


def trim_weights(items, capacity):
    # No solution uses more than capacity // w items of weight w.
    groups = {}
    for w, v in items:
        groups.setdefault(w, []).append(v)
    kept = []
    for w, values in groups.items():
        count = capacity // w
        if count == 1:
            kept.append((w, max(values)))
        else:
            values.sort(reverse=True)
            kept.extend((w, v) for v in values[:count])
    return kept


def capacity_solve(items, capacity):
    if len(items) > capacity:
        items = trim_weights(items, capacity)
    items.sort()
    dp = [0]
    for w, v in items:
        # Only materialize capacities up to the weight processed so far.
        size = len(dp)
        limit = min(capacity + 1, size + w)
        dp.extend([dp[-1]] * (limit - size))
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[-1]


def value_solve(items, capacity, total_value):
    items.sort(key=lambda item: item[1])
    infinity = capacity + 1
    dp = [0]
    for w, v in items:
        old = dp
        size = len(old)
        if v >= size:
            dp = old + [infinity] * (v - size) + [x + w for x in old]
        else:
            dp = old[:v] + [a if a <= b + w else b + w for a, b in zip(old[v:], old)] + [x + w for x in old[-v:]]
    for v in range(total_value, -1, -1):
        if dp[v] <= capacity:
            return v


def reduce_items(items, capacity):
    """Fix decisions certified by an integer fractional-knapsack dual bound."""
    items.sort(key=lambda item: item[1] / item[0], reverse=True)
    remaining = capacity
    lower = 0
    pivot = None
    for w, v in items:
        if w <= remaining:
            remaining -= w
            lower += v
        elif pivot is None:
            pivot = (w, v)
    # The caller already excluded the all-fitting case.
    q, p = pivot
    reduced = [v * q - w * p for w, v in items]
    # For every feasible selection: value*q <= W*p + sum(max(cost, 0)).
    upper = capacity * p + sum(x for x in reduced if x > 0)
    slack = upper - lower * q
    fixed_value = 0
    kept = []
    # A contrary decision loses abs(cost); fix only if its upper bound < lower.
    for (w, v), cost in zip(items, reduced):
        if cost > slack:
            capacity -= w
            fixed_value += v
        elif cost >= -slack:
            kept.append((w, v))
    return kept, capacity, fixed_value


def solve(items, capacity):
    items = [item for item in items if item[0] <= capacity and item[1] > 0]
    if not items:
        return 0
    if len(items) > 4096:
        # Import only on large cases, where C-level extraction pays for itself.
        from operator import itemgetter
        total_weight = sum(map(itemgetter(0), items))
    else:
        total_weight = sum([w for w, v in items])
    if total_weight <= capacity:
        if len(items) > 4096:
            return sum(map(itemgetter(1), items))
        return sum([v for w, v in items])
    if len(items) > max(40, 2 * capacity):
        items = trim_weights(items, capacity)
        if sum(w for w, v in items) <= capacity:
            return sum(v for w, v in items)
    fixed_value = 0
    if len(items) >= 40:
        items, capacity, fixed_value = reduce_items(items, capacity)
        items = [(w, v) for w, v in items if w <= capacity]
        if not items:
            return fixed_value
        if sum(w for w, v in items) <= capacity:
            return fixed_value + sum(v for w, v in items)
    total_value = sum(v for w, v in items)
    n = len(items)
    if n <= 30 and min(n * capacity, n * total_value) > 20000:
        return fixed_value + small_solve(items, capacity)
    if capacity <= total_value:
        return fixed_value + capacity_solve(items, capacity)
    return fixed_value + value_solve(items, capacity, total_value)


def input_candidates():
    explicit = os.environ.get('KNAP_IN')
    if explicit:
        yield explicit, os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    configured = os.environ.get('MAKEFUN_INPUT_DIR')
    directories = [('/input', '/output'), ('./input', './output')]
    if configured:
        directories.insert(0, (configured, os.environ.get('MAKEFUN_OUTPUT_DIR') or './output'))
    for input_dir, output_dir in directories:
        try:
            names = os.listdir(input_dir)
        except OSError:
            continue
        for name in names:
            if name.endswith('.in'):
                yield os.path.join(input_dir, name), output_dir


def open_files():
    explicit_output = os.environ.get('KNAP_OUT')
    for input_path, output_dir in input_candidates():
        try:
            source = open(input_path, 'rb')
        except OSError:
            continue
        output_name = os.path.basename(input_path)[:-3] + '.out'
        output_path = explicit_output or os.path.join(output_dir, output_name)
        # Try opening first: an existing server output directory needs no stat/mkdir.
        try:
            try:
                destination = open(output_path, 'w')
            except FileNotFoundError:
                parent = os.path.dirname(output_path)
                if parent:
                    os.makedirs(parent, exist_ok=True)
                destination = open(output_path, 'w')
        except OSError:
            source.close()
            continue
        return source, destination
    raise SystemExit('No readable knapsack input with a writable output location found.')


def main():
    source, destination = open_files()
    with source:
        data = list(map(int, source.read().split()))
    answers = []
    position = 1
    for _ in range(data[0]):
        n, capacity = data[position], data[position + 1]
        position += 2
        end = position + 2 * n
        items = list(zip(data[position:end:2], data[position + 1:end:2]))
        position = end
        answers.append(str(solve(items, capacity)))
    with destination:
        destination.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
