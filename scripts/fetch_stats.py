"""Fetches the contribution calendar, the year's contribution types and the language mix of my own
public repositories into data/contributions.json. The contribution radar is drawn from these numbers.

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
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      nodes { languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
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
    user = body['data']['user']
    cc = user['contributionsCollection']
    cal = cc['contributionCalendar']
    langs: dict[str, int] = {}
    repos = user['repositories']['nodes']
    for repo in repos:
        for e in repo['languages']['edges']:
            langs[e['node']['name']] = langs.get(e['node']['name'], 0) + e['size']
    out = {
        'total': cal['totalContributions'],
        'weeks': [
            [{'date': d['date'], 'count': d['contributionCount'], 'level': d['contributionLevel']} for d in w['contributionDays']]
            for w in cal['weeks']
        ],
        # contribution types in the same 12 months as the calendar
        'types': {
            'commits': cc['totalCommitContributions'],
            'pull requests': cc['totalPullRequestContributions'],
            'issues': cc['totalIssueContributions'],
            'code reviews': cc['totalPullRequestReviewContributions'],
            'new repos': cc['totalRepositoryContributions'],
            'private': cc['restrictedContributionsCount'],
        },
        # bytes of code per language across my own public, non-fork repositories
        'languages': dict(sorted(langs.items(), key=lambda kv: -kv[1])),
        'repos': len(repos),
    }
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data/contributions.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print(f'{out["total"]} contributions over {len(out["weeks"])} weeks')


if __name__ == '__main__':
    main()
