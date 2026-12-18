"""Cumulative mobile food experiments. Stage 0 remains in web2."""
import math

import numpy as np
from pelagic.volume import day, squared
from scipy.ndimage import maximum_filter, minimum_filter

from .web2 import Small, Web2, install as populate

# Each parent and daughter has half of the pre-division reserve.
# All budgets exceed the 18 units of each founder.
MATURITY = (9, 18, 14, 12)
DIVISION = (22., 27., 22., 21.)
STAGES = ('division', 'shelter', 'detection')


def habitat(bed, zone):
    """Fixed shelter, combining local relief and existing vegetation/reef zones."""
    heights = np.asarray(bed, dtype=np.int32)
    span = maximum_filter(heights, size=5, mode='wrap') - minimum_filter(heights, size=5, mode='wrap')
    canopy = np.choose(zone, [.10, .04, .65, .78, .14, .38])
    return np.minimum(.96, canopy + .42 * np.minimum(1., span / 400.)).tolist()


def install(pool, state=None, *, stage=None):
    if state is None:
        stage = len(STAGES) if stage is None else stage
        if type(stage) is not int or not 1 <= stage <= len(STAGES):
            raise ValueError('Invalid stage')
        populate(pool)
        pool.fork['web3'] = dict(rules=list(STAGES[:stage]), version=1)
    else:
        config = pool.fork['web3']
        stage = len(config['rules'])
        if not 1 <= stage <= len(STAGES) or config != dict(rules=list(STAGES[:stage]), version=1):
            raise ValueError('Unknown survival experiment')
        populate(pool, state)
    pool.__class__ = Web3
    pool.stage = stage
    if stage >= 2:
        pool.refuges = habitat(pool.bed, pool.atlas.zone)
    return pool


class Web3(Web2):
    def can_split(self,b):
        return b.age >= MATURITY[b.kind] and b.energy >= DIVISION[b.kind]

    def shelter(self,b):
        if self.stage < 2:
            return 0.
        gap = self.floor(b.x,b.y) - b.z
        return self.refuges[int(b.y)][int(b.x)] * max(0.,min(1.,(3.5-gap)/2.5))

    def move_small(self,b,target):
        if self.stage >= 2 and target is None:
            # While foraging, choose the more sheltered of two nearby paths.
            # Nothing is solid, and pursuit of food has priority.
            def cover(angle):
                x = (b.x+1.6*math.cos(angle))%self.width
                y = (b.y+1.6*math.sin(angle))%self.height
                return self.refuges[int(y)][int(x)]
            if b.kind>=2 or self.floor(b.x,b.y)-b.z<3.5:
                diff = cover(b.angle+.85) - cover(b.angle-.85)
                b.angle += 1.45*b.sense*diff
        super().move_small(b,target)

    def catch_small(self,a,b):
        if self.stage >= 2 and b.alive and self.food_distance_sq(a,b)<=(.45+.79*a.size)**2:
            cover = self.shelter(b)
            if cover and self.small_rng.random()<cover*(.62+.32*b.sense):
                self.small_counts['shelter_escape'] += 1
                self.small_counts['attempts'] += 1
                return True
        return super().catch_small(a,b)

    def web_stats(self):
        result = super().web_stats()
        if self.stage >= 2:
            hidden = [0]*4
            for b in self.micro:
                if self.shelter(b)>=.5:
                    hidden[b.kind]+=1
            result['small']['sheltered'] = hidden
        return result

    def small_food_visible(self,b,item):
        if self.stage>=3 and b.kind==1 and isinstance(item,Small):
            reach = (.9+1.15*b.sense) * (1.-.57*self.shelter(item))
            return squared(b,item,self.dimensions)<=reach*reach
        return super().small_food_visible(b,item)

    def detection(self,a,b):
        # Small prey subtend a smaller angle. Contrast fades in deep or dark
        # water. Dim-light sensitivity and motion partly offset this.
        light = day(self.step)*math.exp(-.055*b.z)
        visibility = .55+.45*(light+(1.-light)*a.twilight)
        outline = (1.,1.60,1.25,1.05)[b.kind]
        extent = outline*(1.28+.9*b.swim+.4*a.chase)*visibility
        return min(a.sight,extent*(1.-.68*self.shelter(b)))

    def small_score(self,a,b,drive,distance):
        if self.stage>=3 and distance>=self.detection(a,b):
            return -math.inf,'snap'
        return super().small_score(a,b,drive,distance)
