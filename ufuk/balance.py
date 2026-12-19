"""Cumulative balance treatments from the archived shelter checkpoint."""
from reef.inheritance import clip
from pelagic.volume import squared
from .ecology import install as expand
from .defense import Contest
from .web2 import Small

STAGES=('nurseries','switching')
# Space scales for density-dependent settlement, not population ceilings.
SPACE=(255.,82.,52.,82.)


def install(p,stage=None,*,state=None):
    if state is None:
        if type(stage) is not int or not 1<=stage<=len(STAGES):
            raise ValueError('Unknown balance stage')
        expand(p,'race')
        p.fork['balance']=dict(version=1,rules=list(STAGES[:stage]))
    else:
        data=p.fork['balance']
        stage=len(data['rules'])
        if (not 1<=stage<=len(STAGES) or data!=dict(version=1,rules=list(STAGES[:stage]))
                or p.fork['ecology']['experiment']!='race'):
            raise ValueError('Inconsistent balance rules')
        expand(p,state=state)
    p.__class__=Balanced
    p.balance=stage
    return p


class Balanced(Contest):
    def can_split(self,b):
        # Early division for small filter feeders. Both halves still pay
        # their own metabolism, and total energy is unchanged by division.
        return b.age>=6 and b.energy>=19. if b.kind==0 else super().can_split(b)

    def has_space(self,b,counts):
        if not super().has_space(b,counts):
            return False
        # An available nursery becomes rarer with competition. Failure
        # leaves reserves with the parent and does not remove a living animal.
        k=b.kind
        suitability=1.+(.27*self.shelter(b) if k==0 else 0.)
        odds=1./(1.+(counts[k]/(SPACE[k]*suitability))**10)
        if self.small_rng.random()<odds:
            return True
        self.small_counts['crowding_'+str(k)]+=1
        return False

    def small_food_visible(self,b,item):
        if not super().small_food_visible(b,item):
            return False
        if isinstance(item,Small):
            # Small grazers can hide among bottom relief and use camouflage
            # against minnows too. Sight alone does not guarantee capture.
            cover=.40*self.shelter(item)+.23*item.guard[0]
            if self.small_rng.random()<cover:
                self.small_counts['refuge_minnow']+=1
                return False
        return True

    def feed_small(self,b,target):
        if isinstance(target,Small):
            dodge=.22+.35*target.guard[1]+.20*target.sense-.16*b.swim
            if self.small_rng.random()<dodge:
                self.small_counts['dodge_minnow']+=1
                return
        super().feed_small(b,target)

    def cache_frame_data(self):
        self.fallback={}
        super().cache_frame_data()

    def plan(self,a,items,near):
        chosen=super().plan(a,items,near)
        if self.balance<2 or a.energy>=135. or a.gut>8.*a.size:
            return chosen
        # Use the animal's fading receipts to identify its habitual prey.
        k=max(range(5,10),key=a.receipts.__getitem__)
        if a.receipts[k]<max(2.,.12*sum(a.receipts)):
            return chosen
        if chosen:
            action,target=chosen
            current={'pursuit':5,'ambush':5,'scavenge':3,'raid':4}.get(action)
            if action=='snap':
                current=6+target.kind
            if current==k:
                return chosen
        # A missed opportunity can prompt an active search for an edible
        # producer. This changes steering, never bite range or assimilation.
        reach=min(a.sight,3.+4.*a.sieve)
        options=self.plant_index.query_ball_point((a.x,a.y,a.z),reach,return_sorted=True)
        best=None
        score=.18 if chosen else .0
        for i in options:
            b=self.plants[i]
            fit=self.yield_fraction(a,b.kind)/(1.+.10*squared(a,b,self.dimensions))
            if fit>score:
                score,best=fit,b
        if best is not None:
            chosen=('forage',best)
        if chosen:
            self.fallback[a.id]=k
            self.small_counts['switch_plans']+=1
        return chosen

    def receive(self,a,k,raw,source,action,victim=0,level=1.):
        super().receive(a,k,raw,source,action,victim,level)
        if self.balance>=2 and a.id in self.fallback and self.fallback[a.id]!=k:
            self.small_counts['switch_meals']+=1
            self.small_counts['switch_'+str(k)]+=1
            self.small_events.append(['switch',a.id,self.fallback[a.id],k])

    def web_stats(self):
        w=super().web_stats()
        w['balance']=dict(stage=self.balance)
        return w
