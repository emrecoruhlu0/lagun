"""Rebuild the paired, offline species and habitat report from verified journals."""
from collections import Counter, defaultdict
from contextlib import closing
import json
from statistics import fmean, median
from reef.model import TRIAL_WINDOW

from .journal import BASE, ARCHIVES, ROOT, readonly, metadata, positions
from .geography import basin
from .straits import STRAITS, ORIGINAL, straits

START, END = 100000, 102400
SOURCE = 'V-Web-98000-100000'
ARMS = [('Straits',STRAITS),('Reference',ORIGINAL)]
FORMS = ['Ok yüzgeçli','Vatoz','Şerit','Balon']


def labels(state):
    return ['Tüm canlılar'] + (['Tür A','Tür B'] if state=='split' else ['Ekotip A','Ekotip B']) + FORMS


def aggregate(rows, atlas, *, start=START, pairing=False, foods=6):
    # Rows 1/2 and 3/4/5/6 are two independent partitions of row zero.
    ledger=[dict(born=0,died=0,prey=0,hunts=0,small=0,energy=[0]*foods) for _ in range(7)]
    founders={}
    series=[]
    attacks=set()
    methods=Counter()
    first_web=None
    live=set()
    tries,yes=[0]*3,[0]*3
    for index,row in enumerate(rows):
        t=row['t']
        if t!=start+index:
            raise ValueError('Gap in survey')
        ev=json.loads(row['events'])
        born=ev.get('hatched',[])
        dead=ev.get('dead',[])
        def groups(i):
            side,form,_=founders[i]
            return (0,1+side,3+form)
        for ident,side,form,gen in ev['cohorts']:
            if ident in founders:
                raise ValueError('Duplicate cohort')
            founders[ident]=(side,form,gen)
        if index==0:
            first_web=ev['web']
            live.update(founders)
        else:
            if set(born)!={r[0] for r in ev['cohorts']} or not set(dead)<=live:
                raise ValueError('Unexpected population change')
            live.update(born)
            live.difference_update(dead)
            for ids,key in [(born,'born'),(dead,'died')]:
                for i in ids:
                    for g in groups(i):
                        ledger[g][key]+=1
            if pairing:
                for k,ok,a,b in ev.get('mates',[]):
                    if k!=founders[a][0]+founders[b][0] or ok not in (0,1):
                        raise ValueError('Invalid pairing')
                    tries[k]+=1
                    yes[k]+=ok
            hunted=defaultdict(set)
            for i,k,target,gain,action,_ in ev['links']:
                for g in groups(i):
                    ledger[g]['energy'][k]+=round(gain*10000)
                    if k>=6:
                        ledger[g]['small']+=1
                if k==5:
                    if target not in dead or target in attacks:
                        raise ValueError('Invalid hunt')
                    if target not in hunted:
                        methods[action]+=1
                    hunted[target].update(groups(i))
            for victim,participants in hunted.items():
                attacks.add(victim)
                for g in groups(victim):
                    ledger[g]['prey']+=1
                for g in participants:
                    ledger[g]['hunts']+=1
        if t%100:
            continue
        if row['state'] is None:
            raise ValueError('Missing isolation sample')
        pts=positions(row['positions'])
        if len(pts)!=row['pop'] or {p[0] for p in pts}!=live:
            raise ValueError('Population mismatch')
        animals=[]
        populations=[[] for _ in ledger]
        for i,x,y,z in pts:
            eco,form,gen=founders[i]
            zone=int(atlas.zone[int(y)%180,int(x)%300])
            animals.append([i,round(x*100),round(y*100),round(z*100),eco,form,gen])
            for g in groups(i):
                populations[g].append((z,gen,zone))
        table=[]
        for g,members in enumerate(populations):
            acc=ledger[g]
            energy=acc['energy']
            habitats=Counter(a[2] for a in members)
            table.append(dict(pop=len(members),born=acc['born'],died=acc['died'],
                              generation=median(a[1] for a in members) if members else None,
                              depth=round(fmean(a[0] for a in members),2) if members else None,
                              habitats=[habitats[j] for j in range(6)],
                              hunts=acc['hunts'],prey=acc['prey'],
                              gain=[x/10000 for x in energy],
                              share=energy[5]/sum(energy) if sum(energy) else None))
        if foods>6:
            for group,stats in zip(table,ledger,strict=True):
                group['small']=stats['small']
        if [q['pop'] for q in table[3:]]!=ev['forms']:
            raise ValueError('Morph census mismatch')
        for g,stats in enumerate(table):
            initial=series[0]['groups'][g]['pop'] if series else stats['pop']
            if stats['pop']!=initial+stats['born']-stats['died']:
                raise ValueError('Population imbalance')
        web=ev['web']
        tactics=[n-old for n,old in zip(web['tactics'],first_web['tactics'],strict=True)]
        attempts=[n-old for n,old in zip(web['attempts'],first_web['attempts'],strict=True)]
        if tactics!=[methods[k] for k in ('pursuit','ambush','pack')] or sum(tactics)!=len(attacks):
            raise ValueError('Hunt counters disagree')
        sample=dict(t=t,groups=table,animals=animals,generation=row['generation'],state=row['state'],
                    isolation=ev['isolation'],observed=row['observed'],tactics=tactics,
                    attempts=attempts,plants=row['plants'],eggs=row['eggs'],producers=web['producers'],
                    labels=labels(row['state']))
        if pairing:
            sample['mates']=dict(tries=tries.copy(),yes=yes.copy())
            # Cross-check cumulative counters against the simulator's rolling window.
            if t-start>=TRIAL_WINDOW:
                past=series[-(TRIAL_WINDOW//100)]['mates']
                for k in ('tries','yes'):
                    counts=[v-u for u,v in zip(past[k],sample['mates'][k],strict=True)]
                    if counts!=sample['isolation'][k]:
                        raise ValueError(f'Pair counts diverged at {t}')
        series.append(sample)
    return series


def collect(folder=ARCHIVES,until=END):
    with closing(readonly(ARCHIVES/(SOURCE+'.sqlite'))) as db:
        source=db.execute('select sha from anchors where t=?',(START,)).fetchone()[0]
    output=[]
    for label,world in ARMS:
        name=f'V-{label}-{START}-{END}'
        with closing(readonly(folder/(name+'.sqlite'))) as db:
            meta=metadata(db)
            if (meta['parent']!=SOURCE or meta['run']!=name or meta['start']!=START
                or meta['survey']!=dict(source=source,geography=world,at=START)):
                raise ValueError('Unexpected parent')
            if until==END and (meta['status']!='complete' or meta['end']!=END):
                raise ValueError('Unfinished experiment')
            rows=list(db.execute('select t,pop,eggs,plants,generation,state,observed,events,positions '
                                 'from steps where t<=? order by t',(until,)))
        if len(rows)!=until-START+1 or until%100:
            raise ValueError('Not enough rows')
        atlas=(straits if world==STRAITS else basin)(meta['contrast'])
        relief=atlas.public(None)
        del relief['flow']
        params={k:meta[k] for k in ('code','source_hash','arm','limit','plant_limit','seed',
                                    'web_seed','brain_mode','rounds','contrast','shape')}
        output.append(dict(name=name,params=params,source=source,atlas=relief,series=aggregate(rows,atlas)))
    a,b=output
    if a['params']!=b['params']:
        raise ValueError('Comparison settings differ')
    if any(x[:3]+x[4:]!=y[:3]+y[4:] for x,y in zip(a['series'][0]['animals'],
                                                   b['series'][0]['animals'],strict=True)):
        raise ValueError('Different starting populations')
    return output


def build(data,target):
    page=(ROOT/'survey.html').read_text('utf8')
    payload=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
    html=page.replace('/*SHELF*/',(ROOT/'shelf.js').read_text('utf8')).replace('/*SURVEY*/null',payload)
    target.write_bytes(html.encode('utf8'))


if __name__=='__main__':
    data=collect()
    build(data,BASE/'raporlar/Turler.html')
    for arm in data:
        del arm['atlas']
        for s in arm['series']:
            del s['animals']
        last=arm['series'][-1]
        print(arm['name'],last['t'],last['state'],last['observed'],last['tactics'],flush=True)
    (BASE/'history'/'straits.json').write_bytes((json.dumps(data,indent=1,ensure_ascii=False)+'\n').encode('utf8'))
