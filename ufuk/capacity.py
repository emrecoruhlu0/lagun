"""Reproducible CPU load test, never creates animals in scientific runs."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import platform
from statistics import median
from time import perf_counter
import sys
import subprocess

from .world import path,load,configure_capacity,ROOT
from .journal import observation,revision
from reef.trials import atomic


def synthetic(n):
    data=path('A',66000).read_bytes()
    r=load(data)
    p=r.w.pools[0]
    configure_capacity(p,n)
    founders=list(p.prey)
    # Retain the one pending egg. Stagger independent copies across the periodic sea.
    for j in range(n-len(p.eggs)-len(founders)):
        a=deepcopy(founders[j%len(founders)])
        layer=j//len(founders)+1
        a.x=(a.x+layer*114.593)%p.width
        a.y=(a.y+layer*74.558)%p.height
        a.z=p.bound(a,a.z)
        a.id=r.w.new_id()
        a.parent=a.second_parent=None
        a.kin=frozenset([a.id])
        p.prey.append(a)
        r.w.register(a,p.side_at(a.x),r.w.step-a.age)
    return r,hashlib.sha256(data).hexdigest()


def run(n,steps):
    import psutil
    r,digest=synthetic(n)
    p=r.w.pools[0]
    process=psutil.Process()
    log=[]
    ids,_=observation(r,None)
    for _ in range(steps):
        start=perf_counter()
        r.advance(1)
        ms=(perf_counter()-start)*1000
        ids,obs=observation(r,ids)
        log.append(dict(step=r.w.step,ms=round(ms,3),animals=len(ids),eggs=len(p.eggs),
                        plants=len(p.plants),digest=obs[-1].hex()))
    times=[k['ms'] for k in log]
    info=process.memory_info()
    result=dict(capacity=n,mean_ms=round(sum(times)/steps,3),median_ms=round(median(times),3),
                p95_ms=sorted(times)[int(.95*(steps-1))],max_ms=max(times),
                steps_per_s=round(1000*steps/sum(times),2),source=digest,
                peak_mb=round(getattr(info,'peak_wset',info.rss)/2**20),log=log)
    print(json.dumps(result))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--size',type=int)
    ap.add_argument('--steps',type=int,default=100)
    ap.add_argument('--name',choices=['capacity','pilot'],default='capacity')
    opts=ap.parse_args()
    if opts.size:
        run(opts.size,opts.steps)
    else:
        result=dict(date=datetime.now(timezone.utc).isoformat(),code=revision(),
                    machine=platform.processor(),python=sys.version.split()[0],runs=[])
        dest=ROOT/'experiments'/(opts.name+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
        dest.parent.mkdir(parents=True,exist_ok=True)
        print(dest,flush=True)
        for n in (506,1024,2025,4096):
            data=subprocess.check_output([sys.executable,'-X','utf8','-m','ufuk.capacity',
                                          '--size',str(n),'--steps',str(opts.steps)])
            row=json.loads(data)
            print(n,row['steps_per_s'],row['mean_ms'],row['peak_mb'],row['log'][-1]['animals'],flush=True)
            result['runs'].append(row)
            atomic(dest,result)
