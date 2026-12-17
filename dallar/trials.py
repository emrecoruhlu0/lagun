"""One process per arm. Simultaneous outputs are written to independent files."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from time import perf_counter
from reef.trials import priority, atomic
from reef.long_sea import store
from .engine import (ARMS, START, END, OUT, branch, pack, load, frame, screen,
                     save_path, save_view, video_path)


def run(task):
    arm,begin,end = task
    timer = perf_counter()
    if begin==START:
        r = branch(arm)
        v = screen(r)
    else:
        r = load(save_path(arm,begin).read_bytes())
        v = json.loads(gzip.decompress(video_path(arm).read_bytes()))
        v['frames'] = [f for f in v['frames'] if f['m']['t']<begin]
        v['meta'] = {int(k):obj for k,obj in v['meta'].items() if int(k)<=r.w.serial}
    while True:
        t = r.w.step
        f = frame(r,v['meta'])
        v['frames'].append(f)
        m = f['m']
        done = t==end or (m['pop']==0 and m['eggs']==0)
        if done or (t-START)%3000==0:
            store(save_path(arm,t),pack(r))
        if done or t%500==0 or t==START+60:
            series = [f['m'] for f in v['frames'] if f['m']['t']%100==0 or f['m']['t']==t]
            atomic(OUT/(arm+'.json'),series)
            print(arm,t,m['pop'],m['plants'],m['gen'],m['state'],round(perf_counter()-timer),flush=True)
        if done or t==START+60 or (t-START)%3000==0:
            save_view(arm,v)
        if done:
            return
        step = 1 if t<START+60 or t>=end-100 else min(100-t%100,end-100-t)
        r.advance(min(step,end-t))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('arms',nargs='*')
    parser.add_argument('--begin',type=int,default=START)
    parser.add_argument('--end',type=int,default=END)
    opt = parser.parse_args()
    arms = opt.arms or list(ARMS)
    if (not START<=opt.begin<opt.end or len(set(arms))!=len(arms)
            or any(a not in ARMS for a in arms)):
        parser.error('Invalid selection')
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=len(arms),initializer=priority) as pool:
        list(pool.map(run,[(arm,opt.begin,opt.end) for arm in arms]))

