"""Optional browser regression test. Run with Python Playwright and Chromium."""
import csv
import os
from playwright.sync_api import sync_playwright
from build_dashboard import ROOT, render

page_file = ROOT / 'dashboard.html'
assert page_file.read_text(encoding='utf-8') == render()
with (ROOT / 'sensitivity.csv').open() as stream:
    cases = list(csv.DictReader(stream))
assert len(cases) == 56
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    page = browser.new_page(offline=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: errors.append(r.url) if r.url.startswith('http') else None)
    page.goto(page_file.as_uri())
    for name in ('Maximum gap', 'WHO reference date', 'Province names'):
        page.keyboard.press('Tab')
        assert page.get_by_label(name).evaluate('s=>s===document.activeElement')
    page.keyboard.press('ArrowDown')
    assert page.inner_text('#areas') == '2'
    assert page.get_by_role('status').count() == 1
    assert page.locator('#sources a[href^="https://"]').count() == 4
    for case in cases:
        for field, column in [('days','max_days'), ('clock','clock'), ('geo','geography')]:
            page.select_option('#'+field, case[column])
        assert page.inner_text('#pairs') == case['candidate_pairs']
        assert page.inner_text('#areas') == case['retained_areas']
        assert page.inner_text('#chosen') == ('16 Sep' if case['chosen_report'] else 'None')
        assert page.locator('#body th').count() == int(case['retained_areas'])
        assert page.locator('.line').count() == 3
        assert page.locator('.chosen').count() == int(bool(case['chosen_report']))
        if case['chosen_report']:
            for index, key in enumerate(('affected_people', 'confirmed_cases')):
                cells = page.locator('#body tr td:nth-child(%d)' % (index+2)).all_text_contents()
                assert sum(int(x.replace(',', '')) for x in cells) == int(case[key])
                assert page.locator('#total td').nth(index).inner_text() == format(int(case[key]), ',')
        else:
            assert page.locator('#total td').count() == 0
            assert 'No comparable rows' in page.inner_text('#body')
    page.select_option('#geo','crosswalk')
    for width in [320, 390, 1024]:
        page.set_viewport_size(dict(width=width, height=800))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    assert not errors, errors
    print('56 scenarios passed offline. Keyboard, layout and network checks passed.')
    browser.close()
