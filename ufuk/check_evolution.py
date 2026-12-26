from playwright.sync_api import sync_playwright,expect
from .journal import BASE


def check(p):
    p.goto((BASE/'raporlar/Evrim-75000.html').as_uri())
    expect(p.locator('#cursor')).to_have_text('75.000')
    assert p.locator('#life tr').count()==3
    assert p.locator('#life tr').last.locator('td').nth(2).inner_text()=='1.122'
    assert p.locator('#pilots tr').count()==5
    p.screenshot(path=str(BASE/'history'/'evolution.png'),full_page=True)
    p.select_option('#metric','7')
    p.locator('#slider').press('Home')
    assert p.locator('#cursor').inner_text()=='70.000'
    assert '68' in p.locator('#bars .bar').last.inner_text()
    p.select_option('#interval','1')
    assert p.locator('#life tr').last.locator('td').nth(2).inner_text()=='270'
    p.click('[data-n="12"]')
    assert '477 canlı' in p.inner_text('#inherited')
    p.set_viewport_size(dict(width=390,height=850))
    assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p.locator('#pilots a').last.click()
    expect(p.locator('#step')).to_have_value('71000',timeout=30000)
    assert 'Kalıtsal' in p.inner_text('#dates')
    p.click('#evolution')
    expect(p.locator('#cursor')).to_have_text('75.000')
    print('Evolution chart, periods, ancestry, inheritance, mobile, history links passed')


if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome')
        page=b.new_page(viewport=dict(width=1370,height=980))
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        check(page)
        assert not errors,errors
        b.close()
