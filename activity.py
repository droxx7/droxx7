from pathlib import Path
import json, os, urllib.request, html

def query(q):
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q}).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    data=json.load(urllib.request.urlopen(req))
    if data.get('errors'): raise RuntimeError(data['errors'][0]['message'])
    return data['data']['user']

def render(user=None):
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 456" width="1080" height="456"><rect width="1080" height="456" fill="#0b0e13" rx="16"/><g font-family="monospace">']
    def label(x,y,v,z=24,c='#e4c281'):
        out.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{z}">{html.escape(str(v))}</text>')
    label(38,45,'02   /   GITHUB ACTIVITY')
    stats=['—']*4
    weeks=[]
    langs='Language share will appear after the first sync.'
    if user:
        col=user['contributionsCollection']
        weeks=col['contributionCalendar']['weeks']
        repos=user['repositories']['nodes']
        stats=[col['totalCommitContributions'],col['totalPullRequestContributions'],len(repos),sum(r['stargazerCount'] for r in repos)]
        totals={}
        for r in repos:
            for e in r['languages']['edges']:
                k=e['node']['name']
                totals[k]=totals.get(k,0)+e['size']
        if totals:
            langs='   '.join(f'{k} {v/sum(totals.values()):.1%}' for k,v in sorted(totals.items(),key=lambda x:-x[1])[:3])
        else: langs='No language data'
    for i,(k,v) in enumerate(zip(['Commits / year','PRs / year','Public repos','Stars'],stats)):
        label(38+260*i,108,v,38,'#fff6e7')
        label(38+260*i,143,k,22)
    label(38,197,langs,24,'#dbd8cd')
    for x in range(54):
        for y in range(7):
            out.append(f'<rect x="{38+x*18.6}" y="{266+y*18}" width="15" height="15" rx="3" fill="#1b2027"/>')
    for x,w in enumerate(weeks):
        for d in w['contributionDays']:
            n=d['contributionCount']
            if n:
                color=['#876635','#be914a','#e3b756','#ffe2a3'][min(3,n.bit_length()-1)]
                out.append(f'<rect x="{38+x*18.6}" y="{266+d["weekday"]*18}" width="15" height="15" rx="3" fill="{color}"><animate attributeName="opacity" values="1;.55;1" begin="{x*.25}s" dur="1s" repeatCount="indefinite"/></rect>')
    out.append('<g transform="translate(40 216)"><g><animateTransform attributeName="transform" type="translate" values="0 0;475 0;475 0;955 0;955 0" keyTimes="0;.42;.53;.94;1" dur="16s" repeatCount="indefinite"/>'+Path('assets/walk.txt').read_text()+'</g></g>')
    label(38,430,'Past year   /   GitHub contributions' if weeks else 'Waiting for first GitHub Actions sync',22)
    Path('assets/activity.svg').write_text(''.join(out)+'</g></svg>')

if __name__=='__main__':
    user=query("""{user(login:"droxx7"){contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{weeks{contributionDays{weekday contributionCount}}}} repositories(first:100,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false){pageInfo{hasNextPage} nodes{stargazerCount languages(first:100){edges{size node{name}}}}}}}""")
    if user['repositories']['pageInfo']['hasNextPage']: raise RuntimeError('Add repository pagination')
    render(user)
