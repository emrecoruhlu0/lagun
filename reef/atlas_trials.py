"""Paired repeats of the same three landscapes with new founder seeds."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import json
import time
from .ocean import MAPS, experiment
from .playback import ROOT, Run
from .trials import priority, atomic

OUT = ROOT / 'experiments' / 'takimada'
SEEDS = (73, 74, 75)


def repeat(pair):
    terrain, seed = pair
    tick = time.perf_counter()
    run = Run(experiment(terrain, seed))
    sea, = run.w.pools
    result = dict(config=asdict(run.w.cfg), labels=sea.atlas.public(run.w.cfg)['labels'],
                  area=sea.atlas.area, initial=sea.census(), samples=[])
    while run.w.step < 6000:
        stopped = run.advance(100)
        result['samples'].append(dict(t=run.w.step, gen=sea.peak[0], **sea.census()))
        if run.w.step % 2000 == 0 or stopped:
            print(terrain, seed, run.w.step, len(sea.prey), sea.peak[0],
                  round(time.perf_counter()-tick, 1), flush=True)
        if stopped:
            break
    result['last'] = run.history[-1]
    atomic(path_for(terrain,seed),result)


def path_for(key, seed):
    return OUT/((key if seed==73 else f'{key}-{seed}')+'.json')


def results():
    rows = []
    for key in MAPS:
        for seed in SEEDS:
            file = path_for(key, seed)
            result = json.loads(file.read_text(encoding='utf8'))
            assert result['config']==asdict(experiment(key,seed))
            last = result['last']
            zones = result['samples'][-1]['zones']
            assert sum(r['pop'] for r in zones)==last['pop'][0]
            assert sum(r['births'] for r in zones)==last['births']
            rows.append(dict(map=key,seed=seed,end=last['step'],pop=last['pop'][0],gen=last['gen'],
                             births=last['births'],split=last['first'],kelp=zones[2]['births'],
                             start=sum(row['pop'] for row in result['initial']['zones']),
                             steps=[s['t'] for s in result['samples']],
                             curve=[sum(r['pop'] for r in s['zones']) for s in result['samples']]))
    return rows


if __name__=='__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=3, initializer=priority) as pool:
        list(pool.map(repeat, [(terrain,seed) for seed in SEEDS for terrain in MAPS
                               if seed != 73 or not (OUT/f'{terrain}.json').exists()]))
    for row in results():
        print(row['map'],row['seed'],row['end'],row['pop'],row['gen'],row['kelp'])
