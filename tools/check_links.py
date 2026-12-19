"""Recheck DOI, data and repository references. Report access limits separately."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DATA = Path(__file__).resolve().parents[1] / 'data'

def links():
    for url, _ in json.loads((DATA/'audiences.json').read_text(encoding='utf8'))['calendar_links']:
        yield url
    for path in ('publications','working-papers','resources','projects','software','datasets'):
        for item in json.loads((DATA/(path+'.json')).read_text(encoding='utf8')):
            if item.get('doi'):
                yield 'https://doi.org/'+item['doi']
            for field in ('repository','dataset','open_access'):
                if item.get(field):
                    yield item[field]['url']
            for field in ('url','pdf','demo','source'):
                if item.get(field):
                    yield item[field]

def check(url):
    if not url.startswith('https://'):
        return 'error',url
    try:
        req=Request(url,headers={'User-Agent':'AntonioAlfonso.org link checker'})
        with urlopen(req,timeout=18) as response:
            if response.status==200 and response.read(1):
                return 'ok',url
    except HTTPError as exc:
        if exc.code in (404,410):
            return 'missing',url
    except (OSError,URLError):
        pass
    # Publishers may restrict automated downloads even when the DOI is registered.
    if url.startswith('https://doi.org/'):
        doi=url.split('doi.org/',1)[1]
        try:
            request=Request('https://api.crossref.org/works/'+doi, headers={'User-Agent':'AntonioAlfonso.org link checker'})
            with urlopen(request,timeout=12) as response:
                if json.load(response)['message']['DOI'].lower()==doi.lower():
                    return 'registered-only',url
        except (OSError,URLError,KeyError,ValueError,TypeError):
            pass
    return 'review',url

if __name__=='__main__':
    urls=sorted(set(links()))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(check,urls))
    for status,url in results:
        if status!='ok':print(status,url)
    print(len(results),'links checked')
    if any(status in ('error','missing') for status,_ in results):
        raise SystemExit(1)
