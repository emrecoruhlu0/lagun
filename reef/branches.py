"""Switch only the choice rule at contact, from an identical evolved history."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from dataclasses import asdict, replace
from datetime import datetime
import hashlib
from pathlib import Path
import random
import time
import json
import numpy as np

from .isolation import measure, Monitor, PERIOD
from .model import Bays, Experiment
from .trials import ROOT, now, priority, atomic

ARMS = dict(linked={}, random=dict(mode='random'), independent=dict(mode='independent'),
            gradient=dict(common=False))
DEFAULT_ARMS = tuple(ARMS)
ARMS.update(channel=dict(common=False, mixing=.10),
            channel_any=dict(common=False, mixing=.10, mode='random'),
            full_any=dict(common=False, mode='random'))


def fingerprint(w):
    """Checksum of identities, states, loci and controller weights just before mixing."""
    h = hashlib.sha256()
    for p in w.pools:
        for a in p.prey + [e.child for e in p.eggs]:
            h.update(repr((a.id, a.parent, a.second_parent, a.age, a.x, a.y, a.energy, a.genes,
                           a.eco_loci, a.signal_loci, a.width, a.brain.connections)).encode())
    return h.hexdigest()


def switch(w, name):
    if w.in_contact:
        raise ValueError('Already in contact')
    w.cfg = replace(w.cfg, **ARMS[name])


def advance(w, monitor, series, stop, progress, name, started, deadline):
    while w.step < stop:
        if not w.animals and not any(p.eggs for p in w.pools):
            break
        w.update()
        extinct = not any(p.prey or p.eggs for p in w.pools)
        if w.step % PERIOD == 0 or w.step == stop or extinct:
            sample = measure(w)
            if w.step % PERIOD == 0 or extinct:
                monitor.sample(sample)
            else:
                # Keep the exact last isolated observation, without advancing the monitor.
                sample['state'] = series[-1]['state']
            series.append(sample)
            if w.step % 1000 == 0 or w.step == stop:
                atomic(progress, dict(name=name, time=now().isoformat(), seconds=round(time.monotonic()-started, 2),
                                      target=stop, last=sample))
                if deadline and now() >= deadline:
                    raise TimeoutError


def compare(job):
    cfg, names, steps, folder, deadline = job
    progress = folder / f'seed-{cfg.seed}.progress'
    if deadline and now() >= deadline:
        return 'omitted'
    missing = []
    for name in names:
        path = folder / f'{name}-{cfg.seed}.json'
        if not path.exists():
            missing.append(name)
        else:
            saved = json.loads(path.read_text(encoding='utf8'))
            if Experiment(**saved['initial']) != cfg or saved['steps'] != steps:
                raise ValueError(path)
            last = saved['series'][-1]
            if last['step'] < steps and last['state'] != 'extinct':
                # Recompute incomplete results left by a previous sampler.
                missing.append(name)
    if not missing:
        return f'cached {cfg.seed}'
    start = now()
    t = time.monotonic()
    w = Bays(cfg)
    m = Monitor()
    series = [m.sample(measure(w))]
    try:
        advance(w, m, series, cfg.contact-1, progress, 'isolation', t, deadline)
        digest = fingerprint(w)
        rand, nprand = random.getstate(), np.random.get_state()
        results = []
        for name in missing:
            lab = deepcopy(w)
            tracker = deepcopy(m)
            rows = series.copy()
            switch(lab, name)
            assert digest == fingerprint(lab)
            random.setstate(rand)
            np.random.set_state(nprand)
            advance(lab, tracker, rows, steps, progress, name, t, deadline)
            data = dict(name=name, config=asdict(lab.cfg), initial=asdict(cfg), start=start.isoformat(),
                        steps=steps, series=rows, fork=digest, end=now().isoformat(),
                        seconds=round(time.monotonic()-t, 2),
                        attempts=[lab.totals['tries', i] for i in range(3)],
                        accepted=[lab.totals['yes', i] for i in range(3)])
            atomic(folder/f'{name}-{cfg.seed}.json', data)
            results.append((name, tracker.first, rows[-1]['state']))
        progress.unlink(missing_ok=True)
        return f'{cfg.seed}: {results} after {time.monotonic()-t:.1f}s'
    except TimeoutError:
        return f'deadline {cfg.seed}'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--seeds', nargs='+', type=int, default=list(range(120, 132)))
    p.add_argument('--arms', nargs='+', choices=ARMS, default=list(DEFAULT_ARMS))
    p.add_argument('--contact', type=int, default=36000)
    p.add_argument('--steps', type=int, default=48000)
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--until', type=datetime.fromisoformat)
    p.add_argument('--width', type=float, default=.135)
    p.add_argument('--selection', type=float, default=.65)
    p.add_argument('--radius', type=float, default=10.)
    p.add_argument('--hunts', action='store_true')
    p.add_argument('--energy', type=float, default=120.)
    if (args := p.parse_args()).until and args.until.tzinfo is None:
        p.error('Include timezone with --until')
    if args.steps <= args.contact or args.contact % PERIOD or args.steps % PERIOD:
        p.error('Use multiples of 100 and steps > contact')
    if not args.name.replace('-', '').replace('_', '').isalnum():
        p.error('name')
    folder = ROOT / args.name
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(Experiment(seed=seed, contact=args.contact, width=args.width, radius=args.radius,
                        selection=args.selection, hunts=args.hunts, founder_energy=args.energy),
             list(dict.fromkeys(args.arms)), args.steps, folder, args.until)
            for seed in dict.fromkeys(args.seeds)]
    with ProcessPoolExecutor(args.workers, initializer=priority) as ex:
        for result in ex.map(compare, jobs):
            print(result, flush=True)


if __name__ == '__main__':
    main()
