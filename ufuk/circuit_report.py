"""Offline 80k experiment report, with paired pilot and mobile checks."""
import argparse
import json
from .journal import BASE, ROOT, ARCHIVES, sha


def build():
    data = (BASE / 'history' / 'circuits.json').read_text(encoding='utf8')
    payload = json.loads(data)
    for run in [*payload['runs'], payload['extension']]:
        if sha((ARCHIVES / (run['file'] + '.sqlite')).read_bytes()) != run['sha']:
            raise ValueError('Invalid archive')
    page = (ROOT / 'circuit.html').read_text(encoding='utf8')
    report = BASE / 'raporlar/Devre-80000.html'
    report.write_bytes(page.replace('/*DATA*/null', data.replace('<', r'\u003c')).encode())
    return report


def check(report):
    from playwright.sync_api import sync_playwright, expect
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        page = browser.new_page(viewport={'width': 1290, 'height': 940})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(report.as_uri())
        expect(page.locator('#stamp')).to_have_text('80.000')
        assert page.locator('#long tr').count() == 3
        assert page.locator('#ladder tr').count() == 9
        expect(page.locator('#full')).to_contain_text('8.049')
        expect(page.locator('#ladder tr').nth(5)).to_contain_text('Gözlenmedi')
        page.screenshot(path=str(BASE / 'history' / 'circuits.png'), full_page=True)
        page.locator('#slider').press('Home')
        expect(page.locator('#stamp')).to_have_text('75.500')
        expect(page.locator('#bodies')).to_contain_text('122')
        page.set_viewport_size(dict(width=390, height=860))
        for i in range(7):
            page.select_option('#metric', index=i)
            assert page.locator('#graph circle').count() == 18
            assert page.evaluate('document.body.scrollWidth<=innerWidth')
        for selector, when in [('#full a', '77000'), ('#ladder tr:last-child a', '75600'),
                               ('#long tr:first-child a', '80000')]:
            page.click(selector)
            expect(page.locator('#step')).to_have_value(when, timeout=30000)
            page.click('#circuit')
            expect(page.locator('#stamp')).to_have_text('80.000')
        assert not errors, errors
        browser.close()
    print('Circuit report, seven metrics, responsive layout and all archive links passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = build()
    if args.check:
        check(result)
