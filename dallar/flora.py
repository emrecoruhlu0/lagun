"""F. Autotrophs reproduce using their own budget. No founder injection after step 45,000."""
from collections import deque
import math

from agents import Plant
from reef.inheritance import clip
from reef.niches import is_attached
from pelagic.volume import Volume, day
from .engine import mean

# Every plant has its own lineage, life history and heritable allocation.
LOCI = ('growth','guard','reach','shade')
FIELDS = ('pid','mother','root','generation','age','store',*LOCI)


class Garden(Volume):
    def initialize(self):
        self.seeds = deque()
        self.plant_serial = 0
        for b in self.plants:
            self.plant_serial += 1
            b.pid = b.root = self.plant_serial
            b.mother = b.age = b.generation = 0
            b.store = .3+.9*self.extra_rng.random()
            for k in LOCI:
                setattr(b,k,.5)
            self.prepare(b)

    def prepare(self,b):
        b.sunlight = math.exp(-.059*b.z)
        b.attached = is_attached(self.atlas,b.x,b.y)
        b.patch = (int(b.x//5),int(b.y//5),int(b.z//5))
        b.lifespan = round(235-99*b.growth+48*b.guard)
        b.cost = .58+.58*b.guard**2+.49*b.reach**2+.21*b.growth**2

    def export_state(self):
        return dict(serial=self.plant_serial,seeds=list(self.seeds),
                    plants=[[getattr(b,k) for k in FIELDS] for b in self.plants])

    def restore_state(self,state):
        self.plant_serial = state['serial']
        self.seeds = deque(state['seeds'])
        for b,vals in zip(self.plants,state['plants'],strict=True):
            for k,v in zip(FIELDS,vals,strict=True):
                setattr(b,k,v)
            self.prepare(b)

    def scatter(self,b):
        rng = self.extra_rng
        genes = []
        for k in LOCI:
            v = getattr(b,k)
            if rng.random()<.12:
                v = clip(rng.gauss(v,.11))
            genes.append(v)
        # Local dispersal plus rare transport over longer distances.
        span = (.85+6*b.reach**2)*(4.5 if rng.random()<.13 else 1.)
        x = float((b.x+rng.gauss(0,span))%self.width)
        y = float((b.y+rng.gauss(0,span))%self.height)
        self.seeds.append([self.step+2,self.step+(1200 if self.arm=='F2' else 130),x,y,b.pid,b.root,b.generation+1,*genes])
        self.counters['seeds'] += 1
        b.store -= b.cost

    def sprout(self,seed):
        _,_,x,y,parent,root,g,*genes = seed
        b = Plant(x,y)
        self.anchor(b)
        self.plant_serial += 1
        b.pid,b.root,b.generation,b.mother = self.plant_serial,root,g,parent
        b.age,b.store = 0,.21
        for k,v in zip(LOCI,genes,strict=True):
            setattr(b,k,v)
        self.prepare(b)
        self.plants.append(b)
        self.counters['sprouts'] += 1
        self.counters['plant_peak'] = max(self.counters['plant_peak'],g)

    def update_plants(self):
        rng = self.extra_rng
        sun = day(self.step)
        abundance = self.abundance*self.settings.richness
        # Keep the former seasonal ceiling on recruitment. Actual recruits need seeds.
        limit = int(abundance*(15+.03*len(self.plants))+rng.random())
        patches = {}
        for b in self.plants:
            patches[b.patch] = patches.get(b.patch,0)+1
        keep,ripe = [],[]
        for b in self.plants:
            b.age += 1
            if b.age>b.lifespan:
                self.counters['senescent'] += 1
                continue
            light = (.32+.68*sun)*b.sunlight
            fit = 1.-.76*(b.shade-(1.-light))**2
            crowd = 1.+.08*(patches[b.patch]-1)
            gain = (.047+.076*b.growth)*(.47+light)*fit/crowd
            b.store = min(2*b.cost,b.store+gain-.005-.009*b.guard**2)
            if b.store<0:
                self.counters['starved'] += 1
                continue
            keep.append(b)
            if b.age>=7 and b.store>=b.cost:
                ripe.append(b)
        self.plants = keep
        rng.shuffle(ripe)
        for b in ripe:
            self.scatter(b)
        while self.seeds and self.seeds[0][1]<self.step:
            self.seeds.popleft()
            self.counters['expired'] += 1
        while limit and self.seeds and self.seeds[0][0]<=self.step and len(self.plants)<self.plant_limit:
            self.sprout(self.seeds.popleft())
            limit -= 1
        self.decay_scraps()
        for s in self.scraps:
            s.z = self.bound(s,s.z+.19)

    def bite(self,a,plant,base):
        # Defense has both a production cost and a nutritional cost. Jaw fit matters.
        self.counters['attempts'] += 1
        fit = a.jaw if plant.attached else 1.-a.jaw
        if self.extra_rng.random()<.58*plant.guard*(1.-.75*fit):
            self.counters['blocked'] += 1
            return False
        available = (.81+.29*min(1.,plant.store))*(1.08-.16*plant.guard)
        return super().bite(a,plant,base*available)

    def observations(self):
        c = self.counters
        return dict(**{k:mean(getattr(b,k) for b in self.plants) for k in LOCI},
                    reserves=mean(b.store for b in self.plants),
                    roots=len({b.root for b in self.plants}),seedbank=len(self.seeds),
                    plantGen=c['plant_peak'],sprouts=c['sprouts'],guarded=c['blocked'],
                    contacts=c['attempts'],withered=c['starved']+c['senescent'],
                    released=c['seeds'],expired=c['expired'],
                    guardSD=spread([b.guard for b in self.plants]))

    def decorate(self,f,meta):
        # Aligned with b in the common frame. Values are display-only.
        f['flora'] = [[b.pid,b.mother,b.root,b.generation,round(b.store*100),
                       *[round(getattr(b,k)*100) for k in LOCI]] for b in self.plants]


def spread(values):
    if not values:
        return None
    avg = sum(values)/len(values)
    return round(math.sqrt(sum((x-avg)**2 for x in values)/len(values)),5)

