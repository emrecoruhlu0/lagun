"""Seasonal open ecosystem. No rescue spawning or artificial selection."""
import math, random, csv, argparse, pickle
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from arena_free import FreeWorld
from arena import ROOT
import config

class Ecosystem(FreeWorld):
    def __init__(self, seed, digestion=32, reward=22, gen=500):
        super().__init__(gen,seed)
        self.step=0
        self.digestion=digestion
        self.reward=reward
        self.births=[0,0]
        self.hunts=0
        for a in self.prey+self.predators:
            a.cruise=.32 if a.type=='prey' else .45
            a.steering=1.5 if a.type=='prey' else 2.0
            a.parent=None
        self.lineage=[]

    @property
    def abundance(self):
        return .55+.45*math.cos(math.tau*self.step/400)

    def update_plants(self):
        if random.random()<self.abundance:
            super().update_plants()
        # Seed bank germinates independently of the surviving vegetation.
        for _ in range(3):
            if len(self.plants)<config.PLANT_MAX_POPULATION and random.random()<self.abundance:
                self.spawn_random_plant()

    def update_agents(self):
        super().update_agents()
        for a in self.prey+self.predators:
            a.energy-=.16 if a.type=='predator' else .085
            if a.energy<=0:
                a.alive=False

    def update_interactions(self):
        for p in self.predators:
            if not p.alive or self.step<getattr(p,'ready',0): continue
            nearest=None
            best=1.05**2
            for a in self.prey:
                if not a.alive: continue
                d,_,_=self.get_distance_vector(p.x,p.y,a.x,a.y)
                if d<=best:
                    nearest,best=a,d
            if nearest is not None:
                nearest.alive=False
                p.energy=min(config.ENERGY_MAX,p.energy+self.reward)
                p.kills+=1
                p.ready=self.step+self.digestion
                self.hunts+=1
        for a in self.prey:
            if not a.alive: continue
            for plant in self.near_plants(a):
                if plant.alive and self.food_distance_sq(a,plant)<=1:
                    plant.alive=False
                    a.energy=min(config.ENERGY_MAX,a.energy+config.PLANT_ENERGY_VALUE)

    def manage_population(self):
        super().manage_population()
        for i,group in enumerate((self.prey,self.predators)):
            for a in group:
                if a.age==0:
                    self.births[i]+=1
                    self.lineage.append((self.step,a.id,a.parent,a.type,a.generation))

    def update(self):
        self.step+=1
        super().update()

def trial(job):
    seed,delay,reward,steps,record=job
    w=Ecosystem(seed,delay,reward)
    history=[]
    frames=[]
    for i in range(steps+1):
        if i: w.update()
        if i%10==0 or not w.prey or not w.predators or i==steps:
            history.append([i,len(w.prey),len(w.predators),len(w.plants),*w.births,w.hunts,
                *[round(sum(abs(a.speed) for a in g)/max(len(g),1),3) for g in (w.prey,w.predators)],
                *[max((a.generation for a in g),default=-1) for g in (w.prey,w.predators)],round(w.abundance,3)])
        if record and i%4==0:
            frames.append(([(float(p.x),float(p.y)) for p in w.plants], *[[(float(p.x),float(p.y),float(p.angle),p.generation) for p in g] for g in (w.prey,w.predators)]))
        if not w.prey or not w.predators: break
    if record:
        for suffix,fields,rows in [('history','step prey pred plants prey_births pred_births hunts prey_speed pred_speed prey_gen pred_gen abundance',history),('lineage','step id parent role generation',w.lineage)]:
            with (ROOT/f'eco-{seed}-{suffix}.csv').open('w',newline='') as f:
                writer=csv.writer(f)
                writer.writerow(fields.split())
                writer.writerows(rows)
        (ROOT/f'eco-{seed}.frames').write_bytes(pickle.dumps(frames))
    late=[r for r in history if r[0]>=steps*.75]
    return [seed,delay,reward,*history[-1],*[late[-1][j]-late[0][j] if late else 0 for j in (4,5,6)]]

def watch(args):
    from render import Renderer,plt
    w=Ecosystem(args.seed,args.delay,args.reward)
    view=Renderer(w)
    history={k:[] for k in ('gen','pred_pop','prey_pop','plant_pop')}
    next_draw=0
    for i in range(args.steps+1):
        if i: w.update()
        if i%10==0:
            for series,val in zip(history.values(),(i,len(w.predators),len(w.prey),len(w.plants))):
                series.append(val)
        if not plt.fignum_exists(view.fig.number): break
        if i>=next_draw:
            view.render(i,i,history)
            next_draw=i+max(1,view.get_steps_per_frame())
        if not w.prey or not w.predators: break
    view.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--steps',type=int,default=600)
    parser.add_argument('--delay',type=int,default=32)
    parser.add_argument('--reward',type=int,default=22)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--seed',type=int,default=62)
    parser.add_argument('--watch',action='store_true')
    args=parser.parse_args()
    if args.watch:
        watch(args)
        raise SystemExit
    jobs=[(42,d,r,args.steps,False) for d,r in [(20,16),(32,22),(50,30),(65,35)]] if args.pilot else [(s,args.delay,args.reward,args.steps,s==args.seed) for s in range(args.seed,args.seed+4)]
    with ProcessPoolExecutor(4) as pool, (ROOT/('eco-pilot.csv' if args.pilot else 'eco-results.csv')).open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow('seed delay reward step prey pred plants prey_births pred_births hunts prey_speed pred_speed prey_gen pred_gen abundance late_prey_births late_pred_births late_hunts'.split())
        for result in pool.map(trial,jobs):
            print(result,flush=True)
            out.writerow(result)

