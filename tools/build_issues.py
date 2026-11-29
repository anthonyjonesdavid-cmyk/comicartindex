# Issue pages ("Page Reunion"): group tracked sales by (series, issue number) parsed from sale titles,
# and generate one page per issue in reading/page order, an /issues/ index, and the homepage spotlight
# section. exec'd from build_site.py (shares its globals) BEFORE the homepage is built, so the homepage
# section (ISSUES_HOME) and the issue data (ISSUES, ISSUE_URLS) come from this same step.
# Regeneration: this runs as part of the normal `python3 tools/build_site.py` build. Add a sale to
# data/sales.json and rebuild; any issue reaching 2+ tracked sales gets a page automatically, and every
# existing issue page, the index, the homepage section and the sitemap update on the same build.
# An issue page is generated for every (series, issue) with 2+ tracked sales, plus any issue listed in
# ISSUE_FEATURED (David's picks, followed page by page even with a single tracked sale).
import statistics as _ist
ISSUE_FEATURED={('The Uncanny X-Men','275')}  # David's first Page Reunion pick (Nov 27, 2026)
def _issue_of(t):
  m=re.match(r'^(.+?) #(\d+)',t)
  return (m.group(1).strip(),m.group(2)) if m else None
def _pagekey(r):
  # Page order: cover first, then by page number parsed from the title, then unnumbered
  # splashes/spreads, then anything else (complete stories etc.). Price breaks ties, high first.
  t=r['title']
  if r['page_type']=='Cover': return (0,0,-r['price'])
  m=re.search(r'Pages?\s+(\d+)',t)
  if m: return (1,int(m.group(1)),-r['price'])
  m=re.search(r'(?:Spread|Splash)\s+(\d+)',t)
  if m: return (1,int(m.group(1)),-r['price'])
  if r['page_type'] in ('Splash page','Double-page spread'): return (2,0,-r['price'])
  return (3,0,-r['price'])
ISSUES={}
for r in S:
  k=_issue_of(r['title'])
  if k: ISSUES.setdefault(k,[]).append(r)
ISSUES={k:{'rows':sorted(v,key=_pagekey),'slug':slug(k[0])+'-'+k[1],
           'total':sum(x['price'] for x in v),'top':max(x['price'] for x in v)}
        for k,v in ISSUES.items() if len(v)>=2 or k in ISSUE_FEATURED}
ISSUE_URLS=[]
def _ild(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False).replace('</','<\\/')+'</script>'
# Homepage spotlight: multi-page issues only (2+ tracked pages), ranked by combined total.
_spot=sorted([(k,v) for k,v in ISSUES.items() if len(v['rows'])>=2],key=lambda x:-x[1]['total'])[:6]
ISSUES_HOME=f'''<section><div class="wrap">{sh("Issues coming back together:","issues/","All issues")}<p class="meta">Whole issues, reassembled page by page from tracked auction sales. When pages from the same issue surface at auction, they gather here in reading order, with a running combined total.</p><div class="grid g3">{"".join(f'<a class="atile" href="issues/{v["slug"]}/"><h3>{e(k[0])} #{k[1]}</h3><div class="meta">{len(v["rows"])} pages tracked · {money(round(v["total"]))} combined</div></a>' for k,v in _spot)}</div></div></section>'''
# /issues/ index
_il=''.join(f'<a class="atile" href="{v["slug"]}/"><h3>{e(k[0])} #{k[1]}</h3><div class="meta">{len(v["rows"])} page{"s" if len(v["rows"])>1 else ""} tracked · {money(round(v["total"]))} combined · top page {money(v["top"])}</div></a>' for k,v in sorted(ISSUES.items(),key=lambda x:(-len(x[1]['rows']),-x[1]['total'])))
w('issues/index.html',page('Original Comic Art by Issue | Comic Art Index','Prime Era (1985–1995) original comic art sales gathered issue by issue: every tracked page from the same comic, in page order, with a combined total.',f'<section><div class="wrap"><div class="sh"><h1>Issues:</h1><span class="rule"></span></div><p class="meta">Issues with at least two tracked page sales, gathered page by page in reading order. The Uncanny X-Men #275 is also here with a single tracked page — the first issue we are following as its pages surface. These pages collect the verified public sales in the index for each issue; they are a partial record, not every page of the issue and not every page that has ever sold.</p><div class="grid g3">{_il}</div></div></section>',1,'Issues',url='issues/'))
ISSUE_URLS.append('issues/')
for (sn,num),v in ISSUES.items():
  rows=v['rows']; p='../../'; tot=v['total']
  yrs=sorted(set(r['year'] for r in rows)); yr=str(yrs[0]) if len(yrs)==1 else f'{yrs[0]}–{yrs[-1]}'
  feat='<p class="meta">This is the first issue we are following page by page: as more of its pages surface at auction and are verified, they will gather here.</p>' if (sn,num) in ISSUE_FEATURED and len(rows)<2 else ''
  others=' · '.join(f'<a href="../{o["slug"]}/">{e(ok[0])} #{ok[1]}</a>' for ok,o in sorted(ISSUES.items(),key=lambda x:(-len(x[1]['rows']),-x[1]['total'])) if ok!=(sn,num))
  b=f'''<section><div class="wrap"><div class="crumbs"><a href="../">← All issues</a></div><div class="sh"><h1>{e(sn)} #{num}</h1><span class="rule"></span></div>
<p class="meta">Original art pages from {e(sn)} #{num} ({e(rows[0]["publisher"])}, art from {yr}) tracked in the index, in page order. These are the verified public auction sales we have recorded for this issue — a partial record, not every page of the issue, and not necessarily every page that has ever sold.</p>{feat}
<div class="stats s4"><div><b>{len(rows)}</b>page{"s" if len(rows)>1 else ""} tracked</div><div><b>{money(round(tot))}</b>combined total</div><div><b>{money(v["top"])}</b>highest page</div><div><b>{money(round(_ist.median(r["price"] for r in rows)))}</b>median page</div></div>
{sponsor(p)}<h2 class=sub>Pages, in order</h2><div class="grid g4">{"".join(card(r,p) for r in rows)}</div>
<p class="meta">More from this series: <a href="{p}series/{slug(sn)}/">{e(sn)}</a></p>
<p class="meta yrnav">Other issues: {others}</p></div></section>'''
  ti=[r for r in sorted(rows,key=lambda r:-r['price']) if r.get('image')]
  og=ogimg('is-'+v['slug'],ti[0]['image'],f'{e(sn)} #{num}','Original comic art, page by page',f'{len(rows)} PAGE'+('S' if len(rows)>1 else ''),money(round(tot))+' COMBINED',e(ti[0]['title'][:60])) if ti else 'img/og/default.png'
  bc={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Issues','item':'https://comicartindex.com/issues/'},{'@type':'ListItem','position':2,'name':f'{sn} #{num}'}]}
  w(f'issues/{v["slug"]}/index.html',page(f'{sn} #{num} Original Art Prices, Page by Page | Comic Art Index',f'{sn} #{num} original comic art prices: {len(rows)} tracked page{"s" if len(rows)>1 else ""} from this issue sold for {money(round(tot))} combined, top page {money(v["top"])}. Each page links to its sale.',b,2,'Issues',og=og,url=f'issues/{v["slug"]}/',head=_ild(bc)))
  ISSUE_URLS.append(f'issues/{v["slug"]}/')
print('issues',{f'{k[0]} #{k[1]}':len(v['rows']) for k,v in ISSUES.items()})
