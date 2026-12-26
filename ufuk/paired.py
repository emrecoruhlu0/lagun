"""Join verified continuations of the two fixed seas without repeating boundary events."""
from collections import Counter
from contextlib import closing
import csv
import json

from .journal import ARCHIVES, BASE, metadata, readonly, sha
from .geography import basin
from .straits import STRAITS, straits
from .survey import ARMS, START, END, SOURCE, aggregate, build

CUTS = (END, *range(105000,150001,3000))
FINAL = CUTS[-1]
SETTINGS = ('arm','limit','plant_limit','shape','contrast','rounds','brain_mode','seed',
            'food_web','web_seed','web_start','cuda','python','numpy','scipy','platform')


def parts(label):
    return [(f'V-{label}-{lo}-{hi}',lo,hi) for lo,hi in zip(CUTS,CUTS[1:])]


def key(label):
    return f'V-{label}-{END}-{FINAL}'


def checkpoint(db,t):
    checksum,raw=db.execute('select sha,content from anchors where t=?',(t,)).fetchone()
    if sha(raw)!=checksum:
        raise ValueError(f'Corrupt checkpoint at {t}')
    return checksum


def rows(folder,label,arm):
    """One initial census and one observation for each subsequent step."""
    parent=arm['parent']
    previous=arm['start_sha']
    minima={'pop':None,'plants':None}
    for i,(name,lo,hi) in enumerate(parts(label)):
        with closing(readonly(folder/(name+'.sqlite'))) as db:
            m=metadata(db)
            if (m['run'],m['parent'],m['status'],m['kind'],m['start'],m['end'],m['survey'])!=(
                    name,parent,'complete','experiment',lo,hi,arm['survey']):
                raise ValueError('Wrong branch or interval '+name)
            if not i:
                arm['params'].update(code=m['code'],source_hash=m['source_hash'])
            if any(m[k]!=v for k,v in arm['params'].items()):
                raise ValueError('Parameter or version drift '+name)
            if m['source_sha']!=previous or checkpoint(db,lo)!=previous:
                raise ValueError('Broken checkpoint chain '+name)
            previous=checkpoint(db,hi)
            arm['parts'].append(dict(run=name,start=lo,end=hi,sha=previous))
            parent=name
            sql='select t,pop,eggs,plants,generation,state,observed,events,positions from steps order by t'
            count=0
            for row in db.execute(sql):
                if row['t']!=lo+count:
                    raise ValueError('Step gap '+name)
                count+=1
                if i and count==1:
                    continue
                for field in minima:
                    if minima[field] is None or row[field]<minima[field]['value']:
                        minima[field]=dict(value=row[field],t=row['t'])
                yield row
            if count!=hi-lo+1:
                raise ValueError('Wrong step count '+name)
    arm['minima']=minima


def summary(series):
    # Only new observations count. The monitor also remembers pre-fork episodes.
    samples=series[1:]
    def peak(field):
        values=[(s['observed'] if field=='observed' else s['isolation'][field],s['t']) for s in samples]
        valid=[x for x in values if x[0] is not None]
        if valid:
            value,t=max(valid,key=lambda x:x[0])
            return dict(value=value,t=t)
    return dict(states=dict(Counter(s['state'] for s in samples)),
                episodes=samples[-1]['isolation']['episodes']-series[0]['isolation']['episodes'],
                peaks={k:peak(k) for k in ('observed','expected','gap','core','duration')},
                passed={k:sum(bool(s['isolation']['flags'][k]) for s in samples)
                        for k in samples[0]['isolation']['flags']})


def collect(folder=ARCHIVES):
    with closing(readonly(folder/(SOURCE+'.sqlite'))) as db:
        source=checkpoint(db,START)
    result=[]
    for label,world in ARMS:
        parent=f'V-{label}-{START}-{END}'
        survey=dict(source=source,geography=world,at=START)
        with closing(readonly(folder/(parent+'.sqlite'))) as db:
            m=metadata(db)
            if (m['run'],m['parent'],m['status'],m['start'],m['end'],m['survey'])!=(
                    parent,SOURCE,'complete',START,END,survey):
                raise ValueError('Unexpected founder branch '+parent)
            arm=dict(name=key(label),parent=parent,survey=survey,start_sha=checkpoint(db,END),
                     params={k:m[k] for k in SETTINGS},parts=[])
        atlas=(straits if world==STRAITS else basin)(m['contrast'])
        arm['atlas']=atlas.public(None)
        del arm['atlas']['flow']
        arm['series']=aggregate(rows(folder,label,arm),atlas,start=END,pairing=True)
        arm['summary']=summary(arm['series'])
        result.append(arm)
    if result[0]['params']!=result[1]['params']:
        raise ValueError('Different comparison settings')
    return result


def export(data):
    build(data,BASE/'raporlar/Turler-150000.html')
    target=BASE/'history'
    with (target/'turler_150000.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out,delimiter=';',lineterminator='\n')
        writer.writerow(['Deniz','Adım','Grup','Canlı','Doğum','Ölüm','Av','Av kaybı',
                         'Avdan enerji (%)','Ortanca nesil','Ortalama derinlik','Türleşme durumu'])
        def number(x):
            return '' if x is None else str(x).replace('.',',')
        for arm in data:
            for s in arm['series']:
                for label,g in zip(s['labels'],s['groups'],strict=True):
                    share=round(g['share']*100,4) if g['share'] is not None else None
                    writer.writerow([arm['atlas']['name'],s['t'],label,g['pop'],g['born'],g['died'],
                                     g['hunts'],g['prey'],number(share),number(g['generation']),
                                     number(g['depth']),s['state']])
    # Keep the spatial data in the self-contained map, not in the metrics file.
    metrics=[{**a,'atlas':a['atlas']['name'],'series':[
        {k:v for k,v in s.items() if k!='animals'} for s in a['series']]} for a in data]
    payload=json.dumps(metrics,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    (target/'straits_150000.json').write_bytes((payload+'\n').encode())


if __name__=='__main__':
    data=collect()
    export(data)
    for arm in data:
        print(arm['name'],arm['summary'])
