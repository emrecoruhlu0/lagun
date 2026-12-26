"""Compare matched mobile populations and cumulative mechanisms, without reseeding."""
import argparse
import csv
import gzip
import json
from collections import Counter
from contextlib import closing
from pathlib import Path
from statistics import fmean

from .hunting import summarize, SETTINGS, NAMES, START, END
from .journal import ARCHIVES, BASE, ROOT, metadata, readonly, sha
from .geography import basin
from .straits import straits, STRAITS
from .survey import ARMS
from .web2 import KINDS, CAP, INITIAL, SEED
from .web3 import STAGES
from .mobile_traits import Descent

GROUPS = ['Zooplankton','Küçük yüzücü','Küçük leşçil','Ayrıştırıcı']
RULES = ['Önceki ağ','Üreme','+ Sığınak','+ Algılama','+ Enerji']
SHORT = START+1000
WIDTH = END-START


def parts(label,stage,end):
    if stage==0:
        return [(f'V-Web2-{label}-{START}-{END}',START,END)]
    if stage<4:
        return [(f'V-Web3S{stage}-{label}-{START}-{SHORT}',START,SHORT)]
    if end<END or (end-START)%WIDTH:
        raise ValueError('Expected complete 5000-step intervals')
    return [(f'V-Web3-{label}-{t}-{t+WIDTH}',t,t+WIDTH) for t in range(START,end,WIDTH)]


def anchor(db,t):
    check,raw=db.execute('select sha,content from anchors where t=?',(t,)).fetchone()
    if not raw or sha(raw)!=check:
        raise ValueError(f'Corrupt checkpoint {t}')
    return check,raw


def normalized(raw,stage):
    # Remove only the new version label and its rule list. The stored main and
    # mobile animals, random states, microbe grids and geography must match.
    obj=json.loads(gzip.decompress(raw))
    if obj.pop('ufuk')!=(9 if stage else 8):
        raise ValueError('Bad schema')
    if stage and obj['fork'].pop('web3')!=dict(rules=list(STAGES[:stage]),version=1):
        raise ValueError('Unexpected rule set')
    return sha(json.dumps(obj,separators=(',',':'),allow_nan=False).encode())


def chain(folder,arm,baseline,signature,until,atlas):
    stage=arm['stage']
    parent=baseline['parent']
    previous=None
    descent=Descent(atlas) if stage==4 else None
    for name,lo,hi in parts(arm['label'],stage,until):
        with closing(readonly(folder/(name+'.sqlite'))) as db:
            m=metadata(db)
            if (m['run'],m['parent'],m['status'],m['kind'],m['start'],m['end'],m['food_web'])!=(
                    name,parent,'complete','experiment',lo,hi,3 if stage else 2):
                raise ValueError('Unexpected branch '+name)
            if any(m[k]!=baseline[k] for k in (*SETTINGS,'web2') if k!='food_web'):
                raise ValueError('Parameter drift '+name)
            if stage and m['web3']!=dict(version=1,rules=list(STAGES[:stage])):
                raise ValueError('Wrong cumulative stage')
            check,raw=anchor(db,lo)
            if check!=m['source_sha'] or (previous and check!=previous):
                raise ValueError('Broken chain '+name)
            if lo==START and normalized(raw,stage)!=signature:
                raise ValueError('Different founders '+name)
            previous=anchor(db,hi)[0]
            parent=name
            arm['parts'].append(dict(run=name,lo=lo,hi=hi,code=m['code'],source=check,end=previous))
            query='select t,pop,eggs,plants,generation,state,observed,events,positions from steps order by t'
            count=0
            for row in db.execute(query):
                if row['t']!=lo+count:
                    raise ValueError('Missing observation '+name)
                count+=1
                if count==1 and lo>START:
                    continue
                if descent:
                    t=row['t']
                    full=json.loads(gzip.decompress(anchor(db,t)[1])) if t%1000==0 else None
                    descent.update(t,json.loads(row['events']),full)
                yield row
            if count!=hi-lo+1:
                raise ValueError('Incomplete branch '+name)
    if descent:
        arm['descent']=descent.export()


def analyze(rows,atlas,stage,until=END,*,start=START,shared_limit=None,extra_periods=()):
    # Keep every step for extrema, means, time at the hard cap and survival.
    # The 100-step chart samples alone would miss brief bottlenecks.
    census=[]
    metrics={}
    laid=set()
    hatched=set()
    dead=set()
    small_hunts=Counter()
    gain=Counter()
    small_gain=Counter()
    chain_depth={}
    first_window={}
    def specialists():
        complete=[i for i in hatched & dead if small_hunts[i] and gain[i]>0]
        majority=[i for i in complete if 5*small_gain[i]>=3*gain[i]]
        return dict(completed=len(complete),majority=len(majority),
                    majorityRepeat=sum(small_hunts[i]>1 for i in majority))

    def observe():
        for row in rows:
            t=row['t']
            event=json.loads(row['events'])
            s=event['web']['small']
            if t>start:
                hatched.update(i for i in event.get('hatched',()) if i in laid)
                dead.update(event.get('dead',()))
                for i,k,victim,amount,mode,cell in event['links']:
                    gain[i]+=round(amount*10000)
                    if k>=6:
                        small_hunts[i]+=1
                        small_gain[i]+=round(amount*10000)
                for child,a,b,due,generation in event.get('eggs',()):
                    laid.add(child)
                    chain_depth[child]=1+max((chain_depth.get(i,1) for i in (a,b) if small_hunts[i]),default=0)
            if t==END:
                first_window.update(specialists())
            pop=s['pop']
            if (len(pop)!=4 or min(pop)<0 or
                    (sum(pop)>shared_limit if shared_limit is not None else
                     any(n>cap for n,cap in zip(pop,CAP,strict=True)))):
                raise ValueError('Mobile limit')
            hidden=s.get('sheltered',[0]*4)
            if any(not 0<=v<=n for v,n in zip(hidden,pop,strict=True)):
                raise ValueError('Invalid shelter census')
            census.append((pop,hidden,row['pop']))
            if t%100==0:
                metrics[t]=(Counter(s['counts']),hidden)
            yield row
    windows=[(t,t+WIDTH) for t in range(start,until,WIDTH)] if stage==4 and start==START and until>END else []
    windows.extend(extra_periods)
    data=summarize(observe(),atlas,3 if stage else 2,extra_periods=windows,start=start)
    if first_window:
        data['smallMatched']=first_window
    if sum(small_hunts.values())!=data['periods'][0]['groups'][0]['small']:
        raise ValueError('Small prey events disagree')
    data['smallFamily']=dict(participants=len(small_hunts),repeat=sum(n>1 for n in small_hunts.values()),
        **specialists(),
        generations=max((chain_depth.get(i,1) for i in small_hunts),default=0),
        later=sum(i in hatched for i in small_hunts),laterRepeat=sum(i in hatched and n>1 for i,n in small_hunts.items()))
    # A one-window branch has no separate "total" row in exports.
    if len(data['periods'])==2 and data['periods'][0]==data['periods'][1]:
        data['periods'].pop()
    for sample in data['samples']:
        sample['hidden']=metrics[sample['t']][1] if stage>=2 else None
    for period in data['periods']:
        lo,hi=period['lo'],period['hi']
        change=metrics[hi][0].copy()
        change.subtract(metrics[lo][0])
        window=census[lo-start+1:hi-start+1]
        period['escapes']=change['shelter_escape'] if stage>=2 else None
        period['meanPop']=round(fmean(n for _,_,n in window),2)
        period['fullSteps']=sum(all(p) for p,_,_ in window)
        period['smallAttempts']=change['attempts']
        period['smallRate']=100000*period['groups'][0]['small']/period['exposure'] if period['exposure'] else None
        for i,(g,token) in enumerate(zip(period['mobile'],KINDS,strict=True)):
            values=[pop[i] for pop,_,_ in window]
            exposure=sum(values)
            g.update(start=census[lo-start][0][i],end=values[-1],low=min(values),
                     high=max(values),mean=round(fmean(values),2),capSteps=values.count(CAP[i]) if shared_limit is None else None,
                     shelter=sum(hidden[i] for _,hidden,_ in window)/exposure if stage>=2 and exposure else None)
            if stage:
                g.update(starved=change['starved_'+token],age=change['age_'+token])
                if g['starved']+g['age']!=g['lost']:
                    raise ValueError('Cause mismatch')
    return data


def collect(until=END,folder=ARCHIVES):
    worlds=[]
    for i,(label,world) in enumerate(ARMS):
        old=parts(label,0,END)[0][0]
        with closing(readonly(folder/(old+'.sqlite'))) as db:
            base=metadata(db)
            if (base['parent']!=f'V-{label}-147000-150000' or base['survey']['geography']!=world
                    or base['web2']!=dict(seed=SEED,at=START,extra=4,initial=list(INITIAL),caps=list(CAP))):
                raise ValueError('Unexpected baseline')
            signature=normalized(anchor(db,START)[1],0)
        atlas=(straits if world==STRAITS else basin)(base['contrast'])
        arms=[]
        for stage in range(5):
            arm=dict(label=label,stage=stage,parts=[])
            arm.update(analyze(chain(folder,arm,base,signature,until,atlas),atlas,stage,until))
            arms.append(arm)
        worlds.append(dict(name=NAMES[i],founders=signature,arms=arms))
    return dict(start=START,match=END,end=until,worlds=worlds,rules=RULES,groups=GROUPS,cap=CAP,keys=KINDS)


def export(data,folder=BASE):
    history=folder/'history'
    (folder/'raporlar').mkdir(exist_ok=True,parents=True)
    history.mkdir(exist_ok=True,parents=True)
    payload=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    (history/'siginaklar.json').write_bytes((payload+'\n').encode())
    page=(ROOT/'survival.html').read_text('utf8').replace('/*DATA*/null',payload.replace('<','\\u003c'))
    (folder/'raporlar/Siginaklar.html').write_bytes(page.encode())
    def dec(n):
        return '' if n is None else str(round(n,4)).replace('.',',')
    def pct(share):
        return dec(100*share) if share is not None else ''
    with (history/'siginaklar_soy.csv').open('w',encoding='utf-8-sig',newline='') as output:
        table=csv.writer(output,delimiter=';',lineterminator='\n')
        table.writerow(['Deniz','Adım','Grup','Nüfus','Kurucu soy','En geniş soy','En ileri kuşak',
                        'Ort. yüzme','Ort. algı','Ort. derinlik','Ort. enerji','Sığınakta'])
        for world in data['worlds']:
            for snapshot in world['arms'][4]['descent']['maps']:
                for name,g in zip(GROUPS,snapshot['groups'],strict=True):
                    table.writerow([world['name'],snapshot['t'],name,len(g['points']),g['founders'],
                        g['dominant'],g['maxGen'],dec(g['swim']),dec(g['sense']),dec(g['depth']),
                        dec(g['energy']),sum(p[2] for p in g['points'])])
    for mobile in (True,False):
        file=history/('siginaklar_kucuk.csv' if mobile else 'siginaklar_av.csv')
        with file.open('w',encoding='utf-8-sig',newline='') as output:
            table=csv.writer(output,delimiter=';',lineterminator='\n')
            fields=['Deniz','Aşama','Başlangıç hariç','Bitiş dahil','Grup','Başlangıç','Son','Doğum']
            table.writerow(fields+(['Ana canlılara av','Küçük yüzücülere av','Diğer ölüm','Açlık',
                'Yaş sınırı','En düşük','Ortalama','En yüksek','Tavandaki adım','Sığınakta (%)'] if mobile else
                ['Ölüm','Av','Av kaybı','Küçük av','Av enerjisi (%)','Küçük av enerjisi (%)']))
            for world in data['worlds']:
                for a in world['arms']:
                    for p in a['periods']:
                        name=RULES[a['stage']].lstrip('+ ')
                        head=[world['name'],f"{a['stage']} · {name}",p['lo'],p['hi']]
                        if mobile:
                            for group,g in zip(GROUPS,p['mobile'],strict=True):
                                table.writerow(head+[group,g['start'],g['end'],g['born'],g['eaten'],g['other'],
                                      g['lost'],g.get('starved'),g.get('age'),g['low'],dec(g['mean']),g['high'],
                                      g['capSteps'],pct(g['shelter'])])
                        else:
                            names=a['samples'][(p['hi']-START)//100]['labels']
                            for group,g in zip(names,p['groups'],strict=True):
                                e=g['energy']
                                table.writerow(head+[group,g['start'],g['pop'],g['born'],g['died'],g['hunts'],
                                      g['prey'],g['small'],pct(e[5] if e else None),pct(sum(e[6:]) if e else None)])


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--end',type=int,default=160000)
    cli.add_argument('--out',type=Path,default=BASE)
    args=cli.parse_args()
    data=collect(args.end)
    export(data,args.out)
    for world in data['worlds']:
        for arm in world['arms']:
            s=arm['samples'][-1]
            print(world['name'],RULES[arm['stage']],s['t'],s['small'],s['tactics'],arm['extinction'])
