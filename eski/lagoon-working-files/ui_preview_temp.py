from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
from PIL import Image
def shot(tag):
    page.screenshot(path=tag+'.png',full_page=True)
    im=Image.open(tag+'.png')
    im.thumbnail((1000,780))
    im.save(tag+'-small.png')

with sync_playwright() as pp:
    browser=pp.chromium.launch()
    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    issues=[]
    page.on('pageerror',lambda e:issues.append(str(e)))
    page.on('console',lambda m:print(m.type,m.text[:220]) if m.type=='error' else None)
    page.goto(Path('Lagun.html').resolve().as_uri() if len(sys.argv)<2 else sys.argv[1])
    page.wait_for_load_state('networkidle')
    print(page.locator('body').inner_text()[:390],issues)
    print(page.locator('button').evaluate_all('l=>l.map(b=>b.id)'))
    print(page.locator('#view').bounding_box())
    shot('field')
    if not issues:
        page.locator('#individual').click()
        page.locator('#follow').click()
        page.locator('#next').click()
        page.wait_for_timeout(180)
        shot('fish')
        page.locator('#general').click()
        page.locator('#fit').click()
        if len(sys.argv)==1:
            page.locator('#scrub').fill('750')
            shot('mid')
        page.set_viewport_size({'width':390,'height':844})
        page.wait_for_timeout(200)
        shot('phone')
    print(issues)
    browser.close()
