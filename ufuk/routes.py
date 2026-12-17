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


def influence(graph,inputs):
    """Mute one hidden node at a time on an independent copy. No mutations to the recording."""
    import numpy as np
    from brain import EvolvableBrain
    if inputs is None:
        return None
    b=EvolvableBrain()
    b.input_size,b.output_size,b.nodes,edges=graph
    b.connections={(a,c):w for a,c,w in edges}
    b.compile_edges()
    baseline=np.asarray(b.forward(inputs))
    src,_,weights,_=b._edges
    changed={}
    for node in b.nodes:
        if node<b.input_size+b.output_size:
            continue
        mask=src==node
        saved=weights[mask]
        weights[mask]=0
        delta=float(np.max(np.abs(baseline-b.forward(inputs))))
        weights[mask]=saved
        if not np.isfinite(delta):
            raise ArithmeticError(node)
        if delta>1e-6:
            changed[node]=delta
    if not changed.keys()<=possible(graph):
        raise ValueError('Unexpected path to an output')
    return changed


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
        effect=influence(g,(frame if arm=='V' else data)['inputs'].get(key))
        rows.append(dict(id=int(key),hidden=len(g[2])-g[0]-g[1],possible=len(possible(g)),effect=effect))
    samples=[len(r['effect']) for r in rows if r['effect'] is not None]
    return dict(arm=arm,step=step,pop=len(rows),median_hidden=median(r['hidden'] for r in rows),
                sampled=len(samples),decision_step=step if arm=='V' else step+1,
                median_changed=median(samples) if samples else None,unchanged=samples.count(0),
                median_possible=median(r['possible'] for r in rows),
                counts=dict(sorted(Counter(r['possible'] for r in rows).items())),animals=rows)


if __name__=='__main__':
    print(json.dumps([measure(a) for a in (*ARMS,'V')],separators=(',',':')))
