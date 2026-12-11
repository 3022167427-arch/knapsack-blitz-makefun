# 0/1 Knapsack Blitz solver — exact, standard library only.
#
# Reads the batch from the single file in /input (<id>.in) and writes one
# answer per case to /output/<id>.out. Per case it picks the cheapest exact
# method for the case's shape:
#   - all usable items fit      -> sum of values
#   - meet in the middle        -> small usable counts
#   - DP over capacities        -> small n * W
#   - DP over values            -> small n * total value
#   - Pareto frontier DP        -> everything else (always exact)
# Items heavier than W and items of value 0 never change the optimum and are
# dropped up front; among equal weights at most floor(W / w) items can ever
# be taken, so only that many of the largest values per weight are kept.
#
# DP speedups: when many items share a value (value DP) or a weight
# (capacity DP), the per-item passes collapse into one divide-and-conquer
# pass per distinct value/weight. Taking k items of one value optimally
# uses the k smallest weights (prefix sums, a convex cost), and taking k
# items of one weight optimally uses the k largest values (prefix sums, a
# concave profit); both transition matrices are totally monotone, so the
# optimal split point is monotone in the target and divide-and-conquer
# finds each optimum with a short scan. Rows with no reachable split use
# the largest split point, which keeps the monotonicity bounds valid.

import os
import sys
from bisect import bisect_right


def solve_case(items, W):
    # items: list of (weight, value) with 1 <= w <= W and v > 0.
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    # Cap equal weights: keep only the largest floor(W / w) values per weight.
    items = _cap_equal_weights(items, W)
    n = len(items)
    total_v = 0
    for w, v in items:
        total_v += v

    mitm_cost = (1 << ((n + 1) // 2)) * (n // 2 + 1)
    cap_cost = n * (W + 1)
    val_cost = n * (total_v + 1)
    best = min(mitm_cost, cap_cost, val_cost)
    if best == mitm_cost and n <= 40:
        return _meet_in_middle(items, W)
    if best == cap_cost and cap_cost <= 4_000_000:
        return _dp_capacity(items, W)
    if best == val_cost and val_cost <= 4_000_000:
        return _dp_value(items, W, total_v)
    return _frontier(items, W)


def _cap_equal_weights(items, W):
    by_w = {}
    for w, v in items:
        by_w.setdefault(w, []).append(v)
    if len(by_w) == len(items):
        return items
    out = []
    for w, vs in by_w.items():
        keep = W // w
        if len(vs) > keep:
            vs.sort(reverse=True)
            vs = vs[:keep]
        for v in vs:
            out.append((w, v))
    return out


def _dp_capacity(items, W):
    by_w = {}
    for w, v in items:
        by_w.setdefault(w, []).append(v)
    if len(by_w) * 4 <= len(items):
        return _dp_capacity_grouped(by_w, W)
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [x if x >= y else y for x, y in zip(dp[w:], [a + v for a in dp[: W + 1 - w]])]
    return dp[W]


def _dp_capacity_grouped(by_w, W):
    dp = [0] * (W + 1)
    for w, vs in by_w.items():
        vs.sort(reverse=True)
        m = min(len(vs), W // w)
        pref = [0] * (m + 1)
        s = 0
        for i in range(m):
            s += vs[i]
            pref[i + 1] = s
        ndp = dp[:]
        for r in range(w):
            tmax = (W - r) // w
            if tmax < 0:
                continue
            stack = [(0, tmax, 0, tmax)]
            while stack:
                tlo, thi, olo, ohi = stack.pop()
                if tlo > thi:
                    continue
                tmid = (tlo + thi) // 2
                lo = olo if olo > tmid - m else tmid - m
                if lo < 0:
                    lo = 0
                hi = ohi if ohi < tmid else tmid
                best = -1
                bestt = hi
                base = r
                for tp in range(lo, hi + 1):
                    cand = dp[base + tp * w] + pref[tmid - tp]
                    if cand >= best:
                        best = cand
                        bestt = tp
                ndp[base + tmid * w] = best
                stack.append((tlo, tmid - 1, olo, bestt))
                stack.append((tmid + 1, thi, bestt, ohi))
        dp = ndp
    return dp[W]


def _dp_value(items, W, total_v):
    by_v = {}
    for w, v in items:
        by_v.setdefault(v, []).append(w)
    if len(by_v) * 4 <= len(items):
        return _dp_value_grouped(by_v, W, total_v)
    INF = W + 1  # any weight above W is "unreachable" for our purpose
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [x if x <= y else y for x, y in zip(dp[v:], [a + w for a in dp[: total_v + 1 - v]])]
    ans = 0
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            ans = val
            break
    return ans


def _dp_value_grouped(by_v, W, total_v):
    INF = W + 1
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for v, ws in by_v.items():
        ws.sort()
        m = len(ws)
        pref = [0] * (m + 1)
        s = 0
        for i in range(m):
            s += ws[i]
            pref[i + 1] = s
        ndp = dp[:]
        for r in range(v):
            tmax = (total_v - r) // v
            if tmax < 0:
                continue
            stack = [(0, tmax, 0, tmax)]
            while stack:
                tlo, thi, olo, ohi = stack.pop()
                if tlo > thi:
                    continue
                tmid = (tlo + thi) // 2
                lo = olo if olo > tmid - m else tmid - m
                if lo < 0:
                    lo = 0
                hi = ohi if ohi < tmid else tmid
                best = INF
                bestt = hi
                base = r
                for tp in range(lo, hi + 1):
                    prev = dp[base + tp * v]
                    if prev < INF:
                        cand = prev + pref[tmid - tp]
                        if cand <= best:
                            best = cand
                            bestt = tp
                ndp[base + tmid * v] = best if best <= W else INF
                stack.append((tlo, tmid - 1, olo, bestt))
                stack.append((tmid + 1, thi, bestt, ohi))
        dp = ndp
    ans = 0
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            ans = val
            break
    return ans


def _frontier(items, W):
    # Nondominated (weight, value) states, both strictly increasing.
    ws = [0]
    vs = [0]
    for w, v in items:
        nw = []
        nv = []
        i = 0
        j = 0
        nf = len(ws)
        best_v = -1
        # Merge existing states with shifted states (ws[k]+w, vs[k]+v),
        # keeping only states whose value beats every lighter state.
        while i < nf or j < nf:
            if j >= nf or (i < nf and ws[i] < ws[j] + w):
                cw, cv = ws[i], vs[i]
                i += 1
            elif i >= nf or ws[j] + w < ws[i]:
                cw, cv = ws[j] + w, vs[j] + v
                j += 1
            else:  # equal weight: keep the larger value
                cw = ws[i]
                cv = vs[i] if vs[i] >= vs[j] + v else vs[j] + v
                i += 1
                j += 1
            if cw > W:
                # shifted states only get heavier from here
                if j > 0 and cw == ws[j - 1] + w:
                    j = nf
                continue
            if cv > best_v:
                nw.append(cw)
                nv.append(cv)
                best_v = cv
        ws, vs = nw, nv
    return vs[-1]


def _enumerate_frontier(items, W):
    states = [(0, 0)]
    for w, v in items:
        states += [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
    states.sort()
    ws = []
    vs = []
    best_v = -1
    for sw, sv in states:
        if sv > best_v:
            ws.append(sw)
            vs.append(sv)
            best_v = sv
    return ws, vs


def _meet_in_middle(items, W):
    half = len(items) // 2
    ws, vs = _enumerate_frontier(items[:half], W)
    best = 0
    states = [(0, 0)]
    for w, v in items[half:]:
        states += [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
    for sw, sv in states:
        i = bisect_right(ws, W - sw) - 1
        cand = sv + vs[i]
        if cand > best:
            best = cand
    return best


def main():
    in_path = None
    out_path = None
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = sorted(os.listdir("/input"))
        name = names[0]
        in_path = os.path.join("/input", name)
        out_id = name[:-3] if name.endswith(".in") else name
        out_path = os.path.join("/output", out_id + ".out")
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    if not nums:
        answers = []
    else:
        t = nums[0]
        pos = 1
        answers = []
        for _ in range(t):
            n = nums[pos]
            W = nums[pos + 1]
            pos += 2
            items = []
            append = items.append
            for _ in range(n):
                w = nums[pos]
                v = nums[pos + 1]
                pos += 2
                if w <= W and v > 0:
                    append((w, v))
            answers.append(str(solve_case(items, W)))
    with open(out_path, "w") as f:
        f.write("\n".join(answers))
        if answers:
            f.write("\n")


if __name__ == "__main__":
    main()
