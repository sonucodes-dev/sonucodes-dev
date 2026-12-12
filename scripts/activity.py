"""Refresh the profile artwork from GitHub's contribution API."""
import json
import os
import urllib.request
from html import escape
from pathlib import Path

query = '''query { user(login:"sonucodes-dev") {
  repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
  contributionsCollection {
    totalCommitContributions totalPullRequestContributions
    contributionCalendar {totalContributions weeks {contributionDays {date contributionCount weekday}}}
  }
} }'''
req = urllib.request.Request(
    'https://api.github.com/graphql',
    data=json.dumps({'query':query}).encode(),
    headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],
             'Content-Type':'application/json','User-Agent':'sonucodes-profile-activity'})
with urllib.request.urlopen(req,timeout=30) as response:
    payload=json.load(response)
if payload.get('errors'):
    raise RuntimeError(str(payload['errors']))
u=payload['data']['user']
c=u['contributionsCollection']
cal=c['contributionCalendar']
p=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="376" viewBox="0 0 960 376"><title>Build log — GitHub contribution activity over the trailing year</title>']
def box(x,y,w,h,color,r=16):
    p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
def text(x,y,size,value,color='#171717',weight=700,font='Arial,sans-serif'):
    p.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" font-family="{font}" fill="{color}">{escape(str(value))}</text>')
box(0,0,960,376,'#F4F1E8',20)
text(24,30,14,'01 / THE BUILD LOG','#454545',400,'monospace')
text(22,73,42,'Build. Learn. Share.',weight=900)
text(25,99,14,'GITHUB ACTIVITY / TRAILING YEAR','#454545',400,'monospace')
p.append('<g transform="translate(875 57)" stroke="#171717" stroke-width="2.5" fill="none" stroke-linejoin="round"><circle r="33" fill="#C6EF70" stroke="none"/><rect x="-23" y="-18" width="46" height="33" rx="4" fill="#F4F1E8"/><path d="M-16 6L-6 -2 2 3 14 -10M-9 15v7h18v-7M-14 22H14"/></g>')
metrics=[('Contributions',cal['totalContributions'],'#C6EF70'),('Commits',c['totalCommitContributions'],'#B7D6F7'),('Pull requests',c['totalPullRequestContributions'],'#C8BAF4'),('Public repos',u['repositories']['totalCount'],'#FFCC86')]
for i,(label,value,color) in enumerate(metrics):
    x=24+i*231
    box(x,116,219,82,color,12)
    text(x+12,155,30,f'{value:,}',weight=900)
    text(x+13,181,13,label,'#333',400,'monospace')
colors=['#DEDBD2','#D6EAB9','#A4D477','#68A84D','#326537']
weeks=cal['weeks']
for i,w in enumerate(weeks):
    for d in w['contributionDays']:
        n=d['contributionCount']
        level=0 if n==0 else 1 if n<=2 else 2 if n<=5 else 3 if n<=9 else 4
        p.append(f'<rect x="{26+i*17}" y="{222+d["weekday"]*16}" width="13" height="13" rx="2" fill="{colors[level]}"><title>{escape(d["date"])}: {n} contributions</title></rect>')
text(26,355,12,'DAILY CONTRIBUTIONS / GITHUB API','#454545',400,'monospace')
text(665,355,12,'LESS','#454545',400,'monospace')
for i,color in enumerate(colors):
    box(712+i*25,344,18,12,color,2)
text(842,355,12,'MORE','#454545',400,'monospace')
p.append('</svg>')
Path('assets/activity.svg').write_text(''.join(p),encoding='utf-8')
