"""Optional large filter feeder on the balanced food web. No neural network.

A few slow, large swimmers strain phytoplankton and zooplankton from the water
they pass through. They cannot pick single prey, so both are taken together.
They pay their own metabolism, divide when well fed and die of hunger or age.
A separate random stream keeps every other draw unchanged. The rule is removed
by leaving 'filterer' out of the rules.
"""
from collections import Counter
from dataclasses import astuple, dataclass
import math
import random
from scipy.spatial import cKDTree
from reef.inheritance import clip
from pelagic.volume import offset, xyz
from .foodweb import ENERGY

START, CAP, FIRST = 10, 200, 130.
STOMACH, DIVISION, MATURITY, LIFESPAN = 200., 170., 200, 3000
SIGHT, MOUTH, KEPT = 9., 1.6, .6
PHYTO, ZOO = 0, 0


@dataclass
class Filterer:
    id: int
    x: float
    y: float
    z: float
    angle: float
    energy: float
    gape: float     # wider: more food per pass, more drag
    generation: int = 0
    age: int = 0


def arm(p, state, future=0):
    if state is None:
        rng = random.Random(f'{future}/filterer')
        p.filter_rng = rng
        p.filterers = []
        for i in range(1, START + 1):
            x, y = rng.random() * p.width, rng.random() * p.height
            z = rng.uniform(1., max(1., p.floor(x, y) - 1.))
            p.filterers.append(Filterer(i, x, y, z, rng.random() * math.tau, FIRST, rng.uniform(.3, .7)))
        p.filter_serial = START
        p.filter_counts = Counter()
    else:
        p.filterers = [Filterer(*row) for row in state['animals']]
        p.filter_serial = state['serial']
        p.filter_counts = Counter(state['counts'])
        p.filter_rng = random.Random()
        version, seq, gauss = state['rng']
        p.filter_rng.setstate((version, tuple(seq), gauss))
        if (len({a.id for a in p.filterers}) != len(p.filterers) or len(p.filterers) > CAP or any(
                not (0 < a.id <= p.filter_serial and a.energy > 0 and 0 <= a.gape <= 1
                     and 0 <= a.x < p.width and 0 <= a.y < p.height) for a in p.filterers)):
            raise ValueError('Invalid filter feeders')


def export(p):
    return dict(serial=p.filter_serial, animals=[list(astuple(a)) for a in p.filterers],
                counts=dict(p.filter_counts), rng=p.filter_rng.getstate())


def stats(p):
    n = len(p.filterers)
    return dict(pop=n, counts=dict(p.filter_counts),
                gape=round(sum(a.gape for a in p.filterers) / n, 5) if n else None)


class FilterFeeders:
    """Mixed into Balanced. Called once per step after the small animals."""

    def update_filterers(self):
        rng, counts = self.filter_rng, self.filter_counts
        food = ([b for b in self.plants if b.kind == PHYTO and b.alive]
                + [b for b in self.micro if b.kind == ZOO and b.alive])
        plants = sum(b.kind == PHYTO and b.alive for b in self.plants)
        tree = cKDTree([xyz(b) for b in food], boxsize=self.box) if food else None
        order = self.filterers[:]
        rng.shuffle(order)
        born = []
        for a in order:
            a.age += 1
            a.energy -= .16 + .10 * a.gape ** 2
            speed, dz = .32, rng.uniform(-.10, .10)
            turn = rng.uniform(-.25, .25)
            if tree is not None and a.energy < STOMACH - 10.:
                # Steer towards the middle of the food in sight, never to one item.
                near = [food[i] for i in tree.query_ball_point(xyz(a), SIGHT, return_sorted=True) if food[i].alive]
                if near:
                    sx = sy = sz = 0.
                    for b in near:
                        dx, dy, dh = offset(a, b, self.dimensions)
                        weight = 1. / (1. + dx * dx + dy * dy + dh * dh)
                        sx, sy, sz = sx + weight * dx, sy + weight * dy, sz + weight * dh
                    turn = clip((math.atan2(sy, sx) - a.angle + math.pi) % math.tau - math.pi, -.5, .5)
                    dz = clip(sz, -.25, .25)
            a.angle = (a.angle + turn) % math.tau
            a.x = float((a.x + speed * math.cos(a.angle)) % self.width)
            a.y = float((a.y + speed * math.sin(a.angle)) % self.height)
            a.z = self.bound(a, a.z + dz)
            if tree is not None:
                reach = MOUTH * (.7 + .6 * a.gape)
                for i in tree.query_ball_point(xyz(a), reach, return_sorted=True):
                    b = food[i]
                    if not b.alive or a.energy >= STOMACH - 10.:
                        continue
                    # Swimming grazers can escape the current. Drifting cells cannot.
                    odds = .7 if i < plants else clip(.60 - .35 * b.swim - .25 * self.shelter(b), .05, .9)
                    if rng.random() >= odds:
                        continue
                    raw = ENERGY[PHYTO] if i < plants else b.energy
                    gain = min(KEPT * raw, STOMACH - a.energy)
                    a.energy += gain
                    self.recycle(b, raw - gain)
                    if i < plants:
                        b.alive = False
                        counts['phyto'] += 1
                    else:
                        b.energy = 0.
                        counts['zoo'] += 1
                        self.small_events.append(['filter', a.id, b.id])
            if a.energy <= 0 or a.age >= LIFESPAN:
                self.recycle(a, max(0., a.energy))
                a.energy = 0.
                counts['starved' if a.age < LIFESPAN else 'aged'] += 1
            elif a.age >= MATURITY and a.energy >= DIVISION and len(self.filterers) + len(born) < CAP:
                a.energy *= .5
                self.filter_serial += 1
                gape = clip(rng.gauss(a.gape, .08)) if rng.random() < .2 else a.gape
                child = Filterer(self.filter_serial, a.x, a.y, a.z, rng.random() * math.tau, a.energy,
                                 gape, a.generation + 1)
                born.append(child)
                counts['born'] += 1
                self.small_events.append(['filter_bud', a.id, child.id, child.generation])
        self.filterers = [a for a in order if a.energy > 0] + born
        self.plants = [b for b in self.plants if b.alive]
        self.micro = [b for b in self.micro if b.alive]
