"""Export and audit paired series, replay data and final states."""
import csv
import hashlib
import gzip
import json
from dallar.report import LABELS,cell
from .geography import LANDMARKS
from .world import ROOT,OUT,ARMS,START,END,load,frame,path,views,source
from .fauna import FINISH

COLUMNS={**LABELS,'outside':'İlk alan dışında','occupied':'Dolu hücre','core':'Çekirdek farkı',
         'mutations':'Gövde mutasyonu'}
CHECKS=['clusters','assay','contact','isolation','offspring']
FORMS=['Ok yüzgeçli','Vatoz','Şerit','Balon']


def report():
    table=[]
    for arm in (*ARMS,'V'):
        variant=arm=='V'
        rows=json.loads((OUT/(arm+'.json')).read_bytes())
        v=json.loads(gzip.decompress(views(arm).read_bytes()))
        origin=path('A',END) if variant else source(arm)
        fork=v['fork']
        assert fork['digest']==hashlib.sha256(origin.read_bytes()).hexdigest()
        assert fork['arm']==arm
        first,last=rows[0],rows[-1]
        start,stop=(END,FINISH) if variant else (START,END)
        assert [m['t'] for m in rows]==list(range(start,stop+1,100))
        assert rows==[f['m'] for f in v['frames'] if f['m']['t']%100==0]
        assert v['frames'][-71]['m']['t']==stop-70
        for f in v['frames']:
            m=f['m']
            assert len(f['a'])==m['pop']==sum(m['bins'])==fork['pop']+m['born']-m['lost']
            assert m['plants']==len(f['b']) and m['eggs']==len(f['e'])
            assert m['film']+m['plankton']==m['grazed']
            assert 0<=m['outside']<=m['pop'] and m['occupied']<=240
            if arm=='F2':
                assert len(f['flora'])==m['plants']==fork['plants']+m['sprouts']-m['grazed']-m['withered']
                assert m['seedbank']==fork['seedbank']+m['released']-m['sprouts']-m['expired']
            if arm=='G':
                assert m['signals']==m['gold']+m['blue']
                assert m['listeners']==m['approach']+m['avoid']
                assert m['pop']==len(f['social'])
            if variant:
                assert sum(m['forms'])==m['pop']
                assert all(str(a[0]) in v['networks'] for a in f['a'])
                assert all(len(x)==v['networks'][key][0] for key,x in f['inputs'].items())
        r=load(path(arm,stop).read_bytes())
        restored=frame(r,{})['m']
        assert restored==last,[(k,restored[k],val) for k,val in last.items() if restored[k]!=val]
        assert [h['state'] for h in r.history if h['step']>=start]==[m['state'] for m in rows]
        peak=max((m for m in rows if m['flags']['contact']),key=lambda m:m['observed'] or -1)
        print(arm,first['gen'],last['gen'],last['episodes'],peak['t'],peak['observed'],flush=True)
        for m in rows:
            assert not set(m)-set(COLUMNS)-{'forms','formDepth','adults','flags','bins','sites'}
            table.append([arm,*[cell(m.get(k)) for k in COLUMNS],*m['bins'],*m['adults'],
                         *[int(m['flags'][k]) for k in CHECKS],*m['sites'],*m.get('forms',[None]*4),
                         *map(cell,m.get('formDepth',[None]*4))])
        del v,r
    with (ROOT.parent/'veri/Ufuk-3D.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream,delimiter=';')
        writer.writerow(['Kol',*COLUMNS.values(),*[f'{i}–{i+5}' for i in range(0,30,5)],
            'Düşük uyumlu yetişkin','Yüksek uyumlu yetişkin','Gruplar yeterli','Beklenen yeterli',
            'Temas yeterli','Gözlenen yeterli','Yavru yeterli',*[name for name,x,y in LANDMARKS],
            *FORMS,*[name+' ort. derinlik' for name in FORMS]])
        writer.writerows(table)
    print(len(table),'observations verified')


if __name__=='__main__':
    report()
