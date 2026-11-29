# Per-sale pages and character pages. exec'd from build_site.py (shares its globals).
EXTRA_URLS=[]
CHARS=[('Batman',r'\bBatman\b'),('Superman',r'\bSuperman\b'),('Spider-Man',r'Spider-Man|\bSpidey\b'),('X-Men',r'\bX-Men\b'),
 ('Wolverine',r'\bWolverine\b'),('Teenage Mutant Ninja Turtles',r'Teenage Mutant Ninja Turtles'),('Ghost Rider',r'Ghost Rider'),
 ('Uncle Scrooge',r'Uncle Scrooge'),('Green Lantern',r'Green Lantern'),('Doctor Strange',r'\bDr\. Strange\b'),('The Punisher',r'Punisher'),
 ('Sabretooth',r'Sabretooth'),('Silver Surfer',r'Silver Surfer'),('John Constantine',r'Constantine'),('Deathlok',r'Deathlok')]
CH={}
PUB=json.load(open(f'{R}/data/published.json')) if os.path.exists(f'{R}/data/published.json') else {}
for n,rx in CHARS:
  m=sorted([r for r in S if re.search(rx,r['title'])],key=lambda r:-r['price'])
  if len(m)>=2: CH[n]=m
# Series pages: series = the title text before " #" (exact match, so Annuals and spin-offs stay separate); 2+ sales to get a page.
def series_of(t):
  m=re.match(r'^(.+?) #\d',t); return m.group(1).strip() if m else None
SER={}
for r in S:
  sn=series_of(r['title'])
  if sn: SER.setdefault(sn,[]).append(r)
for r in S:  # titles with no issue number that start with a known series name, e.g. "Batman: The Dark Knight Returns (Joker's death) ..."
  if not series_of(r['title']):
    for sn in sorted(SER,key=len,reverse=True):
      if r['title'].startswith(sn+' ('): SER[sn].append(r); break
SER={n:sorted(m,key=lambda r:-r['price']) for n,m in SER.items() if len(m)>=2}
def series_name(t):
  sn=series_of(t)
  if sn: return sn
  for n in sorted(SER,key=len,reverse=True):
    if t.startswith(n+' ('): return n
def rowlist(rows,p):
  return '<ol class="salelist">'+''.join(f'<li><a href="{p}sales/{r["slug"]}/"><span class="sp">{money(r["price"])}</span><span class="st"><b>{e(r["title"])}</b><span class="meta">{e(r["credit"])} · {e(r["publisher"])}, {r["year"]} · {e(r["auction_house"])}, {fdate(r["sale_date"])}</span></span></a></li>' for r in rows)+'</ol>'
def ld(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False).replace('</','<\\/')+'</script>'
for r in S:
  p='../../'; lot=r.get('image_credit') or r['source']
  same=[x for x in sorted(by[r['artist']],key=lambda x:-x['price']) if x is not r]
  sim=same[:5]
  if len(sim)<3:
    others=sorted([x for x in S if x is not r and x not in sim],key=lambda x:abs(math.log(x['price']/r['price'])))
    sim+=others[:4-len(sim)]
  simlabel='More by '+e(r['artist']) if same and len(sim)==len(same[:5]) else ('More by '+e(r['artist'])+' &amp; similar prices' if same else 'Sales at similar prices')
  if r.get('image'):
    img=f'<figure class="saleimg"><a href="{e(lot)}"><img src="{p}{r["image"]}" alt="{e(r["credit"]+", "+r["title"])} original art"></a><figcaption>Image: <a href="{e(lot)}">{icred(r)}</a></figcaption></figure>'
  else: img=f'<div class="saleimg noimg"><span>{e(r["page_type"])}</span><small>No image on file</small></div>'
  chs=[n for n in CH if r in CH[n]]
  chh=('<p class="meta">Characters: '+' · '.join(f'<a href="{p}characters/{slug(n)}/">{e(n)}</a>' for n in chs)+'</p>') if chs else ''
  sn=series_name(r['title'])
  if sn in SER: chh=f'<p class="meta">Series: <a href="{p}series/{slug(sn)}/">{e(sn)}</a> ({len(SER[sn])} sales)</p>'+chh
  approx='<p class="meta">Sale date is approximate; see <a href="'+p+'about/">methodology</a>.</p>' if r.get('date_approx') else ''
  links=f'<a class="btn" href="{e(r["source"])}">Source: {e(r["source_name"])} →</a>'
  if r.get('image_credit') and r['image_credit']!=r['source']: links=f'<a class="btn" href="{e(r["image_credit"])}">View the original lot →</a>'+links
  pb=PUB.get(r['slug']); pubh=''
  if pb:
    iscov=r['page_type']=='Cover'
    ip=pb.get('interior_image') if not iscov else None  # only set when the printed page is verified
    if iscov or ip:
      src=pb['image'] if iscov else ip
      th=f'<img src="{p}{src}" alt="Published {"cover" if iscov else "page"} of {e(pb["issue"])}" loading="lazy" width="72">' if src else '<span class="pubnoimg">No cover scan</span>'
      lab='Published version'
    else:
      th=f'<img class="pubsm" src="{p}{pb["image"]}" alt="Cover of {e(pb["issue"])}, the issue this {e(r["page_type"].lower())} appeared in" loading="lazy" width="44">' if pb.get('image') else ''
      lab=f'Appeared in · issue cover shown, not this {e(r["page_type"].lower())}'
    pubh=f'<a class="pubv" href="{e(pb["gcd_url"])}" rel="noopener">{th}<span><small>{lab}</small><b>{e(pb["issue"])}</b>{("<em>"+e(pb["pub_date"])+"</em>") if pb.get("pub_date") else ""}<u>View issue on Grand Comics Database →</u></span></a>'
  prior=sorted(r.get('prior_sales') or [],key=lambda x:x['sale_date'],reverse=True)
  priorh=''
  if prior:
    def _chg(a,b):
      c=(b-a)/a*100; cls='up' if c>=0 else 'down'; sign='+' if c>=0 else '-'
      return f'<span class="chg {cls}" title="Change from this sale to the {fdate(r["sale_date"])} sale">{sign}{abs(c):,.0f}%</span>'
    li=''.join(f'''<li><a class="pslot" href="{e(x.get('lot_url') or x['source'])}" rel="noopener"><span class="pdate">{fdate(x['sale_date'])}{" (approx.)" if x.get('date_approx') else ""}</span><span class="phouse">{e(x['auction_house'])}{(" · "+e(x['auction'])) if x.get('auction') else ""}</span><span class="pprice">{money(x['price'])}</span>{_chg(x['price'],r['price'])}<u>View lot →</u></a></li>''' for x in prior)
    srcs=sorted(set(x['source_name'] for x in prior if x.get('source_name')))
    priorh=f'''<div class="soldbefore"><h2>Sold before</h2><ul>{li}</ul><p class="meta">Prices include buyer's premium, as reported{(" by "+", ".join(e(s) for s in srcs)) if srcs else ""} and checked against the lot page. % change is to this {fdate(r["sale_date"])} sale.</p></div>'''
  b=f'''<section><div class="wrap"><div class="crumbs"><a href="../">← All sales</a></div>
<div class="sale">{img}<div class="saleinfo"><span class="tag2">{e(r["page_type"])}</span><h1>{e(r["title"])}</h1>
<div class="bigprice">{money(r["price"])}</div>
{sharex(r)}
<dl class="facts"><dt>Artist</dt><dd><a href="{p}artists/{slug(r["artist"])}/">{e(r["credit"])}</a></dd><dt>Publisher</dt><dd>{e(r["publisher"])}, {r["year"]}</dd><dt>Sold</dt><dd>{fdate(r["sale_date"])}</dd><dt>Auction house</dt><dd>{e(r["auction_house"])}{(" · "+e(r["auction"])) if r.get("auction") else ""}</dd></dl>{priorh}
{chh}{pubh}<div class="lotlinks">{links}</div>{approx}<p class="meta">Price as reported by the source (generally including buyer's premium).</p></div></div>
{sponsor(p)}<h2 class=sub>{simlabel}</h2>{rowlist(sim,p)}</div></section>'''
  t=f'{r["title"]} Original Art Price | {r["artist"]}'
  d=f'{r["credit"]}\'s {r["title"]} ({r["publisher"]}, {r["year"]}) original {r["page_type"].lower()} art sold for {money(r["price"])} at {r["auction_house"]} on {fdate(r["sale_date"])}. Sourced price, lot link and similar sales.'
  og='img/og/default.png'
  if r.get('image'): og=ogimg('s-'+r['slug'][:60]+'-'+str(r['id']),r['image'],e(r['title'][:60]),e(r['credit']),'SOLD',money(r['price']),f"{e(r['auction_house'])}, {fdate(r['sale_date'])}")
  sch={'@context':'https://schema.org','@type':'VisualArtwork','name':r['title'],'artform':'Original comic art','artworkSurface':'Paper','creator':{'@type':'Person','name':r['artist']},'dateCreated':str(r['year']),'publisher':{'@type':'Organization','name':r['publisher']},'url':f'https://comicartindex.com/sales/{r["slug"]}/'}
  if r.get('image'): sch['image']='https://comicartindex.com/'+r['image']
  bc={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'All sales','item':'https://comicartindex.com/sales/'},{'@type':'ListItem','position':2,'name':r['title']}]}
  w(f'sales/{r["slug"]}/index.html',page(t,d,b,2,'All sales',og=og,url=f'sales/{r["slug"]}/',head=ld(sch)+ld(bc),ogtype='article'))
  EXTRA_URLS.append(f'sales/{r["slug"]}/')
cl=''.join(f'<a class="atile" href="{slug(n)}/"><h3>{e(n)}</h3><div class="meta">{len(m)} sales · top {money(m[0]["price"])}</div></a>' for n,m in sorted(CH.items(),key=lambda x:-x[1][0]['price']))
w('characters/index.html',page('Original Comic Art Prices by Character | Comic Art Index',f'Prime Era (1985–1995) original comic art sale prices for {len(CH)} characters, including Batman, Spider-Man, X-Men and the Teenage Mutant Ninja Turtles.',f'<section><div class="wrap"><div class="sh"><h1>Characters:</h1><span class="rule"></span></div><p class="meta">Characters named in the titles of sales in the index, with at least two sales each.</p><div class="grid g3">{cl}</div></div></section>',1,'Characters',url='characters/'))
EXTRA_URLS.append('characters/')
for n,m in CH.items():
  p='../../'
  b=f'''<section><div class="wrap"><div class="crumbs"><a href="../">← All characters</a></div><div class="sh"><h1>{e(n)}</h1><span class="rule"></span></div>
<p class="meta">Prime Era original art sales whose title names {e(n)}, highest price first.</p>
<div class="stats s4"><div><b>{len(m)}</b>sales tracked</div><div><b>{money(m[-1]["price"])}</b>lowest</div><div><b>{money(m[0]["price"])}</b>highest</div><div><b>{money(sum(r["price"] for r in m))}</b>total</div></div>
{sponsor(p)}<h2 class=sub>Sales by price</h2>{rowlist(m,p)}</div></section>'''
  ti=[r for r in m if r.get('image')]
  og=ogimg('c-'+slug(n),ti[0]['image'],e(n),'Original comic art prices',f'{len(m)} SALES',money(m[-1]['price'])+'–'+money(m[0]['price']),e(ti[0]['title'][:60])) if ti else 'img/og/default.png'
  w(f'characters/{slug(n)}/index.html',page(f'{n} Original Comic Art Prices (1985–1995) | Comic Art Index',f'{n} original comic art prices: {len(m)} verified Prime Era auction sales from {money(m[-1]["price"])} to {money(m[0]["price"])}, with links to each sale.',b,2,'Characters',og=og,url=f'characters/{slug(n)}/'))
  EXTRA_URLS.append(f'characters/{slug(n)}/')
print('sales',len(S),'chars',{n:len(m) for n,m in CH.items()})
# Year pages: r['year'] is the year the art was created/published (shown as "Publisher, year").
import statistics
def rowlist_img(rows,p):
  o='<ol class="salelist">'
  for r in rows:
    th=f'<img class="sth" loading="lazy" src="{p}{r["image"]}" alt="{e(r["credit"]+", "+r["title"])} original art">' if r.get('image') else '<span class="sth noimg"></span>'
    o+=f'<li><a href="{p}sales/{r["slug"]}/">{th}<span class="sp">{money(r["price"])}</span><span class="st"><b>{e(r["title"])}</b><span class="meta">{e(r["credit"])} · {e(r["publisher"])} · {e(r["auction_house"])}, {fdate(r["sale_date"])}</span></span></a></li>'
  return o+'</ol>'
YR={}
for r in S:
  if 1985<=r['year']<=1995: YR.setdefault(r['year'],[]).append(r)
yl=''.join(f'<a class="atile" href="{y}/"><h3>{y}</h3><div class="meta">{len(m)} sale{"s" if len(m)>1 else ""} · top {money(max(x["price"] for x in m))}</div></a>' for y,m in sorted(YR.items()))
w('years/index.html',page('Original Comic Art Prices by Year (1985–1995) | Comic Art Index','Prime Era original comic art sale prices grouped by the year the art was made, 1985 to 1995, from verified public auction results.',f'<section><div class="wrap"><div class="sh"><h1>Years:</h1><span class="rule"></span></div><p class="meta">Sales grouped by the year the artwork was created or published (not the year it sold).</p><div class="grid g3">{yl}</div></div></section>',1,'Years',url='years/'))
EXTRA_URLS.append('years/')
for y,m in sorted(YR.items()):
  m=sorted(m,key=lambda r:-r['price']); p='../../'; tot=sum(r['price'] for r in m)
  arts_=sorted(set(r['artist'] for r in m))
  nav_=' · '.join(f'<a href="../{z}/">{z}</a>' if z!=y else f'<b>{z}</b>' for z in sorted(YR))
  b=f'''<section><div class="wrap"><div class="crumbs"><a href="../">← All years</a></div><div class="sh"><h1>{y} original art</h1><span class="rule"></span></div>
<p class="meta">Sales of original comic art created or published in {y}, highest price first. Sale dates vary.</p>
<div class="stats s4"><div><b>{len(m)}</b>sale{"s" if len(m)>1 else ""} tracked</div><div><b>{money(round(tot))}</b>total</div><div><b>{money(round(statistics.median(r["price"] for r in m)))}</b>median</div><div><b>{money(m[0]["price"])}</b>top price</div></div>
{sponsor(p)}<h2 class=sub>Sales by price</h2>{rowlist_img(m,p)}
<h2 class=sub>Artists from {y}</h2><div class="pills">{"".join(f'<a class="pill" href="{p}artists/{slug(a)}/">{e(a)}</a>' for a in arts_)}</div>
<p class="meta yrnav">Other years: {nav_}</p></div></section>'''
  ti=[r for r in m if r.get('image')]
  og=ogimg(f'y-{y}',ti[0]['image'],f'{y} original art','Prime Era comic art prices',f'{len(m)} SALES',money(m[-1]['price'])+'–'+money(m[0]['price']),e(ti[0]['title'][:60])) if ti else 'img/og/default.png'
  w(f'years/{y}/index.html',page(f'{y} Original Comic Art Prices | Comic Art Index',f'{y} original comic art prices: {len(m)} verified auction sales of art from {y}, from {money(m[-1]["price"])} to {money(m[0]["price"])}, median {money(round(statistics.median(r["price"] for r in m)))}. Links to every lot.',b,2,'Years',og=og,url=f'years/{y}/'))
  EXTRA_URLS.append(f'years/{y}/')
print('years',{y:len(m) for y,m in sorted(YR.items())})

DL=sorted(json.load(open(f'{R}/data/dealers.json')),key=lambda d:d['name'].lower())
fs=''.join('<a class="dfeat" href="../advertise/"><span>Featured dealer</span><b>Your gallery here — featured spot available</b><em>Learn more →</em></a>' for _ in range(3))
dl=''.join(f'<li class="dealer"><a href="{e(d["url"])}" rel="nofollow noopener" target="_blank"><b>{e(d["name"])}</b></a>{(" <span class=meta>· "+e(d["location"])+"</span>") if d.get("location") else ""}<p>{e(d["specialty"])}</p><span class="meta durl">{e(d["url"].split("//")[1].rstrip("/"))}</span></li>' for d in DL)
db=f'<section><div class="wrap"><div class="sh"><h1>Dealer Directory:</h1><span class="rule"></span></div><p class="meta">Dealers selling original comic art. Listings are free and in alphabetical order; we don\'t rank or endorse dealers. Descriptions come from each dealer\'s own site.</p><div class="dfeats">{fs}</div><ul class="dealers">{dl}</ul><p class="meta dnote">Dealer not listed? Email <a href="mailto:hello@comicartindex.com">hello@comicartindex.com</a></p></div></section>'
w('dealers/index.html',page('Original Comic Art Dealer Directory | Comic Art Index',f'{len(DL)} dealers selling original comic art, with what each one specializes in and a link to their site.',db,1,'Dealers',url='dealers/'))
EXTRA_URLS.append('dealers/')

# ---- Series pages ----
import statistics as _st
sl=''.join(f'<a class="atile" href="{slug(n)}/"><h3>{e(n)}</h3><div class="meta">{len(m)} sales · top {money(m[0]["price"])}</div></a>' for n,m in sorted(SER.items(),key=lambda x:(-len(x[1]),-x[1][0]['price'])))
w('series/index.html',page('Original Comic Art Prices by Series | Comic Art Index',f'Prime Era (1985–1995) original comic art sale prices grouped by comic series: {len(SER)} titles including The Uncanny X-Men, The Amazing Spider-Man and Batman: The Dark Knight Returns.',f'<section><div class="wrap"><div class="sh"><h1>Series:</h1><span class="rule"></span></div><p class="meta">Sales grouped by the comic title they come from, with at least two sales each. Annuals and spin-off titles are listed separately.</p><div class="grid g3">{sl}</div></div></section>',1,'Series',url='series/'))
EXTRA_URLS.append('series/')
for n,m in SER.items():
  p='../../'; tot=sum(r['price'] for r in m)
  iss=sorted(set(x.group(1) for x in (re.match(r'^.+? #(\d+)',r['title']) for r in m) if x),key=int)
  arts_=sorted(set(r['artist'] for r in m))
  yrs=sorted(set(r['year'] for r in m)); yr=str(yrs[0]) if len(yrs)==1 else f'{yrs[0]}–{yrs[-1]}'
  others=' · '.join(f'<a href="../{slug(z)}/">{e(z)}</a>' for z in sorted(SER) if z!=n)
  _iss=sorted([(num,v) for (sn2,num),v in ISSUES.items() if sn2==n],key=lambda x:(-len(x[1]['rows']),-x[1]['total']))
  issh=(f'<h2 class=sub>Issues, page by page</h2><div class="pills">' + ''.join(f'<a class="pill" href="{p}issues/{v["slug"]}/">{e(n)} #{num} ({len(v["rows"])} page{"s" if len(v["rows"])>1 else ""})</a>' for num,v in _iss) + '</div>') if _iss else ''
  b=f'''<section><div class="wrap"><div class="crumbs"><a href="../">← All series</a></div><div class="sh"><h1>{e(n)}</h1><span class="rule"></span></div>
<p class="meta">Original art sales from {e(n)} ({e(m[0]["publisher"])}, art from {yr}), highest price first. Issues: {", ".join("#"+i for i in iss)}.</p>
<div class="stats s4"><div><b>{len(m)}</b>sales tracked</div><div><b>{money(round(_st.median(r["price"] for r in m)))}</b>median</div><div><b>{money(m[0]["price"])}</b>highest</div><div><b>{money(round(tot))}</b>total</div></div>
{sponsor(p)}<h2 class=sub>Sales by price</h2>{rowlist_img(m,p)}
<h2 class=sub>Artists on {e(n)}</h2><div class="pills">{"".join(f'<a class="pill" href="{p}artists/{slug(a)}/">{e(a)}</a>' for a in arts_)}</div>
{issh}<p class="meta yrnav">Other series: {others}</p></div></section>'''
  ti=[r for r in m if r.get('image')]
  og=ogimg('sr-'+slug(n),ti[0]['image'],e(n),'Original comic art prices',f'{len(m)} SALES',money(m[-1]['price'])+'–'+money(m[0]['price']),e(ti[0]['title'][:60])) if ti else 'img/og/default.png'
  bc={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Series','item':'https://comicartindex.com/series/'},{'@type':'ListItem','position':2,'name':n}]}
  w(f'series/{slug(n)}/index.html',page(f'{n} Original Comic Art Prices | Comic Art Index',f'{n} original comic art prices: {len(m)} verified auction sales from {money(m[-1]["price"])} to {money(m[0]["price"])}, median {money(round(_st.median(r["price"] for r in m)))}. Links to every lot.',b,2,'Series',og=og,url=f'series/{slug(n)}/',head=ld(bc)))
  EXTRA_URLS.append(f'series/{slug(n)}/')
print('series',{n:len(m) for n,m in SER.items()})
