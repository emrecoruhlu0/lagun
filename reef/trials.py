"""Repeatable two-bay trials. Run from Simu with python -m reef.trials."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

from .model import Bays, Experiment
from .isolation import PERIOD, Monitor, measure

ROOT = Path(__file__).resolve().parent / 'experiments'
VARIANTS = dict(
    linked={},
    random=dict(mode='random'),
    independent=dict(mode='independent'),
    uniform=dict(contrast=0.),
    wild=dict(hunts=True),
    recovery=dict(hunts=True,hunt_interval=180),
    gradient=dict(common=False),
    narrow=dict(width=.075),
    wide=dict(width=.25),
    weak=dict(selection=.45),
    strong=dict(selection=1.5),
    rich=dict(richness=1.25),
    generous=dict(richness=1.5),
    large=dict(radius=10.),
    lean=dict(richness=.85),
    reserve=dict(founder_energy=180.),
    early=dict(founder_energy=145.),
)


def now():
    return datetime.now(timezone.utc)


def atomic(path, payload):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(',', ':')),
                   encoding='utf8')
    tmp.replace(path)


def simulate(job):
    name, cfg, steps, folder, deadline = job
    path = folder / f'{name}-{cfg.seed}.json'
    progress = path.with_suffix('.progress')
    if path.exists():
        data = json.loads(path.read_text(encoding='utf8'))
        if Experiment(**data['config']) != cfg or data['steps'] != steps:
            raise ValueError(f'Existing trial differs: {path}')
        return 'cached ' + path.stem
    if deadline and now() >= deadline:
        return 'skipped ' + path.stem
    t = time.monotonic()
    lab = Bays(cfg)
    monitor = Monitor()
    data = dict(name=name, config=asdict(cfg), start=now().isoformat(), steps=steps, series=[])
    for step in range(steps+1):
        if step:
            lab.update()
        extinct = not any(p.prey or p.eggs for p in lab.pools)
        if step % PERIOD == 0 or step == cfg.contact-1 or step == steps or extinct:
            sample = measure(lab)
            if step % PERIOD == 0 or extinct:
                monitor.sample(sample)
            else:
                sample['state'] = data['series'][-1]['state']
            data['series'].append(sample)
            if step % 1000 == 0:
                atomic(progress, dict(pid=os.getpid(), time=now().isoformat(),
                      seconds=round(time.monotonic()-t, 2), target=steps, last=sample))
                if deadline and now() >= deadline:
                    return 'paused ' + path.stem
            if extinct:
                break
    data.update(seconds=round(time.monotonic()-t, 2), end=now().isoformat(),
                attempts=[lab.totals['tries', i] for i in range(3)],
                accepted=[lab.totals['yes', i] for i in range(3)])
    atomic(path, data)
    progress.unlink(missing_ok=True)
    return f"{path.stem} {sample['step']} steps, gen {sample['gen']}, {sample['pop']}, {sample.get('state')}, {data['seconds']}s"


def priority():
    if os.name == 'nt':
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--seeds', nargs='+', type=int, default=[73])
    p.add_argument('--variants', nargs='+', choices=VARIANTS, default=['linked','random','uniform','independent'])
    p.add_argument('--contact', type=int, default=36000)
    p.add_argument('--steps', type=int, default=48000)
    p.add_argument('--workers', type=int, default=3)
    p.add_argument('--until', type=datetime.fromisoformat)
    p.add_argument('--selection', type=float, default=.65)
    p.add_argument('--width', type=float, default=.135)
    args = p.parse_args()
    if args.steps < PERIOD or args.steps % PERIOD or args.contact % PERIOD:
        p.error('Use positive multiples of 100 for contact and steps')
    if not args.name.replace('-', '').replace('_', '').isalnum():
        p.error('name')
    if args.until and args.until.tzinfo is None:
        p.error('Use ISO format UTC with timezone')
    folder = ROOT / args.name
    folder.mkdir(parents=True, exist_ok=True)
    jobs = []
    for seed in dict.fromkeys(args.seeds):
        for name in dict.fromkeys(args.variants):
            params = dict(selection=args.selection, width=args.width)
            params.update(VARIANTS[name])
            cfg = Experiment(seed=seed, contact=args.contact, **params)
            jobs.append((name, cfg, args.steps, folder, args.until))
    with ProcessPoolExecutor(max_workers=args.workers, initializer=priority) as ex:
        for result in ex.map(simulate, jobs):
            print(result, flush=True)


if __name__ == '__main__':
    main()
