"""Record real inputs after visual memory, without changing decisions or random draws."""
import gzip
import json
from .memory import TraceBrain
from reef.long_sea import store
from .world import OUT,END,path,load,ARMS


class Probe(TraceBrain):
    def forward(self,inputs):
        self.stimulus=inputs
        self.trace_before=getattr(self,"trace",None)
        return super().forward(inputs)


def listen(p):
    for a in p.prey+[e.child for e in p.eggs]:
        if hasattr(a.brain,"cell"):
            a.brain.cell.watch=True
        else:
            a.brain.__class__=Probe


def graph(a):
    b=a.brain
    result=[b.input_size,b.output_size,b.nodes,[[i,j,float(w)] for (i,j),w in b.connections.items()]]
    if hasattr(b, 'cell'):
        c = b.cell
        result.append(c.genes.tolist())
        if hasattr(c, 'stage'):
            for row, weight in zip(result[3], c.weights, strict=True):
                row[2] = float(weight)
            result.append(dict(stage=c.stage, sign=c.sign.tolist(), delay=c.delay.tolist(),
                               area=c.area.tolist()))
    return result


def capture(p,f,networks):
    f['inputs']={}
    if getattr(p,'brain_mode','plain')=='inherit':
        f['individual']={a.id:a.brain.rounds for a in p.prey}
    for a in p.prey:
        if a.id not in networks:
            networks[a.id]=graph(a)
        c = getattr(a.brain, 'cell', None)
        if c is not None:
            if hasattr(c, 'ticks'):
                f['inputs'][a.id] = c.inputs
                changed = [[i, float(w)] for i, w in enumerate(c.before) if w]
                f.setdefault('pulse', {})[a.id] = dict(
                    ticks=c.ticks, cost=c.cost, reward=c.reward, delta=changed,
                    voltage=c.voltage.round(5).tolist(), adapt=c.adapt.round(5).tolist())
                if hasattr(c, 'stage'):
                    f['pulse'][a.id].update(
                        stage=c.stage, raw=c.raw, arrivals=c.arrivals,
                        cut=c.mask_before.nonzero()[0].tolist(), tone=c.tone.round(5).tolist(),
                        slow=int((c.slow != 0.).sum()))
            continue
        raw=getattr(a.brain,'stimulus',None)
        if raw is not None:
            f['inputs'][a.id]=raw.tolist()
            trace=getattr(a.brain,'trace_before',None)
            if trace is not None:
                f.setdefault('traces',{})[a.id]=trace.tolist()


def endpoint(arm):
    # These are the next decision inputs, not a reconstruction from rounded frames.
    r=load(path(arm,END).read_bytes())
    p,=r.w.pools
    actors=list(p.prey)
    listen(p)
    r.advance(1)
    result=dict(networks={a.id:graph(a) for a in actors},
                inputs={a.id:a.brain.stimulus.tolist() for a in actors if hasattr(a.brain,'stimulus')})
    store(OUT/f'{arm}.brain.gz',gzip.compress(json.dumps(result,separators=(',',':'),allow_nan=False).encode(),4,mtime=0))


if __name__=='__main__':
    for arm in ARMS:
        endpoint(arm)
