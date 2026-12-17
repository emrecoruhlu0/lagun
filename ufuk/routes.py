"""Count possible sensory-to-action paths without advancing an animal or changing its brain."""
from collections import Counter
from statistics import median
import gzip
import json
from .world import END,OUT,ARMS,views


def possible(graph,rounds=3):
    """Hidden nodes on a nonzero path that can reach an output within the time budget."""
    ni,no,nodes,edges=graph
    sensors=set(range(ni))
    actions=set(range(ni,ni+no))
    edges=[(a,b) for a,b,w in edges if w!=0 and b>=ni]
    signal=[sensors]
    for _ in range(rounds):
        signal.append(sensors|{b for a,b in edges if a in signal[-1]})
    useful=set()
    targets=actions
    for active in reversed(signal[:-1]):
        targets={a for a,b in edges if b in targets}
        useful.update(active & targets)
    return useful-(actions|sensors)


def measure(arm):
    if arm=='V':
        data=json.loads(gzip.decompress(views(arm).read_bytes()))
        frame=data['frames'][-1]
        ids=[str(a[0]) for a in frame['a']]
        step=frame['m']['t']
    else:
        data=json.loads(gzip.decompress((OUT/(arm+'.brain.gz')).read_bytes()))
        ids=list(data['networks'])
        step=END
    rows=[]
    for key in ids:
        g=data['networks'][key]
        rows.append(dict(id=int(key),hidden=len(g[2])-g[0]-g[1],possible=len(possible(g))))
    return dict(arm=arm,step=step,pop=len(rows),median_hidden=median(r['hidden'] for r in rows),
                median_possible=median(r['possible'] for r in rows),
                counts=dict(sorted(Counter(r['possible'] for r in rows).items())),animals=rows)


if __name__=='__main__':
    print(json.dumps([measure(a) for a in (*ARMS,'V')],separators=(',',':')))
