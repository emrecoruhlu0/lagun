"""Opt-in short-term activity traces for Ufuk. A trace belongs to one life."""
import hashlib
import numpy as np
from brain import EvolvableBrain

RETENTION=.8
GAIN=.25
MODES=('plain','trace','soft','cost')
PAID=('cost',)
ENERGY_PER_EDGE=1.e-5


def charge(p,a):
    # Model cost per scheduled weighted transmission, even if the source is quiet.
    operations=a.brain.rounds*len(a.brain.connections)
    a.energy-=operations*ENERGY_PER_EDGE
    p.tally['neural_operations']+=operations


def gain(mode):
    if mode=='plain':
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


def newborn(p,c,a,b):
    install(c.brain,p.rounds,mode=p.brain_mode)


def agents(p):
    return p.prey+[e.child for e in p.eggs]


def configure(p,mode):
    if mode not in MODES:
        raise ValueError('Unknown neural mode')
    p.brain_mode=mode
    for a in agents(p):
        b=a.brain
        if mode=='plain':
            if isinstance(b,TraceBrain):
                b.__class__=EvolvableBrain
            for key in ('trace','trace_gain','trace_before','stimulus'):
                b.__dict__.pop(key,None)
            b.rounds=p.rounds
        else:
            install(b,p.rounds,getattr(b,'trace',None),mode)


def encode(p):
    data=dict(mode=p.brain_mode,retention=RETENTION,gain=gain(p.brain_mode),
        states=[[a.id,a.brain.rounds,a.brain.trace.tolist()] for a in agents(p)])
    if p.brain_mode in PAID:
        data['price']=ENERGY_PER_EDGE
    return data


def decode(p,obj):
    if obj['mode'] not in MODES[1:] or obj['retention']!=RETENTION or obj['gain']!=gain(obj['mode']):
        raise ValueError('Incompatible neural checkpoint')
    p.brain_mode=obj['mode']
    if p.brain_mode in PAID and obj.get('price')!=ENERGY_PER_EDGE:
        raise ValueError('Wrong energy price')
    for a,(key,n,m) in zip(agents(p),obj['states'],strict=True):
        if key!=a.id or type(n) is not int or n!=p.rounds or m is None:
            raise ValueError('Wrong brain state')
        install(a.brain,n,m,p.brain_mode)


def statistics(p):
    h=hashlib.sha256()
    for a in agents(p):
        h.update(a.id.to_bytes(8,'little'))
        h.update(bytes([a.brain.rounds]))
        h.update(a.brain.trace.astype('<f8',copy=False).tobytes())
    result=dict(mode=p.brain_mode,sha=h.hexdigest())
    if p.brain_mode in PAID:
        result['operations']=p.tally['neural_operations']
    return result
