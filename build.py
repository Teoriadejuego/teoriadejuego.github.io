from pathlib import Path
from html import escape as esc
import json, os, sys, tempfile, time, subprocess
from datetime import date
from tools.decision_lab import challenge
from tools.lessons import lesson
from tools.content_contract import load_content, validate_site_url, ContentError, DATA_LICENSES
from tools.release import DEFAULT_SITE_URL, LEGACY_ROUTES, RESOURCE_SLUGS, copy_assets, create_manifest, current_revision, promote, ReleaseError

ROOT=Path(__file__).resolve().parent
OUT=None
BASE=None
DATE=None
PROFILE_MODIFIED=None
DATASETS={}
PUBS=[]; PROJECTS=[]; SOFTWARE=[]; WORKING=[]; RESOURCES=[]
PUB_BY_ID={}; PROJECT_BY_ID={}; HOME_RESEARCH=[]; HOME_PROJECTS=[]; pages=[]

def date_label(lang):
 value=date.fromisoformat(DATE)
 months_es=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
 months_en=['January','February','March','April','May','June','July','August','September','October','November','December']
 return f'{value.day} {months_en[value.month-1]} {value.year}' if lang=='en' else f'{value.day} de {months_es[value.month-1]} de {value.year}'

def t(es,en,lang):return en if lang=='en' else es
def loc(v,lang):return v[lang] if isinstance(v,dict) else v
def route(lang,key=''):return ('en/' if lang=='en' else '')+key
def rel(current,target):
 path=os.path.relpath(OUT/target, (OUT/current).parent).replace('\\','/')
 return path.rstrip('/')+'/' if not target or target.endswith('/') else path
def link(url,label,cls=''):
 return f'<a href="{esc(url,quote=True)}"'+(f' class="{cls}"' if cls else '')+f'>{esc(label)}</a>'
def button(current,lang,key,label,style=''):return link(rel(current,route(lang,key)),label,'button '+style)
RESEARCH_PROFILES = {
 'ORCID':'https://orcid.org/0000-0002-5396-3711',
 'Google Scholar':'https://scholar.google.com/citations?user=tplq8tMAAAAJ',
 'Scopus':'https://www.scopus.com/authid/detail.uri?authorId=57386609100',
 'Web of Science':'https://www.webofscience.com/wos/author/record/AAZ-5341-2021',
 'OpenAlex':'https://openalex.org/authors/A5101769608',
 'PRISMA':'https://prisma.us.es/investigador/10249',
 'SISIUS':'https://investigacion.us.es/sisius/sis_showpub.php?idpers=45496',
 'Dialnet':'https://dialnet.unirioja.es/servlet/autor?codigo=5269877',
}

def shell(lang,key,title,description,body,navkey='',extra_schema=None):
 current=route(lang,key+'index.html' if not key.endswith('.html') else key)
 counterpart=route('es' if lang=='en' else 'en',key)
 canon=BASE+'/'+route(lang,key)
 asset=lambda n:rel(current,'assets/'+n)
 lab_assets = ''
 if key == 'lab/decisiones/':
  lab_assets = f'<link rel="stylesheet" href="{asset('decision-lab.css')}"><script src="{asset('decision-lab.js')}" defer></script>'
 if key in ('r/', 'python/'):
  lab_assets += f'<link rel="stylesheet" href="{asset("lessons.css")}"><script src="{asset("lessons.js")}" defer></script>'
 if key in ('','lab/decisiones/'):
  lab_assets = f'<script src="{asset("motion.js")}" defer></script>'+lab_assets
 if key.startswith('projects/') and key!='projects/':
  lab_assets += f'<script src="{asset("project-studio.js")}" defer></script>'
 nav_items=[('projects/',t('Proyectos','Projects',lang)),('publications/',t('Publicaciones','Publications',lang)),('r/',t('Docencia','Teaching',lang)),('profile/',t('Perfil','Profile',lang)),('lab/decisiones/','Lab'),('#contact',t('Contacto','Contact',lang))]
 nav=''.join(f'<a href="{rel(current,route(lang,k))}"'+(' aria-current="page"' if k==navkey else '')+f'>{v}</a>' for k,v in nav_items)
 person={'@type':'Person','@id':BASE+'/#antonio-alfonso','name':'Antonio Alfonso','alternateName':['Antonio Alfonso Costillo','Antonio Alfonso-Costillo'],'url':BASE+'/','image':BASE+'/assets/portrait.webp','jobTitle':t('Profesor Ayudante Doctor e investigador','Assistant Professor and researcher',lang),'worksFor':{'@type':'Organization','name':'Universidad de Sevilla'},'sameAs':[*RESEARCH_PROFILES.values(),'https://loyolabehlab.org/members/antonio-alfonso/','https://github.com/Teoriadejuego'],'knowsAbout':['Experimental economics','Data science','Experiment design','Network analysis','Data visualization']}
 schema={'@context':'https://schema.org','@type':'ProfilePage' if key in ['', 'profile/'] else 'WebPage','url':canon,'name':title,'inLanguage':lang,'dateModified':DATE,'mainEntity':person if key in ['', 'profile/'] else {'@id':BASE+'/#antonio-alfonso'}}
 if schema['@type']=='ProfilePage':
  if PROFILE_MODIFIED:schema['dateModified']=PROFILE_MODIFIED
  else:schema.pop('dateModified')
 else:
  schema.pop('mainEntity',None);schema['about']={'@type':'Person','@id':BASE+'/#antonio-alfonso','name':'Antonio Alfonso'}
 if key=='publications/':
  schema['@type']='CollectionPage';schema['mainEntity']={'@type':'ItemList','name':t('Artículos publicados','Published papers',lang),'numberOfItems':len(PUBS),'itemListElement':[{'@type':'ListItem','position':i+1,'item':{'@id':'https://doi.org/'+p['doi']}} for i,p in enumerate(PUBS)]}
 site_id=BASE+'/#website'
 schema['isPartOf']={'@id':site_id}
 schemas=[schema]+(extra_schema or [])
 if key=='':
  schemas.append({'@context':'https://schema.org','@type':'WebSite','@id':site_id,
                  'name':'Antonio Alfonso','url':BASE+'/','inLanguage':['es','en'],
                  'author':{'@id':person['@id']}})
 html=f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(description,quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="theme-color" content="#f8faf8"><link rel="canonical" href="{canon}"><link rel="alternate" hreflang="es" href="{BASE+'/'+route('es',key)}"><link rel="alternate" hreflang="en" href="{BASE+'/'+route('en',key)}"><link rel="alternate" hreflang="x-default" href="{BASE+'/'+route('es',key)}"><meta property="og:site_name" content="Antonio Alfonso"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title,quote=True)}"><meta property="og:description" content="{esc(description,quote=True)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{BASE}/assets/social-{lang}.jpg"><meta property="og:image:alt" content="{t('Antonio Alfonso · Economía experimental y ciencia de datos','Antonio Alfonso · Experimental economics and data science',lang)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/jpeg"><meta property="og:locale" content="{'en_GB' if lang=='en' else 'es_ES'}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="{asset('favicon.svg')}" type="image/svg+xml"><link rel="preload" href="{asset('dm-sans.woff2')}" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{asset('style.css')}">{lab_assets}<script src="{asset('app.js')}" defer></script>{''.join('<script type="application/ld+json">'+json.dumps(s,ensure_ascii=False).replace('</','<\\/')+'</script>' for s in schemas)}</head>
<body><a class="skip" href="#main">{t('Saltar al contenido','Skip to content',lang)}</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="{rel(current,route(lang,''))}"><img src="{asset('antonio-alfonso.svg')}" alt="Antonio Alfonso" width="220" height="41"></a><button class="menu-toggle" aria-controls="navigation" aria-expanded="false">{t('Menú','Menu',lang)}</button><nav class="nav" id="navigation" aria-label="{t('Navegación principal','Main navigation',lang)}">{nav}<a class="lang" aria-label="{t('Read this page in English','Leer esta página en español',lang)}" lang="{'es' if lang=='en' else 'en'}" hreflang="{'es' if lang=='en' else 'en'}" href="{rel(current,counterpart)}">{'Español' if lang=='en' else 'English'}</a></nav></div></header><main id="main" tabindex="-1">{body}</main><footer class="footer"><div class="wrap footer-inner"><div class="footer-signature"><img src="{asset('favicon.svg')}" alt="" width="44" height="44"><div><p>© 2026 Antonio Alfonso</p><p>{t('Sevilla · Actualizado el ','Seville · Updated ',lang)+date_label(lang)}</p></div></div><div class="footer-links">{link('https://github.com/Teoriadejuego','GitHub')}{link('https://orcid.org/0000-0002-5396-3711','ORCID')}{link('https://scholar.google.com/citations?user=tplq8tMAAAAJ','Google Scholar')}{link(rel(current,route(lang,'lab/')),t('Laboratorio de experimentación','Experimentation lab',lang))}{link(rel(current,route(lang,'privacy/')),t('Privacidad y créditos','Privacy and credits',lang))}</div></div></footer></body></html>'''
 path=OUT/current;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(html,encoding='utf8',newline='\n');pages.append(canon)

def contact(lang,current):
 return f'''<section class="section dark" id="contact"><div class="wrap contact-panel"><div><h2>{t('Hablemos de tu proyecto','Let’s discuss your project',lang)}</h2><p>{t('Busco un equipo de consultoría tecnológica o de ciencia de datos donde diseñar experimentos y evaluar qué cambia cuando se introduce una nueva medida.','I’m looking to join a technology consulting or data science team to design experiments and evaluate the effects of new interventions.',lang)}</p></div><div><a class="contact-link" href="mailto:aalfonsoc@gmail.com">aalfonsoc@gmail.com</a><button type="button" class="copy-email" data-copy-email="aalfonsoc@gmail.com">{t('Copiar correo','Copy email',lang)}</button><p class="copy-status small" role="status" aria-live="polite"></p><p>{t('Sevilla, España','Seville, Spain',lang)}</p>{button(current,lang,'profile/' if 'for-teams/' in current else 'for-teams/',t('Consultar mi perfil','View my profile',lang) if 'for-teams/' in current else t('Cómo puedo ayudar a tu equipo','How I can help your team',lang),'light')}</div></div></section>'''

# Editorial motifs recur across the index, the case and its associated research.
MOTIFS = {
 'sonar': 'sonar', 'rihm': 'rihm', 'arco': 'arco', 'pbis': 'pbis', 'networks': 'networks',
 'cooperation': 'cooperation', 'collective-action': 'cooperation', 'private-solutions': 'cooperation',
 'teenslab': 'teenslab', 'delay': 'delay', 'voting': 'voting', 'baking': 'pbis',
 'airplanes': 'airplanes', 'climate': 'climate', 'teen-experiments': 'teenslab',
 'triadic': 'networks', 'honesty': 'sonar', 'generosity': 'cooperation',
 'volunteering': 'sonar',
}

def thumbnail(current, item_id, *, loading='lazy'):
 motif = MOTIFS.get(item_id)
 if not motif:
  return ''
 src = rel(current, f'assets/thumb-{motif}.webp')
 return f'<img class="editorial-thumb" src="{src}" width="224" height="224" alt="" loading="{loading}" decoding="async">'

def work_card(p,lang,current):
 # The entire entry is one local link. Source links live on the project sheet.
 title=loc(p['title'],lang)
 status=loc(p['status'],lang)
 action={
  'sonar':('Probar la tirada','Try a roll'),
  'pbis':('Comparar aulas','Compare classes'),
  'rihm':('Comparar repartos','Compare splits'),
  'networks':('Explorar la red','Explore the network'),
  'collective-action':('Elegir una solución','Choose a solution'),
  'teenslab':('Examinar la muestra','Explore the sample')
 }.get(p['id'],('Probar el ejemplo','Try the example'))
 return f"""<article class="work" data-kind="{p['kind']}" data-project="{p['id']}">
 <div class="project-name">{thumbnail(current,p['id'],loading='eager')}<div><p class="meta">{esc(status)}</p>
 <h3>{link(rel(current,route(lang,'projects/'+p['id']+'/')),title)}</h3></div></div>
 <p class="summary">{esc(loc(p['summary'],lang))}</p>
 <span class="try-link" aria-hidden="true">{t(*action,lang)} <span>→</span></span></article>"""

def resource_cards(lang,current):
 # The simulator must stay network-silent when its controls scroll into view.
 loading='eager' if current.endswith('lab/index.html') else 'lazy'
 cards=[]
 for item in SOFTWARE:
  slug=RESOURCE_SLUGS[item['repo']]
  name=loc(item['title'],lang)
  motif={'aero-risk':'airplanes','open-data':'teenslab','kiki-bouba':'cooperation','antes-de-contar':'delay'}[slug]
  cards.append(f"""<article class="resource-entry">{thumbnail(current,motif,loading=loading)}<div>
   <p class="meta">{esc(loc(item['stage'],lang))}</p>
   <h3>{link(rel(current,route(lang,'projects/'+slug+'/')),name)}</h3>
   <p>{esc(loc(item['description'],lang))}</p>
   <span class="try-link" aria-hidden="true">{t('Probar la actividad','Try the activity',lang)} <span>→</span></span>
   </div></article>""")
 return '<div class="software-list resource-entries">'+''.join(cards)+'</div>'

def home_film(current,lang,scene,label):
 still=rel(current,'assets/'+scene+'.webp')
 action=t('Reproducir animación','Play animation',lang)
 return f'''<div class="film"><canvas width="1040" height="600" hidden aria-hidden="true" data-scene="{scene}" data-label="{esc(label)}" data-still="{still}"></canvas><noscript><img width="1040" height="600" alt="" src="{still}" loading="lazy"></noscript><button type="button" class="playback" hidden aria-label="{action} · {esc(label)}"></button></div>'''

def dataset_link(paper,lang):
 data=paper.get('dataset')
 if not data:return ''
 label=t('Datos','Data',lang)
 source=esc(data['source'])
 description=esc(f"{label} · {data['source']} · {paper['title']}")
 return f'<a class="dataset-link" href="{esc(data["url"])}" aria-label="{description}" title="{source}">{label}<span> · {source}</span></a>'

def featured_paper(p,lang,current):
 titles={
  'private-solutions':t('Cooperación en 34 países','Cooperation across 34 countries',lang),
  'teenslab':t('Cómo deciden los adolescentes','How teenagers make decisions',lang),
  'triadic':t('La influencia de un amigo en común','The influence of a mutual friend',lang),
  'honesty':t('Un dado para medir la honestidad','Measuring honesty with a die',lang),
 }
 summaries={
  'private-solutions':t('Cuando quienes tienen más recursos pueden protegerse por su cuenta, ¿qué ocurre con la inversión en una solución común?',
                        'When people with more resources can protect themselves, what happens to investment in a shared solution?',lang),
  'teenslab':t('TeensLab reúne datos abiertos de estudiantes en España para estudiar la paciencia, el riesgo y el pensamiento estratégico.',
               'TeensLab brings together open data from pupils in Spain to study patience, risk and strategic thinking.',lang),
  'triadic':t('Analizamos más de 60.000 relaciones declaradas por estudiantes para estudiar cómo los vínculos en común ayudan a predecir la afinidad.',
              'We analysed over 60,000 relationships reported by students to study how shared connections help predict affinity.',lang),
  'honesty':t('En un experimento con 774 participantes, invertir el orden de los premios del dado cambió cuánto dinero pedían los jugadores.',
              'In an experiment with 774 participants, reversing the order of the die’s rewards changed how much money players claimed.',lang),
 }
 key=p['id']
 title=titles.get(key,p['title'])
 venue='PNAS' if p['journal']=='Proceedings of the National Academy of Sciences' else p['journal']
 url=rel(current,route(lang,'publications/'))+'#'+key
 media=home_film(current,lang,key,title) if key in titles else thumbnail(current,key)
 return f'''<article class="featured-paper">{media}<div class="journal"><span>{esc(venue)} · {p['year']}</span>{dataset_link(p,lang)}</div><h3>{link(url,title)}</h3><p>{esc(summaries.get(key,p['summary'][lang]))}</p></article>'''

def compact_project(p,lang,current):
 key=p['id']
 title=loc(p['title'],lang)
 media=home_film(current,lang,key,title) if key in ('pbis','rihm') else thumbnail(current,key)
 summary={
  'pbis':t('Explora las relaciones de un aula con datos simulados de 1.512 estudiantes.',
           'Explore classroom relationships with simulated data for 1,512 pupils.',lang),
  'rihm':t('Compara las decisiones de reparto de una clase con una referencia internacional.',
           'Compare a class’s allocation decisions with an international benchmark.',lang),
 }.get(key,loc(p['summary'],lang))
 url=rel(current,route(lang,'projects/'+key+'/'))
 return f'''<article class="compact-project">{media}<div><p class="meta">{esc(loc(p['status'],lang))}</p><h3>{link(url,title)}</h3><p>{esc(summary)}</p></div></article>'''

def home(lang):
 c=route(lang,'index.html')
 research=''.join(featured_paper(PUB_BY_ID[key],lang,c) for key in HOME_RESEARCH)
 projects=''.join(compact_project(PROJECT_BY_ID[key],lang,c) for key in HOME_PROJECTS)
 topics=[('networks',t('Análisis de redes','Network analysis',lang)),('collective-action',t('Cooperación','Cooperation',lang)),('teenslab',t('Preferencias','Preferences',lang))]
 captions=''.join(f'<a href="{rel(c,route(lang,"projects/"+slug+"/"))}"'+(' hidden' if index else '')+f'>{caption}</a>' for index,(slug,caption) in enumerate(topics))
 body=f'''<section class="opening"><div class="wrap opening-inner">
 <div class="opening-copy">
 <a class="identity" href="{rel(c,route(lang,'profile/'))}"><img width="66" height="66" src="{rel(c,'assets/portrait-400.webp')}" alt="Antonio Alfonso" fetchpriority="high"><span>{t('Economista experimental, PhD','Experimental economist, PhD',lang)}<small>{t('Universidad de Sevilla','University of Seville',lang)}</small></span></a>
 <h1>{t('Estudio cómo<br>tomamos decisiones.','I study how<br>we make decisions.',lang)}</h1>
 <p class="lead">{t('Diseño experimentos y desarrollo herramientas de análisis para entender cómo influyen el riesgo, el tiempo y los demás en lo que elegimos.','I design experiments and build analytical tools to understand how risk, time and other people shape our choices.',lang)}</p>
 <div class="actions">{button(c,lang,'projects/',t('Ver proyectos','View projects',lang))}{link(rel(c,route(lang,'profile/')),t('Perfil y CV','Profile and CV',lang),'text-action')}</div>
 </div>
 <figure class="atlas"><div class="sculpture"><canvas aria-hidden="true" hidden data-still="{rel(c,'assets/atlas.webp')}"></canvas><noscript><img alt="" src="{rel(c,'assets/atlas.webp')}" width="840" height="700"></noscript></div>
 <figcaption><button type="button" hidden class="playback" aria-label="{t('Pausar animación','Pause animation',lang)}"></button>
 <div class="topics" aria-live="polite">{captions}</div>
 <div class="turns" hidden><button type="button" data-step="-1" aria-label="{t('Tema anterior','Previous topic',lang)}"></button><button type="button" data-step="1" aria-label="{t('Tema siguiente','Next topic',lang)}"></button></div>
 </figcaption></figure></div></section>
 <section class="section home-research"><div class="wrap"><div class="section-head"><h2>{t('Investigación publicada','Published research',lang)}</h2>{link(rel(c,route(lang,'publications/')),t('Publicaciones y datos','Publications and data',lang),'text-action')}</div>
 <div class="paper-grid">{research}</div></div></section>
 <section class="section tint home-projects"><div class="wrap"><div class="section-head"><h2>{t('Proyectos seleccionados','Selected projects',lang)}</h2>{link(rel(c,route(lang,'projects/')),t('Todos los proyectos','All projects',lang),'text-action')}</div>
 <div class="compact-projects">{projects}</div></div></section>
 <section class="section invitation"><div class="wrap"><div><h2>{t('¿Y tú cómo decides?','How do you decide?',lang)}</h2><p>{t('Lanza un avión de papel, negocia un reparto y elige cuánto esperar. Siete retos breves dibujan tu perfil de decisiones.','Launch a paper plane, negotiate a split and choose how long to wait. Seven short challenges reveal your decision profile.',lang)}</p></div>{button(c,lang,'lab/decisiones/',t('Jugar en el Lab','Play in the Lab',lang))}</div></section>
 <script src="{rel(c,'assets/atlas.js')}" defer></script>'''+contact(lang,c)
 shell(lang,'',t('Antonio Alfonso | Economía experimental y ciencia de datos','Antonio Alfonso | Experimental economics and data science',lang),t('Antonio Alfonso, economista experimental y profesor de la Universidad de Sevilla. Investigación sobre decisiones, análisis de redes y proyectos de datos en R y Python.','Antonio Alfonso, experimental economist at the University of Seville. Research on decision-making, network analysis and data projects in R and Python.',lang),body)

def bibliography_entries(publications):
 entries=[]
 for p in publications:
  fields=[('title',p['title']),('author',' and '.join(a['family']+', '+a['given'] for a in p['author_parts'])),('journal',p['journal']),('year',str(p['year'])),('doi',p['doi']),('volume',p['volume']),('number',p['issue']),('pages',p['pages'])]
  if p.get('open_access'):
   fields.append(('url',p['open_access']['url']))
   if p['open_access']['kind']!='published':fields.append(('note',loc(p['version'],'en') if p.get('version') else 'Open '+p['open_access']['kind']))
  entries.append('@article{alfonso_'+p['id'].replace('-','_')+',\n'+',\n'.join('  '+key+'={'+value+'}' for key,value in fields)+'\n}')
 return entries

def dataset_schema(record, lang):
 doi_url='https://doi.org/'+record['doi']
 return {'@context':'https://schema.org','@type':'Dataset','@id':record['url'],
         'url':record['url'],'identifier':record['doi'],'sameAs':doi_url,
         'name':record['name'],'description':loc(record['description'],lang),
         'creator':[{'@type':'Person','name':name} for name in record['creators']],
         'license':DATA_LICENSES[record['license']][1]}

def dataset_details(paper, lang):
 record=DATASETS.get(paper.get('dataset',{}).get('url'))
 if not record:return ''
 label=DATA_LICENSES[record['license']][0]
 return (f'<details class="author-details dataset-details"><summary>{t("Ficha de datos","Dataset details",lang)}</summary>'
         f'<p><strong lang="en">{esc(record["name"])}</strong><br>{esc(loc(record["description"],lang))}</p>'
         f'<p>{t("Autoría de los datos","Data creators",lang)} · {esc("; ".join(record["creators"]))}</p>'
         f'<p>{label} · DOI {esc(record["doi"])}</p></details>')

def paper_details(paper, lang, doi_url=None):
 keywords = ' · '.join(esc(word) for word in paper['keywords'][lang])
 repository = paper['repository']
 links = [link(doi_url, 'DOI')] if doi_url else []
 # SSRN landing pages and their DOIs point to the same manuscript.
 if not (doi_url and doi_url.startswith('https://doi.org/10.2139/ssrn.')):
  label=loc(repository['label'],lang)
  short_label=label.split(' · ')[0]
  if short_label in ('Documento de trabajo','Working paper'):short_label=t('Versión previa','Preprint',lang)
  links.append(f'<a href="{esc(repository["url"])}" title="{esc(label)}">{esc(short_label)}</a>')
 links.append(dataset_link(paper,lang))
 return (f'<p class="paper-keywords">{keywords}</p>'
         f'<div class="pub-links">{"".join(links)}</div>'+dataset_details(paper,lang))

def publication_page(lang):
 c=route(lang,'publications/index.html');entries=[];schemas=[]
 opts=[('experiments',t('Experimentos','Experiments',lang)),('networks',t('Redes','Networks',lang)),('data',t('Con datos','With open data',lang)),('behavior',t('Comportamiento','Behaviour',lang))]
 topic_words={'experiments':'Experimentos Experiments','networks':'Redes Networks','data':'Datos abiertos Open data','behavior':'Comportamiento Behaviour Behavior'}
 years=sorted({p['year'] for p in PUBS},reverse=True)
 for p in PUBS:
  authors=p['authors'];short='; '.join(authors if len(authors)<10 else authors[:6])+(' et al.' if len(authors)>=10 else '')
  authorhtml=esc(short)
  for name in ['Antonio Alfonso-Costillo','Antonio Alfonso','A. Alfonso']:
   if name in short:authorhtml=authorhtml.replace(esc(name),'<strong>'+esc(name)+'</strong>',1);break
  venue=p["journal"]+(f" · {p['volume']}" if p['volume'] else '')+(f"({p['issue']})" if p['issue'] else '')+(f", {p['pages']}" if p['pages'] else '')
  fullauthors=('<details class="author-details"><summary>'+t('Ver autoría completa','View all authors',lang)+f' ({len(authors)})</summary><ol class="authors-list">'+''.join('<li>'+esc(a)+'</li>' for a in authors)+'</ol></details>') if len(authors)>=10 else ''
  position=next((i for i,a in enumerate(authors,1) if a in ['Antonio Alfonso-Costillo','Antonio Alfonso','A. Alfonso']),None)
  if len(authors)>=10 and position and position>6:authorhtml+=' <span class="author-position">'+t(f'Antonio Alfonso: autor {position} de {len(authors)}.',f'Antonio Alfonso: author {position} of {len(authors)}.',lang)+'</span>'
  doi_url='https://doi.org/'+p['doi']
  access=p.get('open_access')
  searchable=' '.join([p['title'],p['journal'],str(p['year']),p['doi'],' '.join(authors),loc(p['summary'],lang),*p['keywords'][lang],topic_words[p['topic']]])
  dataset=p.get('dataset')
  searchable+=' '+loc(p['repository']['label'],lang).split(' · ')[-1]
  if dataset:
   searchable+=' '+topic_words['data']+' '+dataset['source']+' '+dataset['url']
  entries.append(f'''<article class="publication"{' data-open' if dataset else ''} id="{p['id']}" data-search="{esc(searchable,quote=True)}" data-topic="{p['topic']}" data-year="{p['year']}"><div class="year">{p['year']}{thumbnail(c,p["id"],loading="eager")}</div><div class="publication-content"><h2 lang="en">{esc(p['title'])}</h2><p class="venue">{esc(venue)}</p><p class="authors">{authorhtml}</p>{fullauthors}{paper_details(p,lang,doi_url)}</div></article>''')
  schemas.append({'@context':'https://schema.org','@type':'ScholarlyArticle','@id':'https://doi.org/'+p['doi'],'name':p['title'],'datePublished':str(p['year']),'keywords':p['keywords'][lang],'description':loc(p['summary'],lang),'identifier':{'@type':'PropertyValue','propertyID':'DOI','value':p['doi']},'url':'https://doi.org/'+p['doi'],'author':[dict({'@type':'Person','name':a,'givenName':parts['given'],'familyName':parts['family']},**({'@id':BASE+'/#antonio-alfonso'} if a in ['Antonio Alfonso','Antonio Alfonso-Costillo','A. Alfonso'] else {})) for a,parts in zip(authors,p['author_parts'])],'isPartOf':{'@type':'Periodical','name':p['journal']}})
  if dataset:
   # Reference the shared record by URL. A project link alone does not establish a Dataset.
   schemas[-1]['isBasedOn']={'@id':dataset['url'],'url':dataset['url']}
  if access and access['kind']=='published':
   schemas[-1]['encoding']={'@type':'MediaObject','contentUrl':access['url'],'name':p['title'],'isAccessibleForFree':True}
 # A deposit may underpin several papers. Describe it just once per language.
 linked={p['dataset']['url'] for p in PUBS+WORKING if p.get('dataset')}
 schemas.extend(dataset_schema(record,lang) for url,record in DATASETS.items() if url in linked)
 working=''.join(f'''<article class="research-row"><p class="status-label">{esc(loc(w['status'],lang))} · {w['year']}</p><h3 lang="en">{esc(w['title'])}</h3><p class="small">{esc(w['authors'])}</p>{paper_details(w,lang,w['url'] if w['url'].startswith('https://doi.org/') else None)}</article>''' for w in WORKING)
 profile_links=''.join(link(url,label) for label,url in RESEARCH_PROFILES.items())
 body=f'''<section class="page-heading catalogue-heading research-heading"><div class="wrap">
 <h1>{t('Investigación','Research',lang)}</h1>
 <p class="lead">{t('Estudio cómo influyen el riesgo, el tiempo y las relaciones sociales en nuestras decisiones.','I study how risk, time and social ties shape our decisions.',lang)}</p>
 <nav class="subnav" aria-label="{t('En esta página','On this page',lang)}">
 <a href="#articles">{len(PUBS)} {t('artículos','articles',lang)}</a>
 <a href="#working-papers">{len(WORKING)} {t('documentos de trabajo','working papers',lang)}</a>
 <a href="#research-profiles">{t('Perfiles académicos','Research profiles',lang)}</a>
 {link(rel(c,'downloads/publications.bib'),t('Bibliografía · BibTeX','Bibliography · BibTeX',lang),'bib-download')}
 </nav></div></section>
 <section class="section" id="articles" aria-label="{t('Artículos publicados','Published articles',lang)}"><div class="wrap"><fieldset class="filters"><legend>{t('Filtrar artículos','Filter articles',lang)}</legend><div><label for="pub-search">{t('Buscar por título, autor, tema o repositorio','Search by title, author, topic or repository',lang)}</label><input id="pub-search" aria-controls="article-results" name="q" type="search" autocomplete="off" placeholder="{t('Riesgo, PNAS, Zenodo…','Risk, PNAS, Zenodo…',lang)}"></div><div><label for="pub-topic">{t('Filtrar por','Filter by',lang)}</label><select id="pub-topic" aria-controls="article-results" name="topic"><option value="">{t('Ver todos','View all',lang)}</option>{''.join('<option value="'+k+'">'+v+'</option>' for k,v in opts)}</select></div><div><label for="pub-year">{t('Año','Year',lang)}</label><select id="pub-year" aria-controls="article-results" name="year"><option value="">{t('Todos','All',lang)}</option>{''.join(f'<option value="{y}">{y}</option>' for y in years)}</select></div></fieldset><div class="filter-summary"><p class="count" id="pub-count" role="status" aria-live="polite"></p><button type="button" id="pub-reset" class="button outline" hidden>{t('Limpiar filtros','Clear filters',lang)}</button></div><noscript><p class="no-js">{t('La lista completa está disponible. Los filtros requieren JavaScript.','The complete list is available. Filters require JavaScript.',lang)}</p></noscript><div id="article-results">{''.join(entries)}</div><p class="empty" id="pub-empty" hidden>{t('No hay resultados. Prueba otro término o elimina los filtros.','No matches. Try another term or clear the filters.',lang)}</p></div></section><section class="section tint" id="working-papers"><div class="wrap"><h2>{t('Documentos de trabajo','Working papers',lang)}</h2><div class="research-list">{working}</div></div></section>
 <section id="research-profiles" class="section"><div class="wrap"><h2>{t('Perfiles académicos','Research profiles',lang)}</h2>
 <div class="research-links">{profile_links}</div></div></section>'''
 shell(lang,'publications/',t('Investigación de Antonio Alfonso | Publicaciones y datos','Antonio Alfonso | Research publications and data',lang),t('Artículos y documentos de trabajo de Antonio Alfonso sobre economía experimental, con enlaces a textos y datos abiertos.','Experimental economics papers by Antonio Alfonso, with links to publications, working papers and open datasets.',lang),body,'publications/',schemas)

def projects_page(lang):
 c=route(lang,'projects/index.html')
 def tr(es,en):return t(es,en,lang)
 groups=[('software',tr('Aplicaciones','Applications')),('research',tr('Investigación aplicada','Applied research')),
         ('resources',tr('Recursos docentes','Teaching resources')),('transfer',tr('Transferencia','Knowledge transfer'))]
 menu=''.join(link('#'+key,label) for key,label in groups)
 visible=[p for p in PROJECTS if p.get('listed',True)]
 sections=''.join(f"""<section id="{key}" class="project-group"><h2>{label}</h2><div class="work-grid">
   {''.join(work_card(p,lang,c) for p in visible if p['kind']==key)}</div></section>""" for key,label in groups[:2])
 records=[
  (link(rel(c,route(lang,'projects/sonar/')),'SONAR')+' · 2026',tr('Investigador responsable del contrato FIUS–Fundación Cotec sobre honestidad y normas sociales.','Principal investigator for the FIUS–Fundación Cotec contract on honesty and social norms.')),
  (link(rel(c,route(lang,'projects/gala/')),'GALA')+' · 2024',tr('Dirigí un experimento sobre sistemas de votación con más de 700 participantes en la Gala Cotec.','I led a voting systems experiment with over 700 participants at the Cotec Gala.')),
  ('I Smart Prompts Hackathon · 2024/25',tr('Dirigí este proyecto de innovación docente.','I led this teaching innovation project.')),
  ('DENT, ENCON, Between &amp; Within',tr('Participé en equipos que investigan la toma de decisiones, la educación y las redes sociales.','I worked with research teams studying decision-making, education and social networks.')),
  ('OutLabExp, AACID, GLOBE',tr('Colaboraciones en experimentos de campo, cooperación para el desarrollo e investigación internacional.','Collaborations on field experiments, development cooperation and international research.'))]
 body=f"""<section class="page-heading catalogue-heading"><div class="wrap">
 <h1>{tr('Proyectos','Projects')}</h1>
 <p class="lead">{tr('¿Cómo cambia una decisión cuando cambia el contexto? Explora una red, prueba un experimento o compara dos reglas de votación.','How does context change a decision? Explore a network, try an experiment or compare two voting rules.')}</p>
 <nav class="subnav" aria-label="{tr('En esta página','On this page')}">{menu}</nav></div></section>
 <div class="section project-index"><div class="wrap">{sections}</div></div>
 <section class="section tint studio-resources" id="resources"><div class="wrap"><h2>{groups[2][1]}</h2>{resource_cards(lang,c)}</div></section>
 <section class="section" id="transfer"><div class="wrap transfer-grid"><div>
 <h2>{tr('Transferencia y colaboraciones','Knowledge transfer and collaborations')}</h2>
 <p>{tr('He dirigido proyectos con la Fundación Cotec y colaborado con equipos de economía experimental y educación.','I have led projects with Fundación Cotec and worked with teams in experimental economics and education.')}</p>
 <div class="institution-links">{link('https://investigacion.us.es/sisius/sis_showpub.php?idpers=45496',tr('Universidad de Sevilla','University of Seville'))}
 {link('https://loyolabehlab.org/members/antonio-alfonso/','Loyola Behavioral Lab')}
 {link('https://github.com/Teoriadejuego?tab=repositories',tr('Todos los repositorios','All repositories'))}</div></div>
 <dl>{''.join('<div><dt>'+name+'</dt><dd>'+detail+'</dd></div>' for name,detail in records)}</dl></div></section>"""+contact(lang,c)
 shell(lang,'projects/',tr('Proyectos de Antonio Alfonso | Software, datos y experimentos','Antonio Alfonso projects | Software, data and experiments'),tr('Prueba ejemplos de economía experimental, visualización de redes y análisis de datos con SONAR, PBIS, RIHM y TeensLab.','Try examples of experimental economics, network visualisation and data analysis with SONAR, PBIS, RIHM and TeensLab.'),body,'projects/')

def project_sheet(lang,slug,title,status,summary,role,links,notes,related,kind,motif,tags=()):
 """Keep the original materials accessible even without the interactive script."""
 def tr(es,en):return t(es,en,lang)
 key='projects/'+slug+'/'
 c=route(lang,key+'index.html')
 root=rel(c,route(lang,'projects/'))
 refs=''.join(link(url,label) for url,label in links)
 more=''.join('<div><h3>'+esc(label)+'</h3><p>'+esc(detail)+'</p></div>' for label,detail in notes)
 taglist=''.join('<span class="tag">'+esc(loc(item,lang))+'</span>' for item in tags)
 next_project=PROJECT_BY_ID[related]
 next_url=rel(c,route(lang,'projects/'+related+'/'))
 return f"""<article class="project-sheet">
 <div class="wrap"><nav class="breadcrumb" aria-label="{tr('Proyectos','Projects')}">{link(root,tr('← Todos los proyectos','← All projects'))}</nav>
 <div class="case-top" data-project="{slug}" data-kind="{kind}">
  <div class="sheet-copy">
   <div class="sheet-type">{thumbnail(c,motif,loading='eager')}<span>{esc(status)}</span></div>
   <h1>{esc(title)}</h1><p class="lead">{esc(summary)}</p>
   <aside class="case-aside"><h2>{tr('Mi aportación','My contribution') if kind!='teaching' else tr('Qué aprenderás','What you will learn')}</h2><p>{esc(role)}</p></aside>
  </div>
  <div class="sheet-exercise">
   <section class="visual" hidden data-studio="{slug}" aria-labelledby="try-question">
    <span class="try-label">{tr('Ejemplo interactivo con datos simulados','Interactive example with simulated data')}</span>
    <h2 class="try-question" id="try-question"></h2>
    <p class="try-rule" id="try-rule"></p>
    <svg class="schematic" viewBox="0 0 400 155" aria-hidden="true" focusable="false"></svg>
    <div class="try-choices" role="group" aria-labelledby="try-question" aria-describedby="try-rule"></div>
    <p class="try-result" role="status" aria-atomic="true"></p>
   </section>
   <noscript><p>{tr('Activa JavaScript para probar el ejemplo. Los materiales originales están disponibles aquí debajo.','Enable JavaScript to try the example. The original materials are available below.')}</p></noscript>
   <div class="case-actions"><span>{tr('Más información','Further information') if kind=='transfer' else tr('Material original','Original material')}</span>{refs}</div>
  </div>
 </div>
 <details class="sheet-notes"><summary>{tr('Más sobre el proyecto','About the project')}</summary>
 <div class="sheet-details">{more}</div><div class="tags">{taglist}</div></details>
 <div class="sheet-next"><span>{tr('Proyecto relacionado','Related project')}</span>{link(next_url,loc(next_project['title'],lang)+' →')}</div></div></article>"""+contact(lang,c)

def emit_project(lang,slug,title,seo,summary,body):
 key='projects/'+slug+'/'
 crumbs=[(t('Inicio','Home',lang),''),(t('Proyectos','Projects',lang),'projects/'),(title,key)]
 schema={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':label,'item':BASE+'/'+route(lang,url)} for i,(label,url) in enumerate(crumbs,1)]}
 shell(lang,key,seo+' | Antonio Alfonso',summary,body,'projects/',[schema])

def case_page(p,lang):
 def tr(es,en):return t(es,en,lang)
 def get(field):return loc(p[field],lang)
 links=[]
 if p.get('demo'):
  caption={'pbis':tr('Demo completa de PBIS','Full PBIS demo'),'rihm':tr('Panel del alumnado','Student dashboard')}.get(p['id'],tr('Demo completa','Full demo'))
  links.append((p['demo'],caption))
 if p.get('repo'):
  source=p.get('source','')
  code=source if source.startswith('https://github.com/') else 'https://github.com/Teoriadejuego/'+p['repo']
  links.append((code,tr('Código en GitHub','Code on GitHub')))
  if source and code!=source:links.append((source,tr('Ficha institucional','Institutional record')))
 if p.get('doi'):
  pub=next(a for a in PUBS if a['doi'].casefold()==p['doi'].casefold())
  links.append(('https://doi.org/'+p['doi'],tr('Artículo · DOI','Article · DOI')))
  repo=pub.get('repository')
  if repo:links.append((repo['url'],loc(repo['label'],lang)))
 for item in p.get('additional_links',[]):links.append((item['url'],loc(item['label'],lang)))
 if p['id']=='pbis':
  links.append((rel(route(lang,'projects/pbis/index.html'),'assets/pbis-product.webp'),tr('Captura del aula','Class screenshot')))
 notes=[(get('heading'),get('problem')),(tr('Método','Method'),get('work')),
        (tr('Resultado del estudio','Study findings') if p['kind']=='research' else tr('Qué incluye','What is included'),get('evidence')),
        (tr('Aplicación práctica','Practical use'),get('value'))]
 body=project_sheet(lang,p['id'],get('title'),get('status'),get('summary'),get('role'),links,notes,p['related'],p['kind'],p['id'],p['tags'])
 emit_project(lang,p['id'],get('title'),get('seo_title'),get('summary'),body)

def teaching_pages(lang):
 def tr(es,en):return t(es,en,lang)
 # These short examples teach one concept each. They do not reproduce the original experiments.
 content={
  'aero-risk':('airplanes','sonar',tr('A distinguir entre el premio de un acierto y la ganancia media que cabe esperar tras muchos lanzamientos.','To distinguish a successful throw’s reward from the average return over many throws.'),
    tr('Multiplica la probabilidad de acierto por el premio. Compara los seis resultados y fíjate en qué distancia deja de compensar el riesgo.','Multiply the probability of a hit by the reward. Compare all six distances and see where extra risk stops paying off.'),
    tr('Los cuadernos de Python permiten estudiar decisiones de riesgo con 128 registros sintéticos. Las probabilidades de esta página son ilustrativas.','Python notebooks let you study risk decisions using 128 synthetic records. The probabilities shown here are illustrative.')),
  'open-data':('teenslab','teenslab',tr('A comprobar la identidad de cada registro antes de calcular indicadores y a documentar cómo se limpian los datos.','To check record IDs before calculating indicators and document how the data is cleaned.'),
    tr('Compara la media con y sin la segunda fila C. La misma respuesta puede corresponder a dos personas distintas. Revisa el identificador antes de eliminar una fila.','Compare the mean with and without the second C row. Two people can give the same answer. Check the ID before removing a row.'),
    tr('El material incluye un cuaderno Jupyter y una aplicación Streamlit para recorrer las fases de un proyecto de ciencia abierta.','A Jupyter notebook and a Streamlit app take you through the stages of an open science project.')),
  'kiki-bouba':('cooperation','networks',tr('A definir una regla de clasificación que permita comparar respuestas a la misma pregunta.','To define a coding rule that lets you compare answers to the same question.'),
    tr('Cada respuesta se puede codificar según el contorno elegido. Una sola elección describe esa asociación puntual. Para hablar de un patrón hacen falta más observaciones.','Code each choice by the selected outline. One choice describes a single association. A pattern requires more observations.'),
    tr('La demostración original en Python trabaja con respuestas de texto, expresiones regulares y documentación FAIR. Aquí la elección se hace con dos botones.','The original Python demo uses text responses, regular expressions and FAIR documentation. This example uses two buttons.')),
  'antes-de-contar':('delay','rihm',tr('A detectar cómo un tiempo excepcionalmente largo cambia la media de un grupo pequeño.','To spot how one unusually long time changes the mean in a small group.'),
    tr('Ordena los cinco tiempos. El valor central es la mediana. Al calcular la media, los 74 minutos de la visita más larga pesan en la suma.','Order the five times. The middle value is the median. When calculating the mean, the 74-minute visit contributes to the sum.'),
    tr('Esta pista está inspirada en el juego de estadística por Sevilla. La actividad completa incluye más decisiones y un cuaderno de la sesión.','This clue is inspired by the Seville statistics game. The full activity includes further decisions and a session workbook.'))}
 for item in SOFTWARE:
  slug=RESOURCE_SLUGS[item['repo']]
  motif,related,aim,method,material=content[slug]
  name=loc(item['title'],lang)
  summary=loc(item['description'],lang)
  refs=[('https://github.com/Teoriadejuego/'+item['repo'],tr('Repositorio en GitHub','GitHub repository'))]
  if item.get('demo'):refs.insert(0,(item['demo'],tr('Juego completo','Full game')))
  notes=[(tr('En qué fijarte','What to look for'),method),(tr('Actividad completa','Full activity'),material)]
  body=project_sheet(lang,slug,name,loc(item['stage'],lang),summary,aim,refs,notes,related,'teaching',motif)
  emit_project(lang,slug,name,name+' · '+tr('Actividad interactiva','Interactive activity'),summary,body)
 summary=tr('¿Puede cambiar el ganador sin que nadie cambie sus preferencias? Compara una elección a una vuelta con una segunda ronda entre los dos candidatos más votados.','Can the winner change without anyone changing their preferences? Compare a single round with a run-off between the two leading candidates.')
 notes=[(tr('Reglas de votación','Voting rules'),tr('En una sola vuelta gana la candidatura con más votos. En la segunda vuelta, los votantes de la tercera opción eligen entre las dos finalistas.','In a single round, the candidate with the most votes wins. In the run-off, supporters of the third candidate choose between the two finalists.')),
        (tr('Alcance del ejemplo','Scope of this example'),tr('Los nueve votos son ficticios. Sirven para entender el efecto de la regla electoral y no representan los resultados de la Gala Cotec.','The nine fictional votes illustrate the effect of the electoral rule. They are separate from the findings of the Cotec Gala.'))]
 body=project_sheet(lang,'gala','GALA',tr('Sistemas de votación · 2024','Voting systems · 2024'),summary,tr('Dirigí el experimento sobre sistemas de votación con más de 700 participantes en la Gala Cotec de 2024.','I led the voting systems experiment with over 700 participants at the 2024 Cotec Gala.'),[('https://investigacion.us.es/sisius/sis_showpub.php?idpers=45496',tr('Perfil institucional','Institutional profile'))],notes,'sonar','transfer','voting')
 emit_project(lang,'gala','GALA',tr('GALA · Sistemas de votación','GALA · Voting systems'),summary,body)



def teams_page(lang):
 c=route(lang,'for-teams/index.html')
 areas=[('Experimentación y evaluación','Experimentation and evaluation','Diseño de hipótesis, tratamientos, medidas e interpretación de resultados.','Hypothesis, treatment and measurement design, with careful interpretation of results.','sonar','SONAR'),('Ciencia de datos aplicada','Applied data science','Medición del comportamiento, análisis estadístico, redes y documentación reproducible.','Behavioural measurement, statistical analysis, networks and reproducible documentation.','teenslab','TeensLab'),('Herramientas para decidir','Decision-support tools','Interfaces de consulta que conectan datos, contexto y trabajo profesional.','Interfaces connecting data, context and professional work.','rihm','RIHM')]
 proof={
 'sonar':(t('Investigador responsable FIUS–Cotec.','Principal investigator, FIUS–Cotec.',lang),t('Código y protocolo de experimentación.','Code and experimental protocol.',lang)),
 'teenslab':(t('Diseño y realización del experimento, análisis y revisión del artículo.','Experiment design and implementation, analysis and paper review.',lang),t('Artículo, datos y documentación abiertos.','Open paper, data and documentation.',lang)),
 'rihm':(t('Desarrollo de herramientas para publicar y comparar resultados.','Development of tools for publishing and comparing results.',lang),t('Código y panel público de resultados agregados.','Source code and public dashboard of aggregate results.',lang))}
 cards=''.join('<article>'+thumbnail(c,key)+'<h3>'+t(a,b,lang)+'</h3><p>'+t(d,e,lang)+'</p><dl class="fit-evidence"><dt>'+t('Mi aportación','My contribution',lang)+'</dt><dd>'+proof[key][0]+'</dd><dt>'+t('Qué puedes revisar','What you can review',lang)+'</dt><dd>'+proof[key][1]+'</dd><dt>'+t('Fase del proyecto','Project stage',lang)+'</dt><dd>'+esc(loc(PROJECT_BY_ID[key]['status'],lang))+'</dd></dl>'+link(rel(c,route(lang,'projects/'+key+'/')),t('Ver evidencia: ','Explore evidence: ',lang)+name)+'</article>' for a,b,d,e,key,name in areas)
 body=f'''<section class="page-heading"><div class="wrap"><h1>{t('Para equipos de datos y consultoría.','For data and consulting teams.',lang)}</h1><p class="lead">{t('Busco aportar diseño experimental, análisis de datos y desarrollo de herramientas a equipos que necesiten evaluar cambios y hacer utilizable la evidencia.','I want to bring experimental design, data analysis and tool development to teams that need to evaluate change and make evidence usable.',lang)}</p><div class="actions">{link('mailto:aalfonsoc@gmail.com',t('Conversar sobre una oportunidad','Discuss an opportunity',lang),'button')}{button(c,lang,'profile/',t('Trayectoria y CV académico','Experience and academic CV',lang),'outline')}</div></div></section><section class="section"><div class="wrap"><h2>{t('Dónde puede encajar mi perfil.','Where my profile can contribute.',lang)}</h2><div class="fit-grid">{cards}</div><dl class="hiring-facts"><div><dt>{t('Base','Based in',lang)}</dt><dd>{t('Sevilla, España','Seville, Spain',lang)}</dd></div><div><dt>{t('Puesto actual','Current position',lang)}</dt><dd>{t('Profesor Ayudante Doctor, Universidad de Sevilla','Assistant Professor, University of Seville',lang)}</dd></div><div><dt>{t('Formación','Education',lang)}</dt><dd>{t('Doctor en Administración y Dirección de Empresas; máster en Economía Cuantitativa','PhD in Business Administration; MSc in Quantitative Economics',lang)}</dd></div></dl></div></section><section class="section tint"><div class="wrap split"><div><h2>{t('Evidencia para una conversación técnica.','Evidence for a technical conversation.',lang)}</h2><p>{t('Puedes consultar código, demostraciones y artículos antes de hablar conmigo. Los casos distinguen mi participación, el trabajo del equipo y la madurez de cada herramienta.','You can inspect code, demonstrations and papers before speaking with me. Each case distinguishes my involvement, the team’s work and the maturity of the tool.',lang)}</p></div><div><h3>{t('Comunicar también forma parte del trabajo','Communication is part of the work',lang)}</h3><p>{t('La docencia universitaria, la formación en análisis y programación y la colaboración internacional sostienen mi experiencia explicando métodos y resultados a públicos distintos.','University teaching, analysis and programming training, and international collaboration underpin my experience explaining methods and results to different audiences.',lang)}</p>{button(c,lang,'projects/',t('Explorar todos los casos','Explore all cases',lang),'outline')}</div></div></section><section class="section"><div class="wrap"><h2>{t('Cómo abordaría un reto del equipo.','How I would approach a team challenge.',lang)}</h2><p class="muted">{t('Propuesta de enfoque para adaptar al puesto, al contexto y a los datos disponibles.','A proposed approach to adapt to the role, context and available data.',lang)}</p><ol class="approach"><li><h3>{t('Precisar la decisión','Define the decision',lang)}</h3><p>{t('Qué necesita decidir el equipo, quién utilizará el resultado y qué información falta. Entregable: pregunta y criterio de evaluación acordados.','What the team needs to decide, who will use the result and what information is missing. Deliverable: an agreed question and evaluation criterion.',lang)}</p></li><li><h3>{t('Diseñar la evidencia','Design the evidence',lang)}</h3><p>{t('Elegir medidas, comparación y controles de calidad. Entregable: protocolo y estructura de datos documentados.','Choose measures, a comparison and quality checks. Deliverable: a documented protocol and data structure.',lang)}</p></li><li><h3>{t('Analizar y construir','Analyse and build',lang)}</h3><p>{t('Contrastar la pregunta y preparar una interfaz o análisis reproducible según el problema. Entregable: resultados revisables y prototipo cuando aporte valor.','Examine the question and prepare an interface or reproducible analysis as the problem requires. Deliverable: inspectable results and a prototype where useful.',lang)}</p></li><li><h3>{t('Facilitar la continuidad','Support continued use',lang)}</h3><p>{t('Explicar supuestos, límites y uso del trabajo. Entregable: documentación que permita revisar, reproducir y ampliar.','Explain assumptions, limitations and use. Deliverable: documentation enabling review, reproduction and extension.',lang)}</p></li></ol></div></section>'''+contact(lang,c)
 body=body.replace('mailto:aalfonsoc@gmail.com', 'mailto:aalfonsoc@gmail.com?subject='+t('Consulta%20profesional%20desde%20el%20portfolio','Professional%20enquiry%20from%20the%20portfolio',lang))
 shell(lang,'for-teams/',t('Antonio Alfonso para equipos de datos y consultoría','Antonio Alfonso for data and consulting teams',lang),t('Cómo evalúo intervenciones y analizo datos de comportamiento para equipos de consultoría tecnológica. Explora los proyectos SONAR, TeensLab y RIHM.','How I evaluate interventions and analyse behavioural data for technology consulting teams. Explore SONAR, TeensLab and RIHM.',lang),body,'for-teams/')

def profile(lang):
 c=route(lang,'profile/index.html')
 jobs=[('2025–',t('Profesor Ayudante Doctor · Departamento de Economía Aplicada I · Universidad de Sevilla','Assistant Professor · Department of Applied Economics I · University of Seville',lang),t('Docencia en Estadística e investigación.','Statistics teaching and research.',lang)),('2024–2025','Universidad Loyola Andalucía',t('Profesor Adjunto.','Faculty appointment: Profesor Adjunto.',lang)),('2023–2024','Universidad Loyola Andalucía',t('Profesor Ayudante Doctor.','Faculty appointment: Profesor Ayudante Doctor.',lang)),('2022–2023','Universidad Loyola Andalucía',t('Profesor Asistente.','Faculty appointment: Profesor Asistente.',lang)),('2020–2022','Universidad Loyola Andalucía',t('Ayudante de investigación con docencia.','Research assistant with teaching duties.',lang)),('2019–2020','Universidad Pablo de Olavide',t('Profesor sustituto interino de Economía.','Temporary lecturer in Economics.',lang)),('2018–2019','Universidad Pablo de Olavide',t('Trabajo técnico de investigación y análisis de datos en Ciencias Experimentales.','Research technical work and data analysis in Experimental Sciences.',lang))]
 edu=[('2022',t('Doctor en Administración y Dirección de Empresas','PhD in Business Administration',lang),'Universidad Pablo de Olavide. '+t('Cum laude y mención internacional. Tesis sobre economía del comportamiento.','Cum laude and International Doctorate distinction. Thesis on behavioural economics.',lang)),('2020',t('Máster en Profesorado','Master’s in Teacher Education',lang),'Universidad Pablo de Olavide'),('2017',t('Máster en Economía Cuantitativa','MSc in Quantitative Economics',lang),'Universidad de Alicante'),('2015',t('Grado en Análisis Económico','Bachelor’s in Economic Analysis',lang),'Universidad Pablo de Olavide'),('2010',t('Grado en Ingeniería de la Edificación','Bachelor’s in Building Engineering',lang),'Universidad de Sevilla')]
 thesis='<p class="thesis-record small">'+link('https://hdl.handle.net/10433/14568',t('Registro institucional de la tesis: Behavioral Economics: an experimental approach','Institutional thesis record: Behavioral Economics: an experimental approach',lang))+'</p>'
 timeline=lambda rows:'<ul class="timeline">'+''.join(f'<li><time>{y}</time><div><p><strong>{esc(title)}</strong></p><small>{esc(desc)}</small>{thesis if y=='2022' and title==edu[0][1] else ''}</div></li>' for y,title,desc in rows)+'</ul>'
 body=f'''<section class="page-heading"><div class="wrap profile-top"><div><h1>Antonio Alfonso</h1><p class="lead">{t('Economista experimental con un perfil que combina investigación, programación y comunicación de resultados.','Experimental economist combining research, programming and communication of results.',lang)}</p><p>{t('Busco un equipo de consultoría tecnológica o de datos donde diseñar experimentos y evaluar decisiones.','I’m looking to design experiments and evaluate decisions with a technology consulting or data team.',lang)}</p><div class="actions">{link('mailto:aalfonsoc@gmail.com',t('Contactar','Contact me',lang),'button')}<a class="button outline cv-link" href="{rel(c,'assets/cv-academico-antonio-alfonso.pdf')}" type="application/pdf" hreflang="es">{t('Ver CV académico (PDF)','View academic CV (PDF in Spanish)',lang)}</a></div><p class="small">Antonio Alfonso · Sevilla · aalfonsoc@gmail.com</p><p class="print-source">{t('Portfolio y evidencia','Portfolio and evidence',lang)}: <a href="{BASE+'/'+route(lang)}">{BASE+'/'+route(lang)}</a><br>{t('Perfil actualizado el ','Profile updated ',lang)+date_label(lang)}</p></div><figure class="profile-portrait"><img src="{rel(c,'assets/portrait-400.webp')}" srcset="{rel(c,'assets/portrait-400.webp')} 400w, {rel(c,'assets/portrait-800.webp')} 800w" sizes="(max-width:760px) 180px, 270px" alt="{t('Retrato de Antonio Alfonso','Portrait of Antonio Alfonso',lang)}" width="1254" height="1254" fetchpriority="high"><figcaption>{link(rel(c,route(lang,'privacy/'))+'#image-credits',t('Procedencia y edición del retrato','Portrait source and editing',lang))}</figcaption></figure></div></section><section class="section"><div class="wrap split"><div><h2>{t('Trayectoria','Experience',lang)}</h2>{timeline(jobs)}</div><div><h2>{t('Formación','Education',lang)}</h2>{timeline(edu)}</div></div></section><section class="section tint"><div class="wrap"><h2>{t('Cómo se traduce mi experiencia.','How my experience translates.',lang)}</h2><p>{link(rel(c,route(lang,'for-teams/')),t('Ver cómo puedo contribuir a un equipo de datos o consultoría','See how I can contribute to a data or consulting team',lang))}</p><div class="principles"><div><h3>{t('Diseño y análisis','Design and analysis',lang)}</h3><p>{t('Experimentos de laboratorio, online y de campo; medición del comportamiento; inferencia estadística y análisis de redes.','Laboratory, online and field experiments; behavioural measurement; statistical inference and network analysis.',lang)}</p><p>{t('En TeensLab, esta formación cuantitativa se aplica a un problema de medición: convertir elecciones experimentales y tareas cognitivas en medidas comparables de preferencias y habilidades entre adolescentes.','In TeensLab, this quantitative training addresses a measurement problem: turning experimental choices and cognitive tasks into comparable measures of teenagers’ preferences and abilities.',lang)} {link(rel(c,route(lang,'projects/teenslab/')),t('Ver el caso TeensLab','Explore the TeensLab case',lang))}</p></div><div><h3>{t('Implementación','Implementation',lang)}</h3><p>{t('Tres aplicaciones públicas permiten revisar las herramientas en su contexto de uso.','Three public applications show the tools in their context of use.',lang)}</p><ul class="profile-projects"><li>{link(rel(c,route(lang,'projects/sonar/')),'SONAR')} · {t('Experimentos:','Experiments:',lang)} React / FastAPI / Python</li><li>{link(rel(c,route(lang,'projects/rihm/')),'RIHM')} · {t('Publicación de resultados:','Publishing results:',lang)} Shiny / JavaScript</li><li>{link(rel(c,route(lang,'projects/pbis/')),'PBIS')} · {t('Prototipo de aula:','Classroom prototype:',lang)} HTML / JavaScript</li></ul></div><div><h3>{t('Comunicación y formación','Communication and training',lang)}</h3><p>{t('Docencia de grado y posgrado, formación en programación y análisis experimental, dirección de proyectos docentes y codirección doctoral.','Undergraduate and postgraduate teaching, programming and experimental-analysis training, teaching-project leadership and doctoral co-supervision.',lang)}</p></div></div></div></section><section class="section"><div class="wrap split"><div><h2>{t('Colaboración internacional','International collaboration',lang)}</h2><ul class="text-list"><li><strong>{t('Estancia de investigación','Research stay',lang)} · University of Minnesota Morris · 2022.</strong></li><li><strong>{t('Estancia de investigación','Research stay',lang)} · Ateneo de Manila University · 2024.</strong></li><li><strong>{t('Movilidad docente','Teaching mobility',lang)} · UCA, El Salvador · 2024.</strong> {t('Programa Erasmus.','Erasmus programme.',lang)}</li></ul></div><div><h2>{t('Reconocimiento y servicio','Recognition and service',lang)}</h2><ul class="text-list"><li>{t('Acreditación de ANECA al cuerpo de Profesores Titulares de Universidad, 25 de noviembre de 2026.','ANECA accreditation for the Spanish rank of Profesor Titular de Universidad, 25 November 2026.',lang)}</li><li>{t('Sexenio de investigación 2018–2023 reconocido por la Comisión Nacional Evaluadora de la Actividad Investigadora (CNEAI) y convalidado en la Universidad de Sevilla en 2026.','Research period 2018–2023 recognised by Spain’s National Commission for the Evaluation of Research Activity (CNEAI), validated by the University of Seville in 2026.',lang)}</li><li>{t('Revisor para Journal of Behavioral and Experimental Economics, Nature Human Behaviour y PLOS ONE.','Reviewer for Journal of Behavioral and Experimental Economics, Nature Human Behaviour and PLOS ONE.',lang)}</li><li>{t('Codirección de la tesis de Gladis Herminia Gonzales Aguilar, defendida en 2025 con cum laude.','Co-supervision of Gladis Herminia Gonzales Aguilar’s PhD, defended in 2025 with cum laude.',lang)}</li></ul></div></div></section>'''+contact(lang,c)
 shell(lang,'profile/',t('Antonio Alfonso | Perfil y CV académico · Universidad de Sevilla','Antonio Alfonso | Academic CV and profile · University of Seville',lang),t('Trayectoria, formación y capacidades de Antonio Alfonso. Profesor de la Universidad de Sevilla, economista experimental y desarrollador de herramientas de datos.','Experience, education and capabilities of Antonio Alfonso. University of Seville researcher, experimental economist and data-tool developer.',lang),body,'profile/')

def lab_values(lang):
 rows=[('lab-n','Observaciones por grupo','Observations per group'),('lab-delta','Diferencia observada (puntos)','Observed difference (points)'),('lab-sd','Desviación estándar (puntos)','Standard deviation (points)'),('lab-se','Error estándar aproximado (puntos)','Approximate standard error (points)'),('lab-lower','Límite inferior del 95% (puntos)','Lower 95% bound (points)'),('lab-upper','Límite superior del 95% (puntos)','Upper 95% bound (points)')]
 return '<details class="lab-values"><summary>'+t('Consultar los valores del ejemplo','View the example values',lang)+'</summary><table><caption>'+t('Supuestos sintéticos y resultados del mismo cálculo','Synthetic inputs and results from the same calculation',lang)+'</caption><thead><tr><th scope="col">'+t('Medida','Measure',lang)+'</th><th scope="col">'+t('Valor','Value',lang)+'</th></tr></thead>'+''.join('<tbody class="lab-'+key+'"><tr class="lab-group-heading"><th colspan="2" scope="rowgroup">'+t(es_label,en_label,lang)+'</th></tr>'+''.join('<tr><th scope="row">'+t(es,en,lang)+'</th><td id="'+id+'">—</td></tr>' for id,es,en in group)+'</tbody>' for key,es_label,en_label,group in [('inputs','Entradas','Inputs',rows[:3]),('calculated','Valores calculados','Calculated values',rows[3:])])+'</table></details>'

def lab_page(lang):
 c=route(lang,'lab/index.html')
 groups=[(t('Cuestionarios y documentación de competencias','Skills questionnaires and documentation',lang),[r for r in RESOURCES if 'mapeo' in r['title'].lower()]),(t('Instrucciones de juegos','Game instructions',lang),[r for r in RESOURCES if r['url'].rsplit('/',1)[-1] in {'5043','3759','2250'}]),(t('Materiales de docencia','Teaching materials',lang),[r for r in RESOURCES if r['url'].rsplit('/',1)[-1] in {'3760','3761'}])]
 resources=''.join('<details class="resource-group"><summary>'+label+f' ({len(items)})</summary><ul class="resource-list">'+''.join('<li>'+link(r['url'],r['title'])+(link(r['pdf'],t('Descargar PDF · Loyola','Download PDF · Loyola',lang)+((' · '+t('en inglés','in Spanish',lang)) if r.get('language') and r['language']!=lang else ''),'small') if r.get('pdf') else '')+'</li>' for r in items)+'</ul></details>' for label,items in groups)
 body=f'''<section class="page-heading"><div class="wrap"><h1>{t('Hacer visible la incertidumbre.','Make uncertainty visible.',lang)}</h1><p class="lead">{t('Imagina que dos grupos hacen el mismo examen. Uno ha practicado con una herramienta nueva y el otro con el método habitual. Si el primer grupo saca tres puntos más de media, ¿qué precisión tiene esa diferencia?','Two groups sit the same exam. One practised with a new tool and the other used the usual method. If the first group scores three points higher on average, how precise is that difference?',lang)}</p><nav class="subnav" aria-label="{t('Secciones del laboratorio','Lab sections',lang)}"><a href="#demo">{t('Demostración','Demonstration',lang)}</a><a href="#code">{t('Código abierto','Open code',lang)}</a><a href="#resources">{t('Materiales institucionales','Institutional materials',lang)}</a></nav></div></section><section class="section" id="demo"><div class="wrap"><p class="demo-note">{t('Ejemplo ilustrativo con valores sintéticos. No analiza datos reales ni calcula la potencia de un experimento.','Illustrative example with synthetic values. It does not analyse real data or calculate experimental power.',lang)}</p><p class="lab-start">{t('Sube de 200 a 800 estudiantes por grupo sin tocar los otros controles. El intervalo se estrecha a la mitad, aunque la diferencia entre las medias siga siendo la misma.','Increase the group size from 200 to 800 students. With the other settings unchanged, the interval becomes half as wide even though the difference in means stays the same.',lang)}</p><div class="lab" id="experiment-lab"><div><div class="control"><label for="sample">{t('Observaciones por grupo','Observations per group',lang)}: <output id="sample-value" for="sample">200</output></label><input id="sample" type="range" min="20" max="2000" step="20" value="200"></div><div class="control"><label for="effect">{t('Diferencia observada (puntos)','Observed difference (points)',lang)}: <output id="effect-value" for="effect">3</output></label><input id="effect" type="range" min="-15" max="15" step="0.5" value="3"></div><div class="control"><label for="noise">{t('Desviación estándar','Standard deviation',lang)}: <output id="noise-value" for="noise">15</output></label><input id="noise" type="range" min="5" max="40" step="1" value="15"><details class="control-help"><summary>{t('¿Qué es la desviación estándar?','What is standard deviation?',lang)}</summary><p>{t('Resume cuánto varían las observaciones dentro de cada grupo respecto a su media, en puntos. Una SD mayor representa más dispersión; aquí se supone igual en ambos grupos.','It summarises how much observations within each group vary around their mean, in points. A larger SD means more dispersion; this example assumes the same SD in both groups.',lang)}</p></details></div><button type="button" class="button outline" id="lab-reset" aria-describedby="lab-reset-values">{t('Restablecer ejemplo','Reset example',lang)}</button><p class="demo-note" id="lab-reset-values">{t('Vuelve a 200 observaciones por grupo, diferencia de 3 puntos y desviación estándar de 15 puntos.','Returns to 200 observations per group, a difference of 3 points and a standard deviation of 15 points.',lang)}</p><p class="demo-note">{t('Dos grupos independientes del mismo tamaño, igual desviación estándar y aproximación normal.','Two independent groups of equal size, equal standard deviations and a normal approximation.',lang)}</p></div><div><svg class="demo-chart" viewBox="0 0 500 230" role="img" aria-labelledby="chart-title"><title id="chart-title">{t('Estimación e intervalo aproximado','Estimate and approximate interval',lang)}</title><line x1="30" y1="150" x2="470" y2="150" stroke="#8b8776"/><line x1="250" y1="35" x2="250" y2="165" stroke="#777969" stroke-dasharray="5 5"/><text x="250" y="190" text-anchor="middle">0</text><text id="ci-negative" x="50" y="190" text-anchor="middle">−20</text><text id="ci-positive" x="450" y="190" text-anchor="middle">+20</text><line id="ci-line" x1="250" y1="110" x2="300" y2="110" stroke="#174c43" stroke-width="7" stroke-linecap="round"/><circle id="point" cx="275" cy="110" r="9" fill="#914527"/><text x="250" y="216" text-anchor="middle">{t('Diferencia entre grupos (puntos)','Between-group difference (points)',lang)}</text></svg><p class="demo-note chart-legend">{t('Punto: diferencia observada. Segmento: intervalo aproximado del 95%. La escala se adapta; cerca de cero se muestran más decimales.','Point: observed difference. Line: approximate 95% interval. The scale adapts; more decimal places are shown near zero.',lang)}</p><p class="demo-note" id="lab-scale-note"></p><div class="demo-results" role="status" aria-live="polite"><strong id="estimate">3</strong><span>{t('Intervalo aproximado del 95%','Approximate 95% interval',lang)}: <span id="interval"></span></span><p id="interpretation"></p></div>{lab_values(lang)}</div></div><noscript><p class="no-js">{t('Activa JavaScript para utilizar los controles. El material descargable sigue disponible debajo.','Enable JavaScript to use the controls. Downloadable materials remain available below.',lang)}</p></noscript><details class="lab-sample-help"><summary>{t('¿Por qué 800 observaciones reducen la incertidumbre?','Why do 800 observations reduce uncertainty?',lang)}</summary><p>{t('Si mantienes la desviación estándar, cuadruplicar n de 200 a 800 divide el error estándar entre dos: SE depende de 1/√n. La semiamplitud del intervalo también se reduce a la mitad; la diferencia observada no cambia.','With standard deviation fixed, quadrupling n from 200 to 800 halves the standard error: SE depends on 1/√n. The interval’s half-width also halves; the observed difference stays the same.',lang)}</p></details><details><summary>{t('Supuestos y cálculo','Assumptions and calculation',lang)}</summary><p>SE = √(2 × SD² / n). {t('IC ≈ Δ ± 1,96 × SE.','CI ≈ Δ ± 1.96 × SE.',lang)}</p><p>{t('El 95% describe la cobertura del procedimiento: al repetir el muestreo bajo estos supuestos, aproximadamente 95 de cada 100 intervalos contendrían la diferencia poblacional. No es una probabilidad asignada al parámetro dentro de este intervalo concreto.','The 95% describes the procedure’s coverage: under repeated sampling and these assumptions, about 95 in 100 intervals would contain the population difference. It is not a probability assigned to the parameter within this particular interval.',lang)}</p><p>{t('El ejemplo mantiene fija una diferencia observada y compara cómo cambia su intervalo al modificar n y SD. No genera muestras, no demuestra causalidad y no incorpora costes, sesgos de selección ni dependencias entre observaciones.','The example holds an observed difference fixed and compares how its interval changes with n and SD. It does not generate samples, establish causality or account for costs, selection bias or dependencies between observations.',lang)}</p></details></div></section><section class="section tint" id="code"><div class="wrap"><h2>{t('Aprender con código y materiales abiertos.','Learn with open code and materials.',lang)}</h2>{resource_cards(lang,c)}</div></section><section class="section" id="resources"><div class="wrap"><h2>{t('Materiales en el repositorio institucional.','Materials in the institutional repository.',lang)}</h2><p>{t('Tareas, cuestionarios e instrucciones con autoría y procedencia en las fichas de Loyola. Son recursos docentes o de investigación, no pruebas comerciales de selección.','Tasks, questionnaires and instructions with authorship and provenance in Loyola records. These are teaching or research resources, not commercial recruitment tests.',lang)}</p><p class="small muted">{t('Abre una colección para consultar las fichas y los PDF. Los títulos conservan el idioma del original.','Open a collection to browse records and PDFs. Titles retain their original language.',lang)}</p>{resources}</div></section>'''
 body = body.replace('</h1>', '</h1><p>'+button(c,lang,'lab/decisiones/',t('Jugar al reto de las siete decisiones','Play the seven decisions challenge',lang),'outline')+'</p>',1)
 shell(lang,'lab/',t('Laboratorio de Antonio Alfonso | Experimentos y recursos abiertos','Antonio Alfonso’s lab | Experiments and open resources',lang),t('Demostración interactiva de incertidumbre estadística, cuadernos Python y materiales institucionales abiertos de economía experimental.','Interactive statistical-uncertainty demonstration, Python notebooks and open institutional materials in experimental economics.',lang),body,'lab/')

def privacy(lang):
 body=f'''<section class="section"><div class="wrap privacy"><h1>{t('Privacidad y créditos.','Privacy and credits.',lang)}</h1><h2>{t('Una web sin seguimiento propio','No first-party tracking',lang)}</h2><p>{t('Esta web no incorpora analítica, cookies propias, formularios ni seguimiento publicitario. La búsqueda y la demostración se ejecutan en tu navegador. GitHub Pages recibe las solicitudes técnicas habituales de navegación.','This website has no analytics, first-party cookies, forms or advertising tracking. Search and the demonstration run in your browser. GitHub Pages receives normal technical navigation requests.',lang)}</p><p>{t('Los filtros de publicaciones y los parámetros sintéticos del laboratorio se conservan en la dirección de la página para reproducirlos al abrir o compartir ese enlace.','Publication filters and synthetic lab settings are kept in the page address so opening or sharing that link reproduces them.',lang)}</p><p>{t('El Lab de decisiones guarda tus elecciones y los resultados simulados en esta pestaña durante la sesión, si tu navegador lo permite. No se envían al servidor ni se incluyen en el enlace.','If your browser allows it, the decision lab saves your choices and simulated outcomes in this tab for the session. They are never sent to the server or included in the link.',lang)}</p><h2>{t('Código en Docencia','Teaching code',lang)}</h2><p>{t('Al pulsar «Ejecutar», el navegador descarga WebR y sus paquetes desde r-wasm.org o Pyodide y sus paquetes desde jsDelivr. Estos servicios reciben las solicitudes de descarga. El editor ejecuta el código en tu dispositivo y no lo sube a un servidor. Usa solo código de confianza y evita incluir información privada.','When you select “Run”, the browser downloads WebR and its packages from r-wasm.org or Pyodide and its packages from jsDelivr. These services receive the download requests. The editor runs code on your device and does not upload it to a server. Only run code you trust and avoid entering private information.',lang)}</p><h2>{t('Enlaces y contacto','Links and contact',lang)}</h2><p>{t('Los artículos, repositorios y demostraciones externas tienen sus propias condiciones. El enlace de correo abre tu aplicación de email. No se envía ningún mensaje automáticamente.','External articles, repositories and demonstrations have their own terms. The email link opens your email application. No message is sent automatically.',lang)}</p><h2 id="image-credits">{t('Contenido e imágenes','Content and images',lang)}</h2><p>{t('Los resultados científicos pertenecen a sus equipos de autoría y se enlazan a sus fuentes. Las miniaturas son ilustraciones temáticas generadas con IA para este portfolio. El retrato parte de una fotografía facilitada por Antonio Alfonso y se ha retocado con IA para ajustar el fondo, la iluminación y la expresión.','Scientific findings belong to their author teams and are linked to their sources. The thumbnails are thematic illustrations generated with AI for this portfolio. The portrait is based on a photograph supplied by Antonio Alfonso, retouched with AI to adjust the background, lighting and expression.',lang)}</p><p>{t('Las animaciones de portada ilustran temas de investigación. Las redes son simulaciones gráficas.','The homepage animations illustrate research themes. The networks are graphical simulations.',lang)}</p><p>{t('Contacto','Contact',lang)}: {link('mailto:aalfonsoc@gmail.com','aalfonsoc@gmail.com')}</p></div></section>'''
 shell(lang,'privacy/',t('Privacidad y créditos | Antonio Alfonso','Privacy and credits | Antonio Alfonso',lang),t('Información sobre privacidad, fuentes y créditos de la web profesional de Antonio Alfonso.','Privacy, sources and credits for Antonio Alfonso’s professional website.',lang),body,navkey='privacy/')

def legacy_redirects():
 # Pages has no configurable server redirects. An immediate refresh also works without JS.
 for old,target in LEGACY_ROUTES.items():
  current=old+'index.html'
  dest=esc(rel(current,target),quote=True)
  lang='en' if target=='en/' else 'es'
  label=t('Publicaciones y datos','English homepage',lang)
  html=f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{label} · Antonio Alfonso</title>
<link rel="canonical" href="{esc(BASE+'/'+target,quote=True)}">
<meta http-equiv="refresh" content="0;url={dest}">
</head><body><main><h1><a href="{dest}">{label}</a></h1></main></body></html>"""
  (OUT/old).mkdir(parents=True,exist_ok=True)
  (OUT/current).write_text(html,encoding='utf8',newline='\n')

def render(output, content, site_url):
 global OUT,BASE,DATE,PROFILE_MODIFIED,DATASETS,PUBS,PROJECTS,SOFTWARE,WORKING,RESOURCES,PUB_BY_ID,PROJECT_BY_ID,HOME_RESEARCH,HOME_PROJECTS,pages
 DATASETS={d['url']:d for d in content['datasets']}
 PROFILE_MODIFIED=content['site'].get('profile_modified')
 OUT=output; BASE=site_url; DATE=content['site']['updated']
 PUBS=content['publications']; PROJECTS=content['projects']; SOFTWARE=content['software']
 WORKING=content['working-papers']; RESOURCES=content['resources']
 PUB_BY_ID={p['id']:p for p in PUBS}; PROJECT_BY_ID={p['id']:p for p in PROJECTS}
 HOME_RESEARCH=content['site']['home_publications']; HOME_PROJECTS=content['site']['home_projects']; pages=[]
 copy_assets(ROOT,OUT)
 legacy_redirects()
 for lang in ['es','en']:
  home(lang);projects_page(lang);publication_page(lang);profile(lang);lab_page(lang);privacy(lang);teams_page(lang)
  shell(lang, 'lab/decisiones/', t('Lab de decisiones | Economía del comportamiento · Antonio Alfonso','Decision lab | Behavioural economics · Antonio Alfonso',lang),
        t('Siete retos de economía del comportamiento para dibujar tu perfil de decisiones.','Seven behavioural economics challenges that build your decision profile.',lang),
        challenge(lang), navkey='lab/decisiones/')
  for project in PROJECTS:case_page(project,lang)
  teaching_pages(lang)
  for subject in ('r', 'python'):
   key=subject+'/'
   current=route(lang,key+'index.html')
   title,description,body=lesson(lang,subject,lambda target: rel(current,route(lang,target)),PUB_BY_ID)
   shell(lang,key,title+' | Antonio Alfonso',description,body+contact(lang,current),navkey='r/')

 (OUT/'downloads').mkdir(exist_ok=True)
 entries=bibliography_entries(PUBS)
 bib='\n\n'.join(entries)
 (OUT/'downloads'/'publications.bib').write_text(bib,encoding='utf8',newline='\n')
 for p,entry in zip(PUBS,entries):(OUT/'downloads'/(p['id']+'.bib')).write_text(entry+'\n',encoding='utf8',newline='\n')
 def sitemap_entry(url):
  key=url[len(BASE)+1:];key=key[3:] if key.startswith('en/') else key
  alternates=''.join('<xhtml:link rel="alternate" hreflang="'+lang+'" href="'+esc(BASE+'/'+route(lang,key),quote=True)+'"/>' for lang in ['es','en'])
  return '<url><loc>'+esc(url)+'</loc><lastmod>'+DATE+'</lastmod>'+alternates+'</url>'
 (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(sitemap_entry(url) for url in pages)+'</urlset>',encoding='utf8',newline='\n')
 (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n',encoding='utf8',newline='\n')
 (OUT/'.nojekyll').touch()
 (OUT/'404.html').write_text(f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página no encontrada | Antonio Alfonso</title><meta name="robots" content="noindex"><link rel="stylesheet" href="{BASE}/assets/style.css"><link rel="icon" href="{BASE}/assets/favicon.svg" type="image/svg+xml"></head><body><main id="main" class="not-found wrap"><a class="brand" href="{BASE}/"><img src="{BASE}/assets/antonio-alfonso.svg" width="220" height="41" alt="Antonio Alfonso"></a><p class="status-label">404</p><h1>Esta página no está aquí.</h1><p>El enlace puede haber cambiado. Puedes buscar el trabajo desde estas secciones.</p><div class="actions"><a class="button" href="{BASE}/">Inicio</a><a class="button outline" href="{BASE}/projects/">Proyectos</a><a class="button outline" href="{BASE}/publications/#pub-search">Buscar un artículo</a></div><p lang="en">Page not found. <a href="{BASE}/en/">Explore the portfolio in English</a>.</p></main></body></html>''',encoding='utf8',newline='\n')


def main():
 started=time.perf_counter()
 try:
  content=load_content(ROOT)
  site_url=validate_site_url(os.environ.get('SITE_URL',DEFAULT_SITE_URL))
  revision=current_revision(ROOT)
  # The temporary tree is created beneath this known repository and never replaces inputs.
  with tempfile.TemporaryDirectory(prefix='.portfolio-build-',dir=ROOT) as temporary:
   candidate=Path(temporary)/'site';candidate.mkdir()
   try:
    render(candidate,content,site_url)
   except ReleaseError:
    raise
   except Exception as error:
    raise ReleaseError('RENDER_FAILED: candidate rendering failed; previous output preserved ('+type(error).__name__+')') from None
   env=os.environ.copy();env['PORTFOLIO_OUTPUT_DIR']=str(candidate);env['SITE_URL']=site_url
   result=subprocess.run([sys.executable,str(ROOT/'tests/check_static.py')],cwd=ROOT,env=env,capture_output=True,text=True)
   if result.returncode:
    raise ReleaseError('STATIC_CHECK_FAILED: candidate did not pass the internal link and content checks')
   release=create_manifest(candidate,content,site_url,revision)
   promote(ROOT,candidate)
  print('BUILD_VALID:',len(pages),'bilingual pages;',release['content_digest'],'; seconds',round(time.perf_counter()-started,3))
  return 0
 except (ContentError,ReleaseError) as error:
  print(str(error),file=sys.stderr);return 1
 except (OSError,ValueError,KeyError,TypeError):
  print('BUILD_FAILED: rendering or filesystem operation failed; candidate was not confirmed',file=sys.stderr);return 1

if __name__=='__main__':
 raise SystemExit(main())
