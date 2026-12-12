"""Refresh the profile SVG using GitHub contribution data."""
import json, os, urllib.request, html
from pathlib import Path
query = '''query { user(login:"sonucodes-dev") { repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount} contributionsCollection { totalCommitContributions totalPullRequestContributions contributionCalendar {totalContributions weeks { contributionDays {date contributionCount weekday} } } } } }'''
req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':query}).encode(), headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json','User-Agent':'sonucodes-profile-activity'})
with urllib.request.urlopen(req, timeout=30) as response:
    payload=json.load(response)
if payload.get('errors'):
    raise RuntimeError(str(payload['errors']))
u=payload['data']['user']
c=u['contributionsCollection']
cal=c['contributionCalendar']
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="270" viewBox="0 0 960 270"><title>GitHub contribution activity, trailing year</title><rect width="960" height="270" rx="20" fill="#F4F1E8"/>','<text x="25" y="30" font-family="monospace" font-size="14" fill="#555">GITHUB ACTIVITY / TRAILING YEAR</text>']
for i,(label,value) in enumerate([('Contributions',cal['totalContributions']),('Commits',c['totalCommitContributions']),('Pull requests',c['totalPullRequestContributions']),('Public repos',u['repositories']['totalCount'])]):
    x=25+235*i
    parts.append(f'<text x="{x}" y="76" font-family="Arial,sans-serif" font-size="32" font-weight="bold" fill="#171717">{value:,}</text><text x="{x}" y="98" font-family="monospace" font-size="13" fill="#555">{label}</text>')
colors=['#DEDCD3','#C5E9A4','#91C86A','#529A46','#285C2E']
for i,w in enumerate(cal['weeks']):
    for d in w['contributionDays']:
        n=d['contributionCount']
        level=0 if n==0 else 1 if n<=2 else 2 if n<=5 else 3 if n<=9 else 4
        parts.append(f'<rect x="{25+i*17}" y="{116+d["weekday"]*17}" width="14" height="14" rx="2" fill="{colors[level]}"><title>{html.escape(d["date"])}: {n} contributions</title></rect>')
parts.append('<text x="25" y="253" font-family="monospace" font-size="12" fill="#555">GitHub API view / 0 / 1–2 / 3–5 / 6–9 / 10+</text></svg>')
Path('assets/activity.svg').write_text(''.join(parts),encoding='utf-8')
