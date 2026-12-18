"""Check one attempt per decision and the expanded map on desktop and mobile."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('TEST_BASE_URL', 'http://127.0.0.1:8078').rstrip('/')
ROOT = Path(__file__).resolve().parents[1]
ENGINE = os.environ.get('PLAYWRIGHT_BROWSER', 'chromium')


def check(browser, prefix, width, height):
    errors = []
    page = browser.new_page(viewport=dict(width=width, height=height),
                            reduced_motion='reduce' if width < 600 else 'no-preference')
    page.set_default_timeout(6000)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(BASE + prefix + '/projects/')
    assert not page.locator('a[href*="isat-poc"]').count()
    page.goto(BASE + prefix + '/profile/')
    href = page.locator('.cv-link').evaluate('el => el.href')
    assert href == BASE + '/assets/cv-academico-antonio-alfonso.pdf'
    response = page.request.get(href)
    assert response.ok and response.headers['content-type'].startswith('application/pdf')
    assert response.body() == (ROOT / 'assets/cv-academico-antonio-alfonso.pdf').read_bytes()

    page.goto(BASE + prefix + '/lab/decisiones/')
    assert not page.locator('#challenge-reset, #again, #reset-confirm').count()
    if prefix:
        page.locator('[data-task="2"]').click()
    start = 2 if prefix else 0
    for n in range(7):
        i = (start+n) % 7
        if i == 0:
            page.locator('#distance').press('ArrowRight')
            # Exercise launching when the controls are visible but the scene is above the viewport.
            if prefix:
                page.locator('#commit').evaluate("el=>el.scrollIntoView({block:'start',behavior:'instant'})")
            page.locator('#commit').click()
        elif i == 1:
            page.locator('[data-adjust="0.1"]').click()
            page.locator('#commit').click()
        else:
            amount = [None, None, 0, 8, 6, 4, 2][i]
            page.locator(f'[data-tokens="{amount}"]').click()
        expect(page.locator('#next')).to_be_visible()
        expect(page.locator(f'[data-task="{i}"]')).to_be_disabled()
        assert page.locator('#picker :disabled').count() == page.locator('.task-check').count() == n+1
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if not prefix and n == 1:
            page.reload()
            assert page.locator('#picker :disabled').count() == 2
        elif n < 6:
            page.locator('#next').click()
    with page.expect_download() as downloaded:
        page.locator('#export-map').click()
    assert downloaded.value.path().read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    data = page.locator('#axis-list').inner_text()
    assert page.locator('#mesh .mark').count() == 7
    small = page.locator('#mesh').bounding_box()['height']
    page.locator('#next').click()
    modal = page.get_by_role('dialog')
    expect(modal).to_be_visible()
    large = modal.locator('#mesh').bounding_box()['height']
    assert large > small, (small, large)
    assert modal.locator('#axis-list').inner_text() == data
    assert modal.evaluate('el => el.scrollWidth <= el.clientWidth')
    if os.environ.get('CAPTURE_LAB'):
        page.evaluate('document.fonts.ready')
        page.wait_for_timeout(400)
        page.screenshot(path=ROOT / f'qa/map-{width}.png')
    page.keyboard.press('Escape')
    expect(page.locator('#next')).to_be_focused()
    page.locator('#next').click()
    page.locator('#close-profile').click()
    expect(page.locator('.challenge-workbench .lab-chart')).to_be_visible()
    page.reload()
    assert page.locator('#picker :disabled').count() == 7
    assert page.locator('#axis-list').inner_text() == data
    assert not page.locator('#commit, #again, [data-tokens]').count()
    page.locator('#next').click()
    expect(modal).to_be_visible()
    assert not errors, errors
    print(ENGINE, prefix or 'es', width, 'map height', small, '->', large, 'OK')
    page.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = getattr(pw, ENGINE).launch()
        check(browser, '', 390, 844)
        check(browser, '/en', 1366, 800)
        if os.environ.get('CAPTURE_LAB'):
            check(browser, '', 1440, 900)
            check(browser, '/en', 320, 600)
        browser.close()