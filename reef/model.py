"""Two local habitats. All reproduction requires two unrelated adults nearby."""
from collections import Counter, deque
from dataclasses import dataclass
import math
import random

from lagoon import Egg
from tide import Tide, TideSettings, WINDOW
from .inheritance import mark_founder, offspring, INVEST

ADULT = 45
INCUBATION = 16
FERTILITY_DELAY = 45
TRIAL_WINDOW = 2000
REMIX = 180
MODES = ('linked', 'random', 'independent', 'nursery')


@dataclass(frozen=True)
class Experiment:
    seed: int = 73
    contact: int = 36000
    mode: str = 'linked'
    contrast: float = .8
    selection: float = .65
    width: float = .135
    radius: float = 10.
    hunts: bool = False
    richness: float = 1.
    common: bool = True
    founder_energy: float = 120.
    mixing: float = 1.
    hunt_interval: int = 32
    terrain: str = 'bays'
    map_seed: int = 17
    currents: float = 1.
    niches: bool = False

    def __post_init__(self):
        if type(self.seed) is not int or not 0 <= self.seed <= 2**31-1:
            raise ValueError('seed')
        if type(self.contact) is not int or not 1 <= self.contact <= 1000000:
            raise ValueError('contact')
        if type(self.hunt_interval) is not int or not 1 <= self.hunt_interval <= 600:
            raise ValueError('hunt_interval')
        if self.terrain not in ('bays', 'atoll', 'delta', 'ridge'):
            raise ValueError('terrain')
        if type(self.map_seed) is not int or not 0 <= self.map_seed <= 2**31-1:
            raise ValueError('map_seed')
        if type(self.niches) is not bool or (self.niches and self.terrain=='bays'):
            raise ValueError('niches')
        if self.mode=='nursery' and not self.niches:
            raise ValueError('nursery requires niches')
        if self.mode not in MODES:
            raise ValueError('mode')
        for name, lo, hi in [('currents', 0., 2.), ('contrast', 0., 1.), ('mixing', 0., 1.), ('selection', 0., 3.), ('width', .045, .5),
                             ('radius', 1., 15.), ('richness', .25, 2.), ('founder_energy', 80., 240.)]:
            v = getattr(self, name)
            if type(v) not in (int, float) or not lo <= v <= hi:
                raise ValueError(name)
        if type(self.hunts) is not bool or type(self.common) is not bool:
            raise ValueError('switch')


def chance(a, b, mode):
    """Symmetric mate acceptance, independent of birthplace or ID."""
    if mode == 'random':
        return 1.
    if mode=='nursery':
        u=a.eco+a.plasticity*(a.nursery-a.eco)
        v=b.eco+b.plasticity*(b.nursery-b.eco)
        return math.exp(-.25*((u-b.eco)**2+(v-a.eco)**2)/(a.width*b.width))
    diff = (a.eco - b.eco) if mode == 'linked' else (a.signal - b.signal)
    return math.exp(-.5 * diff**2 / (a.width * b.width))


def category(a, b):
    # For observations only. No threshold is used for mating.
    return int(a.eco >= .5) + int(b.eco >= .5)  # low, crossed, high


class Pool(Tide):
    limit = 135

    def __init__(self, lab, side):
        self.lab = lab
        self.side = side
        cfg = lab.cfg
        super().__init__(cfg.seed + 65537 * side,
                         TideSettings(allow_hunts=cfg.hunts, richness=cfg.richness))
        self.digestion = cfg.hunt_interval
        self.optimum = .5 + (side - .5) * cfg.contrast
        self.ancestors = {}
        self.prepare_founders()
        for a in self.population:
            side = self.side_at(a.x)
            a.id = a.family = lab.new_id()
            a.energy = float(cfg.founder_energy)
            mark_founder(a, side, cfg.width)
            if cfg.niches:
                from .niches import seed_traits
                seed_traits(a, self)
            self.ancestors[a.id] = ()
            lab.register(a, side, 0)

    def prepare_founders(self):
        pass

    def side_at(self, x):
        return self.side

    def environment(self, a):
        return self.optimum

    def update_agents(self):
        super().update_agents()
        for a in self.population:
            target = self.environment(a)
            a.energy -= self.lab.cfg.selection * (a.eco - target)**2
            if a.energy <= 0:
                a.alive = False

    def lay(self, a, b):
        """Paid only on success. Place the egg at the wrapped midpoint."""
        _, dx, dy = self.get_distance_vector(a.x, a.y, b.x, b.y)
        x = (a.x + dx*.5 + random.gauss(0, .25)) % self.width
        y = (a.y + dy*.5 + random.gauss(0, .25)) % self.height
        c = offspring(a, b, self.lab.new_id(), x, y, self.lab.in_contact, self.settings,
                      size_rule=getattr(self,'size_rule',None))
        if self.lab.cfg.niches:
            from .niches import inherit_traits
            inherit_traits(c,a,b,self)
        for p in (a, b):
            p.energy -= INVEST
            p.spawn_after = self.step + FERTILITY_DELAY
        self.eggs.append(Egg(c, self.step + INCUBATION))
        self.tally['laid'] += 1
        self.lab.register(c, self.side_at(c.x), self.step + INCUBATION)
        self.lab.events.append((self.step, self.side_at(c.x), a.id, b.id, c.id, category(a, b)))
        return c

    def manage_population(self):
        self.plants = [p for p in self.plants if p.alive]
        self.prey = [a for a in self.prey if a.alive]
        for a in self.prey:
            while a.intake and a.intake[0][0] <= self.step - WINDOW:
                a.intake.popleft()
        pending = []
        for egg in self.eggs:
            if egg.due > self.step:
                pending.append(egg)
                continue
            c = egg.child
            self.prey.append(c)
            self.births[0] += 1
            self.peak[0] = max(self.peak[0], c.generation)
            self.ancestors[c.id] = c.parent, c.second_parent
            if c.contact_depth:
                self.lab.hatch[int(c.eco >= .5)] += 1
        self.eggs = pending
        count = len(self.prey) + len(pending)
        if count >= self.limit:
            self.tally['cap_steps'] += 1
            return

        threshold = 118 + 145*(count/self.limit)**2
        ready = [a for a in self.prey if a.age >= ADULT and a.energy >= threshold
                 and self.step >= a.spawn_after]
        random.shuffle(ready)
        r2 = self.lab.cfg.radius ** 2
        while len(ready) > 1 and count < self.limit:
            a = ready.pop()
            # Shuffled first encounter, without replacement in this time step.
            for i, b in enumerate(ready):
                if not a.kin.isdisjoint(b.kin):
                    continue
                if self.get_distance_vector(a.x, a.y, b.x, b.y)[0] > r2:
                    continue
                ready.pop(i)
                accepted = random.random() < chance(a, b, self.lab.cfg.mode)
                if self.lab.in_contact:
                    self.lab.record_attempt(a, b, accepted)
                if accepted:
                    self.lay(a, b)
                    count += 1
                else:
                    a.spawn_after = b.spawn_after = self.step + 7
                    self.tally['rejected'] += 1
                break


class Bays:
    """One experiment per process, like the base engine (global PRNGs)."""
    def __init__(self, cfg=Experiment(), archive=False):
        self.cfg = cfg
        self.step = self.serial = self.mixes = self.moved = 0
        self.contact_at = cfg.contact
        self.in_contact = False
        self.attempts = deque()
        self.totals = Counter()
        self.hatch = [0, 0]
        self.events = deque(maxlen=24)
        self.archive = {} if archive else None
        if cfg.terrain == 'bays':
            self.pools = [Pool(self, side) for side in range(2)]
        else:
            from .ocean import Sea
            self.in_contact = True
            self.contact_at = 0
            self.pools = [Sea(self)]

    @property
    def animals(self):
        return [a for pool in self.pools for a in pool.prey]

    def new_id(self):
        self.serial += 1
        return self.serial

    def register(self, a, side, due):
        if self.archive is None:
            return
        self.archive[a.id] = dict(parents=[a.parent, a.second_parent] if a.parent else [],
            side=side, hatch=due, gen=a.generation, depth=a.contact_depth,
            eco=round(a.eco, 4), signal=round(a.signal, 4), origin=round(a.ancestry, 4),
            width=round(a.width, 4), diet=round(a.genes.meat, 4), size=round(a.genes.size, 3),
            speed=round(a.natal_speed, 3), sight=round(a.sight, 2), rays=a.rays,
            mask=a.sources, wires=len(a.brain.connections), donor=a.links_b,
            mutation=round(a.mutation_rate, 4), loci=[round(v, 3) for v in a.eco_loci])

        if self.cfg.niches:
            from .niches import describe
            self.archive[a.id]['niche']=describe(a)

    def record_attempt(self, a, b, accepted):
        kind = category(a, b)
        self.attempts.append((self.step, kind, int(accepted), min(a.id, b.id), max(a.id, b.id)))
        self.totals['tries', kind] += 1
        self.totals['yes', kind] += int(accepted)

    def open_now(self):
        if not self.in_contact:
            self.contact_at = self.step + 1

    def mix(self):
        left, right = self.pools
        west = {a.id for a in left.prey}
        # With partial contact, sample each shore independently. In expectation
        # half of the selected animals actually change bays. Eggs never move.
        if self.cfg.mixing == 1:
            group = self.animals
            stay = [[], []]
        else:
            stay = [[], []]
            group = []
            for i, pool in enumerate(self.pools):
                for a in pool.prey:
                    (group if random.random() < self.cfg.mixing else stay[i]).append(a)
        random.shuffle(group)
        west_room = left.limit - len(left.eggs) - len(stay[0])
        east_room = right.limit - len(right.eggs) - len(stay[1])
        split = min(west_room, max(len(group)//2, len(group)-east_room))
        left.prey, right.prey = stay[0] + group[:split], stay[1] + group[split:]
        self.moved += sum(a.id not in west for a in left.prey) + sum(a.id in west for a in right.prey)
        self.mixes += 1
        if self.cfg.common:
            left.optimum = right.optimum = .5

    def update(self):
        self.step += 1
        if len(self.pools) == 2 and self.step >= self.contact_at:
            self.in_contact = True
            if (self.step - self.contact_at) % REMIX == 0:
                self.mix()
        for pool in self.pools:
            pool.update()
        while self.attempts and self.attempts[0][0] <= self.step - TRIAL_WINDOW:
            self.attempts.popleft()
