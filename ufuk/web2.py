"""Opt-in food web for the two recorded seas, with a separate mobile food population."""
from collections import Counter
from dataclasses import dataclass, astuple
import math
import random

from scipy.spatial import cKDTree
from pelagic.volume import xyz, offset, squared
from reef.inheritance import clip
from .foodweb import FoodWeb, FOODS, DIETS, ENERGY, meat

SEED = 155027
KINDS = ('zooplankton','minnow','scavenger','decomposer')
INITIAL = (160,48,32,56)
CAP = (360,120,72,112)
START = 150000
# Relative protein, lipid and mineral supply per assimilated food unit.
# These balances cap nutrient sufficiency and never add calories.
COMPOSITION = ((.42,.86,.31),(.34,.30,.93),(.29,.48,.63),(.89,.51,.62),
               (.85,.95,.44),(1.,.68,.76),(.83,.79,.42),(.96,.65,.74),(.78,.67,.87),(.68,.53,.92))
NEEDS = (.0055,.005,.0045)


def assimilate(a,k,gain):
    a.nutrition=[min(1.,float(stock+.014*gain*supply))
                 for stock,supply in zip(a.nutrition,COMPOSITION[k],strict=True)]


def maintenance(a):
    a.nutrition=[max(0.,float(v-need*(.75+.25*a.size))) for v,need in zip(a.nutrition,NEEDS,strict=True)]
    a.energy-=.09*sum(max(0.,1.-4*v) for v in a.nutrition)


@dataclass
class Small:
    id: int
    kind: int
    x: float
    y: float
    z: float
    angle: float
    energy: float
    swim: float
    sense: float
    generation: int = 0
    age: int = 0

    @property
    def alive(self):
        return self.energy>0


def install(p,state=None):
    if not isinstance(p,FoodWeb) or 'survey' not in p.fork or p.fork['arm']!='V':
        raise ValueError('Expected a food web survey')
    if state is None and (p.step!=START or 'web2' in p.fork):
        raise ValueError('Start from a first-generation web at 150000')
    p.__class__=Web2
    p.small_rng=random.Random(SEED)
    if state is None:
        p.fork['web2']=dict(seed=SEED,at=START,extra=len(KINDS),initial=list(INITIAL),caps=list(CAP))
        p.small_serial=0
        p.micro=[]
        p.small_events=[]
        p.small_counts=Counter()
        rng=p.small_rng
        for k,n in enumerate(INITIAL):
            for _ in range(n):
                x,y=rng.random()*p.width,rng.random()*p.height
                p.small_serial+=1
                z=min(p.floor(x,y)-.45,rng.uniform(.6,7 if k==0 else 15))
                if k>=2:
                    z=p.floor(x,y)-.7
                p.micro.append(Small(-p.small_serial,k,x,y,z,rng.random()*math.tau,
                                     18.,rng.random(),rng.random()))
        for a in p.prey+[e.child for e in p.eggs]:
            a.receipts.extend([0.]*len(KINDS))
            # No reroll of anatomy at the fork. Existing traits set initial allocation.
            a.gland=float(meat(a))
            a.nutrition=[.65]*3
    else:
        if p.fork['web2']['seed']!=SEED or p.fork['web2']['extra']!=len(KINDS):
            raise ValueError('Unknown mobile food configuration')
        for a in p.prey+[e.child for e in p.eggs]:
            if len(a.nutrition)!=3 or not all(0<=v<=1 for v in a.nutrition):
                raise ValueError('Invalid nutrient store')
            if not 0<=a.gland<=1:
                raise ValueError('Invalid digestive allocation')
        p.small_serial=state['serial']
        p.micro=[Small(*row) for row in state['animals']]
        p.small_events=state['events']
        p.small_counts=Counter(state['counts'])
        ver,seq,gauss=state['rng']
        p.small_rng.setstate((ver,tuple(seq),gauss))
        if len({b.id for b in p.micro})!=len(p.micro) or any(
                not (-p.small_serial<=b.id<0 and 0<=b.kind<len(KINDS) and b.alive
                     and 0<=b.x<p.width and 0<=b.y<p.height and 0<=b.swim<=1 and 0<=b.sense<=1
                     and .45<=b.z<=p.floor(b.x,b.y)-.45) for b in p.micro):
            raise ValueError('Invalid mobile food population')
    return p


class Web2(FoodWeb):
    # Adjust adult size limits and mutation width only for offspring in this fork.
    size_rule=(.48,2.15,.145)
    foods=FOODS+KINDS
    diets=DIETS+('microhunter',)

    def export_layers(self):
        return dict(serial=self.small_serial,animals=[astuple(b) for b in self.micro],
                    events=self.small_events,counts=self.small_counts,rng=self.small_rng.getstate())

    def lay(self,a,b):
        c=super().lay(a,b)
        c.receipts.extend([0.]*len(KINDS))
        c.gland=self.small_rng.choice((a.gland,b.gland))
        if self.small_rng.random()<c.mutation_rate:
            c.gland=clip(self.small_rng.gauss(c.gland,.13))
        c.nutrition=[.12*(x+y) for x,y in zip(a.nutrition,b.nutrition,strict=True)]
        for parent in (a,b):
            parent.nutrition=[.88*x for x in parent.nutrition]
        self.small_events.append(['anatomy',c.id,round(c.gland,5),round(c.genes.size,5)])
        return c

    def appetite(self,a,k):
        return .085*sum(max(0.,1.-2*v)*s for v,s in zip(a.nutrition,COMPOSITION[k],strict=True))

    def receive(self,a,k,raw,source,action,victim=0,level=1.):
        super().receive(a,k,raw,source,action,victim,level)
        assimilate(a,k,self.links[-1][3])

    def yield_fraction(self,a,k):
        # Fixed gut budget: a larger animal-digestion gland leaves less
        # fermenting tissue. Small soft prey are easier to break down.
        base=super().yield_fraction(a,k)
        if k<3:
            return clip(base*(1.02-.36*a.gland),.06,.98)
        return clip(.68*base+.31*a.gland+(.15 if k>=6 else .045),.08,.98)

    def digest(self,a):
        super().digest(a)
        maintenance(a)
        a.energy-=.009*(a.gland**2+(1.-a.gland)**2)

    def can_split(self,b):
        return b.age>=15 and b.energy>=30

    def split_small(self,b):
        rng=self.small_rng
        def inherit(x):
            return clip(rng.gauss(x,.11)) if rng.random()<.14 else x
        b.energy*=.5
        self.small_serial+=1
        child=Small(-self.small_serial,b.kind,b.x,b.y,b.z,rng.random()*math.tau,
                    b.energy,inherit(b.swim),inherit(b.sense),b.generation+1)
        self.small_counts['born_'+KINDS[b.kind]]+=1
        self.small_events.append(['bud',b.id,child.id,child.kind,child.generation,
                                  round(child.swim,5),round(child.sense,5)])
        return child

    def move_small(self,b,target):
        rng=self.small_rng
        speed=.13+.32*b.swim
        dz=rng.uniform(-.13,.13)
        if target is not None:
            dx,dy,dz=offset(b,target,self.dimensions)
            b.angle=math.atan2(dy,dx)
            dz=clip(dz,-speed,speed)
        else:
            b.angle+=rng.uniform(-.6,.6)
        b.x=float((b.x+speed*math.cos(b.angle))%self.width)
        b.y=float((b.y+speed*math.sin(b.angle))%self.height)
        if b.kind>=2 and target is None:
            dz=clip(self.floor(b.x,b.y)-.75-b.z,-speed,speed)
        b.z=self.bound(b,b.z+dz)
        b.energy-=self.small_cost(b)

    def small_cost(self,b):
        return .032+.028*b.swim**2+.019*b.sense**2

    def feed_small(self,b,target):
        if isinstance(target,Small):
            raw=target.energy
            target.energy=0.
            self.small_counts['minnow_zoo']+=1
            self.small_events.append(['eat',b.id,target.id])
        else:
            raw=ENERGY[target.kind]
            target.alive=False
            self.small_counts['grazed_'+self.foods[target.kind]]+=1
        gain=min(raw*.67,48.-b.energy)
        b.energy+=gain
        self.recycle(b,raw-gain)

    def break_down(self,b,target):
        from .foodweb import tile
        if target is not None and target.amount>0 and squared(b,target,self.dimensions)<1.2**2:
            raw=float(min(target.amount,18.))
            target.amount-=raw
            b.energy+=.64*raw
            self.recycle(b,.36*raw)
            self.small_counts['scavenged']+=1
            self.small_events.append(['scrap',b.id,round(raw,4)])
        elif self.floor(b.x,b.y)-b.z<1.6:
            i=tile(b)
            throughput=.0042 if b.kind==3 else .003
            amount=min(self.detritus[i],throughput*(.65+.7*b.sense))
            self.detritus[i]-=amount
            self.minerals[i]+=.32*amount
            b.energy+=float(48*.68*amount)
            self.small_counts['released']+=float(.32*amount)

    def small_food_visible(self,b,item):
        return b.kind==1 or (not isinstance(item,Small) and item.kind==0)

    def lose_small(self,b):
        self.recycle(b,max(0.,b.energy))
        b.energy=0.
        self.small_events.append(['lost',b.id,b.kind])
        self.small_counts['lost_'+KINDS[b.kind]]+=1

    def has_space(self,b,counts):
        return counts[b.kind]<CAP[b.kind]

    def update_small(self):
        self.small_events=[]
        rng=self.small_rng
        order=self.micro[:]
        rng.shuffle(order)
        plants=len(self.plants)
        phyto=[p.kind==0 for p in self.plants]
        food=self.plants+[b for b in order if b.kind==0]
        remains=self.scraps
        choices=[()]*len(order)
        if food and order:
            tree=cKDTree([xyz(b) for b in food],boxsize=self.box)
            choices=tree.query_ball_point([xyz(b) for b in order],
                                          [2.+4*b.sense for b in order],return_sorted=True)
        for b,indices in zip(order,choices):
            if not b.alive:
                continue
            b.age+=1
            target=None
            # The nearest option, the first one in a tie.
            if b.kind==2:
                best=(4+8*b.sense)**2
                for s in remains:
                    if s.amount>0:
                        d=squared(b,s,self.dimensions)
                        if d<best:
                            best,target=d,s
            elif b.kind<2 and b.energy<29:
                best=math.inf
                for j in indices:
                    # Plants precede animals. Grazers see only phytoplankton,
                    # minnows see every plant. Rules decide only between animals.
                    if j>=plants:
                        if b.kind==0:
                            break
                    elif b.kind==0 and not phyto[j]:
                        continue
                    item=food[j]
                    if item.alive and (j<plants or self.small_food_visible(b,item)):
                        d=squared(b,item,self.dimensions)
                        if d<best:
                            best,target=d,item
            self.move_small(b,target)
            if not b.alive or b.age>=650+int(430*b.sense):
                self.lose_small(b)
            elif b.kind>=2:
                if b.energy<30:
                    self.break_down(b,target)
            elif target is not None and squared(b,target,self.dimensions)<.85**2:
                self.feed_small(b,target)
        self.micro=[b for b in order if b.alive]
        counts=Counter(b.kind for b in self.micro)
        for b in self.micro[:]:
            if self.can_split(b) and self.has_space(b,counts):
                self.micro.append(self.split_small(b))
                counts[b.kind]+=1
        self.plants=[b for b in self.plants if b.alive]
        self.scraps=[s for s in remains if s.amount>0]

    def update_plants(self):
        super().update_plants()
        self.update_small()

    def hunt_value(self,a,b,drive):
        # Logistic decision noise keeps small differences near .53 continuous.
        # The target must still be visible, unrelated and reachable to be caught.
        ratio=a.size/max(.1,b.size)
        advantage=ratio/(.7+ratio)
        u=self.small_rng.random()
        noise=.095*math.log(max(1.e-12,u)/(1.-u))
        return .72*drive+.34*advantage+.08*a.team-.13*b.alert+noise

    def small_score(self,a,b,drive,distance):
        value=.35+.29*drive+.12*a.fang+.09*min(1.,b.energy/20)-.06*b.swim
        return (value if distance<a.sight else -1.),'snap'

    def catch_small(self,a,b):
        if not b.alive or self.food_distance_sq(a,b)>(.45+.79*a.size)**2:
            return False
        self.small_counts['attempts']+=1
        if self.small_rng.random()>=clip(.53+.28*a.fang+.15*a.chase-.32*b.swim,.1,.95):
            return True
        self.receive(a,6+b.kind,b.energy,b,'snap',b.id,level=2.)
        b.energy=0.
        a.rest_until=self.step+4
        return True

    def update_interactions(self):
        super().update_interactions()
        self.micro=[b for b in self.micro if b.alive]

    def web_stats(self):
        result=super().web_stats()
        counts=Counter(b.kind for b in self.micro)
        sizes=[a.genes.size for a in self.prey]
        result['body']=[round(x,4) for x in (min(sizes),sum(sizes)/len(sizes),max(sizes))] if sizes else []
        result['nutrition']=[round(sum(a.nutrition[k] for a in self.prey)/len(self.prey),4)
                             for k in range(3)] if self.prey else []
        result['gland']=round(sum(a.gland for a in self.prey)/len(self.prey),5) if self.prey else None
        result['small']=dict(pop=[counts[k] for k in range(len(KINDS))],
                             generation=[max((b.generation for b in self.micro if b.kind==k),default=None)
                                         for k in range(len(KINDS))],
                             counts=dict(self.small_counts),events=self.small_events)
        return result
