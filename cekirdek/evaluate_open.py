from selection import VERI,trial,Path,pickle,csv
from concurrent.futures import ProcessPoolExecutor
def test(seed):
    trained=pickle.loads((VERI/'gen30.pkl').read_bytes())
    return [seed,*[trial(g,seed)[1][0] for g in (None,trained,[trained[0],trial(None,seed)[0][1]],[trial(None,seed)[0][0],trained[1]])]]
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool,open(VERI/'heldout.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['seed','initial','both_trained','prey_trained','predators_trained'])
        for row in pool.map(test,range(42,52)):
            print(row)
            out.writerow(row)
