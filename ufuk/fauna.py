"""A second experiment starting with A's 66,000 checkpoint. No new mate barrier."""
from collections import Counter
from statistics import fmean
import random
import hashlib
from pelagic.volume import Volume
from reef.niches import is_attached
from .world import END,load,path

FINISH=END+3000
# Body -> speed scale, fixed cost, effort, bottom food return, plankton return.
MORPHS=((1.21,.074,.024,.86,1.19),(.88,.030,.014,1.32,.80),
        (1.04,.040,.020,1.07,.96),(.76,.012,.010,.94,1.06))


class Fauna(Volume):
    def lay(self,a,b):
        child=super().lay(a,b)
        rng=self.extra_rng
        child.form=rng.choice((a.form,b.form))
        if rng.random()<.025:
            child.form=(child.form+rng.randrange(1,4))%4
            self.counters['morph_changes']+=1
        return child

    @staticmethod
    def digest(a):
        # Called after growth sets the size-adjusted speed each tick.
        Volume.digest(a)
        a.max_speed*=MORPHS[a.form][0]

    def bite(self,a,plant,base):
        scale=MORPHS[a.form][3 if is_attached(self.atlas,plant.x,plant.y) else 4]
        return super().bite(a,plant,base*scale)

    def environment(self,a):
        target=super().environment(a)
        _,base,effort,_,_=MORPHS[a.form]
        a.energy-=base+effort*a.speed**2
        if a.form==2:
            # Anguilliform swimmers incur less drag near the bottom.
            if self.floor(a.x,a.y)-a.z<3:
                a.energy+=.025
        return target


def install(p):
    p.__class__=Fauna
    p.arm='A'  # reuse the A envelope. The fork identifies this distinct branch.
    return p


def begin():
    raw=path('A',END).read_bytes()
    r=load(raw)
    p=install(r.w.pools[0])
    assert p.step==END and not r.monitor.active
    p.extra_rng=random.Random(27851)
    living=p.prey+[e.child for e in p.eggs]
    order=list(range(len(living)))
    p.extra_rng.shuffle(order)
    for index,a in zip(order,living):
        a.form=index%4
    p.counters=Counter()
    p.fork.update(arm='V',step=END,digest=hashlib.sha256(raw).hexdigest(),
                  pop=len(p.prey),eggs=len(p.eggs),plants=len(p.plants),serial=r.w.serial,
                  births=p.births[0],gen=p.peak[0],tally=dict(p.tally),
                  episodes=r.monitor.episodes,counters={})
    return r


def decorate(p,f,meta):
    for a in p.prey+[e.child for e in p.eggs]:
        if len(meta[a.id])==12:
            meta[a.id].append(a.form)
    groups=[[a for a in p.prey if a.form==k] for k in range(4)]
    f['m'].update(forms=[len(g) for g in groups],
                  formDepth=[round(fmean(a.z for a in g),3) if g else None for g in groups],
                  mutations=p.counters['morph_changes'])


if __name__=='__main__':
    from .trials import simulate
    simulate(('V',END,FINISH))
