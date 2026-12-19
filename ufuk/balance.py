"""Cumulative balance treatments from the archived shelter checkpoint."""
from collections import Counter
from .ecology import install as expand
from .defense import Contest
from .web2 import Small

STAGES=('nurseries',)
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

    def web_stats(self):
        w=super().web_stats()
        w['balance']=dict(stage=self.balance)
        return w
