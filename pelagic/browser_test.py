"""Headless acceptance checks and optional video of actual contiguous observations."""
import argparse
from math import cos, pi
from pathlib import Path
import subprocess
import threading
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from .viewer import BASE, Lab, server_for

HTML = BASE/'raporlar/Okyanus-3D.html'


def ready(p):
    p.locator('#waiting').wait_for(state='hidden')
    p.locator('#arm:enabled').wait_for()
    assert p.evaluate('!!data && !busy && !running')


def check_live(p):
    with TemporaryDirectory() as saves,server_for(Lab(Path(saves))) as server:
        t = threading.Thread(target=server.serve_forever,daemon=True)
        t.start()
        try:
            p.goto(f'http://127.0.0.1:{server.server_port}/')
            ready(p)
            assert p.evaluate('now().m.t===18000 && now().m.pop===465')
            p.click('#next')
            ready(p)
            assert p.evaluate('now().m.t===18100')
            p.click('#save')
            ready(p)
            assert len(list(Path(saves).glob('*.ocean.gz')))==1
            p.click('#load')
            ready(p)
            assert p.evaluate('now().m.t===18100')
            p.select_option('#point','end')
            p.click('#load')
            ready(p)
            assert p.evaluate('now().m.t>30000')
            p.click('[data-map=delta]')
            ready(p)
            p.select_option('#point','end')
            p.click('#load')
            ready(p)
            assert p.evaluate("now().m.state==='extinct' && now().m.t===23784")
            p.select_option('#point','repeat1')
            p.click('#load')
            ready(p)
            assert p.evaluate('now().m.t===30000 && now().m.pop===498')
            print('Live advance, save, reload and two archive endpoints passed',flush=True)
        finally:
            server.shutdown()
            t.join(3)


def check(p):
    p.goto(HTML.as_uri())
    ready(p)
    assert p.evaluate('sea.fish.count===465 && sea.eggs.count===1')
    p.screenshot(path=str(BASE/'medya/Okyanus-3D.png'))
    p.click('#dive')
    assert p.evaluate('sea.follow && sea.id && !document.getElementById("detail").hidden')
    p.screenshot(path=str(BASE/'medya/Okyanus-yakin.png'))
    p.click('#close')
    p.click('#groups')
    p.click('#fork')
    assert p.evaluate('now().m.t===30000 && now().m.pop===505 && sea.groups')
    p.screenshot(path=str(BASE/'medya/Okyanus-gruplar.png'))
    p.click('#jump')
    assert p.evaluate("now().m.t===36400 && now().m.duration===1200 && now().m.state==='split'")
    p.screenshot(path=str(BASE/'medya/Okyanus-turlesme.png'))
    p.click('#topview')
    p.mouse.move(420,360)
    p.mouse.down()
    p.mouse.move(570,270,steps=4)
    p.mouse.up()
    p.mouse.wheel(0,-100)
    p.click('#side')
    p.click('#trails')
    p.click('#home')
    p.select_option('#chartKind','gen')
    p.select_option('#chartKind','z')
    p.select_option('#chartKind','pop')
    p.click('#endclip')
    p.wait_for_function('index>data.frames.length-101')
    p.evaluate('pause()')
    assert p.evaluate('sea.tracks.visible')
    p.click('#plants')
    assert not p.evaluate('sea.food.visible')
    for key in ('delta','atoll','ridge'):
        p.click(f'[data-map={key}]')
        ready(p)
        for arm in ('control','niche'):
            p.select_option('#arm',arm)
            ready(p)
            assert p.evaluate('[key,arm]',None)==[key,arm]
            assert p.evaluate('now().m.pop===sea.fish.count')
            p.evaluate('show(data.frames.length-1)')
            assert p.evaluate('now().m.t')==dict(ridge=45000,atoll=30000,delta=23784 if arm=='niche' else 30000)[key]
    p.set_viewport_size(dict(width=390,height=844))
    p.evaluate('show(0)')
    p.wait_for_timeout(350)
    assert p.evaluate('document.body.scrollWidth<=390')
    p.screenshot(path=str(BASE/'pelagic/phone.png'))
    print('Portable replay, all six arms, mobile, camera and trails passed',flush=True)


def video(p):
    p.goto(HTML.as_uri())
    ready(p)
    p.click('#groups')
    p.click('#plants')
    path = BASE/'medya/Okyanus-3D.mp4'
    with subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe',
                           '-vcodec','mjpeg','-framerate','12','-i','-','-an','-vcodec','libx264',
                           '-preset','veryfast','-threads','3','-crf','17','-pix_fmt','yuv420p',
                           '-movflags','+faststart',str(path)],stdin=subprocess.PIPE) as encoder:
        for start,n in [(18000,80),(29900,100),(36320,100)]:
            for k in range(n+1):
                angle = .43*cos(pi*k/n)
                p.evaluate("""([t,az])=>{
                 sea.az=az
                 sea.el=.42+.13*Math.abs(az)
                 sea.radius=216
                 show(closest(t))
                 if(now().m.t!==t)throw Error('Missing step '+t)
                }""",[start+k,angle])
                frame = p.screenshot(type='jpeg',quality=93)
                encoder.stdin.write(frame)
                if k in (0,n):
                    for _ in range(6):
                        encoder.stdin.write(frame)
            print('Video segment',start,n,flush=True)
        encoder.stdin.close()
        assert encoder.wait()==0


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--video',action='store_true')
    parser.add_argument('--live',action='store_true')
    args = parser.parse_args()
    errors = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
        p = b.new_page(viewport={'width':1440,'height':900})
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.on("console",lambda e:errors.append(e.text[:200]) if e.type=='error' else None)
        (video if args.video else check_live if args.live else check)(p)
        b.close()
    assert not errors,errors
