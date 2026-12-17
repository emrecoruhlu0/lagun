"""Optional CUDA broad phase. Return a *superset* of the nearest targets.
All final sensor values use the original ordered CPU math, including ties.
"""
import math
import argparse
import time
import json
import numpy as np
import torch
import triton
import triton.language as tl
from triton.language.extra.cuda import libdevice
from .world import path,load,pack,ROOT


@triton.jit
def _visible(A, B, OUT, COUNT, SIZE:tl.constexpr, STRIDE:tl.constexpr):
    i=tl.program_id(0)
    j=tl.arange(0,SIZE)
    a=A+7*i
    dx=tl.load(B+j*3,mask=j<COUNT,other=0.)-tl.load(a)
    dy=tl.load(B+j*3+1,mask=j<COUNT,other=0.)-tl.load(a+1)
    dz=tl.load(B+j*3+2,mask=j<COUNT,other=0.)-tl.load(a+2)
    dx=tl.where(dx>150.,dx-300.,tl.where(dx< -150.,dx+300.,dx))
    dy=tl.where(dy>90.,dy-180.,tl.where(dy< -90.,dy+180.,dy))
    d=dx*dx+dy*dy+dz*dz
    reach=tl.load(a+3)
    fov=tl.load(a+4)
    heading=tl.load(a+5)
    nr=tl.load(a+6).to(tl.int32)
    ok=(j<COUNT)&(d<=reach*reach+1.e-9)
    # Keep the two constants as fp64. Handle grazing angles in the CPU fallback.
    pi=tl.full((),3.141592653589793,tl.float64)
    u=libdevice.atan2(dy,dx)-heading+pi
    cycle=u/(2*pi)
    angle=u-libdevice.floor(cycle)*(2*pi)-pi
    ray=(angle/fov+0.5)*nr
    idx=libdevice.floor(ray)
    border=(tl.abs(cycle-libdevice.rint(cycle))<1.e-6)|(tl.abs(ray-libdevice.rint(ray))<1.e-6)
    ambiguous=tl.max((ok & border).to(tl.int32),0)
    for k in range(nr):
        masked=tl.where(ok & (idx==k),d,1.e20)
        best=tl.min(masked,0)
        candidates=tl.where((masked<1.e19)&(masked<=best+1.e-9),j,SIZE)
        winner=tl.min(candidates,0)
        ambiguous=ambiguous|(tl.sum((candidates<SIZE).to(tl.int32),0)>1).to(tl.int32)
        tl.store(OUT+i*STRIDE+k,winner)
    tl.store(OUT+i*STRIDE+STRIDE-1,ambiguous)


def visible(p,pts,ranges):
    food=p.plant_index.data
    if len(food)==0:
        return [[] for _ in p.prey]
    if len(food)>4096 or p.dimensions!=(300,180):
        return p.plant_index.query_ball_point(pts,ranges,return_sorted=True)
    n=len(pts)
    args=np.empty((n,7))
    args[:,:3]=pts
    args[:,3]=ranges
    args[:,4:]=[(math.radians(a.fov),a.angle,a.rays) for a in p.prey]
    width=int(args[:,6].max())+1
    out=torch.full((n,width),4096,device='cuda',dtype=torch.int32)
    _visible[(n,)](torch.as_tensor(args,device='cuda'),torch.as_tensor(food,device='cuda'),
                   out,len(food),4096,width,num_warps=8)
    rows=out.cpu().tolist()
    return [sorted(j for j in row[:-1] if j<len(food)) if row[-1]==0 else
            p.plant_index.query_ball_point(pts[i],ranges[i],return_sorted=True)
            for i,row in enumerate(rows)]


def benchmark(arm,steps=45,checkpoint=57000):
    raw=path(arm,checkpoint).read_bytes()
    out=[]
    for mode in ('cuda','cpu','cpu','cuda'):
        r=load(raw)
        p,=r.w.pools
        if mode=='cuda':
            p.vision_candidates=visible
        r.advance(2)
        start=time.perf_counter()
        r.advance(steps)
        elapsed=(time.perf_counter()-start)*1000/steps
        # Checkpoint includes the RNG streams, bodies, brains, seeds, eggs and counters.
        state=pack(r)
        if not out:
            ref=state
        assert state==ref,arm
        out.append(dict(mode=mode,ms=round(elapsed,3)))
        print(arm,mode,elapsed,'equal',flush=True)
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--endpoint',action='store_true')
    args=parser.parse_args()
    if args.endpoint:
        print(benchmark('F2',50,66000))
        raise SystemExit
    torch.set_num_threads(1)
    report={'steps':45,'start':57002,'device':torch.cuda.get_device_name()}
    for arm in ('F2','A','G'):
        report[arm]=benchmark(arm)
        (ROOT/'vision.json').write_text(json.dumps(report,indent=2))
