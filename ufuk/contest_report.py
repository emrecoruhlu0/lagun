"""Matched continuations of the 160000 checkpoints. Never advance the worlds."""
import csv
import gzip
import json
import random
from collections import Counter
from contextlib import closing
from statistics import median, fmean
from .ecology import START, MODES, MAIN, MOBILE, configuration
from .hunting import SETTINGS, NAMES
from .journal import ARCHIVES, BASE, ROOT, metadata, readonly
from .mobile_traits import Descent
from .straits import straits, STRAITS
from .geography import basin
from .survey import ARMS, FORMS
from .survival import analyze, anchor, GROUPS, parts
from .web2 import CAP, KINDS, Small

END=162000
FUTURES=(0,160019,160073)
LABELS=('Eski sınırlar','Geniş sınırlar','Geniş + savunma')
CENSUS=['Ana canlı','Yumurta','Üretici',*GROUPS,'Küçük toplam']
STATS=('ceiling_ticks','blocked','threat','bursts','confused','shoal_contact','guarded_strikes')


def snapshot(db,t):
    check,raw=anchor(db,t)
    return check,json.loads(gzip.decompress(raw))


def validate_start(x,baseline,mode,future):
    # Compare every saved number and RNG, including eggs, old small-animal
    # traits and sensor histories. Only the nominated streams can be reset.
    fork=x['fork'].copy()
    layers=x['layers'].copy()
    web=x['web'].copy()
    state=dict(x,fork=fork,layers=layers,web=web)
    if mode!='control':
        if (state.pop('capacity')!=MAIN or state['ufuk']!=10 or
                fork.pop('ecology')!=configuration(mode)):
            raise ValueError('Capacity mismatch')
        state['ufuk']=9
    if mode=='race':
        for (key,*traits),b in zip(layers.pop('guard'),layers['animals'],strict=True):
            rng=random.Random(f'guard/{key}')
            if key!=b[0] or traits!=[rng.uniform(.15,.85) for _ in range(3)]:
                raise ValueError('Initial defence variation mismatch')
    if future:
        if fork.pop('future')!=future:
            raise ValueError('Future label mismatch')
        for field,tag in [('layers','micro'),('web','web')]:
            expected=random.Random(f'{future}/{tag}').getstate()
            if state[field]['rng']!=json.loads(json.dumps(expected)):
                raise ValueError('Wrong random stream')
            state[field]['rng']=baseline[field]['rng']
    if state!=baseline:
        raise ValueError('Different 160000 population or environment')


def founders(folder,label,atlas):
    descent=Descent(atlas)
    previous=None
    for name,first,last in parts(label,4,START):
        with closing(readonly(folder/(name+'.sqlite'))) as db:
            info=metadata(db)
            if previous and previous!=info['source_sha']:
                raise ValueError('Discontinuous ancestry')
            for row in db.execute('select t,events from steps where t>=? order by t',(first+int(previous is not None),)):
                t=row['t']
                full=None
                if t%1000==0:
                    digest,full=snapshot(db,t)
                descent.update(t,json.loads(row['events']),full)
            if t!=last:
                raise ValueError('Missing source')
            previous=digest
    return info,previous,full,descent.roots


def ancestry(descent,roots):
    result=[]
    for sample in descent.maps:
        groups=[]
        for k,group in enumerate(sample['groups']):
            points=group.pop('points')
            recent=Counter(p[3] for p in points)
            old=Counter()
            for ancestor,n in recent.items():
                founder,kind,_=roots[ancestor]
                if kind!=k:
                    raise ValueError('Founder changed kind')
                old[founder]+=n
            groups.append(dict(**group,old=old,lines=recent))
        result.append(dict(t=sample['t'],groups=groups))
    return result


TRAITS=['Yüzme','Algı','Kamuflaj','Kaçış','Sürü desteği']


def partition(initial,final,descent):
    """Partition mean shifts into lineage reweighting and within-lineage change."""
    def population(x):
        guard={key:v for key,*v in x.get('guard',[])}
        groups=[{} for _ in KINDS]
        for row in x['animals']:
            b=Small(*row)
            groups[b.kind][b.id]=[b.swim,b.sense,*guard.get(b.id,())]
        return groups
    result=[]
    for first,last in zip(population(initial),population(final),strict=True):
        if not last:
            result.append([])
            continue
        # Weight each 160k individual's starting attributes by how many
        # members of that line (including itself) remain at the endpoint.
        inherited=[first[descent.roots[key][0]] for key in last]
        def means(rows):
            return list(map(fmean,zip(*rows,strict=True)))
        result.append([dict(start=a,weighted=b,end=c,between=b-a,within=c-b)
                       for a,b,c in zip(means(first.values()),means(inherited),means(last.values()),strict=True)])
    return result


def extrema(values):
    lo,hi=min(values),max(values)
    return dict(low=lo,high=hi,lowAt=START+values.index(lo),highAt=START+values.index(hi))


def read_arm(folder,label,atlas,base,mode,future):
    info,source,baseline,roots=base
    name=f'V-Eco-{mode}-{label}-{future}-{START}-{END}'
    with closing(readonly(folder/(name+'.sqlite'))) as db:
        meta=metadata(db)
        shared=mode!='control'
        if (meta['run'],meta['parent'],meta['kind'],meta['start'],meta['end'],meta['status'],
                meta['food_web'],meta.get('future',0),meta['limit'],meta.get('ecology'))!=(
                name,info['run'],'experiment',START,END,'complete',4 if shared else 3,future,
                MAIN if shared else 506,configuration(mode) if shared else None):
            raise ValueError('Wrong treatment '+name)
        if any(meta[k]!=info[k] for k in (*SETTINGS,'web2','web3') if k not in ('limit','food_web')):
            raise ValueError('Parameter drift')
        digest,initial=snapshot(db,START)
        if digest!=meta['source_sha'] or (not shared and not future and digest!=source):
            raise ValueError('Checkpoint differs')
        validate_start(initial,baseline,mode,future)
        descent=Descent(atlas,continued=True)
        census=[]
        counters={}
        guard={}
        main_hits=[]
        marks={}
        last={}
        def observe():
            for row in db.execute('select * from steps order by t'):
                t=row['t']
                ev=json.loads(row['events'])
                w=ev['web']
                small=w['small']
                if row['pop']+row['eggs']>meta['limit']:
                    raise ValueError('Main population over limit')
                if w.get('room')!=([MAIN,MOBILE] if shared else None) or ('guard' in w)!=(mode=='race'):
                    raise ValueError('Unexpected ecology')
                full=None
                if t%1000==0:
                    marks[t],full=snapshot(db,t)
                    if t==END:
                        last.update(full['layers'])
                descent.update(t,ev,full)
                census.append([row['pop'],row['eggs'],row['plants'],*small['pop'],sum(small['pop'])])
                main_hits.append(row['cap_steps'])
                if t%100==0:
                    counters[t]=Counter(small['counts'])
                    guard[t]=w.get('guard')
                yield row
        data=analyze(observe(),atlas,4,END,start=START,shared_limit=MOBILE if shared else None)
        if len(census)!=END-START+1:
            raise ValueError('Incomplete observations')
        for s in data['samples']:
            s['guard']=guard[s['t']]
        for period in data['periods']:
            changes=counters[period['hi']].copy()
            changes.subtract(counters[period['lo']])
            period['defense']={k:changes[k] for k in STATS}
            period['mainHits']=main_hits[period['hi']-START]-main_hits[period['lo']-START]
        after=data['samples'][1:]
        measured=[s for s in after if s['observed'] is not None and s['isolation']['flags']['contact']]
        iso=dict(contacts=len(measured),
                 observed=max((s['observed'] for s in measured),default=None),
                 expected=max((s['isolation']['expected'] for s in after if s['isolation']['expected'] is not None),default=None),
                 testing=sum(all(s['isolation']['flags'].values()) for s in after),
                 duration=max(s['isolation']['duration'] for s in after),
                 states=Counter(s['state'] for s in after))
        data['selection']=partition(initial['layers'],last,descent)
        data.update(name=name,mode=mode,future=future,parent=info['run'],code=meta['code'],
                    source=source,anchors=marks,capacity=meta['limit'],isolation=iso,
                    census=census,extrema=[extrema(v) for v in zip(*census)],
                    combined=extrema([n+e for n,e,*_ in census]),ancestry=ancestry(descent,roots))
        return data


def collect(folder=ARCHIVES,futures=FUTURES):
    worlds=[]
    for (label,code),sea in zip(ARMS,NAMES,strict=True):
        with closing(readonly(folder/f'V-Web3-{label}-155000-{START}.sqlite')) as db:
            m=metadata(db)
            if m['survey']['geography']!=code:
                raise ValueError('Geography mismatch')
        atlas=(straits if code==STRAITS else basin)(m['contrast'])
        base=founders(folder,label,atlas)
        arms=[]
        for future in futures:
            for mode in MODES:
                arm=read_arm(folder,label,atlas,base,mode,future)
                arms.append(arm)
                print(arm['name'],arm['census'][-1],flush=True)
        worlds.append(dict(sea=sea,label=label,arms=arms,settings={k:m[k] for k in (*SETTINGS,'web2','web3')}))
    return dict(start=START,end=END,worlds=worlds,modes=MODES,futures=futures,labels=LABELS,
                census=CENSUS,traits=TRAITS,kinds=KINDS,groups=GROUPS,forms=FORMS,old=CAP,mobile=MOBILE,main=MAIN)


def outcomes(arm):
    period=arm['periods'][0]
    all_group=period['groups'][0]
    diet=all_group['energy']
    return dict(pop=all_group['pop'],small=arm['census'][-1][-1],
                hunted=all_group['hunts'],taken=all_group['small'],
                mainRate=period['rate'],smallRate=period['smallRate'],
                mainEnergy=100*diet[5],smallEnergy=100*sum(diet[6:]),
                mainSpecial=arm['family']['majorityRepeat'],smallSpecial=arm['smallFamily']['majorityRepeat'],
                episodes=period['episodes'],pack=period['kills'][2])


def comparisons(world):
    """Medians describe each treatment. Differences use matched streams first."""
    matched={mode:[outcomes(a) for a in world['arms'] if a['mode']==mode] for mode in MODES}
    summary=[]
    for i,mode in enumerate(MODES):
        members=[a for a in world['arms'] if a['mode']==mode]
        a=matched[mode]
        b=matched[MODES[i-1]]
        med={k:median(x[k] for x in a) for k in a[0]}
        differences={k:[x[k]-y[k] for x,y in zip(a,b,strict=True)] for k in med} if i else None
        lines=[]
        for k in range(4):
            groups=[x['ancestry'][-1]['groups'][k] for x in members]
            sets=[set(g['lines']) for g in groups]
            # JSON object keys become strings. Preserve numeric IDs in the
            # leaderboard both before and after reading back the saved report.
            tops=[sorted(int(r) for r,n in g['lines'].items() if n==g['dominant']) for g in groups]
            lines.append(dict(survived=sum(bool(s) for s in sets),common=len(set.intersection(*sets)),
                              union=len(set.union(*sets)),leaders=tops,sharedLeaders=sorted(set.intersection(*map(set,tops)))))
        summary.append(dict(median=med,delta=differences,lines=lines))
    return summary


def number(x):
    return str(round(x,5)).replace('.',',') if isinstance(x,float) else x


def tables(data):
    col=['Deniz','Koşul','Akış','Başlangıç hariç','Bitiş dahil']
    yield 'av_secim',col+['Grup','Özellik','İlk ortalama','Son soy ağırlıklı ilk ortalama',
        'Son ortalama','Soy payı değişimi katkısı','Soy içi değişim katkısı']
    yield 'av_savunma',col+['Canlı-adım','Başlangıç ana','Son ana','Doğum','Ölüm','Takip','Pusu','Ortak',
        'Ana av girişimi','Ana av / 100 bin','Küçük av','Küçük av girişimi','Küçük av / 100 bin',
        'Ana av enerjisi (%)','Küçük av enerjisi (%)','Ana sınır adımı','Ortak sınır adımı',
        'Engellenen bölünme','Kaçış hamlesi','Sürü engeli','Yeni türleşme','Durum','En ileri nesil','Kayıt']
    yield 'av_gruplari',col+['Grup','İlk','Son','Doğum','Ölüm','Ana av','Av kaybı','Küçük av',
        'Ana av enerjisi (%)','Küçük av enerjisi (%)']
    yield 'av_soylari',col+['Grup','İlk','Son','En az','En çok','Bölünme','Ana canlı avı','Yüzücü avı',
        'Yaş','Açlık','150 bin kurucu sayısı','160 bin soy sayısı','En büyük 160 bin soy payı (%)',
        'Kamuflaj','Kaçış','Sürü desteği']
    for w in data['worlds']:
        for a in w['arms']:
            for k,features in enumerate(a['selection']):
                for j,values in enumerate(features):
                    yield 'av_secim',[w['sea'],LABELS[MODES.index(a['mode'])],a['future'] or 'Kayıt',START,END,
                        GROUPS[k],TRAITS[j],*[values[key] for key in ('start','weighted','end','between','within')]]
            for p in a['periods']:
                prefix=[w['sea'],LABELS[MODES.index(a['mode'])],a['future'] or 'Kayıt',p['lo'],p['hi']]
                def energy(g):
                    e=g['energy']
                    return [100*e[5],100*sum(e[6:])] if e else [None,None]
                g=p['groups'][0]
                d=p['defense']
                yield 'av_savunma',prefix+[p['exposure'],g['start'],g['pop'],g['born'],g['died'],*p['kills'],
                    sum(p['attempts']),p['rate'],g['small'],p['smallAttempts'],p['smallRate'],*energy(g),
                    p['mainHits'],d['ceiling_ticks'] if a['mode']!='control' else None,d['blocked'],
                    d['bursts'],d['confused'],p['episodes'],p['state'],p['generation'],a['name']]
                for name,g in zip(['Ekotip A','Ekotip B',*FORMS],p['groups'][1:],strict=True):
                    yield 'av_gruplari',prefix+[name,g['start'],g['pop'],g['born'],g['died'],g['hunts'],
                        g['prey'],g['small'],*energy(g)]
                sample=a['samples'][(p['hi']-START)//100]
                groups=a['ancestry'][(p['hi']-START)//1000]['groups']
                for k,(name,q,g) in enumerate(zip(GROUPS,p['mobile'],groups,strict=True)):
                    guard=sample['guard'][k] if sample['guard'] else None
                    yield 'av_soylari',prefix+[name,q['start'],q['end'],q['low'],q['high'],q['born'],q['eaten'],
                        q['other'],q['age'],q['starved'],len(g['old']),len(g['lines']),
                        100*g['dominant']/q['end'] if q['end'] else None,*(guard or [None]*3)]


def export(data,folder=BASE):
    from contextlib import ExitStack
    history=folder/'history'
    (folder/'raporlar').mkdir(exist_ok=True,parents=True)
    history.mkdir(parents=True,exist_ok=True)
    for w in data['worlds']:
        w['comparison']=comparisons(w)
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    (history/'av_savunma.json').write_bytes((payload+'\n').encode())
    html=(ROOT/'contest.html').read_text('utf8').replace('/*DATA*/null',payload.replace('<','\\u003c'))
    (folder/'raporlar/Av-Savunma.html').write_bytes(html.encode())
    with ExitStack() as stack:
        writers={}
        for name,row in tables(data):
            if name not in writers:
                f=stack.enter_context((history/(name+'.csv')).open('w',encoding='utf-8-sig',newline=''))
                writers[name]=csv.writer(f,delimiter=';',lineterminator='\n')
            writers[name].writerow(map(number,row))


if __name__=='__main__':
    export(collect())
