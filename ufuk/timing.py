"""Time CPU methods non-overlapping where possible. Exclude loading and sampling."""
import json
from contextlib import ExitStack
from time import perf_counter
from unittest.mock import patch
from statistics import median
from .world import ROOT, ARMS, load, path


def measure(arm, n=30):
    r=load(path(arm,57000).read_bytes())
    p,=r.w.pools
    r.advance(2)
    durations={}
    def watch(name,method):
        def timed(*args,**kwargs):
            t=perf_counter()
            try:
                return method(*args,**kwargs)
            finally:
                durations[name]+=perf_counter()-t
        return timed
    names=('cache_frame_data','update_plants','update_agents','manage_population','feed','update_pheromones')
    steps=[]
    with ExitStack() as stack:
        for name in names:
            stack.enter_context(patch.object(p,name,watch(name,getattr(p,name))))
        for _ in range(n):
            durations=dict.fromkeys(names,0.)
            t=perf_counter()
            r.advance(1)
            durations['total']=perf_counter()-t
            steps.append(durations)
    result={k:round(1000*median(row[k] for row in steps),3) for k in steps[0]}
    print(arm,result,flush=True)
    return result


if __name__=='__main__':
    (ROOT/'timing.json').write_text(json.dumps({k:measure(k) for k in ARMS},indent=2))
