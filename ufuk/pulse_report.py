"""Render the paired spiking study offline and exercise the interactive report."""
import argparse
from .journal import BASE, ROOT


def build():
    page = (ROOT / 'pulse.html').read_text(encoding='utf8')
    results = (BASE / 'history' / 'pulse.json').read_text(encoding='utf8')
    target = BASE / 'raporlar/Atim-75500.html'
    target.write_bytes(page.replace('/*RESULTS*/null', results.replace('<', r'\u003c')).encode())
    return target


def check(file, history):
    from playwright.sync_api import sync_playwright, expect
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        page = browser.new_page(viewport={'width': 1320, 'height': 960})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(file.as_uri())
        expect(page.locator('#identity')).to_contain_text('#13673')
        expect(page.locator('#explain')).to_contain_text('350')
        assert page.locator('#runs tr').count() == 4
        assert page.locator('#raster circle').count() == 17*12
        page.screenshot(path=str(BASE / 'history' / 'pulse.png'), full_page=True)
        page.locator('#scrub').press('Home')
        expect(page.locator('#tick')).to_have_text('1. tur')
        page.set_viewport_size(dict(width=390, height=844))
        for mode in (1, 2, 3):
            page.click(f'[data-index="{mode}"]')
            for i in range(4):
                page.select_option('#stim', index=i)
                assert page.evaluate('document.body.scrollWidth<=innerWidth')
                assert page.locator('#raster circle').count() > 0
        if history:
            page.locator('#runs a').last.click()
            expect(page.locator('#step')).to_have_value('75500', timeout=30000)
            expect(page.locator('#dates')).to_contain_text('Ödüllü')
            page.click('#pulse')
            expect(page.locator('#identity')).to_contain_text('#13673')
        assert not errors, errors
        browser.close()
    print('Pulse report, controls and mobile passed. History checked:', history)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--history', action='store_true')
    args = parser.parse_args()
    path = build()
    if args.check:
        check(path, args.history)
