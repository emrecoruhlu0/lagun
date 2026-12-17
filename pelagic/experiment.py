"""Matched arms in independent processes. The original 2D paths are read-only."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from time import perf_counter
from reef.trials import atomic, priority
from reef.niches import is_attached
from reef.long_sea import store
from .branch import OUT, START, MAPS, ARMS, lift, freeze, resume, metrics, TRAITS

STOP = 30000


def snapshot(r,meta):
    p, = r.w.pools
    for a in p.prey+[e.child for e in p.eggs]:
        if a.id not in meta:
            meta[a.id] = [a.generation,a.parent,a.second_parent,round(a.eco,3),
                          round(a.signal,3),round(getattr(a,'jaw',.5),3),
                          *[round(getattr(a,k),3) for k in TRAITS]]
    return dict(m=metrics(r),
                a=[[a.id,round(a.x*100),round(a.y*100),round(a.z*100),
                    round(a.angle*100),round(a.vz*100),round(a.size*100),
                    round(a.energy),a.age] for a in p.prey],
                b=[[round(b.x*10),round(b.y*10),round(b.z*10),
                    int(is_attached(p.atlas,b.x,b.y))] for b in p.plants],
                e=[[e.child.id,round(e.child.x*100),round(e.child.y*100),
                    round(e.child.z*100),e.due] for e in p.eggs],
                s=[[round(s.x*10),round(s.y*10),round(s.z*10)] for s in p.scraps])


def archive(name,step):
    return OUT/f'{name}-{step}.ocean.gz'


def views(name):
    return OUT/f'{name}.frames.gz'


def movie(r):
    p, = r.w.pools
    return dict(origin=p.origin,bed=p.bed,atlas=p.atlas.public(r.w.cfg),meta={},frames=[])


def write_movie(name,video):
    store(views(name),gzip.compress(json.dumps(video,allow_nan=False,ensure_ascii=False,
                                              separators=(',',':')).encode(),4,mtime=0))


def run(job):
    key,arm,end,begin = job
    clock = perf_counter()
    name = key+'-'+arm
    if begin==START:
        r = lift(key,arm)
        store(archive(name,START),freeze(r))
        video = movie(r)
    else:
        r = resume(archive(name,begin).read_bytes())
        video = json.loads(gzip.decompress(views(name).read_bytes()))
        video['frames'] = [f for f in video['frames'] if f['m']['t']<begin]
        video['meta'] = {int(k):v for k,v in video['meta'].items()}
    while True:
        t = r.w.step
        f = snapshot(r,video['meta'])
        video['frames'].append(f)
        m = f['m']
        done = t>=end or m['pop']+m['eggs']==0
        if done or t%500==0 or t==START+80:
            atomic(OUT/(name+'.json'),[f['m'] for f in video['frames'] if f['m']['t']%100==0
                                      or f['m']['t']==t])
            write_movie(name,video)
            print(name,t,m['pop'],m['gen'],m['born'],m['state'],round(perf_counter()-clock),flush=True)
        if done or (t>begin and t%3000==0):
            store(archive(name,t),freeze(r))
        if done:
            return
        step = 1 if t<START+80 or t>=end-100 else min(100-t%100,end-100-t)
        r.advance(min(step,end-t))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--begin',type=int,default=START)
    parser.add_argument('--end',type=int,default=STOP)
    args = parser.parse_args()
    if args.end<=args.begin or args.begin<START:
        parser.error('Invalid run interval')
    OUT.mkdir(parents=True,exist_ok=True)
    jobs = [(k,a,args.end,args.begin) for a in ARMS for k in MAPS]
    with ProcessPoolExecutor(max_workers=args.workers,initializer=priority) as workers:
        list(workers.map(run,jobs))


if __name__=='__main__':
    main()
