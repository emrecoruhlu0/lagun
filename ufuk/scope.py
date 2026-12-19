"""Bounded, read-only telemetry shared by desktop and external observers."""
from collections import Counter, deque
from contextlib import closing
from threading import Lock
import json

from .journal import metadata, readonly, positions
from .web2 import KINDS

WINDOW=2000
FIELDS='t,pop,eggs,plants,generation,births,deaths,energy,depth,cap_steps,observed,state,events'


class Scope:
    def __init__(self):
        self.lock=Lock()
        self.file=None
        self.rows=deque(maxlen=WINDOW+1)
        self.members={}

    def read(self,file,span=500,at=None):
        if type(span) is not int or span not in (100,500,WINDOW):
            raise ValueError('Observation window')
        if at is not None and type(at) is not int:
            raise ValueError('Observation step')
        with self.lock,closing(readonly(file)) as db:
            m=metadata(db)
            if m['run']!=file.stem or m['version']!=1:
                raise ValueError('Not an observation journal')
            last=db.execute('select max(t) from steps').fetchone()[0]
            first=m['start']
            end=last if at is None else at
            if not first<=end<=last:
                raise ValueError('Step outside observation')
            lo=max(first,end-span)
            if self.file!=file or not self.rows or self.rows[0]['t']>lo or self.rows[-1]['t']>end:
                self.rows.clear()
                self.members.clear()
                self.file=file
            start=self.rows[-1]['t']+1 if self.rows else first
            # Fetch in short reads to release SQLite's shared lock before decoding.
            for lower in range(start,end+1,100):
                batch=db.execute(f'select {FIELDS} from steps where t between ? and ? order by t',
                                 (lower,min(end,lower+99))).fetchall()
                for raw in batch:
                    row=dict(raw)
                    ev=row['events']=json.loads(row['events'])
                    for ident,side,form,generation in ev.get('cohorts',()):
                        self.members[ident]=(side,form,generation)
                    self.rows.append(row)
            if not self.rows or self.rows[-1]['t']!=end:
                raise ValueError('Missing latest step')
            selected=[r for r in self.rows if r['t']>=lo]
            if len(selected)!=end-lo+1:
                raise ValueError('Incomplete observation')
            last_sample=next((r for r in reversed(self.rows) if r['state']),None)
            pts=positions(db.execute('select positions from steps where t=?',(end,)).fetchone()[0])
            return summarize(m,selected,last_sample,self.members,pts,last)


def summarize(meta,rows,sample,members,pts,last):
    first,now=rows[0],rows[-1]
    events=now['events']
    web=events.get('web',{})
    start=first['events'].get('web',{})
    def delta(key):
        return [v-u for v,u in zip(web.get(key,[]),start.get(key,[]),strict=True)]
    small=web.get('small',{})
    old=start.get('small',{})
    counts=Counter(small.get('counts',{}))
    counts.subtract(old.get('counts',{}))
    meals=delta('meals')
    attempts=delta('attempts')
    kills=delta('tactics')
    gain=[0]*len(meals)
    foraging=Counter()
    groups=[[0]*6 for _ in range(6)]
    # counts, hatches, deaths, targets taken, caught as prey, small catches
    def add(ident,column):
        if ident in members:
            k,j,_=members[ident]
            groups[k][column]+=1
            groups[j+2][column]+=1
    for ident,*_ in pts:
        add(ident,0)
    history=[]
    chart=[]
    parents={}
    hits=Counter()
    prey=Counter()
    last_food={}
    for row in rows:
        ev=row['events']
        w=ev.get('web',{})
        s=w.get('small',{})
        t=row['t']
        links=ev.get('links',[])
        chart.append([t,row['pop'],row['eggs'],row['plants'],row['generation'],row['energy'],row['depth'],
                      sum(s.get('pop',[])),*s.get('pop',[None]*4)])
        if row is first:
            continue
        for child,a,b,*_ in ev.get('eggs',()):
            parents[child]=[a,b]
        for record in ev.get('eggs',()):
            history.append([t,'egg',*record])
        for record in ev.get('mates',()):
            history.append([t,'mate',*record])
        for name,col in [('hatched',1),('dead',2)]:
            for i in ev.get(name,()):
                add(i,col)
            if ev.get(name):
                history.append([t,name,*ev[name]])
        seen=set()
        for i,k,victim,value,action,cell in links:
            gain[k]+=round(value*10000)
            foraging[i]+=1
            last_food[i]=[t,k,action]
            if k==5:
                hits[i]+=1
                if victim not in seen:
                    add(victim,4)
                    seen.add(victim)
                if i in members:
                    side,form,_=members[i]
                    for idx in (side,form+2):
                        if (victim,idx) not in seen:
                            groups[idx][3]+=1
                            seen.add((victim,idx))
            elif k>=6:
                prey[i]+=1
                add(i,5)
            history.append([t,action,i,victim,k,value])
        for record in s.get('events',()):
            if record[0] in ('eat','switch','join','burst','bud','lost','scrap','guard','anatomy'):
                history.append([t,*record])
        if 'isolation' in ev:
            history.append([t,'isolation',row['state'],row['observed'],ev['isolation']['duration']])
    animals=[[i,x,y,z,*members.get(i,(None,None,None)),hits[i],prey[i],foraging[i],
              last_food.get(i),parents.get(i)] for i,x,y,z in pts]
    causes=[]
    if small:
        for k,kind in enumerate(KINDS):
            causes.append([old['pop'][k],small['pop'][k],counts['born_'+kind],meals[6+k],
                           counts['minnow_zoo'] if k==0 else 0,counts['age_'+kind],
                           counts['starved_'+kind],counts['lost_'+kind],counts['crowding_'+str(k)]])
    neural=events.get('neural',{})
    neural_start=first['events'].get('neural',{})
    pulse={k:v-neural_start[k] for k,v in neural.items() if type(v) is int and k in neural_start}
    iso=None
    if sample:
        iso=dict(step=sample['t'],state=sample['state'],observed=sample['observed'],
                 **sample['events']['isolation'])
    exposure=sum(r['pop'] for r in rows[:-1])
    return dict(run=meta['run'],start=meta['start'],last=last,lo=first['t'],hi=now['t'],
                info=meta,chart=chart,web={**web,'small':{k:v for k,v in small.items() if k!='events'}},
                deaths=now['deaths']-first['deaths'],births=now['births']-first['births'],
                cap=now['cap_steps']-first['cap_steps'],counts=counts,meals=meals,attempts=attempts,
                kills=kills,gain=gain,groups=groups,causes=causes,iso=iso,exposure=exposure,
                pulse=pulse,animals=animals,events=history[::-1],raw=now)

def read_specimen(file,t,ident):
    """Decode only one saved network. Do not load a simulation or touch its RNG."""
    from types import SimpleNamespace
    import gzip
    from .journal import sha
    from .spikes import decode,MODES
    from brain import EvolvableBrain
    if type(t)!=int or (ident is not None and type(ident)!=int):
        raise ValueError('Invalid specimen query')
    with closing(readonly(file)) as db:
        anchor=db.execute('select t,sha,content from anchors where t<=? order by t desc limit 1',(t,)).fetchone()
    if not anchor or anchor['content'] is None:
        return dict(available=False)
    if sha(anchor['content'])!=anchor['sha']:
        raise ValueError('Damaged checkpoint')
    data=json.loads(gzip.decompress(anchor['content']))
    pools=data.get('volume',{}).get('state',{}).get('pools',[])
    if len(pools)!=1:
        return dict(available=False)
    pool=pools[0]
    layers=data.get('layers',{})
    actors={a['fields']['id']:a for a in pool['actors']}
    eggs={a['fields']['id']:due for due,a in pool['eggs']}
    actors.update({a['fields']['id']:a for _,a in pool['eggs']})
    small={b[0]:b for b in layers.get('animals',[])}
    index=[[i,1 if i in eggs else 0,a['fields'].get('form')] for i,a in actors.items()]
    index.extend([i,2,b[1]] for i,b in small.items())
    result=dict(available=True,t=anchor['t'],index=index,id=ident)
    if ident in small:
        result['micro']=small[ident]
        result['guard']=next((record[1:] for record in layers.get('guard',[]) if record[0]==ident),None)
    if ident not in actors:
        return result
    actor=actors[ident]
    result.update(fields=actor['fields'],due=eggs.get(ident),genes=actor['genes'])
    neural=data.get('neural',{})
    if neural.get('mode') not in MODES:
        return result
    state=next(row for row in neural['states'] if row[0]==ident)
    brain=object.__new__(EvolvableBrain)
    brain.input_size,brain.output_size,brain.nodes,edges=actor['network']
    brain.connections={(i,j):w for i,j,w in edges}
    decode(SimpleNamespace(),[SimpleNamespace(id=ident,brain=brain)],dict(neural,states=[state]))
    c=brain.cell
    brain_info=dict(inputs=brain.input_size,outputs=brain.output_size,ids=c.ids.tolist(),
                    voltage=c.voltage.tolist(),fired=c.fired.tolist(),genes=c.genes.tolist(),
                    adapted=c.adapt.tolist(),spikes=c.count,cost=c.cost,reward=c.reward)
    if hasattr(c,'area'):
        brain_info.update(area=c.area.tolist(),sign=c.sign.tolist(),delay=c.delay.tolist(),
                          cut=c.cut.tolist(),weights=(c.weights+c.delta).tolist())
    else:
        brain_info['weights']=[w+float(d) for (_,_,w),d in zip(edges,c.delta,strict=True)]
    brain_info['edges']=[[i,j] for i,j,_ in edges]
    result['brain']=brain_info
    return result
