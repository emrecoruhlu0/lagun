"""A uses the unmodified 3D engine. Experimental state lives in a separate envelope."""
from collections import Counter
from pathlib import Path
from statistics import fmean
import gzip
import hashlib
import json
import random

from pelagic.branch import resume, freeze, metrics
from pelagic.experiment import archive, snapshot, movie
from pelagic.volume import Volume
from reef.long_sea import store

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'runs'
START, END = 45000, 54000
SOURCE = archive('ridge-niche',START)
ARMS = ('A','F','G','F2')
VERSION = 1


def mean(values):
    values = list(values)
    return round(fmean(values),5) if values else None


def install(r,arm):
    if arm not in ARMS:
        raise ValueError('Unknown experiment')
    p, = r.w.pools
    if arm!='A':
        if arm in ('F','F2'):
            from .flora import Garden as Model
        else:
            from .social import School as Model
        fresh = Model.__new__(Model)
        fresh.__dict__.update(vars(p))
        p = fresh
        r.w.pools = [p]
    p.arm = arm
    # Do not consume either of the two inherited random streams on initialization.
    p.extra_rng = random.Random(745123)
    p.counters = Counter()
    return p


def branch(arm):
    blob = SOURCE.read_bytes()
    r = resume(blob)
    p = install(r,arm)
    if (p.step!=START or r.w.step!=START or r.w.cfg.terrain!='ridge' or
            not r.w.cfg.niches or not r.w.archive or r.monitor.active):
        raise ValueError('Unexpected 3D source')
    p.fork = dict(arm=arm,step=START,digest=hashlib.sha256(blob).hexdigest(),
                  pop=len(p.prey),eggs=len(p.eggs),plants=len(p.plants),
                  serial=r.w.serial,births=p.births[0],gen=p.peak[0],
                  tally=dict(p.tally),episodes=r.monitor.episodes)
    if arm!='A':
        p.initialize()
    return r


def pack(r):
    p, = r.w.pools
    state = {} if p.arm=='A' else p.export_state()
    data = dict(schema=VERSION,fork=p.fork,extra=state,counters=p.counters,
                rand=p.extra_rng.getstate(),volume=json.loads(gzip.decompress(freeze(r))))
    return gzip.compress(json.dumps(data,separators=(',',':'),allow_nan=False).encode(),
                         compresslevel=3,mtime=0)


def load(blob,configure=None):
    data = json.loads(gzip.decompress(blob))
    if data.get('schema')!=VERSION or 'fork' not in data:
        raise ValueError('A/F/G checkpoint required')
    r = resume(gzip.compress(json.dumps(data['volume']).encode(),1))
    p = install(r,data['fork']['arm'])
    p.fork = data['fork']
    version,seq,gauss = data['rand']
    p.extra_rng.setstate((version,tuple(seq),gauss))
    p.counters = Counter(data['counters'])
    if configure is not None:
        configure(p)
    if p.arm!='A':
        p.restore_state(data['extra'])
    return r


def stats(r):
    p, = r.w.pools
    m = metrics(r)
    h = r.history[-1]
    fork = p.fork
    m.update(born=p.births[0]-fork['births'],lost=p.tally['natural']-fork['tally']['natural'],
             originals=sum(a.id<=fork['serial'] for a in p.prey),
             episodes=h['episodes']-fork['episodes'],duration=h['duration'],
             cross=h['tries'][1],accepted=h['yes'][1],
             within=sum(h['tries'][::2]),paired=sum(h['yes'][::2]))
    # The 36,400 crossing belongs only to the shared past.
    m.pop('first')
    for k in ('film','plankton','grazed','cap_steps'):
        m[k] = p.tally[k]-fork['tally'].get(k,0)
    for k in (0,1):
        group = [a for a in p.prey if int(a.eco>=.5)==k]
        m['n'+str(k)] = len(group)
        m['depth'+str(k)] = mean(a.z for a in group)
        m['lift'+str(k)] = mean(a.buoyancy for a in group)
        m['jaw'+str(k)] = mean(a.jaw for a in group)
    if p.arm!='A':
        m.update(p.observations())
    return m


def frame(r,meta):
    p, = r.w.pools
    f = snapshot(r,meta)
    f['m'] = stats(r)
    if p.arm!='A':
        p.decorate(f,meta)
    return f


def screen(r):
    v = movie(r)
    p, = r.w.pools
    v['fork'] = p.fork
    return v


def save_path(arm,t):
    return OUT/f'{arm}-{t}.afg.gz'


def video_path(arm):
    return OUT/f'{arm}.view.gz'


def save_view(arm,v):
    data = json.dumps(v,separators=(',',':'),ensure_ascii=False,allow_nan=False)
    store(video_path(arm),gzip.compress(data.encode(),3,mtime=0))

