from pathlib import Path
from datetime import date
import json, os, urllib.request, html

def query(q):
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q}).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    data=json.load(urllib.request.urlopen(req))
    if data.get('errors'): raise RuntimeError(data['errors'][0]['message'])
    return data['data']['user']

def render(user):
    col=user['contributionsCollection']
    calendar=col['contributionCalendar']
    weeks=calendar['weeks']
    repos=user['repositories']['nodes']
    totals={}
    for r in repos:
        for e in r['languages']['edges']:
            k=e['node']['name']
            totals[k]=totals.get(k,0)+e['size']
    gold='#edc77f'
    ink='#f7f1e6'
    muted='#aab1bd'
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1060" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1060"><rect x="1" y="1" width="1078" height="1058" rx="22" fill="#0b0e14" stroke="#2b3039" stroke-width="2"/><g font-family="monospace">']
    def label(x,y,v,z=25,c=gold,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-size="{z}">{html.escape(str(v))}</text>')
    def box(x,y,w,h,c,r=3):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>')
    label(38,52,'03   /   ACTIVITY')
    label(1040,52,'TRAILING YEAR',23,muted,'end')
    series=[sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks]
    for i,(k,v) in enumerate([('Contributions',sum(series)),('Public commits',col['totalCommitContributions']),('Public PRs',col['totalPullRequestContributions']),('Active days',sum(d['contributionCount']>0 for w in weeks for d in w['contributionDays']))]):
        label(38+258*i,137,v,56,ink)
        label(38+258*i,181,k,25,muted)
    label(38,258,'Weekly contributions',29,ink)
    label(1040,258,f'Peak  /  {max(series)}',24,gold,'end')
    step=1000/len(weeks)
    for y in [298,355,412]:box(38,y,1000,1,'#303540')
    for i,n in enumerate(series):
        h=round(112*n/max(1,max(series)))
        box(round(38+i*step),412-max(3,h),round(step)-4,max(3,h),gold if n else '#383e4b')
    label(38,485,'Languages by code size',29,ink)
    label(1040,485,'Public originals',24,muted,'end')
    values=sorted(totals.items(),key=lambda x:-x[1])
    if len(values)>4:values=values[:3]+[('Other',sum(v for _,v in values[3:]))]
    colors=[gold,'#f4e1bc','#ac8a57','#8b96ad']
    x=38
    for i,(name,size) in enumerate(values):
        fraction=size/max(1,sum(totals.values()))
        width=1000*fraction
        box(round(x),516,round(width,2),18,colors[i],0)
        x+=width
        start=38+(i%2)*508
        line=583+i//2*45
        box(start,line-18,16,16,colors[i])
        label(start+30,line,name[:19],25,ink)
        label(start+465,line,f'{fraction:.1%}' if fraction>=.001 else '<0.1%',25,colors[i],'end')
    if not values:label(38,590,'No public language data',24,muted)
    label(38,707,'Contribution map',29,ink)
    last=date.fromisoformat(weeks[-1]['contributionDays'][-1]['date'])
    label(1040,707,last.strftime('Through %d %b %Y'),23,muted,'end')
    levels={'NONE':'#1e2430','FIRST_QUARTILE':'#876635','SECOND_QUARTILE':'#be914a',
            'THIRD_QUARTILE':'#e3b756','FOURTH_QUARTILE':'#ffe2a3'}
    pitch=950/len(weeks)
    for row,name in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:
        label(38,883+row*18,name,19,muted)
    for i,w in enumerate(weeks):
        x=round(88+i*pitch)
        for d in w['contributionDays']:
            day=date.fromisoformat(d['date'])
            if day.day==1 and x<=998:
                label(x,848,day.strftime('%b'),20,muted)
            n=d['contributionCount']
            out.append(f'<g><title>{day}: {n}</title>')
            box(x,870+d['weekday']*18,round(pitch)-3,15,levels[d['contributionLevel']])
            out.append('</g>')
    label(38,1030,'Public profile  /  github.com/droxx7',20,muted)
    label(828,1030,'Less',20,muted,'end')
    for i,color in enumerate(levels.values()):
        box(844+23*i,1015,16,16,color)
    label(1038,1030,'More',20,muted,'end')
    sprite=Path('assets/walk.txt').read_text()
    out.append('<defs><g id="duck">'+sprite+'</g></defs>')
    out.append('<g transform="translate(38 737)"><g><animateTransform attributeName="transform" type="translate" values="0 0;470 0;470 0;947 0;947 0;470 0;470 0;0 0;0 0" keyTimes="0;.2;.24;.44;.5;.7;.74;.94;1" dur="24s" repeatCount="indefinite"/>')
    out.append('<ellipse cx="26" cy="68" rx="25" ry="8" fill="#ffd37a" opacity=".24"/><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur=".5s" repeatCount="indefinite"/>')
    for tr,vis in [('translate(0 0)','1;0;1'),('translate(52 0) scale(-1 1)','0;1;0')]:
        out.append(f'<g transform="{tr}" opacity="{vis[0]}"><animate attributeName="opacity" values="{vis}" keyTimes="0;.48;1" calcMode="discrete" dur="24s" repeatCount="indefinite"/><use xlink:href="#duck"/></g>')
    out.append('</g><path d="M51 7l5 -7m0 14 10 -2m-14 8 5 5" fill="none" stroke="#ffda82" stroke-width="3" opacity="0"><animate attributeName="opacity" values="0;0;1;0;0;1;0;0" keyTimes="0;.39;.42;.48;.87;.91;.95;1" dur="12s" repeatCount="indefinite"/></path></g></g>')
    Path('assets/activity.svg').write_text(''.join(out)+'</g></svg>')

if __name__=='__main__':
    user=query("""{user(login:"droxx7"){contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{weeks{contributionDays{date weekday contributionCount contributionLevel}}}} repositories(first:100,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false){pageInfo{hasNextPage} nodes{stargazerCount languages(first:100){edges{size node{name}}}}}}}""")
    if user['repositories']['pageInfo']['hasNextPage']: raise RuntimeError('Add repository pagination')
    render(user)
