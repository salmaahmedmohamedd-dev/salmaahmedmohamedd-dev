"""Draws the two statistics cards from GitHub's own data. Run weekly by .github/workflows/stats.yml.

With GITHUB_TOKEN set it asks the GitHub API and refreshes data/stats.json. Without it, it redraws from that file.
If anything fails it stops before writing, so the last good images stay in place.
"""
import datetime as dt
import json
import os
import urllib.request
from draw import *

USER = os.environ.get('PROFILE_USER', 'salmaahmedmohamedd-dev')
# Left out of the languages chart: the team project, and this repository, whose scripts only draw the profile.
SKIP = {'Rental-Manager', USER}
DATA = ROOT / 'data' / 'stats.json'
QUERY = '''query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){nodes{name languages(first:20){edges{size node{name}}}}}}}'''


def fetch(token):
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': QUERY, 'variables': {'u': USER}}).encode(),
                                 {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json', 'User-Agent': USER})
    with urllib.request.urlopen(req, timeout=30) as r:
        reply = json.load(r)
    if reply.get('errors') or not reply.get('data', {}).get('user'):
        raise SystemExit(f'GitHub API error: {reply.get("errors")}')
    u = reply['data']['user']
    cal = u['contributionsCollection']['contributionCalendar']
    langs = {}
    for repo in u['repositories']['nodes']:
        if repo['name'] in SKIP:
            continue
        for e in repo['languages']['edges']:
            langs[e['node']['name']] = langs.get(e['node']['name'], 0) + e['size']
    return {'date': dt.date.today().isoformat(), 'total': cal['totalContributions'],
            'days': {d['date']: d['contributionCount'] for w in cal['weeks'] for d in w['contributionDays'] if d['contributionCount']}, 'languages': langs}


def draw(s):
    end = dt.date.fromisoformat(s['date'])
    when = f'{end.day} {end:%B %Y}'
    weeks = [0] * 20
    for d, n in s['days'].items():
        i = 19 - (end - dt.date.fromisoformat(d)).days // 7
        if 0 <= i < 20:
            weeks[i] += n
    b = display(f'{s["total"]:,}', 22, 74, 58, INK, 800, 104)
    b += text('contributions in the last year', 23, 102, 15.5, MUTED, wght=540)
    top = max(max(weeks), 1)
    for i, n in enumerate(weeks):
        h = 4 if n == 0 else 8 + 58 * n / top
        b += rect(22 + i * 18.4, 190 - h, 13, h, LINE if n == 0 else PINK if n == top else ROSE if i == 19 else MUTED, 3)
    b += text('One bar per week, last 20 weeks', 23, 214, 13.5, MUTED) 
    act = svg(410, 232, f'{s["total"]} contributions in the last year, as of {when}', b, bg=DARK)

    total = sum(s['languages'].values()) or 1
    ranked = sorted(s['languages'].items(), key=lambda x: -x[1])
    rows = ranked[:5]
    other = total - sum(v for _, v in rows)
    if other:
        rows.append(('Other', other))
    b = text('Languages in my public repositories', 22, 36, 18, INK, wght=680)
    widest = rows[0][1]
    for i, (n, v) in enumerate(rows):
        y = 56 + i * 24
        b += text(n, 22, y + 12, 14.5, INK, wght=560) + rect(122, y, max(4, 208 * v / widest), 14, PINK if i == 0 else MUTED, 4)
        b += text(f'{100 * v / total:.0f}%', 388, y + 12, 14.5, MUTED, wght=560, anchor='end')
    b += text(f'By code size, without the team project. {when}.', 23, 214, 13.5, MUTED)
    lan = svg(410, 232, 'Languages in my public repositories: ' + ', '.join(f'{n} {100 * v / total:.0f}%' for n, v in rows) + f'. As of {when}, without the team project.', b, bg=DARK)
    save('stats-activity.svg', act)
    save('stats-languages.svg', lan)


token = os.environ.get('GITHUB_TOKEN')
if token:
    stats = fetch(token)
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps(stats, indent=1) + '\n')
else:
    stats = json.loads(DATA.read_text())
draw(stats)
