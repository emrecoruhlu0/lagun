"""Sampling shared by the portable replay and the interactive laboratory."""
from dataclasses import asdict
from math import tau
from pathlib import Path
import base64
import gzip
import json

from .isolation import Monitor, measure, PERIOD
from .model import Bays, Experiment
from .branches import switch
from . import checkpoint, genome

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / 'reference.json.gz'
CHANNEL_REFERENCE = ROOT / 'channel.json.gz'
MATURE = ROOT / 'mature.json.gz'
CHANNEL_ARMS = ('channel', 'channel_any', 'gradient', 'full_any')
ARMS = ('linked', 'random', 'independent', 'gradient')
LIVE_ARMS = (*ARMS, 'channel', 'channel_any', 'full_any')


def compress(x):
    raw = json.dumps(x, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()
    return base64.b64encode(gzip.compress(raw, 6, mtime=0)).decode()


def frame(w):
    pools = []
    for p in w.pools:
        animals = [[a.id, round(a.x*100), round(a.y*100), round(a.angle%tau*100),
                    round(a.size*100), round(a.energy), a.age, round(a.reserve)]
                   for a in p.prey]
        plants = [[round(v.x*10), round(v.y*10)] for v in p.plants]
        if w.cfg.niches:
            from .niches import is_attached
            for row,a in zip(animals,p.prey):
                row.extend([a.film,a.plankton])
            for row,item in zip(plants,p.plants):
                row.append(int(is_attached(p.atlas,item.x,item.y)))
        eggs = [[e.child.id, round(e.child.x*100), round(e.child.y*100), e.due] for e in p.eggs]
        scraps = [[round(r.x*10), round(r.y*10)] for r in p.scraps]
        pools.append(dict(a=animals, p=plants, e=eggs, s=scraps, optimum=round(p.optimum, 3)))
    result = dict(t=w.step, pools=pools, born=sum(p.births[0] for p in w.pools),
                gen=max(p.peak[0] for p in w.pools), events=list(w.events)[-5:])
    if w.cfg.terrain != 'bays':
        result['census'] = w.pools[0].census()
    return result


def page(session=None, payload=None):
    html = (ROOT/'static/index.html').read_text(encoding='utf8')
    for key, path in [('<!--STYLE-->', 'lab.css'), ('/*APP*/', 'lab.js')]:
        extra = 'atlas.' + path.split('.')[-1]
        files = (path, extra, 'shelf.js') if path.endswith('.js') else (path, extra)
        html = html.replace(key, '\n'.join((ROOT/'static'/f).read_text(encoding='utf8')
                                         for f in files))
    if payload and 'maps' in payload:
        html = html.replace('<span>Boğaz</span>Deney', '<span>Takımada</span>Deney')
    return html.replace('/*KEY*/null', json.dumps(session)).replace('/*DATA*/null',
                                                                  json.dumps(payload))


class Run:
    def __init__(self, cfg=None, profile=None):
        source = genome.parse(profile) if profile is not None else None
        self.w = Bays(cfg or Experiment(), archive=True)
        if source is not None:
            genome.found(self.w,source)
        self.monitor = Monitor()
        self.history = [self.monitor.sample(measure(self.w))]

    @classmethod
    def load(cls, blob):
        obj = cls.__new__(cls)
        obj.w, obj.monitor, obj.history = checkpoint.decode_world(blob)
        return obj

    def freeze(self):
        return checkpoint.encode_world(self.w, self.monitor, self.history)

    def advance(self, count, goal=None):
        if goal not in (None, 'egg', 'generation', 'split', 'contact'):
            raise ValueError('Goal')
        original = self.w.serial
        peak = max(p.peak[0] for p in self.w.pools)
        for _ in range(count):
            if not any(p.prey or p.eggs for p in self.w.pools):
                return 'extinct'
            self.w.update()
            extinct = not any(p.prey or p.eggs for p in self.w.pools)
            if self.w.step % PERIOD == 0 or extinct:
                self.history.append(self.monitor.sample(measure(self.w)))
            if extinct:
                return 'extinct'
            if ((goal == 'egg' and original != self.w.serial)
                    or (goal == 'generation' and max(p.peak[0] for p in self.w.pools) > peak)
                    or (goal == 'split' and self.monitor.active)
                    or (goal == 'contact' and self.w.in_contact)):
                return goal
        return None

    def state(self, since=0, seen=0):
        result = dict(config=asdict(self.w.cfg), contact=self.w.contact_at,
                    meta={k: self.w.archive[k] for k in range(max(1, since+1), self.w.serial+1)},
                    serial=self.w.serial, frames=[frame(self.w)], history=self.history[seen:])
        if not since and self.w.cfg.terrain != 'bays':
            result['atlas'] = self.w.pools[0].atlas.public(self.w.cfg)
        return result


class Session:
    def __init__(self, cfg=None, reference=REFERENCE, folder=None):
        self.template = genome.pack(Bays().animals[0])
        self.reference = Path(reference)
        self.folder = Path(folder) if folder else ROOT/'saves'
        self.save_path = self.folder / 'bookmark.json.gz'
        self.active = None
        self.version = 0
        if cfg is None and self.reference.exists():
            self.fork('channel' if self.reference==CHANNEL_REFERENCE else 'linked')
        else:
            self.run = Run(cfg)

    def fork(self, name):
        if name not in LIVE_ARMS:
            raise ValueError('Arm')
        r = Run.load(self.reference.read_bytes())
        if r.w.in_contact or r.w.step != r.w.contact_at-1:
            raise ValueError('Not a fork point')
        switch(r.w, name)
        self.run = r
        self.active = name

    def command(self, data):
        if not isinstance(data, dict):
            raise ValueError('Command')
        op = data['op']
        prev = self.run.w.step
        seen = since = 0
        stopped = None
        if op == 'validate':
            return genome.pack(genome.parse(data['profile']))
        if op == 'genome':
            return self.template if 'id' not in data else genome.specimen(self.run.w,data['id'])
        if op == 'new':
            options = dict(data['config'])
            profile = data.get('profile')
            if profile is not None and 'width' not in options:
                options['width'] = genome.parse(profile).width
            cfg = Experiment(**options)
            self.run = Run(cfg, profile)
            self.active = None
        elif op == 'ocean_checkpoint':
            from .long_sea import checkpoint as ocean_file, END, FORK
            from .ocean import MAPS
            terrain, arm, step = data['terrain'], data['arm'], data['step']
            if (self.run.w.cfg.terrain=='bays' or terrain not in MAPS or
                    arm not in ('control','niche') or type(step) is not int or step not in (FORK,END)):
                raise ValueError('Unknown sea')
            candidate = Run.load(ocean_file(terrain,arm,step).read_bytes())
            if (candidate.w.step!=step or candidate.w.cfg.terrain!=terrain or
                    candidate.w.cfg.niches != (arm=='niche')):
                raise ValueError('Wrong checkpoint')
            self.run = candidate
            self.active = None
        elif op == 'fork':
            self.fork(data['arm'])
        elif op in ('load','mature'):
            self.run = Run.load((MATURE if op=='mature' else self.save_path).read_bytes())
            self.active = None
        elif op == 'save':
            self.folder.mkdir(parents=True, exist_ok=True)
            r = self.run
            checkpoint.write(self.save_path, r.w, r.monitor, r.history)
        elif op == 'open':
            if not self.run.w.in_contact:
                self.run.w.open_now()
                self.run.advance(1)
        elif op == 'advance':
            n = data['n']
            if type(n) is not int or not 1 <= n <= 100:
                raise ValueError('Steps')
            if data.get('version') == self.version:
                since = data.get('serial', 0)
                seen = data.get('samples', 0)
                if (type(since) is not int or not 0 <= since <= self.run.w.serial or
                        type(seen) is not int or not 0 <= seen <= len(self.run.history)):
                    raise ValueError('Range')
            stopped = self.run.advance(n, data.get('goal'))
        elif op != 'state':
            raise ValueError('Command')
        if op in ('new', 'fork', 'load', 'mature','ocean_checkpoint'):
            self.version += 1
        state = self.run.state(since, seen)
        if self.run.w.cfg.terrain != 'bays':
            p = self.run.w.pools[0]
            state['track'] = [s for s in p.track if not since or s[0] > prev]
            if not since:
                from .long_sea import checkpoint as ocean_file, END, FORK
                from .ocean import MAPS
                state['snapshots'] = [[k, arm, t] for k in MAPS for arm in ('control','niche')
                                      for t in (FORK,END) if ocean_file(k,arm,t).is_file()]
        return dict(**state, arm=self.active, version=self.version, stopped=stopped,
                    delta=bool(since), saved=self.save_path.exists(), ready=self.reference.exists(), mature=MATURE.exists(),
                    default_arm='channel' if self.reference==CHANNEL_REFERENCE else 'linked',
                    profile=None if since else getattr(self.run.w, 'profile', None))

