"""Sabit Boğazlar Denizi. Only the fork created by start_survey uses this atlas."""
from functools import lru_cache
from hashlib import sha256

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from reef.ocean import DETAIL, FERTILITY, TARGET
from .geography import Basin, W, H, SEED, short

ORIGINAL = 'ufuk'
STRAITS = 'straits-v1'
LANDMARKS = [
    ('Saklı Koy', 43, 46), ('Sedef Boğazı', 81, 49),
    ('Çatal Fiyort', 135, 39), ('Yitik Adalar', 210, 36),
    ('Mavi Çukur', 260, 54), ('Kelp Bahçesi', 47, 126),
    ('Ayna Terasları', 94, 133), ('Yarık Vadisi', 152, 104),
    ('İnci Lagünü', 230, 133), ('Kükürt Bacaları', 181, 143),
    ('Kum Dilleri', 282, 115), ('Dış Resif', 24, 76),
]
VENTS = [(176,136,3),(180,143,3),(188,147,2),(168,127,2),
         (251,64,2),(110,81,2),(219,29,2),(61,156,2)]


class Straits(Basin):
    landmarks = LANDMARKS

    def __init__(self, contrast):
        rng = np.random.default_rng([SEED, 100000, 1])
        yy, xx = np.mgrid[0:H, 0:W] + .5

        def noise(radius):
            a = gaussian_filter(rng.standard_normal((H,W)), radius, mode='wrap')
            return (a-a.mean()) / a.std()

        # Independent coordinate deformations give each shore a different outline.
        u = xx + 2.1*noise(8) + .67*noise(2.5)
        v = yy + 2.3*noise(9) + .72*noise(2.2)
        def ellipse(x,y,rx,ry,angle=0):
            a,b = short(u-x,W),short(v-y,H)
            c,s = np.cos(angle),np.sin(angle)
            return np.hypot((a*c+b*s)/rx, (b*c-a*s)/ry)

        def hill(*args):
            return np.exp(-ellipse(*args)**2)

        def spine(*points):
            d = np.full((H,W),np.inf)
            for (x,y,w),(x1,y1,w1) in zip(points,points[1:]):
                dx,dy = short(u-x,W),short(v-y,H)
                a,b = x1-x,y1-y
                f = np.clip((a*dx+b*dy)/(a*a+b*b),0,1)
                d = np.minimum(d, ((dx-a*f)**2+(dy-b*f)**2)/(w+f*(w1-w))**2)
            return np.exp(-d)

        # Work in simulated depth units before quantization.
        depth = 18 + 2.4*noise(20) + 1.5*noise(6) + .48*noise(1.45)
        west = ellipse(43,46,39,34,.16)
        gate = spine((63,46,6),(82,49,4),(98,41,6))
        depth -= 21*np.exp(-((west-1)/.26)**2)*(1-gate)
        depth += 7*hill(43,46,24,19)+5*gate
        depth -= 8*hill(28,36,9,12)
        # A re-entrant coastline with three unequal, flooded arms.
        depth -= 16*hill(132,30,43,48,-.28)
        fjord = np.maximum.reduce([
            spine((151,83,8),(136,53,5),(135,38,4),(126,21,2.6),(130,7,2)),
            spine((135,39,4),(148,30,3),(160,10,2.2)),
            spine((133,39,4),(118,45,3),(107,32,2))])
        depth += 17*fjord
        # An asymmetric chain of submerged islands and an offshore sinkhole.
        for i in range(20):
            x = rng.uniform(176,244)
            y = 38+14*np.sin((x-173)/13)+rng.normal(0,7)
            depth -= rng.uniform(7,17)*hill(x,y,rng.uniform(2,6),rng.uniform(3,11),rng.uniform(-1,1))
        eye = ellipse(260,54,23,18,-.63)
        depth += 15*np.exp(-eye**3)-11*np.exp(-((eye-1.15)/.28)**2)*(1-hill(246,40,14,11))
        # A coastal forest, terraces on one flank and the connecting trench.
        forest = hill(47,126,35,23,-.4)
        depth -= 8*forest
        terrace = ellipse(88,134,38,45,-.35)
        for r in (.45,.74,1.04,1.31):
            depth -= 3.4/(1+np.exp(np.clip((terrace-r)*48,-70,70)))
        trench = spine(
            (165,181,6),(172,145,7),(152,104,5),(168,82,7),(200,78,4),(222,65,2))
        depth += 12*trench+6*spine((153,105,4),(127,108,4),(109,90,2))
        depth -= 8*spine((195,167,5),(181,142,3),(162,109,5),(184,99,2))
        lagoon = ellipse(230,133,39,29,-.27)
        opening = np.maximum(hill(201,118,9,9),hill(266,131,6,7))
        depth -= 19*np.exp(-((lagoon-1)/.22)**2)*(1-opening)
        depth -= 7*hill(227,133,28,21)
        depth += 5*hill(241,129,13,10)
        for i in range(6):
            depth -= (4+i*.8)*hill(271+i*5,98+i*5,15-i,2+i*.2,-.64)
        for x,y,r in VENTS:
            depth -= 6*hill(x,y,r*.7,r*.9)
        depth = np.clip(gaussian_filter(depth,.83,mode='wrap'),2.8,30.)
        self.bed = np.rint(depth*100).astype(int).tolist()
        height = (30-depth)*(255/27.2)
        gy,gx = np.mgrid[:H*DETAIL,:W*DETAIL]
        raw = map_coordinates(height,[(gy+.5)/DETAIL-.5,(gx+.5)/DETAIL-.5],
                              order=3,mode='grid-wrap')
        self.relief = np.clip(np.rint(raw),0,255).astype('u1')
        self.levels = [(30-z)*255/27.2 for z in (23,16,11,6)]
        zone = np.searchsorted(self.levels,height,side='right').astype('u1')
        zone[(forest>.28)&(depth>=6)&(depth<19)] = 2
        self.vents = VENTS
        for x,y,r in VENTS:
            zone[short(xx-x,W)**2+short(yy-y,H)**2<=r*r] = 5
        self.zone = zone
        self.area = np.bincount(zone.ravel(),minlength=6).tolist()
        self.targets = (.5+contrast*(TARGET-.5)).tolist()
        # Redistribute recruitment opportunities, without raising either capacity.
        nursery = 1 + .84*forest + .53*hill(226,134,23,12) - .55*trench
        self.cumulative = (FERTILITY[zone]*nursery).ravel().cumsum().tolist()
        # Permanent current corridors follow the contours. No moving terrain.
        potential = gaussian_filter(height,1.8,mode='wrap')+13*noise(14)
        dx = np.roll(potential,-1,1)-np.roll(potential,1,1)
        dy = np.roll(potential,-1,0)-np.roll(potential,1,0)
        power = (70+37*gate+26*trench-35*forest)/np.sqrt(dx**2+dy**2+14**2)
        self.flow = np.rint(np.stack([-dy*power,dx*power],axis=-1)).astype('i1')
        self.cells = list(zip(zone.ravel().tolist(),*self.flow.reshape(-1,2).T.tolist()))

    def public(self,cfg):
        return dict(super().public(cfg),name='Boğazlar Denizi',landmarks=LANDMARKS,
                    geography=STRAITS)


@lru_cache(maxsize=2)
def straits(contrast):
    return Straits(contrast)


def start_survey(r, geography):
    """Branch once. Preserve adult and embryo identities, networks and relative depth."""
    from .world import pack
    from .foodweb import producer
    p, = r.w.pools
    if (geography not in (ORIGINAL,STRAITS) or not hasattr(p,'web_rng')
            or p.step!=100000 or 'survey' in p.fork):
        raise ValueError('Expected the original 100000 food web checkpoint')
    source = sha256(pack(r)).hexdigest()
    if source!='f4125bd3784b788189e1e71244cce42ae7631a7c86b016820e0a25eb8e61a34c':
        raise ValueError('Wrong 100000 founder state')
    if geography==STRAITS:
        items = p.prey+[e.child for e in p.eggs]+p.scraps
        fractions = [(a.z-.45)/(p.floor(a.x,a.y)-.90) for a in items]
        p.atlas = straits(r.w.cfg.contrast)
        p.bed = [row[:] for row in p.atlas.bed]
        for a,part in zip(items,fractions,strict=True):
            a.z = p.bound(a,.45+part*(p.floor(a.x,a.y)-.90))
        for b in p.plants:
            p.anchor(b)
            b.kind = producer(p,b)
    p.fork['survey'] = dict(geography=geography,at=p.step,source=source)
    return r


def scalar_types(p):
    # JSON loses the type of scalar entries inside arrays. Summation of mixed
    # numpy/Python data can round differently after loading a checkpoint.
    def marked(seq):
        return [j for j,v in enumerate(seq) if isinstance(v,np.float64)]
    return dict(minerals=marked(p.minerals),detritus=marked(p.detritus),
                microbes=marked(p.microbes),scraps=marked(s.amount for s in p.scraps),
                receipts=[[a.id,ids] for a in p.prey+[e.child for e in p.eggs]
                          if (ids:=marked(a.receipts))])


def restore_types(p,types):
    for key in ('minerals','detritus','microbes'):
        seq = getattr(p,key)
        for j in types[key]:
            seq[j] = np.float64(seq[j])
    for j in types['scraps']:
        s = p.scraps[j]
        s.amount = np.float64(s.amount)
    lookup = {a.id:a for a in p.prey+[e.child for e in p.eggs]}
    for key,indices in types['receipts']:
        seq = lookup[key].receipts
        for j in indices:
            seq[j] = np.float64(seq[j])
