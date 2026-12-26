"""Read-only diagnostics for Lagün's archived balance experiment. Run from repo root."""
from collections import Counter
from contextlib import closing
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ufuk.journal import ARCHIVES, observation, readonly, restore
from ufuk.marathon import START, STOP, SPAN, SEAS, run_name
from ufuk.foodweb import relatives
from pelagic.volume import offset
from scipy.spatial import cKDTree

WINDOWS = range(160000, 196000, 7000)
LENGTH = 100


def source(sea, t):
    return ARCHIVES / (run_name(sea, t - t % SPAN) + '.sqlite')


def replay(sea, lo):
    """Observe an independent copy, with no new decisions or extra RNG draws."""
    path = source(sea, lo)
    r = restore(path, lo)
    p = r.w.pools[0]
    counts = Counter()
    signal, strike, environment = p.signal, p.strike, p.environment
    sound, smell, listen = p.add_sound, p.add_pheromone, p.get_sound_level

    def record_signal(a, b, score):
        dx, dy, dz = offset(a, b, p.dimensions)
        bearing = (math.atan2(dy, dx) - a.angle + math.pi) % math.tau - math.pi
        outside = not (-.5 <= bearing / math.radians(a.fov) < .5)
        counts['signals'] += 1
        if outside:
            counts['outside'] += 1
        if any(a.z + f*dz > p.floor((a.x+f*dx) % p.width, (a.y+f*dy) % p.height) + .01
               for f in (.125, .25, .375, .5, .625, .75, .875)):
            counts['bed_between'] += 1
        return signal(a, b, score)

    def record_strike(b, group):
        if b.alive:
            for a, action in group:
                if not a.alive or relatives(a,b) or a.rest_until > p.step:
                    continue
                reach = .68*a.size + .46*b.size + (.38*a.patience if action == 'ambush' else 0.)
                a0, b0 = p.start[a.id], p.start[b.id]
                end = offset(a, b, p.dimensions)
                start = tuple((y-x+span/2) % span - span/2
                              for x,y,span in zip(a0,b0,p.box,strict=True))
                dv = tuple(y-x for x,y in zip(start,end,strict=True))
                f = min(1.,max(0.,-sum(x*v for x,v in zip(start,dv,strict=True)) /
                               max(1.e-12,sum(v*v for v in dv))))
                closest = math.hypot(*(x+f*v for x,v in zip(start,dv,strict=True)))
                counts['eligible_pairs'] += 1
                if math.hypot(*end) <= reach:
                    counts['end_in_range'] += 1
                elif closest <= reach:
                    counts['swept_only'] += 1
                    if math.hypot(*start) > reach:
                        counts['interior_only'] += 1
        return strike(b, group)

    def record_environment(a):
        x, y, z = a.x, a.y, a.z
        result = environment(a)
        counts['moves'] += 1
        counts['bottom'] += int(abs(a.z - p.floor(a.x, a.y) + .45) < 1.e-8)
        counts['top'] += int(abs(a.z - .45) < 1.e-8)
        counts['vz_over_one'] += int(abs(a.z - z) > 1)
        counts['speed_abs'] += float(abs(a.speed))
        counts['drift'] += math.hypot((a.x-x+150)%300-150, (a.y-y+90)%180-90)
        counts['swim_cost'] += float(.2*a.speed*a.speed*.8)
        counts['vertical_cost'] += float(.14*a.vz**2)
        counts['neural_cost'] += float(a.brain.cell.cost)
        counts['cross_bottom'] += int(any(
            z+f*(a.z-z) > p.floor((a.step_start[0]+f*((a.x-a.step_start[0]+150)%300-150))%300,
                                  (a.step_start[1]+f*((a.y-a.step_start[1]+90)%180-90))%180)+.01
            for f in (.25,.5,.75)))
        return result

    def emit_sound(*args):
        counts['sound'] += 1
        return sound(*args)

    def emit_smell(*args):
        counts['pheromone'] += 1
        return smell(*args)

    def hear(*args):
        value = listen(*args)
        counts['heard'] += int(value > 0)
        return value

    p.signal, p.strike, p.environment = record_signal, record_strike, record_environment
    p.add_sound, p.add_pheromone, p.get_sound_level = emit_sound, emit_smell, hear
    previous = {a.id for a in p.prey}
    with closing(readonly(path)) as db:
        for t, digest in db.execute('select t,digest from steps where t>? and t<=? order by t',
                                    (lo,lo+LENGTH)):
            r.advance(1)
            previous, row = observation(r, previous)
            if r.w.step != t or row[-1] != digest:
                raise ValueError(f'Replay mismatch at {t}')
            counts['steps'] += 1
            if len(p.prey) >= 2:
                pts = [(a.x,a.y,a.z) for a in p.prey]
                d, _ = cKDTree(pts,boxsize=p.box).query(pts,k=2)
                counts['positions'] += len(pts)
                counts['near_half'] += int((d[:,1]<.5).sum())
                counts['near_one'] += int((d[:,1]<1.).sum())
    if counts['steps'] != LENGTH:
        raise ValueError('Incomplete replay')
    return counts


def series():
    """Aggregate each (lo, hi] once and compare the two aligned time series."""
    data = {}
    for sea in SEAS:
        arrays = []
        for lo in range(START, STOP, SPAN):
            with closing(readonly(source(sea,lo))) as db:
                rows = db.execute('select t,pop,plants,eggs,energy,depth from steps where t>? order by t',
                                  (lo,)).fetchall()
                arrays.append(np.asarray([tuple(row) for row in rows],dtype=float))
        stamps,*cols = np.vstack(arrays).T
        if not np.array_equal(stamps,np.arange(START+1,STOP+1)):
            raise ValueError('Missing timestamps')
        data[sea] = cols
        print(sea,'zero plants',int((cols[1]==0).sum()),'below ten',int((cols[1]<10).sum()))
        for k,values in zip(('population','plants','eggs','energy','depth'),cols,strict=True):
            timings = [round(float(np.corrcoef(values[:-lag],values[lag:])[0,1]),4)
                       for lag in (400,600,1200)]
            print(sea,k,'mean',round(float(values.mean()),3),'r400/r600/r1200',timings)
    print('Between seas, same step', [round(float(np.corrcoef(x,y)[0,1]),4)
                                      for x,y in zip(*data.values(),strict=True)])
    return data


def export(path):
    """Refresh only the embedded measurements of the companion offline report."""
    records = {}
    for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
        sea, _, raw = line.partition(' ')
        if sea in SEAS and raw.startswith('{'):
            records[sea] = json.loads(raw)
    if set(records) != set(SEAS) or any(v['steps'] != LENGTH*len(WINDOWS) for v in records.values()):
        raise ValueError('Expected successful replay diagnostics for both seas')
    data = series()
    phase = np.arange(START+1, STOP+1) % 1200
    curves = []
    for x,y in zip(*data.values(),strict=True):
        def summary(v):
            means = np.bincount(phase, weights=v) / np.bincount(phase)
            return dict(means=means.round(3).tolist(), lag=round(float(np.corrcoef(v[:-1200],v[1200:])[0,1]),4))
        curves.append(dict(correlation=round(float(np.corrcoef(x,y)[0,1]),4), series=[summary(x),summary(y)]))
    payload = json.dumps(dict(curves=curves,observed=[records[s] for s in SEAS]),allow_nan=False,separators=(',',':'))
    report = Path(__file__).resolve().parents[1] / 'raporlar/Fizik-Analizi.html'
    start = '<script type="application/json" id="measurements">'
    template = report.read_text('utf8')
    if template.count(start) != 1:
        raise ValueError('Report template missing')
    prefix, rest = template.split(start)
    _, suffix = rest.split('</script>',1)
    report.write_bytes((prefix+start+payload+'</script>'+suffix).encode('utf8'))


if __name__ == '__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--export':
        export(sys.argv[2])
        sys.exit(0)
    if '--series' in sys.argv:
        series()
        sys.exit(0)
    for sea in SEAS:
        data = Counter()
        for t in WINDOWS:
            sample = replay(sea,t)
            data.update(sample)
            print(sea, t, 'verified', sample['steps'],flush=True)
        print(sea, json.dumps(dict(data),sort_keys=True),flush=True)
