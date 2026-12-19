"""Reconstruct single-parent mobile ancestry and verify it at every checkpoint."""
import base64
from collections import Counter
from statistics import fmean

import numpy as np
from .web2 import Small, INITIAL
from .web3 import habitat, Web3


def raster(grid):
    return base64.b64encode(np.asarray(grid,dtype='u1').tobytes()).decode('ascii')


class Descent:
    def __init__(self,atlas,*,continued=False):
        self.continued=continued
        self.atlas=atlas
        self.roots={}
        self.pool=None
        self.maps=[]

    def update(self,t,ev,checkpoint=None):
        if self.pool:
            for event in ev['web']['small']['events']:
                if event[0]=='bud':
                    _,parent,child,kind,gen,*_=event
                    root,k,old=self.roots[parent]
                    if child in self.roots or kind!=k or gen!=old+1:
                        raise ValueError('Inconsistent division')
                    self.roots[child]=root,k,gen
                if event[0] in ('eat','lost'):
                    self.roots.pop(event[2] if event[0]=='eat' else event[1])
            for _,k,target,*_ in ev['links']:
                if k>=6 and self.roots.pop(target)[1]!=k-6:
                    raise ValueError('Wrong prey')
        if checkpoint is None:
            return
        bed=checkpoint['volume']['bed']
        animals=[Small(*row) for row in checkpoint['layers']['animals']]
        if self.pool is None:
            self.pool=object.__new__(Web3)
            self.pool.width,self.pool.height=300,180
            self.pool.bed=bed
            self.pool.stage=4
            self.pool.refuges=habitat(bed,self.atlas.zone)
            self.roots={b.id:(b.id,b.kind,b.generation if self.continued else 0) for b in animals}
            if not self.continued and [sum(b.kind==k for b in animals) for k in range(4)]!=list(INITIAL):
                raise ValueError('Founder census')
        if bed!=self.pool.bed or set(self.roots)!={b.id for b in animals}:
            raise ValueError('Habitat or identity mismatch')
        if any(self.roots[b.id][1:]!=(b.kind,b.generation) for b in animals):
            raise ValueError('Inconsistent descent')
        small=ev['web']['small']
        groups=[]
        for k,count in enumerate(small['pop']):
            members=[b for b in animals if b.kind==k]
            cover=[self.pool.shelter(b)>=.5 for b in members]
            if len(members)!=count or sum(cover)!=small['sheltered'][k]:
                raise ValueError('Checkpoint shelter mismatch')
            def average(key):
                return round(fmean(getattr(b,key) for b in members),5) if count else None
            roots=Counter(self.roots[b.id][0] for b in members)
            groups.append(dict(swim=average('swim'),sense=average('sense'),depth=average('z'),
                               energy=average('energy'),maxGen=max((b.generation for b in members),default=None),
                               founders=len(roots),dominant=max(roots.values(),default=0),
                               points=[[round(b.x,2),round(b.y,2),int(h),self.roots[b.id][0]]
                                       for b,h in zip(members,cover,strict=True)]))
        self.maps.append(dict(t=t,groups=groups))

    def export(self):
        return dict(maps=self.maps,depth=raster(np.rint(np.asarray(self.pool.bed)*.085)),
                    cover=raster(np.rint(np.asarray(self.pool.refuges)*255)))
