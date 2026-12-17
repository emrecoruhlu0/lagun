"""G. Two unlabeled displays, learned steering and parent-to-young transfers."""
import math
from pelagic.volume import Volume, clip, offset, squared, xyz
from .engine import mean

WINDOW = 6
RANGE = 7.
# Signed weights for production, then six bounded quantitative traits.
NAMES = ('bias','hunger','sight_weight','day_weight','meal_weight',
         'display','attend','learn','remember','imprint','provision')


def blank(a):
    a.value = [0.,0.]
    a.peers = []             # up to eight familiar senders, most recent first
    a.choice = None          # delayed credit for only the last local decision
    a.rations = 0.
    a.normal = .16
    a.exposure = 0


class School(Volume):
    def initialize(self):
        for a in self.prey+[e.child for e in self.eggs]:
            # Symmetric, weak initial variation independent of the animal's ecotype.
            a.voice = [self.extra_rng.uniform(-.6,.6) for _ in range(5)]+[.5]*6
            blank(a)
        self.links = []
        self.speakers = []

    def export_state(self):
        return dict(links=self.links,speakers=self.speakers)

    def restore_state(self,state):
        self.links = state['links']
        self.speakers = state['speakers']

    def lay(self,a,b):
        c = super().lay(a,b)
        rng = self.extra_rng
        c.voice = []
        for i in range(len(NAMES)):
            v = rng.choice((a,b)).voice[i]
            if rng.random()<c.mutation_rate:
                v = clip(rng.gauss(v,.16 if i<5 else .11),-1. if i<5 else 0.,1.)
            c.voice.append(v)
        blank(c)
        # A partial parental cue at laying. Learned individual identities never transfer.
        c.value = [c.voice[9]*(x+y)*.5 for x,y in zip(a.value,b.value)]
        if any(abs(x)>.01 for x in c.value):
            self.counters['transmissions'] += 1
        if self.lab.archive is not None:
            self.lab.archive[c.id]['social'] = c.voice[:]
        return c

    def bite(self,a,plant,base):
        before = a.gut
        took = super().bite(a,plant,base)
        if took:
            a.rations += float(a.gut-before)
        return took

    def shoal(self,tree,pts):
        super().shoal(tree,pts)
        self.neighbors = tree

    def remember(self,a):
        # Was the last six-step intake better than this individual's recent average?
        result = min(1.,a.rations/14.)
        score = result-a.normal
        a.normal = .9*a.normal+.1*result
        if a.choice is None:
            return
        sender,symbol,direction = a.choice
        target = clip(direction*score,-1.,1.)
        rate = .035+.47*a.voice[7]
        a.value[symbol] += rate*(target-a.value[symbol])
        recent = [row for row in a.peers if row[0]!=sender]
        old = next((row[1] for row in a.peers if row[0]==sender),0.)
        a.peers = [[sender,old+rate*(target-old),self.step],*recent[:7]]
        a.choice = None
        a.exposure += 1
        self.counters['lessons'] += 1
        if result>0:
            self.counters['fed_after'] += 1

    def code(self,a):
        b,h,v,s,m = a.voice[:5]
        x = b+h*(1.-a.energy/150.)+v*(2.*float(a.vision.max())-1.)
        x += s*(2*self.sun-1.)+m*(1 if a.rations else -1)
        return int(x>=0)

    def transmit(self):
        rng = self.extra_rng
        candidates = {}
        self.links,self.speakers = [],[]
        group = self.prey
        for a in group:
            self.remember(a)
            a.energy -= .003*(a.voice[6]**2+a.voice[7]**2+a.voice[8]**2)
            if a.energy>12 and rng.random()<.35*a.voice[5]:
                channel = self.code(a)
                self.speakers.append([a.id,channel])
                a.energy -= .065
                self.counters['signals'] += 1
                self.counters['blue' if channel else 'gold'] += 1
                for k in self.neighbors.query_ball_point(xyz(a),RANGE,return_sorted=True):
                    b = group[k]
                    if a is b:
                        continue
                    d = squared(a,b,self.dimensions)
                    if b.id not in candidates or d<candidates[b.id][0]:
                        candidates[b.id] = (d,a,channel)
            a.rations = 0.
        for b in group:
            if b.id not in candidates or b.energy<=0:
                continue
            distance,a,channel = candidates[b.id]
            if rng.random()>=b.voice[6]:
                continue
            familiar = next((v for i,v,t in b.peers if i==a.id and
                             self.step-t<18+360*b.voice[8]),None)
            if familiar is not None:
                self.counters['recognized'] += 1
            expected = b.value[channel]+b.voice[8]*(familiar or 0.)
            # Explore both approaches and avoidance even for established associations.
            sign = 1 if expected+rng.uniform(-.20,.20)>=0 else -1
            b.choice = [a.id,channel,sign]
            dx,dy,dz = offset(b,a,self.dimensions)
            angle = math.atan2(dy,dx)+(math.pi if sign<0 else 0.)
            turn = (angle-b.angle+math.pi)%math.tau-math.pi
            gain = b.voice[6]*(.32+min(.60,abs(expected)))
            b.angle = (b.angle+clip(turn,-1.,1.)*gain)%math.tau
            self.school[b.id] = self.school.get(b.id,0.)+gain*.4*sign*clip(dz,-1.,1.)
            b.energy -= .015*gain
            self.counters['listeners'] += 1
            self.counters['approach' if sign>0 else 'avoid'] += 1
            self.links.append([a.id,b.id,channel,sign])

    def care(self):
        living = {a.id:a for a in self.prey}
        for child in self.prey:
            if child.age>=45 or child.energy>=110:
                continue
            for pid in (child.parent,child.second_parent):
                parent = living.get(pid)
                if parent is None or parent.energy<140 or squared(child,parent,self.dimensions)>6.**2:
                    continue
                amount = min(3.*parent.voice[10],110.-child.energy)
                if amount<=0:
                    continue
                parent.energy -= amount
                child.energy += .85*amount
                self.counters['care'] += 1
                self.counters['given'] += float(amount)
                self.links.append([pid,child.id,2,1])

    def cache_frame_data(self):
        super().cache_frame_data()
        if (self.step-1)%WINDOW==0:
            self.transmit()
            self.care()

    def observations(self):
        c = self.counters
        return dict(**{k:c[k] for k in ('signals','gold','blue','listeners','approach','avoid',
                                        'recognized','lessons','fed_after','care','transmissions')},
                    transfer=round(c['given'],4),
                    memory=mean(len(a.peers) for a in self.prey),
                    association=mean(abs(a.value[0]-a.value[1]) for a in self.prey),
                    **{k:mean(a.voice[i] for a in self.prey) for i,k in enumerate(NAMES) if i>=5})

    def decorate(self,f,meta):
        ids = {a.id for a in self.prey}
        f['speakers'] = [e for e in self.speakers if e[0] in ids]
        f['links'] = [e for e in self.links if e[0] in ids and e[1] in ids]
        f['social'] = [[round(a.value[0]*100),round(a.value[1]*100),len(a.peers),a.exposure]
                       for a in self.prey]
        for a in self.prey:
            if len(meta[a.id])==12:
                meta[a.id].extend(round(v,3) for v in a.voice[5:])

