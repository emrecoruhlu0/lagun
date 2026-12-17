"""Validate the permanent archive, including observations between two anchors."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import json
from .journal import ARCHIVES,readonly,metadata,positions,sha
from .world import OUT,path,load,pack


def inspect(file,simulate=False):
    if not __debug__:
        raise RuntimeError('Run validation without Python optimization')
    with closing(readonly(file)) as db:
        info=metadata(db)
        assert db.execute('pragma integrity_check').fetchone()[0]=='ok',file
        first,last=info['start'],info['end']
        a=info['arm']
        assert info['run']==file.stem
        assert info['version']==1 and last>=first
        assert db.execute('select sha from anchors where t=?',(first,)).fetchone()[0]==info['source_sha']
        reconstructed=info['kind']=='reconstructed'
        if reconstructed:
            assert info['status']=='verified' and info['samples']==31
            assert sha(path(a,first).read_bytes())==info['source_sha']
            assert sha(path(a,last).read_bytes())==info['end_sha']
            series={row['t']:row for row in json.loads((OUT/(a+'.json')).read_bytes())}
        else:
            assert info['status'] in ('complete','closed')
            final_raw=None
            for t,digest,raw in db.execute('select * from anchors'):
                assert first<=t<=last and sha(raw)==digest
                if t==first:
                    start_raw=raw
                if t==last:
                    final_raw=raw
            assert info['kind']=='live' or final_raw is not None
        previous=None
        minimum=None
        maximum=(0,0)
        for i,row in enumerate(db.execute('select * from steps order by t')):
            t=row['t']
            assert t==first+i
            animals=positions(row['positions'])
            ids={s[0] for s in animals}
            assert len(ids)==len(animals)==row['pop']
            assert len(ids)+row['eggs']<=info['limit']
            assert all(0<=x<=300 and 0<=y<=180 and 0<=z<=30 for _,x,y,z in animals)
            if previous is None:
                initial=dict(row)
            else:
                events=json.loads(row['events'])
                assert ids-previous==set(events.get('hatched',[]))
                assert previous-ids==set(events.get('dead',[]))
            assert row['pop']==initial['pop']+row['births']-initial['births']-row['deaths']+initial['deaths']
            if reconstructed and t%100==0:
                for key,ref in [('pop','pop'),('plants','plants'),('eggs','eggs'),('generation','gen'),
                                ('observed','observed'),('state','state')]:
                    assert row[key]==series[t][ref],(file,t,key)
            previous=ids
            if minimum is None or row['plants']<minimum[0]:
                minimum=(row['plants'],t)
            if row['pop']>maximum[0]:
                maximum=(row['pop'],t)
        assert t==last
        result=dict(name=file.stem,kind=info['kind'],version=info['code'],limit=info['limit'],
              start=first,end=last,steps=i,animals=row['pop'],eggs=row['eggs'],food=row['plants'],
              energy=row['energy'],generation=row['generation'],births=row['births']-initial['births'],
              deaths=row['deaths']-initial['deaths'],limited=row['cap_steps']-initial['cap_steps'],
              peak=maximum,min_plants=minimum,isolated=row['state'],isolation=row['observed'])
        if 'rounds' in info:
            result['rounds']=info['rounds']
        if simulate and not reconstructed:
            r=load(start_raw)
            assert r.w.pools[0].rounds==info.get("rounds",3)
            from .journal import observation
            alive={a.id for a in r.w.pools[0].prey}
            for step in db.execute('SELECT * FROM steps ORDER BY t'):
                if step['t']!=first:
                    r.advance(1)
                alive,data=observation(r,None if step['t']==first else alive)
                if tuple(step)[:-2]!=data[:-2] or step['digest']!=data[-1] or positions(step['positions'])!=positions(data[-2]):
                    raise ValueError((file,step['t']))
            if final_raw is not None and pack(r)!=final_raw:
                raise ValueError('Final state mismatch '+file.name)
            result['replayed']=True
        print(file.stem,'OK',i,flush=True)
        return result


def run_one(file):
    return inspect(file,True)


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--repeat',action='store_true')
    args=ap.parse_args()
    files=sorted(ARCHIVES.glob('*.sqlite'))
    if args.repeat:
        from reef.trials import priority
        with ProcessPoolExecutor(max_workers=4,initializer=priority) as pool:
            results=list(pool.map(run_one,files))
    else:
        results=[inspect(f) for f in files]
    print(sum(r['steps'] for r in results),'steps')
    if args.repeat:
        dest=ARCHIVES.parent/'audit.json'
        tmp=dest.with_suffix('.partial')
        tmp.write_bytes((json.dumps(results,indent=2)+'\n').encode())
        tmp.replace(dest)
