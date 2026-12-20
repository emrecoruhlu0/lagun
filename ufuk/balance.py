"""Cumulative balance treatments from the archived shelter checkpoint."""
import math
from scipy.spatial import cKDTree
from reef.inheritance import clip
from reef.model import ADULT
from .foodweb import relatives
from .defense import neighbors
from pelagic.volume import squared, offset, xyz
from .ecology import install as expand
from .defense import Contest
from .web2 import Small

STAGES=('nurseries','switching','coordination','nursery_return')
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
        if self.balance>=3:
            self.coordinate()
        if self.balance>=4:
            self.seek_nursery()

    def update_small(self):
        if self.balance>=3:
            self.school_small()
        super().update_small()

    def school_small(self):
        # Compute all headings before turning. Keep spacing at close range,
        # align nearby and swim together at the edge of the sensory radius.
        self.turn_cost={}
        members=[b for b in self.micro if b.kind in (0,1)]
        if len(members)<2:
            return
        tree=cKDTree([xyz(b) for b in members],boxsize=self.box)
        turns={}
        for i,j in sorted(tree.query_pairs(3.3)):
            a,b=members[i],members[j]
            if a.kind!=b.kind:
                continue
            dx,dy,dz=offset(a,b,self.dimensions)
            d=math.hypot(dx,dy,dz)
            separation=-2. if d<.68 else .34
            for own,other,direction in ((a,b,1),(b,a,-1)):
                x,y=turns.get(own.id,(0.,0.))
                scale=direction*separation/max(.15,d)
                turns[own.id]=(x+scale*dx+.6*math.cos(other.angle),
                               y+scale*dy+.6*math.sin(other.angle))
        for a in members:
            if a.id not in turns:
                continue
            x,y=turns[a.id]
            motion=clip((math.atan2(y,x)-a.angle+math.pi)%math.tau-math.pi,-.55,.55)*a.guard[2]
            a.angle+=motion
            self.turn_cost[a.id]=.003*abs(motion)
            self.small_counts['school_turns']+=1

    def small_cost(self,b):
        cost=super().small_cost(b)
        return cost+self.turn_cost.get(b.id,0.) if self.balance>=3 else cost

    def coordinate(self):
        # A neighbouring adult can answer a visible pursuit. The original
        # reach, kinship, energy expenditure and sharing checks still apply.
        callers=[a for a in self.prey if a.team>.44 and
                 self.plans.get(a.id,('',))[0] in ('ambush','pursuit')]
        close=neighbors(self.prey,callers,self.box,4.5)
        for leader in callers:
            _,target=self.plans[leader.id]
            candidates=[]
            for a in close[leader.id]:
                if (a is target or a.id in self.plans or a.team<=.44 or a.age<ADULT
                        or self.step<a.rest_until or a.gut>=23*a.size or a.energy<=2.
                        or relatives(a,target)):
                    continue
                d=squared(a,target,self.dimensions)
                if d<min(a.sight,5.)**2 and (not hasattr(self,'visible') or self.visible(a,target)):
                    candidates.append((d,a.id,a))
            if not candidates:
                continue
            ally=min(candidates)[2]
            self.small_counts['calls']+=1
            leader.energy-=.025
            if self.web_rng.random()>=ally.team*leader.team:
                continue
            self.plans[ally.id]=('pursuit',target)
            self.signal(ally,target,.65+.25*ally.chase)
            self.small_counts['recruited']+=1
            self.small_events.append(['join',leader.id,ally.id,target.id])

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
            if hasattr(self,'visible') and not self.visible(a,b):
                continue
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

    def seek_nursery(self):
        # Before spawning, sample the local habitat gradient towards the
        # habitat recorded at birth. No labels or mate genotypes are used.
        cells,targets=self.atlas.cells,self.atlas.targets
        for a in self.prey:
            if (a.age<ADULT or a.energy<118 or self.step<a.spawn_after or
                    self.plans.get(a.id,('',))[0]=='flee'):
                continue
            reach=min(a.sight,6.)
            def mismatch(turn):
                x=int((a.x+reach*math.cos(a.angle+turn))%self.width)
                y=int((a.y+reach*math.sin(a.angle+turn))%self.height)
                return abs(targets[cells[y*self.width+x][0]]-a.nursery)
            cost,turn=min((mismatch(v),v) for v in (0.,-.92,.92))
            advantage=mismatch(0.)-cost
            if advantage>0.:
                delta=turn*min(1.,3.*advantage)*(.22+.78*a.fidelity)
                a.angle=(a.angle+delta)%math.tau
                a.energy-=.03*abs(delta)
                self.small_counts['home_turns']+=1

    def breeding_access(self,a,b):
        if self.balance<4:
            return True
        # A ridge between two swimmers can block approach even across the
        # map seam. It cannot alter their compatibility in a common habitat.
        dx,dy,dz=offset(a,b,self.dimensions)
        for f in (.25,.5,.75):
            if self.floor((a.x+dx*f)%self.width,(a.y+dy*f)%self.height)<a.z+f*dz+.45:
                self.small_counts['ridge']+=1
                return False
        ha,hb=self.habitat(a),self.habitat(b)
        targets=self.atlas.targets
        if ha!=hb:
            distance=abs(targets[ha]-targets[hb])
            fidelity=(a.fidelity+b.fidelity)/2
            if self.web_rng.random()<min(.88,distance*(.42+.88*fidelity)):
                self.small_counts['habitat_gap']+=1
                return False
            self.small_counts['cross_zone']+=1
        self.small_counts['accessible']+=1
        return True

    def web_stats(self):
        w=super().web_stats()
        if self.balance<4:
            w['balance']=dict(stage=self.balance)
            return w
        zones=[[0,0] for _ in range(6)]
        for a in self.prey:
            zones[self.habitat(a)][int(a.eco>=.5)]+=1
        w['balance']=dict(stage=self.balance,zones=zones)
        return w
