"""Exact MST total weight from stdin (n m, then u v w); -1 if disconnected.

Adaptive Kruskal: sort outright when small; when large, partition with
numpy so only the lightest slice is sorted first, and sort the remainder
only if that slice alone cannot span the graph.
"""

import sys


def _scan(n, edges, parent, size, total, taken):
    """Kruskal scan over (w, u, v) edges in nondecreasing weight order.

    Mutates parent/size; returns (total, taken). Stops as soon as the
    spanning tree is complete.
    """
    need = n - 1
    for w, u, v in edges:
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += w
            taken += 1
            if taken == need:
                break
    return total, taken


def _pure(data, n, m):
    ints = list(map(int, data.split()))
    body = ints[2:2 + 3 * m]
    if len(body) < 3 * m:
        m = len(body) // 3
        body = body[:3 * m]
    us = body[0::3]
    vs = body[1::3]
    ws = body[2::3]
    parent = list(range(n))
    size = [1] * n
    if m == n - 1:
        total, taken = _scan(n, zip(ws, us, vs), parent, size, 0, 0)
    else:
        edges = list(zip(ws, us, vs))
        edges.sort()
        total, taken = _scan(n, edges, parent, size, 0, 0)
    return total if taken == n - 1 else -1


def _numpy(data, n, m):
    import re

    if re.search(rb"\d{19,}", data):
        return None
    import numpy as np

    a = np.fromstring(data, dtype=np.int64, sep=" ")
    if a.size < 2 + 3 * m:
        m = max(0, (a.size - 2) // 3)
    arr = a[2:2 + 3 * m].reshape(-1, 3)
    us = arr[:, 0]
    vs = arr[:, 1]
    ws = arr[:, 2]
    parent = list(range(n))
    size = [1] * n

    if m == n - 1:
        total, taken = _scan(
            n, zip(ws.tolist(), us.tolist(), vs.tolist()),
            parent, size, 0, 0,
        )
        return total if taken == n - 1 else -1

    k = max(8192, 8 * n)
    if m > 3 * k:
        part = np.argpartition(ws, k - 1)
        head = part[:k]
        order = head[np.argsort(ws[head])]
        total, taken = _scan(
            n,
            zip(ws[order].tolist(), us[order].tolist(), vs[order].tolist()),
            parent,
            size,
            0,
            0,
        )
        if taken == n - 1:
            return total
        rest = part[k:]
        order = rest[np.argsort(ws[rest])]
        total, taken = _scan(
            n,
            zip(ws[order].tolist(), us[order].tolist(), vs[order].tolist()),
            parent,
            size,
            total,
            taken,
        )
        return total if taken == n - 1 else -1

    order = np.argsort(ws)
    total, taken = _scan(
        n,
        zip(ws[order].tolist(), us[order].tolist(), vs[order].tolist()),
        parent,
        size,
        0,
        0,
    )
    return total if taken == n - 1 else -1


def _header(data):
    """Parse the first two integers; return (n, m) or None."""
    vals = []
    i = 0
    end = len(data)
    while len(vals) < 2:
        while i < end and data[i] <= 32:
            i += 1
        if i >= end:
            return None
        sign = 1
        if data[i] == 45:
            sign = -1
            i += 1
        elif data[i] == 43:
            i += 1
        start = i
        val = 0
        while i < end and 48 <= data[i] <= 57:
            val = val * 10 + (data[i] - 48)
            i += 1
        if i == start:
            return None
        vals.append(sign * val)
    return vals[0], vals[1]


def main():
    data = sys.stdin.buffer.read()
    if not data:
        sys.stdout.write("-1\n")
        return
    header = _header(data)
    if header is None:
        sys.stdout.write("-1\n")
        return
    n, m = header
    if n == 1:
        sys.stdout.write("0\n")
        return
    if n <= 0 or m < 0 or m < n - 1:
        sys.stdout.write("-1\n")
        return
    answer = None
    if len(data) > 1_500_000 or (m > 60_000 and m > 20 * n):
        try:
            answer = _numpy(data, n, m)
        except Exception:
            answer = None
    if answer is None:
        answer = _pure(data, n, m)
    sys.stdout.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
