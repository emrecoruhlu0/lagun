"""Browser checks of the standalone HTML and of an isolated local save directory."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright
from .viewer import Lab,server,BASE,ROOT


def ready(p):
    p.locator('#wait').wait_for(state='hidden')
    p.locator('button[data-arm=A]:enabled').wait_for()
    assert p.evaluate('!!data && !busy && !running')


def static(p):
    p.goto((BASE/'raporlar/Dallar-3D.html').as_uri())
    ready(p)
    assert p.evaluate('arm==="G" && last().m.t===54000 && ocean.network.visible')
    p.screenshot(path=str(BASE/'medya/Dallar-G.png'))
    p.click('#focus')
    assert p.evaluate('!!ocean.follow && !document.getElementById("inspect").hidden')
    p.screenshot(path=str(BASE/'medya/Dallar-yakin.png'))
    p.click('#clear')
    p.click('#topview')
    p.click('#side')
    p.click('#reset')
    p.mouse.move(250,325)
    p.mouse.down()
    p.mouse.move(370,393,steps=3)
    p.mouse.up()
    p.mouse.wheel(0,150)
    p.click('#toggle')
    assert not p.evaluate('ocean.network.visible')
    p.click('#toggle')
    p.click('#traces')
    p.click('#last')
    p.wait_for_function('i>data.frames.length-101')
    p.evaluate('pause()')
    assert p.evaluate('ocean.tracks.visible')
    p.click('button[data-arm=F]')
    ready(p)
    assert p.evaluate('current().m.t===47624 && current().m.pop===0 && arm==="F"')
    p.click('#slow')
    ready(p)
    assert p.evaluate('arm==="F2" && last().m.t===54000 && document.getElementById("note").hidden')
    p.evaluate('show(nearest(data.frames,48000))')
    p.wait_for_timeout(180)
    p.screenshot(path=str(BASE/'medya/Dallar-F.png'))
    p.evaluate('''()=>{
        const pt=current().b[0]
        const q=new V(pt[0]/10-75,-pt[2]/10,pt[1]/10-45).project(ocean.camera)
        const rect=ocean.canvas.getBoundingClientRect()
        ocean.hit({clientX:rect.left+rect.width*(q.x+1)/2,clientY:rect.top+rect.height*(1-q.y)/2})
    }''')
    assert p.evaluate('!!floraID && !document.getElementById("inspect").hidden')
    p.click('#clear')
    p.click('#fast')
    ready(p)
    p.evaluate('show(nearest(data.frames,46000))')
    p.click('button[data-arm=A]')
    ready(p)
    assert p.evaluate('current().m.t===46000 && arm==="A" && last().m.t===54000')
    for metric in ('gen','z','observed','pop','energy','plants','grazed','association','seedbank','guard'):
        p.select_option('#metric',metric)
    p.click('#food')
    assert not p.evaluate('ocean.food.visible')
    p.locator('#plot').click(position=dict(x=18,y=26))
    assert p.evaluate('current().m.t<47000')
    p.set_viewport_size(dict(width=390,height=844))
    p.wait_for_timeout(350)
    p.screenshot(path=str(ROOT/'mobile.png'))
    assert p.evaluate('document.body.scrollWidth<=390')
    print('All four replays, endpoints, charts, camera, focus, plants, mobile passed')


def live(p):
    with TemporaryDirectory() as tmp,server(Lab(Path(tmp))) as http:
        thr=Thread(target=http.serve_forever,daemon=True)
        thr.start()
        try:
            p.goto(f'http://127.0.0.1:{http.server_port}/')
            ready(p)
            assert p.evaluate('current().m.t===45000')
            p.click('#step100')
            ready(p)
            assert p.evaluate('current().m.t===45100 && current().m.lessons>0')
            p.click('#save')
            ready(p)
            assert len(list(Path(tmp).glob('*.afg.gz')))==1
            p.click('#load')
            ready(p)
            assert p.evaluate('current().m.t===45100')
            p.click('button[data-arm=F]')
            ready(p)
            assert p.evaluate('current().m.t===45000')
            p.select_option('#saved','47624')
            p.click('#load')
            ready(p)
            assert p.evaluate('current().m.state==="extinct"')
            p.click('#slow')
            ready(p)
            assert p.evaluate('current().m.t===45000 && arm==="F2"')
            p.click('button[data-arm=G]')
            ready(p)
            assert p.evaluate('current().m.t===45100 && arm==="G"')
            print('Live AFG stepping, save/load, independent paused arms and extinction passed')
        finally:
            http.shutdown()
            thr.join(3)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--live',action='store_true')
    args=parser.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
        p=browser.new_page(viewport={'width':1480,'height':946})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:160]) if m.type=='error' else None)
        (live if args.live else static)(p)
        assert not errors,errors
        browser.close()
