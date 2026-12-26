"""Cross-check stored observations against checkpoints and export a tidy table."""
import csv
import hashlib
import gzip
import json
from .engine import ROOT,OUT,SOURCE,ARMS,START,END,load,stats,save_path,video_path

BASE=ROOT.parent
LABELS = {
    't':'Adım','pop':'Canlı','eggs':'Yumurta','plants':'Bitki','born':'Doğum','lost':'Ölüm',
    'gen':'En ileri hayvan nesli','originals':'İlk kimliklerden yaşayan','grazed':'Bitki öğünü',
    'bottom':'Tabana yakın','dark':'15 ve daha derin','z':'Ortalama derinlik','energy':'Ortalama enerji',
    'state':'Ayrışma durumu','observed':'Gözlenen yalıtım','expected':'Beklenen yalıtım',
    'sample':'Ölçüm adımı','gap':'Uyum farkı','unique':'Farklı çapraz çift',
    'episodes':'Yeni türleşme dönemi','duration':'Kesintisiz süre','cross':'Çapraz deneme',
    'accepted':'Çapraz kabul','within':'Grup içi deneme','paired':'Grup içi kabul',
    'film':'Yosun öğünü','plankton':'Plankton öğünü','cap_steps':'Nüfus sınırındaki adım',
    'depth0':'Düşük uyum ortalama derinlik','depth1':'Yüksek uyum ortalama derinlik',
    'n0':'Uyum < 0,5','n1':'Uyum ≥ 0,5','jaw0':'İlk grup çene','jaw1':'İkinci grup çene',
    'lift0':'İlk grup yüzdürme','lift1':'İkinci grup yüzdürme',
    'eco':'Ekolojik uyum','buoyancy':'Yüzdürme','dive':'Dalış','twilight':'Loş ışıkta görüş',
    'thermal':'Isı tercihi','migration':'Dikey göç','baric':'Basınç tercihi',
    'growth':'Büyüme','guard':'Savunma','reach':'Tohum yayma','shade':'Gölge uyumu',
    'guardSD':'Savunma standart sapması','roots':'Yaşayan bitki soyları','seedbank':'Tohum bankası',
    'plantGen':'En ileri bitki nesli','sprouts':'Çimlenme','guarded':'Engellenen ısırık',
    'contacts':'Isırık girişimi','withered':'Kendiliğinden ölen bitki','released':'Oluşan tohum',
    'expired':'Ömrü dolan tohum','reserves':'Bitki deposu',
    'signals':'Yayılan sinyal','gold':'Sinyal 1','blue':'Sinyal 2','listeners':'Tepki',
    'approach':'Yaklaşma kararı','avoid':'Uzaklaşma kararı','recognized':'Tanıdık gönderici',
    'lessons':'Güncelleme','fed_after':'Takip eden aralıkta beslenme','care':'Bakım işlemi',
    'transfer':'Aktarım öncesi verilen enerji','transmissions':'Öğrenilmiş etki taşıyan yumurta',
    'memory':'Kayıtlı birey ortalaması','association':'Sinyal puanlarının ortalama mutlak farkı',
    'display':'Sinyal verme','attend':'Dikkat','learn':'Öğrenme','remember':'Tanıma',
    'imprint':'Ebeveyn etkisi','provision':'Bakım eğilimi'}
STATES=dict(single='Tek küme',diverged='Ayrışma',candidate='Aday',testing='İzleniyor',
            split='Türleşme',extinct='Tükendi')


def cell(x):
    if isinstance(x,float):
        return str(round(x,6)).replace('.',',')
    return STATES.get(x,x)


def report():
    expected=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    reference=None
    all_rows=[]
    for arm in ARMS:
        rows=json.loads((OUT/(arm+'.json')).read_bytes())
        video=json.loads(gzip.decompress(video_path(arm).read_bytes()))
        assert video['fork']['digest']==expected
        first=video['frames'][0]
        base=[first[k] for k in ('a','b','s','e')]
        if reference is None:
            reference=base
        assert reference==base
        last=rows[-1]
        assert rows[0]['t']==START and (last['t']==END or last['state']=='extinct')
        assert rows==[f['m'] for f in video['frames'] if f['m']['t']%100==0 or f['m']['t']==last['t']]
        assert all(0<y['t']-x['t']<=100 for x,y in zip(rows,rows[1:]))
        for f in video['frames']:
            m=f['m']
            assert len(f['a'])==m['pop']==sum(m['bins'])==501+m['born']-m['lost']
            assert m['plants']==len(f['b']) and m['eggs']==len(f['e'])
            assert m['film']+m['plankton']==m['grazed']
            if arm.startswith('F'):
                assert len(f['flora'])==m['plants']==846+m['sprouts']-m['grazed']-m['withered']
                assert m['seedbank']==m['released']-m['sprouts']-m['expired']
            elif arm=='G':
                assert m['signals']==m['gold']+m['blue']
                assert m['listeners']==m['approach']+m['avoid']
                assert m['pop']==len(f['social'])
                assert all(len(video['meta'][str(a[0])])==18 for a in f['a'])
        run=load(save_path(arm,last['t']).read_bytes())
        assert stats(run)==last
        if arm.startswith('F'):
            p=run.w.pools[0]
            print('Roots incl. seeds',len({s[5] for s in p.seeds}|{b.root for b in p.plants}))
        print(arm,len(rows),last['t'],last['gen'],last['state'],last['episodes'],
              'max observed',round(max(x['observed'] or 0 for x in rows),4),flush=True)
        for m in rows:
            assert set(m)==(set(m)&set(LABELS))|{'bins'}
            all_rows.append([arm,*[cell(m.get(k)) for k in LABELS],*m['bins']])
    with (BASE/'veri/Dallar-3D.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream,delimiter=';')
        writer.writerow(['Kol',*LABELS.values(),*[f'{i}–{i+5}' for i in range(0,30,5)]])
        writer.writerows(all_rows)
    print(len(all_rows),'measurements verified')


if __name__=='__main__':
    report()
