"""One continuous, seam-safe seafloor. No tile library or repeated map fragments."""
from functools import lru_cache
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from reef.ocean import DETAIL, FERTILITY, TARGET, HABITATS, binary

W,H = 300,180
SEED = 53127
LANDMARKS = [
    ('Kırık Kaldera',50,42), ('İğne Geçidi',108,34),
    ('Yelpaze Deltası',199,42), ('Ak Sahanlık',262,45),
    ('Gölge Kanyonu',119,105), ('Hilal Resifi',52,136),
    ('Kara Bacalar',189,123), ('Dağınık Adalar',260,135)]
VENTS = [(40,45,4),(58,30,3),(114,39,3),(106,108,4),
         (179,119,4),(185,123,3),(187,130,3),(196,118,5),(203,128,3),
         (251,122,3),(277,147,4),(237,69,3),(23,92,2)]


def short(x,w):
    return (x+.5*w)%w-.5*w


class Basin:
    def __init__(self,contrast):
        rng = np.random.default_rng(SEED)
        yy,xx = np.mgrid[0:H,0:W]+.5

        def field(scale):
            v=gaussian_filter(rng.standard_normal((H,W)),scale,mode='wrap')
            return (v-v.mean())/v.std()

        u=xx+2.8*field(12)+.82*field(4)
        v=yy+2.8*field(11)+.96*field(4)
        z=.23*field(23)+.115*field(8)+.05*field(2.1)

        def dome(cx,cy,rx,ry,angle=0.,order=2):
            dx,dy=short(u-cx,W),short(v-cy,H)
            c,s=np.cos(angle),np.sin(angle)
            return np.exp(-np.abs((dx*c+dy*s)/rx)**order-np.abs((dy*c-dx*s)/ry)**order)

        def trough(path):
            # A continuous spine with a different local width at each control point.
            d=np.full_like(xx,1e6)
            for (x,y,r),(x1,y1,r1) in zip(path,path[1:]):
                dx,dy=short(u-x,W),short(v-y,H)
                a,b=x1-x,y1-y
                t=np.clip((dx*a+dy*b)/(a*a+b*b),0,1)
                d=np.minimum(d,((dx-t*a)**2+(dy-t*b)**2)/(r+t*(r1-r))**2)
            return np.exp(-d)

        def ring(cx,cy,rx,ry,thick):
            x,y=short(u-cx,W)/rx,short(v-cy,H)/ry
            return np.exp(-((np.hypot(x,y)-1)/thick)**2)

        # Broken volcanic rim enclosing a bowl, open on its eastern flank.
        z+=1.21*ring(50,42,27,24,.21)*(1-.97*dome(73,48,12,13))
        z-=.8*dome(50,42,17,14)
        z+=.92*dome(38,42,4,6)
        # Isolated spires and a strait separating two banks.
        z+=.64*dome(105,34,24,28,.35)
        z-=.88*trough([(95,3,7),(115,23,4),(108,34,3),(97,52,6),(115,70,9)])
        for _ in range(12):
            z+=rng.uniform(.41,.83)*dome(rng.uniform(85,128),rng.uniform(14,57),
                                        rng.uniform(1.5,4.1),rng.uniform(2.,6.),rng.uniform(0,3))
        # A branching delta converges toward a submerged central channel.
        z+=.76*dome(188,39,47,31,-.27)
        for path in [[(144,8,4),(161,22,3),(184,33,4),(198,42,5)],
                     [(180,4,3),(176,19,2.8),(184,33,4)],
                     [(225,7,3),(209,15,2),(196,30,2.6),(198,42,5)],
                     [(221,52,2),(212,43,3),(198,42,5)]]:
            z-=.73*trough(path)
        z+=.97*dome(261,43,25,30,-.7,4)-.37*dome(267,37,21,6,-.54)
        z+=.7*trough([(147,57,9),(141,83,7),(126,113,11),(95,137,9)])
        z-=1.12*trough([(198,42,5),(175,64,9),(157,69,5),(139,99,6),(119,105,4),
                         (104,127,5),(109,151,8),(92,167,6)])
        z-=.56*trough([(119,105,5),(91,98,4),(78,77,3),(47,86,10)])
        z+=1.14*ring(52,136,35,22,.21)*(1-dome(75,122,33,20))
        z+=.4*dome(49,138,22,8,.36)
        z-=.72*dome(187,124,31,21,.16)
        z+=.68*trough([(161,112,3),(184,123,5),(205,123,3),(220,151,7)])
        for _ in range(24):
            x,y=rng.uniform(224,295),rng.uniform(97,169)
            z+=rng.uniform(.39,1.02)*dome(x,y,rng.uniform(2,9),rng.uniform(3,12),rng.uniform(-2,2))
        for _ in range(140):
            z+=rng.uniform(-.25,.29)*dome(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(2,9),
                                          rng.uniform(1,5),rng.uniform(-2,2))

        # Sub-cell detail, sampled at the same pixel centers as the inherited renderer.
        gy,gx=np.mgrid[:H*DETAIL,:W*DETAIL]
        raw=map_coordinates(z,[(gy+.5)/DETAIL-.5,(gx+.5)/DETAIL-.5],order=3,mode='grid-wrap')
        raw+=.021*gaussian_filter(rng.standard_normal(raw.shape),.76,mode='wrap')
        lo,hi=np.quantile(raw,[.001,.999])
        self.relief=np.clip(np.rint(255*(raw-lo)/(hi-lo)),0,255).astype('u1')
        height=self.relief[1::DETAIL,1::DETAIL].astype(float)
        self.levels=np.quantile(height,[.17,.44,.71,.90]).tolist()
        zone=np.searchsorted(self.levels,height,side='right').astype('u1')
        self.vents=VENTS
        for x,y,r in self.vents:
            zone[short(xx-x,W)**2+short(yy-y,H)**2<=r*r]=5
        self.zone=zone
        self.area=np.bincount(zone.ravel(),minlength=6).tolist()
        self.targets=(.5+contrast*(TARGET-.5)).tolist()
        self.cumulative=FERTILITY[zone].ravel().cumsum().tolist()
        # Water follows local terrain and a broad non-repeating stream function.
        potential=height+18*field(16)
        du=np.roll(potential,-2,1)-np.roll(potential,2,1)
        dv=np.roll(potential,-2,0)-np.roll(potential,2,0)
        norm=np.sqrt(du*du+dv*dv+24**2)
        scale=np.choose(zone,[1.,1.,.57,.44,.72,.92])*101/norm
        self.flow=np.rint(np.stack([-dv*scale,du*scale],axis=-1)).astype('i1')
        self.cells=list(zip(zone.ravel().tolist(),*self.flow.reshape(-1,2).T.tolist()))

    def public(self,cfg):
        return dict(w=W,h=H,detail=DETAIL,name='Ufuk Denizi',labels=HABITATS,
                    area=self.area,vents=self.vents,levels=self.levels,targets=self.targets,
                    zone=binary(self.zone),relief=binary(self.relief),flow=binary(self.flow),
                    landmarks=LANDMARKS)


@lru_cache(maxsize=2)
def basin(contrast):
    return Basin(contrast)

