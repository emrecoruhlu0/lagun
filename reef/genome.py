"""Data-only transfer of a living organism or egg into another experiment."""
from lagoon_genome import decode
from .inheritance import LOCI, mark_founder

TRAIT_KEYS = ('rays','sight','fov','max_age','mutation_rate','memory','cruise','steering')


def pack(a):
    b = a.brain
    data = dict(role='organism', source_id=a.id, speed=a.natal_speed, genes=vars(a.genes).copy(),
                traits={k:getattr(a, k) for k in TRAIT_KEYS},
                brain=dict(inputs=b.input_size, outputs=b.output_size, nodes=list(b.nodes),
                           edges=[[i,j,w] for (i,j),w in b.connections.items()]),
                reef=dict(version=1, eco=list(a.eco_loci), signal=list(a.signal_loci), width=a.width))
    if hasattr(a,'jaw'):
        from .niches import TRAITS
        data['reef']['strategy']={k:getattr(a,k) for k in TRAITS}
    return data


def parse(data):
    a = decode(data, allow_organism=True)
    extra = data.get('reef', {})
    if not isinstance(extra, dict) or extra.get('version', 1) != 1:
        raise ValueError('Invalid reef profile')
    for name in ('eco', 'signal'):
        v = extra.get(name, [.5]*LOCI)
        if not isinstance(v,list) or len(v)!=LOCI or not all(type(x) in (int,float) and 0<=x<=1 for x in v):
            raise ValueError(name)
        setattr(a, name+'_loci', tuple(v))
    if 'strategy' in extra:
        from .niches import TRAITS
        values = extra['strategy']
        if not isinstance(values,dict) or values.keys()!=TRAITS.keys():
            raise ValueError('strategy')
        for k,v in values.items():
            if type(v) not in (int,float) or not 0<=v<=1:
                raise ValueError(k)
            setattr(a,k,v)
    a.width = extra.get('width', .135)
    if type(a.width) not in (int,float) or not .045<=a.width<=.5:
        raise ValueError('width')
    return a


def found(w, source):
    """Keep both habitats and all starting positions. Reset age and ancestry."""
    if w.step:
        raise ValueError('Founders are set only before the first step')
    for p in w.pools:
        p.seed_line(source)
        for a in p.prey:
            a.family = a.id
            a.energy = float(w.cfg.founder_energy)
            mark_founder(a, p.side_at(a.x), w.cfg.width)
            a.eco_loci = source.eco_loci
            a.signal_loci = source.signal_loci
            a.eco = sum(a.eco_loci)/LOCI
            a.signal = sum(a.signal_loci)/LOCI
            if w.cfg.niches:
                from .niches import seed_traits
                seed_traits(a,p,source)
            w.register(a,p.side_at(a.x),0)
    w.profile = pack(source)
    w.profile['reef']['width'] = w.cfg.width


def specimen(w, key):
    if type(key) is not int:
        raise ValueError('Invalid organism ID')
    for p in w.pools:
        for a in p.prey + [egg.child for egg in p.eggs]:
            if a.id == key:
                return pack(a)
    raise ValueError('No living organism or egg with this ID')

