"""Backfill only intervals bounded by archived Ufuk checkpoints. No overwrites."""
import argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
import json
import os
from time import perf_counter
from reef.trials import priority
from .world import path,load,OUT,frame,pack
from .journal import BASE,ARCHIVES,Journal,revision,sha


def rebuild(job):
    arm,t,version=job
    name=f'{arm}-{t}-{t+3000}'
    work=ARCHIVES/'.work'
    work.mkdir(exist_ok=True,parents=True)
    dst=ARCHIVES/(name+'.sqlite')
    if dst.exists():
        raise FileExistsError(dst)
    start=perf_counter()
    source=path(arm,t)
    data=source.read_bytes()
    rows={m['t']:m for m in json.loads((OUT/(arm+'.json')).read_bytes())}
    r=load(data)
    j=Journal(r,directory=work,name=name,kind='reconstructed',source=data,
              origin=source.relative_to(BASE).as_posix(),version=version)
    try:
        for when in range(t,t+3001,100):
            if r.w.step<when:
                j.advance(r,100,durable=False)
            m=frame(r,{})['m']
            if m!=rows[when]:
                raise ValueError((arm,when,[k for k in m if m[k]!=rows[when].get(k)]))
            if (when-t)%500==0:
                print(name,when,round(perf_counter()-start),flush=True)
        blob=pack(r)
        if blob!=path(arm,t+3000).read_bytes():
            raise ValueError(name+' end checkpoint differs')
    except BaseException:
        j.close('unverified')
        raise
    j.close('verified',end_sha=sha(blob),samples=31)
    os.rename(j.file,dst)
    print('Verified',name,round(perf_counter()-start),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--arms',nargs='+',default=['F2','A','G','V'],choices=['F2','A','G','V'])
    opts=parser.parse_args()
    version=revision()
    jobs=[(a,t,version) for a in opts.arms for t in
          ([66000] if a=='V' else range(54000,66000,3000))
          if not (ARCHIVES/f'{a}-{t}-{t+3000}.sqlite').exists()]
    with ProcessPoolExecutor(max_workers=opts.workers,initializer=priority) as pool:
        futures=[pool.submit(rebuild,job) for job in jobs]
        for f in as_completed(futures):
            f.result()
