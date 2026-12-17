"""Render the selected experiment into a self-contained, four-arm replay."""
import argparse
from pathlib import Path
from .branches import DEFAULT_ARMS as ARMS, switch, fingerprint
from .playback import Run, frame, page, compress, ROOT, CHANNEL_ARMS
from .model import Experiment
from .trials import priority


def capture(r, stop, folder, tag):
    w = r.w
    samples = []
    while w.step < stop:
        stride = 2 if (w.step < 620 or abs(w.step-w.contact_at) < 380
                       or (tag == "linked" and 2800 <= w.step-w.contact_at < 3500)
                       or stop-w.step < 220) else 80
        n = min(stop-w.step, stride-w.step % stride)
        r.advance(n)
        samples.append(frame(w))
        if w.step % 2000 == 0:
            (folder/'record.progress').write_text(f'{tag} {w.step} / {stop}', encoding='utf8')
    return samples


def render(folder, target, arms=ARMS):
    parts = {}
    for tag in ['before', *arms]:
        parts[tag] = (folder/(tag+'.txt')).read_text(encoding='ascii')
    target.write_text(page(payload=parts), encoding='utf8')
    print(target.name, round(target.stat().st_size/1024**2, 2), 'MiB', flush=True)


def generate(cfg, end, folder, arms=ARMS):
    folder.mkdir(exist_ok=True, parents=True)
    reference = folder / 'reference.json.gz'
    pre_file = folder / 'before.txt'
    if reference.exists() and pre_file.exists():
        r = Run.load(reference.read_bytes())
        if r.w.cfg != cfg or r.w.step != cfg.contact - 1:
            raise ValueError('Use another demo folder')
    else:
        r = Run(cfg)
        initial = frame(r.w)
        before = [initial] + capture(r, cfg.contact-1, folder, 'start')
        reference.write_bytes(r.freeze())
        head = r.state()
        head.update(frames=before, fork=fingerprint(r.w), end=end)
        pre_file.write_text(compress(head), encoding='ascii')
    count, seen = r.w.serial, len(r.history)
    for name in arms:
        target = folder/(name+'.txt')
        if target.exists():
            continue
        r = Run.load(reference.read_bytes())
        switch(r.w, name)
        frames = capture(r, end, folder, name)
        state = r.state(count, seen)
        state['frames'] = frames
        target.write_text(compress(state), encoding='ascii')
        print(name, len(frames), r.history[-1]['state'], r.history[-1]['first'], flush=True)
    (folder/'record.progress').unlink(missing_ok=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--seed', type=int, default=122)
    p.add_argument('--contact', type=int, default=36000)
    p.add_argument('--end', type=int, default=48000)
    p.add_argument('--html', default='Bogaz.html')
    p.add_argument('--channel', action='store_true')
    p.add_argument('--render-only', action='store_true')
    args = p.parse_args()
    arms = ARMS
    energy = 120.
    prefix = 'demo'
    if args.channel:
        args.seed, args.contact, args.end = 120, 36000, 54000
        args.html, prefix, energy, arms = 'Bogaz-Gecit.html', 'channel', 145., CHANNEL_ARMS
    if not 100 <= args.contact < args.end:
        p.error('Invalid interval')
    priority()
    folder = ROOT/'experiments'/f'{prefix}-{args.seed}-{args.contact}-{args.end}'
    if not args.render_only:
        generate(Experiment(seed=args.seed, contact=args.contact, founder_energy=energy), args.end, folder, arms)
    render(folder, Path(args.html), arms)


if __name__ == '__main__':
    main()
