"""Exact 0/1 knapsack solver (Python 3.13, stdlib only).

Reads the batch from /input/<id>.in (the only file in /input) and writes
one optimal value per case to /output/<id>.out.

Per case it picks the cheapest exact method the case's bound allows:
  * every usable item fits  -> sum of values
  * n <= 30 (and DP would be big) -> meet in the middle
  * else the cheaper of capacity-DP / value-DP (slice-trick inner loops)
Usable = weight <= W; value-0 items are dropped (they add nothing).
"""

import os
from bisect import bisect_right
from itertools import repeat
from operator import add


def cap_dp(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        # RHS is fully built (list) before the slice assignment lands, so
        # dp on the right is the previous row.  dp[w+i] =
        # max(dp[w+i], dp[i] + v).  map(max, ...) / map(add, ...) run the
        # elementwise max and shift in C instead of a Python-level
        # comprehension over a generator (measured ~11% faster on the
        # N=150/W=8000 practice shape).
        dp[w:] = list(map(max, dp[w:], map(add, dp, repeat(v))))
    return dp[W]


def val_dp(items, W, V):
    INF = 1 << 62
    dp = [INF] * (V + 1)
    dp[0] = 0
    for w, v in items:
        # dp[v+i] = min(dp[v+i], dp[i] + w); same C-level map trick as
        # cap_dp (measured ~21% faster on the N=500 small-values shape).
        dp[v:] = list(map(min, dp[v:], map(add, dp, repeat(w))))
    for i in range(V, -1, -1):
        if dp[i] <= W:
            return i
    return 0


def mitm(items, W):
    h = len(items) // 2
    A = [(0, 0)]
    for w, v in items[:h]:
        A += [(a + w, b + v) for a, b in A if a + w <= W]
    B = [(0, 0)]
    for w, v in items[h:]:
        B += [(a + w, b + v) for a, b in B if a + w <= W]
    A.sort()
    ws = []
    vs = []
    best = -1
    for a, b in A:
        if b > best:
            best = b
            ws.append(a)
            vs.append(b)
    ans = 0
    for a, b in B:
        i = bisect_right(ws, W - a) - 1
        if i >= 0:
            t = b + vs[i]
            if t > ans:
                ans = t
    return ans


def main():
    names = os.listdir('/input')
    in_name = names[0]
    in_path = '/input/' + in_name
    stem = in_name[:-3] if in_name.endswith('.in') else in_name
    out_path = '/output/' + stem + '.out'

    nums = list(map(int, open(in_path, 'rb').read().split()))
    idx = 0
    T = nums[0]
    idx = 1
    out = []
    for _ in range(T):
        N = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        tw = 0
        tv = 0
        for _ in range(N):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v > 0:
                items.append((w, v))
                tw += w
                tv += v
        n = len(items)
        if n == 0 or W == 0:
            out.append('0')
            continue
        if tw <= W:
            out.append(str(tv))
            continue
        cc = n * W
        cv = n * tv
        if n <= 30 and (cc if cc < cv else cv) > 60000:
            ans = mitm(items, W)
        elif cc <= cv:
            ans = cap_dp(items, W)
        else:
            ans = val_dp(items, W, tv)
        out.append(str(ans))

    try:
        os.makedirs('/output', exist_ok=True)
    except OSError:
        pass
    with open(out_path, 'wb') as f:
        f.write(('\n'.join(out) + '\n').encode())
    try:
        os.chmod(out_path, 0o644)
        os.chmod('/output', 0o755)
    except OSError:
        pass


if __name__ == '__main__':
    main()
