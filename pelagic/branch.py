"""Lift each 18,000 checkpoint once. Keep its two original random streams intact."""
import gzip
import hashlib
import json
import random
from pathlib import Path
from statistics import fmean
from reef.long_sea import END, checkpoint, MAPS
from reef.playback import Run
from .volume import Volume, TRAITS, seabed, day

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'runs'
ARMS = ('niche','control')
START = END
VERSION = 1


def attach(r):
    w = r.w
    old, = w.pools
    if old.predators or w.cfg.hunts or old.settings.allow_hunts:
        raise ValueError('This branch requires a non-hunting sea')
    p = Volume.__new__(Volume)
    p.__dict__.update(vars(old))
    p.track.clear()
    w.pools = [p]
    p.bed = seabed(p.atlas)
    p.sun = day(p.step)
    p.odor = {}
    return p


def lift(key,arm,placement=0):
    if key not in MAPS or arm not in ARMS:
        raise ValueError('Unknown sea')
    src = checkpoint(key,arm,START).read_bytes()
    r = Run.load(src)
    w = r.w
    if w.step!=START or w.cfg.terrain!=key or w.cfg.niches!=(arm=='niche'):
        raise ValueError('Source mismatch')
    p = attach(r)
    p.origin = dict(key=key,arm=arm,step=w.step,source=hashlib.sha256(src).hexdigest(),
                    serial=w.serial,gen=p.peak[0],births=p.births[0],pop=len(p.prey),
                    eggs=len(p.eggs),natural=p.tally['natural'],grazed=p.tally['grazed'])
    if placement:
        p.origin['placement'] = placement
    for a in p.prey+[e.child for e in p.eggs]:
        rng = random.Random(f'{w.cfg.seed}/{key}/{a.id}/depth'+(f'/{placement}' if placement else ''))
        a.z = 1+(p.floor(a.x,a.y)-2)*rng.random()
        a.vz = 0.
        for k in TRAITS:
            setattr(a,k,.5)
    for b in p.plants:
        p.anchor(b)
    for s in p.scraps:
        s.z = p.floor(s.x,s.y)-.55
    return r


def freeze(r):
    p, = r.w.pools
    if not isinstance(p,Volume):
        raise ValueError('3D run required')
    payload = json.loads(gzip.decompress(r.freeze()))
    # Different envelope so that 2D loading cannot silently drop the vertical data.
    bundle = dict(pelagic=VERSION,origin=p.origin,bed=p.bed,plants=[b.z for b in p.plants],
                  scraps=[s.z for s in p.scraps],odor=list(p.odor.items()),state=payload)
    return gzip.compress(json.dumps(bundle,allow_nan=False,separators=(',',':')).encode(),
                         compresslevel=4,mtime=0)


def resume(blob):
    data = json.loads(gzip.decompress(blob))
    if data.get('pelagic')!=VERSION:
        raise ValueError('3D checkpoint required')
    r = Run.load(gzip.compress(json.dumps(data['state']).encode(),compresslevel=1))
    p = attach(r)
    p.origin,p.bed = data['origin'],data['bed']
    p.odor = {tuple(k):v for k,v in data['odor']}
    for items,field in ((p.plants,'plants'),(p.scraps,'scraps')):
        for item,z in zip(items,data[field],strict=True):
            item.z = z
    return r


def metrics(r):
    p, = r.w.pools
    animals = p.prey
    h = r.history[-1]
    bins = [0]*6
    for a in animals:
        bins[int(a.z//5)] += 1
    return dict(t=p.step,pop=len(animals),eggs=len(p.eggs),plants=len(p.plants),
                born=p.births[0]-p.origin['births'],lost=p.tally['natural']-p.origin['natural'],
                gen=p.peak[0],originals=sum(a.id<=p.origin['serial'] for a in animals),
                grazed=p.tally['grazed']-p.origin['grazed'],bins=bins,
                dark=sum(a.z>=15 for a in animals),
                bottom=sum(p.floor(a.x,a.y)-a.z<=2 for a in animals),
                state=h['state'],first=h['first'],gap=h['gap'],expected=h['expected'],
                observed=h['observed'],unique=h['unique'],sample=h['step'],
                **{k:round(fmean(getattr(a,k) for a in animals),5) if animals else None
                   for k in ('z','energy','eco',*TRAITS)})

