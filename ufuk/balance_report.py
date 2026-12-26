"""Read only validated checkpoints. One full series and four matched controls per sea."""
import csv
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
from statistics import fmean

from reef.model import TRIAL_WINDOW
from .balance import STAGES
from .contest_report import validate_start, snapshot, partition, TRAITS
from .ecology import MAIN, MOBILE, configuration
from .geography import basin
from .hunting import NAMES, SETTINGS
from .journal import metadata, readonly, sha, restore, ARCHIVES, ROOT, BASE
from .marathon import START, STOP, SPAN, run_name, proof_of_chain, pilot
from .mobile_traits import Descent
from .straits import straits, STRAITS
from .survey import ARMS, FORMS
from .survival import analyze, anchor, GROUPS
from .world import pack

RULES=['Av ve savunma','Yavru alanları','+ Besin geçişi','+ Sürü ve av','+ Habitat seçimi']
GROUP_NAMES=['Tüm ana canlılar','Ekotip A','Ekotip B',*FORMS]
KEYS=('switch_plans','switch_meals','school_turns','calls','recruited','home_turns','habitat_gap',
      'ridge','accessible','cross_zone','refuge_minnow','dodge_minnow','ceiling_ticks','bursts','confused')


def parts(label,stage,end):
    if not stage:
        yield f'V-Eco-race-{label}-0-160000-162000',START,START+SPAN
    elif stage<4:
        yield f'V-Bal{stage}-{label}-160000-161000',START,START+1000
    else:
        for lo in range(START,end,SPAN):
            yield run_name(label,lo),lo,lo+SPAN


def isolation(samples):
    # A missing contact window is never evidence of reproductive isolation.
    contacts=[s for s in samples if s['isolation']['flags']['contact'] and s['observed'] is not None]
    peak=max(contacts,key=lambda s:s['observed'],default=None)
    return dict(contacts=len(contacts),n=len(samples),states=Counter(s['state'] for s in samples),
                peak=peak['observed'] if peak else None,at=peak['t'] if peak else None,
                expected=max((s['isolation']['expected'] for s in samples if s['isolation']['expected'] is not None),default=None),
                passed={key:sum(s['isolation']['flags'][key] for s in samples) for key in samples[0]['isolation']['flags']},
                together=sum(all(s['isolation']['flags'].values()) for s in samples),
                duration=max(s['isolation']['duration'] for s in samples))


def branch(folder,label,stage,until,atlas,baseline,original):
    records=list(parts(label,stage,until))
    end=records[-1][2]
    descent=Descent(atlas,continued=True)
    out=dict(stage=stage,parts=[])
    census=[]
    values={}
    # Cross-check the simulator's rolling contact window from individual events.
    tries,yes=[0]*3,[0]*3
    total={}
    def stream():
        prev=None
        for name,lo,hi in records:
            file=folder/(name+'.sqlite')
            with closing(readonly(file)) as db:
                m=metadata(db)
                if stage==4:
                    prev=proof_of_chain(db,label,lo,prev)
                    if lo==START:
                        out['pilot']=pilot(db)
                        if not out['pilot']['passed']:
                            raise ValueError('Pilot gate failed')
                elif (m['run'],m['start'],m['end'],m['status'],m['kind'],m['parent'])!=(
                        name,lo,hi,'complete','experiment',original['run']):
                    raise ValueError('Incorrect matched branch '+name)
                treatment=dict(version=1,rules=list(STAGES[:stage])) if stage else None
                if (m.get('balance'),m.get('future',0),m['food_web'],m['limit'],m['ecology'])!=(
                        treatment,0,5 if stage else 4,MAIN,configuration('race')):
                    raise ValueError('Unexpected settings '+name)
                if any(m[k]!=original[k] for k in (*SETTINGS,'web2','web3') if k not in ('limit','food_web')):
                    raise ValueError('Baseline parameter drift '+name)
                out['parts'].append(dict(run=name,start=lo,end=hi,code=m['code'],source=m['source_sha'],
                                        digest=anchor(db,hi)[0],files=m['source_hash']))
                for row in db.execute('select * from steps where t>=? order by t',(lo+int(lo>START),)):
                    t=row['t']
                    if t!=START+len(census) or t>hi or row['pop']+row['eggs']>MAIN:
                        raise ValueError('Invalid observation')
                    ev=json.loads(row['events'])
                    web=ev['web']
                    small=web['small']
                    if t>START:
                        for k,ok,*_ in ev.get('mates',()):
                            tries[k]+=1
                            yes[k]+=ok
                    if t%100==0:
                        values[t]=Counter(small['counts']),row['cap_steps']
                        total[t]=[tries.copy(),yes.copy()]
                        if t-START>=TRIAL_WINDOW:
                            for key,old,current in zip(('tries','yes'),total[t-TRIAL_WINDOW],total[t],strict=True):
                                if [x-y for x,y in zip(current,old,strict=True)]!=ev['isolation'][key]:
                                    raise ValueError('Mating window differs')
                    full=None
                    if t%1000==0:
                        digest,full=snapshot(db,t)
                        if t==START:
                            if digest!=m['source_sha']:
                                raise ValueError('Start digest')
                            if stage:
                                if full['ufuk']!=11 or full['fork'].pop('balance')!=treatment:
                                    raise ValueError('Balance state')
                                full['ufuk']=10
                            validate_start(full,baseline,'race',0)
                            initial=full['layers']
                        if t==end:
                            final=full['layers']
                    descent.update(t,ev,full)
                    census.append((row['pop'],row['eggs'],row['plants']))
                    yield row
                if START+len(census)-1!=hi:
                    raise ValueError('Short interval '+name)
        out['traits']=partition(initial,final,descent)
        for entry in descent.maps:
            for g in entry['groups']:
                g['n']=len(g.pop('points'))
        out['roots']=descent.maps
    extra=[(t,t+width) for width in (SPAN,10000) if end-START>width
           for t in range(START,end-width+1,width)]
    data=analyze(stream(),atlas,4,end,start=START,shared_limit=MOBILE,extra_periods=extra)
    for p in data['periods']:
        lo,hi=p['lo'],p['hi']
        rows=census[lo-START+1:hi-START+1]
        change=values[hi][0].copy()
        change.subtract(values[lo][0])
        p.update(counters={k:change[k] for k in KEYS},cap=values[hi][1]-values[lo][1],
                 mates=[[x-y for x,y in zip(a,b,strict=True)] for a,b in zip(total[hi],total[lo],strict=True)],
                 low=min(n for n,e,b in rows),high=max(n for n,e,b in rows),peakCombined=max(n+e for n,e,b in rows),
                 meanPlants=round(fmean(b for n,e,b in rows),2),
                 iso=isolation(data['samples'][(lo-START)//100+1:(hi-START)//100+1]))
    # Check both endpoints and a point between anchors through the public replay path.
    file=folder/(records[-1][0]+'.sqlite')
    if stage==4:
        for t in (end-997,end):
            state=restore(file,t)
            if state.w.step!=t or (t==end and sha(pack(state))!=out['parts'][-1]['digest']):
                raise ValueError('Final restore '+label)
    out.update(data)
    return out


def collect(folder=ARCHIVES,until=STOP):
    if not START<until<=STOP or (until-START)%SPAN:
        raise ValueError('Only whole archived segments can be compared')
    worlds=[]
    for (label,code),name in zip(ARMS,NAMES,strict=True):
        parent=f'V-Web3-{label}-155000-160000'
        with closing(readonly(folder/(parent+'.sqlite'))) as db:
            info=metadata(db)
            if info['survey']['geography']!=code:
                raise ValueError('Wrong map')
            digest,baseline=snapshot(db,START)
        atlas=(straits if code==STRAITS else basin)(info['contrast'])
        arms=[]
        for stage in range(5):
            arm=branch(folder,label,stage,until,atlas,baseline,info)
            arms.append(arm)
            p=arm['periods'][0]
            print(label,stage,p['hi'],p['groups'][0]['pop'],p['kills'],p['episodes'],flush=True)
        worlds.append(dict(name=name,label=label,parent=parent,digest=digest,arms=arms))
    return dict(start=START,end=until,worlds=worlds,main=MAIN,mobile=MOBILE,
                rules=RULES,groups=GROUP_NAMES,small=GROUPS,traits=TRAITS)


def export(data,folder=BASE):
    history=folder/'history'
    (folder/'raporlar').mkdir(exist_ok=True,parents=True)
    history.mkdir(exist_ok=True,parents=True)
    payload=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    slug='denge_'+str(data['end'])
    (history/(slug+'.json')).write_bytes((payload+'\n').encode())
    page=(ROOT/'balance.html').read_text('utf8').replace('/*DATA*/null',payload.replace('<','\\u003c'))
    (folder/'raporlar'/f"Denge-{data['end']}.html").write_bytes(page.encode())
    def table(suffix,names,source):
        with (history/(slug+'_'+suffix+'.csv')).open('w',encoding='utf-8-sig',newline='') as file:
            writer=csv.writer(file,delimiter=';',lineterminator='\n')
            writer.writerow(['Deniz','Birikimli aşama',*names])
            for world in data['worlds']:
                for a in world['arms']:
                    for row in source(a):
                        writer.writerow([world['name'],str(a['stage'])+' '+RULES[a['stage']]]+
                            ['' if x is None else str(round(x,6)).replace('.',',') if isinstance(x,float) else x for x in row])
    def sample(a):
        for s in a['samples']:
            iso=s['isolation']
            yield [s['t'],s['state'],s['generation'],s['groups'][0]['pop'],s['eggs'],s['plants'],*s['small'],
                   *iso['sizes'],iso['gap'],iso['core'],iso['expected'],s['observed'],int(iso['flags']['contact']),
                   iso['tries'][1],iso['yes'][1],iso['unique'],iso['duration'],iso['episodes']-a['samples'][0]['isolation']['episodes']]
    table('yalitim',['Adım','Durum','En ileri nesil','Ana','Yumurta','Üretici',*GROUPS,'Yetişkin A','Yetişkin B',
        'Ortalama farkı','Çekirdek farkı','Beklenen','Gözlenen','Yeterli temas','A×B denemesi','A×B kabul',
        'Farklı çift','Kesintisiz adım','Yeni olay'],sample)
    def groups(a):
        for p in a['periods']:
            for name,g in zip(GROUP_NAMES,p['groups'],strict=True):
                yield [p['lo'],p['hi'],name,g['start'],g['pop'],g['born'],g['died'],g['hunts'],g['prey'],g['small'],
                       g['energy'][5] if g['energy'] else None,sum(g['energy'][6:]) if g['energy'] else None]
    table('gruplar',['Başlangıç hariç','Bitiş dahil','Grup','İlk','Son','Doğum','Ölüm','Av','Av kaybı','Küçük av',
         'Ana av enerji payı','Küçük av enerji payı'],groups)
    def mobile(a):
        for p in a['periods']:
            for name,g in zip(GROUPS,p['mobile'],strict=True):
                yield [p['lo'],p['hi'],name,g['start'],g['end'],g['born'],g['eaten'],g['other'],g['starved'],
                       g['age'],g['low'],g['mean'],g['high'],g['shelter']]
    table('kucuk',['Başlangıç hariç','Bitiş dahil','Grup','İlk','Son','Doğum','Ana canlılara av','Yüzücüye av',
         'Açlık','Yaş sınırı','Alt','Ortalama','Üst','Sığınak payı'],mobile)
    def summary(a):
        for p in a['periods']:
            yield [p['lo'],p['hi'],p['low'],p['meanPop'],p['high'],p['cap'],p['exposure'],*p['attempts'],*p['kills'],
                   p['rate'],p['smallRate'],p['episodes'],p['iso']['duration'],*[p['counters'][k] for k in KEYS]]
    table('ozet',['Başlangıç hariç','Bitiş dahil','Alt','Ortalama','Üst','Sınıra ulaşan adım','Canlı-adım',
         'Takip denemesi','Pusu denemesi','Ortak deneme','Takip avı','Pusu avı','Ortak av','100 bin başına av',
         '100 bin başına küçük av','Yeni yalıtım olayı','Kesintisiz adım',*KEYS],summary)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--until',type=int,default=STOP)
    parser.add_argument('--out',type=Path,default=BASE)
    args=parser.parse_args()
    export(collect(until=args.until),args.out)
