"""Compact journal channel for the two cameras. Never calls world.update or a PRNG."""
from base64 import b64decode,b64encode
from struct import Struct
import json
import math
import zlib
from .journal import positions

# Main actor poses reuse positions in the step row, in exactly the same order.
MAIN=Struct('<HhHHIBBBBHi')
SMALL=Struct('<HHHBB')
LIGHT=Struct('<HHHB')
MODES=('','pursuit','ambush','flee','forage','scavenge','snap','raid')


def record(p):
    data=bytearray()
    for a in p.prey:
        action,target=p.intent.get(a.id,('',0))
        data+=MAIN.pack(round(a.angle%math.tau*100),round(a.vz*100),round(a.size*100),
            min(65535,max(0,round(a.energy*100))),a.age,round(100*a.oxygen),round(100*a.fatigue),
            round(100*a.wound),a.form,a.generation,MODES.index(action)+8*target)
    for b in p.plants:
        data+=LIGHT.pack(round(10*b.x),round(10*b.y),round(10*b.z),b.kind)
    for b in p.micro:
        data+=SMALL.pack(round(100*b.x),round(100*b.y),round(100*b.z),b.kind,
                         round(b.angle%math.tau*255/math.tau))
    return dict(v=1,pose=b64encode(zlib.compress(data,1)).decode('ascii'),
        e=[[c.id,round(100*c.x),round(100*c.y),round(100*c.z)] for c in (e.child for e in p.eggs)],
        s=[[round(10*b.x),round(10*b.y),round(10*b.z)] for b in p.scraps])


def unpack(row):
    events=json.loads(row['events'])
    film=events.pop('film')
    if film['v']!=1:
        raise ValueError('Unknown pose version')
    data=memoryview(zlib.decompress(b64decode(film['pose'],validate=True)))
    end=MAIN.size*row['pop']
    bodies=[]
    for point,tail in zip(positions(row['positions']),MAIN.iter_unpack(data[:end]),strict=True):
        ident,x,y,z=point
        angle,vz,size,energy,age,oxygen,fatigue,wound,form,gen,plan=tail
        bodies.append([ident,round(x*100),round(y*100),round(z*100),angle,vz,size,
                       energy,age,oxygen,fatigue,wound,form,gen,MODES[plan%8],plan//8])
    last=end+row['plants']*LIGHT.size
    food=list(LIGHT.iter_unpack(data[end:last]))
    small=[[x,y,z,k,round(a*math.tau*100/255)] for x,y,z,k,a in SMALL.iter_unpack(data[last:])]
    if len(small)!=sum(events['web']['small']['pop']):
        raise ValueError('Unexpected mobile count')
    return dict(m=dict(t=row['t'],forms=True,web=True),a=bodies,b=food,e=film['e'],s=film['s'],
                micro=small,events=events,born=row['births'],lost=row['deaths'])
