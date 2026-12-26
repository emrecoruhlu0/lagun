"""Record the three one-step windows from the offline simulation, with captions."""
import subprocess
from playwright.sync_api import sync_playwright
from .playback import ROOT
from .trials import priority

CSS = """
body{margin:0;display:block;background:radial-gradient(ellipse at 30% 30%,#14333a,#06151c 80%)}
.shell, .mapZoom, #location {display:none!important}
#screen{width:1410px;margin:auto}
#filmHead,#filmTail{display:flex;align-items:center;justify-content:space-between;height:77px}
#filmHead{font:32px Georgia;color:#f2f7ec}
#filmHead small{font:600 15px Segoe UI;letter-spacing:2px;color:#65e7ca;margin-right:20px}
#filmHead b{margin-left:10px;font:25px Consolas;color:#fff}
#meters{display:flex;gap:27px;font:18px Segoe UI;color:#95bfc0}
#filmTail{color:#e8f4ee;font-size:22px}
#filmTail span:last-child{font:18px Georgia;color:#8cc7bc}
#viewport{width:1410px;box-shadow:0 0 0 1.5px #386565}
"""

SCENES = [
    ('atoll', 1, '116 kurucu, altı yaşam alanı. Canlılar resiflerin ve bitkilerin üstünden geçebiliyor.', False),
    ('delta', 2981, 'Akıntılar kanallar boyunca kıvrılıyor. Yumurtalar açılana kadar yerinde kalıyor.', True),
    ('ridge', 5881, 'Sırtlar Denizi’nde soylar 17. nesle ulaştı. Üç koşuda da türleşme doğrulanmadı.', False),
    ('delta', 5881, 'Çatal Delta 375 canlıyla en kalabalık harita oldu. Her haritayı aynı kurucularla bir kez denedik.', False)
]


def main():
    priority()
    with sync_playwright() as pp:
        browser = pp.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width':1600,'height':1000},reduced_motion='reduce')
        page.goto((ROOT.parent/'raporlar/Takimada.html').as_uri())
        page.wait_for_selector('#loading',state='hidden')
        page.add_style_tag(content=CSS)
        page.evaluate("""()=>{
          const box=document.createElement('div')
          box.id='screen'
          box.innerHTML='<div id="filmHead"><span><small>TAKIMADA</small><span id="place"></span></span><div id="meters"></div></div><div id="filmTail"><span id="caption"></span><span>Lagün  /  Evrim laboratuvarı</span></div>'
          document.body.append(box)
          box.insertBefore($('viewport'),$('filmTail'))
          window.renderFrame=t=>{
            current=previousOrEqual(sim.frames,t,'t')
            if(at().t!==t)throw Error('Missing frame')
            $('meters').innerHTML=['Adım','Canlı','Doğum','Nesil'].map((s,i)=>'<span>'+s+'<b>'+n([t,at().pools[0].a.length,at().born,at().gen][i])+'</b></span>').join('')
            drawOcean()
          }
        }""")
        path=ROOT.parent/'medya/Takimada.mp4'
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','20',
             '-vcodec','mjpeg','-i','-','-c:v','libx264','-threads','3','-preset','fast','-crf','17',
             '-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for idx,(name,start,caption,flow) in enumerate(SCENES):
                page.evaluate("""async ([key,start,text,flow,i])=>{
                  await loadMap(key,start)
                  show('place',chart.name)
                  show('caption',text)
                  $('driftOn').setAttribute('aria-pressed',String(flow))
                  $('namesOn').setAttribute('aria-pressed',String(i!==1))
                }""",[name,start,caption,flow,idx])
                for t in range(start,start+120):
                    page.evaluate('t=>window.renderFrame(t)',t)
                    data=page.screenshot(type='jpeg',quality=94)
                    proc.stdin.write(data)
                proc.stdin.write(data*10)
                if not idx:
                    page.screenshot(path=ROOT/'experiments'/'takimada'/'film.png')
                print(name,start+119,flush=True)
        finally:
            proc.stdin.close()
            rc=proc.wait()
            browser.close()
        assert not rc


if __name__=='__main__':
    main()
