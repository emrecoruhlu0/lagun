import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter
from habitat import LabWorld


def run(job):
    path, seed, steps, watch, interactive = job
    world = LabWorld(json.loads(path.read_text(encoding='utf-8-sig')), seed)
    history = {k: [] for k in ['gen', 'pred_pop', 'prey_pop', 'plant_pop']}
    extinct = {}
    renderer = None
    if interactive:
        import msvcrt
        print('Terminal: V = show/hide, Q = stop')
    start = perf_counter()
    for step in range(steps + 1):
        if step:
            world.update()
        for key, group in [('prey', world.prey), ('predator', world.predators)]:
            if not group:
                extinct.setdefault(key, step)
        if step % 25 == 0:
            for series, value in zip(history.values(), (step, len(world.predators), len(world.prey), len(world.plants))):
                series.append(value)
                if len(series) > 1000:
                    series.pop(0)
        if interactive and msvcrt.kbhit():
            key = msvcrt.getwch().lower()
            if key == 'q':
                break
            if key == 'v':
                watch = not watch
        if watch and renderer is None:
            from render import Renderer, plt
            renderer = Renderer(world)
            next_draw = step
        if renderer and not watch:
            renderer.close()
            renderer = None
        if renderer and step >= next_draw:
            if not plt.fignum_exists(renderer.fig.number):
                watch = False
                renderer = None
            else:
                if step == 0:
                    world.cache_frame_data()
                renderer.render(step, step, history)
                next_draw = step + max(1, renderer.get_steps_per_frame())
        if not world.prey and not world.predators:
            break
    elapsed = perf_counter() - start
    if renderer:
        renderer.close()
    row = dict(scenario=path.stem, seed=seed, steps=step, plants=len(world.plants))
    for key, group in [('prey', world.prey), ('predator', world.predators)]:
        row[key] = len(group)
        row[key+'_extinct'] = extinct.get(key, '')
        row[key+'_generation'] = max((a.generation for a in group), default='')
        for trait in ('max_speed', 'sight', 'fov', 'rays', 'max_age', 'mutation_rate'):
            row[key+'_'+trait] = round(sum(getattr(a, trait) for a in group)/len(group), 4) if group else ''
    row['steps_per_second'] = round(step/elapsed, 2)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('scenarios', nargs='+', type=Path)
    parser.add_argument('--seeds', type=int, nargs='+', default=[42])
    parser.add_argument('--steps', type=int, default=2000)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--watch', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    single = len(args.scenarios)*len(args.seeds) == 1
    if args.steps < 1 or args.workers < 1 or (args.watch and not single):
        parser.error('Positive steps/workers required. Watch one run at a time.')
    jobs = [(p, seed, args.steps, args.watch, single) for p in args.scenarios for seed in args.seeds]
    if single:
        rows = [run(jobs[0])]
    else:
        with ProcessPoolExecutor(max_workers=min(len(jobs), args.workers)) as pool:
            rows = list(pool.map(run, jobs))
    for r in rows:
        print(r['scenario'], r['seed'], r['steps'], 'prey', r['prey'], 'predator', r['predator'], r['steps_per_second'], 'steps/s')
    if args.out:
        with args.out.open('x', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    main()
