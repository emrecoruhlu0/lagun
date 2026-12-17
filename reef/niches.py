"""Resource trade-offs, habitat sampling and developmental preference in the digital sea."""
from dataclasses import replace
import math
import random
from statistics import fmean

from .inheritance import clip
from .model import ADULT

# Continuous values. No ecotype, ancestry or group label enters an action.
TRAITS = dict(jaw=.50, fidelity=.40, plasticity=.25, selectivity=.40)
# Chance that an item is attached algae (the remainder is suspended food).
ATTACHED = (.08, .16, .54, .89, .80, .43)


def is_attached(atlas, x, y):
    # Fractional position gives every item a stable identity across save/load.
    i = int(y)*atlas.zone.shape[1]+int(x)
    return (x*31.0+y*17.0) % 1.0 < ATTACHED[atlas.cells[i][0]]


def seed_traits(a, sea, source=None):
    for k, v in TRAITS.items():
        setattr(a, k, getattr(source,k,v))
    a.nursery = sea.atlas.targets[sea.habitat(a)]
    a.film = a.plankton = 0
    a.film_gain = a.plankton_gain = 0.


def inherit_traits(c, a, b, sea):
    seed_traits(c, sea)
    for k in TRAITS:
        v = getattr(random.choice((a,b)), k)
        if random.random() < c.mutation_rate:
            v = clip(random.gauss(v,.12))
        setattr(c,k,v)


def describe(a):
    return {k:round(getattr(a,k),5) for k in (*TRAITS,'nursery')}


def specialization(a):
    # A feed-handling structure and physiological fit can change separately.
    return .68*a.jaw+.32*a.eco


def efficiency(a, attached):
    s = (2*specialization(a)-1)*(1 if attached else -1)
    return 1 + .92*s + .22*s*s


def graze(sea, a, item, base):
    attached = is_attached(sea.atlas,item.x,item.y)
    gain = efficiency(a,attached)
    # Forgo low-return food when satiated. A hungry individual can switch diet.
    if a.energy>90 and a.gut>4 and gain < .25+.75*a.selectivity:
        return False
    supplied = base*gain
    sea.consume(a,0,supplied)
    if attached:
        a.film += 1
        a.film_gain += supplied
    else:
        a.plankton += 1
        a.plankton_gain += supplied
    sea.tally['film' if attached else 'plankton'] += 1
    return True


def steer(sea):
    # Three local samples in front, not a search over the entire map.
    w,h = sea.dimensions
    cells, targets = sea.atlas.cells, sea.atlas.targets
    for a in sea.prey:
        preference = .5*(a.eco+specialization(a))
        target = preference + a.plasticity*(a.nursery-preference)
        reach = min(4.,a.sight)
        angle = a.angle
        costs = []
        for offset in (-.95,0.,.95):
            x = int((a.x+reach*math.cos(angle+offset))%w)
            y = int((a.y+reach*math.sin(angle+offset))%h)
            costs.append(abs(target-targets[cells[y*w+x][0]]))
        left,center,right = costs
        benefit = max(0., center-min(left,right))
        turn = min(.77,3.5*benefit)*a.fidelity
        if left!=right and turn:
            a.angle=(angle+math.copysign(turn,left-right))%math.tau
            a.energy-=.025*turn


def metrics(sea):
    adults=[a for a in sea.prey if a.age>=ADULT]
    observed=[a for a in adults if a.film+a.plankton>=10]
    ratios=[a.film/(a.film+a.plankton) for a in observed]
    means={k:fmean(getattr(a,k) for a in adults) if adults else None for k in TRAITS}
    bins=[0]*3
    for f in ratios:
        bins[0 if f<=.25 else 2 if f>=.75 else 1]+=1
    return dict(**means, adult=len(adults), observed=len(observed), diet=bins,
                film=sea.tally['film'], plankton=sea.tally['plankton'],
                dietMean=fmean(ratios) if ratios else None,
                jawSpread=(math.sqrt(fmean((a.jaw-means['jaw'])**2 for a in adults)) if adults else None),
                habitatError=(fmean(abs(a.eco-sea.atlas.targets[sea.habitat(a)]) for a in adults)
                              if adults else None))


def branch(run, arm):
    if arm not in ('niche','random','nursery'):
        raise ValueError('Unknown arm')
    w = run.w
    if w.cfg.niches or w.cfg.terrain=='bays':
        raise ValueError('Need a single original sea')
    w.cfg = replace(w.cfg,niches=True,mode='linked' if arm=='niche' else arm)
    sea, = w.pools
    # Existing residents get the local cue when the treatment starts.
    for a in sea.prey+[e.child for e in sea.eggs]:
        seed_traits(a,sea)
        if w.archive is not None:
            w.archive[a.id]['niche']=describe(a)
    run.history[-1]['niche']=metrics(sea)
