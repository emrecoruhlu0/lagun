"""Create the paired, offline comparison. Never rerun an experiment to draw a plot."""
import argparse
import csv
import gzip
import json
import math
from statistics import mean
from .long_sea import checkpoint, END, FORK, OUT
from .playback import ROOT, Run, compress
from .isolation import ADULT, assay
from .ocean import MAPS

ARMS=('control','niche')


def by_jaw(w):
    """Retrospective, descriptive split using the archived feeding trait, not the mate cue."""
    accepted=[0,0]
    tries=[0,0]
    for _,_,ok,i,j in w.attempts:
        ij=[w.archive[v]['niche']['jaw'] for v in (i,j)]
        k=int((ij[0]>=.5)!=(ij[1]>=.5))
        accepted[k]+=ok
        tries[k]+=1
    observed=None
    if min(tries)>0 and accepted[0]:
        observed=1-(accepted[1]/tries[1])/(accepted[0]/tries[0])
    return dict(accepted=accepted,tries=tries,observed=observed)


def diagnostics(sea):
    adults=[a for a in sea.prey if a.age>=ADULT]
    enough=[a for a in adults if a.film+a.plankton>=10]
    ratios=[a.film/(a.film+a.plankton) for a in enough]
    jaws=[a.jaw for a in enough]
    corr=None
    if len(enough)>1:
        xm,ym=mean(jaws),mean(ratios)
        den=math.sqrt(sum((x-xm)**2 for x in jaws)*sum((y-ym)**2 for y in ratios))
        if den:
            corr=sum((x-xm)*(y-ym) for x,y in zip(jaws,ratios))/den
    return dict(nursery=assay(adults,'nursery'), jawDiet=corr, byJaw=by_jaw(sea.lab),
                count=len(enough), atCap=sea.tally['cap_steps'])


def gather(key,arm,end):
    stem=OUT/f'{key}-{arm}.frames.gz'
    run=Run.load(checkpoint(key,arm,end).read_bytes())
    history={t['step']:t for t in run.history}
    frames=[]
    for f in json.loads(gzip.decompress(stem.read_bytes())):
        if not FORK<=f['t']<=end:
            continue
        m=history[f['t']]
        pool=f['pools'][0]
        assert m['pop']==[len(pool['a'])] and f['gen']==m['gen'] and f['born']==m['births']
        # Archive contains all prior generations, including those no longer alive.
        points=[[*a[1:5],round(run.w.archive[a[0]]['eco']*1000)] for a in pool['a']]
        frames.append(dict(t=f['t'],a=points,gen=f['gen'],born=f['born'],eggs=len(pool['e']),
                          gap=m['gap'],core=m['core'],fit=m['expected'],obs=m['observed'],
                          checks=list(m['flags'].values()),status=m['state'],first=m['first'],
                          duration=m['duration'],tries=m['tries'],yes=m['yes'],pairs=m['unique'],
                          groups=m['sizes'],niche=m.get('niche')))
    assert [f['t'] for f in frames]==list(range(FORK,end+1,100))
    return dict(frames=frames,extra=diagnostics(run.w.pools[0]) if arm=='niche' else None,
                atlas=run.w.pools[0].atlas.public(run.w.cfg))


def build(end=END,preview=False):
    dest,tables=(OUT,OUT) if preview else (ROOT.parent/'raporlar',ROOT.parent/'veri')
    bundle={}
    csvrows=[]
    for key,label in MAPS.items():
        item={arm:gather(key,arm,end) for arm in ARMS}
        item['atlas']=item['control'].pop('atlas')
        assert item['niche'].pop('atlas')==item['atlas']
        initial,alt=(item[arm]['frames'][0] for arm in ARMS)
        assert initial['a']==alt['a'] and initial['eggs']==alt['eggs']
        for arm in ARMS:
            frames=item[arm]['frames']
            last=frames[-1]
            print(label,arm,last['t'],len(last['a']),last['gen'],last['first'],item[arm]['extra'])
            for f in frames:
                m=f.get('niche') or {}
                csvrows.append([label,arm,f['t'],len(f['a']),f['eggs'],f['born'],f['gen'],
                                f['gap'],f['core'],f['fit'],f['obs'],f['pairs'],f['tries'][1],f['yes'][1],
                                *[int(v) for v in f['checks']],f['duration'],f['first'],
                                *m.get('diet',[None]*3),m.get('jaw'),m.get('jawSpread'),
                                m.get('fidelity'),m.get('plasticity'),m.get('selectivity')])
        bundle[key]=compress(item)
    with (tables/'Nisler.csv').open('w',newline='',encoding='utf-8-sig') as out:
        wr=csv.writer(out,delimiter=';')
        wr.writerow(['Harita','Kol','Adım','Canlı','Yumurta','Doğum','Nesil','Fark','Merkez boşluğu',
                     'Beklenen yalıtım','Gözlenen yalıtım','Farklı karşı çift','Çapraz girişim',
                     'Çapraz kabul','İki küme','Ortak alan','Karşılaşma','Yalıtım','İki nesil',
                     'Kesintisiz süre','İlk doğrulama','Plankton','Karışık','Yosun','Besin işleme',
                     'İşleme std','Habitat takibi','Gelişim etkisi','Seçicilik'])
        for row in csvrows:
            wr.writerow([str(round(v,7)).replace('.',',') if isinstance(v,float) else v for v in row])
    def source(name):
        return (ROOT/'static'/name).read_text(encoding='utf8')
    body=source('niches.html').replace('/*FLOOR*/',source('shelf.js')).replace('/*PANEL*/',source('niches.js'))
    body=body.replace('/*BUNDLE*/null',json.dumps(bundle)).replace('/*THEME*/',source('niches.css'))
    (dest/'Nisler.html').write_text(body,encoding='utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',type=int)
    args=parser.parse_args()
    build(args.preview or END,bool(args.preview))
