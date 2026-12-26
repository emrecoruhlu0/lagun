"""A synchronized video of one real animal and its brain during steps 68,930–69,000."""
import subprocess
import sys
from playwright.sync_api import sync_playwright
from .viewer import BASE,ROOT

STYLE="""
body{display:grid;grid-template-rows:112px 1fr 72px;grid-template-columns:42% 58%}
body>header,body>footer,aside,.tools,.caption,.camera,#forms,#places,#key,
.mindBtns,#unit,#pin,.mindHead,.mindFoot,.micro,#note{display:none!important}
main{grid-row:2;grid-column:1;display:block}
#stage{width:100%;height:100%}
#mind{grid-row:2;grid-column:2;position:static;width:100%;height:100%;margin:0;max-height:none;
  overflow:hidden;border:0;border-radius:0;box-shadow:none;border-left:1px solid #294553}
#neuralStats{display:flex;justify-content:center;gap:26px;height:62px;padding:0}
#neuralStats,#neuralStats b{font-size:17px}
#networkBody{display:block;border-bottom:0}
#wiring{height:544px}
#readout{border-left:0;border-top:1px solid #274454;padding:22px 26px}
#outputs{display:flex;margin:0;gap:26px}
#outputs button{font-size:17px;gap:14px}
#outputs i{height:9px}
#banner,#legendBar{display:flex;align-items:center;grid-column:1/3;padding:0 38px;gap:25px}
#banner{grid-row:1;border-bottom:1px solid #284757}
#banner strong{font-weight:600;font-size:32px}
#banner span{color:#8fb2c4;font-size:20px}
#legendBar{grid-row:3;border-top:1px solid #284757;color:#b0c6d3;font-size:17px}
#legendBar i{height:11px;width:11px;margin-right:10px}
#frameNo{font-size:26px;color:#6eebce;margin-left:auto}
#progress{position:absolute;bottom:71px;height:4px;background:#71edc2;left:0}
"""
INIT="""async()=>{
  const banner=document.createElement('div'),leg=document.createElement('div')
  banner.id='banner';leg.id='legendBar'
  banner.innerHTML='<strong>Vatoz #12475</strong><span>Ufuk Denizi · 115. nesil</span><b id="frameNo"></b>'
  leg.innerHTML='<span style="margin-right:auto">Aynı canlının hareketi ve karar anındaki sinir ağı</span>'+dot(posColor,'Pozitif ağırlık')+dot(negColor,'Negatif ağırlık')+'<div id="progress"></div>'
  document.body.append(banner,leg)
  $('mind').open=true
  show(data.frames.length-71)
  pick(12475,true)
  ocean.radius=12.7;ocean.el=.78
  await new Promise(resolve=>requestAnimationFrame(resolve))
}"""
FRAME="""({n,sub})=>{
  const k=data.frames.length-71+n
  if(!sub){
    show(k)
    netSource={inputs:current().inputs,networks:data.networks}
    setBrain(12475)
    const t=current().m.t
    put('frameNo',fmt(t)+'. adım')
  }
  const f=current()
  $('progress').style.width=(n+sub)/70*100+'%'
  ocean.az=.2+(n+sub)*.009
  ocean.draw(f,data.frames[k+1]||f,sub)
}"""


def film(preview=False):
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu'])
        p=b.new_page(viewport=dict(width=1600,height=900))
        p.goto((BASE/'raporlar/Ufuk-3D.html').as_uri())
        p.locator('#wait').wait_for(state='hidden')
        p.add_style_tag(content=STYLE)
        p.evaluate(INIT)
        if preview:
            p.evaluate(FRAME,dict(n=70,sub=0))
            p.screenshot(path=str(BASE/'medya/Ufuk-Beyin.png'))
            b.close()
            return
        temp=ROOT/'film.partial.mp4'
        cmd=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24',
             '-vcodec','mjpeg','-i','-','-vf','tpad=stop_mode=clone:stop_duration=1',
             '-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',str(temp)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
            for t in range(281):
                p.evaluate(FRAME,dict(n=t//4,sub=t%4/4))
                ff.stdin.write(p.screenshot(type='jpeg',quality=94))
                if t%80==0:
                    print(t,flush=True)
            ff.stdin.close()
            assert ff.wait()==0
        temp.replace(BASE/'medya/Ufuk-Beyin.mp4')
        b.close()


if __name__=='__main__':
    film('--preview' in sys.argv)
