import gc

gc.disable()
gc.freeze()

import os
from _heapq import heapify, heappop, heappush
from _json import make_scanner
from itertools import repeat

_SEP = bytes.maketrans(b" \n", b",,")


class _Ctx:
    parse_int = int
    parse_float = float
    parse_constant = None
    object_hook = None
    object_pairs_hook = None
    memo = {}
    strict = True


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        raw = f.read()

    scan = make_scanner(_Ctx())
    a = scan("[" + raw.translate(_SEP).decode("ascii") + "0]", 0)[0]
    del raw

    inf = 1 << 62
    lines = []
    i = 1
    for _ in range(a[0]):
        n = a[i]
        m = a[i + 1]
        s = a[i + 2]
        hubs = a[i + 3 : i + 3 + s]
        j = i + 3 + s
        i = j + 3 * m
        if m == 0:
            lines.append("%d 0" % s)
            continue
        if s == n:
            lines.append("%d 0" % n)
            continue
        us = a[j : j + 3 * m : 3]
        vs = a[j + 1 : j + 3 * m : 3]
        ws = a[j + 2 : j + 3 * m : 3]

        adj = list(map(list, repeat((), n)))
        if m > 12 * n * n:
            best = {}
            get = best.get
            for u, v, w in zip(us, vs, ws):
                k = (u << 13) | v
                if w < get(k, 1073741824):
                    best[k] = w
            for k, w in best.items():
                adj[k >> 13].append((k & 8191, w))
            del best
        else:
            any(map(list.append, map(adj.__getitem__, us), zip(vs, ws)))
        del us, vs

        # Dial sirkular hanya masuk akal bila bobot maksimum kecil.
        # Sampel stride dulu supaya map bobot besar tidak membayar
        # scan max penuh; keputusan akhir tetap dari max sebenarnya.
        maxw = 129
        if m >= 1000 and max(ws[:: m // 256]) <= 128:
            maxw = max(ws)
        del ws

        dist = [inf] * n
        cnt = 0
        tot = 0
        if maxw <= 128:
            size = 1
            while size <= maxw:
                size <<= 1
            mask = size - 1
            buckets = list(map(list, repeat((), size)))
            for h in hubs:
                dist[h] = 0
            buckets[0] = list(hubs)
            keys = [0]
            while keys:
                d = heappop(keys)
                idx = d & mask
                bucket = buckets[idx]
                if not bucket:
                    continue
                buckets[idx] = []
                for u in bucket:
                    if dist[u] != d:
                        continue
                    dist[u] = -d - 1
                    cnt += 1
                    tot += d
                    if cnt == n:
                        break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            b = buckets[nd & mask]
                            if not b:
                                heappush(keys, nd)
                            b.append(v)
                if cnt == n:
                    break
        else:
            heap = [(0, h) for h in hubs]
            for h in hubs:
                dist[h] = 0
            heapify(heap)
            while heap:
                d, u = heappop(heap)
                if d != dist[u]:
                    continue
                cnt += 1
                tot += d
                if cnt == n:
                    break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd, v))
        lines.append("%d %d" % (cnt, tot))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(lines) + "\n")
    os._exit(0)


main()
