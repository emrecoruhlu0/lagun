"""Optional CUDA trial, isolated from all observation runs. Requires CUDA PyTorch."""
from time import perf_counter
from statistics import median
import json
import numpy as np
import torch
from brain import EvolvableBrain
from world import World
from .world import fork, ROOT

BASE = World.update_agents


class Flat:
    """Concatenate disconnected graphs of heterogeneous brains, retaining input offsets."""
    def __init__(self,group,device):
        self.ids=tuple(a.id for a in group)
        src,dst,weights,inputs,outputs,nodes=[],[],[],[],[],[]
        pos=0
        for a in group:
            brain=a.brain
            if getattr(brain,'_edges',None) is None:
                brain.compile_edges()
            ii,jj,vals,size=brain._edges
            n=brain.input_size
            assert brain.output_size==5
            src.append(ii+pos)
            dst.append(jj+pos)
            weights.append(vals)
            inputs.extend(range(pos,pos+n))
            nodes.extend(range(pos+n,pos+size))
            outputs.extend(range(pos+n,pos+n+5))
            pos+=size
        self.length=pos
        self.device=device
        to=lambda arr:torch.as_tensor(arr,device='cuda') if device=='cuda' else arr
        self.src,self.dst,self.weights=[to(np.concatenate(v)) for v in (src,dst,weights)]
        self.inputs,self.nodes,self.outputs=[to(np.array(v,dtype=np.int64)) for v in (inputs,nodes,outputs)]
        self.edge_count=sum(map(len,src))

    def run(self,rows):
        x=np.concatenate(rows)
        if self.device=='cuda':
            v=torch.zeros(self.length,dtype=torch.float64,device='cuda')
            v[self.inputs]=torch.as_tensor(x,device='cuda')
            for _ in range(3):
                buf=torch.zeros_like(v)
                buf.index_add_(0,self.dst,v[self.src]*self.weights)
                v[self.nodes]=torch.tanh(buf[self.nodes])
            return v[self.outputs].cpu().numpy().reshape(-1,5)
        v=np.zeros(self.length)
        v[self.inputs]=x
        for _ in range(3):
            buf=np.bincount(self.dst,weights=v[self.src]*self.weights,minlength=self.length)
            v[self.nodes]=np.tanh(buf[self.nodes])
        return v[self.outputs].reshape(-1,5)


def inputs(a,w):
    x=a.sense(w)
    if a.memory:
        v=x[:a.rays]
        x[:a.rays]=a.memory*getattr(a,'visual_trace',v)+(1-a.memory)*v
    return x


def micro(arm):
    r=fork(arm)
    r.advance(40)
    p,=r.w.pools
    p.cache_frame_data()
    group=p.prey
    rows=[inputs(a,p) for a in group]
    native=lambda:np.asarray([a.brain.forward(x) for a,x in zip(group,rows)])
    ref=native()
    result=dict(arm=arm,count=len(group),step=p.step)
    jobs={'scalar':native}
    for device in ('numpy','cuda'):
        flat=Flat(group,device)
        result['edges']=flat.edge_count
        jobs[device]=lambda f=flat:f.run(rows)
    for k,fn in jobs.items():
        for _ in range(10):
            out=fn()
        result[k+'_max_error']=float(np.max(np.abs(out-ref)))
        np.testing.assert_allclose(ref,out,atol=1e-10,rtol=1e-10)
        times=[]
        for _ in range(65):
            t=perf_counter()
            fn()
            times.append(1000*(perf_counter()-t))
        result[k+'_ms']=round(median(times),4)
    return result


def loop(arm,device):
    """Whole steps include graph rebuilds on every membership change and transfers."""
    r=fork(arm)
    r.advance(40)
    cache=None
    rebuilt=corrections=0
    def batch(w):
        nonlocal cache,rebuilt,corrections
        group=w.prey
        if not group or w.predators:
            return BASE(w)
        if cache is None or tuple(a.id for a in group)!=cache.ids:
            cache=Flat(group,device)
            rebuilt+=1
        raw=[a.sense(w) for a in group]
        rows=[]
        for a,x in zip(group,raw):
            if a.memory:
                x=x.copy()
                v=x[:a.rays]
                x[:a.rays]=a.memory*getattr(a,'visual_trace',v)+(1-a.memory)*v
            rows.append(x)
        outs=cache.run(rows).tolist()
        for a,x,y in zip(group,raw,outs):
            w.listener=a
            # Earlier animals may have emitted sounds or odor within this same step.
            if w.sounds or w.odor:
                fresh=a.sense(w)
                if not np.array_equal(fresh,x):
                    a.act(fresh,world=w)
                    corrections+=1
                    continue
            a.brain.forward=lambda _,out=y:out
            try:
                a.act(x,world=w)
            finally:
                del a.brain.forward
    if device!='scalar':
        World.update_agents=batch
    dts=[]
    try:
        for _ in range(40):
            t=perf_counter()
            r.advance(1)
            dts.append((perf_counter()-t)*1000)
    finally:
        World.update_agents=BASE
    p,=r.w.pools
    state={a.id:(float(a.x),float(a.y),a.z,float(a.energy)) for a in p.prey}
    return dict(method=device,step_ms=round(median(dts),3),
                mean_step_ms=round(sum(dts)/len(dts),3),rebuilds=rebuilt,changes=corrections,
                population=len(state)),state


def main():
    assert torch.cuda.is_available()
    torch.set_num_threads(1)
    results=dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,arm='A',samples=[])
    results['net']=micro('A')
    print(results['net'],flush=True)
    for device in ['scalar','cuda','numpy','numpy','cuda','scalar']:
        sample,state=loop('A',device)
        if not results['samples']:
            ref=state
        sample['ids_match']=set(ref)==set(state)
        sample['max_state_error']=max(abs(v-u) for k in set(ref)&set(state)
                                       for v,u in zip(ref[k],state[k]))
        results['samples'].append(sample)
        print(sample,flush=True)
        (ROOT/'compute.json').write_text(json.dumps(results,indent=2))


if __name__=='__main__':
    main()
