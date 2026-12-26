"""Build the portable matched brain experiment from sealed inputs and logs."""
from contextlib import closing
import gzip
import json
from .journal import ARCHIVES,BASE,ROOT,readonly,metadata,positions,sha
from .world import ROUNDS,path

HISTORY=BASE/'history'


def cohort(n,baseline):
    name=f'V-R{n}-69000-70000'
    with closing(readonly(ARCHIVES/(name+'.sqlite'))) as db:
        meta=metadata(db)
        assert meta['status']=='complete' and meta['rounds']==n and meta['limit']==506
        raw=db.execute('SELECT content FROM anchors WHERE t=69000').fetchone()[0]
        assert sha(raw)==meta['source_sha']
        source=json.loads(gzip.decompress(raw))
        assert source.pop('rounds',3)==n
        source['ufuk']=1
        assert source==baseline
        before=db.execute('SELECT * FROM steps WHERE t=69000').fetchone()
        initial={p[0] for p in positions(before['positions'])}
        assert len(initial)==504 and before['eggs']==2
        dead={}
        series=[]
        for i,row in enumerate(db.execute('SELECT * FROM steps ORDER BY t')):
            assert row['t']==69000+i
            for agent in json.loads(row['events']).get('dead',[]):
                if agent in initial:
                    dead[agent]=row['t']
            series.append([row['pop'],row['eggs'],row['plants'],row['energy'],len(initial)-len(dead)])
        end={p[0] for p in positions(row['positions'])}
        assert initial-end==set(dead) and len(series)==1001
        lo,when=min((r[0],t+69000) for t,r in enumerate(series))
        return dict(key=name,rounds=n,first=69000,last=70000,survivors=len(end&initial),
            born=row['births']-before['births'],deaths=row['deaths']-before['deaths'],
            low=lo,when=when,dead=dead,series=series,code=meta['code'])


def collect():
    for line in (HISTORY/'rounds.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        if sha((BASE/name).read_bytes())!=digest:
            raise ValueError(name)
    experiment=json.loads((HISTORY/'decisions.json').read_bytes())
    baseline=json.loads(gzip.decompress(path('V',69000).read_bytes()))
    runs=[cohort(n,baseline) for n in ROUNDS]
    animals={}
    for r in experiment['animals']:
        record=[]
        for n in ROUNDS:
            s=r['scores'][str(n)]
            record.append(dict(y=s['y'],paths=s['paths'],effects=len(s['effects'])))
        animals.setdefault(r['arm'],{})[r['id']]=record
    assert sum(map(len,animals.values()))==experiment['all']['samples']==2013
    with closing(readonly(ARCHIVES/(runs[0]['key']+'.sqlite'))) as db:
        first=db.execute('select positions from steps where t=69000').fetchone()[0]
        assert set(animals['V'])=={a[0] for a in positions(first)}
    return dict(animals=animals,summary=experiment['all'],arms=experiment['arms'],runs=runs,
                threshold=experiment['threshold'],code=experiment['code'])


if __name__=='__main__':
    template=(ROOT/'study.html').read_text(encoding='utf8')
    data=json.dumps(collect(),separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    dest=BASE/'raporlar/Beyin-Deneyi.html'
    tmp=dest.with_suffix('.partial')
    tmp.write_bytes(template.replace('/*SOURCE*/null',data).encode())
    tmp.replace(dest)
    print(dest,dest.stat().st_size)
