#!/usr/bin/env python3
"""Generate GitHub-safe animated SVG profile cards. No JavaScript is emitted."""
from __future__ import annotations
import os, json, math, random, re, html, base64, urllib.request, urllib.error, datetime
from pathlib import Path
from collections import Counter
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / 'profile'
OUT = PROFILE / 'cards'
CONFIG = json.loads((PROFILE / 'config.json').read_text(encoding='utf-8'))
ICONS = json.loads((PROFILE / 'icons.json').read_text(encoding='utf-8'))
USER = CONFIG['username']
STATIC = os.getenv('STATIC', '0') == '1'
TOKEN = os.getenv('GITHUB_TOKEN', '')
random.seed(454)
W, HALF = 1280, 630
BG, BORDER, FG, MUTED = '#0F1012', '#26292E', '#F3EEE6', '#A29C94'
ORANGE, BUTTER, SAGE, BLUSH = '#FF8A3D', '#FFD45C', '#8FD694', '#FF9EB1'
HEAT = ['#1C1E22','#2E4429','#4C7A38','#8FD694','#FFD45C','#FF8A3D']
FONT_GROTESK = ''
FONT_GROTESK_500 = ''
FONT_GROTESK_800 = ''
FONT_MONO = ''
FONT_RAW = {}
FONT_METRICS = {}


def esc(v): return html.escape(str(v), quote=True)
def measure_hmtx(value, size, weight=500, family='g'):
    key = ('m' if family == 'm' else f'g{weight if weight in (500,700,800) else 700}')
    font = FONT_METRICS.get(key)
    if not font: return None
    cmap = font.getBestCmap(); hmtx = font['hmtx'].metrics; total = 0
    for char in str(value):
        glyph = cmap.get(ord(char))
        if glyph and glyph in hmtx: total += hmtx[glyph][0]
    return round(total / font['head'].unitsPerEm * size, 2)

def text(x,y,s,size=20,fill=FG,weight=500,family='g',anchor='start',extra=''):
    fam = 'Bricolage, sans-serif' if family == 'g' else 'Fragment, monospace'
    measured = measure_hmtx(s,size,weight,family)
    length = f' textLength="{measured}" lengthAdjust="spacingAndGlyphs"' if measured else ''
    return f'<text x="{x}" y="{y}" fill="{fill}" font-family="{fam}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{length} {extra}>{esc(s)}</text>'
def rect(x,y,w,h,fill='none',rx=0,stroke='none',sw=1,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def circle(x,y,r,fill,stroke='none',sw=1,extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def card_start(w,h,title=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><defs>
    <linearGradient id="bg" x2="1" y2="1"><stop stop-color="#15171A"/><stop offset="1" stop-color="#0B0C0E"/></linearGradient>
    <linearGradient id="gold" x2="1" y2="1"><stop stop-color="#FFF0A8"/><stop offset=".5" stop-color="#D9A832"/><stop offset="1" stop-color="#8B5A1B"/></linearGradient>
    <linearGradient id="ball" x2=".8" y2="1"><stop stop-color="#FFFFFF"/><stop offset=".55" stop-color="#DED6C9"/><stop offset="1" stop-color="#A79C8D"/></linearGradient>
    <linearGradient id="shine"><stop stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".28"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
    <filter id="shadow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur in="SourceAlpha" stdDeviation="5"/><feOffset dy="5"/><feComponentTransfer><feFuncA type="linear" slope=".45"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <clipPath id="clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18"/></clipPath>
    <style><![CDATA[@font-face{{font-family:Bricolage;src:url(data:font/woff2;base64,__GROTESK_500__) format('woff2');font-weight:500}}@font-face{{font-family:Bricolage;src:url(data:font/woff2;base64,__GROTESK__) format('woff2');font-weight:700}}@font-face{{font-family:Bricolage;src:url(data:font/woff2;base64,__GROTESK_800__) format('woff2');font-weight:800}}@font-face{{font-family:Fragment;src:url(data:font/woff2;base64,__MONO__) format('woff2');font-weight:400}}*{{box-sizing:border-box}}.card{{fill:url(#bg);stroke:{BORDER};stroke-width:2}}.muted{{fill:{MUTED}}}@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-8px)}}}}@keyframes spin{{to{{transform:rotate(360deg)}}}}@keyframes pulse{{0%,100%{{opacity:.5}}50%{{opacity:1}}}}@keyframes sweep{{0%{{transform:translateX(-150%)}}100%{{transform:translateX(150%)}}}}@keyframes type{{0%,8%{{width:0}}45%,70%{{width:100%}}95%,100%{{width:0}}}}@keyframes roleCycle{{0%,18%{{opacity:1}}22%,100%{{opacity:0}}}}@keyframes blink{{50%{{opacity:0}}}}@keyframes pop{{0%{{transform:scale(.1);opacity:0}}65%{{transform:scale(1.12);opacity:1}}100%{{transform:scale(1)}}}}@keyframes drift{{0%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}100%{{transform:translateY(0)}}}}@keyframes reveal{{0%{{opacity:0;transform:translateY(18px)}}100%{{opacity:1;transform:translateY(0)}}}}@keyframes blockDrop{{0%,4%{{opacity:0;transform:translateY(-38px) scale(.7)}}15%,72%{{opacity:1;transform:translateY(0) scale(1)}}86%,100%{{opacity:0;transform:translateY(0) scale(1.35)}}}}@keyframes chatLoop{{0%,3%{{opacity:0;transform:translateY(14px)}}9%,72%{{opacity:1;transform:translateY(0)}}82%,100%{{opacity:0;transform:translateY(-6px)}}}}@keyframes flip{{0%,45%{{transform:rotateY(0)}}55%,100%{{transform:rotateY(180deg)}}}}@keyframes tile{{0%,8%{{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}}24%,54%{{transform:translate(0,0) rotate(0);opacity:.92}}68%{{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}}100%{{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}}}}@keyframes dash{{to{{stroke-dashoffset:-100}}}}@keyframes crane{{0%{{transform:translateX(0)}}100%{{transform:translateX(700px)}}}}@keyframes rise{{0%{{transform:scaleY(.05);opacity:.1}}100%{{transform:scaleY(1);opacity:1}}}}@keyframes shimmer{{0%{{transform:translateX(-140%)}}100%{{transform:translateX(140%)}}}}@media(prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}]]></style></defs><g clip-path="url(#clip)">{rect(0,0,w,h,'url(#bg)',18,BORDER,2)}'''
def card_end(): return '</g></svg>'
def header(x,y,label,sub=''):
    s = text(x,y,label,27,FG,800)
    if sub: s += text(x,y+25,sub,12,MUTED,400,'m')
    return s

def api_data():
    sample = {'sample':True,'followers':0,'following':0,'stars':0,'repos':0,'commits':0,'prs':0,'issues':0,'contributions':0,'currentStreak':0,'longestStreak':0,'totalDays':0,'weeks':[],'languages':[],'recent60':[],'createdAt':'','avatar':'','name':CONFIG['name'],'bio':'','achievements':[],'reposList':[],'contributedTo':0}
    if not TOKEN: return sample
    query = '''query($login:String!){user(login:$login){name bio avatarUrl createdAt followers{totalCount} following{totalCount} repositories(ownerAffiliations:OWNER,first:100,privacy:PUBLIC,orderBy:{field:UPDATED_AT,direction:DESC}){totalCount nodes{name description url stargazerCount primaryLanguage{name color} languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}} contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions totalRepositoriesWithContributedCommits contributionCalendar{totalContributions weeks{contributionDays{date contributionCount color}}}} pullRequests(first:1,states:MERGED){totalCount} issues(first:1){totalCount}}}'''
    payload=json.dumps({'query':query,'variables':{'login':USER}}).encode()
    req=urllib.request.Request('https://api.github.com/graphql',data=payload,headers={'Authorization':f'Bearer {TOKEN}','Content-Type':'application/json','User-Agent':'profile-card-renderer'})
    try:
        with urllib.request.urlopen(req,timeout=25) as r: raw=json.load(r)
        u=raw['data']['user']; c=u['contributionsCollection']; weeks=c['contributionCalendar']['weeks']; days=[d for wk in weeks for d in wk['contributionDays']]
        allrepos=u['repositories']['nodes']; langs=Counter()
        for repo in allrepos:
            for e in repo['languages']['edges']: langs[e['node']['name']]+=e['size']
        sample.update({'sample':False,'followers':u['followers']['totalCount'],'following':u['following']['totalCount'],'stars':sum(x['stargazerCount'] for x in allrepos),'repos':u['repositories']['totalCount'],'commits':c['totalCommitContributions'],'prs':c['totalPullRequestContributions'],'issues':c['totalIssueContributions'],'contributions':c['contributionCalendar']['totalContributions'],'weeks':weeks,'totalDays':len(days),'languages':langs.most_common(8),'recent60':days[-60:],'avatar':u['avatarUrl'],'name':u['name'] or CONFIG['name'],'bio':u['bio'] or '', 'createdAt':u['createdAt'],'contributedTo':c['totalRepositoriesWithContributedCommits'],'reposList':allrepos})
        # Calculate streaks from chronological contribution days.
        streak=best=run=0
        for d in days:
            if d['contributionCount']>0: run+=1; best=max(best,run)
            else: run=0
        sample['currentStreak']=run; sample['longestStreak']=best
        return sample
    except Exception as e:
        print(f'GitHub API unavailable; using labelled sample data: {e}')
        return sample

def font_assets(chars):
    global FONT_GROTESK, FONT_GROTESK_500, FONT_GROTESK_800, FONT_MONO, FONT_RAW, FONT_METRICS
    try:
        from fontTools.ttLib import TTFont
        from fontTools.subset import Options, Subsetter
        sources=[('g500','https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-500-normal.woff2'),('g700','https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-700-normal.woff2'),('g800','https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque@5.2.6/files/bricolage-grotesque-latin-800-normal.woff2'),('m','https://cdn.jsdelivr.net/npm/@fontsource/fragment-mono@5.2.6/files/fragment-mono-latin-400-normal.woff2')]
        out={}
        for kind,url in sources:
            if kind not in FONT_RAW:
                req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
                with urllib.request.urlopen(req,timeout=20) as r: FONT_RAW[kind]=r.read()
            f=TTFont(BytesIO(FONT_RAW[kind])); FONT_METRICS[kind]=f
            subset=TTFont(BytesIO(FONT_RAW[kind])); opts=Options(); opts.flavor='woff2'; opts.with_zopfli=False
            sub=Subsetter(options=opts); sub.populate(text=chars); sub.subset(subset)
            b=BytesIO(); subset.flavor='woff2'; subset.save(b); out[kind]=base64.b64encode(b.getvalue()).decode()
        FONT_GROTESK_500,FONT_GROTESK,FONT_GROTESK_800,FONT_MONO=out['g500'],out['g700'],out['g800'],out['m']
    except Exception as e:
        FONT_GROTESK=FONT_GROTESK_500=FONT_GROTESK_800=FONT_MONO=''
        FONT_RAW.setdefault('failed', True)
        if not FONT_RAW.get('warned'):
            print(f'Font subset unavailable; using system sans fallback: {e}')
            FONT_RAW['warned']=True

SIMPLE_ICON_SLUGS = {
    'sharepoint':'microsoftsharepoint','spfx':'microsoftsharepoint','react':'react','typescript':'typescript','javascript':'javascript',
    'node.js':'nodedotjs','express':'express','mongodb':'mongodb','firebase':'firebase','sql server':'microsoftsqlserver',
    'power automate':'microsoftpowerautomate','power apps':'powerapps','power bi':'powerbi','azure':'microsoftazure','dataverse':'dataverse',
    'html5':'html5','css3':'css3','tailwind':'tailwindcss','bootstrap':'bootstrap','vite':'vite','redux':'redux','git':'git','github':'github',
    'rest api':'swagger','c#':'csharp','.net':'dotnet','asp.net core':'dotnet','entity framework':'dotnet','python':'python','figma':'figma',
    'canva':'canva','three.js':'threedotjs','pnPjs':'microsoftsharepoint','m365':'microsoft365','graph api':'microsoftgraph','postman':'postman',
    'github':'github','linkedin':'linkedin','leetcode':'leetcode','codechef':'codechef','geeksforgeeks':'geeksforgeeks','hackerrank':'hackerrank'
}

def refresh_simple_icons():
    """Cache Simple Icons SVG path data locally so card rendering never needs runtime SVG files."""
    global ICONS
    changed=False
    network_unavailable=False
    for label,slug in SIMPLE_ICON_SLUGS.items():
        if network_unavailable: break
        key=label.lower()
        if key in ICONS and ICONS[key].get('path'): continue
        try:
            url=f'https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{slug}.svg'
            req=urllib.request.Request(url,headers={'User-Agent':'profile-card-renderer'})
            with urllib.request.urlopen(req,timeout=2) as r: source=r.read().decode('utf-8','ignore')
            path=re.search(r'<path[^>]*d="([^"]+)"',source)
            color=re.search(r'<svg[^>]*style="color:#([0-9a-fA-F]{6})"',source)
            if path:
                ICONS[key]={'path':path.group(1),'color':('#'+color.group(1)) if color else '#292929'}
                changed=True
        except Exception as error:
            if isinstance(error, urllib.error.URLError): network_unavailable=True
            continue
    if changed: (PROFILE/'icons.json').write_text(json.dumps(ICONS,indent=2),encoding='utf-8')

def logo(name,x,y,size=22,color=None):
    icon_data=ICONS.get(name.lower(),{})
    p=icon_data.get('path','')
    if not p: return circle(x+size/2,y+size/2,size/2,'#D8D0C4')+text(x+size/2,y+size*.72,name[:1].upper(),size*.6,'#252525',800,'g','middle')
    fill=color or icon_data.get('color','#242424')
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24"><path d="{esc(p)}" fill="{fill}"/></svg>'

def avatar_data(d):
    if not d.get('avatar'): return ''
    try:
        from PIL import Image
        req=urllib.request.Request(d['avatar']+'?s=320',headers={'User-Agent':'profile-render'})
        with urllib.request.urlopen(req,timeout=15) as r: im=Image.open(BytesIO(r.read())).convert('RGB')
        im.thumbnail((320,320)); b=BytesIO(); im.save(b,format='JPEG',quality=82)
        return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
    except Exception: return ''

def header_card(d):
    w,h=1280,450; s=card_start(w,h,'Gokul Gangadharan GitHub profile')
    s+= '<defs><clipPath id="av"><circle cx="190" cy="190" r="105"/></clipPath></defs>'
    s+=circle(190,190,127,'none',ORANGE,3,'stroke-dasharray="4 8"')+circle(190,190,119,'none',BUTTER,4,'stroke-dasharray="180 12"')
    s+=f'<circle cx="190" cy="190" r="112" fill="none" stroke="{SAGE}" stroke-width="5" stroke-dasharray="2 7" style="transform-origin:190px 190px;animation:spin 24s linear infinite"/>'
    for i in range(52):
        a=2*math.pi*i/52-math.pi/2; r1=140; r2=147+random.randint(0,15); col=HEAT[min(5,random.randint(0,5))]
        s+=f'<line x1="{190+math.cos(a)*r1:.1f}" y1="{190+math.sin(a)*r1:.1f}" x2="{190+math.cos(a)*r2:.1f}" y2="{190+math.sin(a)*r2:.1f}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
    s+=circle(190,190,107,'#24272A',BORDER,2)
    av=avatar_data(d)
    if av:
        s+=f'<image x="85" y="85" width="210" height="210" xlink:href="{av}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
        # Mosaic overlay: 450 tiles sampled as coloured translucent squares, animated to assemble.
        from PIL import Image
        try:
            im=Image.open(BytesIO(base64.b64decode(av.split(',')[1]))).convert('RGB').resize((21,21))
            for yy in range(21):
                for xx in range(21):
                    c=im.getpixel((xx,yy)); col='#%02x%02x%02x'%c; dx=random.randint(-240,240); dy=random.randint(-240,240); rr=random.randint(-160,160)
                    delay=random.random()*1.8
                    s+=f'<rect x="{85+xx*10}" y="{85+yy*10}" width="10.5" height="10.5" fill="{col}" style="--dx:{dx}px;--dy:{dy}px;--r:{rr}deg;animation:tile 14s {delay:.2f}s infinite" opacity=".88"/>'
            s+=f'<circle cx="190" cy="190" r="105" fill="none" stroke="{ORANGE}" stroke-width="1.5" opacity=".6"/><rect x="85" y="85" width="210" height="210" fill="url(#shine)" clip-path="url(#av)" style="animation:shimmer 3.8s 2s infinite"/>'
        except Exception: pass
    else:
        s+=circle(190,190,103,'#303338')+text(190,215,'GG',66,FG,800,'g','middle')
        s+=text(190,324,'AVATAR FALLBACK',10,MUTED,500,'m','middle')
    s+=f'<path d="M78 190a112 112 0 0 1 224 0" fill="none" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="80 400" style="transform-origin:190px 190px;animation:spin 5s linear infinite"/>'
    # orbit logos
    orbit=['react','typescript','javascript','github','python','nodejs','html5','css3']
    for i,n in enumerate(orbit):
        a=2*math.pi*i/8; x=190+math.cos(a)*170-13; y=190+math.sin(a)*170-13
        s+=circle(x+13,y+13,15,'#E9E1D5',BORDER,1, 'filter="url(#shadow)"')+logo(n,x+3,y+3,20)
    s+=circle(271,272,12,SAGE,BG,3)+circle(271,272,4,BG)
    if d['sample']: s+=rect(240,292,92,18,'#30251C',9)+text(286,305,'SAMPLE DATA',8,ORANGE,700,'m','middle')
    s+=text(420,65,'~/github $ whoami',15,SAGE,400,'m')
    s+=text(420,145,d['name'],68,FG,800)
    for ri,role in enumerate(CONFIG['roles'][:4]):
        s+=f'<text x="420" y="195" fill="{ORANGE}" font-family="Fragment,monospace" font-size="19" style="animation:roleCycle 8s {ri*2}s infinite">{esc(role)}</text>'
    s+=f'<rect x="420" y="176" width="8" height="25" fill="{ORANGE}" style="animation:blink .8s steps(2) infinite"/>'
    s+=text(420,240,'⌖  '+CONFIG['location'],17,MUTED,500)
    s+=text(420,278,'▤  '+CONFIG['college']+'  ·  '+CONFIG['study_years'],15,MUTED,500)
    s+=text(420,312,'↗  Learning: '+', '.join(CONFIG['learning']),15,MUTED,500)
    stats=[('FOLLOWERS',d['followers'],ORANGE),('STARS',d['stars'],BUTTER),('REPOS',d['repos'],SAGE),('YEAR CONTRIBUTIONS',d['contributions'],BLUSH)]
    for i,(lab,val,col) in enumerate(stats):
        x=420+i*195; s+=text(x,372,lab,10,MUTED,500,'m')+text(x,408,f'{val:,}',28,col,800)
    s+=text(420,438,'github.com/'+USER,12,MUTED,400,'m')
    s+=rect(36,414,230,24,'#29231F',12)+text(151,431,'PROFILE VIEWS  ·  LIVE BADGE',10,ORANGE,500,'m','middle')
    return s+card_end()

def about_card():
    w,h=1280,535; s=card_start(w,h,'About me chat')+header(38,48,'About / in conversation','A quick intro, without the corporate bio.')
    s+=circle(63,103,17,'#D8D0C4')+text(63,109,'G',17,'#252525',800,'g','middle')+circle(87,91,5,SAGE)+text(101,108,'Gokul · online · usually replies in a commit',13,MUTED,500,'m')
    qa=[('What do you build?','Enterprise apps, SharePoint solutions','and clean React interfaces.'),('Your day-to-day stack?','SPFx, React, TypeScript, PnPjs,','Microsoft 365 and SQL.'),('What do you enjoy most?','Turning complex workflows into','clear, useful products.'),('What are you learning now?','.NET, Azure, Power Platform and','practical AI engineering.')]
    y=145
    for i,(q,a1,a2) in enumerate(qa):
        delay=i*4.2
        s+=f'<g style="animation:chatLoop 22s {delay:.1f}s infinite">{rect(38,y,470,42,'#24272B',14)}{text(58,y+27,q,15,FG,500)}{circle(50,y+21,3,'#747A80')}{rect(770,y+48,470,53,ORANGE,14)}{text(792,y+71,a1,14,'#251A13',700)}{text(792,y+90,a2,14,'#251A13',700)}</g>'
        s+=f'<g style="animation:reveal .5s {delay+0.8:.1f}s both">'+''.join(circle(1150+j*13,y+21,3,'#6D4A31',extra=f'style="animation:pulse .7s {j*.15}s infinite"') for j in range(3))+'</g>'
        y+=94
    return s+card_end()

def tech_card():
    w,h=1280,500; s=card_start(w,h,'Technology stack')+header(38,48,'Tech stack / orbiting toolkit','36 technologies · rotating orbital tracks · brand marks on polished nodes')
    tools=['SharePoint','SPFx','React','TypeScript','JavaScript','Node.js','Express','MongoDB','Firebase','SQL Server','Power Automate','Power Apps','Power BI','Azure','Dataverse','HTML5','CSS3','Tailwind','Bootstrap','Vite','Redux','Git','GitHub','REST API','C#','.NET','ASP.NET Core','Entity Framework','Python','Figma','Canva','Three.js','PnPjs','M365','Graph API','Postman']
    colors=[ORANGE,SAGE,BUTTER,BLUSH]
    for ri,(cy,rx,ry,dur,rev) in enumerate([(165,420,78,34,1),(300,475,78,42,-1),(430,390,55,28,1)]):
        s+=text(40,cy-65,['PRODUCT ENGINEERING','MICROSOFT ECOSYSTEM','FRONTEND & TOOLING'][ri],11,colors[ri],500,'m')
        s+=f'<ellipse cx="640" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#55504A" stroke-width="1.3" stroke-dasharray="4 7"/>'
        subset=tools[ri*12:(ri+1)*12]
        for j,name in enumerate(subset):
            a=2*math.pi*j/12; x=640+rx*math.cos(a); y=cy+ry*math.sin(a)
            # SMIL transforms are self-contained and sandbox safe.
            col=colors[(j+ri)%4]; ident=re.sub('[^a-z]','',name.lower())
            s+=f'<g transform="translate({x:.1f} {y:.1f})"><animateTransform attributeName="transform" type="translate" values="{x:.1f} {y:.1f};{x:.1f} {y-5:.1f};{x:.1f} {y:.1f}" dur="{dur}s" repeatCount="indefinite"/><circle r="25" fill="url(#ball)" stroke="#FFF4E2" stroke-width="1.2" filter="url(#shadow)"/><ellipse cx="-7" cy="-13" rx="8" ry="4" fill="#FFFFFF" opacity=".75"/></g>'
            s+=logo(name,x-11,y-11,22)
    return s+card_end()

def stats_card(d):
    w,h=630,360; s=card_start(w,h,'GitHub stats')+header(28,42,'GitHub stats','Lifetime public activity snapshot'+(' · SAMPLE PREVIEW' if d['sample'] else ''))
    vals=[('COMMITS',d['commits'],ORANGE),('PULL REQUESTS',d['prs'],BUTTER),('ISSUES',d['issues'],SAGE),('STARS',d['stars'],BLUSH)]
    for i,(lab,v,col) in enumerate(vals):
        x=75+i*135; base=280; height=30+math.log1p(v)*22
        s+=f'<g style="transform-origin:{x}px {base}px;animation:rise 1.2s {i*.2}s both"><path d="M{x-28} {base}l25 -14 56 0 -25 14z" fill="#7D756A"/><path d="M{x-28} {base}v-{height}l25 -14v{height+14}z" fill="#76634D"/><path d="M{x-3} {base-height-14}l56 0v{height}h-56z" fill="{col}"/></g>'
        s+=text(x+12,base-height-23,f'{v:,}',17,FG,800,'g','middle')+text(x+12,315,lab,9,MUTED,500,'m','middle')
    s+=circle(525,120,55,'url(#gold)', '#8B6A28',3,'filter="url(#shadow)"')+text(525,137,'A',52,'#3B2A11',800,'g','middle')+text(525,198,'RANK',10,BUTTER,500,'m','middle')
    s+=text(30,345,'Data from GitHub GraphQL',10,MUTED,400,'m')
    return s+card_end()

def languages_card(d):
    w,h=630,360; s=card_start(w,h,'Most used languages')+header(28,42,'Most used languages','Repository language bytes · top 6'+(' · SAMPLE PREVIEW' if d['sample'] else ''))
    langs=d['languages'][:6] or [('Live data pending',1)]
    total=sum(v for _,v in langs) or 1; cols=[ORANGE,BUTTER,SAGE,BLUSH,'#C8B9A5','#8C9990']
    cx,cy=185,202; r=91; angle=-90
    for i,(name,val) in enumerate(langs):
        frac=val/total; end=angle+frac*360; large=1 if frac>.5 else 0
        x1=cx+r*math.cos(math.radians(angle)); y1=cy+r*math.sin(math.radians(angle)); x2=cx+r*math.cos(math.radians(end)); y2=cy+r*math.sin(math.radians(end))
        s+=f'<path d="M{x1:.1f} {y1:.1f} A{r} {r} 0 {large} 1 {x2:.1f} {y2:.1f}" fill="none" stroke="{cols[i]}" stroke-width="29" stroke-linecap="butt" style="animation:pop .7s {i*.15}s both"/>'
        yy=105+i*34; s+=circle(340,yy-5,5,cols[i])+text(356,yy,name,14,FG,500)+text(580,yy,f'{frac*100:.1f}%',13,MUTED,500,'m','end')
        angle=end
    s+=text(cx,cy+5,f'{len(langs)}',35,FG,800,'g','middle')+text(cx,cy+25,'LANGUAGES',9,MUTED,500,'m','middle')
    return s+card_end()

def streak_card(d):
    w,h=1280,230; s=card_start(w,h,'Contribution streak')+header(38,48,'Consistency is a feature','Contribution calendar · current and longest streak'+(' · SAMPLE PREVIEW' if d['sample'] else ''))
    vals=[('TOTAL CONTRIBUTIONS',f"{d['contributions']:,}",'this year',ORANGE),('CURRENT STREAK',f"{d['currentStreak']} days",'consecutive days',SAGE),('LONGEST STREAK',f"{d['longestStreak']} days",'best run in available year',BUTTER)]
    for i,(lab,val,desc,col) in enumerate(vals):
        x=55+i*405; s+=rect(x,90,365,105,'#191C1F',15,BORDER,1)+text(x+20,120,lab,11,MUTED,500,'m')+text(x+20,163,val,32,col,800)+text(x+20,183,desc,11,MUTED,400,'m')
        if i==1:
            s+=circle(x+315,143,28,'none','#3A403A',5)+f'<circle cx="{x+315}" cy="143" r="28" fill="none" stroke="{SAGE}" stroke-width="5" stroke-dasharray="120 176" transform="rotate(-90 {x+315} 143)"/>'
            s+=text(x+315,150,'✦',18,SAGE,800,'g','middle')
    return s+card_end()

def heatmap_card(d):
    w,h=1280,290; s=card_start(w,h,'Contribution Tetris calendar')+header(35,42,'Contribution Tetris','53 × 7 · contribution history · animated column drop')
    weeks=d['weeks'][-53:] if d['weeks'] else []
    if not weeks:
        weeks=[{'contributionDays':[{'contributionCount':random.randint(0,8) if random.random()>.58 else 0} for _ in range(7)]} for _ in range(53)]
    x0,y0,cell,gap=90,100,13,4
    # Month labels, day labels and the crane rail.
    s+=text(40,119,'Mon',10,MUTED,400,'m')+text(40,161,'Wed',10,MUTED,400,'m')+text(40,203,'Fri',10,MUTED,400,'m')
    s+=f'<path d="M{x0-5} 75H{x0+52*(cell+gap)+cell+5}" stroke="#777064" stroke-width="2"/>'
    
    for wi,wk in enumerate(weeks):
        for di,day in enumerate(wk['contributionDays']):
            c=day['contributionCount']; level=0 if c==0 else min(5,1+int(c/4)); col=HEAT[level]
            x=x0+wi*(cell+gap); y=y0+di*(cell+gap)
            delay=wi*.075+di*.012
            s+=f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{col}" stroke="#FFFFFF" stroke-opacity=".04" style="animation:blockDrop 16s {delay:.2f}s infinite"><title>{esc(day.get("date",""))}: {c} contributions</title></rect>'
    s+=f'<g style="animation:crane 14s linear infinite"><rect x="{x0-2}" y="66" width="34" height="13" rx="4" fill="{BUTTER}"/><path d="M{x0+14} 79v22m-7 -1 7 7 7 -7" stroke="{ORANGE}" stroke-width="2" fill="none"/></g>'
    s+=text(90,260,'Less',10,MUTED,400,'m')
    for i,col in enumerate(HEAT): s+=rect(132+i*19,249,14,14,col,3)
    s+=text(260,260,'More',10,MUTED,400,'m')+text(1215,260,'Today pulses · hover cells for date/count',10,MUTED,400,'m','end')
    return s+card_end()

def activity_card(d):
    w,h=1280,330; s=card_start(w,h,'Contribution activity')+header(38,46,'Contribution activity','Last 60 days · isometric activity ridge'+(' · SAMPLE PREVIEW' if d['sample'] else ''))
    days=d['recent60'] or [{'contributionCount':random.randint(0,9)} for _ in range(60)]
    vals=[x.get('contributionCount',0) for x in days]; maxv=max(vals+[1]); base=250
    s+=f'<path d="M90 250L1150 250 1200 220" fill="none" stroke="#45413B" stroke-width="1" stroke-dasharray="4 8"/>'
    pts=[]
    for i,v in enumerate(vals):
        x=100+i*17.2; y=base-(v/maxv)*125; pts.append((x,y))
        if i: 
            px,py=pts[i-1]; col=ORANGE if v>maxv*.7 else BUTTER
            s+=f'<path d="M{px} {py} L{x} {y} L{x+5} {y+8} L{px+5} {py+8}Z" fill="{col}" opacity=".62"/>'
        s+=f'<path d="M{x} {base} L{x} {y} L{x+7} {y-4} L{x+7} {base-4}Z" fill="#A9682E" opacity=".7"/>'
    poly=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
    s+=f'<polyline points="{poly}" fill="none" stroke="{ORANGE}" stroke-width="3" stroke-linejoin="round"/>'
    peak=max(range(len(vals)),key=lambda i:vals[i]); px,py=pts[peak]
    s+=circle(px,py,6,BUTTER,FG,1)+rect(min(1080,max(90,px-48)),max(95,py-45),100,26,'#2B241B',8,ORANGE,1)+text(min(1130,max(140,px)),max(113,py-27),f'PEAK · {vals[peak]}',10,BUTTER,500,'m','middle')
    s+=text(95,290,'60 DAYS AGO',10,MUTED,500,'m')+text(1150,290,'TODAY',10,MUTED,500,'m','end')
    return s+card_end()

def trophies_card(d):
    w,h=1280,340; s=card_start(w,h,'Trophy cabinet')+header(38,45,'Trophy cabinet','Seven milestones · metal tiers scale with your GitHub footprint'+(' · SAMPLE PREVIEW' if d['sample'] else ''))
    metrics=[('COMMITS',d['commits'],1000),('STARS',d['stars'],100),('PULL REQUESTS',d['prs'],100),('REPOS',d['repos'],25),('FOLLOWERS',d['followers'],100),('ISSUES',d['issues'],50),('YEARS',max(0,(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(d['createdAt'].replace('Z','+00:00'))).days//365) if d['createdAt'] else 0,5)]
    for i,(lab,val,target) in enumerate(metrics):
        x=100+i*180; tier='BRONZE' if val<target*.25 else ('SILVER' if val<target else 'GOLD'); col={'BRONZE':'#B97A4C','SILVER':'#C8D0D1','GOLD':'#FFD45C'}[tier]
        s+=f'<g style="animation:drift {3+i*.2}s ease-in-out infinite"><path d="M{x-24} 142h48v25q-24 20-48 0z" fill="url(#gold)" stroke="{col}" stroke-width="2"/><path d="M{x-24} 148q-30 -10-25 -36 20 0 25 18m48 0q5 -18 25 -18 5 26-25 36" fill="none" stroke="{col}" stroke-width="8"/><circle cx="{x}" cy="140" r="24" fill="{col}" stroke="#FFF0C4" stroke-width="2"/><text x="{x}" y="147" text-anchor="middle" font-family="Bricolage" font-size="18" font-weight="800" fill="#332514">{i+1}</text></g>'
        s+=f'<path d="M{x-48} 194h96l-12 30h-72z" fill="#34302A" stroke="#655A49"/><path d="M{x-37} 224h74v15h-74z" fill="#24211D" stroke="#655A49"/>'
        s+=text(x,267,lab,10,MUTED,500,'m','middle')+text(x,291,f'{val:,}',20,col,800,'g','middle')+text(x,309,tier,9,col,500,'m','middle')
        s+=rect(x-38,320,76,5,'#303236',3)+rect(x-38,320,76*min(1,val/target),5,col,3)
    return s+card_end()

def achievements_card(d):
    w,h=1280,250; s=card_start(w,h,'GitHub achievements')+header(38,46,'GitHub achievements','Achievement badges scraped from your public profile'+(' · SAMPLE PREVIEW' if d['sample'] else ''))
    achievements=d.get('achievements',[])
    if not achievements: achievements=[('No achievement data loaded','—')]
    for i,item in enumerate(achievements[:8]):
        name,tier=item if isinstance(item,(list,tuple)) else (str(item),'x1'); x=105+i*150; col=[ORANGE,BUTTER,SAGE,BLUSH][i%4]
        s+=f'<g style="transform-origin:{x}px 143px;animation:pop .6s {i*.13}s both"><path d="M{x} 82l43 25v50l-43 25-43-25v-50z" fill="#24272A" stroke="{col}" stroke-width="2"/><path d="M{x} 94l31 18v36l-31 18-31-18v-36z" fill="{col}" opacity=".2"/><path d="M{x-12} 142l10 10 24-27" stroke="{col}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
        s+=text(x,208,name[:19],11,FG,700,'g','middle')+rect(x+18,80,34,19,col,9)+text(x+35,94,tier,10,'#241B12',800,'m','middle')
    return s+card_end()

def cp_card():
    w,h=1280,230; s=card_start(w,h,'Competitive programming')+header(38,45,'Competitive programming','Platform profiles · add verified handles and counts in profile/config.json')
    platforms=list(CONFIG['coding_platforms'].items()); cols=[ORANGE,BLUSH,SAGE,BUTTER]
    for i,(name,info) in enumerate(platforms):
        x=35+i*310; col=cols[i]
        s+=rect(x,83,285,112,col,16)+text(x+20,117,name,22,'#241B16',800)+text(x+20,159,info['count'],23,'#241B16',800)+text(x+20,179,info['label'],11,'#352A22',500,'m')
        s+=text(x+260,173,['LC','CC','GFG','HR'][i],48,'#FFFFFF',800,'g','end', 'opacity=".24"')
        s+=f'<rect x="{x}" y="83" width="285" height="112" rx="16" fill="url(#shine)" style="animation:shimmer 5s {i*.8}s infinite" opacity=".35"/>'
    return s+card_end()

def projects_card():
    w,h=1280,330; s=card_start(w,h,'Featured projects')+header(38,45,'Selected builds','Four public repositories · replace placeholder descriptions with verified project summaries')
    cols=[ORANGE,BLUSH,SAGE,BUTTER]
    for i,p in enumerate(CONFIG['projects'][:4]):
        x=35+i*310; col=cols[i]
        s+=f'<a xlink:href="{esc(p["url"])}" target="_blank"><g style="animation:drift {4+i*.4}s ease-in-out infinite">{rect(x,83,285,205,col,16)}{text(x+18,118,p["name"],20,'#251B15',800)}{rect(x+195,96,72,22,'#2B241F',11)}{text(x+231,111,'PUBLIC',9,'#F3EEE6',700,'m','middle')}{text(x+18,155,p["description"][:35],12,'#342820',500)}{text(x+18,173,p["description"][35:70],12,'#342820',500)}{rect(x+18,223,92,24,'#2B241F',12)}{text(x+64,239,p["language"],10,'#F3EEE6',500,'m','middle')}</g></a>'
        for j,t in enumerate(p['tech'][:3]): s+=circle(x+140+j*38,235,12,'#F3EEE6')+logo(t,x+130+j*38,225,20)
        s+=text(x+18,270,'OPEN REPOSITORY ↗',10,'#342820',700,'m')
    return s+card_end()

def links_card():
    w,h=1280,130; s=card_start(w,h,'Contact and profile links')+header(38,38,'Find me around the web','')
    keys=[('github','GITHUB','github'),('email','EMAIL','email'),('linkedin','LINKEDIN','linkedin'),('leetcode','LEETCODE','leetcode'),('codechef','CODECHEF','codechef'),('geeksforgeeks','GEEKSFORGEEKS','geeksforgeeks'),('hackerrank','HACKERRANK','hackerrank')]
    for i,(key,label,icon_name) in enumerate(keys):
        x=35+i*175; url=CONFIG['links'].get(key,'')
        s+=f'<a xlink:href="{esc(url or "#")}" target="_blank">{rect(x,62,158,42,'#222529',12,BORDER,1)}{circle(x+23,83,13,ORANGE if i%2==0 else SAGE)}{logo(icon_name,x+14,74,18,'#241D17')}{text(x+45,88,label,10,FG,700,'m')}</a>'
        s+=f'<path d="M{x+8} 111h142" stroke="{ORANGE}" stroke-width="2" stroke-linecap="round" style="animation:pulse 2s {i*.2}s infinite"/>'
    return s+card_end()

def footer_card():
    w,h=1280,90; s=card_start(w,h,'Footer')
    s+=text(38,43,'$ echo "Thanks for stopping by — let’s build something that scales."',19,SAGE,500,'m')
    s+=text(38,68,'GOKUL GANGADHARAN  /  '+USER+'  /  GENERATED WITH PYTHON + SVG',10,MUTED,400,'m')
    s+=circle(1222,43,5,ORANGE)+circle(1242,43,5,BUTTER)+circle(1262,43,5,SAGE)
    return s+card_end()

def scrape_achievements(d):
    if not TOKEN: return
    try:
        req=urllib.request.Request(f'https://github.com/{USER}?tab=achievements',headers={'User-Agent':'Mozilla/5.0','Authorization':f'token {TOKEN}'})
        with urllib.request.urlopen(req,timeout=20) as r: page=r.read().decode('utf-8','ignore')
        names=re.findall(r'<h3[^>]*>(.*?)</h3>',page,re.S)
        tiers=re.findall(r'(?:Tier|tier)\s*(\d+)',page)
        clean=[re.sub('<.*?>','',n).strip() for n in names if re.sub('<.*?>','',n).strip()]
        if clean: d['achievements']=[(n,'x'+(tiers[i] if i<len(tiers) else '1')) for i,n in enumerate(clean[:8])]
    except Exception as e: print('Achievement scrape skipped:',e)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    d=api_data(); scrape_achievements(d); refresh_simple_icons()
    # Prime font metrics before text layout; each finished SVG is then independently subset.
    if not FONT_RAW.get('failed'): font_assets('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,;:!?/+-_()[]{}@#$%&<>—·⌖▤↗✦')
    cards=[('01-header.svg',header_card(d)),('02-about.svg',about_card()),('03-tech-stack.svg',tech_card()),('04-github-stats.svg',stats_card(d)),('05-languages.svg',languages_card(d)),('06-streak.svg',streak_card(d)),('07-contribution-tetris.svg',heatmap_card(d)),('08-activity.svg',activity_card(d)),('09-trophies.svg',trophies_card(d)),('10-achievements.svg',achievements_card(d)),('11-competitive-programming.svg',cp_card()),('12-projects.svg',projects_card()),('13-links.svg',links_card()),('14-footer.svg',footer_card())]
    for filename,svg in cards:
        # Subset each card independently to the exact visible text characters used by that SVG.
        visible=''.join(html.unescape(x) for x in re.findall(r'<text\b[^>]*>(.*?)</text>', svg, flags=re.S))
        if not FONT_RAW.get('failed'): font_assets(visible)
        svg=svg.replace('__GROTESK_500__',FONT_GROTESK_500).replace('__GROTESK_800__',FONT_GROTESK_800).replace('__GROTESK__',FONT_GROTESK).replace('__MONO__',FONT_MONO)
        if STATIC:
            svg=re.sub(r'<animateTransform\b[^>]*/>','',svg)
            svg=re.sub(r'<animateMotion\b.*?</animateMotion>','',svg,flags=re.S)
            svg=svg.replace('</style></defs>', '*{animation:none!important;transition:none!important}</style></defs>')
        (OUT/filename).write_text(svg,encoding='utf-8')
    (PROFILE/'render-meta.json').write_text(json.dumps({'username':USER,'generatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sampleData':d['sample'],'cardCount':len(cards)},indent=2),encoding='utf-8')
    print(f'Generated {len(cards)} SVG cards in {OUT}; sample_data={d["sample"]}; static={STATIC}')

if __name__=='__main__': main()
