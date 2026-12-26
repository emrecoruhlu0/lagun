import csv, pickle, copy
from concurrent.futures import ProcessPoolExecutor
from arena import ROOT, match
import numpy as np

def checkpoint(n):
    return pickle.loads((ROOT/f'arena-{n}.pkl').read_bytes())

def evaluate():
    base=checkpoint(0)
    final=checkpoint(500)
    no_memory=copy.deepcopy(final)
    for g in no_memory:
        for a in g: a.memory=0
    teams={'base':base,'both':final,'prey':[final[0],base[1]],'pred':[base[0],final[1]],
           'no_memory':no_memory,
           'no_prey_memory':[no_memory[0],final[1]],
           'no_pred_memory':[final[0],no_memory[1]],'round30':pickle.loads((ROOT/'gen30.pkl').read_bytes())}
    for n in [100,250,400]:
        teams[str(n)]=checkpoint(n)
    jobs=[(key,seed) for key in teams for seed in range(42,62)]
    with ProcessPoolExecutor(6) as pool, (ROOT/'arena-test.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['team','seed','prey_alive','kills','pred_alive'])
        results=pool.map(match,[(teams[k],s,150,s==42 and k in ('base','both')) for k,s in jobs])
        data={k:[] for k in teams}
        for (key,seed),(_,metrics,frames) in zip(jobs,results):
            out.writerow([key,seed,*metrics])
            data[key].append(metrics)
            if frames: (ROOT/f'arena-{key}.frames').write_bytes(pickle.dumps(frames))
    for k,v in data.items():
        print(k,np.mean(v,axis=0),v[0])
    for group in final:
        print('speed, rays, fov, sight, memory, connections',np.mean([[a.max_speed,a.rays,a.fov,a.sight,a.memory,len(a.brain.connections)] for a in group],axis=0))
if __name__=='__main__': evaluate()
