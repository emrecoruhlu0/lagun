"""Exercise the offline file, check decisions against the Python brain, and test live saves."""
import argparse
import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright
from brain import EvolvableBrain
from .viewer import Lab,server,BASE,ROOT


def ready(p):
    p.locator('#wait').wait_for(state='hidden',timeout=60000)
    p.locator('button[data-arm=A]:enabled').wait_for(timeout=60000)
    assert p.evaluate('!!data && !busy && !running')


def verify_brain(p):
    g,x,y=p.evaluate("""()=>{
        const {g,series}=activeNet
        return [g,Array.from(series[0].slice(0,g[0])),Array.from(series[3].slice(g[0],g[0]+g[1]))]
    }""")
    b=EvolvableBrain()
    b.input_size,b.output_size,b.nodes,edges=g
    b.connections={(a,c):w for a,c,w in edges}
    b.compile_edges()
    np.testing.assert_allclose(y,b.forward(x),atol=1.e-12,rtol=1.e-12)
    print(p.inner_text('#who'),y,flush=True)


def static(p):
    p.goto((BASE/'raporlar/Ufuk-3D.html').as_uri())
    ready(p)
    assert p.evaluate('arm==="V" && last().m.t===69000 && ocean.morphs.every(x=>x.count)')
    p.screenshot(path=str(BASE/'medya/Ufuk-3D.png'))
    for j in (0,2,3,1):
        p.locator('#forms button').nth(j).click()
        assert p.evaluate('ocean.follow && data.meta[ocean.id][12]')==j
        p.evaluate("document.getElementById('note').hidden=true")
        p.screenshot(path=str(ROOT/f'body{j}.png'))
    p.screenshot(path=str(BASE/'medya/Ufuk-Vatoz.png'))
    p.click('#seeBrain')
    verify_brain(p)
    p.screenshot(path=str(BASE/'medya/Ufuk-Noron.png'))
    p.click('#outputs button:nth-child(2)')
    assert p.evaluate('unit===activeNet.g[0]+1')
    p.click('[data-pass="1"]')
    assert p.evaluate('cycle==1')
    p.click('[data-pass="3"]')
    p.click('#probeAll')
    p.click('#record')
    p.wait_for_function('i<data.frames.length-1')
    p.click('#record')
    verify_brain(p)
    p.click('#another')
    p.click('#returnTo')
    assert p.evaluate('ocean.follow&&ocean.id===netId')
    p.click('#clear')
    p.click('#reset')
    p.locator('#places .place:visible').first.click()
    assert p.evaluate('ocean.radius===99')
    p.click('#topview')
    p.click('#side')
    p.click('#reset')
    p.select_option('#quality','lite')
    p.select_option('#quality','normal')
    p.click('#traces')
    p.click('#last')
    p.wait_for_function('i>data.frames.length-68')
    p.evaluate('pause()')
    assert p.evaluate('ocean.tracks.visible')
    for k in ('G','A','F2'):
        p.click('button[data-arm='+k+']')
        ready(p)
        assert p.evaluate('last().m.t===66000 && data.fork.step===54000')
        p.evaluate('show(data.frames.length-1)')
        p.click('#brain')
        p.locator('#mind').wait_for()
        verify_brain(p)
        p.click('#closeMind')
        p.click('#event')
        assert p.evaluate('current().m.flags.contact')
        if k=='F2':
            p.evaluate("document.getElementById('note').hidden=true")
            p.screenshot(path=str(BASE/'medya/Ufuk-F2.png'))
        for metric in ('gen','z','observed','pop','outside','occupied','seedbank','association'):
            p.select_option('#metric',metric)
    p.click('#food')
    assert not p.evaluate('ocean.food.visible')
    p.click('button[data-arm=V]')
    ready(p)
    for width in (1024,896,390):
        p.set_viewport_size(dict(width=width,height=844))
        p.wait_for_timeout(150)
        p.screenshot(path=str(ROOT/f'mobile{width}.png'))
        assert p.evaluate('document.body.scrollWidth')<=width
    p.click('#brain')
    assert p.evaluate("document.getElementById('mind').scrollWidth<=document.getElementById('mind').clientWidth+1")
    print('Standalone passed',flush=True)


def live(p):
    with TemporaryDirectory() as tmp,server(Lab(Path(tmp))) as http:
        thr=Thread(target=http.serve_forever,daemon=True)
        thr.start()
        try:
            p.goto(f'http://127.0.0.1:{http.server_port}/')
            ready(p)
            assert p.evaluate('arm==="V"&&current().m.t===66000')
            p.click('#step100')
            ready(p)
            assert p.evaluate('current().m.t===66100')
            p.click('#brain')
            verify_brain(p)
            from .routes import possible
            assert p.locator('#routeCount').is_visible()
            # Cross-check the browser's shortest paths against independent timed propagation.
            for g,ids in p.evaluate('Object.values(data.networks).map(g=>[g,Array.from(decisionRoutes(g))])'):
                assert set(ids)==possible(g)
            g,x=p.evaluate('()=>[activeNet.g,Array.from(activeNet.series[0].slice(0,activeNet.g[0]))]')
            from .decisions import brain,decision
            b=brain(g)
            for n in (6,12,3):
                p.click(f'button[data-pass="{n}"]')
                actual,ids=p.evaluate('()=>[Array.from(activeNet.series[cycle].slice(activeNet.g[0],activeNet.g[0]+5)),Array.from(activeNet.routes)]')
                np.testing.assert_allclose(actual,decision(b,x,n),atol=1e-11,rtol=1e-11)
                assert set(ids)==possible(g,n)
                assert p.evaluate('data.rounds')==3
                assert ('ÖNİZLEME' in p.inner_text('#stamp'))==(n!=3)
            for width in (390,1480):
                p.set_viewport_size(dict(width=width,height=946))
                assert p.evaluate("document.getElementById('mind').scrollWidth<=document.getElementById('mind').clientWidth+1")
            p.click('#closeMind')
            p.click('#save')
            ready(p)
            assert len(list(Path(tmp).glob('*.ufuk.gz')))==1
            p.click('#load')
            ready(p)
            assert p.evaluate('current().m.t===66100')
            p.click('button[data-arm=A]')
            ready(p)
            assert p.evaluate('current().m.t===54000')
            p.select_option('#saved','66000')
            p.click('#load')
            ready(p)
            assert p.evaluate('current().m.t===66000')
            p.click('button[data-arm=V]')
            ready(p)
            assert p.evaluate('current().m.t===66100')
            p.select_option('#rounds','6')
            p.click('#branch')
            ready(p)
            assert p.evaluate('data.rounds===6&&current().m.t===66100')
            p.evaluate('advance(2)')
            ready(p)
            p.click('#brain')
            assert p.evaluate('cycle===6 && data.rounds===6')
            p.click('#closeMind')
            p.click('#save')
            ready(p)
            p.click('#load')
            ready(p)
            assert p.evaluate('current().m.t===66102 && data.rounds===6')
            p.select_option('#brainMode','soft')
            p.click('#branch')
            ready(p)
            p.evaluate('advance(3)')
            ready(p)
            p.click('#brain')
            assert p.evaluate('data.brainMode==="soft" && activeNet.trace.length>0')
            g,x,trace,y=p.evaluate('''()=>[activeNet.g,Array.from(activeNet.series[0].slice(0,activeNet.g[0])),
                activeNet.trace,Array.from(activeNet.series[6].slice(activeNet.g[0],activeNet.g[0]+5))]''')
            from .memory import install
            b=brain(g)
            install(b,6,trace,'soft')
            np.testing.assert_allclose(y,b.forward(x),atol=1.e-10,rtol=1.e-10)
            p.click('#muteTrace')
            assert p.evaluate('activeNet.series===activeNet.empty')
            assert 'İZSİZ' in p.inner_text('#stamp')
            p.click('#muteTrace')
            assert p.evaluate('activeNet.series===activeNet.actual')
            p.click('#closeMind')
            p.click('#save')
            ready(p)
            p.click('#load')
            ready(p)
            assert p.evaluate('data.brainMode==="soft" && current().m.t===66105')
            p.select_option('#brainMode','inherit')
            p.click('#branch')
            ready(p)
            p.evaluate('advance(2)')
            ready(p)
            assert p.evaluate("data.brainMode==='inherit' && Object.keys(current().individual).length===current().m.pop")
            assert '6 tur' in p.inner_text('#modeNote')
            p.click('#save')
            ready(p)
            p.click('#load')
            ready(p)
            assert p.evaluate("data.brainMode==='inherit' && current().m.t===66107")
            p.select_option('#brainMode','reward')
            p.click('#branch')
            ready(p)
            p.evaluate('advance(4)')
            ready(p)
            p.evaluate('''()=>{
              const id=Number(Object.keys(current().pulse).find(k=>current().pulse[k].delta.length))
              pick(id,true)
            }''')
            p.click('#brain')
            assert p.locator('.spikeBars button').count()==6
            key,y,events,weights=p.evaluate('''()=>[netId,Array.from(activeNet.series[6]),
                activeNet.pulse.ticks,activeNet.g[3]]''')
            a=next(a for a in http.session.r.w.pools[0].prey if a.id==key)
            b=a.brain
            assert events==b.cell.ticks
            assert sum(len(i) for i,_ in events[1:])==b.cell.count
            np.testing.assert_allclose(y[b.input_size:b.input_size+5],events[-1][1])
            np.testing.assert_allclose([e[2] for e in weights],b._edges[2]+b.cell.before)
            p.locator('.spikeBars button').nth(3).click()
            assert p.evaluate('cycle===4 && !document.querySelector("#spikePanel").hidden')
            p.evaluate('''()=>{
              unit=activeNet.g[2].find(k=>k>=activeNet.g[0]+activeNet.g[1])
              renderBrain()
            }''')
            assert 'Sonraki eşik' in p.inner_text('#unit')
            p.set_viewport_size(dict(width=390,height=844))
            assert p.evaluate("document.getElementById('mind').scrollWidth<=document.getElementById('mind').clientWidth+1")
            p.set_viewport_size(dict(width=1480,height=946))
            p.click('#closeMind')
            p.click('#save')
            ready(p)
            p.click('#load')
            ready(p)
            assert p.evaluate("data.brainMode==='reward' && current().m.t===66111")
            p.select_option('#brainMode','regions')
            p.click('#branch')
            ready(p)
            p.evaluate('advance(3)')
            ready(p)
            p.click('#brain')
            assert p.locator('.spikeBars button').count()==6
            key, ticks, arrivals, edges = p.evaluate('''()=>[netId,activeNet.pulse.ticks,
                 activeNet.pulse.arrivals,activeNet.g[3]]''')
            b = next(a for a in http.session.r.w.pools[0].prey if a.id==key).brain
            assert ticks==b.cell.ticks and arrivals==b.cell.arrivals
            np.testing.assert_allclose([e[2] for e in edges],
                                       (b.cell.weights+b.cell.before)[~b.cell.mask_before])
            assert 'birikimli' in p.inner_text('.circuitNote')
            p.evaluate('''()=>{
                unit=activeNet.g[2].find(k=>k>=activeNet.g[0]+activeNet.g[1])
                renderBrain()
            }''')
            assert 'tur gecikme' in p.inner_text('#unit')
            p.set_viewport_size(dict(width=390,height=844))
            assert p.evaluate("document.getElementById('mind').scrollWidth<=document.getElementById('mind').clientWidth+1")
            p.click('#closeMind')
            p.set_viewport_size(dict(width=1480,height=946))
            p.click('#save')
            ready(p)
            p.click('#load')
            ready(p)
            assert p.evaluate("data.brainMode==='regions' && current().m.t===66114")
            print('Live lab, memory, inheritance, spikes, delays, integrated outputs and round-trip passed')
        finally:
            http.shutdown()
            http.session.close()
            thr.join(3)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--live',action='store_true')
    args=parser.parse_args()
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu'])
        p=b.new_page(viewport={'width':1480,'height':946})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:160]) if m.type=='error' else None)
        (live if args.live else static)(p)
        assert not errors,errors
        b.close()
