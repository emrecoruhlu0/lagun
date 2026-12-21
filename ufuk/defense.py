"""Optional coupled defence and predation, inheriting the 160000 populations."""
import math
import random
from scipy.spatial import cKDTree
from reef.inheritance import clip
from pelagic.volume import offset, squared, xyz
from .ecology import OpenWeb

GUARD=('camouflage','burst','shoal')


CAMOUFLAGE=('active','neutral')


def arm(p,state,camouflage=None):
    p.__class__=Contest
    if state is None:
        # Same initial variation in all future-stream replicates. No new
        # individuals and no draws from the simulation's existing RNGs.
        for b in p.micro:
            rng=random.Random(f'guard/{b.id}')
            b.guard=tuple(rng.uniform(.15,.85) for _ in GUARD)
        if camouflage is not None:
            # Deal the same camouflage values to other individuals of the
            # same kind. Means and other traits stay, but the link between
            # camouflage and the rest of each lineage is random in each draw.
            effect,draw=camouflage
            if effect not in CAMOUFLAGE or type(draw) is not int or draw<=0:
                raise ValueError('Invalid camouflage treatment')
            p.fork['camouflage']=dict(version=1,effect=effect,draw=draw)
            for kind in range(4):
                group=[b for b in p.micro if b.kind==kind]
                values=[b.guard[0] for b in group]
                random.Random(f'{draw}/camouflage/{kind}').shuffle(values)
                for b,v in zip(group,values,strict=True):
                    b.guard=(v,*b.guard[1:])
    else:
        genes=state['guard']
        if len(genes)!=len(p.micro):
            raise ValueError('Missing defence genes')
        for b,(key,*v) in zip(p.micro,genes,strict=True):
            if b.id!=key or len(v)!=len(GUARD) or any(not 0<=x<=1 for x in v):
                raise ValueError('Invalid defence genes')
            b.guard=tuple(v)
    config=p.fork.get('camouflage')
    if config is not None:
        if (config.get('effect') not in CAMOUFLAGE or type(config.get('draw')) is not int or config['draw']<=0
                or config!=dict(version=1,effect=config['effect'],draw=config['draw'])):
            raise ValueError('Unknown camouflage treatment')
        if config['effect']=='neutral':
            p.__class__=Unseen


def neighbors(animals,targets,box,radius):
    if not targets or not animals:
        return {}
    tree=cKDTree([xyz(a) for a in animals],boxsize=box)
    ids=tree.query_ball_point([xyz(b) for b in targets],radius,return_sorted=True)
    return {b.id:[animals[i] for i in group if animals[i] is not b]
            for b,group in zip(targets,ids,strict=True)}


class Contest(OpenWeb):
    def export_layers(self):
        state=super().export_layers()
        state['guard']=[[b.id,*b.guard] for b in self.micro]
        return state

    def split_small(self,b):
        child=super().split_small(b)
        rng=self.small_rng
        child.guard=tuple(clip(rng.gauss(x,.11)) if rng.random()<.14 else x for x in b.guard)
        self.small_events.append(['guard',child.id,*[round(x,5) for x in child.guard]])
        return child

    def small_cost(self,b):
        hide,burst,shoal=b.guard
        return super().small_cost(b)+.005*hide**2+.002*burst**2+.003*shoal**2

    def detection(self,a,b):
        # Concealment is easiest near cover. A nose can compensate for
        # weaker visual contrast, but never extend sight beyond its limit.
        reach=super().detection(a,b)
        conceal=b.guard[0]*(.42+.35*self.shelter(b))*(1.-.78*a.nose)
        return min(a.sight,reach*(1.-conceal))

    def hunt_value(self,a,b,drive):
        value=super().hunt_value(a,b,drive)
        return value-.095*self.shelter(b)*b.alert*(1.-a.nose)

    def cache_frame_data(self):
        super().cache_frame_data()
        # Only a real attack plan can trigger a burst. Several pursuers
        # elicit one response to the closest one, never several teleports.
        targets={}
        large={}
        for a in self.prey:
            mode,b=self.plans.get(a.id,(None,None))
            if mode=='snap':
                d=squared(a,b,self.dimensions)
                if b.id not in targets or d<targets[b.id][0]:
                    targets[b.id]=(d,a,b)
            elif mode in ('pursuit','ambush'):
                large[b.id]=b
        small=neighbors(self.micro,[entry[2] for entry in targets.values()],self.box,2.6)
        self.confusion={}
        for _,a,b in targets.values():
            friends=[c for c in small[b.id] if c.kind==b.kind]
            self.evade(a,b,friends)
        nearby=neighbors(self.prey,list(large.values()),self.box,3.2)
        self.guards={b.id:[c for c in nearby[b.id] if c.form==b.form] for b in large.values()}

    def evade(self,a,b,friends):
        _,burst,shoal=b.guard
        support=shoal*min(1.,len(friends)/3)
        self.confusion[b.id]=support
        self.small_counts['threat']+=1
        if support:
            self.small_counts['shoal_contact']+=1
        # A patient approach draws less attention. Nearby school members
        # make a warning more likely and influence the escape direction.
        if self.small_rng.random()>=clip(.14+.47*b.sense+.31*support-.23*a.patience,.03,.94):
            return
        dx,dy,dz=offset(a,b,self.dimensions)
        if friends:
            dx1,dy1,dz1=offset(b,friends[0],self.dimensions)
            dx+=support*dx1
            dy+=support*dy1
            dz+=support*dz1
        norm=max(1.e-9,math.hypot(dx,dy,dz))
        travel=(.15+.69*burst)*(.55+.45*b.swim)*(1.-.4*a.chase)
        cost=.07+.47*travel**2
        if b.energy<=cost or norm==1.e-9:
            return
        b.energy-=cost
        b.angle=math.atan2(dy,dx)
        b.x=float((b.x+dx*travel/norm)%self.width)
        b.y=float((b.y+dy*travel/norm)%self.height)
        b.z=self.bound(b,b.z+dz*travel/norm)
        self.small_counts['bursts']+=1
        self.small_events.append(['burst',b.id,a.id,len(friends)])

    def catch_small(self,a,b):
        support=self.confusion.get(b.id,0.)
        if support and b.alive and self.food_distance_sq(a,b)<=(.45+.79*a.size)**2:
            if self.small_rng.random()<.48*support*(1.-.75*a.team):
                self.small_counts['attempts']+=1
                self.small_counts['confused']+=1
                return True
        return super().catch_small(a,b)

    def strike_odds(self,b,hunters,action,odds):
        # Neighbours of the target's form can disrupt an attack. A member
        # of the hunting party cannot help defend its own target.
        attackers={a.id for a in hunters}
        aid=sum(c.team for c in self.guards.get(b.id,()) if c.alive and c.id not in attackers)
        if not aid:
            return odds
        self.small_counts['guarded_strikes']+=1
        counter=sum(a.team for a in hunters)/len(hunters) if action=='pack' else .35*hunters[0].chase
        return odds*(1.-.47*b.alert*min(1.,aid/2.)*(1.-.85*counter))

    def web_stats(self):
        w=super().web_stats()
        totals=[[0,0.,0.,0.] for _ in range(4)]
        for b in self.micro:
            row=totals[b.kind]
            row[0]+=1
            x,y,z=b.guard
            row[1]+=x
            row[2]+=y
            row[3]+=z
        w['guard']=[[round(x/n,5) for x in sums] if n else [] for n,*sums in totals]
        return w


class Unseen(Contest):
    """Camouflage is inherited and mutates as before, without benefit or cost."""
    def visible_guard(self,b,method,*args):
        guard=b.guard
        b.guard=(0.,*guard[1:])
        try:
            return method(*args)
        finally:
            b.guard=guard

    def small_cost(self,b):
        return self.visible_guard(b,super().small_cost,b)

    def detection(self,a,b):
        return self.visible_guard(b,super().detection,a,b)
