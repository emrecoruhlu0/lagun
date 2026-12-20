"""Matched small founder groups on a preserved 200000-step food web."""
from collections import deque
import math
import random
import numpy as np
from agents import Prey
from lagoon import Genes,prepare
from reef.inheritance import mark_founder
from reef.isolation import Monitor,measure
from reef.model import ADULT
from reef.niches import seed_traits
from pelagic.volume import TRAITS as WATER
from .foodweb import TRAITS,reset_diet
from .journal import ARCHIVES,restore,readonly
from .wild import install
from . import spikes

SEED=260211
SEAS=('Reference','Straits')
ORIGINS=('fresh','evolved')


def source(sea):
    if sea not in SEAS:
        raise ValueError('Unknown sea')
    return ARCHIVES/f'V-Bal4-{sea}-198000-200000.sqlite'


def virgin(p,i,x,y,angle,rng):
    a=Prey(i,x,y,angle)
    # Give each new network a small recurrent hidden population. No
    # transmission of the selected adults' weights, genes or memories.
    b=a.brain
    end=b.input_size+b.output_size
    b.nodes.extend(range(end,end+8))
    for h in range(end,end+8):
        for k in rng.sample(range(b.input_size),5):
            b.connections[k,h]=rng.uniform(-1.,1.)
        b.connections[h,rng.randrange(b.input_size,end)]=rng.uniform(-1.,1.)
        b.connections[h,rng.randrange(end,end+8)]=rng.uniform(-.8,.8)
    a.parent=None
    a.max_speed=rng.uniform(1.25,2.7)
    a.fov=rng.uniform(150.,320.)
    a.sight=rng.uniform(6.,19.)
    a.memory=rng.uniform(.0,.55)
    a.cruise=rng.uniform(.15,.62)
    a.steering=rng.uniform(.65,2.4)
    a.form=(i-1)%4
    prepare(a,Genes(rng.uniform(.7,1.6),rng.random(),rng.uniform(25.,70.),rng.random()),i)
    mark_founder(a,p.side_at(x),p.lab.cfg.width)
    for key in ('eco','signal'):
        values=tuple(rng.random() for _ in range(6))
        setattr(a,key+'_loci',values)
        setattr(a,key,sum(values)/6)
    seed_traits(a,p)
    for k in (*WATER,*TRAITS,'gland','fidelity','jaw','plasticity','selectivity'):
        setattr(a,k,rng.random())
    a.brain.rounds=p.rounds
    spikes.install(a.brain,p.brain_mode)
    return a


def locations(p,n,spread,seed):
    rng=random.Random(f'{seed}/placement')
    # The small group occupies the same patch in both arms. Larger groups
    # include the exact same first coordinates. No attraction after release.
    x0,y0=150.,90.
    for i in range(n):
        if spread:
            x,y=rng.random()*p.width,rng.random()*p.height
        else:
            t=i*2.399963229728653
            radius=1.75*math.sqrt(i)
            x,y=x0+radius*math.cos(t),y0+radius*math.sin(t)
        yield x,y,.5*p.floor(x,y)+rng.uniform(-1.,1.),rng.random()*math.tau


def start(sea,origin,n=20,spread=False,seed=SEED):
    from contextlib import closing
    if origin not in ORIGINS or n not in (10,20,40):
        raise ValueError('Invalid founders')
    file=source(sea)
    with closing(readonly(file)) as db:
        digest=db.execute('select sha from anchors where t=200000').fetchone()[0]
    r=restore(file,200000)
    w=r.w
    p,=w.pools
    adults=[a for a in p.prey if a.age>=ADULT]
    random.Random(f'{seed}/adult').shuffle(adults)
    if len(adults)<n:
        raise ValueError('Not enough adults')
    rng=random.Random(f'{seed}/genome')
    random.seed(seed)
    np.random.seed(seed)
    w.step=p.step=p.web_start=0
    w.archive={}
    w.hatch=[0,0]
    w.totals.clear()
    w.attempts.clear()
    w.events.clear()
    p.prey,p.eggs=[],[]
    p.plans,p.ancestors={},{}
    p.first_hunt=p.first_eligible=None
    p.births,p.peak=[0,0],[0,0]
    p.hunts=p.encounters=0
    p.odor={}
    p.links,p.inherited,p.small_events=[],[],[]
    for d in (p.flux,p.small_counts,p.counters,p.track,p.tally,p.lifetime_hunters):
        d.clear()
    generations={}
    for i,(x,y,z,angle) in enumerate(locations(p,n,spread,seed)):
        if origin=='fresh':
            a=virgin(p,i+1,x,y,angle,rng)
        else:
            a=adults[i]
            generations[str(a.id)]=a.generation
        # Match age, metabolic state, pose and slots. Preserve evolved
        # ancestry, sensory traits and the learned SNN in the adult arm.
        a.age=ADULT
        a.generation=a.contact_depth=a.kills=0
        a.x,a.y,a.z,a.angle=x,y,z,angle
        a.speed=a.vz=a.reserve=a.gut=0.
        a.spawn_after=0
        a.energy=float(w.cfg.founder_energy)
        a.size=a.genes.size
        a.nutrition=[.65]*3
        a.film=a.plankton=0
        a.film_gain=a.plankton_gain=0.
        a.meals=[0,0,0]
        a.intake=deque()
        reset_diet(a)
        a.receipts.extend([0.]*4)
        p.prey.append(a)
        p.ancestors[a.id]=() if a.parent is None else (a.parent,a.second_parent)
        w.register(a,p.side_at(x),0)
        w.archive[a.id]['water']=[getattr(a,k) for k in WATER]
    # The global PRNG is process-wide. Give both releases the same future.
    random.seed(seed+1)
    np.random.seed(seed+1)
    p.fork.update(step=0,digest=digest,pop=n,eggs=0,gen=0,plants=len(p.plants),
                  serial=w.serial,births=0,tally={},episodes=0,counters={},
                  founders=dict(source=file.stem,source_step=200000,origin=origin,n=n,
                                seed=seed,spread=spread,original_generations=generations))
    install(p)
    r.monitor=Monitor()
    r.history=[r.monitor.sample(measure(w))]
    return r

def series(sea,origin,n,spread,seed,end,fast=False):
    """Publish contiguous chapters alongside an independent replay process."""
    import subprocess
    import sys
    from contextlib import closing
    from .journal import Journal,metadata,LOCAL
    from reef.trials import priority
    priority()
    if end<=0:
        raise ValueError('Expected a positive horizon')
    if fast:
        from .rays import compile_rays,enable
        test=compile_rays()
    prefix=f'V-Wild-{sea}-{origin}-{n}-{"wide" if spread else "near"}-{seed}'
    parent=source(sea).stem
    r=None
    for low in range(0,end,2000):
        high=min(end,low+2000)
        name=f'{prefix}-{low}-{high}'
        file=ARCHIVES/(name+'.sqlite')
        if file.exists():
            with closing(readonly(file)) as db:
                info=metadata(db)
                assert info['parent']==parent and info['start']==low and info['status']=='complete'
                if info['end']<high:
                    assert db.execute('select pop+eggs from steps order by t desc limit 1').fetchone()[0]==0
                    return
            parent=name
            continue
        if (LOCAL/file.name).exists():
            raise FileExistsError('Recover or verify the existing chapter first: '+name)
        if r is None:
            r=restore(ARCHIVES/(parent+'.sqlite'),low) if low else start(sea,origin,n,spread,seed)
            if fast:
                enable(r.w.pools[0],test)
        assert r.w.step==low
        log=Journal(r,name=name,kind='experiment',parent=parent)
        verify=subprocess.Popen([sys.executable,'-X','utf8','-u','-m','ufuk.freeze_run',name,
                                 '--until',str(high),*(['--fast-rays'] if fast else [])],creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        p=r.w.pools[0]
        try:
            while r.w.step<high and (p.prey or p.eggs):
                log.advance(r,min(100,high-r.w.step))
                print(origin,r.w.step,len(p.prey),len(p.eggs),p.births[0],p.hunts,p.peak[0],flush=True)
                if (high-r.w.step)%1000==0 and r.w.step<high:
                    log.anchor(r)
            log.anchor(r)
        except BaseException:
            log.close('interrupted')
            raise
        log.close('complete')
        if verify.wait()!=0 or not file.is_file():
            raise RuntimeError('Replay failed '+name)
        parent=name
        if not (p.prey or p.eggs):
            break


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('origin',choices=ORIGINS)
    parser.add_argument('--sea',choices=SEAS,default='Straits')
    parser.add_argument('--n',type=int,choices=(10,20,40),default=20)
    parser.add_argument('--seed',type=int,default=SEED)
    parser.add_argument('--spread',action='store_true')
    parser.add_argument('--fast-rays',action='store_true')
    parser.add_argument('--end',type=int,required=True)
    args=parser.parse_args()
    series(args.sea,args.origin,args.n,args.spread,args.seed,args.end,args.fast_rays)
