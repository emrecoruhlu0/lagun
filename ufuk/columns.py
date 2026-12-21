"""Lossless columnar packing of JSON rows for the standalone history page.

Values of the same field are stored next to each other, integers as differences
or as they are (whichever deflates better), decimals as scaled integers. The
page rebuilds exactly the rows that json.loads would give. timeline.html holds
the matching reader; unpack() below is the reference used to verify every run.

Node forms, always a list whose first item names the form:
  v  plain JSON values            i  integers: bytes per value, offset, delta
  f  decimals: digits, integers   m  presence: 0 missing, 1 null, 2 present
  o  objects by key               t  lists of one common length, by position
  k  lists by leading word        l  lists of varying length: sizes, items
"""
import json
import struct
import zlib
import numpy as np

MISSING = object()
WIDTHS = ((1, '<u1'), (2, '<u2'), (4, '<u4'))
LIMIT = 2**31


class Writer:
    def __init__(self):
        self.data = bytearray()

    def integers(self, values):
        a = np.asarray(values, dtype=np.int64)
        best = None
        for delta, b in ((0, a), (1, np.diff(a, prepend=0))):
            z = (b << 1) ^ (b >> 63)
            top = int(z.max())
            for width, dtype in WIDTHS:
                if top < 1 << 8 * width:
                    break
            else:
                continue
            # Separate byte planes: the high bytes are nearly constant.
            raw = z.astype(dtype).view('u1').reshape(-1, width).T.tobytes()
            size = len(zlib.compress(raw, 6))
            if best is None or size < best[0]:
                best = size, width, delta, raw
        if best is None:
            return None
        _, width, delta, raw = best
        node = ['i', width, len(self.data), delta]
        self.data += raw
        return node

    def encode(self, values):
        if not values:
            return ['v', []]
        flags = [0 if v is MISSING else 1 if v is None else 2 for v in values]
        if min(flags) < 2:
            kept = [v for v, f in zip(values, flags) if f == 2]
            return ['m', self.integers(flags), len(kept), self.encode(kept)]
        kinds = {type(v) for v in values}
        if kinds == {int} and max(values) < LIMIT // 2 and min(values) > -LIMIT // 2:
            return self.integers(values) or ['v', values]
        if kinds <= {int, float} and float in kinds:
            for digits in range(7):
                scale = 10**digits
                scaled = [round(v * scale) for v in values]
                if max(map(abs, scaled)) >= LIMIT // 4:
                    break
                # Division of two exact integers rounds alike here and in JS.
                if all(s / scale == v and (s or str(v)[0] != '-') for s, v in zip(scaled, values)):
                    node = self.integers(scaled)
                    if node:
                        return ['f', digits, node]
                    break
        if kinds == {dict}:
            keys = list(dict.fromkeys(k for v in values for k in v))
            return ['o', [[k, self.encode([v.get(k, MISSING) for v in values])] for k in keys]]
        if kinds == {list}:
            sizes = {len(v) for v in values}
            if len(sizes) == 1 and 0 < len(values[0]) <= 64:
                return ['t', [self.encode(list(c)) for c in zip(*values)]]
            if 0 not in sizes and max(sizes) < 16 and all(type(v[0]) is str for v in values):
                groups = {}
                for v in values:
                    groups.setdefault((v[0], len(v)), []).append(v[1:])
                order = {g: i for i, g in enumerate(groups)}
                return ['k', self.integers([order[v[0], len(v)] for v in values]),
                        [[g[0], len(rows), self.encode(rows)] for g, rows in groups.items()]]
            flat = [x for v in values for x in v]
            return ['l', self.integers([len(v) for v in values]), len(flat), self.encode(flat)]
        return ['v', values]


def pack(rows, extra=b''):
    """Little-endian: header length, JSON header, extra bytes, column bytes."""
    w = Writer()
    tree = w.encode(rows)
    head = json.dumps(dict(n=len(rows), tree=tree, extra=len(extra)), separators=(',', ':'), ensure_ascii=False).encode()
    return struct.pack('<I', len(head)) + head + extra + bytes(w.data)


def unpack(raw):
    size, = struct.unpack_from('<I', raw)
    head = json.loads(raw[4:4 + size])
    extra = raw[4 + size:4 + size + head['extra']]
    data = raw[4 + size + head['extra']:]

    def read(node, n):
        kind = node[0]
        if kind == 'v':
            return node[1]
        if kind == 'i':
            _, width, at, delta = node
            planes = np.frombuffer(data, 'u1', n * width, at).reshape(width, n).astype(np.int64)
            z = sum(planes[j] << 8 * j for j in range(width))
            a = (z >> 1) ^ -(z & 1)
            return (np.cumsum(a) if delta else a).tolist()
        if kind == 'f':
            return [v / 10**node[1] for v in read(node[2], n)]
        if kind == 'm':
            rest = iter(read(node[3], node[2]))
            return [MISSING if f == 0 else None if f == 1 else next(rest) for f in read(node[1], n)]
        if kind == 'o':
            out = [{} for _ in range(n)]
            for key, sub in node[1]:
                for row, v in zip(out, read(sub, n), strict=True):
                    if v is not MISSING:
                        row[key] = v
            return out
        if kind == 't':
            return [list(v) for v in zip(*(read(c, n) for c in node[1]), strict=True)]
        if kind == 'k':
            groups = [(word, iter(read(sub, count))) for word, count, sub in node[2]]
            return [[groups[g][0], *next(groups[g][1])] for g in read(node[1], n)]
        if kind == 'l':
            flat, out, at = read(node[3], node[2]), [], 0
            for size in read(node[1], n):
                out.append(flat[at:at + size])
                at += size
            return out
        raise ValueError('Unknown column form')

    return read(head['tree'], head['n']), extra
