"""Optional top predator on the balanced food web. Simple rules, no neural network.

A few large swimmers hunt small swimmers only. They pay their own metabolism,
divide when well fed and die of hunger or age. Everything uses a separate
random stream, so the rest of the world draws the same numbers until the first
interaction. The rule is removed simply by leaving 'apex' out of the rules.
"""
from collections import Counter
from dataclasses import astuple, dataclass
import math
import random
from scipy.spatial import cKDTree
from reef.inheritance import clip
from pelagic.volume import offset, squared, xyz

START, CAP, ENERGY = 12, 60, 60.
SATED, DIVISION, MATURITY, LIFESPAN = 75., 100., 150, 2500
MINNOW = 1


@dataclass
class Apex:
    id: int
    x: float
    y: float
    z: float
    angle: float
    energy: float
    swim: float
    sense: float
    generation: int = 0
    age: int = 0


def arm(p, state, future=0):
    if state is None:
        rng = random.Random(f'{future}/apex')
        p.apex_rng = rng
        p.apex = []
        for i in range(1, START + 1):
            x, y = rng.random() * p.width, rng.random() * p.height
            z = rng.uniform(1., max(1., p.floor(x, y) - 1.))
            p.apex.append(Apex(i, x, y, z, rng.random() * math.tau, ENERGY, rng.uniform(.3, .7), rng.uniform(.3, .7)))
        p.apex_serial = START
        p.apex_counts = Counter()
    else:
        p.apex = [Apex(*row) for row in state['animals']]
        p.apex_serial = state['serial']
        p.apex_counts = Counter(state['counts'])
        p.apex_rng = random.Random()
        version, seq, gauss = state['rng']
        p.apex_rng.setstate((version, tuple(seq), gauss))
        if (len({a.id for a in p.apex}) != len(p.apex) or len(p.apex) > CAP or any(
                not (0 < a.id <= p.apex_serial and a.energy > 0 and 0 <= a.swim <= 1 and 0 <= a.sense <= 1
                     and 0 <= a.x < p.width and 0 <= a.y < p.height) for a in p.apex)):
            raise ValueError('Invalid top predators')


def export(p):
    return dict(serial=p.apex_serial, animals=[list(astuple(a)) for a in p.apex],
                counts=dict(p.apex_counts), rng=p.apex_rng.getstate())


class TopPredator:
    """Mixed into Balanced. Called once per step after the small animals."""

    def apex_reach(self, a, b):
        # Camouflage and cover shorten the distance at which a minnow is seen.
        hide = b.guard[0] * (.42 + .35 * self.shelter(b))
        return (6. + 8. * a.sense) * (1. - hide)

    def update_apex(self):
        rng, counts = self.apex_rng, self.apex_counts
        minnows = [b for b in self.micro if b.kind == MINNOW and b.alive]
        tree = cKDTree([xyz(b) for b in minnows], boxsize=self.box) if minnows else None
        order = self.apex[:]
        rng.shuffle(order)
        born = []
        for a in order:
            a.age += 1
            a.energy -= .07 + .04 * a.swim ** 2 + .03 * a.sense ** 2
            target = None
            if a.energy < SATED and tree is not None:
                best = None
                for i in tree.query_ball_point(xyz(a), 6. + 8. * a.sense):
                    b = minnows[i]
                    d = squared(a, b, self.dimensions)
                    if b.alive and d < self.apex_reach(a, b) ** 2 and (best is None or d < best[0]):
                        best = d, b
                target = best and best[1]
            speed = .35 + .55 * a.swim
            if target is not None:
                dx, dy, dz = offset(a, target, self.dimensions)
                a.angle = math.atan2(dy, dx)
                dz = clip(dz, -speed, speed)
            else:
                a.angle += rng.uniform(-.5, .5)
                dz = rng.uniform(-.15, .15)
            a.x = float((a.x + speed * math.cos(a.angle)) % self.width)
            a.y = float((a.y + speed * math.sin(a.angle)) % self.height)
            a.z = self.bound(a, a.z + dz)
            if target is not None and squared(a, target, self.dimensions) < .9 ** 2:
                counts['attempts'] += 1
                odds = clip(.35 + .3 * a.swim - .3 * target.swim - .25 * self.shelter(target), .05, .9)
                if rng.random() < odds:
                    gain = min(.85 * target.energy, 140. - a.energy)
                    self.recycle(target, target.energy - gain)
                    a.energy += gain
                    target.energy = 0.
                    counts['kills'] += 1
                    self.small_events.append(['apex_eat', a.id, target.id])
            if a.energy <= 0 or a.age >= LIFESPAN:
                self.recycle(a, max(0., a.energy))
                a.energy = 0.
                counts['starved' if a.age < LIFESPAN else 'aged'] += 1
            elif a.age >= MATURITY and a.energy >= DIVISION and len(self.apex) + len(born) < CAP:
                a.energy *= .5
                self.apex_serial += 1
                def inherit(x):
                    return clip(rng.gauss(x, .08)) if rng.random() < .2 else x
                child = Apex(self.apex_serial, a.x, a.y, a.z, rng.random() * math.tau, a.energy,
                             inherit(a.swim), inherit(a.sense), a.generation + 1)
                born.append(child)
                counts['born'] += 1
                self.small_events.append(['apex_bud', a.id, child.id, child.generation])
        self.apex = [a for a in order if a.energy > 0] + born
        self.micro = [b for b in self.micro if b.alive]
