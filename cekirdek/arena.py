"""Open-field tournament, fixed cohort sizes and no births during a match."""
import csv, json, random, pickle, copy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from habitat import LabWorld

ROOT=Path(__file__).resolve().parent.parent/'veri'
SPEC=json.loads((ROOT/'open-base.json').read_text())
for role in ('prey','predator'):
    SPEC[role]['memory']=.3

class Arena(LabWorld):
    def cache_frame_data(self):
        # Sector vision: nearest relevant point in each angular bin.
        agents=self.prey+self.predators
        n=len(self.prey)
        m=len(agents)
        if not m: return
        xy=np.array([(p.x,p.y) for p in agents+self.plants], dtype=float)
        delta=xy[None,:,:]-xy[:m,None,:]
        dims=np.array([self.width,self.height])
        delta-=dims*np.rint(delta/dims)
        dx,dy=delta.transpose(2,0,1)
        self.distances=dx*dx+dy*dy
        angles=np.arctan2(dy,dx)
        for i,a in enumerate(agents):
            d=self.distances[i].copy()
            if i<n:
                d[:n]=np.inf
                d[m:][d[m:]<=1]=np.inf
            else:
                d[n:]=np.inf
            idx=np.flatnonzero(d<a.sight**2)
            angle=(angles[i,idx]-a.angle+np.pi)%(2*np.pi)-np.pi
            bins=np.floor((angle/np.deg2rad(a.fov)+.5)*a.rays).astype(int)
            signals=np.zeros(a.rays)
            for j in np.argsort(d[idx])[::-1]:
                b=bins[j]
                if 0<=b<a.rays:
                    sign=-1 if i<n and idx[j]<m else 1
                    signals[b]=sign*(1-np.sqrt(d[idx[j]])/a.sight)
            a.vision=signals
        from collections import defaultdict
        self.food=defaultdict(list)
        for p in self.plants:
            self.food[int(p.x//self.cell),int(p.y//self.cell)].append(p)

    def cast_rays(self,a,*args):
        return a.vision

    def check_collisions(self):
        pass  # no walls

    def manage_population(self):
        self.prey=[p for p in self.prey if p.alive]
        self.predators=[p for p in self.predators if p.alive]
        self.plants=[p for p in self.plants if p.alive]

def initial():
    w=Arena(SPEC,123)
    return [w.prey,w.predators]

def match(job):
    groups,seed,steps,record=job
    w=Arena(SPEC,seed)
    groups=copy.deepcopy(groups)
    for group,slots in zip(groups,[w.prey,w.predators]):
        random.shuffle(slots)
        for a,b in zip(group,slots):
            a.x,a.y,a.angle,a.energy=b.x,b.y,b.angle,b.energy
            a.brain.compile_edges()
            a.speed=a.age=a.kills=0
            a.alive=True
            a.__dict__.pop('visual_trace',None)
    w.prey,w.predators=map(list,groups)
    frames=[]
    for i in range(steps+1):
        if i: w.update()
        if record:
            frames.append(([(p.x,p.y) for p in w.plants], *[[(p.x,p.y,p.angle,p.generation) for p in g] for g in (w.prey,w.predators)]))
    scores=[[p.age+int(p.alive)*10+p.energy/100 for p in groups[0]],
            [p.kills*10+p.age/steps+p.energy/500 for p in groups[1]]]
    return scores,[len(w.prey),sum(p.kills for p in groups[1]),len(w.predators)],frames

def evolve(group,scores):
    order=np.argsort(scores)[::-1]
    top=order[:max(2,len(group)//3)]
    # Preserve one elite including its genome.
    children=[copy.deepcopy(group[order[0]])]
    for i in range(1,len(group)):
        parent=copy.deepcopy(group[random.choice(top)])
        children.append(parent.reproduce(i))
    return children

def train():
    base=initial()
    random.seed(765)
    np.random.seed(765)
    groups=base
    archive=[base]
    with ProcessPoolExecutor(3) as pool, (ROOT/'arena.csv').open('w',newline='') as f:
        log=csv.writer(f)
        log.writerow(['round','prey_alive','kills','pred_alive','prey_memory','pred_memory'])
        for gen in range(501):
            if gen%50==0:
                (ROOT/f'arena-{gen}.pkl').write_bytes(pickle.dumps(groups))
                print(gen,flush=True)
            if gen==500: break
            old=random.choice(archive)
            games=[groups,[groups[0],old[1]],[old[0],groups[1]]]
            rows=list(pool.map(match,[(g,5000+gen*3+i,60,False) for i,g in enumerate(games)]))
            log.writerow([gen,*rows[0][1],*[np.mean([a.memory for a in g]) for g in groups]])
            f.flush()
            if gen%25==0 and gen: archive.append(groups)
            groups=[evolve(g,np.add(rows[0][0][i],rows[i+1][0][i])) for i,g in enumerate(groups)]

if __name__=='__main__': train()

