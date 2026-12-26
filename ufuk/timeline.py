"""Read-only step browser for verified historical intervals and new experiments."""
import base64
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import gzip
import json
import re
import sqlite3
import subprocess
import zlib
import numpy as np
from .columns import pack,unpack
from .journal import BASE,ROOT,LOCAL,ARCHIVES,readonly,metadata,find_run,positions


def join_surveys(groups):
    """Offer each complete, archived 102400–150000 series as one continuous timeline."""
    from .paired import ARMS, key, parts
    for label,world in ARMS:
        chain=[]
        parent=f'V-{label}-100000-102400'
        for name,lo,hi in parts(label):
            g=groups.get(name)
            if not g or g['geography']!=world or not (ARCHIVES/(name+'.sqlite')).is_file():
                break
            p,=g['parts']
            if (p['parent'],p['first'],p['last'],p['status'])!=(parent,lo,hi,'complete'):
                break
            chain.append(p)
            parent=name
        else:
            merged=dict(groups[chain[0]['run']],key=key(label),parts=chain)
            for p in chain:
                del groups[p['run']]
            groups[merged['key']]=merged


def list_runs(local=LOCAL):
    groups={}
    for directory in (ARCHIVES,local):
        for file in sorted(directory.glob('*.sqlite')):
            if file.is_symlink() or (directory!=ARCHIVES and (ARCHIVES/file.name).exists()):
                continue
            try:
                with closing(readonly(file)) as db:
                    info=metadata(db)
                    if info.get('version')!=1:
                        continue
                    first,last,n=db.execute('SELECT min(t),max(t),count(*) FROM steps').fetchone()
                    if not n or last-first+1!=n:
                        continue
                    old=info['kind']=='reconstructed'
                    if old and info['status']!='verified':
                        continue
                    key=info['arm'] if old else file.stem
                    groups.setdefault(key,dict(key=key,arm=info['arm'],kind=info['kind'],
                        geography=info.get('survey',{}).get('geography'),
                        experiment=info.get('ecology',{}).get('experiment'),future=info.get('future'),
                        camouflage=info.get('camouflage',{}).get('effect'),
                        balanceStage=len(info.get('balance',{}).get('rules',[])),
                        rules=info.get('balance',{}).get('rules'),
                        founders=info.get('founders'),
                        webVersion=info.get('food_web'),mobileStage=len(info.get('web3',{}).get('rules',[])),
                        limit=info['limit'],rounds=info.get('rounds',3),mode=info.get('brain_mode','plain'),web=bool(info.get('food_web')),created=info['created'],parts=[]))['parts'].append(
                        dict(run=file.stem,first=first,last=last,status=info['status'],
                             code=info['code'],sha=info['source_sha'],parent=info.get('parent')))
            except (OSError,sqlite3.Error,KeyError,ValueError):
                continue
    join_surveys(groups)
    for group in groups.values():
        group['parts'].sort(key=lambda p:p['first'])
    return sorted(groups.values(),key=lambda g:(g['kind']!='experiment',g['kind']!='reconstructed',g['arm'],g['created']))


def history():
    try:
        log=subprocess.check_output(['git','--no-pager','log','-100','--format=%h%x09%cs%x09%s','--','.'],
             cwd=BASE,stderr=subprocess.DEVNULL,timeout=5)
        return [s.split('\t',2) for s in log.decode('utf8').splitlines() if s.count('\t')>=2]
    except (OSError,subprocess.SubprocessError):
        return []


def display_events(events):
    """Only the standalone HTML needs a smaller payload. Keep full journals and API."""
    events.pop('neural',None)
    events.pop('inherit',None)
    if 'web' in events:
        web=events['web']
        for key in ('traits','diets','gland','attempts','filtered','grown','predator_eaten','start','balance'):
            web.pop(key,None)
        if 'guard' in web:
            web['guard']=True
        if 'small' in web:
            counts=web['small']['counts']
            web['small']['counts']={k:counts[k] for k in ('shelter_escape','bursts','confused','ceiling_ticks',
                'switch_meals','recruited','ridge','habitat_gap') if k in counts}
            web['small'].pop('generation',None)
    return events


def table(group,local=LOCAL,heat=False):
    rows=[]
    counts=[]
    for idx,part in enumerate(group['parts']):
        with closing(readonly(find_run(part['run'],local))) as db:
            what='t,pop,eggs,plants,generation,births,deaths,energy,depth,seedbank,cap_steps,grazed,signals,observed,state,events'
            if heat:
                what+=',positions'
            for raw in db.execute(f'SELECT {what} FROM steps WHERE t<=? ORDER BY t',(part['last'],)):
                if rows and raw[0]==rows[-1][0]:
                    if list(raw[:15])!=rows[-1][:15]:
                        raise ValueError('Inconsistent segment boundary')
                    continue
                events=json.loads(raw[15])
                events.pop('film',None)
                rows.append([*raw[:15],display_events(events) if heat else events,idx])
                if heat:
                    agents=np.frombuffer(zlib.decompress(raw[16]),dtype=[('id','<u4'),('x','<u2'),('y','<u2'),('z','<u2')])
                    cell=np.minimum(agents['y']//1500,11)*20+np.minimum(agents['x']//1500,19)
                    counts.append(np.bincount(cell,minlength=240))
    if not heat:
        return dict(rows=rows,heat=None)
    # Lossless modular differences. Use wide cells if any original count exceeds 255.
    grid=np.asarray(counts)
    grid=grid.astype('u1' if grid.max()<=255 else '<u2')
    encoded=np.diff(grid,axis=0,prepend=np.zeros_like(grid[:1]))
    return dict(rows=rows,heat=base64.b64encode(encoded.tobytes()).decode(),cellBytes=grid.itemsize)


def query(q,local=LOCAL):
    if q.get('op')=='positions':
        file=find_run(q.get('run'),local)
        if type(q.get('t')) is not int:
            raise ValueError('step')
        with closing(readonly(file)) as db:
            row=db.execute('SELECT positions FROM steps WHERE t=?',(q['t'],)).fetchone()
            if row is None:
                raise ValueError('step')
            return positions(row[0])
    for group in list_runs(local):
        if group['key']==q.get('key'):
            return table(group,local)
    raise ValueError('Unknown run')


def comparison():
    # Only compare the original four A forks with the same horizon and source.
    results=[]
    for limit in (506,1024,2025,4096):
        file=ARCHIVES/f'A-{limit}-66000-67000.sqlite'
        if not file.exists():
            continue
        with closing(readonly(file)) as db:
            info=metadata(db)
            if info['status']!='complete' or info['limit']!=limit:
                continue
            minimum,when=db.execute('select plants,t from steps order by plants,t limit 1').fetchone()
            peak=db.execute('select max(pop) from steps').fetchone()[0]
            last=db.execute('select pop,plants,births,deaths from steps where t=67000').fetchone()
            first=db.execute('select births,deaths from steps where t=66000').fetchone()
            results.append(dict(key=file.stem,limit=limit,peak=peak,pop=last[0],food=last[1],
                minimum=minimum,when=when,births=last[2]-first[0],deaths=last[3]-first[1]))
    return results


def embed(group,local=LOCAL):
    """One run beside the standalone page: columnar rows and density, deflated, as ASCII."""
    data=table(group,local,heat=True)
    # Compare with what the previous JSON payload would have shown.
    rows=json.loads(json.dumps(data['rows']))
    heat=base64.b64decode(data['heat'])
    raw=pack(rows,heat)
    if unpack(raw)!=(rows,heat):
        raise ValueError('Packing is not lossless '+group['key'])
    # Five safe ASCII characters per four bytes. Avoid '<' in inline
    # scripts. Prefix the padding count for strict gzip readers.
    compressed=gzip.compress(raw,9,mtime=0)
    text=base64.b85encode(compressed,pad=True).decode().replace('<','.')
    return dict(cellBytes=data['cellBytes'],text=str((-len(compressed))%4)+text)


def script(key,data):
    """A data file. Pages opened from disk cannot fetch, but they can load scripts."""
    if not re.fullmatch('[A-Za-z0-9_-]+',key):
        raise ValueError('Unsafe file name '+key)
    return f'gecmisVerisi({json.dumps(key)},{json.dumps(data)})\n'


def write(folder,key,data):
    """Replace a data file only when its content changes, so Git keeps one copy per run."""
    raw=script(key,data).encode('ascii')
    target=folder/(key+'.js')
    if target.is_file() and target.read_bytes()==raw:
        return False
    out=target.with_suffix('.partial')
    out.write_bytes(raw)
    out.replace(target)
    return True


def export(key_group,folder,local):
    key,group=key_group
    return write(folder,key,embed(group,local))


def page(token=None,local=LOCAL,*,desktop=False,workers=1,folder=None):
    """The live page, or with token None the offline page and its data folder."""
    groups=list_runs(local)
    catalog=dict(groups=groups,log=history(),token=token,trials=comparison(),study=(BASE/'raporlar/Beyin-Deneyi.html').is_file(),
                 circuit=(BASE/'raporlar/Devre-80000.html').is_file(),
                 pulse=(BASE/'raporlar/Atim-75500.html').is_file(),evolution=(BASE/'raporlar/Evrim-75000.html').is_file())
    if desktop:
        catalog['desktop']=True
    if token is None:
        if folder is None:
            raise ValueError('The offline page needs a data folder')
        folder.mkdir(exist_ok=True)
        catalog['folder']=folder.name
        jobs=[(g['key'],g) for g in groups]
        if workers>1:
            with ProcessPoolExecutor(workers) as pool:
                changed=list(pool.map(export,jobs,[folder]*len(jobs),[local]*len(jobs)))
        else:
            changed=[export(j,folder,local) for j in jobs]
        extra=sorted({f.stem for f in folder.glob('*.js')}-{g['key'] for g in groups})
        print(sum(changed),'data files written,',len(changed)-sum(changed),'unchanged')
        if extra:
            print('Not used by the page:',*extra)
    payload=json.dumps(catalog,ensure_ascii=False).replace('<','\\u003c')
    return (ROOT/'timeline.html').read_text(encoding='utf8').replace('/*CATALOG*/null',payload)


if __name__=='__main__':
    # Portable exports never collect private live sessions.
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        from pathlib import Path
        result=page(local=Path(temp),workers=3,folder=BASE/'raporlar/Gecmis-veri')
    target=BASE/'raporlar/Gecmis.html'
    out=target.with_suffix('.partial')
    out.write_text(result,encoding='utf8')
    out.replace(target)
    print(target,target.stat().st_size)
