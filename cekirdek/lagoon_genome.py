"""Portable genotypes. Input is data only; no Python object deserialization."""
from types import SimpleNamespace

from brain import EvolvableBrain
from lagoon import Genes


def decode(data, allow_organism=False):
    def number(v, low, high, integral=False):
        if type(v) not in (int, float) or not low <= v <= high or (integral and type(v) is not int):
            raise ValueError('number')
        return v

    if data['role'] not in ('prey','predator') and not (allow_organism and data['role']=='organism'):
        raise ValueError('role')
    g = data['genes']
    traits = data['traits']
    a = SimpleNamespace(
        type=data['role'], id=number(data['source_id'],1,2**53,True),
        genes=Genes(number(g['size'],.65,1.55), number(g['meat'],0,1),
                    number(g['storage'],8,110), number(g['social'],0,1)),
        natal_speed=number(data['speed'],.049,3.001),
        rays=number(traits['rays'],2,32,True), sight=number(traits['sight'],.5,25),
        fov=number(traits['fov'],5,360), max_age=number(traits['max_age'],1,1000000),
        mutation_rate=number(traits['mutation_rate'],.01,.5),
        memory=number(traits['memory'],0,.95), cruise=number(traits['cruise'],0,.9),
        steering=number(traits['steering'],0,3))
    b = data['brain']
    brain = EvolvableBrain()
    brain.input_size = number(b['inputs'],a.rays+4,a.rays+4,True)
    brain.output_size = number(b['outputs'],5,5,True)
    brain.nodes = [number(v,0,4095,True) for v in b['nodes']]
    nodes = set(brain.nodes)
    if len(nodes)!=len(brain.nodes) or len(nodes)>1024 or not set(range(a.rays+9))<=nodes:
        raise ValueError('nodes')
    if len(b['edges'])>4096:
        raise ValueError('edges')
    for src,dst,weight in b['edges']:
        number(src,0,4095,True)
        number(dst,brain.input_size,4095,True)
        if src not in nodes or dst not in nodes or (src,dst) in brain.connections:
            raise ValueError('edge')
        brain.connections[src,dst]=number(weight,-5,5)
    a.brain=brain
    return a
