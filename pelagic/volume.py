"""Z is depth, positive downwards. Only the two horizontal axes wrap."""
import math
import random
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import config
from reef.ocean import Sea, W, H, DETAIL
from reef.niches import is_attached
from reef.inheritance import clip
from reef.model import ADULT, WINDOW, chance

D = 30
TRAITS = ('buoyancy', 'dive', 'twilight', 'thermal', 'migration', 'baric')
BOX = (W, H, 4*D)


def seabed(atlas):
    heights = atlas.relief[1::DETAIL, 1::DETAIL].astype(float)
    heights = gaussian_filter(heights, 1.4, mode='wrap')
    heights = (heights-heights.min()) / np.ptp(heights)
    return np.rint(100*(D-23*heights)).astype(int).tolist()


def day(t):
    return .5+.5*math.cos(math.tau*t/600)


def xyz(a):
    return float(a.x), float(a.y), a.z


def dist(dx, span):
    if dx > span/2:
        return dx-span
    if dx < -span/2:
        return dx+span
    return dx


def offset(a,b,dims=(W,H)):
    # dist() written out. These two run hundreds of thousands of times per run.
    w,h = dims
    x = b.x-a.x
    if x > w/2:
        x -= w
    elif x < -w/2:
        x += w
    y = b.y-a.y
    if y > h/2:
        y -= h
    elif y < -h/2:
        y += h
    return x,y,b.z-a.z


def squared(a,b,dims=(W,H)):
    w,h = dims
    x = b.x-a.x
    if x > w/2:
        x -= w
    elif x < -w/2:
        x += w
    y = b.y-a.y
    if y > h/2:
        y -= h
    elif y < -h/2:
        y += h
    z = b.z-a.z
    return x*x+y*y+z*z


def encounters(ready,radius,dimensions,reachable=None):
    # The first compatible neighbour in shuffled order wins, including across seams.
    # Mark rather than remove entries so the tree never changes list indices.
    n=len(ready)
    pts=np.array([xyz(a) for a in ready]).reshape(-1,3)
    tree=cKDTree(pts,boxsize=(*dimensions,4*D)) if n>=128 else None
    taken=bytearray(n)
    for i in range(n-1,0,-1):
        if taken[i]:
            continue
        a=ready[i]
        indices=(tree.query_ball_point(pts[i],radius+1.e-9,return_sorted=True)
                 if tree is not None else range(i))
        for j in indices:
            if j>=i:
                break
            if taken[j]:
                continue
            b=ready[j]
            if a.kin.isdisjoint(b.kin) and squared(a,b,dimensions)<=radius*radius:
                if reachable is not None and not reachable(a,b):
                    continue
                taken[j]=1
                yield a,b
                break


class Volume(Sea):
    box = BOX

    # One plant can be consumed per tick, within a swept feeding radius.
    def floor(self,x,y):
        # Match the diagonal of the two rendered triangles in every square.
        i,j = int(x),int(y)
        u,v = float(x-i),float(y-j)
        row,nxt = self.bed[j],self.bed[(j+1)%self.height]
        right = (i+1)%self.width
        b,c = row[right],nxt[i]
        if u+v<=1:
            return (row[i]*(1-u-v)+b*u+c*v)*.01
        return (nxt[right]*(u+v-1)+b*(1-v)+c*(1-u))*.01

    def bound(self,a,z):
        return clip(float(z),.45,self.floor(a.x,a.y)-.45)

    def anchor(self,p):
        # Stable food depths. Attached film near the floor, plankton in the lit zone.
        f = float((p.x*7.231+p.y*8.817)%1)
        depth = self.floor(p.x,p.y)
        if is_attached(self.atlas,p.x,p.y):
            p.z = depth-.6-1.35*f
        else:
            p.z = 1.+min(depth-2.,7.)*f**1.5

    def update_plants(self):
        old = len(self.plants)
        super().update_plants()
        for p in self.plants[old:]:
            self.anchor(p)
        for s in self.scraps:
            s.z = self.bound(s,s.z+.19)

    def leave_food(self,a,taken=0):
        n = len(self.scraps)
        super().leave_food(a,taken)
        if len(self.scraps)>n:
            self.scraps[-1].z = a.z

    def update_pheromones(self):
        self.odor = {k:v*.98 for k,v in self.odor.items() if v>.001}
        self.sounds = []

    def cast_rays(self,a,*args):
        self.listener = a
        return a.vision

    def add_pheromone(self,x,y,intensity):
        key = (int(x/2),int(y/2),int(self.listener.z/2))
        self.odor[key] = min(1.,self.odor.get(key,0)+intensity)

    def get_pheromone_level(self,x,y):
        return self.odor.get((int(x/2),int(y/2),int(self.listener.z/2)),0.)

    def add_sound(self,x,y,intensity):
        self.sounds.append((x,y,self.listener.z,intensity))

    def get_sound_level(self,x,y):
        value = 0.
        for sx,sy,sz,power in self.sounds:
            d = math.hypot(dist(sx-x,self.width),dist(sy-y,self.height),sz-self.listener.z)
            value += power*max(0.,1-d/config.SOUND_RANGE)
        return value

    def shoal(self,tree,pts):
        if not self.settings.flocking:
            return
        pairs = tree.query_pairs(5.,output_type='ndarray')
        if not pairs.size:
            return
        i,j = np.vstack((pairs,pairs[:,::-1])).T
        delta = pts[j]-pts[i]
        delta -= np.rint(delta/self.box)*self.box
        d2 = np.einsum('ij,ij->i',delta,delta)
        w = .18-2.5*np.maximum(0.,2.25-d2)
        angles = np.asarray([a.angle for a in self.prey])
        align = np.stack([np.cos(angles),np.sin(angles),[a.vz for a in self.prey]],axis=1)
        turns = np.zeros_like(pts)
        np.add.at(turns,i,align[j]+w[:,None]*delta)
        bias = (np.arctan2(turns[:,1],turns[:,0])-angles+math.pi)%math.tau-math.pi
        for k in np.unique(i):
            a = self.prey[k]
            a.angle = (a.angle+clip(float(bias[k]),-.45,.45)*a.genes.social)%math.tau
            self.school[a.id] = .15*a.genes.social*clip(float(turns[k,2]),-1.,1.)

    def cache_frame_data(self):
        self.sun = self.daylight() if hasattr(self,'daylight') else day(self.step)
        self.start = {a.id:xyz(a) for a in self.prey}
        self.pitch,self.school = {},{}
        where = [xyz(p) for p in self.plants]
        self.plant_index = cKDTree(np.array(where).reshape(-1,3),boxsize=self.box)
        if not self.prey:
            return
        pts = np.array(list(self.start.values()))
        self.shoal(cKDTree(pts,boxsize=self.box),pts)
        ranges = [float(a.sight)*(.70+.52*self.sun*math.exp(-a.z*.078)+
                                   .36*a.twilight*(1-self.sun*math.exp(-a.z*.078)))
                  for a in self.prey]
        search = getattr(self,'vision_candidates',None)
        seen = (search(self,pts,ranges) if search is not None else
                self.plant_index.query_ball_point(pts,ranges,return_sorted=True))
        obstructed = hasattr(self,'visible')
        ignored = getattr(self,'ignored',None) if getattr(self,'aversions',None) else None
        w,h = self.dimensions
        for a,ids,reach in zip(self.prey,seen,ranges):
            n = a.rays
            rays = [0.]*n
            best = reach
            if a.genes.meat<=.8:
                x,y,z = xyz(a)
                heading,fov,rise = float(a.angle),math.radians(a.fov),None
                for i in ids:
                    if obstructed and not self.visible(a,self.plants[i]):
                        continue
                    if ignored is not None and ignored(a,self.plants[i]):
                        continue
                    px,py,pz = where[i]
                    dx,dy,dz = dist(px-x,w),dist(py-y,h),pz-z
                    angle = (math.atan2(dy,dx)-heading+math.pi)%math.tau-math.pi
                    k = math.floor((angle/fov+.5)*n)
                    if 0<=k<n:
                        d = math.hypot(dx,dy,dz)
                        signal = 1-d/reach
                        if signal>rays[k]:
                            rays[k] = signal
                        if d<best:
                            best,rise = d,dz
                if rise is not None:
                    self.pitch[a.id] = clip(rise*.75,-1,1)
            a.vision = np.array(rays)
            if self.scraps and a.gut<=5 and a.energy<=115 and a.genes.meat>=.2:
                best = 36
                for s in self.scraps:
                    d = squared(a,s,self.dimensions)
                    if d<best and (not hasattr(self,'visible') or self.visible(a,s)):
                        best,target = d,s
                if best<36:
                    x,y,z = offset(a,target,self.dimensions)
                    turn = (math.atan2(y,x)-a.angle+math.pi)%math.tau-math.pi
                    a.angle += .24*a.genes.meat*turn
                    if a.id not in self.pitch:
                        self.pitch[a.id] = clip(z*.6,-1,1)

    def update(self):
        if getattr(self,'brain_mode','plain') not in ('reward','modulate','consolidate','regions'):
            return super().update()
        from ufuk.spikes import settle
        before = {a.id: float(a.energy) for a in self.prey}
        super().update()
        settle(self,before)

    def environment(self,a):
        optimum = super().environment(a)
        if getattr(self,'brain_mode','plain') in ('cost','inherit'):
            from ufuk.memory import charge
            charge(self,a)
        elif hasattr(a.brain,'cell'):
            a.energy -= a.brain.cell.cost
            self.tally['spikes'] += a.brain.cell.count
        floor = self.floor(a.x,a.y)
        # Blend passive buoyancy, active search, diel migration and local upwelling.
        hot = self.habitat(a)==5
        preferred = (1-a.buoyancy)*(floor-2)+1 + (self.sun-.5)*a.migration*9
        rest = clip(.14*(preferred-a.z),-1.,1.)
        urge = self.pitch.get(a.id,rest)
        if a.gut>19*a.size:
            urge = rest
        vx = (.18+.64*a.dive)*urge+self.school.get(a.id,0.)
        if hot:
            vx -= .15*self.tide()
        vz = .55*a.vz+.45*vx
        z = clip(a.z+vz,.45,floor-.45)
        a.vz = float(z-a.z)
        a.z = z
        # Dimensionless thermal optimum and pressure. Light sensitivity has an upkeep.
        heat = clip(.93-z/35+(.36*z/floor if hot else 0)+.08*(self.sun-.5))
        a.energy -= (.14*a.vz**2+.065*(heat-a.thermal)**2+.09*(z/D-a.baric)**2
                     +.018*a.twilight**2+.014*a.dive**2)
        return optimum

    def food_distance_sq(self,a,p):
        x,y,z = self.start[a.id]
        dx,dy,dz = dist(a.x-x,self.width),dist(a.y-y,self.height),a.z-z
        px,py,pz = dist(p.x-x,self.width),dist(p.y-y,self.height),p.z-z
        t = clip((dx*px+dy*py+dz*pz)/max(1e-15,dx*dx+dy*dy+dz*dz))
        return (px-t*dx)**2+(py-t*dy)**2+(pz-t*dz)**2

    def feed(self,feeders):
        random.shuffle(feeders)
        if not feeders:
            return
        # A ball around the old position with radius travel+reach contains the capsule.
        ready = [a for a in feeders if a.alive and a.gut<=19*a.size]
        if not ready:
            return
        centers,radii = [],[]
        for a in ready:
            x,y,z = self.start[a.id]
            centers.append((x,y,z))
            travel = math.hypot(dist(a.x-x,self.width),dist(a.y-y,self.height),a.z-z)
            radii.append(travel+1.55*min(1.,a.size))
        candidates = self.plant_index.query_ball_point(centers,radii,return_sorted=True)
        for a,ids in zip(ready,candidates):
            if a.genes.meat>.1 and a.energy<145:
                for s in self.scraps:
                    if s.amount>=1 and squared(a,s,self.dimensions)<=a.size**2:
                        self.consume(a,2,s.amount*a.genes.meat)
                        s.amount = 0.
                        self.tally['scavenged'] += 1
                        break
            if a.genes.meat>.8 or a.gut>19*a.size:
                continue
            for i in ids:
                p = self.plants[i]
                if p.alive and self.food_distance_sq(a,p)<=(1.55*min(1.,a.size))**2:
                    if self.bite(a,p,config.PLANT_ENERGY_VALUE*(1-.85*a.genes.meat)):
                        p.alive = False
                        self.tally['grazed'] += 1
                        break
        self.scraps = [s for s in self.scraps if s.amount>=1]

    def lay(self,a,b):
        c = super().lay(a,b)
        if getattr(self,'brain_mode','plain')!='plain':
            from ufuk.memory import newborn
            newborn(self,c,a,b)
        elif hasattr(self,'rounds'):
            c.brain.rounds = self.rounds
        c.z = self.bound(c,.5*(a.z+b.z))
        c.vz = 0.
        for k in TRAITS:
            v = getattr(random.choice((a,b)),k)
            if random.random()<c.mutation_rate:
                v = clip(random.gauss(v,.14))
            setattr(c,k,v)
        if self.lab.archive is not None:
            self.lab.archive[c.id]['water'] = [getattr(c,k) for k in TRAITS]
        return c

    def manage_population(self):
        self.plants = [p for p in self.plants if p.alive]
        self.prey = [a for a in self.prey if a.alive]
        for a in self.prey:
            while a.intake and a.intake[0][0] <= self.step - WINDOW:
                a.intake.popleft()
        pending = []
        for egg in self.eggs:
            if egg.due > self.step:
                pending.append(egg)
                continue
            c = egg.child
            self.prey.append(c)
            self.tally[f"hatch{self.habitat(c)}"] += 1
            self.births[0] += 1
            self.peak[0] = max(self.peak[0], c.generation)
            self.ancestors[c.id] = c.parent, c.second_parent
            if c.contact_depth:
                self.lab.hatch[int(c.eco >= .5)] += 1
        self.eggs = pending
        count = len(self.prey) + len(pending)
        if count >= self.limit:
            self.tally['cap_steps'] += 1
            return

        threshold = 118 + 145*(count/self.limit)**2
        ready = [a for a in self.prey if a.age >= ADULT and a.energy >= threshold
                 and self.step >= a.spawn_after]
        random.shuffle(ready)
        reach=getattr(self,'breeding_access',None)
        for a,b in encounters(ready,self.lab.cfg.radius,self.dimensions,reach):
            accepted = random.random() < chance(a, b, self.lab.cfg.mode)
            if self.lab.in_contact:
                self.lab.record_attempt(a, b, accepted)
            if accepted:
                self.lay(a, b)
                count += 1
            else:
                a.spawn_after = b.spawn_after = self.step + 7
                self.tally['rejected'] += 1
            if count>=self.limit:
                break
