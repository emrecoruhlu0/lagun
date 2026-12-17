"""Seamless, submerged terrain shared by the ecology, the camera and the replay."""
import base64
from bisect import bisect
from collections import deque
from copy import deepcopy
import math
import random
import numpy as np

from agents import Plant
from .model import Pool, Experiment

W, H, DETAIL = 150, 90, 3
SAMPLE_INTERVAL = 20
SAMPLE_COUNT = 20
MAPS = {'atoll': 'İnci Atolü', 'delta': 'Çatal Delta', 'ridge': 'Sırtlar Denizi'}
HABITATS = ['Derin çukur', 'Açık deniz', 'Yosun ormanı', 'Mercan resifi', 'Kum sığlığı', 'Sıcak su bacası']
FERTILITY = np.array([.48, .94, 2.15, 1.44, .72, .6])
TARGET = np.array([.06, .29, .48, .72, .86, .99])


def experiment(terrain='atoll', seed=73):
    return Experiment(terrain=terrain, seed=seed, founder_energy=165.)


def binary(arr):
    return base64.b64encode(arr.tobytes()).decode('ascii')


class Atlas:
    def __init__(self, cfg):
        # Map randomness is independent of neural mutation and mating.
        rng = np.random.default_rng(cfg.map_seed)
        pi, sin, cos = np.pi, np.sin, np.cos
        u, v = np.meshgrid((np.arange(W*DETAIL)+.5)*math.tau/(W*DETAIL),
                           (np.arange(H*DETAIL)+.5)*math.tau/(H*DETAIL))
        p = rng.uniform(-pi, pi, 20)
        x = u + .13*sin(3*v+p[0]) + .04*cos(5*u-4*v+p[1])
        y = v + .22*sin(3*u+p[2]) + .07*cos(6*u+3*v+p[3])
        hills = .12*sin(3*x+2*y+p[4]) + .11*cos(4*x-y+p[5]) + .08*sin(6*x+3*y+p[6])
        hills += .045*cos(10*x-6*y+p[7]) + .027*sin(16*x+8*y+p[8]) + .016*cos(27*x-14*y+p[9])
        if cfg.terrain == 'atoll':
            r = np.sqrt((1.22*sin((x-pi)/2))**2 + sin((y-pi)/2)**2)
            z = .89*np.exp(-((r-.78)/.19)**2) - .39*r + hills
            z += .25*cos(2*x-y+p[10])
        elif cfg.terrain == 'delta':
            bend = y + .9*sin(x+p[10]) + .35*sin(2*x+p[11])
            z = .25*cos(x-.7) + .25*sin(2*bend+p[12]) + hills*.68
            for i in (-1, 0, 1):
                branch = bend - i*(1.4-.94*cos(x)) - pi
                z -= .69*np.exp(-((sin(branch*.5)/.145)**2))
        else:
            folds = 3*x - 2*y + .54*sin(2*y+p[10]) + .53*cos(x+y+p[11])
            z = .37*cos(folds) + .14*sin(2*folds+p[12]) + .18*cos(2*x+y) + hills
        lo, hi = np.quantile(z, [.006, .994])
        self.relief = np.clip(np.rint(255*(z-lo)/(hi-lo)), 0, 255).astype('u1')
        z = self.relief[1::DETAIL, 1::DETAIL].astype(float)
        deep, shelf, reef, sand = np.quantile(z, [.17, .44, .71, .90])
        zone = np.select([z < deep, z < shelf, z < reef, z < sand], [0, 1, 2, 3], default=4)
        # Geothermal plumes have a finite radius and can straddle a seam.
        xx, yy = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5)
        self.vents = []
        for j in range(5):
            vx = int(rng.uniform(.16, .84)*W/5 + j*W/5)
            vy = int(rng.uniform(8, H-8))
            radius = int(rng.integers(4, 7))
            self.vents.append([vx, vy, radius])
            d2 = ((xx-vx+W/2) % W-W/2)**2 + ((yy-vy+H/2) % H-H/2)**2
            zone[d2 <= radius**2] = 5
        self.zone = zone.astype('u1')
        self.area = np.bincount(zone.ravel(), minlength=6).tolist()
        self.cumulative = FERTILITY[zone].ravel().cumsum().tolist()
        self.targets = (.5+cfg.contrast*(TARGET-.5)).tolist()
        # Circulation follows the local depth contours with a background drift.
        du = np.roll(z, -2, 1)-np.roll(z, 2, 1)
        dv = np.roll(z, -2, 0)-np.roll(z, 2, 0)
        norm = np.sqrt(du*du+dv*dv+24**2)
        drag = np.choose(zone, [1., 1., .57, .44, .72, .92])
        flow = np.stack([(-dv/norm*89+24*sin(math.tau*yy/H+p[13]))*drag,
                         (du/norm*89+24*cos(math.tau*xx/W+p[14]))*drag], axis=-1)
        self.flow = np.rint(flow).astype('i1')
        self.cells = list(zip(zone.ravel().tolist(), *self.flow.reshape(-1, 2).T.tolist()))
        self.levels = [deep, shelf, reef, sand]

    def public(self, cfg):
        return dict(w=W, h=H, detail=DETAIL, name=MAPS[cfg.terrain], maps=MAPS,
                    labels=HABITATS, area=self.area, vents=self.vents, levels=self.levels,
                    fertility=FERTILITY.tolist(), targets=self.targets, zone=binary(self.zone),
                    relief=binary(self.relief), flow=binary(self.flow))


class Sea(Pool):
    dimensions = W, H
    limit = round(Pool.limit * W * H / (60*60))
    plant_limit = round(250 * W * H / (60*60))

    def __init__(self, lab):
        self.atlas = Atlas(lab.cfg)
        super().__init__(lab, 0)
        self.track = deque(maxlen=SAMPLE_COUNT)
        self.observe()
        self.optimum = .5  # single-value bay field unused in this mode

    def prepare_founders(self):
        founders = self.prey[:]
        for _ in range(3):
            self.prey.extend(deepcopy(founders))
        for a in self.prey:
            a.x, a.y, a.angle = random.random()*self.width, random.random()*self.height, random.random()*math.tau

    def side_at(self, x):
        return int(x >= self.width/2)

    def spawn_plants_initial(self):
        self.plants = []
        for _ in range(390):
            self.spawn_random_plant()

    def spawn_random_plant(self):
        weights = self.atlas.cumulative
        k = bisect(weights, random.random()*weights[-1])
        self.plants.append(Plant(k % self.width + random.random(), k // self.width + random.random()))

    def update_plants(self):
        rate = self.abundance * self.settings.richness
        budget = min(self.plant_limit-len(self.plants),
                     int(rate*(15+.03*len(self.plants))+random.random()))
        for _ in range(budget):
            if self.plants and random.random() < .43:
                p = random.choice(self.plants)
                x = (p.x+random.gauss(0, 2.1)) % self.width
                y = (p.y+random.gauss(0, 2.1)) % self.height
                self.plants.append(Plant(x, y))
            else:
                self.spawn_random_plant()
        self.decay_scraps()

    def habitat(self, a):
        return self.atlas.cells[int(a.y)*self.width+int(a.x)][0]

    def tide(self):
        return self.lab.cfg.currents*(.76+.47*math.cos(math.tau*self.step/self.settings.season))

    def update_agents(self):
        if self.lab.cfg.niches:
            from .niches import steer
            steer(self)
        super().update_agents()

    def bite(self, a, plant, base):
        if self.lab.cfg.niches:
            from .niches import graze
            return graze(self,a,plant,base)
        return super().bite(a,plant,base)

    def environment(self, a):
        # Sample the pre-swim cell, then charge for the habitat actually reached.
        x, y = a.step_start
        before, vx, vy = self.atlas.cells[int(y)*self.width+int(x)]
        scale = self.tide()*.0016
        a.x, a.y = (a.x+vx*scale) % self.width, (a.y+vy*scale) % self.height
        after = self.habitat(a)
        if after != before:
            self.tally[f'enter{after}'] += 1
        return self.atlas.targets[after]

    def manage_population(self):
        for e in self.eggs:
            if e.due <= self.step:
                self.tally[f'hatch{self.habitat(e.child)}'] += 1
        super().manage_population()
        if self.step % SAMPLE_INTERVAL == 0:
            self.observe()

    def observe(self):
        # Match the coordinate precision of saved frames. Keep only the rolling window.
        self.track.append([self.step, [[a.id, round(a.x*100), round(a.y*100)] for a in self.prey]])

    def census(self):
        rows = [dict(pop=0, eggs=0, plants=0, arrivals=self.tally[f'enter{k}'],
                     births=self.tally[f'hatch{k}'], eco=0.) for k in range(len(HABITATS))]
        for a in self.prey:
            r = rows[self.habitat(a)]
            r['pop'] += 1
            r['eco'] += a.eco
        for p in self.plants:
            rows[self.habitat(p)]['plants'] += 1
        for e in self.eggs:
            rows[self.habitat(e.child)]['eggs'] += 1
        for r in rows:
            r['eco'] = round(r['eco']/r['pop'], 4) if r['pop'] else None
        return dict(zones=rows, tide=round(self.tide(), 4))
