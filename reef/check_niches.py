"""Exercise the niche laboratory on loopback and the comparison from a local file."""
from dataclasses import replace
from tempfile import TemporaryDirectory
from threading import Thread
import argparse

from playwright.sync_api import sync_playwright
from .playback import Session, ROOT
from .ocean import experiment
from .viewer import server_for


def load(browser,url):
    p=browser.new_page(viewport={'width':1440,'height':925},reduced_motion='reduce')
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('console',lambda line:errors.append(line.text) if line.type=='error' else None)
    p.set_default_timeout(22000)
    p.goto(url)
    return p,errors


def laboratory(browser,url,final):
    p,errors=load(browser,url)
    p.wait_for_selector('#nicheTab')
    def ready(condition):
        p.wait_for_function('()=>!working&&('+condition+')')
    ready('sim.config.niches')
    assert p.is_visible('#dietScatter')
    p.click('#learnNiche')
    p.click('#close')
    p.click('[data-trait="3"]')
    assert p.inner_text('#layerName')=='Besin işleme'
    p.click('#settings')
    p.select_option('#f-mode','nursery')
    p.click('summary')
    p.fill('#g-jaw','0.7')
    p.fill('#g-selectivity','0.8')
    p.click('#new')
    ready("sim.config.mode==='nursery' && sim.meta[1].niche.jaw===.7")
    p.click('#next')
    ready('at().t===1')
    p.evaluate('()=>selectAnimal(1)')
    p.click('.forageDetails summary')
    assert '0,700' in p.inner_text('.forageDetails')
    p.click('#settings')
    p.click('#save')
    ready('sim.saved')
    p.click('#settings')
    p.click('#f-niches')
    assert p.input_value('#f-mode')=='linked'
    p.click('#new')
    ready('!sim.config.niches')
    assert not p.is_visible('#nicheTab')
    p.click('#settings')
    p.click('#load')
    ready("sim.config.mode==='nursery' && at().t===1")
    if final:
        p.click('#settings')
        assert p.locator('#savedSeas option').count()==12
        p.select_option('#savedSeas', label='Sırtlar Denizi · İki besin · 18.000')
        p.click('#continueSea')
        ready("at().t===18000 && sim.config.terrain==='ridge'")
        p.click('[data-trait="3"]')
        p.mouse.move(0,0)
        p.screenshot(path=ROOT.parent/'medya/Nisler-canli.png',full_page=True)
        p.click('#next')
        ready('at().t===18001')
    for width in (1366,390,360):
        p.set_viewport_size({'width':width,'height':800})
        p.wait_for_timeout(120)
        assert p.evaluate('()=>document.body.scrollWidth<=innerWidth')
    assert not errors,errors
    p.close()
    print('Live traits, map, genome, settings, save and restore verified',flush=True)


def replay(browser):
    p,errors=load(browser,(ROOT.parent/'raporlar/Nisler.html').as_uri())
    p.wait_for_selector('#loading',state='hidden')
    assert p.inner_text('#time')=='18.000'
    for key in ('atoll','delta','ridge'):
        p.click(f'[data-map="{key}"]')
        assert p.evaluate('()=>active.niche.frames.length===121 && active.control.frames.length===121')
        assert p.evaluate('()=>active.niche.frames.every(f=>f.niche.observed===f.niche.diet.reduce((n,v)=>n+v,0))')
        p.click('#first')
        assert p.inner_text('#time')=='6.000'
        assert p.evaluate("()=>JSON.stringify(active.control.frames[0].a)===JSON.stringify(active.niche.frames[0].a)")
        p.click('#last')
    p.click('#play')
    p.wait_for_function('()=>current>1 && current<120')
    p.click('#play')
    for q in ('obs','fit','count','gen','gap'):
        p.select_option('#quantity',q)
        p.click('#trend')
    p.click('#criteria')
    p.click('#close')
    p.click('#how')
    p.click('#close')
    p.click('[data-jump="atoll"]')
    p.mouse.move(0,0)
    assert p.inner_text('#time')=='18.000'
    p.screenshot(path=ROOT.parent/'medya/Nisler.png',full_page=True)
    for width in [1366,820,390,360]:
        p.set_viewport_size({'width':width,'height':820})
        p.wait_for_timeout(120)
        assert p.evaluate('()=>document.body.scrollWidth<=innerWidth'),width
    assert not errors,errors
    p.close()
    print('Six playback tracks and all 726 observations verified',flush=True)


def main():
    a=argparse.ArgumentParser()
    a.add_argument('--quick',action='store_true')
    opts=a.parse_args()
    with TemporaryDirectory() as folder, sync_playwright() as pp:
        b=pp.chromium.launch(headless=True)
        with server_for(Session(replace(experiment(),niches=True),folder=folder)) as srv:
            thread=Thread(target=srv.serve_forever,daemon=True)
            thread.start()
            try:
                laboratory(b,f'http://127.0.0.1:{srv.server_port}/',not opts.quick)
            finally:
                srv.shutdown()
        if not opts.quick:
            replay(b)
        b.close()


if __name__=='__main__':
    main()
