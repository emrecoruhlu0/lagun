"""Check paired results, narrow layouts, and deep links back into the step browser."""
from playwright.sync_api import sync_playwright,expect
from .journal import BASE


def check(p):
    p.goto((BASE/'raporlar/Beyin-Deneyi.html').as_uri())
    expect(p.locator('#pick')).to_have_value('12302')
    assert p.locator('#values tr').count()==3
    assert p.locator('#values .on').count()==1
    assert p.locator('#values tr').last.locator('td').last.inner_text()=='51'
    assert p.evaluate("document.body.scrollWidth<=innerWidth")
    p.screenshot(path=str(BASE/'history'/'brain-study.png'),full_page=True)
    p.click('#next')
    p.click('#prev')
    p.select_option('#pick','12475')
    assert p.locator('#values tr').last.locator('td').last.inner_text()=='35'
    for arm,count in [('A',505),('F2',503),('G',501),('V',504)]:
        p.select_option('#arm',arm)
        assert p.locator('#pick option').count()==count
    for i in (4,3,2,0):
        p.click(f'#metrics [data-i="{i}"]')
        assert p.locator('#legend .key').count()==3
    p.set_viewport_size(dict(width=390,height=900))
    assert p.evaluate("document.body.scrollWidth<=innerWidth")
    p.set_viewport_size(dict(width=1440,height=1050))
    p.locator('#cases a').last.click()
    expect(p.locator('#step')).to_have_value('69197',timeout=30000)
    assert p.locator('#numbers b').first.inner_text()=='362'
    assert '12 tur' in p.inner_text('#dates')
    print('Paired decisions, all groups, V mortality links, mobile and 12-pass recovery point passed')


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome')
        page=browser.new_page(viewport=dict(width=1366,height=940))
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        check(page)
        assert not errors,errors
        browser.close()
