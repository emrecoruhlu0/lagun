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
from .apex import TopPredator, export as export_apex
from .parasite import Parasitized, export as export_parasite, stats as parasite_stats
from .filterer import FilterFeeders, export as export_filterer, stats as filterer_stats
from .toxin import ToxicPlants, export as export_toxin, stats as toxin_stats
from .palate import Tasters, export as export_palate, stats as palate_stats

STAGES=('nurseries','switching','coordination','nursery_return')
# Rules that can be added after the four stages. Any ordered subset of RULES
# can be selected, so each rule can also be removed alone (ablation).
# 'nurseries' can also be split. PARTS select its pieces in place of the whole:
# crowding odds, early division of zooplankton, hiding and dodging from minnows.
PARTS=('quota','early_split','refuge')
# Other forms of the crowding odds, in place of 'quota': the same curve for some
# kinds only, or a gentler power for all four.
QUOTAS=('quota_soft4','quota_soft2','quota_minnow','quota_rest')
RULES=STAGES+('apex','parasite')+PARTS+QUOTAS+('filterer','toxin','taste','path','learn','learn_slow')
# Space scales for density-dependent settlement, not population ceilings.
SPACE=(255.,82.,52.,82.)
# Gentler curves keep the odds of the original one at the mean densities of the
# 14 archived full runs (412.5, 137.8, 94.3, 157.0), so only the slope differs.
CURVES=dict(quota=(10,SPACE,(0,1,2,3)),
            quota_soft4=(4,(123.9,37.6,21.3,30.9),(0,1,2,3)),
            quota_soft2=(2,(37.2,10.3,4.8,6.1),(0,1,2,3)),
            quota_minnow=(10,SPACE,(1,)),quota_rest=(10,SPACE,(0,2,3)))


def valid(rules):
    return (type(rules) is list and len(rules)>0 and len(set(rules))==len(rules)
            and all(r in RULES for r in rules) and rules==sorted(rules,key=RULES.index)
            # One spelling per world: all three pieces together are 'nurseries'.
            and not ('nurseries' in rules and set(rules)&set(PARTS+QUOTAS)) and not set(PARTS)<=set(rules)
            and len(set(rules)&set(CURVES))<=1 and not ('taste' in rules and 'toxin' not in rules)
            # A circuit needs something to learn, and one way to avoid it at a time.
            and not ('path' in rules and ('toxin' not in rules or 'taste' in rules))
            and not ({'learn','learn_slow'}&set(rules) and 'path' not in rules) and not {'learn','learn_slow'}<=set(rules))


def without_parts(rules,removed):
    """Rule list with some pieces of 'nurseries' taken out."""
    if 'nurseries' not in rules or not removed or not set(removed)<=set(PARTS):
        raise ValueError('Choose pieces of an active nursery rule')
    kept=[k for k in PARTS if k not in removed]
    return sorted([r for r in rules if r!='nurseries']+kept,key=RULES.index)


def install(p,stage=None,*,rules=None,state=None,future=0):
    """Cumulative stages keep their original records. A rule list selects any subset."""
    if state is None:
        if rules is None:
            if type(stage) is not int or not 1<=stage<=len(STAGES):
                raise ValueError('Unknown balance stage')
            rules=list(STAGES[:stage])
        elif stage is not None or not valid(rules):
            raise ValueError('Unknown balance rules')
        expand(p,'race',future=future)
        p.fork['balance']=dict(version=1,rules=list(rules))
    else:
        data=p.fork['balance']
        if (set(data)!={'version','rules'} or data['version']!=1 or not valid(data['rules'])
                or p.fork['ecology']['experiment']!='race'):
            raise ValueError('Inconsistent balance rules')
        rules=data['rules']
        expand(p,state=state)
    p.__class__=Balanced
    select(p,rules)
    if 'apex' in p.rules:
        from .apex import arm
        arm(p,None if state is None else state.get('apex'),future)
    if 'parasite' in p.rules:
        from .parasite import arm
        arm(p,None if state is None else state.get('parasite'),future)
    if 'filterer' in p.rules:
        from .filterer import arm
        arm(p,None if state is None else state.get('filterer'),future)
    if 'toxin' in p.rules:
        from .toxin import arm
        arm(p,None if state is None else state.get('toxin'),future)
    if 'path' in p.rules:
        from .palate import arm
        arm(p,None if state is None else state.get('palate'),future)
    return p


def select(p,rules):
    p.rules=frozenset(rules)
    p.nursery=frozenset(PARTS) if 'nurseries' in rules else p.rules&set(PARTS)
    p.curve=CURVES['quota'] if 'nurseries' in rules else next((CURVES[k] for k in CURVES if k in rules),None)
    # The old stage number for cumulative stages, kept for reports and labels.
    p.balance=len(rules) if list(rules)==list(STAGES[:len(rules)]) else None


def rearrange(p,rules,future):
    """Branch a saved balanced world at any step, with other rules and new streams.

    Both arms of a comparison should pass through here with the same stream.
    The main world generator continues from its saved state, as in install().
    """
    if type(p) is not Balanced or not valid(rules):
        raise ValueError('Use a saved balanced world and known rules')
    if type(future) is not int or not 0<future<2**32 or future==p.fork.get('future'):
        raise ValueError('A new branch needs a new future stream')
    old=p.rules
    p.fork['future']=future
    p.web_rng.seed(f'{future}/web')
    p.small_rng.seed(f'{future}/micro')
    p.fork['balance']=dict(version=1,rules=list(rules))
    select(p,rules)
    if 'apex' in p.rules:
        if 'apex' in old:
            p.apex_rng.seed(f'{future}/apex')
        else:
            from .apex import arm
            arm(p,None,future)
    if 'parasite' in p.rules:
        if 'parasite' in old:
            p.parasite_rng.seed(f'{future}/parasite')
        else:
            from .parasite import arm
            arm(p,None,future)
    if 'filterer' in p.rules:
        if 'filterer' in old:
            p.filter_rng.seed(f'{future}/filterer')
        else:
            from .filterer import arm
            arm(p,None,future)
    learners={'taste','path','learn','learn_slow'}
    if 'toxin' in p.rules and ('toxin' not in old or old&learners!=p.rules&learners):
        from .toxin import arm
        arm(p,None,future)
        if 'path' in p.rules:
            from .palate import arm
            arm(p,None,future)
    return p


class Balanced(TopPredator,Parasitized,FilterFeeders,ToxicPlants,Tasters,Contest):
    aversions={}

    def export_layers(self):
        state=super().export_layers()
        if 'apex' in self.rules:
            state['apex']=export_apex(self)
        if 'parasite' in self.rules:
            state['parasite']=export_parasite(self)
        if 'filterer' in self.rules:
            state['filterer']=export_filterer(self)
        if 'toxin' in self.rules:
            state['toxin']=export_toxin(self)
        if 'path' in self.rules:
            state['palate']=export_palate(self)
        return state

    def can_split(self,b):
        if 'early_split' not in self.nursery:
            return super().can_split(b)
        # Early division for small filter feeders. Both halves still pay
        # their own metabolism, and total energy is unchanged by division.
        return b.age>=6 and b.energy>=19. if b.kind==0 else super().can_split(b)

    def has_space(self,b,counts):
        if not super().has_space(b,counts):
            return False
        k=b.kind
        if self.curve is None or k not in self.curve[2]:
            return True
        power,space,_=self.curve
        # An available nursery becomes rarer with competition. Failure
        # leaves reserves with the parent and does not remove a living animal.
        suitability=1.+(.27*self.shelter(b) if k==0 else 0.)
        odds=1./(1.+(counts[k]/(space[k]*suitability))**power)
        if self.small_rng.random()<odds:
            return True
        self.small_counts['crowding_'+str(k)]+=1
        return False

    def small_food_visible(self,b,item):
        if not super().small_food_visible(b,item):
            return False
        if isinstance(item,Small) and 'refuge' in self.nursery:
            # Small grazers can hide among bottom relief and use camouflage
            # against minnows too. Sight alone does not guarantee capture.
            cover=.40*self.shelter(item)+.23*item.guard[0]
            if self.small_rng.random()<cover:
                self.small_counts['refuge_minnow']+=1
                return False
        return True

    def feed_small(self,b,target):
        if isinstance(target,Small) and 'refuge' in self.nursery:
            dodge=.22+.35*target.guard[1]+.20*target.sense-.16*b.swim
            if self.small_rng.random()<dodge:
                self.small_counts['dodge_minnow']+=1
                return
        super().feed_small(b,target)

    def cache_frame_data(self):
        self.fallback={}
        super().cache_frame_data()
        if 'coordination' in self.rules:
            self.coordinate()
        if 'nursery_return' in self.rules:
            self.seek_nursery()

    def update_small(self):
        if 'coordination' in self.rules:
            self.school_small()
        super().update_small()
        if 'apex' in self.rules:
            self.update_apex()
        if 'parasite' in self.rules:
            self.update_parasites()
        if 'filterer' in self.rules:
            self.update_filterers()
        if 'taste' in self.rules:
            self.fade_aversions()
        if 'path' in self.rules:
            self.choose()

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
        return cost+self.turn_cost.get(b.id,0.) if 'coordination' in self.rules else cost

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
        if 'switching' not in self.rules or a.energy>=135. or a.gut>8.*a.size:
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
            if self.aversions and self.averted(a,b.kind):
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
        if 'switching' in self.rules and a.id in self.fallback and self.fallback[a.id]!=k:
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
        if 'nursery_return' not in self.rules:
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

    def balance_stats(self):
        w=super().web_stats()
        if 'nursery_return' not in self.rules:
            w['balance']=dict(stage=self.balance)
            return w
        zones=[[0,0] for _ in range(6)]
        for a in self.prey:
            zones[self.habitat(a)][int(a.eco>=.5)]+=1
        w['balance']=dict(stage=self.balance,zones=zones)
        return w

    def web_stats(self):
        w=self.balance_stats()
        if 'apex' in self.rules:
            n=len(self.apex)
            w['apex']=dict(pop=n,counts=dict(self.apex_counts),
                           traits=[round(sum(a.swim for a in self.apex)/n,5),round(sum(a.sense for a in self.apex)/n,5)] if n else [])
        if 'parasite' in self.rules:
            w['parasite']=parasite_stats(self)
        if 'filterer' in self.rules:
            w['filterer']=filterer_stats(self)
        if 'toxin' in self.rules:
            w['toxin']=toxin_stats(self)
        if 'path' in self.rules:
            w['palate']=palate_stats(self)
        return w
