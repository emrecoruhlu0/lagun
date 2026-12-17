"""Local JSON checkpoints. Neither file names nor deserializers come from the browser."""
from collections import deque, Counter
from dataclasses import asdict
import gzip
import json
from pathlib import Path
import random
import numpy as np
from agents import Plant, Prey
from brain import EvolvableBrain
from lagoon import Egg, Genes, Remains
from .model import Bays, Experiment
from .isolation import Monitor

FORMAT = 1
WORLD_ATTRS = ('step', 'serial', 'mixes', 'moved', 'contact_at', 'in_contact', 'hatch')
POOL_ATTRS = ('step', 'births', 'hunts', 'peak', 'optimum', 'first_eligible',
              'first_hunt', 'encounters')
SPECIAL = {'brain', 'kin', 'intake', 'genes', 'innovations', 'step_start',
           'vision', 'visual_trace', 'eco_loci', 'signal_loci'}


def encode_agent(a):
    b = a.brain
    return dict(fields={k: v for k, v in vars(a).items() if k not in SPECIAL},
                as_np=[k for k, v in vars(a).items() if isinstance(v, np.float64)],
                network=[b.input_size, b.output_size, b.nodes,
                         [[i, j, v] for (i, j), v in b.connections.items()]],
                genes=asdict(a.genes), innovations=list(a.innovations.items()),
                intake=list(a.intake), eco_loci=a.eco_loci, signal_loci=a.signal_loci,
                trace=a.visual_trace.tolist() if hasattr(a, 'visual_trace') else None)


def decode_agent(row):
    fields = row['fields']
    b = EvolvableBrain()
    b.input_size, b.output_size, b.nodes, edges = row['network']
    b.connections = {(i, j): v for i, j, v in edges}
    b.compile_edges()
    a = Prey(fields['id'], fields['x'], fields['y'], fields['angle'], b)
    for k, v in fields.items():
        if not k.isidentifier() or k.startswith('_') or k in SPECIAL:
            raise ValueError('Invalid saved field')
        setattr(a, k, np.float64(v) if k in row['as_np'] else v)
    a.kin = frozenset(i for i in (a.id, a.parent, a.second_parent) if i is not None)
    a.innovations = dict(row['innovations'])
    a.genes = Genes(**row['genes'])
    a.intake = deque(map(tuple, row['intake']))
    a.eco_loci = tuple(row['eco_loci'])
    a.signal_loci = tuple(row['signal_loci'])
    if row['trace'] is not None:
        a.visual_trace = np.asarray(row['trace'], dtype=float)
    return a


def encode_world(w, monitor, history):
    rng = np.random.get_state()
    payload = dict(version=FORMAT, config=asdict(w.cfg), profile=getattr(w, 'profile', None),
                   attrs={k: getattr(w, k) for k in WORLD_ATTRS},
                   attempts=list(w.attempts), totals=list(w.totals.items()), events=list(w.events),
                   archive=w.archive, rand=random.getstate(), nprand=[rng[0], rng[1].tolist(), *rng[2:]],
                   monitor=asdict(monitor), history=history, pools=[])
    for p in w.pools:
        payload['pools'].append(dict(attrs={k: getattr(p, k) for k in POOL_ATTRS},
            actors=[encode_agent(a) for a in p.prey],
            eggs=[[e.due, encode_agent(e.child)] for e in p.eggs],
            scraps=[asdict(r) for r in p.scraps], plants=[(v.x, v.y) for v in p.plants],
            hunters=sorted(p.lifetime_hunters), field=p.pheromone_grid.tolist(),
            ancestors=list(p.ancestors.items()), tally=p.tally))
        if hasattr(p, 'track'):
            payload['pools'][-1]['track'] = list(p.track)
    return gzip.compress(json.dumps(payload, allow_nan=False, separators=(',', ':')).encode(), mtime=0)


def decode_world(blob):
    data = json.loads(gzip.decompress(blob))
    expected = 2 if data['config'].get('terrain', 'bays') == 'bays' else 1
    if data['version'] != FORMAT or len(data['pools']) != expected:
        raise ValueError('Unsupported checkpoint')
    w = Bays(Experiment(**data['config']))
    w.profile = data.get('profile')
    for k in WORLD_ATTRS:
        setattr(w, k, data['attrs'][k])
    w.events.extend(map(tuple, data['events']))
    w.totals = Counter({tuple(k): v for k, v in data['totals']})
    w.attempts = deque(map(tuple, data['attempts']))
    if data['archive'] is not None:
        w.archive = {int(k): v for k, v in data['archive'].items()}
    for p, row in zip(w.pools, data['pools']):
        for k in POOL_ATTRS:
            setattr(p, k, row['attrs'][k])
        p.prey = [decode_agent(a) for a in row['actors']]
        p.eggs = [Egg(decode_agent(c), due) for due, c in row['eggs']]
        p.scraps = [Remains(**r) for r in row['scraps']]
        p.plants = [Plant(x, y) for x, y in row['plants']]
        p.lifetime_hunters = set(row['hunters'])
        p.pheromone_grid[:] = row['field']
        p.ancestors = {i: tuple(parents) for i, parents in row['ancestors']}
        p.tally = Counter(row['tally'])
        if hasattr(p, 'track'):
            p.track.clear()
            p.track.extend(row.get('track', []))
            if not p.track and p.step % 20 == 0:
                p.observe()
        # Vision, spatial bins, sound and motion start points are rebuilt on update.
    rng = data['rand']
    random.setstate((rng[0], tuple(rng[1]), rng[2]))
    np.random.set_state(tuple(data['nprand']))
    return w, Monitor(**data['monitor']), data['history']


def write(path, w, monitor, history):
    path = Path(path)
    blob = encode_world(w, monitor, history)
    temp = path.with_suffix('.partial')
    temp.write_bytes(blob)
    temp.replace(path)


def read(path):
    return decode_world(Path(path).read_bytes())

