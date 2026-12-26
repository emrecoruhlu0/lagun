"""Compare two recorded seas under both rule sets. No simulation side effects."""
from collections import Counter
from contextlib import closing
import csv
import json
from itertools import pairwise

from .journal import BASE,ROOT,ARCHIVES,metadata,readonly,sha
from .survey import ARMS,aggregate
from .geography import basin
from .straits import STRAITS,straits
from .web2 import KINDS, INITIAL, START, SEED

END=155000
SETTINGS=('arm','seed','limit','plant_limit','shape','rounds','brain_mode',
          'food_web','web_seed','web_start','contrast','cuda','survey')
NAMES=('Boğazlar','Ufuk')


def delta(now,old):
    return [x-y for x,y in zip(now,old,strict=True)]


def check_micro(w):
    small=w['small']
    counts=Counter(small['counts'])
    for k,token in enumerate(KINDS):
        expected=INITIAL[k]+counts['born_'+token]-counts['lost_'+token]-w['meals'][6+k]
        if k==0:
            expected-=counts['minnow_zoo']
        if small['pop'][k]!=expected or expected<0:
            raise ValueError('Mobile food imbalance '+token)


def summarize(rows,atlas,version,*,extra_periods=(),start=START):
    # Every event belongs to exactly one interval (lo, hi]. A kill can be
    # shared. The event recipients are counted separately from the target.
    log={}
    extinction={}
    peakGen=[0]*len(KINDS)
    packs=[]
    events=[]
    small_ids=set()
    parents={}
    hatched=set()
    traits={}
    hunts=Counter()
    lineage={}
    calories=Counter()
    prey_gain=Counter()
    deaths=set()
    def stream():
        previous=None
        for row in rows:
            t=row['t']
            ev=json.loads(row['events'])
            w=ev['web']
            if version>=2:
                check_micro(w)
                for k,count in enumerate(w['small']['pop']):
                    peakGen[k]=max(peakGen[k],w['small']['generation'][k] or 0)
                    if not count:
                        extinction.setdefault(KINDS[k],t)
                    elif KINDS[k] in extinction:
                        raise ValueError('Unexpected reseeding')
            if previous is not None:
                # Skip embryos already present at the fork. A new ID counts only
                # after both the laying event and its hatch are recorded.
                for child,a,b,due,gen in ev.get('eggs',[]):
                    parents[child]=(a,b)
                for child,mutations,genes in ev.get('inherit',[]):
                    if child in parents:
                        traits[child]=genes
                hatched.update(child for child in ev.get('hatched',[]) if child in parents)
                deaths.update(ev.get('dead',[]))
                participants=[]
                teams={}
                for ident,k,target,gain,action,cell in ev['links']:
                    calories[ident]+=round(10000*gain)
                    if k==5:
                        hunts[ident]+=1
                        prey_gain[ident]+=round(10000*gain)
                        if ident in parents and ident not in hatched:
                            raise ValueError('Unhatched hunter')
                        participants.append(ident)
                        if action=='pack':
                            teams.setdefault(target,[]).append(ident)
                    elif k>=6:
                        if target>=0 or target in small_ids:
                            raise ValueError('Duplicate mobile prey')
                        small_ids.add(target)
                for child,_,_,_,_ in ev.get('eggs',[]):
                    # Only hunts already seen by the time the egg was laid.
                    lineage[child]=1+max((lineage.get(i,1) for i in parents[child] if hunts[i]),default=0)
                for victim,team in teams.items():
                    if len(set(team)) not in (2,3):
                        raise ValueError('Invalid hunting group')
                    packs.append(dict(t=t,target=victim,hunters=team))
                events.append((previous['pop'],w['diets'][7],participants))
            if t%100==0:
                log[t]=w
            previous=row
            yield row

    series=aggregate(stream(),atlas,start=start,foods=10 if version>=2 else 6)
    for s in series:
        w=log[s['t']]
        del s['animals']
        s['meals']=delta(w['meals'],log[start]['meals'])
        for key in ('traits','diets','levels','nutrition','body','gland'):
            if key in w:s[key]=w[key]
        if version>=2:
            s['small']=w['small']['pop']
            s['smallGen']=w['small']['generation']
            if sum(s['meals'][6:])!=s['groups'][0]['small']:
                raise ValueError('Meal count mismatch')
    if len(packs)!=series[-1]['tactics'][2]:
        raise ValueError('Shared hunt mismatch')

    def period(lo,hi):
        a,b=series[(lo-start)//100],series[(hi-start)//100]
        groups=[]
        for left,right in zip(a['groups'],b['groups'],strict=True):
            g={k:right[k]-left[k] for k in ('born','died','hunts','prey')}
            gain=delta(right['gain'],left['gain'])
            g.update(pop=right['pop'],start=left['pop'],small=right.get('small',0)-left.get('small',0),
                     energy=[v/sum(gain) for v in gain] if sum(gain) else None)
            groups.append(g)
        counts=Counter()
        exposure=specialist=peak=0
        for n,hunter,participants in events[lo-start:hi-start]:
            counts.update(participants)
            exposure+=n
            specialist+=hunter
            peak=max(peak,hunter)
        kills=delta(b['tactics'],a['tactics'])
        attempts=delta(b['attempts'],a['attempts'])
        if sum(kills)!=groups[0]['hunts'] or any(k>n for k,n in zip(kills,attempts)):
            raise ValueError('Inconsistent kill count')
        small=[]
        if version>=2:
            dif=Counter(log[hi]['small']['counts'])
            dif.subtract(log[lo]['small']['counts'])
            for k,token in enumerate(KINDS):
                total=a['small'][k]+dif['born_'+token]
                taken=b['meals'][6+k]-a['meals'][6+k]
                other=dif['minnow_zoo'] if k==0 else 0
                lost=dif['lost_'+token]
                if total!=b['small'][k]+taken+other+lost:
                    raise ValueError('Mobile cohort ledger mismatch')
                small.append(dict(born=dif['born_'+token],eaten=taken,other=other,lost=lost))
        later=[ident for ident in counts if ident in hatched]
        return dict(lo=lo,hi=hi,groups=groups,attempts=attempts,kills=kills,mobile=small,
                    later=len(later),laterRepeat=sum(counts[i]>1 for i in later),
                    exposure=exposure,rate=100000*sum(kills)/exposure if exposure else None,
                    participants=len(counts),repeat=sum(v>1 for v in counts.values()),
                    most=counts.most_common(1),specialistSteps=specialist,peak=peak,
                    meals=delta(b['meals'],a['meals']),generation=b['generation'],
                    state=b['state'],episodes=b['isolation']['episodes']-a['isolation']['episodes'])
    last=series[-1]['t']
    if last<=start or last%1000:
        raise ValueError('Expected whole observation windows')
    periods=[period(start,last)]+[period(a,b) for a,b in pairwise(range(start,last+1,1000))]
    for lo,hi in extra_periods:
        if not (start<=lo<hi<=last and lo%1000==hi%1000==0):
            raise ValueError('Invalid comparison window')
        periods.append(period(lo,hi))
    hunters=set(hunts)
    # Exact observed lifetimes only. The whole-life energy share is distinct
    # from the simulator's moving diet label. Count all hunted animals once.
    lifetimes=sorted(hatched & deaths & hunters)
    shares={i:prey_gain[i]/calories[i] for i in lifetimes if calories[i]>0}
    family=dict(knownParent=sum(lineage[i]>=2 for i in hatched & hunters),
                generations=max((lineage.get(i,1) for i in hunters),default=0),
                completed=len(shares),maxShare=max(shares.values(),default=None),
                majority=sum(v>=.6 for v in shares.values()),
                majorityRepeat=sum(v>=.6 and hunts[i]>1 for i,v in shares.items()))
    def cohort(ids):
        members=sorted(ids)
        return dict(n=len(members),traits=[round(sum(traits[i][k] for i in members)/len(members),5)
                                           for k in range(9)] if members else [])
    return dict(samples=series,periods=periods,packs=packs,extinction=extinction,family=family,peakGen=peakGen if version>=2 else None,
                offspring=cohort(hatched),offspringHunters=cohort(hatched&hunters),
                smallCounts=log[last].get('small',{}).get('counts',{}))


def collect(folder=ARCHIVES,until=END):
    output=[]
    for i,(label,world) in enumerate(ARMS):
        parent=f'V-{label}-147000-150000'
        with closing(readonly(ARCHIVES/(parent+'.sqlite'))) as db:
            origin=metadata(db)
            original=db.execute('select sha from anchors where t=?',(START,)).fetchone()[0]
            base=tuple(db.execute('select pop,eggs,plants,generation,positions from steps where t=?',(START,)).fetchone())
        factory=straits if world==STRAITS else basin
        for version in (1,2):
            name=f'V-Web{version}-{label}-{START}-{END}'
            with closing(readonly(folder/(name+'.sqlite'))) as db:
                m=metadata(db)
                if (m['run'],m['parent'],m['start'],m['food_web'],m['kind'])!=(name,parent,START,version,'experiment'):
                    raise ValueError('Unexpected branch')
                if until==END and (m['status']!='complete' or m['end']!=END):
                    raise ValueError('Not completed')
                if any(m[k]!=origin[k] for k in SETTINGS if k!='food_web'):
                    raise ValueError('Parameter drift')
                if version==1 and m['source_sha']!=original:
                    raise ValueError('Control changed')
                if version==2 and (m['web2']['seed']!=SEED or m['web2']['initial']!=list(INITIAL)):
                    raise ValueError('Unexpected initial food layer')
                if tuple(db.execute('select pop,eggs,plants,generation,positions from steps where t=?',(START,)).fetchone())!=base:
                    raise ValueError('Founders differ')
                if sha(db.execute('select content from anchors where t=?',(START,)).fetchone()[0])!=m['source_sha']:
                    raise ValueError('Bad checkpoint')
                rows=db.execute('select t,pop,eggs,plants,generation,state,observed,events,positions '
                                'from steps where t<=? order by t',(until,))
                arm=summarize(rows,factory(m['contrast']),version)
                if arm['samples'][-1]['t']!=until:
                    raise ValueError('Missing last sample')
            arm.update(name=name,sea=NAMES[i],version=version,code=m['code'],parent=parent,
                       origin=original,source=m['source_sha'],params={k:m[k] for k in SETTINGS})
            output.append(arm)
    return output


def export(arms,folder=BASE):
    history=folder/'history'
    (folder/'raporlar').mkdir(exist_ok=True,parents=True)
    history.mkdir(exist_ok=True)
    payload=json.dumps(arms,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    (history/'avcilik_155000.json').write_bytes((payload+'\n').encode())
    html=(ROOT/'hunting.html').read_text('utf8').replace('/*DATA*/null',payload.replace('<','\\u003c'))
    (folder/'raporlar/Avcilik-155000.html').write_bytes(html.encode())
    with (history/'avcilik_155000.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.writer(file,delimiter=';',lineterminator='\n')
        writer.writerow(['Deniz','Besin ağı','Başlangıç hariç','Bitiş dahil','Grup','Başlangıç nüfusu',
                         'Son nüfus','Doğum','Ölüm','Ana av','Av kaybı','Küçük av','Ana av enerjisi (%)','Küçük av enerjisi (%)'])
        def percentage(share):
            return '' if share is None else str(round(100*share,4)).replace('.',',')
        for a in arms:
            for period in a['periods']:
                labels=a['samples'][(period['hi']-START)//100]['labels']
                for label,g in zip(labels,period['groups'],strict=True):
                    energy=g['energy']
                    writer.writerow([a['sea'],a['version'],period['lo'],period['hi'],label,g['start'],g['pop'],
                                     g['born'],g['died'],g['hunts'],g['prey'],g['small'],
                                     percentage(energy[5] if energy else None),percentage(sum(energy[6:]) if energy else None)])


if __name__=='__main__':
    data=collect()
    export(data)
    for a in data:
        q=a['periods'][0]
        print(a['name'],q['kills'],q['groups'][0]['small'],q['participants'],a['extinction'])
