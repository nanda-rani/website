#!/usr/bin/env python3
"""Generate the complete static website. Python 3.9+, standard library only."""
from pathlib import Path
from string import Template
from html import escape
from datetime import date
import json, re
ROOT=Path(__file__).resolve().parent

def load(name): return json.loads((ROOT/'data'/f'{name}.json').read_text(encoding='utf-8'))
def e(value): return escape(str(value),quote=True)
def write(name,value): (ROOT/name).write_text(value,encoding='utf-8')
def link(url,label,extra=''): return f'<a href="{e(url)}"{extra}>{e(label)}</a>'
def paragraphs(items): return ''.join(f'<p>{p}</p>' for p in items)
# Inline outline icons: no remote fonts or libraries, and visible labels remain intact.
UI_ICONS={
 'home':'<path d="m3 10 9-7 9 7v11h-7v-7h-4v7H3z"/>',
 'research':'<path d="M9 3h6m-5 0v7L4 19a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2l-6-9V3M7 15h10"/>',
 'papers':'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 8h8m-8 4h8m-8 4h5"/>',
 'teaching':'<path d="m2 9 10-5 10 5-10 5L2 9Zm4 3v5c3 3 9 3 12 0v-5m4-3v7"/>',
 'activities':'<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2m1-15a3 3 0 0 1 0 6m2 3a5 5 0 0 1 3 4v2"/>',
 'updates':'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18m-14 4h4m-4 3h8"/>',
 'honors':'<circle cx="12" cy="8" r="5"/><path d="m8 12-2 9 6-3 6 3-2-9"/>',
 'review':'<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2h6v2M8 11l2 2 5-5m-7 9h8"/>',
 'talks':'<rect x="3" y="3" width="18" height="13" rx="2"/><path d="M12 16v5m-5 0h10M7 12l3-3 3 2 4-4"/>',
 'training':'<path d="M3 4h18v13H3zM8 21h8m-4-4v4M7 8h10m-10 4h6"/>',
 'assistant':'<circle cx="8" cy="7" r="3"/><path d="M2 20v-2a6 6 0 0 1 12 0v2m2-13h6m-3-3v6"/>',
 'code':'<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-3-15-2 18"/>',
 'data':'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
 'cite':'<path d="M3 7h7v7H6l-2 4m9-11h7v7h-4l-2 4"/>',
 'contact':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 'patent':'<path d="M5 3h9l5 5v13H5zM14 3v5h5M8 11h8m-8 3h8m-8 3h4"/>'
}
def ui_icon(key):
 return f'<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{UI_ICONS[key]}</svg>'
SECTION_ICONS={'research':'research','selected-publications':'papers','contact':'contact','patents':'patent','papers':'papers','awards':'honors','talks':'talks','peer-review':'review','volunteer':'activities','instructor':'teaching','teaching-assistant':'assistant','training':'training'}
def section(title,body,id):
 icon=SECTION_ICONS.get(id,'updates' if id.startswith('year-') else None)
 return f'<section class="section" id="{e(id)}"><h2>{ui_icon(icon) if icon else ""}{e(title)}</h2>{body}</section>'
def record_panel(title,body,id):
 key=SECTION_ICONS[id]; heading=f'{id}-heading'; region=f'{id}-records'
 return f'<section class="section record-panel" id="{e(id)}"><h2 id="{heading}">{ui_icon(key)}<span>{e(title)}</span></h2><div class="record-scroll" id="{region}" role="region" aria-labelledby="{heading}" tabindex="0">{body}</div><div class="record-panel-controls" hidden><span class="scroll-hint">Scroll to see more</span><button class="record-expand" type="button" aria-controls="{region}" aria-expanded="false">Show full list</button></div></section>'
def pagehead(title,desc): return f'<div class="page-heading"><h1>{e(title)}</h1><p class="lead">{e(desc)}</p></div>'
def action(url,label):
 key={'Paper':'papers','Code':'code','Code & Dataset':'code','Data':'data','BibTeX':'cite','Announcement':'updates'}.get(label)
 return f'<a href="{e(url)}" class="action-link">{ui_icon(key) if key else ""}{e(label)}</a>'
def nav_for(page):
 icons={'Home':'home','Research':'research','Publications':'papers','Teaching':'teaching','Activities':'activities','Updates':'updates','CV':'papers'}
 return ''.join(f'<a href="{e(url)}"'+(' aria-current="page"' if page==url else '')+f'>{ui_icon(icons[label])}<span>{e(label)}</span></a>' for label,url in pages+([('CV',profile['cv'])] if profile.get('cv') else []))
profile=load('profile'); publications=load('publications'); research=load('research'); news=load('news'); honors=load('honors'); patents=load('patents'); teaching=load('teaching'); service=load('service'); talks=load('talks'); activities=load('activities')
P={p['id']:p for p in publications}; assert len(P)==len(publications), 'Duplicate publication identifier'
for p in publications: assert re.fullmatch(r'[a-zA-Z0-9_-]+',p['id']),p['id']
news=sorted(news,key=lambda n:n['date'],reverse=True)
pages=[('Home','index.html'),('Research','research.html'),('Publications','publications.html'),('Teaching','teaching.html'),('Activities','activities.html'),('Updates','news.html')]
base=Template((ROOT/'templates/base.html').read_text(encoding='utf-8'))
site=profile['site_url'].rstrip('/')
if profile.get('cv') and not profile['cv'].startswith(('https://','http://')): assert (ROOT/profile['cv']).is_file(),'CV file does not exist'
assert (ROOT/profile['photo']).is_file(),'Profile photo missing'

def render(filename,title,desc,body):
 canonical=site+'/' + ('' if filename=='index.html' else filename)
 structured={'@context':'https://schema.org','@type':'ProfilePage' if filename=='index.html' else 'WebPage','name':title,'url':canonical,'description':desc}
 if filename=='index.html':
  structured['mainEntity']={'@type':'Person','name':profile['name'],'url':site+'/', 'image':site+'/'+profile['photo'],'jobTitle':profile['position'],'affiliation':{'@type':'Organization','name':profile['affiliation'],'url':profile['affiliation_url']},'sameAs':[x['url'] for x in profile['links'] if x['url'].startswith('https://')]}
 write(filename,base.substitute(title=e(title),description=e(desc),name=e(profile['name']),canonical=e(canonical),photo_url=e(site+'/'+profile['photo']),structured=json.dumps(structured,ensure_ascii=False).replace('<','\\u003c'),nav=nav_for(filename),page_class='home' if filename=='index.html' else 'inner-page',content=body,year=date.today().year,footer_cv=link(profile['cv'],'CV') if profile.get('cv') else ''))

def publication(p,compact=False):
 status={'published':'','accepted':'Accepted','preprint':'Preprint','announcement':'Acceptance announcement'}[p['status']]
 title=e(p['title']); pid=e(p['id']); title_markup=link('publications.html#'+p['id'],p['title']) if compact else title
 author=p.get('authors_html') or e(p.get('authors',''))
 links=''.join(action(x['url'],x['label']) for x in p['links'])
 if compact and p['bibtex']: links+=action('publications.html#'+p['id'],'BibTeX')
 bib=''
 if p['bibtex'] and not compact:
  bib=f'<details class="citation"><summary>{ui_icon("cite")}BibTeX</summary><div class="citation-body"><pre>{e(p["bibtex"])}</pre><button type="button" class="copy-button" hidden>Copy BibTeX</button><span class="copy-status" role="status"></span></div></details>'
 return f'<article class="publication"'+('' if compact else f' id="{pid}"')+f'><div class="pub-heading"><h3>{title_markup}</h3>'+ (f'<span class="pub-status">{e(status)}</span>' if status else '')+f'</div>'+ (f'<p class="authors">{author}</p>' if author else '')+f'<p class="pub-venue">{e(p["venue"])} <span class="pub-year">· {e(p["year"])}</span></p>'+('<p class="equal-note">* Equal contribution</p>' if p.get('equal_contribution') else '')+f'<div class="pub-actions">{links}{bib}</div></article>'
def newslist(items,compact=False):
 return '<ul class="news-list">'+''.join(f'<li id="news-{e(n["date"])}"><time datetime="{e(n["date"])}">{date.fromisoformat(n["date"]).strftime("%d %b %Y")}</time><div>{n.get("summary_html",n["html"]) if compact else n["html"]}</div></li>' for n in items)+'</ul>'
def rows(items): return '<ul class="record-list">'+''.join(f'<li><span class="record-date">{e(x["date"])}</span><div>{x["html"]}</div></li>' for x in items)+'</ul>'
def honorlist(items,short=False):
 return '<ul class="record-list honors">'+''.join(f'<li><span class="record-date">{e(x["date"])}</span><div><strong>{e(x["title"])}</strong><p class="muted">{e(x["organization"])}</p>'+('' if short else f'<p>{e(x["description"])}</p>')+'</div></li>' for x in items)+'</ul>'
def simple_records(items): return '<ul class="plain-list">'+''.join(f'<li>{x["html"]}</li>' for x in items)+'</ul>'
def more(url,label): return f'<p class="more">{link(url,label)} <span aria-hidden="true">→</span></p>'
# Editorial homepage. Full records remain on their dedicated pages.
# Self-contained vector icons; visible footer labels and accessible link names remain.
icon_paths={
 'Email':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 'LinkedIn':'<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M7 10v7m0-10v.1M11 17v-7m0 3a3 3 0 0 1 6 0v4"/>',
 'Google Scholar':'<path d="m2 9 10-5 10 5-10 5L2 9Zm4 3v5c3 3 9 3 12 0v-5m4-3v7"/>',
 'GitHub':'<path d="M9 19c-4.3 1.3-4.3-2.2-6-2.5m12 4v-3.3c0-1 .1-1.6-.5-2.3 3.3-.4 6.7-1.6 6.7-7.3A5.7 5.7 0 0 0 19.7 4a5.3 5.3 0 0 0-.2-4s-1.2-.4-4 1.5a15 15 0 0 0-7 0C5.7-.4 4.5 0 4.5 0a5.3 5.3 0 0 0-.2 4A5.7 5.7 0 0 0 2.8 7.6c0 5.7 3.4 6.9 6.7 7.3-.5.6-.7 1.3-.5 2.3v3.3" transform="translate(1 2) scale(.92)"/>',
 'Curriculum vitae':'<path d="M6 3h8l4 4v14H6zM14 3v5h4M9 12h6m-6 4h6"/>'
}
def social_icon(label):
 return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{icon_paths.get(label,icon_paths["Curriculum vitae"])}</svg>'
def social_link(url,label):
 return f'<a class="social-link" href="{e(url)}" aria-label="{e(label)}" title="{e(label)}">{social_icon(label)}<span class="social-label">{e(label)}</span></a>'
contact=''.join(social_link(x['url'],x['label']) for x in profile['links'])+(social_link(profile['cv'],'Curriculum vitae') if profile.get('cv') else '')
full_contact=''.join(link(x['url'],x['url'].removeprefix('mailto:') if x['url'].startswith('mailto:') else x['label']) for x in profile['links'])+(link(profile['cv'],'Curriculum vitae') if profile.get('cv') else '')
hero=f'''<section class="hero" id="Biography"><aside class="profile-sidebar"><div class="portrait-frame"><img class="portrait" src="{e(profile['photo'])}" alt="Portrait of {e(profile['name'])}" width="{profile.get('photo_width',400)}" height="{profile.get('photo_height',500)}" fetchpriority="high"></div><nav class="profile-links" aria-label="Contact and academic profiles">{contact}</nav></aside><div class="intro"><p class="eyebrow">Artificial intelligence &amp; cybersecurity</p><h1>{e(profile['name'])}</h1><p class="position">{e(profile['position'])}</p><p class="affiliation">{link(profile['affiliation_url'],profile['affiliation'])}</p><div class="bio">{paragraphs(profile['bio_html'])}</div><details class="background"><summary>Academic and professional background</summary>{paragraphs(profile['background_html'])}</details></div></section>'''
# Original, abstract line illustrations distinguish the three research themes.
motifs=[
 '<path d="M16 58 47 21 80 46 118 16 M47 21 58 72 80 46 118 73 M16 58 58 72 M80 46 118 16"/><g fill="currentColor" stroke="none"><circle cx="16" cy="58" r="4"/><circle cx="47" cy="21" r="5"/><circle cx="58" cy="72" r="4"/><circle cx="80" cy="46" r="6"/><circle cx="118" cy="16" r="4"/><circle cx="118" cy="73" r="4"/></g>',
 '<path d="M65 11 109 34 109 59 65 83 21 59 21 34Z M65 11V83 M21 34 109 59 M109 34 21 59"/><circle cx="65" cy="47" r="16" fill="var(--card-bg,#f1f3eb)"/><circle cx="65" cy="47" r="6" fill="currentColor"/>',
 '<rect x="22" y="16" width="84" height="59" rx="5"/><rect x="43" y="29" width="42" height="33" rx="2"/><path d="M8 28H22 M8 45H22 M8 62H22 M106 28H120 M106 45H120 M106 62H120 M54 5V16 M75 5V16 M54 75V87 M75 75V87 M43 45H55 L64 35 73 55 85 45"/>'
]
def motif(i):return f'<svg class="motif" viewBox="0 0 130 90" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{motifs[i%len(motifs)]}</svg>'
research_preview='<div class="theme-grid research-overview">'+''.join(f'<article class="theme-preview theme-{i+1}"><div class="theme-icon">{motif(i)}</div><h3>{link("research.html#"+r["id"],r["title"])}</h3><p>{e(r.get("summary",r["description"]))}</p>{more("research.html#"+r["id"],"Related work")}</article>' for i,r in enumerate(research))+'</div>'
news_panel=f'<aside class="news-panel" id="recent-news"><h2>{ui_icon("updates")}Recent updates</h2>{newslist(news[:4],True)}{more("news.html","All updates")}</aside>'
# Two complementary visual forms: an invention register and fellowship chronology.
patent_icon='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 3h9l5 5v13H5zM14 3v5h5M8 11h8m-8 3h8m-8 3h4"/></svg>'
def patent_entry(p):
 granted=p.get('india_grant_number')
 status=('India · Granted' if granted else 'India · Filed')
 note=('India '+e(granted)+' · US '+e(p['us_grant_number']) if p.get('us_grant_number') else ('Patent no. '+e(granted)+' · US application filed' if granted else 'US application also filed'))
 if p.get('us_grant_number'): status='India &amp; US · Granted'
 return f'<li class="invention-entry"><span class="invention-symbol">{patent_icon}</span><div class="invention-body"><h3>{e(p.get("short_title",p["title"]))}</h3><p>{note}</p></div><span class="patent-status">{status}</span></li>'
patent_items=''.join(patent_entry(p) for p in patents)
patent_panel=f'<section class="distinction-panel" id="innovation"><h2>{ui_icon("patent")}Patents &amp; applications</h2><ul class="invention-register">{patent_items}</ul>{more("publications.html#patents","Full patent records")}</section>'
def honor_entry(x):
 years=re.findall(r'\b\d{4}\b',x['date'])
 dates='–'.join(dict.fromkeys(years)) if years else x['date']
 return f'<li class="fellowship-entry"><span class="fellowship-year" title="{e(x["date"])}">{e(dates)}</span><div class="fellowship-body"><h3>{e(x["title"])}</h3><p>{e(x["organization"])}</p></div></li>'
honor_items=''.join(honor_entry(x) for x in sorted(honors[:profile['selected_honors']],key=lambda x: re.search(r'\b\d{4}\b',x['date']).group() if re.search(r'\b\d{4}\b',x['date']) else '',reverse=True))
recognition=f'<section class="distinction-panel" id="selected-honors"><h2>{ui_icon("honors")}Honors &amp; fellowships</h2><ul class="fellowship-timeline">{honor_items}</ul>{more("activities.html#awards","All honors")}</section>' 
legacy=[('patents','publications.html#patents','Patents'),('publications','publications.html','Publications'),('teaching','teaching.html','Teaching'),('presentation','activities.html#talks','Presentations'),('talks','activities.html#talks','Talks'),('awards','activities.html#awards','Awards'),('volunteer','activities.html#volunteer','Academic activities'),('peer-review','activities.html#peer-review','Peer review'),('review','activities.html#peer-review','Reviewing')]
legacy_html='<nav class="archive-links" aria-label="Academic record links">'+''.join(f'<span id="{i}">{link(url,label)}</span>' for i,url,label in legacy)+'</nav>'
selected=[P[key] for key in profile['selected_publications']]
pub_preview='<div class="selected-grid">'+''.join(publication(p,True) for p in selected)+'</div>'+more('publications.html','All publications')
body='<div class="home-opening">'+hero+news_panel+'</div><div class="highlights-grid">'+patent_panel+recognition+'</div>'+section('Research directions',research_preview,'research')+section('Selected publications',pub_preview,'selected-publications')+section('Contact',f'<div class="contact-block"><address>{"<br>".join(e(x) for x in profile["address"])}</address><div class="contact-links">{full_contact}</div></div>{legacy_html}','contact')
render('index.html',profile['name']+' | AI and Cybersecurity Research',profile['description'],body)
body=pagehead('Research','I work on problems in cybersecurity that involve learning from data, understanding adversary behavior and assessing the security of AI and computing systems.')
for i,r in enumerate(research):
 related=''.join(publication(P[k],True) for k in sorted(r['publications'],key=lambda k:P[k]['year'],reverse=True))
 body+=f'<section class="research-feature theme-{i+1}" id="{e(r["id"])}"><div class="research-feature-intro natural-research"><div class="research-theme-icon">{motif(i)}</div><div><h2>{e(r["title"])}</h2><p>{e(r["description"])}</p></div></div><div class="related-grid research-papers">{related}</div></section>'
render('research.html','Research | '+profile['name'],'Research and related publications in AI and cybersecurity.',body)
body=pagehead('Publications','Papers, preprints, book chapters and patents.')
patent_section=section('Patents and patent applications','<div class="patent-record-grid compact-patents">'+''.join(f'<article class="patent-record"><h3>{e(p["title"])}</h3><p>{p["details_html"]}</p></article>' for p in patents)+'</div>','patents')
def pub_kind(p):
 if p['category']=='Book Chapters':return 'chapter'
 if p['status']=='preprint':return 'preprint'
 if p['category']=='Journals / Transactions':return 'journal'
 return 'conference'
filters=[('all','All'),('journal','Journals'),('conference','Conferences'),('preprint','Preprints'),('chapter','Book chapters')]
filter_html='<div class="publication-controls" id="publication-controls" hidden><div class="filter-buttons" role="group" aria-label="Publication type">'+''.join(f'<button type="button" class="filter-button" data-kind="{k}" aria-pressed="{str(k=="all").lower()}">{t}</button>' for k,t in filters)+'</div><div class="search-controls"><label>Search publications<input id="pub-search" type="search" placeholder="Title, author, venue…" autocomplete="off"></label><label>Year<select id="pub-year"><option value="all">All years</option>'+''.join(f'<option value="{e(y)}">{e(y)}</option>' for y in sorted({p['year'] for p in publications},reverse=True))+'</select></label></div><p id="pub-count" class="result-count" role="status" aria-live="polite"></p></div>'
entries=''.join(publication(p).replace('<article class="publication"',f'<article class="publication" data-kind="{pub_kind(p)}" data-year="{e(p["year"])}"',1) for p in sorted(publications,key=lambda p:(p['year'],p['status']!='preprint'),reverse=True))
body+=patent_section+'<section class="section" id="papers"><h2>Publication list</h2>'+filter_html+'<div class="unified-publications" id="publication-list">'+entries+'</div><p id="pub-empty" hidden>No matching publications. Try a different search or filter.</p><div class="more-publications"><button type="button" id="pub-more" hidden>Show more publications</button></div></section>'
# Keep old category fragment URLs functional without separate category sections.
body+='<div hidden aria-hidden="true">'+''.join(f'<span id="{i}"></span>' for i in ['journals','conferences','preprints','chapters'])+'</div>'
render('publications.html','Publications | '+profile['name'],'Complete publication record, citations, research resources and patents.',body)
body=pagehead('Teaching','Courses I have taught, teaching assistantships and training sessions.')
body+='<div class="teaching-grid">'+''.join(record_panel({'Instructor':'Courses taught','Teaching Assistant':'Teaching assistantships','Training':'Training and outreach'}.get(t['title'],t['title']),rows(t['records']),t['title'].lower().replace(' ','-')) for t in teaching)+'</div>'
render('teaching.html','Teaching | '+profile['name'],'Teaching experience, assistantships and training.',body)
body=pagehead('Academic activities','Honors, academic service, research presentations and community engagement.')+'<nav class="section-nav" aria-label="Activity categories">'+''.join(link('#'+i,t) for i,t in [('awards','Honors'),('peer-review','Peer review'),('talks','Talks'),('volunteer','Organization & outreach')])+'</nav>'
body+='<div class="activity-grid">'+record_panel('Honors and fellowships',honorlist(honors),'awards')+record_panel('Academic service and peer review',simple_records(service),'peer-review')+record_panel('Talks and presentations',rows(talks),'talks')+record_panel('Academic organization and outreach',simple_records(activities),'volunteer')+'</div>'
render('activities.html','Academic Activities | '+profile['name'],'Honors, fellowships, peer review, talks and academic events.',body)
body=pagehead('Updates','Research and academic milestones.')
for year in sorted({n['date'][:4] for n in news},reverse=True): body+=section(year,newslist([n for n in news if n['date'].startswith(year)]),'year-'+year)
render('news.html','Updates | '+profile['name'],'Archive of research, academic appointments and other announcements.',body)
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{e(site+"/"+("" if url=="index.html" else url))}</loc></url>\n' for _,url in pages)+'</urlset>\n')
write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {site}/sitemap.xml\n')
print(f'Generated {len(pages)} static pages, {len(publications)} publication records and {len(news)} announcements.')
