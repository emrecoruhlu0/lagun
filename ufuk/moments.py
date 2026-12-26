"""Export the four verified hunt sequences without running a live observer."""
import json
from contextlib import closing
from .journal import LOCAL, ARCHIVES, BASE, ROOT, readonly, metadata, restore, observation
from .world import frame
from .viewer import three
from reef.trials import priority
from pelagic.volume import squared


def extract():
    priority()
    segment='V-Web-77600-80000.sqlite'
    file=ARCHIVES/segment if (ARCHIVES/segment).is_file() else LOCAL/segment
    # Finish the short read transaction before any replay. Never hold the writer.
    with closing(readonly(file)) as db:
        source=metadata(db)['source_sha']
        events={t:(digest,json.loads(ev)) for t,digest,ev in db.execute('select t,digest,events from steps where t between 77600 and 77658')}
    with closing(readonly(ARCHIVES/'V-Web-77000-77600.sqlite')) as db:
        origin=db.execute('select sha from anchors where t=77600').fetchone()[0]
    if origin!=source:
        raise ValueError("Wrong start for replay")
    r=restore(ARCHIVES/'V-Web-77000-77600.sqlite',77600)
    p=r.w.pools[0]
    shots={77618:14522,77625:13986,77636:14325,77654:14615}
    capture={}
    def save_event(b,candidates):
        if shots.get(p.step)!=b.id:return
        capture[p.step]=dict(victim=b.id,xyz=[b.x,b.y,b.z],angle=b.angle,form=b.form,size=b.size,
            agents={a.id:[a.x,a.y,a.z,a.angle,a.size,a.form,squared(a,b,p.dimensions)**.5] for a in candidates})
    strike=p.strike
    raid=p.raid_egg
    def on_strike(b,group):
        save_event(b,[a for a,_ in group])
        return strike(b,group)
    def on_raid(a,b,eggs):
        result=raid(a,b,eggs)
        if result: save_event(b,[a])
        return result
    # Local instance callbacks observe the exact contact pose before cleanup.
    p.strike=on_strike
    p.raid_egg=on_raid
    meta={}
    frames={}
    prior=None
    for t in range(77600,77659):
        if t!=77600:r.advance(1)
        prior,row=observation(r,prior)
        if row[-1]!=events[t][0]:
            raise ValueError(f"Replay differs on step {t}")
        if any(-9<=t-x<=3 for x in shots):
            f=frame(r,meta)
            f['m']={'t':t,'forms':True,'web':True}
            # retain the local area of each event for rendering
            frames[t]=f
    for t,b in shots.items():
        shot=capture[t]
        shot['meals']=[link for link in events[t][1]['links'] if link[2]==b]
        if not shot['meals'] or any(x[0] not in shot['agents'] for x in shot['meals']):
            raise ValueError(f'Unconfirmed prey or hunter on step {t}')
        print(t,shot["meals"],flush=True)
    def near(row):
        return any((row[0]/10-s['xyz'][0])**2+(row[1]/10-s['xyz'][1])**2<38**2 for s in capture.values())
    for f in frames.values():
        for key in ('s','b'): f[key]=[row for row in f[key] if near(row)]
    return dict(source=origin,shots=capture,frames=frames,meta=meta,
                terrain=dict(atlas=p.atlas.public(r.w.cfg),bed=p.bed))


def build(data):
    payload=json.dumps(data,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
    code=chr(10).join([three(),(ROOT/'shelf.js').read_text('utf8'),(ROOT/'scene.js').read_text('utf8')])
    page=(ROOT/'moments.html').read_text('utf8').replace('/*LIB*/',code).replace('/*RECORD*/null',payload)
    (BASE/'raporlar/Av-Anlari.html').write_bytes(page.encode('utf8'))


if __name__=='__main__':
    build(extract())
