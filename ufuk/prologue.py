"""Recover the last 61 steps of the parent recording from its verified checkpoint."""
from contextlib import closing
import json
import gzip
from .journal import observation, restore, readonly, positions
from .overhead import TEMP
from .founders import source

START, END = 199940, 200000
CACHE = TEMP / 'parent-66359.json.gz'


def reconstruct():
    file = source('Straits')
    r = restore(file, 199000)
    p, = r.w.pools
    last = {a.id for a in p.prey}
    frames = []
    with closing(readonly(file)) as db:
        for row in db.execute('SELECT * FROM steps WHERE t>199000 ORDER BY t'):
            t = row['t']
            r.advance(1)
            last, check = observation(r, last)
            if r.w.step != t or row['digest'] != check[-1]:
                raise ValueError(f'Parent replay diverged at {t}')
            if t % 100 == 0:
                print(t, flush=True)
            if t < START:
                continue
            bodies = []
            for a, (aid, x, y, z) in zip(p.prey, positions(row['positions']), strict=True):
                if a.id != aid:
                    raise ValueError('Actor mismatch')
                # The parent model did not measure oxygen, fatigue or wounds.
                bodies.append([aid, round(x*100), round(y*100), round(z*100),
                               round(a.angle*100), round(a.vz*100), round(a.size*100),
                               round(a.energy*100), a.age, None, None, None,
                               a.form, a.generation, '', 0])
            def xyz(b, scale=10):
                return [round(v*scale) for v in (b.x, b.y, b.z)]
            frames.append(dict(m=dict(t=t, forms=True, web=True), a=bodies,
                e=[[e.child.id, *xyz(e.child, 100)] for e in p.eggs],
                b=[[*xyz(b), b.kind] for b in p.plants], s=[xyz(b) for b in p.scraps],
                micro=[[*xyz(b, 100), b.kind, round(b.angle*100)] for b in p.micro],
                events=json.loads(row['events']), digest=row['digest'].hex()))
    if len(frames) != END - START + 1:
        raise ValueError('Missing parent frames')
    TEMP.mkdir(exist_ok=True)
    tmp = CACHE.with_suffix('.partial')
    tmp.write_bytes(gzip.compress(json.dumps(frames, separators=(',', ':')).encode(), mtime=0))
    tmp.replace(CACHE)


def parent_frames():
    if not CACHE.exists():
        reconstruct()
    frames = json.loads(gzip.decompress(CACHE.read_bytes()))
    with closing(readonly(source('Straits'))) as db:
        for f, row in zip(frames, db.execute('SELECT * FROM steps WHERE t>=? ORDER BY t', (START,)), strict=True):
            if f['m']['t'] != row['t'] or f.pop('digest') != row['digest'].hex():
                raise ValueError('Stale parent footage')
    return frames


if __name__ == '__main__':
    reconstruct()
