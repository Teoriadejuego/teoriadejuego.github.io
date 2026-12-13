"""Render the static network fallback and bilingual link previews from the live design."""
import base64
import os
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
domain = os.environ.get('SITE_URL', 'https://antonioalfonso.org').split('://')[-1].rstrip('/')
exe = os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE')

with sync_playwright() as playwright, tempfile.TemporaryDirectory() as directory:
    browser = playwright.chromium.launch(headless=True, **({'executable_path': exe} if exe else {}))
    page = browser.new_page(viewport={'width': 1200, 'height': 630}, reduced_motion='reduce')
    preview = Path(directory) / 'card.html'
    # Render the same frame as the reduced-motion homepage. No external image service.
    preview.write_text(f"""<!doctype html><meta charset="utf-8"><base href="{ASSETS.as_uri()}/">
      <figure><div class="sculpture"><img alt=""><canvas style="width:840px;height:700px"></canvas></div>
      <button class="playback"></button><div class="topics"><a></a></div><div class="turns"></div></figure>
      <script src="motion.js"></script><script src="atlas.js"></script>""", encoding='utf8')
    page.goto(preview.as_uri(),wait_until='load')
    page.wait_for_function("document.querySelector('canvas').width===840")
    data = page.locator('canvas').evaluate("""c => {
      if(c.width!==840 || c.height!==700) throw Error('Incorrect network canvas dimensions');
      return c.toDataURL('image/webp',.97)
    }""")
    assert data.startswith('data:image/webp;base64,')
    (ASSETS/'atlas.webp').write_bytes(base64.b64decode(data.split(',')[1]))
    for lang, title, role in [
        ('es', 'Estudio cómo<br>tomamos decisiones.', 'Economista experimental · Universidad de Sevilla'),
        ('en', 'I study how<br>we make decisions.', 'Experimental economist · University of Seville'),
    ]:
        html = f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
        <base href="{ASSETS.as_uri()}/">
        <link rel="stylesheet" href="style.css">
        <style>
          body {{display:flex;align-items:center;height:630px;padding-left:68px}}
          main {{width:590px;flex-shrink:0}}
          header img {{width:300px;margin-left:-6px}}
          h1 {{font-size:86px;margin:48px 0 30px;letter-spacing:-.04em;color:var(--forest)}}
          p {{display:flex;align-items:center;gap:14px;font-size:21px}}
          p img {{width:54px;border-radius:50%}}
          footer {{font-size:19px;color:var(--petrol);margin-top:42px}}
          aside img {{max-width:none;width:562px;margin-left:-36px}}
        </style>
        <main><header><img src="antonio-alfonso.svg" alt="Antonio Alfonso"></header>
        <h1>{title}</h1><p><img src="portrait-400.webp" alt="">{role}</p><footer>{domain}</footer></main>
        <aside><img alt="" src="atlas.webp"></aside></html>"""
        preview.write_text(html, encoding='utf8')
        page.goto(preview.as_uri(), wait_until='load')
        page.evaluate('document.fonts.ready')
        assert page.locator('img').evaluate_all('(imgs)=>imgs.every(i=>i.complete && i.naturalWidth>0)')
        page.screenshot(path=str(ASSETS / f'social-{lang}.jpg'), type='jpeg', quality=91)
    browser.close()
