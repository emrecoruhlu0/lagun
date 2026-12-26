"""Read-only checks of the timeline plus a new throwaway live branch."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright,expect
from .viewer import BASE,Lab,server
from .check_ui import ready
from .journal import readonly
from contextlib import closing


def browse(p,url,live):
    p.goto(url)
    # Check a real, completely logged fork.
    p.locator('#numbers b').first.wait_for(timeout=60000)
    assert p.locator('#trials tr').count()==4
    p.locator('#trials button').last.click()
    expect(p.locator('#step')).to_have_value('66611')
    assert p.locator('#numbers b').nth(2).inner_text()=='14'
    p.select_option('#select',label='A · Referans · 1.024 · Deney')
    p.locator('#dashboard').wait_for()
    assert p.input_value('#step')=='67000'
    assert p.locator('#numbers b').first.inner_text()=='1.023'
    assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p.click('#previous')
    assert p.input_value('#step')=='66999'
    p.fill('#step','66120')
    p.click('#go')
    assert p.input_value('#step')=='66120'
    p.click('#next')
    assert p.input_value('#step')=='66121'
    p.select_option('#metric','3')
    p.wait_for_timeout(700)
    assert p.evaluate("document.getElementById('note').hidden")
    assert p.evaluate('''()=>{const c=document.getElementById("map");return c.getContext("2d").getImageData(0,0,c.width,c.height).data.some(x=>x>0)}''')
    if not live:
        p.set_viewport_size(dict(width=1440,height=1320))
        p.evaluate('window.scrollTo(0,0)')
        p.screenshot(path=str(BASE/'history'/'preview.png'))
    p.set_viewport_size(dict(width=390,height=844))
    assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p.set_viewport_size(dict(width=1440,height=950))
    if not live:
        for i in range(0,p.locator('#select option').count()):
            p.select_option('#select',str(i))
            p.locator('#dashboard').wait_for()
            assert p.evaluate('rows.length>0 && rows.every((x,j)=>!j||x[0]===rows[j-1][0]+1)')
            assert p.evaluate("""rows.every((r,i)=>{
                let n=0;for(let j=240*i;j<240*i+240;j++)n+=heat[j]
                return n===r[1]
            })""")
            if p.evaluate("group.balanceStage===4"):
                expect(p.locator('#title')).to_contain_text('Denge')
                expect(p.locator('#details')).to_contain_text('engellenen yaklaşma')
                if p.evaluate("group.key.startsWith('V-Bal4-')"):
                    expect(p.locator('#chain')).to_be_visible()
            if p.evaluate('!!group.geography'):
                assert p.evaluate("rows.every((line,j)=>census[j].groups[0][0]===line[1] && census[j].groups.slice(3).every((q,k)=>q[0]===line[15].forms[k]))")
                expect(p.locator('#populationPanel')).to_be_visible()
                if p.evaluate('group.webVersion>=2'):
                    p.select_option('#metric','17')
                    assert p.evaluate('rows.every(r=>r[17]===r[15].web.small.pop.reduce((a,n)=>a+n,0))')
                    assert p.evaluate('rows[0][22]===0&&rows[0][23]===0')
                    if p.evaluate('group.mobileStage>=2'):
                        p.select_option('#metric','24')
                        assert p.evaluate('rows.every(r=>r[24]<=r[17])')
                    if p.evaluate("group.experiment==='race'"):
                        assert p.evaluate("rows.every(r=>r[17]<=r[15].web.room[1])")
                        idx=p.evaluate("rows.findIndex(r=>r[15].web.small.events.some(e=>e[0]==='burst'))")
                        if idx>=0 or not p.evaluate('!!group.founders'):
                            assert idx>=0
                            p.evaluate("i=>show(i)",idx)
                            expect(p.locator('#events')).to_contain_text('kaçış hamlesi')
                        expect(p.locator('#details')).to_contain_text('ortak sınır')
                    if p.evaluate("group.key==='V-Web3-Straits-150000-155000'"):
                        p.evaluate("show(rows.findIndex(r=>r[15].web.small.events.some(e=>e[0]==='bud')))")
                        expect(p.locator('#events')).to_contain_text('bölündü')
                        p.evaluate("show(1818)")
                        expect(p.locator('#events')).to_contain_text('#39183')
                        expect(p.locator('#events')).to_contain_text('#38945')
                    p.select_option('#metric','1')
                p.select_option('#breakdown','form')
                expect(p.locator('#cohortTable tr')).to_have_count(5)
                p.select_option('#breakdown','eco')
                expect(p.locator('#cohortTable tr')).to_have_count(3)
                p.set_viewport_size(dict(width=390,height=844))
                assert p.evaluate('document.body.scrollWidth<=innerWidth')
                p.set_viewport_size(dict(width=1440,height=950))
                if p.is_visible('#surveyLink'):
                    with p.expect_popup() as popup:
                        p.click('#surveyLink')
                    report=popup.value
                    end=p.evaluate('rows.at(-1)[0]')
                    assert end in (102400,150000)
                    expect(report.locator('#step')).to_have_text(f'{end:,}. adım'.replace(',','.'))
                    assert report.evaluate('arms[arm].name')==p.evaluate('group.key')
                    assert report.evaluate('current().groups.map(q=>[q.pop,q.born,q.died,q.hunts,q.prey])')==p.evaluate('census[idx].groups.map(q=>q.slice(0,5))')
                    report.close()
        return
    p.goto(url.replace('/history','')+p.get_attribute('#open','href'))
    ready(p)
    assert p.evaluate("arm==='A' && current().m.t===66121 && data.capacity===1024")
    assert p.evaluate("ocean.fish.count===current().m.pop && ocean.fish.count>520")
    p.select_option('#capacity','2025')
    p.click('#branch')
    ready(p)
    assert p.evaluate('data.capacity===2025')
    p.evaluate('advance(2)')
    ready(p)
    assert p.evaluate('current().m.t===66123 && data.journal!==null')
    p.goto(url)
    p.locator('#numbers b').first.wait_for(timeout=60000)
    count=p.locator('#select option').count()
    p.select_option('#select',str(count-1))
    p.locator('#dashboard').wait_for()
    assert p.input_value('#step')=='66123'
    p.click('#study')
    expect(p.locator('#pick')).to_have_value('12302')
    p.locator('#cases a').last.click()
    expect(p.locator('#step')).to_have_value('69197',timeout=30000)
    assert p.locator('#numbers b').first.inner_text()=='362'
    assert '12 tur' in p.inner_text('#dates')
    p.click('#evolution')
    p.click('button[data-n="12"]')
    assert '477 canlı' in p.inner_text('#inherited')
    p.locator('#pilots a').last.click()
    expect(p.locator('#step')).to_have_value('71000',timeout=30000)
    assert 'Kalıtsal' in p.inner_text('#dates')


if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu'])
        p=b.new_page(viewport=dict(width=1440,height=950))
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        if '--live' in sys.argv:
            with TemporaryDirectory() as tmp,server(Lab(Path(tmp))) as http:
                thr=Thread(target=http.serve_forever,daemon=True)
                thr.start()
                try:
                    browse(p,f'http://127.0.0.1:{http.server_port}/history',True)
                    with closing(readonly(next((Path(tmp)/'journal').glob('*.sqlite')))) as db:
                        assert db.execute('SELECT count(*) FROM steps').fetchone()[0]==3
                    print('Live timeline, recovery, >520 bodies, capacity branch, durable steps passed')
                finally:
                    http.shutdown()
                    http.session.close()
                    thr.join(3)
        else:
            browse(p,(BASE/'raporlar/Gecmis.html').as_uri(),False)
            print('Portable timeline, heatmap, step controls, all branches and mobile passed')
        assert not errors,errors
        b.close()
