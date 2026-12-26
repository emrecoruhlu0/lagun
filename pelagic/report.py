"""Check all data series, including both alternative placements, then export CSV."""
import csv
import gzip
import hashlib
import json
from statistics import fmean
from reef.long_sea import checkpoint
from .experiment import MAPS, ARMS, START, STOP, archive, views
from .branch import OUT, ROOT, resume, metrics
from .ridge import EXTENDED

BASE=ROOT.parent
COLS = ['t','pop','eggs','plants','born','lost','gen','originals','grazed','bottom','z','energy',
        'eco','buoyancy','dive','twilight','thermal','migration','baric','state','first','gap',
        'expected','observed','unique']
LABELS = ['Adım','Canlı','Yumurta','Bitki','Doğum','Ölüm','En ileri nesil','Aktarım kimlikleri',
          'Yenen bitki','Tabana yakın','Ort. derinlik','Enerji','Ekolojik uyum','Yüzdürme','Dalış',
          'Loş ışıkta görüş','Isı tercihi','Dikey göç','Basınç tercihi','Durum','İlk türleşme',
          'Grup farkı','Beklenen yalıtım','Gözlenen yalıtım','Farklı çapraz çift']
STATES = dict(single='Tek küme',diverged='Ayrışma',candidate='Aday',testing='İzleniyor',
              split='Türleşme',extinct='Tükendi')


def fmt(x):
    if isinstance(x,float):
        return str(round(x,6)).replace('.',',')
    return x


def cohorts(name,t,r):
    p, = r.w.pools
    for side in (False,True):
        g = [a for a in p.prey if (a.eco>=.5)==side]
        if not g:
            continue
        values = [fmean(getattr(a,k) for a in g) for k in ('z','eco','buoyancy','dive','twilight')]
        film = sum(a.film for a in g) if r.w.cfg.niches else None
        plankton = sum(a.plankton for a in g) if r.w.cfg.niches else None
        yield [name,t,'≥ 0,5' if side else '< 0,5',len(g),*values,film,plankton]


def export():
    names = [k+'-'+a for k in MAPS for a in ARMS]+['delta-niche-repeat1','delta-niche-repeat2']
    with (BASE/'veri/Okyanus-3D.csv').open('w',newline='',encoding='utf-8-sig') as stream, \
         (BASE/'veri/Okyanus-gruplar.csv').open('w',newline='',encoding='utf-8-sig') as group:
        w = csv.writer(stream,delimiter=';')
        gw = csv.writer(group,delimiter=';')
        w.writerow(['Deney',*LABELS,'Kesintisiz adım','Dönem sayısı','Grup çekirdek farkı',
                    'Çapraz deneme','Çapraz kabul','Grup içi deneme','Grup içi kabul',*[f'{x}–{x+5}' for x in range(0,30,5)]])
        gw.writerow(['Deney','Adım','Uyum grubu','Canlı','Ort. derinlik','Uyum','Yüzdürme',
                     'Dalış','Loş ışıkta görüş','Yosun öğünü','Plankton öğünü'])
        for name in names:
            key,arm,*repeat = name.split('-')
            rows = json.loads((OUT/(name+'.json')).read_bytes())
            end = rows[-1]['t']
            assert rows[0]['t']==START
            assert end==(EXTENDED if key=='ridge' else STOP) or rows[-1]['state']=='extinct'
            assert all(0<y['t']-x['t']<=100 for x,y in zip(rows,rows[1:]))
            assert len(rows)==1+(end-START+99)//100
            r=resume(archive(name,end).read_bytes())
            samples={h['step']:h for h in r.history}
            for m in rows:
                h=samples[m['t']]
                assert m['pop']==sum(m['bins'])==rows[0]['pop']+m['born']-m['lost']
                w.writerow([name,*[STATES[m[k]] if k=='state' else fmt(m[k]) for k in COLS],
                            h['duration'],h['episodes'],fmt(h['core']),h['tries'][1],h['yes'][1],
                            sum(h['tries'][::2]),sum(h['yes'][::2]),*m['bins']])
            assert metrics(r)==rows[-1]
            origin = r.w.pools[0].origin
            assert origin['source']==hashlib.sha256(checkpoint(key,arm,START).read_bytes()).hexdigest()
            h = [h for h in r.history if h['step']>=START]
            print(name,end,rows[-1]['gen'],rows[-1]['state'],rows[-1]['first'],
                  max(x['duration'] for x in h),rows[-1]['observed'],flush=True)
            if not repeat:
                video=json.loads(gzip.decompress(views(name).read_bytes()))
                assert [f['m'] for f in video['frames'] if f['m']['t']%100==0 or f['m']['t']==end]==rows
                assert all(f['m']['pop']==len(f['a']) and f['m']['eggs']==len(f['e'])
                           for f in video['frames'])
                assert all(str(a[0]) in video['meta'] for f in video['frames'] for a in f['a'])
                for t in (START,STOP,36000,36400,39000):
                    if t<end and archive(name,t).exists():
                        temp=resume(archive(name,t).read_bytes())
                        for row in cohorts(name,t,temp):
                            gw.writerow(list(map(fmt,row)))
            for row in cohorts(name,end,r):
                gw.writerow(list(map(fmt,row)))


if __name__=='__main__':
    export()
