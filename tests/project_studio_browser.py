"""Verify every project sheet over loopback, without requests to the original resources."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

base = os.environ.get('TEST_BASE_URL','http://127.0.0.1:8078').rstrip('/')
engine = os.environ.get('PLAYWRIGHT_BROWSER','chromium')
axe = os.environ.get('AXE_SCRIPT')
root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = getattr(pw, engine).launch()
    errors = []
    page = browser.new_page(reduced_motion="reduce")
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request',lambda r: errors.append(r.url) if not r.url.startswith(base+'/') else None)
    page.set_default_timeout(4000)
    def fit():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), page.url
    def audit():
        if not axe: return
        page.evaluate(Path(axe).read_text(encoding="utf8"))
        problems=page.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])""")
        if problems: errors.append((page.url,problems))

    for lang,width in [('',360),('en/',1366)]:
        start=base+'/'+lang+'projects/'
        page.set_viewport_size(dict(width=width,height=890))
        page.goto(start)
        entries=page.locator('.work h3 a,.resource-entry h3 a,#transfer dt a').evaluate_all('as=>[...new Set(as.map(a=>a.href))]')
        assert len(entries)==11 and all(url.startswith(start) for url in entries)
        assert page.locator('.resource-entry img').count()==4
        fit()
        if not lang:audit()
        page.set_viewport_size(dict(width=320,height=700))
        page.add_style_tag(content='html{font-size:200%}')
        fit()
        page.set_viewport_size(dict(width=width,height=890))
        page.goto(start)
        page.locator('.resource-entry').first.locator('.try-link').click(position={'x':4,'y':5},force=True)
        page.wait_for_url(start+'aero-risk/')
        for url in entries+[start+'arco/']:
            page.goto(url)
            fit()
            assert page.locator('.case-actions a[href$=".mp4"]').count()==1
            assert not page.evaluate("performance.getEntriesByType('resource').some(r=>r.name.endsWith('.mp4'))")
            assert page.locator('.case-actions').bounding_box()['y']>page.locator('.try-result').bounding_box()['y']
            buttons=page.locator('.try-choices button')
            assert buttons.count()>=2,url
            assert page.locator('.try-rule').inner_text().strip()
            assert page.locator('.try-result strong').inner_text().strip()
            if url.endswith('/sonar/'):
                assert buttons.count()==6
                assert '100' in page.locator('.try-rule').inner_text()
                assert buttons.locator('span').all_text_contents()==[
                    f'€{v}' if lang else f'{v} €' for v in range(10,61,10)]
                assert not page.locator('.try-notice').is_visible()
            answers=set()
            for i in range(buttons.count()):
                buttons.nth(i).click()
                assert buttons.nth(i).get_attribute('aria-pressed')=='true'
                answer=page.locator('.try-result').inner_text()
                answers.add(answer)
                headline=page.locator('.try-result strong').inner_text()
                assert headline and len(answer)>len(headline)+10
                if url.endswith('/sonar/'):
                    prize=buttons.nth(i).locator('span').inner_text()
                    assert prize in headline and prize in page.locator('.schematic').text_content()
                    assert (('matches' if lang else 'coincide') in answer)==(i==2)
                if url.endswith('/aero-risk/'):
                    assert str(2*(i+1)) in headline and str([100,80,65,50,40,30][i]) in headline
                if url.endswith('/rihm/'):
                    assert str([80,40,60][i]) in headline
                if url.endswith('/teenslab/'):
                    assert str([5,4,3][i]) in headline
                if url.endswith('/open-data/'):
                    assert ('4' if i else ('4.5' if lang else '4,5')) in headline
                fit()
            assert len(answers)==buttons.count(),(url,answers)
            if url.endswith('/sonar/'):
                cue=page.locator('.try-context input')
                cue.check()
                assert '24' in page.locator('.try-notice').inner_text()
                assert page.locator('.try-result strong').inner_text()==headline
                assert buttons.last.get_attribute('aria-pressed')=='true'
                cue.uncheck()
                assert not page.locator('.try-notice').is_visible()
            assert page.evaluate('sessionStorage.length+localStorage.length')==0
            page.locator('.sheet-notes summary').click()
            assert page.locator('.sheet-details').is_visible()
            if not lang:audit()
            page.set_viewport_size(dict(width=320,height=700))
            fit()
            page.set_viewport_size(dict(width=width,height=890))
        print(engine,lang or 'es',len(entries),'catalogue entries and separate ARCO route passed',flush=True)
    browser.close()
    assert not errors,errors