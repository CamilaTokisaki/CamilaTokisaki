import datetime, json, math, os, urllib.request
def gql(q):
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q}).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'User-Agent':'profile-stats'})
    d=json.load(urllib.request.urlopen(req,timeout=30))
    if d.get('errors') or not d['data']['user']:
        raise SystemExit(d)
    return d['data']['user']
L='user(login:"CamilaTokisaki")'
u=gql('{%s{createdAt followers{totalCount} pullRequests{totalCount} issues{totalCount} repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{name stargazerCount languages(first:10){edges{size node{name}}}}}}}'%L)
now=datetime.datetime.now(datetime.timezone.utc); commits=reviews=0
for y in range(2020,now.year+1):
    c=gql('{%s{contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){totalCommitContributions totalPullRequestReviewContributions}}}'%(L,y,y))['contributionsCollection']
    commits+=c['totalCommitContributions']; reviews+=c['totalPullRequestReviewContributions']
stars=sum(r['stargazerCount'] for r in u['repositories']['nodes']); fol=u['followers']['totalCount']; prs=u['pullRequests']['totalCount']; iss=u['issues']['totalCount']; repos=u['repositories']['totalCount']
days=(now-datetime.datetime.strptime(u['createdAt'],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)).days
lang={}
for r in u['repositories']['nodes']:
    for e in r['languages']['edges']: lang[e['node']['name']]=lang.get(e['node']['name'],0)+e['size']
lang.setdefault('Rust',631075)
ex=lambda x:1-2**-x
ln=lambda x:x/(1+x)
pct=100*(1-(2*ex(commits/1000)+3*ex(prs/50)+ex(iss/25)+ex(reviews/2)+4*ln(stars/50)+ln(fol/10))/12)
rank=next(r for t,r in zip([1,12.5,25,37.5,50,62.5,75,87.5,100],['S','A+','A','A-','B+','B','B-','C+','C']) if pct<=t)
print(dict(commits=commits,stars=stars,followers=fol,prs=prs,issues=iss,repos=repos,reviews=reviews,days=days,pct=round(pct,1),rank=rank,lang=lang))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
F='font-family="Inter, \'Segoe UI\', -apple-system, \'SF Pro Display\', Roboto, Helvetica, Arial, sans-serif"'
DEF='<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#120e28"/><stop offset="1" stop-color="#241644"/></linearGradient><linearGradient id="p" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#6b4be0"/><stop offset="1" stop-color="#c3a6ff"/></linearGradient><linearGradient id="gold" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e09a3a"/><stop offset="1" stop-color="#ffe6a8"/></linearGradient></defs>'
def svg(n,w,h,label,body):
    open(f'assets/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">{DEF}{body}</svg>')
card=lambda w,h:f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="16" fill="url(#b)" stroke="#4a3a7c" stroke-width="1.5"/>'
tx=lambda x,y,s,t,c='#fff',a='start',w=400:f'<text x="{x}" y="{y}" {F} font-size="{s}" font-weight="{w}" text-anchor="{a}" fill="{c}">{t}</text>'
b=card(490,220)+tx(30,44,20,'GitHub stats',w=700)
for i,(k,v) in enumerate([('Stars',stars),('Commits',commits),('Pull requests',prs),('Issues',iss),('Followers',fol)]):
    y=82+i*28; b+=f'<circle cx="36" cy="{y-5}" r="4" fill="#a77bff"/>'+tx(52,y,16,k,'#b9addb')+tx(258,y,16,v,'#fff','end',600)
R=62; C=2*math.pi*R; part=C*(100-pct)/100
b+=f'<style>.r{{animation:r 1.4s ease-out}}@keyframes r{{from{{stroke-dasharray:0 {C:.0f}}}}}@media (prefers-reduced-motion:reduce){{.r{{animation:none}}}}</style><g transform="translate(378 116)"><circle r="{R}" fill="none" stroke="#3a2a6b" stroke-width="11"/><circle class="r" r="{R}" fill="none" stroke="url(#p)" stroke-width="11" stroke-linecap="round" stroke-dasharray="{part:.1f} {C:.1f}" transform="rotate(-90)"/>'+tx(0,13,42,rank,a='middle',w=700)+tx(0,36,13,'skill level','#b9addb','middle')+'</g>'
svg('stats',490,220,f'GitHub stats, skill level {rank}',b)
COL={'Rust':'#f4a261','Python':'#7fa8ff','HTML':'#ff7d6b','CSS':'#a77bff','Shell':'#8be09a','PowerShell':'#5fb4ff','Batchfile':'#c1f12e'}
tot=sum(lang.values()); top=sorted(lang.items(),key=lambda x:-x[1])[:5]
b=card(490,220)+tx(30,44,20,'Languages',w=700)+'<clipPath id="k"><rect x="30" y="66" width="430" height="12" rx="6"/></clipPath><g clip-path="url(#k)"><rect x="30" y="66" width="430" height="12" fill="#3a2a6b"/>'
x=30
for k,v in top:
    w=max(430*v/tot,6); b+=f'<rect x="{x:.1f}" y="66" width="{w:.1f}" height="12" fill="{COL.get(k,"#b9addb")}"/>'; x+=w
b+='</g>'
for i,(k,v) in enumerate(top):
    cx=36+(i%2)*225; y=118+(i//2)*34
    b+=f'<circle cx="{cx}" cy="{y-5}" r="5.5" fill="{COL.get(k,"#b9addb")}"/>'+tx(cx+16,y,16,f'{k} <tspan fill="#b9addb">{100*v/tot:.1f}%</tspan>')
svg('languages',490,220,'Languages',b)
RK=['SSS','SS','S','AAA','AA','A','B','C']
def level(v,th):
    for i,t in enumerate(th):
        if v>=t:
            return RK[i],(1 if i==0 else (v-t)/(th[i-1]-t))
    return '?',v/th[-1]
CUP='<path d="M-22-30H22V-12C22 4 12 13 4 15V24H14V31H-14V24H-4V15C-12 13-22 4-22-12Z"/><path d="M-22-24H-34V-16C-34-6-28 0-19 1M22-24H34V-16C34-6 28 0 19 1" fill="none" stroke-width="5"/>'
std=[1000,500,200,100,50,20,10,1]
T=[('Commits',commits,[4000,2000,1000,500,200,100,10,1],'commits'),
('Experience',days//100,[70,55,40,28,18,11,6,2],None),
('Stars',stars,[2000,700,200,100,50,30,10,1],'stars'),
('Followers',fol,[1000,400,200,100,50,20,10,1],'followers'),
('Issues',iss,std,'issues'),('Pull requests',prs,std,'pull requests'),
('Repositories',repos,[50,45,40,35,30,20,10,1],'repositories')]
b='';w=119;g=8
items=[(n,)+level(v,th)+((f'{v} {unit}' if unit else f'{days//365} years here'),) for n,v,th,unit in T]+[('Joined 2020','*',1,'secret trophy')]
for i,(n,rk,pr,sub) in enumerate(items):
    x=i*(w+g)+2; gold=rk=='*' or rk[0] in 'SA'; f='url(#gold)' if gold else 'url(#p)'; st='#f0b95c' if gold else '#8f6cf0'
    b+=f'<g transform="translate({x} 0)"><rect x=".75" y=".75" width="{w-1.5}" height="184" rx="14" fill="url(#b)" stroke="#4a3a7c" stroke-width="1.5"/>'+tx(w/2,27,14.5,n,a='middle',w=700)
    b+=f'<g transform="translate({w/2} 78)" fill="{f}" stroke="{st}" stroke-width="0">{CUP}</g>'
    b+=(f'<path transform="translate({w/2} 69) scale(1.05)" d="M0-11 3.2-3.6 11-3.4 5 1.8 7 9.6 0 5.2-7 9.6-5 1.8-11-3.4-3.2-3.6Z" fill="#140e2c"/>' if rk=='*' else tx(w/2,76,19 if len(rk)<2 else 16,rk,'#140e2c','middle',800))
    b+=tx(w/2,141,12.5,sub,'#b9addb','middle')+f'<rect x="16" y="160" width="{w-32}" height="6" rx="3" fill="#3a2a6b"/><rect x="16" y="160" width="{max((w-32)*pr,6):.1f}" height="6" rx="3" fill="{f}"/></g>'
svg('trophies',8*(w+g)-g+4,186,'Trophies',b)
