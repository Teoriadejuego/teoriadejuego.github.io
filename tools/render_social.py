"""Regenerate bilingual 1200 x 630 sharing images after building the HTML."""
from html import escape, unescape
import json
from io import BytesIO
from PIL import Image
from pathlib import Path
import re
import sys
import tempfile
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.release import LEGACY_ROUTES
ASSETS=ROOT/'assets'

def main():
    copy=json.loads((ROOT/'data/portfolio.json').read_text(encoding='utf8'))
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1200,'height':630})
        file=Path(tmp)/'card.html'
        for source in sorted((ROOT/'public').rglob('index.html')):
            route=source.relative_to(ROOT/'public').as_posix().removesuffix('index.html')
            if route in LEGACY_ROUTES: continue
            lang='en' if route.startswith('en/') else 'es'
            key=route.removeprefix('en/').rstrip('/').replace('/','-')
            markup=source.read_text(encoding='utf8')
            title=unescape(re.search(r'<h1[^>]*>(.*?)</h1>',markup,re.S)[1])
            title=re.sub('<[^>]*>','',title)
            if not key:title=copy['headline'][lang]
            label=('Ciencia de datos y economía experimental' if lang=='es' else 'Data science and experimental economics')
            if key.startswith('projects-'):
                label='Proyecto aplicado' if lang=='es' else 'Applied project'
            if key=='profile':title='Perfil y CV' if lang=='es' else 'Profile and CV'
            logo='favicon.svg'
            layout=f"""<!doctype html><html lang="{lang}"><meta charset="utf-8"><base href="{ASSETS.as_uri()}/">
            <style>
            @font-face{{font-family:Display;src:url(instrument-serif.woff2)}}
            @font-face{{font-family:DM;src:url(dm-sans.woff2)}}
            body{{background:#f8faf8;color:#003c1c;font:28px DM;margin:0;padding:62px 76px}}
            img{{position:absolute;right:72px;top:56px;width:80px}}
            h1{{font:84px/1.04 Display;letter-spacing:-.03em;width:980px;text-wrap:balance;margin:0}}
            main{{height:365px;display:flex;align-items:center}}
            b{{font-weight:550}}footer{{border-top:2px solid #cdd8cf;padding-top:24px;display:flex;justify-content:space-between;font-size:23px}}
            </style><b>Antonio Alfonso</b><main><h1>{escape(title)}</h1></main><img src="{logo}" alt="">
            <footer>{label}<span>antonioalfonso.org</span></footer></html>"""
            file.write_text(layout,encoding="utf8")
            page.goto(file.as_uri()+'?'+lang+key)
            page.evaluate("document.fonts.ready")
            page.locator("h1").evaluate("el=>{for(let v=84;el.offsetHeight>340&&v>=48;v-=2)el.style.fontSize=v+'px'}")
            assert page.locator('h1').bounding_box()['height']<350
            name='social-'+lang+('-'+key if key else '')+'.jpg'
            Image.open(BytesIO(page.screenshot())).convert("RGB").save(ASSETS/name,quality=51,optimize=True,subsampling=2)
        browser.close()

if __name__=='__main__':main()
