"""Exercise both live launchers through the first confirmed split, including disk resume."""
import json
import tempfile
from .playback import ROOT, REFERENCE, CHANNEL_REFERENCE, Session
from .trials import priority


def verify(ref,name):
    with tempfile.TemporaryDirectory() as folder:
        lab=Session(reference=ref,folder=folder)
        snapshot=lab.command(dict(op='state'))
        seed,arm=snapshot['config']['seed'],snapshot['arm']
        trial=ROOT/'experiments'/name/f'{arm}-{seed}.json'
        rows=json.loads(trial.read_text(encoding='utf8'))['series']
        timeline={m['step']:m for m in rows}
        expected=rows[-1]['first']
        assert expected is not None
        assert snapshot['frames'][0]['t']==35999
        state=lab.command(dict(op='save'))
        def advance(until):
            nonlocal state
            while lab.run.w.step<until:
                previous=lab.run.w.step
                state=lab.command(dict(op='advance', n=min(80,until-previous),
                    serial=state['serial'], version=state['version'], samples=len(lab.run.history),goal='split'))
                assert lab.run.w.step>previous
                for m in state['history']:
                    assert timeline[m['step']]==m, (seed,m['step'])
                if state['stopped']:
                    assert state['stopped']=='split' and lab.run.w.step==expected
                    break
        advance(37500)
        state=lab.command(dict(op='save'))
        lab.command(dict(op='new',config={'seed':1}))
        state=lab.command(dict(op='load'))
        assert lab.run.w.step==37500
        advance(expected+200)
        assert state['stopped']=='split' and lab.run.w.step==expected
        assert lab.run.monitor.first==expected
        print(name,seed,expected,'live stop and resume verified',flush=True)


if __name__=='__main__':
    priority()
    verify(REFERENCE,'ana')
    verify(CHANNEL_REFERENCE,'gecit')
