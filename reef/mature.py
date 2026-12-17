"""Continue the replay's exact population to the end of the long follow-up."""
import json
from .branches import fingerprint, switch
from .trials import priority
from .playback import Run, ROOT, CHANNEL_REFERENCE
from .checkpoint import write


def main():
    priority()
    lab = Run.load(CHANNEL_REFERENCE.read_bytes())
    data = json.loads((ROOT/'experiments/uzun/channel-120.json').read_text(encoding='utf8'))
    assert lab.w.step==35999 and fingerprint(lab.w)==data['fork']
    switch(lab.w,'channel')
    expected = {x['step']: x for x in data['series']}
    for tick in range(36000,100001,100):
        lab.advance(tick-lab.w.step)
        assert lab.history[-1]==expected[tick],tick
        if tick%2000==0:
            (ROOT/'experiments/mature.progress').write_text(str(tick),encoding='ascii')
    write(ROOT/'mature.json.gz',lab.w,lab.monitor,lab.history)
    print('Checkpoint for seed 120 verified at',lab.w.step,'steps,',lab.w.serial,'IDs')
    (ROOT/'experiments/mature.progress').unlink(missing_ok=True)


if __name__=='__main__':
    main()
