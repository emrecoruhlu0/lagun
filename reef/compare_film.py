"""Draw the paired channel animation from verified, time-aligned observations."""
import argparse
from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright

from .playback import ROOT
from .trials import priority

FPS=24
BASE=ROOT.parent
SCENES=[
    (35800,35998,2,.8,'İlk 35.999 adım',
     'İki kayıtta da aynı canlılar var. Batı ve doğu koylarının desteklediği özellikler farklı.',0),
    (36000,36258,2,.6,'Geçit açılıyor',
     'Her 180 adımda canlıların yaklaşık %5’i koy değiştiriyor. İki kayıtta yalnızca eş seçimi kuralı farklı.',0),
    (38640,38640,1,4.9,'İlk doğrulama',
     'Solda iki grup kendi içinde üremeyi sürdürüyor. Sağda farklı gruplar birbirleriyle de eşleşiyor.',0),
    (53800,54000,2,2.1,'Benzer özellik farkı',
     'İki koşulda da turkuaz ve turuncu gruplar belirgin. Peki soy ağaçları ne kadar karıştı?',0),
    (54000,54000,1,6.5,'Soy kökenine bak',
     'Solda farklı gruplar 60 kez karşılaştı ve hiç eşleşmedi. Sağda 20 karşılaşmanın hepsi eşleşmeyle sonuçlandı.',1)
]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    priority()
    with sync_playwright() as pp:
        browser=pp.chromium.launch()
        page=browser.new_page(viewport={'width':1600,'height':914},reduced_motion='reduce')
        page.goto((BASE/'Bogaz-Gecit.html').as_uri())
        page.wait_for_load_state('networkidle')
        page.wait_for_selector('#loading',state='hidden')
        page.add_script_tag(path=str(ROOT/'static/comparison.js'))
        page.evaluate('()=>setupMovie()')
        def show(t,title,msg,layer):
            page.evaluate('a=>filmFrame(a)',[t,title,msg,layer])
        show(54000,*SCENES[-1][4:])
        assert page.inner_text('#ok0')=='0 / 60'
        assert page.inner_text('#ok1')=='20 / 20'
        assert page.evaluate('document.querySelector(".filmFoot").getBoundingClientRect().bottom<=innerHeight')
        page.screenshot(path=BASE/'Bogaz-karsilastirma.png')
        if args.preview:
            browser.close()
            return
        movie=BASE/'Bogaz-Gecit.mp4'
        proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe',
            '-framerate',str(FPS),'-vcodec','mjpeg','-i','-','-c:v','libx264','-threads','3',
            '-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],
            stdin=subprocess.PIPE)
        try:
            for start,end,step,hold,title,msg,layer in SCENES:
                for t in range(start,end+1,step):
                    show(t,title,msg,layer)
                    data=page.screenshot(type='jpeg',quality=94)
                    proc.stdin.write(data)
                for _ in range(round(hold*FPS)):
                    proc.stdin.write(data)
        finally:
            proc.stdin.close()
            browser.close()
            assert proc.wait()==0
        print(movie.name,movie.stat().st_size,'bytes')


if __name__=='__main__':
    main()
