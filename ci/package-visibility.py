#!/usr/bin/env python3
"""Refuse publishing to an existing non-private GHCR package."""
import argparse
import json
import os
import urllib.error
import urllib.request
p = argparse.ArgumentParser()
p.add_argument('--allow-absent', action='store_true')
a = p.parse_args()
request = urllib.request.Request(
    'https://api.github.com/users/P4UL-M/packages/container/poool-chat-socket',
    headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
             'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
try:
    with urllib.request.urlopen(request, timeout=30) as response:
        package = json.load(response)
except urllib.error.HTTPError as error:
    if error.code == 404 and a.allow_absent:
        print('Package absent; first GHCR publication defaults to private')
        raise SystemExit(0)
    raise SystemExit(f'Package visibility cannot be verified: HTTP {error.code}')
if package.get('visibility') != 'private':
    raise SystemExit('Refusing publication: existing package must be private')
print('GHCR package visibility verified private')
