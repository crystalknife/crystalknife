"""Fetches the public contribution calendar for the profile into data/contributions.json.

Runs in GitHub Actions with the workflow's GITHUB_TOKEN (read-only use of public data).
Standard library only. Run: GITHUB_TOKEN=... python3 scripts/fetch_stats.py
"""

import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGIN = json.loads((ROOT / 'profile.json').read_text())['handle']

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""


def main() -> None:
    token = os.environ['GITHUB_TOKEN']
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': QUERY, 'variables': {'login': LOGIN}}).encode(),
        headers={'Authorization': f'bearer {token}', 'Content-Type': 'application/json', 'User-Agent': 'profile-build'},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if 'errors' in body:
        raise SystemExit(f'GitHub API error: {body["errors"]}')
    cal = body['data']['user']['contributionsCollection']['contributionCalendar']
    out = {
        'total': cal['totalContributions'],
        'weeks': [
            [{'date': d['date'], 'count': d['contributionCount'], 'level': d['contributionLevel']} for d in w['contributionDays']]
            for w in cal['weeks']
        ],
    }
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data/contributions.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print(f'{out["total"]} contributions over {len(out["weeks"])} weeks')


if __name__ == '__main__':
    main()
