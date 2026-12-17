"""Matched, resumable long runs on the three archived seas. One PRNG pair per worker."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
from time import perf_counter
from .atlas_trials import path_for
from .ocean import MAPS, experiment
from .playback import ROOT, Run, frame
from .trials import atomic, priority

OUT = ROOT/'experiments'/'long_sea'
FORK = 6000
END = 18000


def store(path, data):
    tmp = path.with_suffix('.partial')
    tmp.write_bytes(data)
    tmp.replace(path)


def snap(run, key, arm):
    path = OUT / f'{key}-{arm}-{run.w.step}.json.gz'
    store(path, run.freeze())
    return path


def checkpoint(key, arm, step):
    return OUT / f'{key}-{arm}-{step}.json.gz'


def simulate(job):
    key, arm, end, resume = job
    timer = perf_counter()
    name = f'{key}-{arm}'
    if resume:
        run = Run.load(checkpoint(key,arm,resume).read_bytes())
    elif arm == 'control':
        run = Run(experiment(key,73))
    else:
        from .niches import branch
        run = Run.load(checkpoint(key,'control',FORK).read_bytes())
        branch(run,arm)
        snap(run,key,arm)
    path = OUT / f'{name}.json'
    views = OUT / f'{name}.frames.gz'
    if resume:
        if not views.exists():
            raise ValueError('The sampled frames for this run are missing')
        frames = [f for f in json.loads(gzip.decompress(views.read_bytes())) if f['t']<=resume]
    else:
        frames = [frame(run.w)]
    while run.w.step < end:
        stop = run.advance(min(100,end-run.w.step))
        t = run.w.step
        if t==FORK and arm=='control':
            old = json.loads(path_for(key,73).read_text(encoding='utf8'))
            assert all(run.history[-1][k]==v for k,v in old['last'].items())
            assert run.w.pools[0].census()['zones']==old['samples'][-1]['zones']
        frames.append(frame(run.w))
        if t%1000==0 or t==end or stop:
            row = run.history[-1]
            atomic(path,dict(map=key,arm=arm,seed=73,history=run.history))
            print(name,t,row['pop'][0],row['gen'],row['state'],round(row['gap'] or 0,3),
                  round(perf_counter()-timer,1),flush=True)
        if t%3000==0 or t==end or stop:
            store(views,gzip.compress(json.dumps(frames,separators=(',',':')).encode(),3,mtime=0))
            snap(run,key,arm)
        if stop:
            break


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--arm',default='control',choices=['control','niche','random','nursery'])
    parser.add_argument('--end',type=int,default=END)
    parser.add_argument('--resume',type=int)
    parser.add_argument('--maps',nargs='+',choices=MAPS,default=list(MAPS))
    args=parser.parse_args()
    if args.end%100 or args.end<=max(args.resume or 0,FORK) or len(set(args.maps))!=len(args.maps):
        parser.error('Use unique maps and a multiple of 100 after the starting step')
    OUT.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(max_workers=3,initializer=priority) as pool:
        list(pool.map(simulate,[(k,args.arm,args.end,args.resume) for k in args.maps]))


if __name__=='__main__':
    main()
