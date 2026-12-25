"""Optional trophic dynamics for V. All amounts and rates are simulation units."""
from bisect import bisect
from collections import Counter, defaultdict
import math
import random

from scipy.spatial import cKDTree

from agents import Plant
from pelagic.volume import day, dist, offset, squared, xyz
from reef.inheritance import clip
from reef.model import ADULT
from reef.niches import is_attached, specialization
from .fauna import Fauna, MORPHS

SEED = 771205
TRAITS = ('sieve', 'fang', 'protease', 'raid', 'nose', 'chase', 'patience', 'team', 'alert')
FOODS = ('phyto', 'algae', 'grass', 'carrion', 'egg', 'prey')
TACTICS = ('pursuit', 'ambush', 'pack')
DIETS = ('unknown', 'filter', 'plankton', 'grazer', 'mixed', 'scavenger', 'raider', 'hunter')
# A producer binds one mineral unit. Light supplies the energy, separately.
ENERGY = (36., 48., 56.)
COLS, ROWS = 20, 12
CELLS = COLS*ROWS


def tile(o):
    return int(o.x//15) + COLS*int(o.y//15)


def producer(p, item):
    if not is_attached(p.atlas, item.x, item.y):
        return 0
    # Meadows favour shallow, illuminated bottoms. Stable identity across reload.
    shallow = clip((24.-item.z)/17.)
    return 2 if (item.x*23.7+item.y*15.31)%1 < .18+.62*shallow else 1


def meat(a):
    return .42*a.protease + .37*a.fang + .21*a.genes.meat


def hunter(a):
    return .72*meat(a) + .28*max(a.chase, a.patience, a.team)


def relatives(a,b):
    return not a.kin.isdisjoint(b.kin)


def diet(a):
    # Recent receipts, not the genotype or a permanent feeding class.
    s = a.receipts
    total = sum(s)
    if total < 2:
        return 'unknown'
    if len(s)>6 and sum(s[6:])>=.6*total:
        return 'microhunter'
    k = max(range(len(s)),key=s.__getitem__)
    if sum(s[1:3]) >= .6*total:
        return 'grazer'
    if s[k] < .6*total:
        return 'mixed'
    if k == 0:
        return 'filter' if a.strained >= .5*s[0] else 'plankton'
    return ('scavenger', 'raider', 'hunter')[k-3]


def reset_diet(a):
    a.receipts = [0.]*len(FOODS)
    a.strained = 0.
    a.level = 2.
    a.last_food = -1
    a.last_action = ''
    a.rest_until = 0


def install(p, state=None):
    if p.fork['arm'] != 'V':
        raise ValueError('Food web requires a V world')
    if isinstance(p, FoodWeb):
        return p
    p.__class__ = FoodWeb
    p.web_rng = random.Random(SEED)
    p.plans = {}
    agents = p.prey+[e.child for e in p.eggs]
    if state is None:
        p.web_start = p.step
        p.minerals = [8.]*CELLS
        p.detritus = [1.]*CELLS
        p.microbes = [.25]*CELLS
        p.flux = Counter()
        p.links = []
        p.inherited = []
        for a in agents:
            # Standing variation, independent of body form, ancestry and previous RNGs.
            rng = random.Random(f'{SEED}/{a.id}')
            for k in TRAITS:
                setattr(a,k,rng.random())
            reset_diet(a)
    else:
        if state['seed'] != SEED or state['version'] != 1:
            raise ValueError('Unknown food web')
        p.web_start = state['start']
        for name in ('minerals','detritus','microbes'):
            grid = state[name]
            if len(grid)!=CELLS or not all(math.isfinite(x) and x>=0 for x in grid):
                raise ValueError('Invalid reservoir')
            setattr(p,name,grid)
        p.flux = Counter(state['flux'])
        p.links = state['links']
        p.inherited = state['inherited']
        ver, seq, gauss = state['rng']
        p.web_rng.setstate((ver,tuple(seq),gauss))
        for a in agents:
            if len(a.receipts)!=len(FOODS)+p.fork.get('web2',{}).get('extra',0) or not all(0<=getattr(a,k)<=1 for k in TRAITS):
                raise ValueError('Invalid trophic traits')
    for b in p.plants:
        b.kind = producer(p,b)
    return p


class FoodWeb(Fauna):
    foods = FOODS
    diets = DIETS

    def export_web(self):
        return dict(version=1, seed=SEED, start=self.web_start, minerals=self.minerals,
                    detritus=self.detritus, microbes=self.microbes, flux=self.flux,
                    links=self.links, inherited=self.inherited, rng=self.web_rng.getstate())

    def lay(self,a,b):
        c = super().lay(a,b)
        rng = self.web_rng
        changes = []
        for k in TRAITS:
            v = getattr(rng.choice((a,b)),k)
            if rng.random()<c.mutation_rate:
                new = clip(rng.gauss(v,.14))
                if new != v:
                    changes.append(k)
                v = new
            setattr(c,k,v)
        reset_diet(c)
        self.inherited.append([c.id,changes,[round(getattr(c,k),5) for k in TRAITS]])
        self.flux['mutations'] += len(changes)
        return c

    def recycle(self, item, energy):
        # Organic waste enters a local reservoir, never directly a living stomach.
        self.detritus[tile(item)] += energy/48.
        self.flux['waste'] += energy/48.

    def mineralize(self):
        # Microbial grazing, turnover and export. A small external inflow prevents
        # permanently barren cells. Only the mineral fraction fuels producers.
        for i,organic in enumerate(self.detritus):
            biomass = self.microbes[i]
            processed = min(organic, (.026+.42*biomass)*organic/(.8+organic))
            decay = .026*biomass
            released = .76*processed
            self.microbes[i] += .19*processed-decay
            self.detritus[i] += decay-processed
            self.minerals[i] += released+.096-.011*self.minerals[i]
            self.flux['mineralized'] += released
            self.flux['export'] += .05*processed

    def decay_scraps(self):
        remaining = []
        for s in self.scraps:
            s.age += 1
            lost = s.amount*(.022+.018*min(1.,self.microbes[tile(s)]))
            if s.age>=90 or s.amount-lost<1.:
                lost = s.amount
            self.recycle(s,lost)
            s.amount -= lost
            if s.amount>0:
                s.z = self.bound(s,s.z+.19)
                remaining.append(s)
        self.scraps = remaining

    def update_plants(self):
        self.links, self.inherited = [], []
        self.decay_scraps()
        self.mineralize()
        rng = self.web_rng
        light = self.daylight() if hasattr(self,'daylight') else day(self.step)
        # Allocate attempts independently of successes so a depleted patch cannot
        # borrow minerals from a different patch.
        attempts = int(self.abundance*self.settings.richness*(15+.03*len(self.plants)))
        weights = self.atlas.cumulative
        for _ in range(attempts):
            if len(self.plants)>=self.plant_limit:
                break
            if self.plants and rng.random()<.43:
                parent = rng.choice(self.plants)
                b = Plant((parent.x+rng.gauss(0,2.1))%self.width,
                          (parent.y+rng.gauss(0,2.1))%self.height)
            else:
                k = bisect(weights,rng.random()*weights[-1])
                b = Plant(k%self.width+rng.random(),k//self.width+rng.random())
            i = tile(b)
            if self.minerals[i]<1:
                continue
            self.anchor(b)
            b.kind = producer(self,b)
            sun = light*math.exp(-.045*b.z)
            if rng.random()>(.24+.75*sun)*(.9,.99,.80)[b.kind]:
                continue
            self.minerals[i] -= 1.
            self.plants.append(b)
            self.flux['grown'] += 1

    def yield_fraction(self,a,k):
        trait = specialization(a)
        if k<3:
            fit = (1.-trait, 1.-abs(trait-.65), trait)[k]
            handling = (.20*a.sieve,.11*(1-a.sieve),.13*a.jaw)[k]
            form = MORPHS[a.form][4 if k==0 else 3]
            return clip((.36+.48*fit+handling)*form*(1-.42*meat(a)),.08,.98)
        return clip(.18+.57*a.protease+.17*a.genes.meat+.08*(a.raid if k==4 else a.fang))

    def receive(self,a,k,raw,source,action,victim=0,level=1.):
        gain = raw*self.yield_fraction(a,k)
        self.consume(a,0 if k<3 else 2 if k==3 else 1,gain)
        self.recycle(a,raw-gain)
        a.receipts[k] += gain
        if action=='filter':
            a.strained += gain
        a.level += gain/sum(a.receipts)*(1.+level-a.level)
        a.last_food, a.last_action = k, action
        self.flux[self.foods[k]] += 1
        self.flux['gain'] += gain
        self.links.append([a.id,k,victim,round(gain,4),action,tile(source)])
        if k<3:
            self.tally['grazed'] += 1
            self.tally['film' if k else 'plankton'] += 1
            if k:
                a.film += 1
                a.film_gain += gain
            else:
                a.plankton += 1
                a.plankton_gain += gain

    def bury(self,a,taken=0.):
        surplus = max(0.,a.energy+a.reserve+a.gut-taken)
        n = len(self.scraps)
        self.leave_food(a,taken)
        if len(self.scraps)>n:
            surplus -= self.scraps[-1].amount
        self.recycle(a,surplus)

    def graze(self,a,ids):
        options = []
        bite = 1.55*min(1.,a.size)
        for i in ids:
            b = self.plants[i]
            if not b.alive:
                continue
            reach = bite*(1.+.56*a.sieve**2 if b.kind==0 else 1.)
            d = self.food_distance_sq(a,b)
            if d<=reach**2:
                fit = self.yield_fraction(a,b.kind)
                if a.energy>120 and a.gut>4 and fit<.23+.49*a.selectivity:
                    continue
                options.append((fit*ENERGY[b.kind]*(1.+self.appetite(a,b.kind)),-d,i))
        if not options:
            return
        _,neg,i = max(options)
        b = self.plants[i]
        b.alive = False
        action = ('filter' if -neg>bite*bite or a.sieve>.62 else 'pluck') if not b.kind else 'graze'
        self.receive(a,b.kind,ENERGY[b.kind],b,action)
        if action=='filter':
            self.flux['filtered'] += 1

    def signal(self,a,b,score):
        """Add a signed stimulus to the existing brain before its neural passes."""
        x,y,z = offset(a,b,self.dimensions)
        turn = (math.atan2(y,x)-a.angle+math.pi)%math.tau-math.pi
        j = math.floor((turn/math.radians(a.fov)+.5)*a.rays)
        if 0<=j<a.rays:
            a.vision[j] = clip(score,-1.,1.)
        a.angle = (a.angle + clip(turn,-.85,.85)*score*.69)%math.tau
        self.pitch[a.id] = clip(z*score,-1.,1.)

    def appetite(self,a,k):
        return 0.

    def hunt_value(self,a,b,drive):
        advantage = a.size/max(.1,b.size)
        if drive<.53 or (advantage<.9 and a.team<.55):
            return -math.inf
        return .79*drive+.2*min(1.25,advantage)+.08*a.team-.15*b.alert

    def plan(self,a,items,near):
        hunger = clip(1-a.energy/300.)
        drive = hunter(a)
        # Opportunity costs are lower when hungry. An empty gut can still
        # justify a high-value meal in a well-fed animal.
        best = .49+.13*a.selectivity-.22*hunger
        selected = None
        needs = {}
        def appetite(k):
            # The same for every item of one kind during this decision.
            if k not in needs:
                needs[k] = self.appetite(a,k)
            return needs[k]
        for index in near:
            k,b = items[index]
            if b is a:
                continue
            distance = math.sqrt(squared(a,b,self.dimensions))
            if k==3:
                if distance>2.4+7*a.nose:
                    continue
                value = .35*a.nose+.38*meat(a)+.22*min(1.,b.amount/18.)
                action = 'scavenge'
            elif k==4:
                if relatives(a,b) or distance>a.sight or a.age<ADULT:
                    continue
                value = .66*a.raid+.25*meat(a)
                action = 'raid'
            else:
                if k>=6:
                    if distance>=a.sight:
                        continue  # small_score rejects these without random numbers
                    value,action = self.small_score(a,b,drive,distance)
                    value += appetite(k)
                    if value-distance*.044>best:
                        best,selected = value-distance*.044,(action,b)
                    continue
                if a.age<ADULT or relatives(a,b) or distance>a.sight:
                    continue
                conceal = self.floor(a.x,a.y)-a.z<3.5
                ambush = a.patience*(1.18 if conceal else .72)
                action = 'ambush' if ambush>a.chase and distance<4.6 else 'pursuit'
                value = self.hunt_value(a,b,drive)
            value += appetite(k)
            value -= distance*.044
            if value>best:
                best, selected = value,(action,b)
        return selected

    def cache_frame_data(self):
        super().cache_frame_data()
        self.plans = {}
        if not self.prey:
            return
        items = ([(5,a) for a in self.prey]+[(4,e.child) for e in self.eggs]+
                 [(3,s) for s in self.scraps])
        if hasattr(self,'micro'):
            items.extend((6+b.kind,b) for b in self.micro)
        tree = cKDTree([xyz(b) for _,b in items],boxsize=self.box)
        ready = [a for a in self.prey if self.step>=a.rest_until and a.gut<23*a.size]
        seen = tree.query_ball_point([xyz(a) for a in ready],
                                    [max(a.sight,2.4+7*a.nose) for a in ready],
                                    return_sorted=True) if ready else []
        threats = {}
        for a,ids in zip(ready,seen):
            plan = self.plan(a,items,ids)
            if not plan:
                continue
            action,b = self.plans[a.id] = plan
            self.signal(a,b,.66+.30*(a.chase if action=='pursuit' else a.nose))
            if action in ('pursuit','ambush'):
                distance = squared(a,b,self.dimensions)
                exposure = .42 if action=='ambush' else 1.
                if (distance<min(threats.get(b.id,(math.inf,))[0], (b.sight*b.alert*exposure)**2)
                        and (not hasattr(self,'visible') or self.visible(b,a))):
                    threats[b.id] = (distance,a)
        for a in self.prey:
            if a.id in threats:
                self.plans[a.id] = ('flee', threats[a.id][1])
                self.signal(a,threats[a.id][1],-.62-.37*a.alert)

    def digest(self,a):
        super().digest(a)
        for k in range(len(FOODS)):
            a.receipts[k] *= .995
        a.strained *= .995
        # Extra handling, perception and locomotion are never free.
        a.energy -= .018*(a.fang**2+a.sieve**2+a.nose**2+a.alert**2+a.protease**2)
        if a.id in self.plans:
            action,b = self.plans[a.id]
            if action=='ambush':
                a.max_speed *= .16 if squared(a,b,self.dimensions)>4 else 1.18
            elif action=='pursuit':
                a.max_speed *= 1.+.29*a.chase
                a.energy -= .19*a.chase
            elif action=='flee':
                a.max_speed *= 1.+.31*a.alert

    def strike_odds(self,b,hunters,action,odds):
        return odds

    def in_reach(self,a,b,reach):
        return squared(a,b,self.dimensions)<=reach**2

    def strike(self,b,group):
        """Resolve one target once. Only close, committed hunters can share a kill."""
        if not b.alive:
            return set()
        contenders = []
        for a,action in group:
            if not a.alive or relatives(a,b) or a.rest_until>self.step:
                continue
            reach = .68*a.size+.46*b.size+(.38*a.patience if action=='ambush' else 0.)
            if self.in_reach(a,b,reach):
                contenders.append((a,action))
        if not contenders:
            return set()
        # Multiple hunters must have sensed the same target independently.
        allies = [a for a,_ in contenders if a.team>.44][:3]
        first, action = contenders[0]
        if len(allies)>=2:
            action, hunters = 'pack', allies
        else:
            hunters = [first]
        power = sum(a.size*(.48+.65*meat(a)) for a in hunters)
        defense = b.size*(.79+.38*b.alert)
        odds = clip(.19+.33*(power/defense-1.)+.12*(action=='ambush'),.025,.79)
        odds = self.strike_odds(b,hunters,action,odds)
        used = {a.id for a in hunters}
        for a in hunters:
            a.energy -= min(.9,max(0.,a.energy-.01))
            a.rest_until = self.step+6
        self.flux['attempt_'+action] += 1
        if self.web_rng.random()>=odds:
            return used
        b.alive = False
        taken = min(sum(49*a.size for a in hunters),max(0.,b.energy+b.reserve+b.gut))
        for a in hunters:
            self.receive(a,5,taken/len(hunters),b,action,b.id,b.level)
            a.rest_until = self.step+self.digestion
            a.kills += 1
            self.lifetime_hunters.add(a.id)
        self.hunts += 1
        self.flux[action] += 1
        if b.receipts[5]>0:
            self.flux['predator_eaten'] += 1
        if self.first_hunt is None:
            self.first_hunt = [self.step,hunters[0].id,b.id,hunters[0].generation,
                               round(hunters[0].genes.meat,5),hunters[0].family]
        self.bury(b,taken)
        return used

    def raid_egg(self,a,b,eggs):
        if b.id not in eggs or relatives(a,b) or squared(a,b,self.dimensions)>(.9*a.size+.38)**2:
            return False
        if self.web_rng.random()>.24+.59*a.raid:
            return False
        eggs.remove(b.id)
        taken = min(38*a.size,b.energy)
        self.receive(a,4,taken,b,'raid',b.id,2.)
        self.recycle(b,b.energy-taken)
        a.rest_until = self.step+18
        return True

    def update_interactions(self):
        for a in self.prey:
            if not a.alive:
                self.bury(a)
                self.tally['natural'] += 1
        order = self.prey[:]
        self.web_rng.shuffle(order)
        groups = defaultdict(list)
        targets = {}
        for a in order:
            if a.alive and a.id in self.plans:
                action,b = self.plans[a.id]
                if action in ('pursuit','ambush'):
                    groups[b.id].append((a,action))
                    targets[b.id] = b
        used = set()
        for ident,group in groups.items():
            used.update(self.strike(targets[ident],group))
        eggs = {e.child.id for e in self.eggs}
        ready = []
        radii = []
        for a in order:
            if not a.alive or a.id in used:
                continue
            if a.id in self.plans:
                action,b = self.plans[a.id]
                if action=='snap' and self.catch_small(a,b):
                    continue
                if action=='raid' and self.raid_egg(a,b,eggs):
                    continue
                if action=='scavenge' and b.amount>0 and self.food_distance_sq(a,b)<=(a.size+.5)**2:
                    self.receive(a,3,b.amount,b,action,level=2.)
                    b.amount = 0.
                    self.tally['scavenged'] += 1
                    continue
            if a.gut<=19*a.size:
                ready.append(a)
                x,y,z = self.start[a.id]
                travel = math.hypot(dist(a.x-x,self.width),dist(a.y-y,self.height),a.z-z)
                radii.append(travel+1.55*(1.+.56*a.sieve**2))
        self.eggs = [e for e in self.eggs if e.child.id in eggs]
        self.scraps = [s for s in self.scraps if s.amount>0]
        if ready:
            options = self.plant_index.query_ball_point([self.start[a.id] for a in ready],radii,
                                                         return_sorted=True)
            for a,ids in zip(ready,options):
                self.graze(a,ids)

    def web_stats(self):
        plants = Counter(b.kind for b in self.plants)
        diets = Counter(diet(a) for a in self.prey)
        n = len(self.prey)
        return dict(start=self.web_start, producers=[plants[k] for k in range(3)],
                    diets=[diets[k] for k in self.diets], meals=[self.flux[k] for k in self.foods],
                    tactics=[self.flux[k] for k in TACTICS], attempts=[self.flux['attempt_'+k] for k in TACTICS],
                    levels=round(sum(a.level for a in self.prey)/n,4) if n else None,
                    traits=[round(sum(getattr(a,k) for a in self.prey)/n,5) for k in TRAITS] if n else [],
                    minerals=round(sum(self.minerals),3), waste=round(sum(self.detritus),3),
                    microbes=round(sum(self.microbes),3), remains=len(self.scraps), grown=self.flux['grown'],
                    filtered=self.flux['filtered'], recycled=round(self.flux['mineralized'],3),
                    mutations=self.flux['mutations'], predator_eaten=self.flux['predator_eaten'])
