"""Re-run the first threshold crossing to obtain contiguous, verified frames."""
import gzip
import json
from reef.long_sea import store
from .branch import OUT, resume, freeze
from .experiment import archive, views, snapshot, write_movie
from .ridge import INTERIM, EXTENDED

NAME = 'ridge-niche'


def record():
    rows = json.loads((OUT/(NAME+'.json')).read_bytes())
    first = next(m['t'] for m in rows if m['first'] is not None)
    video = json.loads(gzip.decompress(views(NAME).read_bytes()))
    old = {f['m']['t']:f for f in video['frames']}
    r = resume(archive(NAME,INTERIM).read_bytes())
    r.advance(first-100-INTERIM)
    meta,frames = {},[]
    for step in range(first-100,first+101):
        f = snapshot(r,meta)
        assert f['m']['t']==step
        if step%100==0:
            assert old[step]==f
        if step==first:
            assert r.monitor.first==step and r.monitor.active
            data = freeze(r)
            print(r.history[-1]['duration'],f['m'],flush=True)
        frames.append(f)
        if step<first+100:
            r.advance(1)
    store(archive(NAME,first),data)
    store(OUT/'crossing.gz',gzip.compress(json.dumps(dict(meta=meta,frames=frames),
        separators=(',',':'),allow_nan=False).encode(),mtime=0))


def include():
    video=json.loads(gzip.decompress(views(NAME).read_bytes()))
    assert video['frames'][-1]['m']['t']==EXTENDED
    more=json.loads(gzip.decompress((OUT/'crossing.gz').read_bytes()))
    frames={f['m']['t']:f for f in video['frames']}
    for frame in more['frames']:
        t=frame['m']['t']
        if t in frames:
            assert frame==frames[t]
        frames[t]=frame
    video['frames']=[frames[t] for t in sorted(frames)]
    video['meta'].update(more['meta'])
    write_movie(NAME,video)


if __name__=='__main__':
    record()
    include()
