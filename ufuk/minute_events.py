"""Camera-only replay of three previously unfilmed moments of ray 38794."""
from contextlib import closing
import gzip
import json

from .journal import ARCHIVES, observation, readonly, restore
from .overhead import TEMP
from .world import frame

WORK = TEMP / 'minute'
SOURCE = ARCHIVES / 'V-Web3-Straits-150000-155000.sqlite'
WINDOWS = [(151000,151016), (151119,151138), (151370,151390)]


def extract():
    WORK.mkdir(parents=True,exist_ok=True)
    r = restore(SOURCE,151000)
    p, = r.w.pools
    meta, clips, contact = {}, {}, {}
    original = p.strike
    def observe(prey, group):
        if prey.id==37559 and p.step==151132:
            contact.update(id=prey.id,xyz=[prey.x,prey.y,prey.z],
                           angle=prey.angle,size=prey.size,form=prey.form)
        return original(prey,group)
    p.strike = observe
    previous = {a.id for a in p.prey}
    with closing(readonly(SOURCE)) as db:
        for t in range(151000,151391):
            row = db.execute('SELECT digest,events FROM steps WHERE t=?',(t,)).fetchone()
            if t>151000:
                r.advance(1)
                previous, actual = observation(r,previous)
                if actual[-1]!=row['digest'] or r.w.step!=t:
                    raise ValueError(f'Divergent step {t}')
            if t%50==0:
                print(t,flush=True)
            ev=json.loads(row['events'])
            if t==151007:
                assert [38794,1,1,219] in ev['cohorts']
            if t==151132:
                assert any(x[:3]==[38794,5,37559] and x[4]=='pursuit' for x in ev['links'])
            if t==151365:
                assert [38942,38794,38817,151381,220] in ev['eggs']
            if t==151381:
                assert 38942 in ev['hatched']
            if any(lo<=t<=hi for lo,hi in WINDOWS):
                f=frame(r,meta)
                f['m']=dict(t=t,forms=True,web=True)
                clips[t]=f
    if not contact:
        raise ValueError('Missing contact')
    data=dict(terrain=dict(atlas=p.atlas.public(r.w.cfg),bed=p.bed),
              meta=meta,frames=clips,contact=contact)
    (WORK/'family.json.gz').write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    print(len(clips),contact,flush=True)


if __name__=='__main__':
    extract()
