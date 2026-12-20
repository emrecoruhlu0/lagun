"""Optional v12 physics for a static, periodic seabed. All units are model units."""
import math
from collections import Counter
from scipy.spatial import cKDTree
from pelagic.volume import offset, dist, xyz
from reef.inheritance import clip
from .balance import Balanced
from .foodweb import tile

RULES=('sight','momentum','contact','respiration','wounds','signals','motor','cycles')


def body(a):
    a.fatigue=a.wound=a.motor=0.
    a.oxygen=1.
    a.hurt_at=-1
    a.vx=float(a.speed*math.cos(a.angle))
    a.vy=float(a.speed*math.sin(a.angle))


def install(p,*,state=None):
    if type(p) is not Balanced or p.balance!=4:
        raise ValueError('Requires Denge 4')
    schema=dict(version=1,rules=list(RULES))
    if state is None:
        p.fork['wild']=schema
        for a in p.prey+[e.child for e in p.eggs]:
            body(a)
        state=dict(counts={},events=[],sound=[],scent=[],intent=[])
    elif p.fork.get('wild')!=schema:
        raise ValueError('Unknown wild rules')
    p.__class__=Wild
    p.physical=Counter(state['counts'])
    p.intent=dict(state['intent'])
    p.incidents=state['events']
    p.next_sound=state['sound']
    p.scent=state['scent']
    p.sun=p.daylight()
    return p


def crossings(x,dx):
    """Interior intersections with the integer grid, in either direction."""
    if dx:
        for i in range(math.floor(min(x,x+dx))+1,math.ceil(max(x,x+dx))):
            yield (i-x)/dx


class Wild(Balanced):
    def export_wild(self):
        return dict(counts=self.physical,events=self.incidents,sound=self.next_sound,
                    scent=self.scent,intent=list(self.intent.items()))

    def lay(self,a,b):
        c=super().lay(a,b)
        body(c)
        return c

    def clear_path(self,x,y,z,dx,dy,dz,margin=.03):
        # Within any one triangle both the ray and the bed are linear.
        # Test all changes of triangle, including diagonals and the map seam.
        for u,v in ((x,dx),(y,dy),(x+y,dx+dy)):
            for f in crossings(u,v):
                if self.floor((x+dx*f)%self.width%self.width,(y+dy*f)%self.height%self.height)<z+f*dz+margin:
                    return False
        return True

    def visible(self,a,b):
        dx,dy,dz=offset(a,b,self.dimensions)
        bearing=(math.atan2(dy,dx)-a.angle+math.pi)%math.tau-math.pi
        if abs(bearing)>math.radians(a.fov)*.5:
            self.physical['blind']+=1
            return False
        light=self.sun*math.exp(-.078*max(a.z,b.z))
        turbidity=min(.38,.018*(self.detritus[tile(a)]+self.detritus[tile(b)]))
        reach=a.sight*(.70+.52*light+.36*a.twilight*(1-light))*(1-turbidity)
        if math.hypot(dx,dy,dz)>reach:
            self.physical['dim']+=1
            return False
        if not self.clear_path(a.x,a.y,a.z,dx,dy,dz):
            self.physical['hidden']+=1
            return False
        return True

    def plan(self,a,items,near):
        seen=[i for i in near if items[i][1] is not a and self.visible(a,items[i][1])]
        return super().plan(a,items,seen)

    def cache_frame_data(self):
        self.incidents=[]
        super().cache_frame_data()
        self.intent={i:[mode,getattr(b,'id',0)] for i,(mode,b) in self.plans.items()}

    def swim(self,a,outs,dt):
        # Relax toward the commanded water-relative velocity. Large bodies
        # retain more momentum, drag increases at high relative speed.
        # Existing five-channel controllers remain compatible. Thrust also
        # gates reflexes on the next tick. A burst steers depth on this tick.
        a.motor=float(clip(outs[1],-1.,1.))
        if a.id in self.pitch:
            self.pitch[a.id]=clip(.84*self.pitch[a.id]+.16*float(outs[2]),-1.,1.)
        drive=min(1.8,abs(a.speed)/max(.1,a.max_speed))
        if a.oxygen<.18 or a.fatigue>.85:
            a.speed*=.46
            drive*=.46
            self.physical['rest']+=1
        effort=drive**2+.25*abs(a.vz)
        supply=.024*(1.-.45*min(1.,a.z/30.))
        a.oxygen=clip(a.oxygen+supply-.026*effort-.006*a.wound)
        a.fatigue=clip(a.fatigue+.027*effort-.012*a.oxygen)
        a.speed*=1.-.22*a.fatigue-.32*a.wound
        a.energy-=.028*effort+.10*a.wound+.08*(1.-a.oxygen)
        if a.wound:
            self.scent.append([float(a.x),float(a.y),float(a.z),.32*a.wound])
            a.wound=max(0.,a.wound-(.008+.017*(drive<.55))*a.oxygen)
        u,v=math.cos(a.angle),math.sin(a.angle)
        rate=1-math.exp(-dt*2.15/max(.45,a.size))
        drag=1/(1+.036*dt*math.hypot(a.vx,a.vy))
        a.vx=float((1-rate)*drag*a.vx+rate*u*a.speed)
        a.vy=float((1-rate)*drag*a.vy+rate*v*a.speed)
        a.speed=math.copysign(math.hypot(a.vx,a.vy),a.vx*u+a.vy*v)
        return dt*a.vx,dt*a.vy

    def environment(self,a):
        target=super().environment(a)
        x,y,z=self.start[a.id]
        dx,dy=dist(a.x-x,self.width),dist(a.y-y,self.height)
        if not self.clear_path(x,y,z,dx,dy,a.z-z,.44):
            # Stop before a ridge instead of tunnelling through its peak.
            a.x,a.y=x,y
            a.vx=a.vy=a.speed=0.
            a.z=self.bound(a,a.z)
            a.vz=a.z-z
            self.physical['ridge_stop']+=1
        return target

    def check_collisions(self):
        living=[a for a in self.prey if a.alive]
        if len(living)<2:
            return
        tree=cKDTree([xyz(a) for a in living],boxsize=self.box)
        shifts=[[0.,0.,0.] for a in living]
        for i,j in sorted(tree.query_pairs(.84*max(a.size for a in living))):
            a,b=living[i],living[j]
            vector=offset(a,b,self.dimensions)
            d=math.hypot(*vector)
            overlap=.42*(a.size+b.size)-d
            if overlap<=0:
                continue
            normal=[x/d for x in vector] if d else [1. if a.id<b.id else -1.,0.,0.]
            weight=b.size**3/(a.size**3+b.size**3)
            for k,v in enumerate(normal):
                shifts[i][k]-=.65*weight*overlap*v
                shifts[j][k]+=.65*(1-weight)*overlap*v
            self.physical['contacts']+=1
        for a,delta in zip(living,shifts):
            if any(delta):
                scale=.38/max(.38,math.hypot(*delta))
                dx,dy,dz=(scale*v for v in delta)
                if self.clear_path(a.x,a.y,a.z,dx,dy,dz,.44):
                    a.x=(a.x+dx)%self.width
                    a.y=(a.y+dy)%self.height
                    a.z=self.bound(a,a.z+dz)

    def in_reach(self,a,b,reach):
        # Closest simultaneous approach, not the intersection of two trails.
        x,y,z=self.start[a.id]
        u,v,w=self.start[b.id]
        r=(dist(u-x,self.width),dist(v-y,self.height),w-z)
        s=(dist(a.x-x,self.width),dist(a.y-y,self.height),a.z-z)
        t=(dist(b.x-u,self.width),dist(b.y-v,self.height),b.z-w)
        velocity=[j-i for i,j in zip(s,t)]
        f=clip(-sum(i*j for i,j in zip(r,velocity))/max(1e-15,sum(i*i for i in velocity)))
        gap=[i+f*j for i,j in zip(r,velocity)]
        if math.hypot(*gap)>reach:
            return False
        if not self.clear_path(x+f*s[0],y+f*s[1],z+f*s[2],*gap):
            return False
        if math.hypot(*offset(a,b,self.dimensions))>reach:
            self.physical['swept']+=1
        return True

    def signal(self,a,b,score):
        # Retain full sensory contrast even when the swimmer resists the turn.
        old=a.angle
        super().signal(a,b,score)
        reflex=.64+.28*a.motor
        a.angle=(old+reflex*((a.angle-old+math.pi)%math.tau-math.pi))%math.tau
        self.pitch[a.id]*=reflex

    def strike(self,b,group):
        used=super().strike(b,group)
        if used and not b.alive:
            self.incidents.append(['kill',b.id,sorted(used),*xyz(b),float(b.angle),float(b.size),b.form])
        if used and b.alive:
            # Only a committed strike within reach can cause a glancing injury.
            power=max(a.fang for a,_ in group if a.id in used)
            if self.web_rng.random()<.12+.36*power:
                b.wound=clip(b.wound+.18+.24*power)
                b.hurt_at=self.step
                self.incidents.append(['wound',b.id,sorted(used),round(b.wound,4)])
                self.physical['wounds']+=1
        return used

    def add_sound(self,x,y,intensity):
        self.next_sound.append([float(x),float(y),float(self.listener.z),float(intensity),self.listener.id])

    def get_sound_level(self,x,y):
        import config
        return min(1.,math.fsum(power*max(0.,1-math.hypot(
            dist(sx-x,self.width),dist(sy-y,self.height),sz-self.listener.z)/config.SOUND_RANGE)
            for sx,sy,sz,power,ident in self.sounds if ident!=self.listener.id))

    def add_pheromone(self,x,y,intensity):
        self.scent.append([float(x),float(y),float(self.listener.z),float(intensity)])

    def update_pheromones(self):
        self.sounds,self.next_sound=self.next_sound,[]
        self.odor={}
        kept=[]
        scale=self.tide()*.0016
        for x,y,z,power in self.scent:
            _,dx,dy=self.atlas.cells[int(y)*self.width+int(x)]
            x,y=(x+dx*scale)%self.width,(y+dy*scale)%self.height
            z=min(z,self.floor(x,y)-.45)
            power*=.89
            if power>.008:
                kept.append([x,y,z,power])
                key=(int(x/2),int(y/2),int(z/2))
                self.odor[key]=min(1.,self.odor.get(key,0.)+power)
        self.scent=kept

    def daylight(self):
        # The three clocks lose phase gradually. No geometry changes.
        return .5+.5*math.cos(math.tau*self.step/601)

    def tide(self):
        return self.lab.cfg.currents*(.76+.47*math.cos(math.tau*self.step/239))

    @property
    def abundance(self):
        return .55+.45*math.cos(math.tau*self.step/443)
