"""True top-down projection, fixed at 5 pixels per unit. One frame per step."""
import argparse
from contextlib import closing
from functools import lru_cache
import gzip
import json
import math
from pathlib import Path
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from .journal import ARCHIVES,BASE,readonly,metadata
from .poses import unpack

OUTPUT=BASE/'Filmler'
TEMP=BASE/'history'/'.work'
FORMS=('Ok','Vatoz','Şerit','Balon')
COLORS=('#fff0b7','#ff906e','#55f8c5','#cbacff')
ORIGIN={'fresh':'Yeni genler','evolved':'200.000 soyundan'}
FPS=30


def catalog(origin,folder=ARCHIVES,pattern='V-Wild-Straits-{}-20-near-260211-*.sqlite'):
    chain=[]
    for f in sorted(folder.glob(pattern.format(origin)),key=lambda p:int(p.stem.split('-')[-2])):
        with closing(readonly(f)) as db:
            info=metadata(db)
            if info.get('status')!='complete':
                break
            lo,hi=info['start'],info['end']
            if info['founders']['origin']!=origin or (not chain and lo!=0):
                raise ValueError('Wrong origin')
            if chain and (chain[-1][1]!=lo or info['parent']!=chain[-1][2].stem or
                          info['source_sha']!=chain[-1][3]):
                raise ValueError('Broken chain')
            sha=db.execute('select sha from anchors where t=?',(hi,)).fetchone()[0]
            chain.append((lo,hi,f,sha))
    return chain


def scan(chain,first=0,last=None):
    t=first
    last=chain[-1][1] if last is None else last
    for lo,hi,file,_ in chain:
        if hi<t or lo>last:
            continue
        with closing(readonly(file)) as db:
            for row in db.execute('select * from steps where t between ? and ? order by t',(t,last)):
                if row['t']!=t:
                    raise ValueError(f'Missing frame {t}')
                yield row
                t+=1
    if t!=last+1:
        raise ValueError('Incomplete film')


def bathymetry(chain):
    with closing(readonly(chain[0][2])) as db:
        raw=db.execute('select content from anchors where t=0').fetchone()[0]
    return np.asarray(json.loads(gzip.decompress(raw))['volume']['bed'])/100


def bed_image(depth):
    # Interpolate at the integer grid vertices. Directional shading and
    # two-unit bathymetric contours preserve the relief of the actual map.
    y,x=np.mgrid[:900,:1500].astype('float32')/5.
    z=cv2.remap(depth.astype('float32'),x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    dy,dx=np.gradient(z)
    slope=np.sqrt(dx*dx+dy*dy)
    t=np.array([7,10,13,17,21,25,30])
    palette=np.array([[114,149,128],[53,117,110],[23,91,98],[10,69,84],[7,49,69],[5,33,57],[4,23,42]])
    colors=np.stack([np.interp(z,t,line) for line in palette.T],axis=-1)
    shade=.86+.39*np.tanh((dx+dy)*1.9)
    shade+=.15*np.exp(-((z-2*np.rint(z/2))/(.008+.5*slope))**2)
    shade+=np.random.default_rng(31).normal(0,.014,z.shape)
    return np.clip(colors*shade[:,:,None],0,255).astype(np.uint8)


@lru_cache(maxsize=32)
def face(px,weight=''):
    return ImageFont.truetype('segoeui'+weight+'.ttf',px)


def label(draw,xy,txt,size,col='#e8f6f3',bold=False,anchor='lm'):
    draw.text(xy,txt,fill=col,font=face(size,'b' if bold else ''),anchor=anchor)


def number(n):
    return f'{n:,}'.replace(',','.')


def background(chain,origin,*,heading=None):
    img=Image.new('RGB',(1920,1080),'#061622')
    img.paste(Image.fromarray(bed_image(bathymetry(chain))),(42,110))
    d=ImageDraw.Draw(img)
    label(d,(42,52),'L A G Ü N',26,'#75eed1',True)
    d.line((212,31,212,78),'#39525a',2)
    label(d,(243,51),'Boğazlar Denizi',34,bold=True)
    label(d,(1542,53),'KUŞBAKIŞI    /    SABİT KAMERA',18,'#b2cecc',True,'rm')
    label(d,(1593,53),'ALAN KAYDI    /    '+{'fresh':'01','evolved':'02','parent':'00'}[origin],19,'#6edbc9',True)
    d.rectangle((42,110,1542,1010),outline='#37585e')
    for i in range(0,1501,150):
        d.line((42+i,110,42+i,119),'#85b8bd',2)
        d.line((42+i,1001,42+i,1010),'#85b8bd',2)
    for i in range(150,900,150):
        d.line((42,110+i,50,110+i),'#85b8bd',2)
        d.line((1534,110+i,1542,110+i),'#85b8bd',2)
    d.line((42,1042,142,1042),'#c5e5dd',3)
    for x in (42,142):
        d.line((x,1036,x,1048),'#c5e5dd',2)
    label(d,(161,1041),'20 birim',18,'#b2cecc')
    label(d,(1542,1041),'1 kare = 1 adım     /     30 adım/sn',18,'#b2cecc',False,'rm')
    label(d,(1593,137),heading or ORIGIN[origin],27,bold=True)
    label(d,(1593,181),'Kaynak dünya   ·   Boğazlar' if heading else '20 kurucu   ·   Toplu başlangıç',19,'#a1c1c5')
    for y in (226,382,710,946):
        d.line((1593,y,1876,y),'#294550')
    label(d,(1593,276),'ADIM',17,'#83aea9',True)
    fields=['Canlı','Yumurta','Doğum','Ölüm','En ileri nesil','Büyük av','Küçük av']
    for j,text in enumerate(fields):
        label(d,(1593,425+41*j),text,21,'#b5d1d1')
    label(d,(1593,755),'VÜCUT BİÇİMİ',17,'#83aea9',True)
    for j,(name,color) in enumerate(zip(FORMS,COLORS)):
        y=799+36*j
        d.ellipse((1594,y-6,1606,y+6),fill=color)
        label(d,(1624,y),name,20,'#d9ebeb')
    label(d,(1593,982),'Açık zemin sığ suyu gösterir.',18,'#9cb6ba')
    label(d,(1593,1016),'Beyaz halkalar yumurtalar.',18,'#9cb6ba')
    return img


def render(base,row):
    return render_pose(base,row,unpack(row))


def render_pose(base,row,f):
    pic=base.copy()
    d=ImageDraw.Draw(pic)
    # Tiny motile animals and producers are sampled from this very step.
    if f['b']:
        d.point([(42+x//2,110+y//2) for x,y,z,k in f['b']],fill='#92cb7c')
    if f['micro']:
        d.point([(42+x//20,110+y//20) for x,y,z,k,angle in f['micro']],fill='#88cce0')
    for _,x,y,z in f['e']:
        i,j=42+x/20,110+y/20
        d.ellipse((i-4,j-4,i+4,j+4),outline='white',width=2)
    outlines=[[(1,0),(-.3,.45),(-1,.4),(-.7,0),(-1,-.4),(-.3,-.45)],
              [(.9,0),(-.25,1),(-.52,.2),(-1.5,0),(-.52,-.2),(-.25,-1)],
              [(1,0),(0,.32),(-1.5,0),(-.2,-.25)],
              [(.8,0),(.4,.7),(-.3,.7),(-.85,.2),(-.85,-.2),(-.3,-.7),(.4,-.7)]]
    for a in sorted(f['a'],key=lambda b:-b[3]):
        i,j=42+a[1]/20,110+a[2]/20
        r=max(5,a[6]*.065)
        u,v=r*math.cos(a[4]/100),r*math.sin(a[4]/100)
        pts=[(round(i+u*x-v*y),round(j+v*x+u*y)) for x,y in outlines[a[12]]]
        d.line(pts+pts[:1],fill='#07131c',width=3)
        d.polygon(pts,fill=COLORS[a[12]])
    label(d,(1590,326),number(row['t']),52,'#82f0cf',True)
    web=f['events']['web']
    stats=[row[k] for k in ('pop','eggs','births','deaths','generation')]
    stats.extend([sum(web['tactics']),sum(web['meals'][6:])])
    for j,value in enumerate(stats):
        label(d,(1876,425+41*j),number(value),23,bold=True,anchor='rm')
    for j,value in enumerate(f['events']['forms']):
        label(d,(1876,799+36*j),str(value),21,bold=True,anchor='rm')
    return pic

def encoder(dest,jpeg=False):
    fmt=['-f','image2pipe','-vcodec','mjpeg'] if jpeg else ['-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080']
    return subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y',*fmt,'-framerate',str(FPS),'-i','pipe:0',
        '-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-maxrate','5M',
        '-bufsize','10M','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE)


def frames(path):
    report=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=nb_frames','-of','json',str(path)]))
    return int(report['streams'][0]['nb_frames'])


def chapter(chain,origin):
    low,high,src,_=chain[-1]
    first=low+int(low>0)
    TEMP.mkdir(exist_ok=True)
    folder=OUTPUT/'Bolumler' if origin=='evolved' else TEMP
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/(src.stem+'.mp4')
    if dest.exists() and frames(dest)==high-first+1:
        return dest
    base=background(chain,origin)
    tmp=dest.with_suffix('.partial.mp4')
    proc=encoder(tmp)
    try:
        for row in scan(chain,first,high):
            pic=render(base,row)
            proc.stdin.write(pic.tobytes())
    finally:
        proc.stdin.close()
        proc.wait()
    if proc.returncode or frames(tmp)!=high-first+1:
        raise RuntimeError('Incomplete chapter')
    tmp.replace(dest)
    print(src.stem,frames(dest),flush=True)
    return dest


def assemble(origin,chain):
    if not chain:
        raise ValueError('No sealed chapters')
    OUTPUT.mkdir(exist_ok=True)
    chapters=[chapter(chain[:i+1],origin) for i in range(len(chain))]
    listing=chapters[0].parent/(origin+'.partial')
    listing.write_text(''.join(f"file '{p.name}'\n" for p in chapters),encoding='utf8')
    dest=OUTPUT/('Yeni-genler.mp4' if origin=='fresh' else 'Devralinan-soy.mp4')
    tmp=TEMP/(origin+'-all.mp4')
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','1',
        '-i',str(listing),'-c','copy','-movflags','+faststart',str(tmp)],check=True)
    listing.unlink()
    if frames(tmp)!=chain[-1][1]+1:
        raise ValueError('Not one frame per tick')
    tmp.replace(dest)
    print(dest,frames(dest),flush=True)


if __name__=='__main__':
    from reef.trials import priority
    priority()
    cv2.setNumThreads(1)
    parser=argparse.ArgumentParser()
    parser.add_argument('origin',choices=tuple(ORIGIN))
    parser.add_argument('--preview',type=int)
    parser.add_argument('--follow',type=int)
    args=parser.parse_args()
    origin=args.origin
    if args.preview is not None:
        chain=catalog(origin)
        f=next(scan(chain,args.preview,args.preview))
        render(background(chain,origin),f).save(TEMP/(origin+'.png'))
    elif args.follow:
        from time import sleep
        cut=0
        while True:
            chain=catalog(origin)
            for i in range(cut,len(chain)):
                chapter(chain[:i+1],origin)
                cut=i+1
            if chain:
                end=chain[-1][1]
                row=next(scan(chain,end,end))
                if end>=args.follow or not (row['pop']+row['eggs']):
                    assemble(origin,chain)
                    break
            sleep(20)
    else:
        assemble(origin,catalog(origin))
