"""Read sealed journals only. Count actual generations and compare matched circuit pilots."""
from base64 import b64decode
from collections import Counter
from contextlib import closing
import gzip
import json
from statistics import median
import numpy as np
from .adaptation import Descendants
from .journal import ARCHIVES, BASE, metadata, readonly, revision, sha
from .spikes import LEGACY, STAGES, BASE as INITIAL

FIRST, PILOT, LAST = 75500, 75600, 80000


def anatomy(obj, family):
    actors = obj['volume']['state']['pools'][0]['actors']
    fields = [a['fields'] for a in actors]
    if {a['id'] for a in fields} != family.live.keys():
        raise ValueError('Incomplete lineage')
    generations = [a['generation'] for a in fields]
    genomes = [np.frombuffer(b64decode(data[-1][0]), dtype='<f8').reshape(-1, len(INITIAL))
               for data in obj['neural']['states'] if data[0] in family.live]
    genes = np.vstack(genomes)
    return dict(median=median(generations), highest=max(generations), depth=family.longest,
                medianDepth=median(family.live.values()), survivors=len(family.first & family.live.keys()),
                traits=np.mean(genes, axis=0).tolist(), variant=int(np.any(genes != INITIAL, axis=1).sum()),
                neurons=len(genes), forms=[sum(a['form'] == i for a in fields) for i in range(4)])


def compare_origin(raw, parent, mode):
    if mode in LEGACY:
        if raw != parent:
            raise ValueError('Continuation changed state')
    else:
        # New mechanisms start from exactly the same LIF body and cell states.
        a, b = [json.loads(gzip.decompress(blob)) for blob in (raw, parent)]
        cells, source = a.pop('neural'), b.pop('neural')
        if (a.pop('ufuk'), b.pop('ufuk')) != (5, 4) or a != b or source['mode'] != 'lif':
            raise ValueError('Non-neural initial conditions differ')
        for new, old in zip(cells['states'], source['states'], strict=True):
            if new[0] != old[0] or new[-1][:6] != old[-1]:
                raise ValueError('Mismatch in transferred genes, membrane or past spikes')


def read(mode, extension=False):
    advanced = mode in STAGES
    start_step = PILOT if extension else FIRST
    end = 77000 if extension else PILOT if advanced else LAST
    source = mode if extension or not advanced else 'lif'
    file = ARCHIVES / f'V-R6-{mode}-{start_step}-{end}.sqlite'
    parent = ARCHIVES / f'V-R6-{source}-{FIRST if extension else 75000}-{start_step}.sqlite'
    with closing(readonly(parent)) as db:
        previous = db.execute('select content from anchors where t=?', (start_step,)).fetchone()[0]
    with closing(readonly(file)) as db:
        info = metadata(db)
        if (info['parent'], info['start'], info['end'], info['brain_mode'], info['rounds'],
            info['status'], info['seed'], info['limit']) != (parent.stem, start_step, end, mode, 6,
                                                            'complete', 53127, 506):
            raise ValueError('Experiment mismatch')
        anchors = dict(db.execute('select t,sha from anchors'))
        samples, states, points = [], Counter(), []
        family = None
        minimum = info['limit']
        cols = 't,pop,eggs,plants,energy,births,deaths,grazed,generation,state,events'
        for index, row in enumerate(db.execute(f'select {cols} from steps order by t')):
            t = row['t']
            if t != start_step + index:
                raise ValueError('Missing step')
            event = json.loads(row['events'])
            neural = event['neural']
            minimum = min(minimum, row['pop'])
            if index == 0:
                start, spikes = row, neural['spikes']
            else:
                if family is None:
                    raise ValueError('First step has no anchor')
                family.apply(event)
                if row['state']:
                    states[row['state']] += 1
            if t in anchors:
                raw = db.execute('select content from anchors where t=?', (t,)).fetchone()[0]
                if sha(raw) != anchors[t]:
                    raise ValueError('Broken checkpoint')
                if not index:
                    if extension and raw != previous:
                        raise ValueError('The extended world did not resume exactly')
                    if not extension:
                        compare_origin(raw, previous, mode)
                obj = json.loads(gzip.decompress(raw))
                if not index:
                    family = Descendants(obj['volume']['state']['pools'][0])
                points.append(dict(t=t, **anatomy(obj, family)))
            if index % (5 if advanced and not extension else 25) == 0:
                samples.append(dict(t=t, pop=row['pop'], eggs=row['eggs'], plants=row['plants'],
                     energy=row['energy'], peak=row['generation'], births=row['births'] - start['births'],
                     deaths=row['deaths'] - start['deaths'], grazed=row['grazed'] - start['grazed'],
                     spikes=neural['spikes'] - spikes, changed=neural['changed'],
                     pruned=neural.get('pruned', 0), slow=neural.get('consolidated', 0)))
        if points[-1]['t'] != end or t != end:
            raise ValueError('Missing final anchor')
    return dict(mode=mode, file=file.stem, parent=parent.stem, code=info['code'],
                sha=sha(file.read_bytes()), minimum=minimum, states=dict(states),
                points=points, samples=samples)


def compare_pilots(runs):
    """Find the first observable difference at the saved resolution (positions at 0.01)."""
    def steps(run):
        with closing(readonly(ARCHIVES / (run['file'] + '.sqlite'))) as db:
            return [tuple(r) for r in db.execute(
                'select positions,pop,eggs,energy,births,deaths,grazed,plants from steps where t<=? order by t',
                (PILOT,))]
    prior = steps(runs[0])
    out = []
    for r in runs[len(LEGACY):]:
        current = steps(r)
        diff = [FIRST + i for i, (a, b) in enumerate(zip(prior, current, strict=True)) if a != b]
        if len(prior) != 101 or FIRST in diff:
            raise ValueError('Unmatched pilot')
        out.append(dict(first=diff[0] if diff else None, different=len(diff)))
        prior = current
    return out


def collect():
    runs = []
    for mode in (*LEGACY, *STAGES):
        r = read(mode)
        runs.append(r)
        print(mode, r['points'][-1]['median'], r['points'][-1]['depth'], r['states'], flush=True)
    return dict(version=revision(), runs=runs, extension=read('regions', True),
                pilots=compare_pilots(runs))


if __name__ == '__main__':
    target = BASE / 'history' / 'circuits.json'
    tmp = target.with_suffix('.partial')
    tmp.write_bytes(json.dumps(collect(), allow_nan=False, separators=(',', ':')).encode())
    tmp.replace(target)
