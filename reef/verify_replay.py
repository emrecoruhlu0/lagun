"""Verify each portable trajectory against the independently run paired trials."""
import base64
import json
import gzip
from .playback import ROOT, ARMS, Run, CHANNEL_ARMS
from .branches import fingerprint


def read(folder, tag):
    payload = folder[tag] if isinstance(folder, dict) else (folder/f'{tag}.txt').read_bytes()
    return json.loads(gzip.decompress(base64.b64decode(payload, validate=True)))


def validate(folder, trials, seed=122, arms=ARMS, reference=None):
    head = read(folder, 'before')
    r = Run.load((reference or folder/'reference.json.gz').read_bytes())
    assert fingerprint(r.w) == head['fork']
    assert head['contact']-1 == r.w.step == head['frames'][-1]['t']
    for name in arms:
        tail = read(folder, name)
        d = json.loads((trials/f'{name}-{seed}.json').read_text(encoding='utf8'))
        assert d['fork'] == head['fork']
        rows = {m['step']:m for m in d['series']}
        history = head['history'] + tail['history']
        for x in history:
            y = rows[x['step']]
            assert x == y, (name,x['step'],[k for k in x if x[k] != y.get(k)])
        assert history[-1]['step'] == d['steps']
        meta = head['meta'] | tail['meta']
        for i,c in meta.items():
            assert all(str(p) in meta and p<int(i) for p in c['parents'])
            if c['gen']:
                assert len(set(c['parents']))==2
                assert c['gen']==1+max(meta[str(p)]['gen'] for p in c['parents'])
        frames = head['frames'] + tail['frames']
        assert all(f['t']<g['t'] for f,g in zip(frames,frames[1:]))
        for f in frames:
            ids = [a[0] for p in f['pools'] for a in p['a']+p['e']]
            assert len(set(ids))==len(ids)
            assert all(str(i) in meta for i in ids)
        print(name, len(history), 'samples,',len(frames),'frames,',len(meta),'identities verified')


def packed(name):
    html = (ROOT.parent/'raporlar'/name).read_text(encoding='utf8')
    return json.loads(html.split('const KEY=null, DATA=', 1)[1].split(';',1)[0])


if __name__ == '__main__':
    validate(packed('Bogaz.html'), ROOT/'experiments/ana', reference=ROOT/'reference.json.gz')
    validate(packed('Bogaz-Gecit.html'), ROOT/'experiments/gecit', 120,
             CHANNEL_ARMS, reference=ROOT/'channel.json.gz')

