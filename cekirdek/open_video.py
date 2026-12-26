import csv, math, json, subprocess
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
from habitat import LabWorld
root=Path(__file__).resolve().parent.parent/'veri'
medya=root.parent/'medya'
import sys,pickle
arena='--arena' in sys.argv
training=arena or '--selection' in sys.argv
names=['gen0','gen30'] if training else ['open-base','open-far']
filename='kusak-30' if training else 'acik-alan'
if arena:
    names=['arena-base','arena-both']
    filename='arena-500'
runs=[([],pickle.loads((root/(name+'.frames')).read_bytes())) for name in names]
scale=4 if training else 1
bg='#09131e'; white='#eff6ff'; dim='#a6bacd'; cyan='#54e4f4'; red='#ff8066'; green='#88d586'
canvas=Image.new('RGB',(1200,900),bg)
d=ImageDraw.Draw(canvas)
fonts={}
def label(x,y,s,size=18,color=white,bold=False,right=False):
    key=size,bold
    if key not in fonts: fonts[key]=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size)
    d.text((x,y),str(s),font=fonts[key],fill=color,anchor='rm' if right else 'lm')
label(52,37,"Açık alan  /  500 tur seçilim" if arena else 'Açık alan  /  30 kuşak seçilim' if training else 'Açık alan  /  Serbest üreme',32,white,True)
label(52,79,'TOHUM 42    /    24 av ve 5 avcıyla aynı başlangıç',18,dim)
for x,s,c in [(664,'Av',cyan),(750,'Avcı',red),(848,'Bitki',green)]:
    d.ellipse((x-5,75,x+5,85),fill=c)
    label(x+13,79,s,18,c,True)
for j,(walls,frames) in enumerate(runs):
    x=52+576*j
    label(x,131,["İlk ekip","500. tur"][j] if arena else (['İlk kuşak','30. kuşak'][j] if training else 'Av görüşü  ·  '+str(6+6*j)+' birim'),22,white,True)
    d.rectangle((x,160,x+520,680),'#101f2c')
    for wall in walls:
        a,b=x+wall.x*520/60,160+wall.y*520/60
        d.rectangle((a,b,a+wall.width*520/60-1,b+wall.height*520/60-1),'#33475a')
    for k in ([0,12,24] if training else [0,50,100]):
        y=844-k*scale
        d.line((x,y,x+520,y),'#293a4c')
        label(x-7,y,k,13,dim,right=True)
    label(x,869,'0',15,dim)
    label(x+260-14,869,'75' if training else '225',15,dim)
    label(x+520,869,'150 adım' if training else '450 adım',15,dim,right=True)
video=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1200x900','-r','9','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(medya/(filename+'.mp4'))],stdin=subprocess.PIPE)
for i in range(151):
    im=canvas.copy()
    d=ImageDraw.Draw(im)
    label(1148,40,f'Adım  {i} / 150' if training else f'Adım  {i*3} / 450',24,white,True,True)
    d.rectangle((52,103,1148,105),'#26374a')
    d.rectangle((52,103,52+1096*i/150,105),cyan)
    for j,(_,frames) in enumerate(runs):
        x=52+576*j
        plants,prey,pred=frames[i]
        for a,b in plants:
            u,v=x+a*520/60,160+b*520/60
            d.ellipse((u-2,v-2,u+2,v+2),green)
        for k,group,col in [(1,prey,cyan),(2,pred,red)]:
            for a,b,angle,g in group:
                u,v=x+a*520/60,160+b*520/60
                if k==1: d.ellipse((u-6,v-6,u+6,v+6),col,bg)
                else: d.polygon([(u+r*math.cos(angle+t),v+r*math.sin(angle+t)) for t,r in [(0,9),(2.42,7),(-2.42,7)]],col,bg)
            label(x+355+(k-1)*88,131,('Av ' if k==1 else 'Avcı ')+str(len(group)),19,col,True)
            gen=max((p[3] for p in group),default='–')
            if training and k==1: label(x,709,f'Hayatta kalan avlar   {len(group)} / 24',18,col)
            if not training: label(x+(k-1)*268,709,('Av' if k==1 else 'Avcı')+' en ileri kuşak  '+str(gen),17,col)
            pts=[(x+t*520/150,844-scale*len(frames[t][k])) for t in range(i+1)]
            if i: d.line(pts,col,3)
            u,v=pts[-1]
            d.ellipse((u-4,v-4,u+4,v+4),col)
    if i==150: im.save(medya/(filename+'.png'))
    for n in range(15 if i==0 else 24 if i==150 else 1): video.stdin.write(im.tobytes())
video.stdin.close()
assert video.wait()==0

