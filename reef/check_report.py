from playwright.sync_api import sync_playwright
from .playback import ROOT
from .report import EXP
import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--partial', action='store_true')
    args = parser.parse_args()
    path = (EXP/'preview' if args.partial else ROOT.parent/'raporlar')/'Bogaz-sonuclar.html'
    with sync_playwright() as pp:
        browser=pp.chromium.launch()
        page=browser.new_page(viewport={'width':1400,'height':980},reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        page.goto(path.as_uri())
        page.wait_for_load_state('networkidle')
        page.locator('#chart svg').wait_for()
        assert page.locator('.cards article').count()==4
        page.screenshot(path=EXP/'ui/report.png')
        page.locator('button[data-seed="120"]').first.click()
        assert 'söndü' in page.inner_text('#chart')
        page.locator('button[data-seed="122"]').first.click()
        page.select_option('#metric','2')
        page.locator('#scrub').fill('30')
        assert '257' in page.inner_text('#note')
        if not args.partial:
            assert page.locator('#heat .seed').count()==12
            page.locator('#gecit').click()
            assert page.locator('#heat .seed').count()==12
            assert page.locator('#scrub').get_attribute('max')=='180'
            page.select_option('#metric','3')
            page.locator('button[data-seed="120"][data-position="2"]').click()
            assert 'Dar' in page.inner_text('#note')
            page.screenshot(path=EXP/'ui/report-channel.png')
            assert page.locator('#energyTable tbody tr').count()==12
            assert page.locator('#strips canvas').count()==12
            page.locator('#strips canvas').first.click()
            assert 'Tohum 120' in page.inner_text('#longHint')
            assert page.locator('#cooldownTable tbody tr').count()==3
            assert page.locator('#which option').count()==3
            assert '59.300' in page.inner_text('#shoreReadout')
            page.locator('#return').screenshot(path=ROOT.parent/'medya/Bogaz-yeniden.png')
            page.locator('#timePick').fill('360')
            assert '36.000' in page.inner_text('#shoreReadout')
            page.select_option('#which','128')
            assert '128' in page.inner_text('#caseText')
        for width in [390,1024]:
            page.set_viewport_size({'width':width,'height':840})
            assert page.evaluate('document.body.scrollWidth<=innerWidth'),width
        assert not errors,errors
        browser.close()
        print('report passed')


if __name__=='__main__':
    main()
