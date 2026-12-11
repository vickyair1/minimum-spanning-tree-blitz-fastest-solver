import os

try:
    import _json

    class _Ctx:
        pass

    _ctx = _Ctx()
    _ctx.parse_float = float
    _ctx.parse_int = int
    _ctx.parse_constant = float
    _ctx.object_hook = None
    _ctx.object_pairs_hook = None
    _ctx.memo = {}
    _ctx.strict = True
    _scan = _json.make_scanner(_ctx)
    _TAB = bytes.maketrans(b" \n\r\t", b",,,,")

    def _parse(data):
        return _scan((b"[" + data.rstrip().translate(_TAB) + b"]").decode(), 0)[0]

except Exception:
    def _parse(data):
        return list(map(int, data.split()))


def _scan_label(pk, n):
    label = list(range(n))
    members = [None] * n
    need = n - 1
    total = 0
    taken = 0
    for p in pk:
        ru = label[(p >> 16) & 65535]
        rv = label[p & 65535]
        if ru != rv:
            mu = members[ru]
            mv = members[rv]
            if mu is None:
                mu = [ru]
            if mv is None:
                mv = [rv]
            if len(mu) < len(mv):
                ru, rv, mu, mv = rv, ru, mv, mu
            for x in mv:
                label[x] = ru
            mu.extend(mv)
            members[ru] = mu
            members[rv] = None
            total += p >> 32
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def _scan_parent(pk, n):
    parent = [-1] * n
    need = n - 1
    total = 0
    taken = 0
    for p in pk:
        u = (p >> 16) & 65535
        v = p & 65535
        ru = u
        while parent[ru] >= 0:
            q = parent[ru]
            g = parent[q]
            if g >= 0:
                parent[ru] = g
            ru = q
        rv = v
        while parent[rv] >= 0:
            q = parent[rv]
            g = parent[q]
            if g >= 0:
                parent[rv] = g
            rv = q
        if ru != rv:
            if parent[ru] > parent[rv]:
                ru, rv = rv, ru
            parent[ru] += parent[rv]
            parent[rv] = ru
            total += p >> 32
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def _scan_label_buckets(buckets, wmax, n):
    label = list(range(n))
    members = [None] * n
    need = n - 1
    total = 0
    taken = 0
    for w in range(wmax + 1):
        for p in buckets[w]:
            ru = label[p >> 16]
            rv = label[p & 65535]
            if ru != rv:
                mu = members[ru]
                mv = members[rv]
                if mu is None:
                    mu = [ru]
                if mv is None:
                    mv = [rv]
                if len(mu) < len(mv):
                    ru, rv, mu, mv = rv, ru, mv, mu
                for x in mv:
                    label[x] = ru
                mu.extend(mv)
                members[ru] = mu
                members[rv] = None
                total += w
                taken += 1
                if taken == need:
                    return total
    return total if taken == need else -1


def _scan_parent_buckets(buckets, wmax, n):
    parent = [-1] * n
    need = n - 1
    total = 0
    taken = 0
    for w in range(wmax + 1):
        for p in buckets[w]:
            u = p >> 16
            v = p & 65535
            ru = u
            while parent[ru] >= 0:
                q = parent[ru]
                g = parent[q]
                if g >= 0:
                    parent[ru] = g
                ru = q
            rv = v
            while parent[rv] >= 0:
                q = parent[rv]
                g = parent[q]
                if g >= 0:
                    parent[rv] = g
                rv = q
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += w
                taken += 1
                if taken == need:
                    return total
    return total if taken == need else -1


def solve() -> None:
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    nl = data.find(b"\n")
    head = data[:nl].split()
    n = int(head[0])
    m = int(head[1])
    stem = name[:-3] if name.endswith(".in") else name
    out_path = "/output/" + stem + ".out"

    if n == 1:
        with open(out_path, "wb") as fh:
            fh.write(b"0\n")
        return
    if m < n - 1:
        with open(out_path, "wb") as fh:
            fh.write(b"-1\n")
        return

    nums = _parse(data)
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]

    if m < 6 * n:
        seen = set(us)
        seen.update(vs)
        if len(seen) < n:
            with open(out_path, "wb") as fh:
                fh.write(b"-1\n")
            return

    wmax = max(ws)
    small = n <= 4096
    if wmax <= 4096:
        buckets = [[] for _ in range(wmax + 1)]
        for w, u, v in zip(ws, us, vs):
            if u != v:
                buckets[w].append((u << 16) | v)
        ans = _scan_label_buckets(buckets, wmax, n) if small else _scan_parent_buckets(buckets, wmax, n)
    else:
        pk = [(w << 32) | (u << 16) | v for w, u, v in zip(ws, us, vs) if u != v]
        pk.sort()
        ans = _scan_label(pk, n) if small else _scan_parent(pk, n)

    with open(out_path, "wb") as fh:
        fh.write(str(ans).encode() + b"\n")


if __name__ == "__main__":
    solve()
