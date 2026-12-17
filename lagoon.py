"""Lagoon: a continuous, wall-free ecology based on the saved round-500 genomes."""
import math
import random
from collections import Counter
from dataclasses import dataclass, replace

import numpy as np

import config
from agents import Plant
from ecosystem import Ecosystem


@dataclass(frozen=True)
class Settings:
    richness: float = 1.0
    flocking: bool = True
    carrion: bool = True
    season: int = 400
    prey_diet: float = .14
    predator_diet: float = .91
    social: float = .38
    storage: float = 48.
    size: float = 1.

    def __post_init__(self):
        for key, (low, high) in dict(richness=(.25, 2), season=(100, 1200),
                                    prey_diet=(0,1), predator_diet=(0,1),
                                    social=(0,1), storage=(10,100), size=(.7,1.4)).items():
            v = getattr(self,key)
            if type(v) not in (float, int) or not low <= v <= high:
                raise ValueError(key)
        if type(self.season) is not int or type(self.carrion) is not bool or type(self.flocking) is not bool:
            raise ValueError('settings')


@dataclass(frozen=True)
class Genes:
    size: float
    meat: float
    storage: float
    social: float

    def evolve(self, rate):
        def gene(v, sigma, lo, hi):
            if random.random() >= rate:
                return v
            return min(hi, max(lo, random.gauss(v, sigma)))
        return Genes(gene(self.size,.075,.65,1.55), gene(self.meat,.07,0,1),
                     gene(self.storage,6,8,110), gene(self.social,.09,0,1))


@dataclass
class Egg:
    child: object
    due: int


@dataclass
class Remains:
    x: float
    y: float
    amount: float
    age: int = 0


def prepare(a, genes, family):
    a.genes = genes
    a.family = family
    a.reserve = 0.
    a.gut = 0.
    a.meals = [0,0,0]   # plants, kills, scavenged meals
    a.spawn_after = 0
    a.ready = 0
    a.size = genes.size
    a.natal_speed = a.max_speed


class Lagoon(Ecosystem):
    # High emergency ceiling, including unhatched eggs. Density acts before the cap.
    limit = 180

    def __init__(self, seed=62, settings=None):
        super().__init__(seed)
        self.seed = seed
        self.settings = settings or Settings()
        self.eggs = []
        self.scraps = []
        self.tally = Counter()
        self.peak = [0,0]
        self.ancestors = {}
        for a in self.prey+self.predators:
            s = self.settings
            hunter = a.type == 'predator'
            prepare(a, Genes(s.size, s.predator_diet if hunter else s.prey_diet,
                             s.storage, s.social), a.id)
            self.ancestors[a.id] = None

    def seed_line(self, source):
        """Found one role with clones. Keep the new world's positions and energy."""
        if self.step != 0:
            raise ValueError('Only replace founders before the first step')
        group = self.prey if source.type == 'prey' else self.predators
        for a in group:
            for key in ('rays','sight','fov','max_age','mutation_rate','memory','cruise','steering'):
                setattr(a,key,getattr(source,key))
            a.brain = source.brain.copy()
            a.brain.compile_edges()
            a.max_speed = source.natal_speed
            prepare(a,source.genes,group[0].id)
        # Recompute vision without making an extra social turn.
        from arena import Arena
        Arena.cache_frame_data(self)

    @property
    def abundance(self):
        return .55 + .45 * math.cos(math.tau*self.step/self.settings.season)

    def tune(self, **changes):
        self.settings = replace(self.settings, **changes)
        if not self.settings.carrion:
            self.scraps.clear()

    def update_plants(self):
        # A limited seed bank plus local dispersal. Plants are never obstacles.
        rate = self.abundance * self.settings.richness
        budget = min(250-len(self.plants), int(rate * (4 + .03*len(self.plants)) + random.random()))
        for _ in range(budget):
            if self.plants and random.random() < .56:
                p = random.choice(self.plants)
                x = (p.x + random.gauss(0, 2.1)) % self.width
                y = (p.y + random.gauss(0, 2.1)) % self.height
                self.plants.append(Plant(x, y))
            else:
                self.spawn_random_plant()
        self.decay_scraps()

    def decay_scraps(self):
        for r in self.scraps:
            r.age += 1
            r.amount *= .975
        self.scraps = [r for r in self.scraps if r.amount >= 1 and r.age < 90]

    def social_forces(self, group):
        """Local alignment, attraction and short-range separation on a torus."""
        if len(group) < 2 or not self.settings.flocking:
            return
        xy = np.array([(a.x,a.y) for a in group], float)
        delta = xy[None,:,:] - xy[:,None,:]
        dims = (self.width,self.height)
        delta -= np.rint(delta/dims)*dims
        d2 = np.einsum('ijk,ijk->ij',delta,delta)
        near = (d2<25) & (d2>0)
        angle = np.array([a.angle for a in group])
        unit = np.stack([np.cos(angle),np.sin(angle)],axis=1)
        align = near @ unit
        separate = np.maximum(0, 2.25-d2)
        target = align + np.einsum('ij,ijk->ik',near*.18 - separate*2.5, delta)
        offset = (np.arctan2(target[:,1],target[:,0])-angle+np.pi)%math.tau-np.pi
        turn = np.clip(offset,-.45,.45) * near.any(axis=1)
        for a,t in zip(group,turn):
            a.angle = (a.angle + float(t)*a.genes.social) % math.tau

    def cache_frame_data(self):
        # Base constructor also calls this, before traits have been assigned.
        if hasattr(self,'settings'):
            self.social_forces(self.prey)
            self.social_forces(self.predators)
            # A hungry scavenger can follow the nearest carcass by scent.
            if self.scraps:
                for a in self.prey+self.predators:
                    if a.gut>5 or a.energy>115 or a.genes.meat<.2:
                        continue
                    best = 36
                    bias = 0
                    for r in self.scraps:
                        d,dx,dy = self.get_distance_vector(a.x,a.y,r.x,r.y)
                        if d<best:
                            best = d
                            bias = (math.atan2(dy,dx)-a.angle+math.pi)%math.tau-math.pi
                    a.angle += .24 * a.genes.meat * bias
        self.sense_targets()

    def sense_targets(self):
        super().cache_frame_data()

    @staticmethod
    def digest(a):
        # Metabolism never creates energy. Storage has a conversion loss.
        transfer = min(a.gut, 1.35*a.size, max(0.,config.ENERGY_MAX-a.energy))
        a.energy += transfer
        a.gut -= transfer
        if a.energy>125:
            store = min(a.energy-125, (a.genes.storage-a.reserve)/.9, 1.)
            a.energy -= store
            a.reserve += store*.9
        elif a.energy<65:
            use = min(a.reserve, 65-a.energy, 3.)
            a.reserve -= use
            a.energy += use

    def update_agents(self):
        for a in self.prey+self.predators:
            a.size = a.genes.size*(.62+.38*min(1.,a.age/45)) if a.parent is not None else a.genes.size
            a.max_speed = a.natal_speed / math.sqrt(a.size)
            self.digest(a)
        super().update_agents()
        for a in self.prey+self.predators:
            a.energy -= .06 * a.size**2 + .0006*a.reserve
            if a.energy <= 0:
                a.alive = False

    def leave_food(self, a, taken=0):
        # Only energy remaining at death can be scavenged; kills are debited first.
        available = max(0.,a.energy+a.reserve+a.gut-taken)
        if self.settings.carrion and available>=3:
            self.scraps.append(Remains(a.x,a.y,min(22*a.size,available*.35)))
            self.tally['remains'] += 1

    def update_interactions(self):
        for a in self.prey+self.predators:
            if not a.alive:
                self.leave_food(a)
                self.tally['natural'] += 1
        # Vary priority to avoid favouring the first (oldest) family.
        hunters = self.predators[:]
        random.shuffle(hunters)
        for p in hunters:
            if not p.alive or p.ready>self.step or p.gut>12 or p.genes.meat<.45:
                continue
            victim = None
            best = math.inf
            for a in self.prey:
                if not a.alive:
                    continue
                d,_,_ = self.get_distance_vector(p.x,p.y,a.x,a.y)
                if d < best and d <= (.6*p.size+.45*a.size)**2:
                    best,victim = d,a
            if victim is not None:
                victim.alive = False
                taken = min(52*p.size, victim.energy+victim.reserve+victim.gut)
                p.gut += taken * (.2+.72*p.genes.meat)
                self.leave_food(victim,taken)
                p.ready = self.step+self.digestion
                p.kills += 1
                p.meals[1] += 1
                self.hunts += 1
        self.feed(self.prey+hunters)

    @staticmethod
    def consume(a, kind, amount):
        a.gut += amount
        a.meals[kind] += 1

    def bite(self,a,plant,base):
        self.consume(a,0,base)
        return True

    def feed(self, feeders):
        random.shuffle(feeders)
        for a in feeders:
            if not a.alive or a.gut>19*a.size:
                continue
            if a.genes.meat>.1 and a.energy<145:
                for r in self.scraps:
                    d,_,_ = self.get_distance_vector(a.x,a.y,r.x,r.y)
                    if r.amount>=1 and d<=a.size**2:
                        self.consume(a,2,r.amount*a.genes.meat)
                        r.amount = 0.
                        self.tally['scavenged'] += 1
                        break
            if a.genes.meat>.8 or a.gut>19*a.size:
                continue
            for plant in self.near_plants(a):
                if plant.alive and self.food_distance_sq(a,plant)<=min(1,a.size)**2:
                    if not self.bite(a,plant,config.PLANT_ENERGY_VALUE * (1-.85*a.genes.meat)):
                        continue
                    plant.alive = False
                    self.tally['grazed'] += 1
                    break
        self.scraps = [r for r in self.scraps if r.amount>=1]

    def prepare_child(self,a,c):
        prepare(c,a.genes.evolve(c.mutation_rate),a.family)

    def manage_population(self):
        self.plants = [p for p in self.plants if p.alive]
        self.prey = [a for a in self.prey if a.alive]
        self.predators = [a for a in self.predators if a.alive]
        waiting = []
        for egg in self.eggs:
            if egg.due>self.step:
                waiting.append(egg)
                continue
            a = egg.child
            i = int(a.type=='predator')
            (self.prey,self.predators)[i].append(a)
            self.births[i] += 1
            self.peak[i] = max(self.peak[i],a.generation)
            self.lineage.append((self.step,a.id,a.parent,a.type,a.generation))
            self.ancestors[a.id] = a.parent
        self.eggs = waiting
        for i,group in enumerate((self.prey,self.predators)):
            role = ('prey','predator')[i]
            count = len(group)+sum(e.child.type==role for e in waiting)
            if count>=self.limit:
                self.tally['cap_steps'] += 1
                continue
            eligible = [a for a in group if self.step>=a.spawn_after and a.can_reproduce()]
            random.shuffle(eligible)
            for a in eligible:
                if count>=self.limit:
                    break
                # More crowded areas require a larger energy surplus.
                threshold = (178 if i else 150) + 145*(count/self.limit)**2
                if a.energy<threshold:
                    continue
                self.next_id_counter += 1
                # Mutation must use the adult speed gene, not a juvenile speed bonus.
                speed = a.max_speed
                a.max_speed = a.natal_speed
                c = a.reproduce(self.next_id_counter, investment=105 if i else 75)
                a.max_speed = speed
                self.prepare_child(a,c)
                c.size *= .62
                self.eggs.append(Egg(c,self.step+(22 if i else 14)))
                a.spawn_after = self.step+35
                self.tally['laid'] += 1
                count += 1

    def summary(self):
        return dict(step=self.step, prey=len(self.prey), hunters=len(self.predators),
                    plants=len(self.plants), eggs=len(self.eggs), scraps=len(self.scraps),
                    prey_births=self.births[0], hunter_births=self.births[1], hunts=self.hunts,
                    scavenged=self.tally['scavenged'], grazed=self.tally['grazed'],
                    peak_prey=self.peak[0], peak_hunter=self.peak[1],
                    families=len({a.family for a in self.prey+self.predators}),
                    cap_steps=self.tally['cap_steps'])
