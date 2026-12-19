"""Home and Lab rendering should stop off screen and on page visibility changes."""
import os
from playwright.sync_api import sync_playwright

base=os.environ.get('TEST_BASE_URL','http://127.0.0.1:8078').rstrip('/')
engine=os.environ.get('PLAYWRIGHT_BROWSER','chromium')
# Count drawing passes on the real canvas, without touching its content.
INIT="""() => {
  for (const op of ['clearRect','fillRect']) {
    const original=CanvasRenderingContext2D.prototype[op];
    CanvasRenderingContext2D.prototype[op]=function(...args){
      if(this.canvas.isConnected)this.canvas.frames=(this.canvas.frames||0)+1;
      return original.apply(this,args);
    };
  }
  window.simulateHidden=value=>{
    if(value) Object.defineProperty(document,'hidden',{value:true,configurable:true});
    else delete document.hidden;
    document.dispatchEvent(new Event('visibilitychange'));
  };
}"""

def exercise(browser,width,prefix):
    page=browser.new_page(viewport={'width':width,'height':750})
    page.set_default_timeout(5000)
    page.add_init_script('('+INIT+')()')
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('requestfailed',lambda r: errors.append(r.url))
    page.goto(base+prefix+'/')
    def frames():
        return page.locator('canvas').evaluate_all('xs=>xs.map(el=>el.frames||0)')
    def scroll(selector):
        page.locator(selector).evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
        page.wait_for_timeout(175)
    def expect_running(*indices):
        a=frames()
        page.wait_for_timeout(300)
        b=frames()
        assert [i for i in range(len(a)) if b[i]>a[i]]==list(indices),(width,a,b,indices)
    # On a narrow screen more than one adjacent animation can fit in the viewport.
    # Measure visible height independently of the observer used by the site.
    def visible_indices():
        return page.locator('canvas').evaluate_all("""els=>{
          const header=document.querySelector('.site-header');
          const top=getComputedStyle(header).position==='sticky'?Math.ceil(header.getBoundingClientRect().height):0;
          return els.flatMap((el,i)=>{
             const r=el.getBoundingClientRect();
             const height=Math.min(innerHeight,r.bottom)-Math.max(top,r.top);
             return height >= r.height*.25 ? [i] : [];
          })
        }""")
    scroll('.sculpture canvas')
    expect_running(0)
    assert frames()[1:]==[0]*6,frames()
    page.click('.atlas .playback')
    expect_running()
    scenes=['pbis','rihm','private-solutions','teenslab','triadic','honesty']
    assert page.locator('.film canvas').evaluate_all('els=>els.map(e=>e.dataset.scene)')==scenes
    for i,scene in enumerate(scenes,1):
        scroll('[data-scene='+scene+']')
        visible=[n for n in visible_indices() if n]
        assert i in visible,(scene,visible)
        expect_running(*visible)
    # A strip hidden behind the sticky header must not keep the previous scene running.
    if width == 390:
        scroll('[data-scene=teenslab]')
        page.locator('[data-scene=private-solutions]').evaluate("""el=>{
          const header=document.querySelector('.site-header');
          const top=getComputedStyle(header).position==='sticky'?Math.ceil(header.getBoundingClientRect().height):0;
          const r=el.getBoundingClientRect();
          scrollBy({top:r.bottom-top-r.height*.12,behavior:'instant'});
        }""")
        page.wait_for_timeout(175)
        visible=[n for n in visible_indices() if n]
        assert 3 not in visible and 4 in visible,visible
        expect_running(*visible)
    page.evaluate('simulateHidden(true)')
    expect_running()
    page.evaluate('simulateHidden(false)')
    expect_running(*visible)
    scroll('[data-scene=pbis]')
    page.locator('.home-projects .playback').first.click()
    scroll('[data-scene=rihm]')
    expect_running(*(i for i in visible_indices() if i!=1))
    scroll('footer')
    expect_running()
    scroll('.sculpture canvas')
    expect_running()
    page.locator('.atlas .playback').click()
    expect_running(0)
    page.evaluate('simulateHidden(true)')
    expect_running()
    page.evaluate('simulateHidden(false)')
    expect_running(0)
    scroll('[data-scene=pbis]')
    expect_running(*(i for i in visible_indices() if i!=1))
    page.emulate_media(reduced_motion='reduce')
    scroll('[data-scene=rihm]')
    expect_running()
    page.emulate_media(reduced_motion='no-preference')
    scroll('[data-scene=pbis]')
    expect_running(*(i for i in visible_indices() if i!=1))
    assert not page.evaluate("performance.getEntriesByType('resource').filter(e=>/\\/(atlas|private-solutions|teenslab|triadic|honesty|pbis|rihm)\\.(avif|webp|mp4)$/.test(e.name)).length")
    page.goto(base+prefix+'/lab/decisiones/')
    page.locator('.lab-notes').evaluate('el=>el.open=true')
    scroll('#illustration')
    page.wait_for_function("!document.querySelector('#illustration').classList.contains('motion-paused')")
    page.locator('#commit').click()
    page.wait_for_function("document.querySelector('#jet')?.getAnimations().some(a=>a.playState==='running')")
    scroll('footer')
    page.wait_for_function("document.querySelector('#jet')?.getAnimations().some(a=>a.playState==='paused')")
    page.wait_for_timeout(850)
    assert page.locator('#next').count()==0
    assert page.evaluate("document.querySelector('#illustration').getAnimations({subtree:true}).every(a=>a.playState==='paused'||a.playState==='finished')")
    scroll('#illustration')
    page.wait_for_selector('#next')
    assert page.locator('.task-check').count()==1
    assert not errors,errors
    page.close()
    print(engine,width,'scroll, pause, visibility, reduced motion and Lab OK',flush=True)

with sync_playwright() as pw:
    browser=getattr(pw,engine).launch()
    exercise(browser,1440,'')
    exercise(browser,390,'/en')
    page=browser.new_page(java_script_enabled=False)
    page.goto(base+'/')
    page.locator('.compact-projects').scroll_into_view_if_needed()
    stills=page.locator('.sculpture img,.film img')
    assert stills.count()==7
    for image in stills.all(): image.scroll_into_view_if_needed(timeout=5000)
    # Poll from the driver. Timers inside a no-JavaScript page may never run.
    for _ in range(50):
        if stills.evaluate_all('images=>images.every(i=>i.complete && i.naturalWidth>0)'):
            break
        page.wait_for_timeout(100)
    assert stills.evaluate_all('images=>images.every(i=>i.complete && i.naturalWidth>0 && i.currentSrc.endsWith(".avif"))')
    assert all(im.is_visible() for im in stills.all())
    print(engine,'all seven no-JS images loaded')
    browser.close()