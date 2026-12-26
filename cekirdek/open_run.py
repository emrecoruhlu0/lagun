from habitat import LabWorld
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
VERI=Path(__file__).resolve().parent.parent/'veri'
import json, pickle, csv
def run(name):
    w=LabWorld(json.loads((VERI/(name+'.json')).read_text()),42)
    frames=[]
    with open(VERI/(name+'.csv'),'w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['step','plants','prey','pred','prey_gen','pred_gen'])
        for i in range(3001):
            if i: w.update()
            groups=w.prey,w.predators
            row=[i,len(w.plants),*[len(g) for g in groups],*[max((a.generation for a in g),default=-1) for g in groups]]
            out.writerow(row)
            if i%100==0: f.flush()
            if i%3==0:
                frames.append(([(float(p.x),float(p.y)) for p in w.plants], *[[(float(p.x),float(p.y),float(p.angle),p.generation) for p in g] for g in groups]))
            if not any(groups): break
    (VERI/(name+'.frames')).write_bytes(pickle.dumps(frames))
    print(name,row)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool: list(pool.map(run,['open-base','open-far']))
