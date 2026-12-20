"""Lineage and phenotype summaries for sealed 70k continuations, no world stepping."""
from collections import Counter
from contextlib import closing
from statistics import fmean,median
import gzip
import json
from .journal import ARCHIVES,BASE,metadata,readonly,sha,revision
from .decisions import brain,decision
from .routes import possible
from .world import ROUNDS
from .memory import TRACE_MODES as MODES,ENERGY_PER_EDGE

if not __debug__:
    raise RuntimeError("Validation requires Python without -O")

START=70000
END=75000
PILOT=71000


def read_state(raw):
    return json.loads(gzip.decompress(raw))['volume']['state']['pools'][0]


class Descendants:
    """Count links from starting animals. Eggs conceived before the trial start at zero."""
    def __init__(self,pool):
        self.live={a['fields']['id']:0 for a in pool['actors']}
        self.pending={a['fields']['id']:0 for _,a in pool['eggs']}
        self.first=set(self.live)
        self.longest=0

    def apply(self,events):
        for key,left,right,*_ in events.get('eggs',[]):
            if key in self.pending or key in self.live:
                raise ValueError('Duplicate child')
            self.pending[key]=1+max(self.live[left],self.live[right])
        for i in events.get('hatched',[]):
            d=self.pending.pop(i)
            self.live[i]=d
            self.longest=max(d,self.longest)
        for i in events.get('dead',[]):
            del self.live[i]


def standardized(actors,n):
    # Independent cold-start probes, never feed responses back into a saved brain.
    actions=Counter()
    for a in actors:
        g=a['network']
        b=brain(g)
        eyes=g[0]-4
        actions['reachable']+=len(possible(g,n))
        actions['hidden']+=len(g[2])-g[0]-g[1]
        for light,left,sound in [(0,0,0),(1,0,0),(1,1,0),(0,0,1)]:
            x=[0.]*eyes
            x[0 if left else -1]=float(light)
            y=decision(b,x+[.4,.6,0.,float(sound)],n)
            actions['jump']+=int(y[2]>.5)
            actions['voice']+=int(y[4]>.5)
            actions['turn']+=abs(float(y[0]))
            actions['thrust']+=abs(float(y[1]))
    return {k:round(v/(len(actors) if k in ('reachable','hidden') else 4*len(actors)),6)
            for k,v in actions.items()}


def snapshot(pool,lineage,n,probe):
    actors=pool['actors']
    fields=[a['fields'] for a in actors]
    if set(lineage.live)!={a['id'] for a in fields}:
        raise ValueError('Checkpoint population differs from births and deaths')
    means={k:round(fmean(a[k] for a in fields),6) for k in
        ('age','sight','steering','cruise','memory','natal_speed','max_age','migration','dive','z','mutation_rate')}
    means['size']=round(fmean(a['genes']['size'] for a in actors),6)
    result=dict(mean=means,genMedian=median(a['generation'] for a in fields),
        genMax=max(a['generation'] for a in fields),depthMedian=median(lineage.live.values()),
        depthMax=max(lineage.live.values()),depthPeak=lineage.longest)
    if probe:
        result['probe']=standardized(actors,n)
    return result


def one(file):
    with closing(readonly(file)) as db:
        meta=metadata(db)
        n=meta['rounds']
        mode=meta.get('brain_mode','plain')
        assert meta['start']==START and meta['status']=='complete' and meta['limit']==506
        assert meta['arm']=='V' and meta['parent']==f'V-R{n}-69000-70000'
        with closing(readonly(ARCHIVES/(meta['parent']+'.sqlite'))) as prev:
            base=prev.execute('select content from anchors where t=?',(START,)).fetchone()[0]
        start=db.execute('select content from anchors where t=?',(START,)).fetchone()[0]
        assert sha(start)==meta['source_sha']
        if mode=='plain':
            assert base==start
        else:
            data=json.loads(gzip.decompress(start))
            neural=data.pop('neural')
            assert neural['mode']==mode and all(not any(m) and j==n for _,j,m in neural['states'])
            data['ufuk']=2 if n>3 else 1
            assert data==json.loads(gzip.decompress(base))
        lineage=Descendants(read_state(start))
        anchors={t for t, in db.execute('select t from anchors')}
        points=[]
        phases=[]
        curves=[]
        states=Counter()
        total_pop=0
        initial=None
        for row in db.execute('select * from steps order by t'):
            t=row['t']
            events=json.loads(row['events'])
            lineage.apply(events)
            if len(lineage.live)!=row['pop'] or len(lineage.pending)!=row['eggs']:
                raise ValueError(('Genealogy gap',t))
            if t>START:
                total_pop+=row['pop']
                if row['state']:
                    states[row['state']]+=1
            if t==START or (t-START)%10==0:
                curves.append([t,row['pop'],row['eggs'],round(row['energy'],3),row['generation'],
                    row['plants'],len(lineage.first & lineage.live.keys()),*events['forms']])
            if t==START or (t-START)%1000==0 or t==meta['end']:
                if t>START:
                    if initial is None:
                        raise ValueError(('Missing start row',START))
                    low,when=db.execute('select pop,t from steps where t>? and t<=? order by pop,t limit 1',
                        (initial['t'],t)).fetchone()
                    deaths=row['deaths']-initial['deaths']
                    phases.append(dict(end=t,births=row['births']-initial['births'],deaths=deaths,
                        minPop=low,when=when,deathRate=round(deaths*1000/total_pop,5),
                        cap=row['cap_steps']-initial['cap_steps'],grazed=row['grazed']-initial['grazed']))
                initial=row
                total_pop=0
            if t in anchors:
                raw=db.execute('select content from anchors where t=?',(t,)).fetchone()[0]
                snap=snapshot(read_state(raw),lineage,n,mode=='plain')
                neural=events.get('neural',{})
                points.append(dict(t=t,pop=row['pop'],eggs=row['eggs'],energy=row['energy'],food=row['plants'],
                    generation=row['generation'],forms=events['forms'],survivors=len(lineage.first & lineage.live.keys()),
                    state=row['state'],observed=row['observed'],roundCounts=neural.get('rounds'),
                    mutations=neural.get('mutations'),cost=round(neural.get('operations',0)*ENERGY_PER_EDGE,6),**snap))
        assert row['t']==meta['end'] and START in anchors and meta['end'] in anchors
        return dict(name=file.stem,mode=mode,n=n,code=meta['code'],sha=sha(file.read_bytes()),
            parent=meta['parent'],seed=meta['seed'],limit=meta['limit'],end=meta['end'],
            states=dict(states),points=points,phases=phases,curves=curves)


def cases():
    for n in ROUNDS:
        yield ARCHIVES/f'V-R{n}-{START}-{END}.sqlite'
    for mode in MODES[1:]:
        for n in (6,12):
            yield ARCHIVES/f'V-R{n}-{mode}-{START}-{PILOT}.sqlite'


def verify_pair(first,other):
    # A clean start should produce the same first movement before the memory is used.
    with closing(readonly(ARCHIVES/(first['name']+'.sqlite'))) as a,closing(readonly(ARCHIVES/(other['name']+'.sqlite'))) as b:
        for offset in (0,1):
            rows=[db.execute('select positions,pop,eggs,energy from steps where t=?',(START+offset,)).fetchone() for db in (a,b)]
            if tuple(rows[0])!=tuple(rows[1]):
                raise ValueError((other['name'],offset))


if __name__=='__main__':
    import sys
    runs=[]
    for f in cases():
        if '--available' in sys.argv and not f.exists():
            continue
        r=one(f)
        runs.append(r)
        print(f.stem,[(s['t'],s['genMedian'],s['depthMedian'],s['depthMax'],s['forms'],s['roundCounts']) for s in r['points']],flush=True)
    if '--available' not in sys.argv:
        for r in runs:
            if r['mode'] in ('soft','trace'):
                verify_pair(next(c for c in runs if c['mode']=='plain' and r['n']==c['n']),r)
        out=BASE/'history'/'adaptation.json'
        temp=out.with_suffix('.partial')
        temp.write_bytes((json.dumps(dict(code=revision(),runs=runs),allow_nan=False,separators=(',',':'))+'\n').encode())
        temp.replace(out)
