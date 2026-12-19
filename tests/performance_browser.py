"""Local lab budgets. These are not field Core Web Vitals measurements."""
import os
from playwright.sync_api import sync_playwright

def measure(browser, width, path):
    page=browser.new_page(viewport={'width':width,'height':844})
    page.add_init_script("""
        window.metrics={lcp:0,cls:0};
        new PerformanceObserver(list=>{
          for(const e of list.getEntries())window.metrics.lcp=e.startTime;
        }).observe({type:'largest-contentful-paint',buffered:true});
        new PerformanceObserver(list=>{
          for(const e of list.getEntries())if(!e.hadRecentInput)window.metrics.cls+=e.value;
        }).observe({type:'layout-shift',buffered:true});
    """)
    if width == 390 and not path:
        # A deferred script can arrive after the first paint over a mobile connection.
        def delayed_app(route):
            page.wait_for_timeout(500)
            route.continue_()
        page.route("**/app.*.js", delayed_app)
    interactive = {'projects/sonar/': 'project-studio', 'lab/decisiones/': 'decision-lab'}
    if path in interactive:
        def delayed_interaction(route):
            page.wait_for_timeout(350)
            route.continue_()
        page.route(f"**/{interactive[path]}.*.js", delayed_interaction)
    page.goto(os.environ['TEST_BASE_URL'].rstrip('/')+'/'+path,wait_until='networkidle')
    page.evaluate('document.fonts.ready')
    data=page.evaluate("""()=>({...window.metrics,bytes:
        [...performance.getEntriesByType('resource'),...performance.getEntriesByType('navigation')]
        .reduce((n,r)=>n+r.encodedBodySize,0)})""")
    print(width,path,data)
    assert 0<data['lcp']<2500 and data['cls']<=0.1 and 0<data['bytes']<425000,data
    buttons=page.locator('.playback')
    if not path:
        assert buttons.count()==7
        assert buttons.evaluate_all("buttons=>buttons.every(b=>b.offsetWidth>=44&&b.offsetHeight>=44)")
    page.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (390,1440):
            for path in ('','en/','profile/','publications/','teaching/','servicios/','estudiantes/','colaborar/','projects/sonar/','lab/decisiones/'):
                measure(browser,width,path)
        browser.close()
