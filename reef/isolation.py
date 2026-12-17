"""Reproductive isolation is inferred from evidence, never used as an input."""
from dataclasses import dataclass
from statistics import fmean
import numpy as np

from .model import ADULT, TRIAL_WINDOW

PERIOD = 100
PERSIST = 1200
MIN_GROUP = 6
MIN_CROSS = 20
MIN_SAME = 8


def ratio(n, d):
    return n / d if d else None


def average(values):
    return fmean(values) if values else None


def assay(adults, mode, block=512):
    """Same non-kin pairs in bounded batches. No n-by-n matrix for large groups."""
    n=len(adults)
    if n<2:
        return None
    kin=np.array([[a.id,a.parent or -1,a.second_parent or -2] for a in adults])
    eco=np.array([a.eco for a in adults])
    width=np.array([a.width for a in adults])
    x=eco if mode=='linked' else np.array([a.signal for a in adults])
    if mode=='nursery':
        pref=np.array([a.eco+a.plasticity*(a.nursery-a.eco) for a in adults])
    totals=np.zeros(2)
    counts=np.zeros(2,dtype=np.int64)
    batch=min(block,max(1,300000//n))
    for lo in range(0,n,batch):
        hi=min(lo+batch,n)
        i,j=np.nonzero(np.arange(lo,hi)[:,None]<np.arange(lo+1,n)[None,:])
        i+=lo
        j+=lo+1
        valid=np.ones(len(i),bool)
        for k in (1,2):
            v=kin[i,k]
            for h in range(3):
                valid&=(v<0)|(v!=kin[j,h])
            valid&=kin[i,0]!=kin[j,k]
        cross=(eco[i]<.5)!=(eco[j]<.5)
        if mode=='nursery':
            p=np.exp(-.25*((pref[i]-eco[j])**2+(pref[j]-eco[i])**2)/(width[i]*width[j]))
        elif mode!='random':
            p=np.exp(-.5*(x[i]-x[j])**2/(width[i]*width[j]))
        for k,mask in enumerate((cross&valid,~cross&valid)):
            counts[k]+=np.count_nonzero(mask)
            if mode!='random':
                totals[k]+=p[mask].sum()
    if not counts.all():
        return None
    if mode=='random':
        return 0.
    different,same=totals/counts
    return float(1-different/same) if same else None


def measure(w):
    all_agents = w.animals
    adults = [a for a in all_agents if a.age >= ADULT]
    groups = [[a for a in adults if (a.eco >= .5) == side] for side in (0, 1)]
    values = [sorted(a.eco for a in g) for g in groups]
    enough = min(map(len, groups)) >= MIN_GROUP
    means = [average(v) for v in values]
    gap = means[1] - means[0] if all(v is not None for v in means) else None
    core = (values[1][len(values[1])//10] - values[0][-1-len(values[0])//10]
            if enough else None)
    fit = assay(adults, w.cfg.mode)
    # The observed rate counts actual opportunities with age, distance, energy
    # and kin filters. No encounter does not imply rejection.
    tries, yes = [0]*3, [0]*3
    unique = set()
    for _, k, ok, a, b in w.attempts:
        if k == 1:
            unique.add((a, b))
        tries[k] += 1
        yes[k] += ok
    obs_cross = ratio(yes[1], tries[1])
    obs_same = ratio(yes[0] + yes[2], tries[0] + tries[2])
    obs = 1 - obs_cross / obs_same if obs_cross is not None and obs_same else None
    depths = [max((a.contact_depth for a in g), default=0) for g in groups]
    origins = [average([a.ancestry for a in g]) for g in groups]
    pools = [average([a.eco for a in p.prey]) for p in w.pools]
    result = dict(step=w.step, contact=w.in_contact, mixes=w.mixes, moved=w.moved,
        pop=[len(p.prey) for p in w.pools], eggs=sum(len(p.eggs) for p in w.pools),
        births=sum(p.births[0] for p in w.pools), hunts=sum(p.hunts for p in w.pools),
        gen=max(p.peak[0] for p in w.pools), cap=sum(p.tally['cap_steps'] for p in w.pools),
        bays=pools, sizes=list(map(len, groups)), means=means, gap=gap, core=core,
        depths=depths, origins=origins, width=average([a.width for a in adults]),
        expected=fit, observed=obs, tries=tries, yes=yes, unique=len(unique), hatched=list(w.hatch),
        diversity=average([4*a.ancestry*(1-a.ancestry) for a in adults]),
        diet=average([a.genes.meat for a in adults]), low_signal=average([a.signal for a in groups[0]]),
        high_signal=average([a.signal for a in groups[1]]))

    if w.cfg.niches:
        from .niches import metrics
        result['niche']=metrics(w.pools[0])
    return result


def checks(m):
    return dict(
        clusters=min(m['sizes']) >= MIN_GROUP and m['gap'] >= .35 and m['core'] >= .08,
        assay=m['expected'] is not None and m['expected'] >= .85,
        contact=m['contact'] and m['tries'][1] >= MIN_CROSS and m['unique'] >= 12
                and min(m['yes'][::2]) >= MIN_SAME,
        isolation=m['observed'] is not None and m['observed'] >= .85,
        offspring=min(m['depths']) >= 2)


@dataclass
class Monitor:
    """Sample every PERIOD steps. Rendering more often cannot advance the clock."""
    since: int | None = None
    first: int | None = None
    previous: int | None = None
    episodes: int = 0
    active: bool = False

    def sample(self, m):
        t = m['step']
        if self.previous is not None and t <= self.previous:
            raise ValueError('non-monotone observation')
        flags = checks(m)
        if not all(flags.values()):
            self.since = None
        elif self.since is None or t - self.previous > PERIOD:
            self.since = t
        self.previous = t
        duration = t - self.since if self.since is not None else 0
        state = 'single'
        if not sum(m['pop']) and not m['eggs']:
            state = 'extinct'
        elif flags['clusters']:
            state = 'candidate' if flags['assay'] else 'diverged'
            if self.since is not None:
                state = 'testing'
        elif min(m['sizes']) >= MIN_GROUP and m['gap'] >= .18:
            state = 'diverged'
        if duration >= PERSIST:
            state = 'split'
            if not self.active:
                self.episodes += 1
            if self.first is None:
                self.first = t
        self.active = state == 'split'
        m.update(state=state, duration=duration, first=self.first, flags=flags, episodes=self.episodes)
        return m
