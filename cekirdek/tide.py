"""One breeding population. Feeding labels describe intake, never eligibility."""
from collections import defaultdict, deque
from dataclasses import dataclass, replace
import math
import random
import numpy as np
from lagoon import Lagoon, Settings, prepare


@dataclass(frozen=True)
class TideSettings(Settings):
    prey_diet: float = .30
    diet_mutation: bool = True
    allow_hunts: bool = True

    def __post_init__(self):
        super().__post_init__()
        if type(self.allow_hunts) is not bool:
            raise ValueError('allow_hunts')
        if type(self.diet_mutation) is not bool:
            raise ValueError('diet_mutation')


WINDOW = 200
MIN_MEAT = .42


def strength(a):
    return a.size*(.5+a.genes.meat)


def can_pursue(a,step):
    return (a.alive and a.age>=45 and a.genes.meat>=MIN_MEAT
            and a.gut<=12 and a.energy<170 and a.ready<=step)


def record_intake(a, step):
    # Expire old samples without carrying past diets into a new generation.
    while a.intake and a.intake[0][0]<=step-WINDOW:
        a.intake.popleft()
    sums=[0.,0.,0.]
    for _,kind,amount in a.intake:
        sums[kind]+=amount
    total=sum(sums)
    if total==0:
        return 3, sums
    share=(sums[1]+sums[2])/total
    return (0 if share<.25 else 2 if share>=.75 else 1),sums


class Tide(Lagoon):
    """All organisms use the same base physiology and the same nursery.

    The inherited 'prey' container is used for the entire population. The
    historical predator container stays empty, including after hatching.
    """
    def __init__(self,seed=62,settings=None):
        super().__init__(seed,settings or TideSettings())
        from agents import Prey
        for old in self.predators:
            self.prey.append(Prey(old.id,old.x,old.y,old.angle,self.prey[0].brain.copy()))
        self.predators=[]
        # Equal genotype, different positions and founder IDs for ancestry.
        self.seed_line(self.prey[0])
        for a in self.prey:
            a.family=a.id
        self.first_hunt=None
        self.first_eligible=None
        self.lifetime_hunters=set()
        self.encounters=[]

    @property
    def population(self):
        return self.prey

    def seed_line(self,source):
        super().seed_line(replace_role(source))
        for a in self.population:
            a.parent=None
            a.generation=0
            a.energy=120.
            a.intake=deque()

    def prepare_child(self,a,c):
        g=a.genes.evolve(c.mutation_rate)
        if not self.settings.diet_mutation:
            g=replace(g,meat=a.genes.meat)
        prepare(c,g,a.family)
        c.intake=deque()

    def consume(self,a,kind,amount):
        super().consume(a,kind,amount)
        a.intake.append((self.step,kind,amount))

    def sense_targets(self):
        group=self.population
        n=len(group)
        if not n:
            return
        if not hasattr(self,'settings'):
            return super().sense_targets()
        self.food=defaultdict(list)
        for p in self.plants:
            self.food[int(p.x//self.cell),int(p.y//self.cell)].append(p)
        positions=np.array([(a.x,a.y) for a in group+self.plants],float)
        delta=positions[None,:,:]-positions[:n,None,:]
        dims=(self.width,self.height)
        delta-=np.rint(delta/dims)*dims
        d2=np.einsum('ijk,ijk->ij',delta,delta)
        power=np.array([strength(a) for a in group])
        can=np.array([self.settings.allow_hunts and can_pursue(a,self.step) for a in group])
        target=can[:,None] & (power[:,None]>power[None,:]*1.04)
        # Do not target a direct offspring. The same check applies at capture.
        parents=np.array([a.parent or -1 for a in group])
        ids=np.array([a.id for a in group])
        target &= ids[:,None]!=parents[None,:]
        if hasattr(group[0], 'second_parent'):
            other=np.array([a.second_parent or -1 for a in group])
            target &= ids[:,None]!=other[None,:]
        d2[:,:n][~(target|target.T)]=np.inf
        plant=d2[:,n:]
        plant[plant<=1]=np.inf
        plant[[a.genes.meat>.8 for a in group],:]=np.inf
        for i,a in enumerate(group):
            rays=np.zeros(a.rays)
            seen=np.flatnonzero(d2[i]<a.sight**2)
            if seen.size:
                v=delta[i,seen]
                angle=(np.arctan2(v[:,1],v[:,0])-a.angle+np.pi)%math.tau-np.pi
                bins=np.floor((angle/math.radians(a.fov)+.5)*a.rays).astype(int)
                for k in np.argsort(d2[i,seen])[::-1]:
                    if 0<=bins[k]<a.rays:
                        j=seen[k]
                        sign=-1 if j<n and target[j,i] else 1
                        rays[bins[k]]=sign*(1-math.sqrt(d2[i,j])/a.sight)
            a.vision=rays

    def update_interactions(self):
        group=self.population
        for a in group:
            if not a.alive:
                self.leave_food(a)
                self.tally['natural']+=1
        candidates=[a for a in group if self.settings.allow_hunts and can_pursue(a,self.step)]
        random.shuffle(candidates)
        for a in candidates:
            if not a.alive: continue
            if self.first_eligible is None:
                self.first_eligible=self.step
            victim=None
            nearest=math.inf
            power=strength(a)
            for b in group:
                if (not b.alive or b.parent==a.id or getattr(b,'second_parent',None)==a.id
                        or power<=strength(b)*1.04):
                    continue
                d,_,_=self.get_distance_vector(a.x,a.y,b.x,b.y)
                if d<nearest and d<=(.6*a.size+.45*b.size)**2:
                    victim,nearest=b,d
            if victim is None: continue
            victim.alive=False
            taken=min(52*a.size,victim.energy+victim.reserve+victim.gut)
            self.consume(a,1,taken*(.2+.72*a.genes.meat))
            self.leave_food(victim,taken)
            a.ready=self.step+self.digestion
            a.kills+=1
            self.hunts+=1
            self.lifetime_hunters.add(a.id)
            event=(self.step,a.id,victim.id,a.generation,round(a.genes.meat,5),a.family)
            self.encounters.append(event)
            if self.first_hunt is None:
                self.first_hunt=event
        self.feed(group[:])

    def manage_population(self):
        super().manage_population()
        for a in self.population:
            while a.intake and a.intake[0][0]<=self.step-WINDOW:
                a.intake.popleft()

    def summary(self):
        categories=[0]*4
        for a in self.population:
            categories[record_intake(a,self.step)[0]]+=1
        return dict(step=self.step,pop=len(self.population),green=categories[0],mixed=categories[1],
                    meat=categories[2],waiting=categories[3],plants=len(self.plants),eggs=len(self.eggs),
                    scraps=len(self.scraps),births=self.births[0],peak=self.peak[0],
                    families=len({a.family for a in self.population}),scavenged=self.tally['scavenged'],
                    grazed=self.tally['grazed'],hunts=self.hunts,individuals=len(self.lifetime_hunters),
                    first=self.first_hunt,eligible=self.first_eligible,cap_steps=self.tally['cap_steps'],
                    max_trait=round(max((a.genes.meat for a in self.population),default=0),4))


def replace_role(source):
    from copy import copy
    clone=copy(source)
    clone.type='prey'
    return clone

