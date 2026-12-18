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
def require_anonymous_denial():
    token_url = ('https://ghcr.io/token?service=ghcr.io&'
                 'scope=repository:p4ul-m/watson-poool-chat-socket:pull')
    try:
        with urllib.request.urlopen(token_url, timeout=30) as response:
            token = json.load(response)['token']
        tags = urllib.request.Request(
            'https://ghcr.io/v2/p4ul-m/watson-poool-chat-socket/tags/list',
            headers={'Authorization': 'Bearer ' + token})
        with urllib.request.urlopen(tags, timeout=30) as response:
            if response.status == 200:
                raise SystemExit('Refusing publication: anonymous registry access is allowed')
            raise SystemExit('Unexpected anonymous registry response')
    except urllib.error.HTTPError as error:
        if error.code not in (403, 404):
            raise SystemExit(f'Anonymous registry check failed: HTTP {error.code}')
        print(f'Anonymous registry access denied: HTTP {error.code}')

require_anonymous_denial()
request = urllib.request.Request(
    'https://api.github.com/users/P4UL-M/packages/container/watson-poool-chat-socket',
    headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
             'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
try:
    with urllib.request.urlopen(request, timeout=30) as response:
        package = json.load(response)
except urllib.error.HTTPError as error:
    if error.code == 404 and a.allow_absent:
        print('Package not accessible before creation; post-publication private verification is required')
        raise SystemExit(0)
    raise SystemExit(f'Package visibility cannot be verified: HTTP {error.code}')
if package.get('visibility') != 'private':
    raise SystemExit('Refusing publication: existing package must be private')
print('GHCR package visibility verified private')
