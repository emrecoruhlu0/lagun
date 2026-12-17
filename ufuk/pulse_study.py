"""Compare identical test currents with and without acquired weights, off-world."""
from contextlib import closing
import copy
import json

import numpy as np
from .journal import BASE, ARCHIVES, metadata, readonly, sha, revision
from .memory import configure
from .spikes import LEGACY as MODES
from .world import load, pack

ORIGIN = 'V-R6-70000-75000'
START, END = 75000, 75500


def trial(b, x, learned):
    # Each call begins from the same membrane, adaptation and last spike vector.
    test = copy.copy(b)
    test.cell = c = copy.copy(b.cell)
    # integrate() replaces its three state arrays. Don't share writable data.
    c.voltage, c.adapt, c.fired = c.voltage.copy(), c.adapt.copy(), c.fired.copy()
    if not learned:
        c.delta = np.zeros_like(c.delta)
    c.mode = 'lif'  # freeze plasticity during the single forward pass
    c.watch = True
    y = test.forward(x)
    return dict(y=y, spikes=[events for events, _ in c.ticks[1:]],
                readouts=[out for _, out in c.ticks[1:]])


def probe(actors):
    counts = [0] * 4
    affected = 0
    transient, averaged, trains = set(), set(), set()
    examples = [None] * 4
    for a in actors:
        b = a.brain
        any_change = False
        for i in range(4):
            eyes = [0.] * a.rays
            if i in (1, 2):
                eyes[0 if i == 1 else -1] = 1.
            x = eyes + [.4, .6, 0., float(i == 3)]
            off, on = (trial(b, x, k) for k in (False, True))
            difference = max(abs(u-v) for u, v in zip(off['y'], on['y']))
            motor_delta = np.subtract(on['readouts'], off['readouts'])
            if on['spikes'] != off['spikes']:
                trains.add(a.id)
            if np.max(np.abs(motor_delta)) > .05:
                transient.add(a.id)
            if np.max(np.abs(motor_delta.mean(axis=0))) > .05:
                averaged.add(a.id)
            if difference > .05:
                counts[i] += 1
                any_change = True
            if examples[i] is None or examples[i]['difference'] < difference:
                examples[i] = dict(id=a.id, difference=difference, off=off, on=on,
                                   ids=b.cell.ids.tolist(), inputs=x, links=len(b.connections))
        affected += any_change
    return dict(counts=counts, affected=affected, examples=examples,
                any_tick=len(transient), average=len(averaged), spike_change=len(trains))


def analyze(mode, source):
    file = ARCHIVES / f'V-R6-{mode}-{START}-{END}.sqlite'
    with closing(readonly(file)) as db:
        meta = metadata(db)
        if (meta['parent'], meta['start'], meta['end'], meta['brain_mode'], meta['rounds']) != (
                ORIGIN, START, END, mode, 6):
            raise ValueError('Unexpected experiment')
        raw = db.execute('select content from anchors where t=?', (START,)).fetchone()[0]
        start = load(raw)
        configure(start.w.pools[0], 'plain')
        if sha(raw) != meta['source_sha'] or pack(start) != source:
            raise ValueError('Mismatch in matched initial world')
        rows = list(db.execute('select t,pop,eggs,grazed,births,deaths,energy,generation,events from steps order by t'))
        s, e = rows[0], rows[-1]
        state = db.execute('select content from anchors where t=?', (END,)).fetchone()[0]
    end = load(state)
    p, = end.w.pools
    if pack(end) != state:
        raise ValueError('Inexact end checkpoint')
    neural = json.loads(e['events']).get('neural', {})
    result = dict(mode=mode, run=file.stem, sha=sha(file.read_bytes()), code=meta['code'],
                  population=e['pop'], eggs=e['eggs'], generation=e['generation'],
                  births=e['births']-s['births'], deaths=e['deaths']-s['deaths'],
                  grazed=e['grazed']-s['grazed'], energy=e['energy'],
                  spikes=neural.get('spikes'), changed=neural.get('changed'))
    if mode != 'plain':
        result['probe'] = probe(p.prey)
        if mode == 'lif' and any(x['difference'] for x in result['probe']['examples']):
            raise ValueError('Change in negative control')
    return result


def collect():
    with closing(readonly(ARCHIVES / (ORIGIN + '.sqlite'))) as db:
        source = db.execute('select content from anchors where t=?', (START,)).fetchone()[0]
    groups = []
    for mode in ('plain', *MODES):
        r = analyze(mode, source)
        print(mode, r['population'], r['deaths'], r.get('probe', {}).get('affected'), flush=True)
        groups.append(r)
    return dict(origin=sha(source), code=revision(), groups=groups)


if __name__ == '__main__':
    out = BASE / 'history' / 'pulse.json'
    out.write_bytes(json.dumps(collect(), separators=(',', ':'), allow_nan=False).encode())
