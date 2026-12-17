"""Paired evaluation on frozen inputs. This never advances a world or changes its RNG."""
from itertools import combinations
from statistics import median
import gzip
import json
import numpy as np
from brain import EvolvableBrain
from .routes import possible
from .world import ARMS,OUT,END,ROUNDS,views
from .journal import revision,sha

EPS=1e-6
MARK=.05
PAIRS=list(combinations(ROUNDS,2))


def brain(graph):
    b=EvolvableBrain()
    b.input_size,b.output_size,b.nodes,edges=graph
    b.connections={(i,j):w for i,j,w in edges}
    b.compile_edges()
    return b


def decision(b,x,n):
    b.rounds=n
    out=np.asarray(b.forward(x))
    if out.shape!=(5,) or not np.isfinite(out).all():
        raise ValueError('Invalid outputs')
    return out


def probe_input(graph,x):
    b=brain(graph)
    src,_,weights,_=b._edges
    scores={}
    for n in ROUNDS:
        y=decision(b,x,n)
        last=decision(b,x,n-1)
        paths=possible(graph,n)
        effect={}
        # Nodes outside an input-to-output path cannot participate in n synchronous passes.
        for i in sorted(paths):
            mask=src==i
            saved=weights[mask]
            weights[mask]=0
            diff=float(np.abs(decision(b,x,n)-y).max())
            weights[mask]=saved
            if diff>EPS:
                effect[str(i)]=diff
        scores[n]=dict(y=y.tolist(),paths=len(paths),effects=effect,residual=float(np.abs(last-y).max()))
    return scores


def compare(y,z):
    delta=np.abs(y-z)
    biggest=delta.max(axis=1)
    return dict(count=len(y),changed=int((biggest>EPS).sum()),large=int((biggest>MARK).sum()),
        median=float(np.median(biggest)),mean=float(np.mean(biggest)),p90=float(np.quantile(biggest,.9)),
        by_channel=(delta>MARK).sum(axis=0).tolist(),mean_abs=delta.mean(axis=0).tolist(),
        reversals=((y[:,:2]*z[:,:2]<0)&(np.minimum(np.abs(y[:,:2]),np.abs(z[:,:2]))>MARK)).sum(axis=0).tolist(),
        switches=((y[:,2:]>.5)!=(z[:,2:]>.5)).sum(axis=0).tolist())


def summary(rows):
    outputs={n:np.array([r['scores'][n]['y'] for r in rows]) for n in ROUNDS}
    pairs={f'{a}-{b}':compare(outputs[a],outputs[b]) for a,b in PAIRS}
    per={}
    for n in ROUNDS:
        cells=[r['scores'][n] for r in rows]
        per[n]=dict(paths=median(c['paths'] for c in cells),effects=median(len(c['effects']) for c in cells),
            total_effects=sum(len(c['effects']) for c in cells),
            none=sum(not c['effects'] for c in cells),
            unsettled=sum(c['residual']>MARK for c in cells),
            high=(outputs[n][:,2:]>.5).sum(axis=0).tolist())
    return dict(samples=len(rows),pairs=pairs,rounds=per)


def repeat_inputs(data):
    """Keep only individuals with recorded sensory inputs throughout the last 71 V frames."""
    frames=data['frames'][-71:]
    ticks=[f['m']['t'] for f in frames]
    assert ticks==list(range(68930,69001))
    ids=sorted(set.intersection(*(set(f['inputs']) for f in frames)),key=int)
    outputs={n:[] for n in ROUNDS}
    for key in ids:
        b=brain(data['networks'][key])
        for n in ROUNDS:
            outputs[n].append(np.array([decision(b,f['inputs'][key],n) for f in frames]))
    pairs={}
    for a,b in PAIRS:
        x,y=np.array(outputs[a]),np.array(outputs[b])
        large=(np.abs(x-y).max(axis=2)>MARK).sum(axis=1)
        stats=compare(x.reshape(-1,5),y.reshape(-1,5))
        stats.update(ever=int((large>0).sum()),majority=int((large>len(ticks)//2).sum()),
                     frequencies=large.tolist())
        pairs[f'{a}-{b}']=stats
    return dict(first=ticks[0],last=ticks[-1],ids=list(map(int,ids)),pairs=pairs)


def measure():
    baseline={k['arm']:k for k in json.loads((OUT.parents[1]/'history'/'routes.json').read_bytes())}
    result=dict(code=revision(),epsilon=EPS,threshold=MARK,arms={},animals=[])
    for arm in (*ARMS,'V'):
        file=views(arm) if arm=='V' else OUT/(arm+'.brain.gz')
        raw=file.read_bytes()
        data=json.loads(gzip.decompress(raw))
        frame=data['frames'][-1] if arm=='V' else data
        rows=[]
        for ref in baseline[arm]['animals']:
            key=str(ref['id'])
            graph=data['networks'][key]
            scores=probe_input(graph,frame['inputs'][key])
            if scores[3]['effects']!=ref['effect'] or scores[3]['paths']!=ref['possible']:
                raise ValueError((arm,key,'baseline mismatch'))
            rows.append(dict(arm=arm,id=ref['id'],hidden=ref['hidden'],scores=scores))
        result['animals'].extend(rows)
        result['arms'][arm]=dict(step=frame['m']['t'] if arm=='V' else END+1,
                                 source=file.name,sha256=sha(raw),**summary(rows))
        print(arm,len(rows),'paired',flush=True)
        if arm=='V':
            result['repeated']=repeat_inputs(data)
    result['all']=summary(result['animals'])
    return result


if __name__=='__main__':
    import sys
    from pathlib import Path
    out=Path(sys.argv[1])
    report=measure()
    with out.open('xb') as f:
        f.write((json.dumps(report,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode())
    print(report['all'])
