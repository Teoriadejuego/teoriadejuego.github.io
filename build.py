from pathlib import Path
from string import Template
from html import escape as esc
import json, os, sys, tempfile, time, subprocess
from datetime import date, datetime, timezone
from email.utils import format_datetime
from urllib.parse import quote
from tools.decision_lab import challenge
from tools.lessons import lesson
from tools.exercises import exercises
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

CONTACT_EMAIL='aalfonsoc@gmail.com'
LINKEDIN='https://www.linkedin.com/in/aalfonsoc/'
PORTFOLIO=json.loads((ROOT/'data/portfolio.json').read_text(encoding='utf8'))
LABELS=json.loads((ROOT/'data/labels.json').read_text(encoding='utf8'))
VIEWS={p.stem:Template(p.read_text(encoding='utf8')) for p in (ROOT/'data/templates').glob('*.html')}

def word(key,lang):
 return LABELS[key][lang]

def view(template_name,**fields):
 return VIEWS[template_name].substitute(fields)

AUDIENCES=json.loads((ROOT/'data/audiences.json').read_text(encoding='utf8'))
LANDINGS={'servicios/':'services','estudiantes/':'students','colaborar/':'collaborate'}

def message(lang,key):
 return esc(AUDIENCES[key][lang])

def intent(name,lang):
 return [item[lang] for item in AUDIENCES[name]]

def mailto(subject):
 return 'mailto:'+CONTACT_EMAIL+'?subject='+quote(subject,safe='')

def services_pdf(current, lang):
 return link(rel(current, 'assets/servicios-'+lang+'.pdf'),message(lang,'factsheet'),'sheet-pdf')

def academic(current,lang):
 return link(rel(current,'assets/cv-academico-antonio-alfonso.pdf'),message(lang,'research_cv'),'text-action')

def copy_for(key,lang):return esc(PORTFOLIO[key][lang])
def cv(current,lang):
 href=rel(current,'assets/cv-antonio-alfonso-'+lang+'.pdf')
 return f'<a class="button professional" href="{href}" type="application/pdf" hreflang="{lang}" download>{copy_for("cv",lang)} <small>PDF</small></a>'

def page_date(key):
 value=PORTFOLIO['last_modified'].get(key,DATE)
 return date.fromisoformat(value).isoformat()

def date_label(lang,key=''):
 value=date.fromisoformat(page_date(key))
 months_es=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
 months_en=['January','February','March','April','May','June','July','August','September','October','November','December']
 return f'{value.day} {months_en[value.month-1]} {value.year}' if lang=='en' else f'{value.day} de {months_es[value.month-1]} de {value.year}'

def t(es,en,lang):return en if lang=='en' else es
def loc(v,lang):return v[lang] if isinstance(v,dict) else v
def route(lang,key=''):
 if lang=='en':
  for source,target in LANDINGS.items():
   if key.startswith(source):
    key=target+'/'+key[len(source):]
    break
 if lang=='en' and key.startswith('lab/decisiones/'):key=key.replace('lab/decisiones/','lab/decisions/',1)
 return ('en/' if lang=='en' else '')+key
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
 social_key=route(lang,key).removeprefix('en/').rstrip('/').replace('/','-')
 social='social-'+lang+('-'+social_key if social_key else '')+'.jpg'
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
 if 'id="contact"' not in body:body+=contact(lang,current)
 nav_items=[('publications/',word('shell_research',lang))]
 nav_items.extend((slug,intent(name,lang)[0]) for slug,name in LANDINGS.items())
 nav_items.extend([('profile/',word('shell_profile',lang)),('#contact',word('shell_contact',lang))])
 nav=''.join(f'<a href="{k if k.startswith("#") else rel(current,route(lang,k))}"'+(' aria-current="page"' if k==navkey else '')+f'>{v}</a>' for k,v in nav_items)

 person={'@type':'Person','@id':BASE+'/#antonio-alfonso','name':'Antonio Alfonso','alternateName':['Antonio Alfonso Costillo','Antonio Alfonso-Costillo','A. Alfonso'],'url':BASE+'/','image':BASE+'/assets/portrait.webp','jobTitle':word('shell_assistant_professor_and_researcher',lang),'worksFor':{'@type':'Organization','name':'Universidad de Sevilla'},'sameAs':[LINKEDIN,*RESEARCH_PROFILES.values(),'https://loyolabehlab.org/members/antonio-alfonso/','https://github.com/Teoriadejuego'],'knowsAbout':['Experimental economics','Data science','Experiment design','Network analysis','Data visualization']}
 person.update(alumniOf=[{'@type':'CollegeOrUniversity','name':school} for school in ('Universidad Pablo de Olavide','Universidad de Alicante','Universidad de Sevilla')],knowsLanguage=['es','en'],hasCredential=[{'@type':'EducationalOccupationalCredential','name':name} for name in ('Doctor en Administración y Dirección de Empresas (2022)','Acreditación ANECA a Profesor Titular de Universidad (2026)')])
 schema={'@context':'https://schema.org','@type':'ProfilePage' if key in ['', 'profile/'] else 'WebPage','url':canon,'name':title,'inLanguage':lang,'dateModified':page_date(key),'mainEntity':person if key in ['', 'profile/'] else {'@id':BASE+'/#antonio-alfonso'}}
 if schema['@type']=='ProfilePage':
  if PROFILE_MODIFIED:schema['dateModified']=PROFILE_MODIFIED
  else:schema.pop('dateModified')
 else:
  schema.pop('mainEntity',None);schema['about']={'@type':'Person','@id':BASE+'/#antonio-alfonso','name':'Antonio Alfonso'}
 if key=='publications/':
  schema['@type']='CollectionPage';schema['mainEntity']={'@type':'ItemList','name':word('shell_published_papers',lang),'numberOfItems':len(PUBS),'itemListElement':[{'@type':'ListItem','position':i+1,'item':{'@id':'https://doi.org/'+p['doi']}} for i,p in enumerate(PUBS)]}
 site_id=BASE+'/#website'
 schema['isPartOf']={'@id':site_id}
 schemas=[schema]+(extra_schema or [])
 if key=='':
  schemas.append({'@context':'https://schema.org','@type':'WebSite','@id':site_id,
                  'name':'Antonio Alfonso','url':BASE+'/','inLanguage':['es','en'],
                  'author':{'@id':person['@id']}})
 html=view('shell',
  lang=lang,
  url_route=rel(current, route(lang, 'feed.xml')),
  title=esc(title),
  description=esc(description, quote=True),
  canon=canon,
  base=BASE + '/' + route('es', key),
  base_2=BASE + '/' + route('en', key),
  base_3=BASE + '/' + route('es', key),
  title_2=esc(title, quote=True),
  headline=copy_for('headline', lang) if not key else esc(title.split('|')[0].strip() + ' · ' + description, quote=True),
  canon_2=canon,
  base_4=BASE,
  social=social,
  title_3=esc(title, quote=True),
  en_gb='en_GB' if lang == 'en' else 'es_ES',
  favicon_svg=asset('favicon.svg'),
  dm_sans_woff2=asset('dm-sans.woff2'),
  instrument_serif_woff2=asset('instrument-serif.woff2'),
  style_css=asset('style.css'),
  lab_assets=lab_assets,
  app_js=asset('app.js'),
  join=''.join(('<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False).replace('</', '<\\/') + '</script>' for s in schemas)),
  skip_to_content=word('shell_skip_to_content', lang),
  url_route_2=rel(current, route(lang, '')),
  antonio_alfonso_svg=asset('antonio-alfonso.svg'),
  menu=word('shell_menu', lang),
  main_navigation=word('shell_main_navigation', lang),
  nav=nav,
  leer_esta_p_gina_en_espa=word('shell_leer_esta_p_gina_en_espa', lang),
  es='es' if lang == 'en' else 'en',
  es_2='es' if lang == 'en' else 'en',
  url_counterpart=rel(current, counterpart),
  espa_ol='Español' if lang == 'en' else 'English',
  body=body,
  favicon_svg_2=asset('favicon.svg'),
  date_value=DATE[:4],
  seville_updated=word('shell_seville_updated', lang) + date_label(lang, key),
  link_linkedin=link(LINKEDIN, 'LinkedIn'),
  projects=link(rel(current,route(lang,'projects/')),word('shell_projects',lang)),
  teaching=link(rel(current,route(lang,'teaching/')),word('shell_teaching',lang)),
  link_shell_accessibility=link(rel(current, route(lang, 'accessibility/')), word('shell_accessibility', lang)),
  link_rss=link(rel(current, route(lang, 'feed.xml')), 'RSS'),
  link_github=link('https://github.com/Teoriadejuego', 'GitHub'),
  link_orcid=link('https://orcid.org/0000-0002-5396-3711', 'ORCID'),
  link_google_scholar=link('https://scholar.google.com/citations?user=tplq8tMAAAAJ', 'Google Scholar'),
  link_shell_experimentation_lab=link(rel(current, route(lang, 'lab/')), word('shell_experimentation_lab', lang)),
  link_shell_privacy_and_credits=link(rel(current, route(lang, 'privacy/')), word('shell_privacy_and_credits', lang)))
 path=OUT/current;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(html,encoding='utf8',newline='\n');pages.append(canon)

def contact(lang,current):
 paths=[intent(key,lang) for key in LANDINGS.values()]
 return view('contact',email=CONTACT_EMAIL,
  bio_contact=' bio-contact' if current==route(lang,'profile/index.html') else '',
  title=message(lang,'mail_title'),
  requests=''.join(link(mailto(row[4]),row[3]) for row in paths),
  mail=mailto(word('profile_get_in_touch',lang)),
  copy_email=word('contact_copy_email',lang),
  city=message(lang,'location'),
  network=link(LINKEDIN,'LinkedIn'))

# Editorial motifs recur across the index, the case and its associated research.
MOTIFS = {
 'sonar': 'sonar', 'rihm': 'rihm', 'arco': 'arco', 'pbis': 'pbis', 'networks': 'networks',
 'cooperation': 'cooperation', 'collective-action': 'cooperation', 'private-solutions': 'cooperation',
 'teenslab': 'teenslab', 'delay': 'delay', 'voting': 'voting',
 'airplanes': 'airplanes', 'climate': 'climate',
 'triadic': 'networks',
 'kiki-bouba': 'kiki-bouba', 'open-data': 'open-data', 'antes-de-contar': 'antes-de-contar', 'honesty': 'honesty', 'volunteering': 'volunteering', 'baking': 'baking', 'generosity': 'generosity', 'teen-experiments': 'teen-experiments',
}

def thumbnail(current, item_id, *, loading='lazy'):
 motif = MOTIFS.get(item_id)
 if not motif:
  return ''
 src = rel(current, f'assets/thumb-{motif}.webp')
 return f'<img class="editorial-thumb" src="{src}" width="224" height="224" alt="" loading="{loading}" decoding="async">'

def case_label(slug,lang):
 info=PORTFOLIO['cases'][slug]
 return ' · '.join([info['type'][lang],info['status'][lang],str(info['year'])])

def work_card(p,lang,current):
 # Keep the main project link separate from the source article.
 paper=next((x for x in PUBS if x['doi']==p.get('doi')),None)
 source=link(rel(current,route(lang,'publications/'))+'#'+paper['id'],word('work_card_article_and_data',lang),'source-study') if paper else ''
 title=loc(p['title'],lang)
 status=case_label(p['id'],lang)
 action={
  'sonar':('Probar la tirada','Try a roll'),
  'pbis':('Comparar aulas','Compare classes'),
  'rihm':('Comparar repartos','Compare splits'),
  'networks':('Explorar la red','Explore the network'),
  'collective-action':('Elegir una solución','Choose a solution'),
  'teenslab':('Examinar la muestra','Explore the sample')
 }.get(p['id'],('Probar el ejemplo','Try the example'))
 return view('work_card',
  p_kind=p['kind'],
  p_id=p['id'],
  thumbnail=thumbnail(current, p['id'], loading='eager'),
  status=esc(status),
  link_title=link(rel(current, route(lang, 'projects/' + p['id'] + '/')), title),
  p_summary=esc(loc(p['summary'], lang)),
  t=t(*action, lang),
  source=source)

def resource_cards(lang,current):
 # The simulator must stay network-silent when its controls scroll into view.
 loading='eager' if current.endswith('lab/index.html') else 'lazy'
 cards=[]
 for item in SOFTWARE:
  slug=RESOURCE_SLUGS[item['repo']]
  name=loc(item['title'],lang)
  motif='airplanes' if slug=='aero-risk' else slug
  cards.append(view('resource_cards',
  thumbnail=thumbnail(current, motif, loading=loading),
  case_label=esc(case_label(slug, lang)),
  link_name=link(rel(current, route(lang, 'projects/' + slug + '/')), name),
  item_description=esc(loc(item['description'], lang)),
  t=t(*{'aero-risk': ('Lanzar el avión', 'Launch the plane'), 'antes-de-contar': ('Resolver el escape room', 'Solve the escape room'), 'kiki-bouba': ('Emparejar formas y sonidos', 'Match shapes and sounds'), 'open-data': ('Ordenar el flujo de datos', 'Organise the data pipeline')}[slug], lang)))
 return '<div class="software-list resource-entries">'+''.join(cards)+'</div>'

def home_film(current,lang,scene,label):
 still=rel(current,'assets/'+scene+'.webp')
 action=word('home_film_play_animation',lang)
 return view('home_film',
  scene=scene,
  label=esc(label),
  still=still,
  replace=still.replace('.webp', '-400.avif'),
  replace_2=still.replace('.webp', '.avif'),
  label_2=esc(AUDIENCES['stills'][scene][lang]),
  still_2=still,
  replace_3=still.replace('.webp', '-400.webp'),
  still_3=still,
  action=action,
  label_3=esc(label))

def dataset_link(paper,lang):
 data=paper.get('dataset')
 if not data:return ''
 label=word('dataset_link_data',lang)
 source=esc(data['source'])
 description=esc(f"{label} · {data['source']} · {paper['title']}")
 return f'<a class="dataset-link" href="{esc(data["url"])}" aria-label="{description}" title="{source}">{label}<span> · {source}</span></a>'

def featured_paper(p,lang,current):
 titles={
  'private-solutions':word('featured_paper_cooperation_across_34_countries',lang),
  'teenslab':word('featured_paper_how_teenagers_make_decisions',lang),
  'triadic':word('featured_paper_the_influence_of_a_mutual_friend',lang),
  'honesty':word('featured_paper_measuring_honesty_with_a_die',lang),
 }
 summaries={i:item[lang] for i,item in PORTFOLIO['research'].items()}
 key=p['id']
 title=titles.get(key,p['title'])
 venue='PNAS' if p['journal']=='Proceedings of the National Academy of Sciences' else p['journal']
 url=rel(current,route(lang,'publications/'))+'#'+key
 media=home_film(current,lang,key,title) if key in titles else thumbnail(current,key)
 return f'''<article class="featured-paper">{media}<div class="journal"><span>{esc(venue)} · {p['year']}</span>{dataset_link(p,lang)}</div><p class="method">{esc(AUDIENCES["methods"][key][lang])}</p><h3>{link(url,title)}</h3><p>{esc(summaries.get(key,p['summary'][lang]))}</p></article>'''

def compact_project(p,lang,current):
 key=p['id']
 title=loc(p['title'],lang)
 media=home_film(current,lang,key,title) if key in ('pbis','rihm') else thumbnail(current,key)
 summary={
  'pbis':word('compact_project_explore_classroom_relationships_with_simulated_data',lang),
  'rihm':word('compact_project_compare_a_class_s_allocation_decisions',lang),
 }.get(key,loc(p['summary'],lang))
 url=rel(current,route(lang,'projects/'+key+'/'))
 return f'''<article class="compact-project">{media}<div><p class="meta">{esc(case_label(key,lang))}</p><h3>{link(url,title)}</h3><p>{esc(summary)}</p></div></article>'''

def home(lang):
 c=route(lang,'index.html')
 research=''.join(featured_paper(PUB_BY_ID[key],lang,c) for key in HOME_RESEARCH)
 projects=''.join(compact_project(PROJECT_BY_ID[key],lang,c) for key in HOME_PROJECTS)
 methods=''.join(f'<div><h3>{link(rel(c,route(lang,"projects/"+slug+"/")),label[lang])}</h3><p>{esc(summary[lang])}</p></div>' for slug,label,summary in PORTFOLIO['tracks'])
 topics=[('networks' ,word('home_network_analysis',lang)),('collective-action',word('home_cooperation',lang)),('teenslab',word('home_preferences',lang))]
 captions=''.join(f'<a href="{rel(c,route(lang,"projects/"+slug+"/"))}"'+(' hidden' if index else '')+f'>{caption}</a>' for index,(slug,caption) in enumerate(topics))
 body=Template((ROOT/'data/opening.html').read_text(encoding='utf8')).substitute(
   profile=rel(c, route(lang, 'profile/')),
   avatar=rel(c, 'assets/portrait-132.webp'),
   role=word('home_experimental_economist_phd',lang),
   university=word('home_university_of_seville',lang),
   headline=copy_for('headline', lang),
   intro=copy_for('intro', lang),
   paths=''.join(link(rel(c,route(lang,key)),intent(name,lang)[0],'button'+(' outline' if i else '')) for i,(key,name) in enumerate(LANDINGS.items())),
   academic=academic(c,lang),
   factsheet=services_pdf(c,lang),
   still=rel(c, 'assets/atlas.webp'),
   alternative=word('home_illustrative_network_of_connected_decisions',lang),
   fallback=rel(c, 'assets/atlas.webp'),
   small=rel(c, 'assets/atlas-400.webp'),
   large=rel(c, 'assets/atlas.webp'),
   avif_small=rel(c,'assets/atlas-400.avif'),
   avif_large=rel(c,'assets/atlas.avif'),
   pause=word('home_pause_animation',lang),
   topics=captions,
   previous=word('home_previous_topic',lang),
   next=word('home_next_topic',lang))
 body+=view('home',
  applied_projects=word('home_applied_projects', lang),
  link_home_all_projects=link(rel(c, route(lang, 'projects/')), word('home_all_projects', lang), 'text-action'),
  methods=methods,
  projects=projects,
  published_research=word('home_published_research', lang),
  link_home_publications_and_data=link(rel(c, route(lang, 'publications/')), word('home_publications_and_data', lang), 'text-action'),
  pubs=len(PUBS),
  papers_two_in_pnas_research_across=word('home_papers_two_in_pnas_research_across', lang),
  research=research,
  logos=message(lang,'project_with')+' · '+' · '.join(link(rel(c,route(lang,target))+anchor,label) for label,target,anchor in [
    ('Fundación Cotec','projects/gala/',''),('FIUS','projects/sonar/',''),('AEI','projects/pbis/',''),
    (t('Ministerio de Ciencia','Spanish Ministry of Science',lang),'projects/','#dent')]),
  how_do_you_decide=word('home_how_do_you_decide', lang),
  launch_a_paper_plane_negotiate_a=word('home_launch_a_paper_plane_negotiate_a', lang),
  button=button(c, lang, 'lab/decisiones/', word('home_play_in_the_lab', lang)),
  url_assets_atlas_js=rel(c, 'assets/atlas.js'))+contact(lang,c)
 shell(lang,'',word('home_antonio_alfonso_data_science_and_experimental',lang),word('home_antonio_alfonso_experimental_economist_at_the',lang),body)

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
 return (view('dataset_details',
  dataset_details=word('dataset_details_dataset_details', lang),
  record_name=esc(record['name']),
  record_description=esc(loc(record['description'], lang)),
  data_creators=word('dataset_details_data_creators', lang),
  join=esc('; '.join(record['creators'])),
  label=label,
  record_doi=esc(record['doi'])))

def paper_details(paper, lang, doi_url=None):
 keywords = ' · '.join(esc(word) for word in paper['keywords'][lang])
 repository = paper['repository']
 links = [link(doi_url, 'DOI')] if doi_url else []
 # SSRN landing pages and their DOIs point to the same manuscript.
 if not (doi_url and doi_url.startswith('https://doi.org/10.2139/ssrn.')):
  label=loc(repository['label'],lang)
  short_label=label.split(' · ')[0]
  if short_label in ('Documento de trabajo','Working paper'):short_label=word('paper_details_preprint',lang)
  links.append(f'<a href="{esc(repository["url"])}" title="{esc(label)}">{esc(short_label)}</a>')
 links.append(dataset_link(paper,lang))
 return (f'<p class="paper-keywords">{keywords}</p>'
         f'<div class="pub-links">{"".join(links)}</div>'+dataset_details(paper,lang))

def research_notes(lang):
 return ''.join(f"""<article id="{entry['id']}"><time datetime="{entry['date']}">{entry['date']}</time><h3>{esc(entry['title'][lang])}</h3><p>{esc(entry['text'][lang])}</p>{link('#'+entry['paper'],word('research_notes_read_the_study',lang))}</article>""" for entry in PORTFOLIO['notes'])

def publication_page(lang):
 c=route(lang,'publications/index.html');entries=[];schemas=[]
 opts=[('experiments',word('publication_page_experiments',lang)),('networks',word('publication_page_networks',lang)),('data',word('publication_page_with_open_data',lang)),('behavior',word('publication_page_behaviour',lang))]
 topic_words={'experiments':'Experimentos Experiments','networks':'Redes Networks','data':'Datos abiertos Open data','behavior':'Comportamiento Behaviour Behavior'}
 years=sorted({p['year'] for p in PUBS},reverse=True)
 for p in PUBS:
  authors=p['authors'];short='; '.join(authors if len(authors)<10 else authors[:6])+(' et al.' if len(authors)>=10 else '')
  authorhtml=esc(short)
  for name in ['Antonio Alfonso-Costillo','Antonio Alfonso Costillo','Antonio Alfonso','A. Alfonso']:
   if name in short:authorhtml=authorhtml.replace(esc(name),'<strong>'+esc(name)+'</strong>',1);break
  venue=p["journal"]+(f" · {p['volume']}" if p['volume'] else '')+(f"({p['issue']})" if p['issue'] else '')+(f", {p['pages']}" if p['pages'] else '')
  fullauthors=('<details class="author-details"><summary>'+word('publication_page_view_all_authors',lang)+f' ({len(authors)})</summary><ol class="authors-list">'+''.join('<li>'+esc(a)+'</li>' for a in authors)+'</ol></details>') if len(authors)>=10 else ''
  position=next((i for i,a in enumerate(authors,1) if a in ['Antonio Alfonso-Costillo','Antonio Alfonso Costillo','Antonio Alfonso','A. Alfonso']),None)
  if len(authors)>=10 and position and position>6:authorhtml+=' <span class="author-position">'+t(f'Antonio Alfonso: autor {position} de {len(authors)}.',f'Antonio Alfonso: author {position} of {len(authors)}.',lang)+'</span>'
  doi_url='https://doi.org/'+p['doi']
  access=p.get('open_access')
  searchable=' '.join([p['title'],p['journal'],str(p['year']),p['doi'],' '.join(authors),loc(p['summary'],lang),*p['keywords'][lang],topic_words[p['topic']]])
  dataset=p.get('dataset')
  searchable+=' '+loc(p['repository']['label'],lang).split(' · ')[-1]
  if dataset:
   searchable+=' '+topic_words['data']+' '+dataset['source']+' '+dataset['url']
  citation=f"{', '.join(authors)} ({p['year']}). {p['title']}. {venue}. {doi_url}"
  note=p['summary'][lang]
  if p['id']=='voting':note+=word('publication_page_published_online_in_2025_and_in',lang)
  entries.append(view('article',
  data_open=' data-open' if dataset else '',
  p_id=p['id'],
  searchable=esc(searchable, quote=True),
  p_topic=p['topic'],
  p_year=p['year'],
  p_year_2=p['year'],
  thumbnail=thumbnail(c, p['id'], loading='eager'),
  p_title=esc(p['title']),
  venue=esc(venue),
  authorhtml=authorhtml,
  fullauthors=fullauthors,
  note=esc(note),
  credit=('<details class="credit"><summary>'+message(lang,'credit')+'</summary><p>'+esc(AUDIENCES['credits'][p['id']][lang])+'</p></details>') if p['id'] in AUDIENCES['credits'] else '',
  paper_details=paper_details(p, lang, doi_url),
  publication_page_reference=word('publication_page_reference', lang),
  citation=esc(citation),
  publication_page_copy_reference=word('publication_page_copy_reference', lang)))
  schemas.append({'@context':'https://schema.org','@type':'ScholarlyArticle','@id':'https://doi.org/'+p['doi'],'name':p['title'],'datePublished':str(p['year']),'keywords':p['keywords'][lang],'description':loc(p['summary'],lang),'identifier':{'@type':'PropertyValue','propertyID':'DOI','value':p['doi']},'url':'https://doi.org/'+p['doi'],'author':[dict({'@type':'Person','name':a,'givenName':parts['given'],'familyName':parts['family']},**({'@id':BASE+'/#antonio-alfonso'} if a in ['Antonio Alfonso','Antonio Alfonso-Costillo','A. Alfonso'] else {})) for a,parts in zip(authors,p['author_parts'])],'isPartOf':{'@type':'Periodical','name':p['journal']}})
  if dataset:
   # Reference the shared record by URL. A project link alone does not establish a Dataset.
   schemas[-1]['isBasedOn']={'@id':dataset['url'],'url':dataset['url']}
  if access and access['kind']=='published':
   schemas[-1]['encoding']={'@type':'MediaObject','contentUrl':access['url'],'name':p['title'],'isAccessibleForFree':True}
 # A deposit may underpin several papers. Describe it just once per language.
 linked={p['dataset']['url'] for p in PUBS+WORKING if p.get('dataset')}
 schemas.extend(dataset_schema(record,lang) for url,record in DATASETS.items() if url in linked)
 working=''.join(view('working_paper',
  w_status=esc(loc(w['status'], lang)),
  w_year=w['year'],
  w_title=esc(w['title']),
  w_authors=esc(w['authors']),
  paper_details=paper_details(w, lang, w['url'] if w['url'].startswith('https://doi.org/') else None),
  value='' if w.get('dataset') else '<p class="small">' + word('publication_page_no_verified_data_deposit_for_this', lang) + '</p>') for w in WORKING)
 profile_links=''.join(link(url,label) for label,url in RESEARCH_PROFILES.items())
 body=view('publication_page',
  shell_research=word('shell_research', lang),
  i_study_how_risk_time_and=word('publication_page_i_study_how_risk_time_and', lang),
  i_have_also_published_as_antonio=word('publication_page_i_have_also_published_as_antonio', lang),
  on_this_page=word('publication_page_on_this_page', lang),
  pubs=len(PUBS),
  articles=word('publication_page_articles', lang),
  working=len(WORKING),
  working_papers=word('publication_page_working_papers', lang),
  research_notes=word('publication_page_research_notes', lang),
  research_profiles=word('publication_page_research_profiles', lang),
  link_publication_page_bibliography_bibtex=link(rel(c, 'downloads/publications.bib'), word('publication_page_bibliography_bibtex', lang), 'bib-download'),
  published_articles=word('publication_page_published_articles', lang),
  filter_articles=word('publication_page_filter_articles', lang),
  search_by_title_author_topic_or=word('publication_page_search_by_title_author_topic_or', lang),
  risk_pnas_zenodo=word('publication_page_risk_pnas_zenodo', lang),
  filter_by=word('publication_page_filter_by', lang),
  view_all=word('publication_page_view_all', lang),
  join=''.join(('<option value="' + k + '">' + v + '</option>' for k, v in opts)),
  year=word('publication_page_year', lang),
  all=word('publication_page_all', lang),
  join_2=''.join((f'<option value="{y}">{y}</option>' for y in years)),
  clear_filters=word('publication_page_clear_filters', lang),
  the_complete_list_is_available_filters=word('publication_page_the_complete_list_is_available_filters', lang),
  join_3=''.join(entries),
  no_matches_try_another_term_or=word('publication_page_no_matches_try_another_term_or', lang),
  working_papers_2=word('publication_page_working_papers_2', lang),
  working_2=working,
  research_notes_2=word('publication_page_research_notes', lang),
  research_notes_3=research_notes(lang),
  research_profiles_2=word('publication_page_research_profiles', lang),
  profile_links=profile_links,
  from_research_to_practice=word('publication_page_from_research_to_practice', lang),
  join_4=''.join(('<div><h3>' + link(rel(c, route(lang, 'projects/' + slug + '/')), name[lang]) + '</h3><p>' + desc[lang] + '</p></div>' for slug, name, desc in PORTFOLIO['tracks'][:3])))
 shell(lang,'publications/',word('publication_page_antonio_alfonso_research_publications_and_data',lang),word('publication_page_experimental_economics_papers_by_antonio_alfonso',lang),body,'publications/',schemas)

def projects_page(lang):
 c=route(lang,'projects/index.html')
 def tr(es,en):return t(es,en,lang)
 groups=[('software',word('projects_page_applications',lang)),('research',word('projects_page_applied_research',lang)),
         ('resources',word('projects_page_teaching_resources',lang)),('transfer',word('projects_page_knowledge_transfer',lang))]
 menu=''.join(link('#'+key,label) for key,label in groups)
 visible=[p for p in PROJECTS if p.get('listed',True)]
 sections=''.join(f"""<section id="{key}" class="project-group"><h2>{label}</h2><div class="work-grid">
   {''.join(work_card(p,lang,c) for p in visible if p['kind']==key)}</div></section>""" for key,label in groups[:2])
 records=[
  (link(rel(c,route(lang,'projects/sonar/')),'SONAR')+' · 2026',word('projects_page_principal_investigator_for_the_fius_fundaci',lang)),
  (link(rel(c,route(lang,'projects/gala/')),'GALA')+' · 2024',word('projects_page_i_led_a_voting_systems_experiment',lang)),
  ('PBIS · 2026',tr('Desarrollo del visualizador de redes escolares para la prueba de concepto de la AEI.','Developed the classroom network visualisation for the Spanish State Research Agency proof of concept.')),
  ('I Smart Prompts Hackathon · 2024/25',word('projects_page_i_led_this_teaching_innovation_project',lang)),
  ('ENCON · 2023–2026',word('projects_page_environmental_awareness_and_rebound_effects_eu',lang)),
  ('<span id="dent">DENT · 2022–2024</span>',word('projects_page_decisions_education_networks_and_teenagers_spanish',lang)),
  ('Between &amp; Within · 2022–2024',word('projects_page_science_based_advice_aei_proof_of',lang)),
  ('OutLabExp · 2019–2021',word('projects_page_economic_experiments_outside_the_lab_spanish',lang))]
 body=view('projects_page',
  partners=message(lang,'partners'),
  collaboration=link(rel(c,route(lang,'colaborar/')),intent('collaborate',lang)[0]),
  shell_projects=word('shell_projects', lang),
  how_does_context_change_a_decision=word('projects_page_how_does_context_change_a_decision', lang),
  publication_page_on_this_page=word('publication_page_on_this_page', lang),
  menu=menu,
  sections=sections,
  groups_value_value=groups[2][1],
  resource_cards=resource_cards(lang, c),
  knowledge_transfer_and_collaborations=word('projects_page_knowledge_transfer_and_collaborations', lang),
  i_have_led_projects_with_fundaci=word('projects_page_i_have_led_projects_with_fundaci', lang),
  talks_and_outreach=word('projects_page_talks_and_outreach', lang),
  in_2024_i_taught_a_course=word('projects_page_in_2024_i_taught_a_course', lang),
  link_projects_page_cotec_on_our_study_of_cooperation=link('https://cotec.es/noticias-cpt/nueva-publicacion-cientifica-del-laboratorio-de-economia-del-comportamiento-de-cotec/', word('projects_page_cotec_on_our_study_of_cooperation', lang)),
  link_home_university_of_seville=link('https://investigacion.us.es/sisius/sis_showpub.php?idpers=45496', word('home_university_of_seville', lang)),
  link_loyola_behavioral_lab=link('https://loyolabehlab.org/members/antonio-alfonso/', 'Loyola Behavioral Lab'),
  link_projects_page_all_repositories=link('https://github.com/Teoriadejuego?tab=repositories', word('projects_page_all_repositories', lang)),
  join=''.join(('<div><dt>' + name + '</dt><dd>' + detail + '</dd></div>' for name, detail in records)))+contact(lang,c)
 shell(lang,'projects/',word('projects_page_antonio_alfonso_projects_software_data_and',lang),word('projects_page_try_examples_of_experimental_economics_network',lang),body,'projects/')

def project_sheet(lang,slug,title,summary,role,links,notes,related,kind,motif):
 """Keep the original materials accessible even without the interactive script."""
 def tr(es,en):return t(es,en,lang)
 key='projects/'+slug+'/'
 c=route(lang,key+'index.html')
 root=rel(c,route(lang,'projects/'))
 status=case_label(slug,lang)
 if slug!='sonar':
  links=links+[(rel(c,f'assets/demo-{slug}-{lang}.mp4'),word('project_sheet_watch_example_12_s_video',lang))]
 refs=''.join(link(url,label) for url,label in links)
 tools=PORTFOLIO['cases'][slug]['tools']
 tool_label=word('project_sheet_example_technology',lang) if kind in ('research','transfer') or slug=='antes-de-contar' else word('project_sheet_tools',lang)
 if slug=='sonar':
  status+=word('project_sheet_no_published_results_yet',lang)
 more=''.join('<div><h3>'+esc(label)+'</h3><p>'+esc(detail)+'</p></div>' for label,detail in notes)
 next_title=loc(PROJECT_BY_ID[related]['title'],lang)
 next_url=rel(c,route(lang,'projects/'+related+'/'))
 if slug=='sonar':
  next_title=word('featured_paper_measuring_honesty_with_a_die',lang)
  next_url=rel(c,route(lang,'publications/'))+'#honesty'
 return view('project_sheet',
  shell_projects=word('shell_projects', lang),
  link_project_sheet_home=link(rel(c, route(lang)), word('project_sheet_home', lang)),
  link_shell_projects=link(root, word('shell_projects', lang)),
  title=esc(title),
  slug=slug,
  kind=kind,
  thumbnail=thumbnail(c, motif, loading='eager'),
  status=esc(status),
  title_2=esc(title),
  summary=esc(summary),
  my_contribution=word('project_sheet_my_contribution', lang) if kind != 'teaching' else word('project_sheet_what_you_will_learn', lang),
  role=esc(role),
  slug_2=slug,
  interactive_example_with_simulated_data=word('project_sheet_interactive_example_with_simulated_data', lang),
  enable_javascript_to_try_the_example=word('project_sheet_enable_javascript_to_try_the_example', lang),
  further_information=word('project_sheet_further_information', lang) if kind == 'transfer' else word('project_sheet_original_material', lang),
  refs=refs,
  about_the_project=word('project_sheet_about_the_project', lang),
  more=more,
  tool_label=tool_label,
  tools=esc(tools),
  related_project=tr('Artículo relacionado','Related paper') if slug=='sonar' else word('project_sheet_related_project', lang),
  link_next_project_title=link(next_url, next_title + ' →'))+contact(lang,c)

def emit_project(lang,slug,title,seo,summary,body):
 key='projects/'+slug+'/'
 crumbs=[(word('project_sheet_home',lang),''),(word('shell_projects',lang),'projects/'),(title,key)]
 schema={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':label,'item':BASE+'/'+route(lang,url)} for i,(label,url) in enumerate(crumbs,1)]}
 shell(lang,key,seo+' | Antonio Alfonso',summary,body,'projects/',[schema])

def case_page(p,lang):
 def tr(es,en):return t(es,en,lang)
 def get(field):return loc(p[field],lang)
 links=[]
 if p['id']=='sonar':links.append((rel(route(lang,'projects/sonar/index.html'),'assets/sonar-'+lang+'.mp4'),word('project_sheet_watch_example_12_s_video',lang)))
 if p.get('demo'):
  caption={'pbis':word('case_page_full_pbis_demo',lang),'rihm':word('case_page_student_dashboard',lang)}.get(p['id'],word('case_page_full_demo',lang))
  links.append((p['demo'],caption))
 if p.get('repo'):
  source=p.get('source','')
  code=source if source.startswith('https://github.com/') else 'https://github.com/Teoriadejuego/'+p['repo']
  links.append((code,word('case_page_code_on_github',lang)))
  if source and code!=source:links.append((source,word('case_page_institutional_record',lang)))
 if p.get('doi'):
  pub=next(a for a in PUBS if a['doi'].casefold()==p['doi'].casefold())
  links.append(('https://doi.org/'+p['doi'],word('case_page_article_doi',lang)))
  links.append((rel(route(lang,'projects/'+p['id']+'/index.html'),route(lang,'publications/'))+'#'+pub['id'],word('case_page_paper_details',lang)))
  if pub.get('dataset'):links.append((pub['dataset']['url'],word('case_page_study_data',lang)))
  repo=pub.get('repository')
  if repo:links.append((repo['url'],loc(repo['label'],lang)))
 for item in p.get('additional_links',[]):links.append((item['url'],loc(item['label'],lang)))
 if p['id']=='pbis':
  links.append((rel(route(lang,'projects/pbis/index.html'),'assets/pbis-product.webp'),word('case_page_class_screenshot',lang)))
 notes=[(word('case_page_question',lang),get('problem')),(word('case_page_methods_and_tools',lang),get('work')),
        (word('case_page_study_findings',lang) if p['kind']=='research' else word('case_page_output_and_scope',lang),get('evidence')),
        (word('case_page_practical_use',lang),get('value'))]
 body=project_sheet(lang,p['id'],get('title'),get('summary'),get('role'),links,notes,p['related'],p['kind'],p['id'])
 emit_project(lang,p['id'],get('title'),get('seo_title'),get('summary'),body)

def teaching_pages(lang):
 def tr(es,en):return t(es,en,lang)
 # These short examples teach one concept each. They do not reproduce the original experiments.
 content={
  'aero-risk':('airplanes','sonar',word('teaching_pages_to_distinguish_a_successful_throw_s',lang),
    word('teaching_pages_multiply_the_probability_of_a_hit',lang),
    word('teaching_pages_python_notebooks_let_you_study_risk',lang)),
  'open-data':('open-data','teenslab',word('teaching_pages_to_check_record_ids_before_calculating',lang),
    word('teaching_pages_compare_the_mean_with_and_without',lang),
    word('teaching_pages_a_jupyter_notebook_and_a_streamlit',lang)),
  'kiki-bouba':('kiki-bouba','networks',word('teaching_pages_to_define_a_coding_rule_that',lang),
    word('teaching_pages_code_each_choice_by_the_selected',lang),
    word('teaching_pages_the_original_python_demo_uses_text',lang)),
  'antes-de-contar':('antes-de-contar','rihm',word('teaching_pages_to_spot_how_one_unusually_long',lang),
    word('teaching_pages_order_the_five_times_the_middle',lang),
    word('teaching_pages_this_clue_is_inspired_by_the',lang))}
 for item in SOFTWARE:
  slug=RESOURCE_SLUGS[item['repo']]
  motif,related,aim,method,material=content[slug]
  name=loc(item['title'],lang)
  summary=loc(item['description'],lang)
  refs=[('https://github.com/Teoriadejuego/'+item['repo'],word('teaching_pages_github_repository',lang))]
  if item.get('demo'):refs.insert(0,(item['demo'],word('teaching_pages_full_game',lang)))
  notes=[(word('teaching_pages_what_to_look_for',lang),method),(word('teaching_pages_full_activity',lang),material)]
  body=project_sheet(lang,slug,name,summary,aim,refs,notes,related,'teaching',motif)
  emit_project(lang,slug,name,name+' · '+word('teaching_pages_interactive_activity',lang),summary,body)
 summary=word('teaching_pages_can_the_winner_change_without_anyone',lang)
 notes=[(word('teaching_pages_voting_rules',lang),word('teaching_pages_in_a_single_round_the_candidate',lang)),
        (word('teaching_pages_scope_of_this_example',lang),word('teaching_pages_the_nine_fictional_votes_illustrate_the',lang))]
 body=project_sheet(lang,'gala','GALA',summary,word('teaching_pages_i_led_the_voting_systems_experiment',lang),[('https://investigacion.us.es/sisius/sis_showpub.php?idpers=45496',word('teaching_pages_institutional_profile',lang))],notes,'sonar','transfer','voting')
 emit_project(lang,'gala','GALA',word('teaching_pages_gala_voting_systems',lang),summary,body)



def profile(lang):
 c=route(lang,'profile/index.html')
 def tr(es,en):return t(es,en,lang)
 def local(key):return rel(c,route(lang,key))
 cases=[
  ('sonar',word('profile_experimental_design',lang),
   word('profile_as_principal_investigator_on_the_fius',lang),
   word('profile_try_sonar',lang)),
  ('teenslab',word('profile_data_science',lang),
   word('profile_i_helped_design_and_analyse_a',lang),
   word('profile_explore_teenslab',lang)),
  ('rihm',word('profile_tool_development',lang),
   word('profile_i_built_a_dashboard_in_r',lang),
   word('profile_view_the_rihm_dashboard',lang))]
 samples=''.join(f"""<article>{thumbnail(c,key)}<h3>{title}</h3>
  <p>{description}</p><a href="{local('projects/'+key+'/')}">{cta}<span aria-hidden="true"> →</span></a></article>"""
  for key,title,description,cta in cases)
 jobs=[
  (word('profile_since_2025',lang),word('home_university_of_seville',lang),
   word('profile_assistant_professor_in_applied_economics_i',lang)),
  ('2020–2025','Universidad Loyola Andalucía',
   word('profile_i_progressed_from_research_assistant_to',lang)),
  ('2018–2020','Universidad Pablo de Olavide',
   copy_for('timeline',lang))]
 timeline=''.join(f'<li><span>{year}</span><div><p><strong>{name}</strong></p><small>{role}</small></div></li>' for year,name,role in jobs)
 body=view('profile',email=CONTACT_EMAIL,
  expertise=copy_for('expertise', lang),
  i_design_experiments_and_write_code=word('profile_i_design_experiments_and_write_code', lang),
  cv=link(rel(c,'assets/cv-antonio-alfonso-'+lang+'.pdf'),message(lang,'cv')),
  factsheet=services_pdf(c,lang),
  url_assets_cv_academico_antonio_alfonso_pdf=rel(c, 'assets/cv-academico-antonio-alfonso.pdf'),
  academic_cv_pdf_in_spanish=word('profile_academic_cv_pdf_in_spanish', lang),
  get_in_touch=word('profile_get_in_touch', lang),
  base=BASE + '/' + route(lang),
  base_2=BASE + '/' + route(lang),
  profile_updated=word('profile_profile_updated', lang) + date_label(lang, 'profile/'),
  url_assets_portrait_400_avif=rel(c, 'assets/portrait-400.avif'),
  url_assets_portrait_800_avif=rel(c, 'assets/portrait-800.avif'),
  url_assets_portrait_400_webp=rel(c, 'assets/portrait-400.webp'),
  url_assets_portrait_400_webp_2=rel(c, 'assets/portrait-400.webp'),
  url_assets_portrait_800_webp=rel(c, 'assets/portrait-800.webp'),
  portrait_of_antonio_alfonso=word('profile_portrait_of_antonio_alfonso', lang),
  link_profile_portrait_credits=link(local('privacy/') + '#image-credits', word('profile_portrait_credits', lang)),
  what_i_bring_to_a_team=word('profile_what_i_bring_to_a_team', lang),
  samples=samples,
  methods=word('profile_methods', lang),
  skills=copy_for('skills', lang),
  languages=word('profile_languages', lang),
  project_sheet_tools=word('project_sheet_tools', lang),
  experience=word('profile_experience', lang),
  timeline=timeline,
  academic_credentials=word('profile_academic_credentials', lang),
  accreditation_for_permanent_associate_professor_posts=word('profile_accreditation_for_permanent_associate_professor_posts', lang),
  cneai_positively_assessed_my_six_year=word('profile_cneai_positively_assessed_my_six_year', lang),
  phd_in_business_administration=word('profile_phd_in_business_administration', lang),
  cum_laude_with_an_international_doctorate=word('profile_cum_laude_with_an_international_doctorate', lang),
  education=copy_for('education', lang),
  languages_2=copy_for('languages', lang),
  international_collaboration=word('profile_international_collaboration', lang),
  research_visits_to_the_university_of=word('profile_research_visits_to_the_university_of', lang),
  link_profile_doctoral_thesis=link('https://hdl.handle.net/10433/14568', word('profile_doctoral_thesis', lang)),
  link_home_publications_and_data=link(local('publications/'), word('home_publications_and_data', lang)))+contact(lang,c)
 shell(lang,'profile/',word('profile_antonio_alfonso_profile_and_cv_consulting',lang),word('profile_antonio_alfonso_s_profile_and_academic',lang),body,'profile/')

def lab_values(lang):
 rows=[('lab-n','Observaciones por grupo','Observations per group'),('lab-delta','Diferencia observada (puntos)','Observed difference (points)'),('lab-sd','Desviación estándar (puntos)','Standard deviation (points)'),('lab-se','Error estándar aproximado (puntos)','Approximate standard error (points)'),('lab-lower','Límite inferior del 95% (puntos)','Lower 95% bound (points)'),('lab-upper','Límite superior del 95% (puntos)','Upper 95% bound (points)')]
 initial=dict(zip((r[0] for r in rows),['200','3','15','1.50','0.06','5.94']))
 return '<details class="lab-values"><summary>'+word('lab_values_view_the_example_values',lang)+'</summary><table><caption>'+word('lab_values_synthetic_inputs_and_results_from_the',lang)+'</caption><thead><tr><th scope="col">'+word('lab_values_measure',lang)+'</th><th scope="col">'+word('lab_values_value',lang)+'</th></tr></thead>'+''.join('<tbody class="lab-'+key+'"><tr class="lab-group-heading"><th colspan="2" scope="rowgroup">'+t(es_label,en_label,lang)+'</th></tr>'+''.join('<tr><th scope="row">'+t(es,en,lang)+'</th><td id="'+id+'">'+(initial[id].replace('.',',') if lang=='es' else initial[id])+'</td></tr>' for id,es,en in group)+'</tbody>' for key,es_label,en_label,group in [('inputs','Entradas','Inputs',rows[:3]),('calculated','Valores calculados','Calculated values',rows[3:])])+'</table></details>'

def lab_page(lang):
 c=route(lang,'lab/index.html')
 groups=[(word('lab_page_skills_questionnaires_and_documentation',lang),[r for r in RESOURCES if 'mapeo' in r['title'].lower()]),(word('lab_page_game_instructions',lang),[r for r in RESOURCES if r['url'].rsplit('/',1)[-1] in {'5043','3759','2250'}]),(word('lab_page_teaching_materials',lang),[r for r in RESOURCES if r['url'].rsplit('/',1)[-1] in {'3760','3761'}])]
 resources=''.join('<details class="resource-group"><summary>'+label+f' ({len(items)})</summary><ul class="resource-list">'+''.join('<li>'+link(r['url'],r['title'])+(link(r['pdf'],word('lab_page_download_pdf_loyola',lang)+((' · '+word('lab_page_in_spanish',lang)) if r.get('language') and r['language']!=lang else ''),'small') if r.get('pdf') else '')+'</li>' for r in items)+'</ul></details>' for label,items in groups)
 body=view('lab_page',
  replication=message(lang,'materials_text'),
  replicate_title=message(lang,'materials'),
  teaching_guide=link(rel(c,route(lang,'teaching/'))+'#activities',message(lang,'classes_title')),
  experimentation_lab=word('lab_page_experimentation_lab', lang),
  two_groups_sit_the_same_exam=word('lab_page_two_groups_sit_the_same_exam', lang),
  lab_sections=word('lab_page_lab_sections', lang),
  demonstration=word('lab_page_demonstration', lang),
  open_code=word('lab_page_open_code', lang),
  institutional_materials=word('lab_page_institutional_materials', lang),
  how_precise_is_the_estimate=word('lab_page_how_precise_is_the_estimate', lang),
  illustrative_example_with_synthetic_values_it=word('lab_page_illustrative_example_with_synthetic_values_it', lang),
  increase_the_group_size_from_200=word('lab_page_increase_the_group_size_from_200', lang),
  observations_per_group=word('lab_page_observations_per_group', lang),
  observed_difference_points=word('lab_page_observed_difference_points', lang),
  standard_deviation=word('lab_page_standard_deviation', lang),
  what_is_standard_deviation=word('lab_page_what_is_standard_deviation', lang),
  it_summarises_how_much_observations_within=word('lab_page_it_summarises_how_much_observations_within', lang),
  reset_example=word('lab_page_reset_example', lang),
  returns_to_200_observations_per_group=word('lab_page_returns_to_200_observations_per_group', lang),
  two_independent_groups_of_equal_size=word('lab_page_two_independent_groups_of_equal_size', lang),
  estimate_and_approximate_interval=word('lab_page_estimate_and_approximate_interval', lang),
  between_group_difference_points=word('lab_page_between_group_difference_points', lang),
  point_observed_difference_line_approximate_95=word('lab_page_point_observed_difference_line_approximate_95', lang),
  approximate_95_interval=word('lab_page_approximate_95_interval', lang),
  item_0_06_to_5_94_points=word('lab_page_0_06_to_5_94_points', lang),
  lab_values=lab_values(lang),
  enable_javascript_to_use_the_controls=word('lab_page_enable_javascript_to_use_the_controls', lang),
  why_do_800_observations_reduce_uncertainty=word('lab_page_why_do_800_observations_reduce_uncertainty', lang),
  with_standard_deviation_fixed_quadrupling_n=word('lab_page_with_standard_deviation_fixed_quadrupling_n', lang),
  assumptions_and_calculation=word('lab_page_assumptions_and_calculation', lang),
  ci_1_96_se=word('lab_page_ci_1_96_se', lang),
  the_95_describes_the_procedure_s=word('lab_page_the_95_describes_the_procedure_s', lang),
  the_example_holds_an_observed_difference=word('lab_page_the_example_holds_an_observed_difference', lang),
  learn_with_open_code_and_materials=word('lab_page_learn_with_open_code_and_materials', lang),
  resource_cards=resource_cards(lang, c),
  materials_in_the_institutional_repository=word('lab_page_materials_in_the_institutional_repository', lang),
  tasks_questionnaires_and_instructions_with_authorship=word('lab_page_tasks_questionnaires_and_instructions_with_authorship', lang),
  select_one_of_the_three_headings=word('lab_page_select_one_of_the_three_headings', lang),
  resources=resources)
 body = body.replace('</h1>', '</h1><p>'+button(c,lang,'lab/decisiones/',word('lab_page_play_the_seven_decisions_challenge',lang),'outline')+' '+button(c,lang,'teaching/',word('lab_page_r_and_python',lang),'outline')+'</p>',1)
 shell(lang,'lab/',word('lab_page_antonio_alfonso_s_lab_experiments_and',lang),word('lab_page_interactive_statistical_uncertainty_demonstration_python_notebooks',lang),body,'lab/')

def privacy(lang):
 body=view('privacy',
  privacy_and_credits=word('privacy_privacy_and_credits', lang),
  no_first_party_tracking=word('privacy_no_first_party_tracking', lang),
  this_website_has_no_analytics_first=word('privacy_this_website_has_no_analytics_first', lang),
  publication_filters_and_synthetic_lab_settings=word('privacy_publication_filters_and_synthetic_lab_settings', lang),
  if_your_browser_allows_it_the=word('privacy_if_your_browser_allows_it_the', lang),
  teaching_code=word('privacy_teaching_code', lang),
  when_you_select_run_the_browser=word('privacy_when_you_select_run_the_browser', lang),
  links_and_contact=word('privacy_links_and_contact', lang),
  external_articles_repositories_and_demonstrations_have=word('privacy_external_articles_repositories_and_demonstrations_have', lang),
  site_owner_and_email_enquiries=word('privacy_site_owner_and_email_enquiries', lang),
  antonio_alfonso_costillo_seville_spain_this=word('privacy_antonio_alfonso_costillo_seville_spain_this', lang),
  i_am_responsible_for_enquiries_sent=word('privacy_i_am_responsible_for_enquiries_sent', lang),
  link_aalfonsoc_gmail_com=link('mailto:'+CONTACT_EMAIL, CONTACT_EMAIL),
  i_use_your_address_and_message=word('privacy_i_use_your_address_and_message', lang),
  you_may_email_me_to_request=word('privacy_you_may_email_me_to_request', lang),
  link_agencia_espa_ola_de_protecci_n_de_datos=link('https://www.aepd.es/', 'Agencia Española de Protección de Datos'),
  service_providers_and_international_transfers=word('privacy_service_providers_and_international_transfers', lang),
  github_pages_logs_ip_addresses_for=word('privacy_github_pages_logs_ip_addresses_for', lang),
  link_github=link('https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement#international-data-transfers', 'GitHub'),
  link_google=link('https://policies.google.com/privacy/frameworks', 'Google'),
  link_jsdelivr=link('https://www.jsdelivr.com/terms/privacy-policy', 'jsDelivr'),
  link_webr=link('https://webr.r-wasm.org/', 'webR'),
  content_and_images=word('privacy_content_and_images', lang),
  scientific_findings_belong_to_their_author=word('privacy_scientific_findings_belong_to_their_author', lang),
  the_homepage_animations_illustrate_research_themes=word('privacy_the_homepage_animations_illustrate_research_themes', lang),
  shell_contact=word('shell_contact', lang),
  link_aalfonsoc_gmail_com_2=link('mailto:'+CONTACT_EMAIL, CONTACT_EMAIL))
 shell(lang,'privacy/',word('privacy_privacy_and_credits_antonio_alfonso',lang),word('privacy_privacy_sources_and_credits_for_antonio',lang),body,navkey='privacy/')

def activities(lang,current):
 rows=[]
 for item in AUDIENCES['classes']:
  name,level,description,target=item[lang]
  rows.append(f'<div><h3>{link(rel(current,route(lang,target)),name)}</h3><p class="small">{esc(level)}</p><p>{esc(description)}</p></div>')
 return f'<h2 id="activities">{message(lang,"classes_title")}</h2><p>{message(lang,"class_text")}</p><div class="class-ideas">{"".join(rows)}</div>'

def dataset_directory(lang):
 rows=[]
 for record in DATASETS.values():
  licence,href=DATA_LICENSES[record['license']]
  title=record['name']
  doi=record['doi']
  author=record['creators'][0]+(' et al.' if len(record['creators'])>1 else '')
  deposit=AUDIENCES['deposits'][doi]
  short=AUDIENCES['dataset_names'][doi][lang]
  snippet=esc(f"{author} ({deposit['year']}). {title}. {deposit['publisher']}. https://doi.org/{doi}")
  cite_label=esc(message(lang,'cite')+' · '+short,quote=True)
  copy=word('publication_page_copy_reference',lang)
  rows.append(f'<tr><th scope="row">{link("https://doi.org/"+doi,short)}<small>{esc(doi)}</small></th>'
              f'<td>{link(href,licence)}</td><td><details class="cite"><summary aria-label="{cite_label}">{message(lang,"cite")}</summary><p>{snippet}</p>'
              f'<button type="button" class="copy-citation" hidden>{copy}</button><span role="status"></span></details></td></tr>')
 return ('<table class="data-index"><thead><tr>'+''.join('<th scope="col">'+message(lang,k)+'</th>' for k in ('label_doi','licence','cite'))+
         '</tr></thead><tbody>'+''.join(rows)+'</tbody></table>')

def audience_page(key,name,lang):
 current=route(lang,key+'index.html')
 def go(target,label):
  path,_,frag=target.partition('#')
  return link(rel(current,route(lang,path))+('#'+frag if frag else ''),label,'text-action')
 def msg(k):return message(lang,k)
 def para(k):return '<p>'+msg(k)+'</p>'
 def block(title,html):return f'<section><div class="wrap"><h2>{msg(title)}</h2><div>{html}</div></div></section>'
 def list_items(k):
  return '<ol class="steps">'+''.join(f'<li><h3>{esc(title)}</h3><p>{esc(text)}</p></li>' for title,text in (x[lang] for x in AUDIENCES[k]))+'</ol>'
 label,title,lead,cta,subject,seo,description=intent(name,lang)
 collection,section_title,motifs={
  'services':('services_list','studies',['sonar','teenslab','airplanes','pbis']),
  'students':('topics','choose',['sonar','pbis','teenslab','voting','airplanes']),
  'collaborate':('questions','lines',['honesty','pbis','cooperation','delay'])
 }[name]
 items=[];entities=[]
 for row,motif in zip(AUDIENCES[collection],motifs,strict=True):
  heading,question,detail,*timing,example,target=row[lang]
  timeframe=f'<p class="small timing">{esc(timing[0])}</p>' if timing else ''
  items.append(f'<article class="subject">{thumbnail(current,motif)}<div><h3>{esc(heading)}</h3><p>{esc(question)}</p></div>'
               f'<div><p>{esc(detail)}</p>{timeframe}{go(target,example)}</div></article>')
  entities.append({'@type':'Service' if name=='services' else 'Thing','name':heading,'description':question+' '+detail})
 if name=='services':
  guide=block('process_title',para('process_text')+list_items('process'))
  guide+=block('path_title',para('path_text')+link('https://www.investigacion.us.es/index.php/apoyo-al-investigador/fundaciones-de-investigacion',msg('guidance')))
  guide+=block('workshop',para('workshop_text')+go('projects/#transfer',msg('funding')))
  secondary=services_pdf(current,lang)
 elif name=='students':
  guide=block('apply',para('apply_text')+para('mentoring')+para('opportunities'))
  calendar_links=[
   ('https://fceye.us.es/sites/fceye/files/contenido/estudios/trabajo-fin-grado/2026-27/Calendario_TFG_FCEYE_26-27.pdf','tfg_dates'),
   ('https://fceye.us.es/estudios/trabajo-fin-de-grado','tfg_link'),
   ('https://fceye.us.es/estudios/trabajo-fin-de-master','tfm_link')]
  guide+='<div class="wrap"><details class="academic-calendar"><summary>'+msg('calendar')+'</summary>'+para('calendar_text')+'<div class="document-links">'+''.join(link(url,msg(label)) for url,label in calendar_links)+'</div></details></div>'
  guide+=block('course_title',para('course')+'<div class="document-links">'+go('teaching/',word('shell_teaching',lang))+go('r/','R')+go('python/','Python')+link(mailto(msg('tutorial')),msg('tutorial'))+'</div>')
  secondary=go('lab/decisiones/',word('home_play_in_the_lab',lang))
 else:
  guide=block('reuse',para('data_text')+dataset_directory(lang)+para('other_data')+go('publications/',word('shell_research',lang)))
  guide+=block('materials',para('materials_text')+'<div class="document-links">'+go('lab/#resources',word('shell_experimentation_lab',lang))+go('teaching/#activities',msg('classes_title'))+'</div>')
  guide+=block('seminars',list_items('talks')+para('partners')+go('projects/#transfer',msg('funding')))
  secondary=academic(current,lang)
 body=view('audience',art=view('art_'+name),name=name,label=esc(label),title=esc(title),lead=esc(lead),action=link(mailto(subject),cta,'button'),
           secondary=secondary,section_title=msg(section_title),items=''.join(items),guide=guide)
 listing={'@context':'https://schema.org','@type':'ItemList','name':seo,'url':BASE+'/'+route(lang,key),
          'itemListElement':[{'@type':'ListItem','position':i,'item':item} for i,item in enumerate(entities,1)]}
 shell(lang,key,seo+' | Antonio Alfonso',description,body,key,[listing])

def information_pages(lang):
 def tr(es,en):return t(es,en,lang)
 def emit(slug,heading,summary,content):
  body=f'<section class="section"><div class="wrap privacy"><h1>{heading}</h1><p class="lead">{summary}</p>{content}</div></section>'
  shell(lang,slug,heading+' | Antonio Alfonso',summary,body,slug)
 c=route(lang,'teaching/index.html')
 def exercise_link(item):
  title=esc(item['title'])
  def language(name):
   href=rel(c,route(lang,name.lower()+'/'))+'?exercise='+item['key']
   return f'<a href="{href}" aria-label="{name} · {title}">{name}</a>'
  return f'<li><span>{title}</span> {language("R")} {language("Python")}</li>'
 emit('teaching/',word('shell_teaching',lang),word('information_pages_explore_experimental_results_in_r_or',lang),
  view('teaching_2',
  button=button(c, lang, 'r/', word('information_pages_learn_with_r', lang)),
  button_2=button(c, lang, 'python/', word('information_pages_learn_with_python', lang), 'outline'),
  information_pages_five_exercises_with_published_data=word('information_pages_five_exercises_with_published_data', lang),
  information_pages_choose_the_same_exercise_in_either=word('information_pages_choose_the_same_exercise_in_either', lang))+''.join(exercise_link(item) for item in exercises('r',tr,PUB_BY_ID))+view('teaching',
  activities=activities(lang,c),
  supervision=link(rel(c,route(lang,'estudiantes/')),intent('students',lang)[3]),
  course=message(lang,'course'),
  tutorial=link(mailto(message(lang,'tutorial')),message(lang,'tutorial')),
  course_url=link('https://www.us.es/estudiar/que-estudiar/oferta-de-grados/grado-en-economia/1560001',message(lang,'campus')),
  information_pages_courses_and_materials=word('information_pages_courses_and_materials', lang),
  information_pages_i_teach_statistics_at_the_university=word('information_pages_i_teach_statistics_at_the_university', lang),
  link_information_pages_questionnaires_and_teaching_materials=link(rel(c, route(lang, 'lab/')) + '#resources', word('information_pages_questionnaires_and_teaching_materials', lang)),
  link_information_pages_explore_the_lab=link(rel(c, route(lang, 'lab/')), word('information_pages_explore_the_lab', lang))))
 emit('accessibility/',word('shell_accessibility',lang),word('information_pages_you_can_navigate_the_site_by',lang),
  view('accessibility',
  information_pages_reading_and_motion=word('information_pages_reading_and_motion', lang),
  information_pages_use_tab_to_move_through_controls=word('information_pages_use_tab_to_move_through_controls', lang),
  information_pages_checks_and_limitations=word('information_pages_checks_and_limitations', lang),
  information_pages_i_use_playwright_and_axe_to=word('information_pages_i_use_playwright_and_axe_to', lang),
  link_information_pages_report_a_barrier_or_request_another=link('#contact', word('information_pages_report_a_barrier_or_request_another', lang))))

def rss_date(value):
 return format_datetime(datetime.fromisoformat(value).replace(tzinfo=timezone.utc),usegmt=True)

def rss(lang):
 title=word('shell_research',lang)+' · Antonio Alfonso'
 url=BASE+'/'+route(lang,'publications/')
 entries=[(AUDIENCES['feed_dates'][p['id']],p['title'],'https://doi.org/'+p['doi'],p['id'],p['summary'][lang]) for p in PUBS]
 entries.extend((n['date'],n['title'][lang],url+'#'+n['id'],n['id'],n['text'][lang]) for n in PORTFOLIO['notes'])
 items=''.join(f'<item><pubDate>{rss_date(when)}</pubDate><title>{esc(name)}</title><guid>{esc(guid)}</guid>'
               f'<link>{url}#{slug}</link><description>{esc(summary)}</description></item>'
               for when,name,guid,slug,summary in sorted(entries,key=lambda e:e[0],reverse=True))
 (OUT/route(lang,'feed.xml')).write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{title}</title><link>{url}</link><language>{lang}</language><description>{title}</description>{items}</channel></rss>',encoding='utf8')

def legacy_redirects():
 # Pages has no configurable server redirects. An immediate refresh also works without JS.
 for old,target in LEGACY_ROUTES.items():
  current=old+'index.html'
  dest=esc(rel(current,target),quote=True)
  lang='en' if target.startswith('en/') else 'es'
  label=word('contact_profile_and_cv',lang) if target.endswith('profile/') else ('Decision lab' if target.endswith('decisions/') else word('legacy_redirects_english_homepage',lang))
  html=view('legacy_redirects',
  lang=lang,
  label=label,
  base=esc(BASE + '/' + target, quote=True),
  dest=dest,
  dest_2=dest,
  label_2=label)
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
 asset_map=copy_assets(ROOT,OUT)
 legacy_redirects()
 for lang in ['es','en']:
  information_pages(lang);rss(lang)
  for key,name in LANDINGS.items(): audience_page(key,name,lang)
  home(lang);projects_page(lang);publication_page(lang);profile(lang);lab_page(lang);privacy(lang)
  shell(lang, 'lab/decisiones/', word('render_decision_lab_behavioural_economics_antonio_alfonso',lang),
        word('render_seven_behavioural_economics_challenges_that_build',lang),
        challenge(lang), navkey='lab/')
  for project in PROJECTS:case_page(project,lang)
  teaching_pages(lang)
  for subject in ('r', 'python'):
   key=subject+'/'
   current=route(lang,key+'index.html')
   title,description,body=lesson(lang,subject,lambda target: rel(current,route(lang,target)),PUB_BY_ID)
   shell(lang,key,title+' | Antonio Alfonso',description,body+contact(lang,current),navkey='teaching/')

 (OUT/'downloads').mkdir(exist_ok=True)
 entries=bibliography_entries(PUBS)
 bib='\n\n'.join(entries)
 (OUT/'downloads'/'publications.bib').write_text(bib,encoding='utf8',newline='\n')
 for p,entry in zip(PUBS,entries):(OUT/'downloads'/(p['id']+'.bib')).write_text(entry+'\n',encoding='utf8',newline='\n')
 def sitemap_entry(url):
  key=url[len(BASE)+1:];key=(key[3:] if key.startswith('en/') else key).replace('lab/decisions/','lab/decisiones/')
  key={v+'/':k for k,v in LANDINGS.items()}.get(key,key)
  alternates=''.join('<xhtml:link rel="alternate" hreflang="'+lang+'" href="'+esc(BASE+'/'+route(lang,key),quote=True)+'"/>' for lang in ['es','en'])
  return '<url><loc>'+esc(url)+'</loc><lastmod>'+page_date(key)+'</lastmod>'+alternates+'</url>'
 (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(sitemap_entry(url) for url in pages)+'</urlset>',encoding='utf8',newline='\n')
 (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n',encoding='utf8',newline='\n')
 (OUT/'.nojekyll').touch()
 (OUT/'404.html').write_text(view('not_found',
  base=BASE,
  base_2=BASE,
  base_3=BASE,
  base_4=BASE,
  base_5=BASE,
  base_6=BASE,
  base_7=BASE,
  base_8=BASE,
  base_9=BASE,
  base_10=BASE,
  base_11=BASE),encoding='utf8',newline='\n')

 # Keep PDF, media and article links stable. Only local code and fonts change names.
 for page in OUT.rglob('*.html'):
  html=page.read_text(encoding='utf8')
  for source,dest in asset_map.items():
   html=html.replace('/assets/'+source+'"','/assets/'+dest+'"').replace('"assets/'+source+'"','"assets/'+dest+'"')
  page.write_text(html,encoding='utf8',newline='\n')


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
