"""Add exact short-interval frames to an existing demo. Verify overlap before writing."""
from .playback import ROOT, Run, frame, compress, Experiment, switch
from .verify_replay import read
from .trials import priority
from .replay import render
import json


def fill(folder, tag, run, start, end):
    run.advance(start-run.w.step)
    obj = read(folder, tag)
    stored = {f['t']: f for f in obj['frames']}
    checked = 0
    for i in range(start, end+1, 2):
        if run.w.step < i:
            run.advance(i-run.w.step)
        f = frame(run.w)
        if i in stored:
            assert json.loads(json.dumps(f)) == stored[i], i
            checked += 1
        stored[i] = f
    assert checked > 2
    obj['frames'] = [stored[t] for t in sorted(stored)]
    target = folder / (tag+'.txt')
    partial = target.with_suffix('.partial')
    partial.write_text(compress(obj), encoding='ascii')
    partial.replace(target)
    print(tag, len(stored), 'overlaps', checked, flush=True)


if __name__ == '__main__':
    priority()
    folder = ROOT/'experiments/demo-122-36000-48000'
    fill(folder, 'before', Run(Experiment(seed=122)), 400, 620)
    r = Run.load((folder/'reference.json.gz').read_bytes())
    switch(r.w, 'linked')
    fill(folder, 'linked', r, 38800, 39500)
    render(folder, ROOT.parent/'raporlar/Bogaz.html')
