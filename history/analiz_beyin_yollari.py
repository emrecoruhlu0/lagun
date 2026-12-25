"""Beyin laboratuvarının sonucundan sonraki ek inceleme: ışınlardan dönüşe giden yollar.
Ön kayıtta yoktu. Kullanım: python -X utf8 history/analiz_beyin_yollari.py {Straits|Reference}"""
import sys;sys.path.insert(0,'.')
import numpy as np
from ufuk import brain_lab as lab
from ufuk.native import accelerate;accelerate()
def reach(c,starts):
    seen=set(starts);todo=list(starts);on=~c.cut&((c.weights+c.delta)!=0)
    while todo:
        k=todo.pop()
        for d in c.dst[on&(c.src==k)]:
            if d not in seen and d>=c.end:seen.add(int(d));todo.append(int(d))
    return seen
sea=sys.argv[1];herd=lab.population(sea)[0];q=[];
for a in herd:
    c=a.brain.cell;into=(c.dst==c.n)&~c.cut;plastic=into&(c.src>=c.end)
    L,R=reach(c,[0]),reach(c,[a.rays-1]);cells=set(c.src[plastic].tolist())
    s=lab.Subject(a,'hızlı',True);base=s.cell.delta.copy();fire=np.zeros(len(c.ids));diff=0;by={-1:np.zeros(len(c.ids)),1:np.zeros(len(c.ids))};n={-1:0,1:0}
    for side,z in zip(lab.cues(0)[:200],lab.trials(0,a.id)[:200]):
        s.learn(lab.judge(s.turn(side,z),side)[0]);k=s.cell._bound[2]['counts'];by[side]+=k;n[side]+=1
    l,r=by[-1]/n[-1]/6,by[1]/n[1]/6;idx=[int(np.flatnonzero(c.ids==k)[0]) for k in cells]
    q.append((into.sum()>0,len(cells)>0,bool(cells&L),bool(cells&R),bool(cells&L) and bool(cells&R),any(l[i]+r[i]>0 for i in idx),any(abs(l[i]-r[i])>.02 for i in idx),np.abs(s.cell.delta-base).max()>.01,abs(s.cell.delta[plastic]-base[plastic]).max()>.01 if plastic.any() else False,(l+r).sum()>0,len(c.ids)))
q=np.array(q,float)
for name,v in zip(['donuse giren bag var','ogrenebilen (ara hucreden) donus bagi var','  sol isindan yol var','  sag isindan yol var','  iki isindan da yol var','  bu hucrelerden biri gorevde atesliyor','  atesleme sola/saga gore degisiyor','herhangi bir agirlik >0,01 degisti','donus bagi >0,01 degisti','herhangi bir ara hucre atesledi'],q.T):print(f'{sea} {name}: {int(v.sum())}/{len(q)}')
print(sea,'ara hucre sayisi ortanca',np.median(q[:,-1]))
