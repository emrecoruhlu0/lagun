"""Run each geography from the same founders, save sampled frames and an offline player."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
import json

from .ocean import MAPS, experiment
from .playback import Run, ROOT, compress, frame, page
from .trials import priority, atomic

from .atlas_trials import OUT, SEEDS, path_for, results as trial_results


def simulate(key, seed=73):
    run = Run(experiment(key, seed))
    sea = run.w.pools[0]
    frames = [frame(run.w)]
    observations = []
    for t in range(1, 6001):
        stopped = run.advance(1)
        closeup = seed == 75 and 1780 <= t <= 2020
        if closeup or t <= 120 or t % 20 == 0 or 2980 <= t <= 3100 or t >= 5880 or stopped:
            frames.append(frame(run.w))
        if t % 100 == 0 or stopped:
            observations.append(dict(t=t, gen=sea.peak[0], **sea.census()))
        if t % 1000 == 0 or stopped:
            print(key, t, len(sea.prey), len(sea.eggs), sea.peak[0], sea.births[0], flush=True)
        if stopped:
            break
    data = run.state()
    data['frames'] = frames
    result = dict(config=data['config'], labels=data['atlas']['labels'], area=data['atlas']['area'],
                  initial=frames[0]['census'], samples=observations, last=run.history[-1])
    file = path_for(key,seed)
    if seed == 75 and file.exists():
        original = json.loads(file.read_text(encoding='utf8'))
        if result != original:
            raise ValueError('Close-up did not reproduce the recorded run')
    else:
        atomic(file, result)
    file.with_suffix('.b64').write_text(compress(data), encoding='ascii')


def build():
    maps = {k: (OUT/(k+'.b64')).read_text(encoding='ascii') for k in MAPS}
    results = {k: json.loads((OUT/(k+'.json')).read_text(encoding='utf8')) for k in MAPS}
    summary = {k: r['last'] for k, r in results.items()}
    complete = all(path_for(key, seed).exists() for key in MAPS for seed in SEEDS)
    trials = trial_results() if complete else None
    runs = [json.loads(path_for(k, seed).read_text(encoding='utf8')) for k in MAPS
            for seed in (SEEDS if complete else (73,))]
    with (ROOT.parent/'veri/Takimada.csv').open('w', encoding='utf-8-sig', newline='') as out:
        writer = csv.writer(out, delimiter=';')
        writer.writerow(['Harita','Başlangıç tohumu','Adım','En ileri nesil','Habitat','Alan','Canlı','Yumurta','Bitki',
                         'Toplam doğum','Toplam giriş','Ortalama uyum'])
        for r in runs:
            key = r['config']['terrain']
            for sample in [dict(t=0, gen=0, **r['initial']), *r['samples']]:
                for label, area, zone in zip(r['labels'], r['area'], sample['zones']):
                    eco = str(zone['eco']).replace('.', ',') if zone['eco'] is not None else ''
                    writer.writerow([MAPS[key], r['config']['seed'], sample['t'], sample['gen'], label, area, zone['pop'],
                                     zone['eggs'], zone['plants'], zone['births'], zone['arrivals'], eco])
    recovery = path_for('atoll',75).with_suffix('.b64')
    if recovery.exists():
        maps['recovery'] = recovery.read_text(encoding='ascii')
    html = page(payload=dict(maps=maps, summary=summary, trials=trials))
    (ROOT.parent/'raporlar/Takimada.html').write_text(html, encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--recovery', action='store_true')
    parser.add_argument('--simulate-only', action='store_true')
    args = parser.parse_args()
    if args.recovery:
        priority()
        OUT.mkdir(parents=True, exist_ok=True)
        simulate('atoll', 75)
    elif not args.reuse:
        OUT.mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(max_workers=3, initializer=priority) as pool:
            list(pool.map(simulate, MAPS))
    if not args.simulate_only:
        build()
