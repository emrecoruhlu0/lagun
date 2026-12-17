"""Three independent random streams, one world per process."""
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
import gzip
import json
from reef.long_sea import store
from reef.trials import atomic,priority
from dallar.engine import screen
from .world import ARMS,OUT,START,END,fork,frame,pack,path,load,views


def write(arm,data):
    out=json.dumps(data,allow_nan=False,ensure_ascii=False,separators=(',',':'))
    store(views(arm),gzip.compress(out.encode(),3,mtime=0))


def simulate(args):
    arm,begin,end=args
    start=perf_counter()
    if arm=='V':
        from .fauna import begin as spawn
        from .neural import listen,capture
        assert begin==END
        r=spawn()
        v=screen(r)
        v['networks']={}
    elif begin==START:
        r=fork(arm)
        v=screen(r)
    else:
        r=load(path(arm,begin).read_bytes())
        v=json.loads(gzip.decompress(views(arm).read_bytes()))
        v['frames']=[f for f in v['frames'] if f['m']['t']<begin]
        v['meta']={int(k):x for k,x in v['meta'].items() if int(k)<=r.w.serial}
    prev=r.monitor.episodes
    while True:
        t=r.w.step
        f=frame(r,v['meta'])
        if arm=='V':
            capture(r.w.pools[0],f,v['networks'])
        m=f['m']
        v['frames'].append(f)
        done=t==end or m['state']=='extinct'
        snap=done or (t-START)%3000==0 or r.monitor.episodes>prev
        prev=r.monitor.episodes
        if done or t%500==0 or t==START+40:
            atomic(OUT/(arm+'.json'),[u['m'] for u in v['frames']
                                     if u['m']['t']%100==0 or u['m']['t']==t])
            print(arm,t,m['pop'],m['plants'],m['gen'],m['outside'],m['state'],round(perf_counter()-start),flush=True)
        if snap:
            store(path(arm,t),pack(r))
        if snap or t==START+40:
            write(arm,v)
        if done:
            return
        stride=1 if t<START+40 or t>=end-70 else min(100-t%100,end-70-t)
        n=min(stride,end-t)
        if arm=='V':
            if n>1:
                r.advance(n-1)
            listen(r.w.pools[0])
            n=1
        r.advance(n)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('arms',nargs='*')
    parser.add_argument('--begin',type=int,default=START)
    parser.add_argument('--end',type=int,default=END)
    args=parser.parse_args()
    arms=args.arms or ARMS
    if not START<=args.begin<args.end or any(k not in ARMS for k in arms) or len(arms)!=len(set(arms)):
        parser.error('Invalid interval or arm')
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=len(arms),initializer=priority) as pool:
        list(pool.map(simulate,[(k,args.begin,args.end) for k in arms]))

