from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,pickle,csv,subprocess
root=Path(__file__).resolve().parent.parent/'veri'
medya=root.parent/'medya'
frames=pickle.loads((root/'eco-62.frames').read_bytes())
rows=list(csv.DictReader((root/'eco-62-history.csv').open()))
bg='#08131d'
cyan,red,green,white,dim='#58e4e9','#ff8765','#8cd676','#f0f5fa','#9cb2c5'
fonts={}
def label(x,y,s,size=19,c=white,b=False,anchor='lm'):
    key=size,b
    if key not in fonts: fonts[key]=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',size)
    d.text((x,y),str(s),font=fonts[key],fill=c,anchor=anchor)
vid=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1200x800','-r','24','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(medya/'mevsimler.mp4')],stdin=subprocess.PIPE)
for i,(plants,prey,pred) in enumerate(frames):
    t=i*4
    j=t//10
    row=rows[j]
    im=Image.new('RGB',(1200,800),bg)
    d=ImageDraw.Draw(im)
    label(36,43,'Açık alan   /   Mevsim döngüsü',30,white,True)
    label(1160,43,f'Adım  {t} / 3000',24,white,True,'rm')
    field=Image.new('RGB',(680,680),'#102333')
    f=ImageDraw.Draw(field)
    for x in range(0,680,68):
        f.line((x,0,x,680),'#162c3d')
        f.line((0,x,680,x),'#162c3d')
    for x,y in plants:
        u,v=x*680/60,y*680/60
        f.ellipse((u-2,v-2,u+2,v+2),green)
    for g,c in [(prey,cyan),(pred,red)]:
        for x,y,a,_ in g:
            u,v=x*680/60,y*680/60
            if g is prey:
                f.ellipse((u-5,v-5,u+5,v+5),c,bg)
                f.line((u,v,u+4*math.cos(a),v+4*math.sin(a)),bg,2)
            else:
                f.polygon([(u+r*math.cos(a+b),v+r*math.sin(a+b)) for r,b in [(11,0),(8,2.5),(4,math.pi),(8,-2.5)]],c,bg)
    im.paste(field,(36,84))
    for k,(name,g,c) in enumerate([('Av',prey,cyan),('Avcı',pred,red),('Bitki',plants,green)]):
        x=754+k*142
        label(x,100,name,19,c,True)
        label(x,143,len(g),34,c,True)
    label(754,209,'Filizlenme koşulları',19)
    value=.55+.45*math.cos(math.tau*t/400)
    label(1160,209,f'%{round(value*100)}',21,green,True,'rm')
    d.rectangle((754,235,1160,242),'#263a48')
    d.rectangle((754,235,754+406*value,242),green)
    label(754,286,'Canlı sayısı',21,white,True)
    for k in (0,50,100):
        y=470-k*1.34
        d.line((790,y,1160,y),'#293a4a')
        label(780,y,k,14,dim,False,'rm')
    for key,c in [('prey',cyan),('pred',red)]:
        pts=[(790+n*370/300,470-int(r[key])*1.34) for n,r in enumerate(rows[:j+1])]
        if j:d.line(pts,c,3)
    label(790,492,'0',15,dim)
    label(1160,492,'3000',15,dim,False,'rm')
    for n,(name,key,c) in enumerate([('Av doğumu','prey_births',cyan),('Avcı doğumu','pred_births',red),('Başarılı avlanma','hunts',white)]):
        y=548+n*45
        label(754,y,name,19,dim)
        label(1160,y,row[key],23,c,True,'rm')
    label(754,702,'En ileri kuşak',18,dim)
    label(754,738,'Av  '+str(max(a[3] for a in prey)),22,cyan,True)
    label(946,738,'Avcı  '+str(max(a[3] for a in pred)),22,red,True)
    if t==1500: im.save(medya/'mevsimler.png')
    for _ in range(36 if i==len(frames)-1 else 1):vid.stdin.write(im.tobytes())
vid.stdin.close()
assert vid.wait()==0
