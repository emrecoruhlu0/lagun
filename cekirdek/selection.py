import json, random, csv, pickle, copy
from pathlib import Path
from habitat import LabWorld
from agents import Agent
from unittest.mock import patch

VERI=Path(__file__).resolve().parent.parent/'veri'
spec=json.loads((VERI/'open-base.json').read_text())
def trial(parents,seed,record=False):
    w=LabWorld(spec,seed)
    founders=[w.prey[:],w.predators[:]]
    if parents:
        for old,group in zip(parents,founders):
            for i,(p,a) in enumerate(zip(old,group)):
                p=copy.deepcopy(p)
                p.x,p.y,p.angle,p.energy,p.id=a.x,a.y,a.angle,a.energy,a.id
                p.age=p.kills=0
                p.alive=True
                group[i]=p
        w.prey,w.predators=[g[:] for g in founders]
    frames=[]
    with patch.object(Agent,'can_reproduce',return_value=False):
        for step in range(151):
            if step: w.update()
            if record:
                frames.append(([(p.x,p.y) for p in w.plants], *[[(p.x,p.y,p.angle,p.generation) for p in g] for g in (w.prey,w.predators)]))
    metrics=[len(w.prey),sum(p.age for p in founders[0])/24,sum(p.kills for p in founders[1])]
    return founders,metrics,frames

def breed(groups):
    children=[]
    for group in groups:
        score=lambda p: (p.age,p.energy) if p.type=='prey' else (p.kills,p.energy)
        pool=sorted(group,key=score,reverse=True)[:max(2,len(group)//4)]
        children.append([copy.deepcopy(random.choice(pool)).reproduce(i) for i in range(len(group))])
    return children

if __name__=='__main__':
    parents=None
    with open(VERI/'selection.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['generation','seed','survivors','mean_prey_age','kills'])
        for gen in range(31):
            founders,metrics,_=trial(parents,1000+gen)
            out.writerow([gen,1000+gen,*metrics])
            f.flush()
            if gen<30: parents=breed(founders)
    (VERI/'gen30.pkl').write_bytes(pickle.dumps(parents))
    for gen,group in [(0,None),(30,parents)]:
        _,metrics,frames=trial(group,42,True)
        print(gen,metrics)
        (VERI/f'gen{gen}.frames').write_bytes(pickle.dumps(frames))
