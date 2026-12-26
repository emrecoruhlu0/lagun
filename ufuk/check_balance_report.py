"""Exercise the actual offline comparison, on small and large screens."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright, expect
from .journal import BASE


def check(path):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome')
        page=browser.new_page(viewport={'width':1440,'height':1010})
        errors=[]
        page.on('pageerror',lambda exc:errors.append(str(exc)))
        page.goto(path.resolve().as_uri())
        page.set_default_timeout(12000)
        expect(page.locator('#cards h3')).to_have_count(2)
        assert page.evaluate('arms.every(a=>a.samples.length===1+(D.end-D.start)/100)')
        assert page.evaluate("""arms.every(a=>a.periods.every(p=>{
            const windows=a.periods.filter(q=>q.hi-q.lo===1000&&q.lo>=p.lo&&q.hi<=p.hi)
            return p.exposure===sum(windows.map(x=>x.exposure)) &&
                p.kills.every((n,j)=>n===sum(windows.map(x=>x.kills[j]))) &&
                p.groups.every(g=>g.start+g.born-g.died===g.pop)&&
                p.mobile.every(g=>g.start+g.born-g.eaten-g.other-g.lost===g.end)
        }))""")
        dest=BASE/'history/.work'
        dest.mkdir(exist_ok=True)
        page.screenshot(path=dest/'balance5.png')
        page.select_option('#metric','1')
        page.locator('#seek').press('Home')
        expect(page.locator('#readout')).to_contain_text('160.000')
        page.locator('#seek').press('End')
        assert page.evaluate("document.querySelector('#readout a').href.endsWith('at='+D.end)")
        for width in (1440,390):
            page.set_viewport_size(dict(width=width,height=925))
            for j,text in enumerate(('Kesintisiz','uzmanlaşma','gövde biçimleri','Kalan soy','Ön deneme')):
                page.locator('#tabs button').nth(j).click()
                if j!=4:
                    page.select_option('#period',index=page.locator('#period option').count()-1)
                expect(page.locator('#detail')).to_contain_text(text,ignore_case=True)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.click('summary')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        with page.expect_download() as download:
            page.click('#download')
        assert download.value.suggested_filename=='denge_'+str(page.evaluate('D.end'))+'.json'
        assert not errors,errors
        print('OK',path.name,'period totals, five tables, time slider, mobile and JSON')
        browser.close()


if __name__=='__main__':
    check(Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'raporlar/Denge-200000.html')
