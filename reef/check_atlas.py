"""Check all sampled counts, camera controls and local map creation in Chromium."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright

from .ocean import MAPS, experiment
from .playback import Session, ROOT
from .viewer import server_for


def visit(browser, url, live):
    page = browser.new_page(viewport={'width':1440, 'height':900}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda line: errors.append(line.text) if line.type == 'error' else None)
    page.set_default_timeout(12000)
    page.goto(url)
    page.wait_for_selector('#loading', state='hidden')
    assert not errors, errors
    def click(selector):
        page.locator('#'+selector).click()
    def wait(condition):
        page.wait_for_function('()=>!working && (' + condition + ')')
    assert page.is_visible('#sea') and not page.is_visible('#west')
    assert page.inner_text('#total')=='116'
    if live:
        click('settings')
        assert not page.is_visible('#f-contact')
        page.select_option('#f-terrain', 'ridge')
        page.fill('#f-map_seed', '112')
        page.fill('#f-currents', '0')
        click('new')
        wait("sim.config.terrain==='ridge' && sim.config.map_seed===112 && at().census.tide===0")
        click('next')
        wait('at().t===1')
        click('settings')
        click('save')
        wait('sim.saved')
        click('settings')
        page.select_option('#f-terrain','delta')
        click('new')
        wait("sim.config.terrain==='delta'")
        click('settings')
        click('load')
        wait("at().t===1 && sim.config.terrain==='ridge' && chart.name===sim.atlas.name")
        click('chapters')
        page.fill('#budget','43')
        page.locator('[data-go=""]').click()
        wait('at().t===44 && !playing')
        assert page.evaluate('()=>chart.track.map(r=>r[0])') == [0,20,40]
    else:
        for key in MAPS:
            page.select_option('#mapChoice', key)
            wait(f"sim.config.terrain==='{key}'")
            assert page.evaluate("""()=>sim.frames.every((f,i)=>{
              const p=f.pools[0], sum=k=>f.census.zones.reduce((n,r)=>n+r[k],0)
              return sum('pop')===p.a.length && sum('plants')===p.p.length &&
                sum('eggs')===p.e.length && sum('births')===f.born && (!i || f.t>sim.frames[i-1].t)
            })""")
            assert page.evaluate('()=>sim.frames.at(-1).t===6000')
            assert page.evaluate('()=>sim.history.every(r=>r.mixes===0 && !r.first)')
            click('next')
        assert page.inner_text('#tick') == '3'
        click('compare')
        page.wait_for_selector('#mapGrid[data-ready]')
        page.mouse.move(0,0)
        page.locator('#modal').screenshot(path=ROOT.parent/'medya/Takimada-haritalar.png')
        if page.locator('#trialsBtn').count():
            click('trialsBtn')
            assert page.locator('#trialGrid tbody tr').count()==9
            page.mouse.move(0,0)
            page.locator('#modal').screenshot(path=ROOT.parent/'medya/Takimada-deneyler.png')
            if page.locator('#recoverBtn').count():
                click('recoverBtn')
                wait("sim.record==='recovery' && at().t===1900")
                assert page.inner_text('#total')=='20'
                assert page.evaluate('()=>sim.frames.at(-1).pools[0].a.length')==427
                assert page.input_value('#mapChoice')=='recovery'
                click('cohort')
                assert page.locator('.cohortPerson').count()==20
                assert page.locator('.cohortPerson.shared').count()==8
                assert page.locator('.cohortPerson.lost').count()==4
                page.mouse.move(0,0)
                page.locator('#modal').screenshot(path=ROOT.parent/'medya/Takimada-atalar.png')
                page.locator('.cohortPerson.shared').first.click()
                assert page.input_value('#seek')=='1900' and page.is_visible('#family')
                click('bioTab')
                click('compare')
            else:
                click('backMaps')
            page.wait_for_selector('#mapGrid[data-ready]')
        page.locator('[data-route="delta"]').click()
        wait("sim.config.terrain==='delta' && at().t===6000")
        assert page.inner_text('#total')=='375'
        click('chapters')
        page.locator('[data-idx="0"]').click()
        assert page.inner_text('#tick')=='0'
        click('play')
        wait('at().t>2')
        click('play')
        click('reset')
        page.select_option('#mapChoice','atoll')
        wait("sim.config.terrain==='atoll'")
    if not live:
        page.evaluate('()=>go(4000)')
    click('heatOn')
    assert page.is_visible('#heatScale')
    assert page.evaluate('()=>chart.heat.total===samplesThrough(at().t).reduce((n,r)=>n+r[1].length,0)')
    if not live:
        assert page.evaluate('()=>samplesThrough(at().t).length===20')
        assert page.evaluate('()=>samplesThrough(at().t)[0][0]===3620')
        page.evaluate('()=>go(0)')
        assert page.evaluate('()=>chart.heat.total===116')
    click('heatOn')
    click('near')
    assert page.evaluate('()=>camera.z===1.5')
    box = page.locator('#sea').bounding_box()
    def move(x,y):
        page.mouse.move(box['x']+box['width']*x, box['y']+box['height']*y)
    move(.45,.42)
    page.mouse.down()
    move(.63,.51)
    page.mouse.up()
    assert page.evaluate('()=>camera.x<75 && camera.y<45')
    page.mouse.wheel(0,-180)
    wait('camera.z>1.5')
    click('fit')
    for k in ('lifeOn','plantsOn','driftOn','namesOn'):
        click(k)
        click(k)
    page.locator('#zones button').nth(2).click()
    assert 'Tohum ağırlığı' in page.inner_text('#report')
    click('clearZone')
    click('statsTab')
    click('criteria')
    click('close')
    click('bioTab')
    a=page.evaluate('()=>at().pools[0].a.find(a=>a[1]>4000 && a[1]<10000 && a[2]>2000 && a[2]<6000)')
    move(a[1]/15000, a[2]/9000)
    page.mouse.down()
    page.mouse.up()
    assert page.is_visible('#family') and '#' in page.inner_text('#family h2')
    assert page.evaluate('()=>trailOf(chosen).length>0')
    click('trail')
    assert not page.evaluate('()=>followTrail')
    click('trail')
    click('bioTab')
    click('mapHelp')
    click('close')
    page.mouse.move(0,0)
    if not live:
        page.evaluate('()=>go(6000)')
        page.screenshot(path=ROOT.parent/'medya/Takimada.png',full_page=True)
        page.evaluate("()=>loadMap('delta',6000)")
        click('plantsOn')
        click('lifeOn')
        click('heatOn')
        page.mouse.move(0,0)
        page.screenshot(path=ROOT.parent/'medya/Takimada-yogunluk.png',full_page=True)
        click('heatOn')
    for w,h in [(1366,768),(1200,800),(768,1024),(390,844),(360,750)]:
        page.set_viewport_size({'width':w,'height':h})
        page.wait_for_timeout(90)
        assert page.evaluate('()=>document.body.scrollWidth<=innerWidth')
        assert page.evaluate("()=>$('play').getBoundingClientRect().bottom<=innerHeight"), (w,h)
    assert not errors,errors
    page.close()


def main():
    with sync_playwright() as pp, TemporaryDirectory() as folder:
        browser=pp.chromium.launch(headless=True)
        visit(browser,(ROOT.parent/'raporlar/Takimada.html').as_uri(), False)
        print('Offline replay and all census rows verified', flush=True)
        with server_for(Session(experiment(),folder=Path(folder))) as srv:
            thread=Thread(target=srv.serve_forever,daemon=True)
            thread.start()
            try:
                visit(browser,f'http://127.0.0.1:{srv.server_port}/',True)
            finally:
                srv.shutdown()
        print('Live map creation, save, reload, camera and mobile controls verified')
        browser.close()


if __name__=='__main__':
    main()
