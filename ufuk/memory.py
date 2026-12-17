"""Opt-in short-term activity traces for Ufuk. A trace belongs to one life."""
import hashlib
import numpy as np
from brain import EvolvableBrain
from . import spikes

RETENTION=.8
GAIN=.25
TRACE_MODES=('plain','trace','soft','cost','inherit')
MODES=TRACE_MODES+spikes.MODES
PAID=('cost','inherit')
MUTATE=.04
OPTIONS=(3,6,12)
ENERGY_PER_EDGE=1.e-5


def charge(p,a):
    # Model cost per scheduled weighted transmission, even if the source is quiet.
    operations=a.brain.rounds*len(a.brain.connections)
    a.energy-=operations*ENERGY_PER_EDGE
    p.tally['neural_operations']+=operations


def gain(mode):
    if mode=='plain' or mode in spikes.MODES:
        return 0.
    return GAIN if mode=='trace' else GAIN/10


class TraceBrain(EvolvableBrain):
    def forward(self,inputs):
        if not hasattr(self,'trace'):
            return super().forward(inputs)
        if getattr(self,'_edges',None) is None:
            self.compile_edges()
        src,dst,w,size=self._edges
        n=self.input_size
        h=n+self.output_size
        values=np.zeros(size)
        values[:n]=inputs
        carry=self.trace_gain*self.trace
        for _ in range(self.rounds):
            total=np.bincount(dst,weights=values[src]*w,minlength=size).astype(float,copy=False)
            total[h:]+=carry
            values[n:]=np.tanh(total[n:])
        # Write once per decision. Neither sensory nor output neurons retain a value.
        self.trace=RETENTION*self.trace+(1.-RETENTION)*values[h:]
        return values[n:h].tolist()


def trace_size(b):
    return max(b.nodes)+1-b.input_size-b.output_size


def install(b,rounds,trace=None,mode='trace'):
    if not isinstance(b,TraceBrain):
        b.__class__=TraceBrain
    b.rounds=rounds
    size=trace_size(b)
    memory=np.zeros(size) if trace is None else np.array(trace,dtype=float,copy=True)
    if memory.shape!=(size,) or not np.isfinite(memory).all() or np.any(np.abs(memory)>1):
        raise ValueError('Invalid neural trace')
    b.trace=memory
    b.trace_gain=gain(mode)


def inherited(seed,child,left,right):
    # Stateless draws separate this trait from the two legacy random streams.
    raw=hashlib.blake2b(f'pass-v1/{seed}/{child}'.encode(),digest_size=16).digest()
    parent=left if raw[0]&1 else right
    mutated=int.from_bytes(raw[1:9],'big')<MUTATE*2**64
    if mutated:
        parent=6 if parent!=6 else (3 if raw[9]&1 else 12)
    return parent,mutated


def newborn(p,c,a,b):
    if p.brain_mode in spikes.MODES:
        return spikes.newborn(p,c,a,b)
    n=p.rounds
    if p.brain_mode=='inherit':
        n,changed=inherited(p.fork['seed'],c.id,a.brain.rounds,b.brain.rounds)
        if changed:
            p.tally['round_mutations']+=1
    install(c.brain,n,mode=p.brain_mode)


def agents(p):
    return p.prey+[e.child for e in p.eggs]


def configure(p,mode):
    if mode not in MODES:
        raise ValueError('Unknown neural mode')
    if mode in ('inherit',*spikes.MODES) and getattr(p,'brain_mode',None)==mode:
        # An explicit continuation in the same mode must preserve individual alleles.
        return
    p.brain_mode=mode
    for a in agents(p):
        b=a.brain
        prior = getattr(b,'cell',None)
        genes = prior.genes if prior is not None else None
        if genes is not None:
            del b.cell
            b.__class__=EvolvableBrain
        if mode=='plain' or mode in spikes.MODES:
            if isinstance(b,TraceBrain):
                b.__class__=EvolvableBrain
            for key in ('trace','trace_gain','trace_before','stimulus'):
                b.__dict__.pop(key,None)
            b.rounds=p.rounds
            if mode in spikes.MODES:
                spikes.install(b,mode,genes)
                if prior is not None and mode in spikes.STAGES:
                    # Transfer the membrane across experimental branches. New rules
                    # start with empty learning traces and no pruned connections.
                    for name in ('voltage','fired','adapt'):
                        setattr(b.cell,name,getattr(prior,name).copy())
                    if prior.mode in spikes.STAGES:
                        b.cell.sign[:] = prior.sign
                        b.cell.delay[:] = prior.delay
                        b.cell.rebuild()
        else:
            install(b,p.rounds,getattr(b,'trace',None),mode)


def encode(p):
    if p.brain_mode in spikes.MODES:
        return spikes.encode(p,agents(p))
    data=dict(mode=p.brain_mode,retention=RETENTION,gain=gain(p.brain_mode),
        states=[[a.id,a.brain.rounds,a.brain.trace.tolist()] for a in agents(p)])
    if p.brain_mode=='inherit':
        data.update(mutation=MUTATE,inheritance=1)
    if p.brain_mode in PAID:
        data['price']=ENERGY_PER_EDGE
    return data


def decode(p,obj):
    if obj['mode'] in spikes.MODES:
        return spikes.decode(p,agents(p),obj)
    if obj['mode'] not in TRACE_MODES[1:] or obj['retention']!=RETENTION or obj['gain']!=gain(obj['mode']):
        raise ValueError('Incompatible neural checkpoint')
    p.brain_mode=obj['mode']
    if p.brain_mode in PAID and obj.get('price')!=ENERGY_PER_EDGE:
        raise ValueError('Wrong energy price')
    if p.brain_mode=='inherit' and (obj.get('mutation')!=MUTATE or obj.get('inheritance')!=1):
        raise ValueError('Wrong inheritance rules')
    choices=OPTIONS if p.brain_mode=='inherit' else (p.rounds,)
    for a,(key,n,m) in zip(agents(p),obj['states'],strict=True):
        if key!=a.id or type(n) is not int or n not in choices or m is None:
            raise ValueError('Wrong brain state')
        install(a.brain,n,m,p.brain_mode)


def statistics(p):
    if p.brain_mode in spikes.MODES:
        return spikes.statistics(p,agents(p))
    h=hashlib.sha256()
    for a in agents(p):
        h.update(a.id.to_bytes(8,'little'))
        h.update(bytes([a.brain.rounds]))
        h.update(a.brain.trace.astype('<f8',copy=False).tobytes())
    result=dict(mode=p.brain_mode,sha=h.hexdigest())
    if p.brain_mode in PAID:
        result['operations']=p.tally['neural_operations']
    if p.brain_mode=='inherit':
        result['mutations']=p.tally['round_mutations']
        result['rounds']=[sum(a.brain.rounds==n for a in p.prey) for n in OPTIONS]
    return result
