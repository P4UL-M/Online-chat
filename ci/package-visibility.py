#!/usr/bin/env python3
"""Allow public images only for verified public source; record actual visibility."""
import argparse
import json
import os
from pathlib import Path
import urllib.error
import urllib.request

REPOSITORY = 'P4UL-M/Online-chat'
PACKAGE = 'watson-poool-chat-socket'


def check_policy(repository, package, anonymous_status):
    if repository.get('full_name', '').lower() != REPOSITORY.lower():
        raise ValueError('Unexpected source repository')
    private = repository.get('private')
    if not isinstance(private, bool):
        raise ValueError('Source repository visibility is unknown')
    visibility = package.get('visibility') if package is not None else None
    if package is not None and visibility not in {'public', 'private'}:
        raise ValueError('Package visibility is unknown')
    if private and (anonymous_status == 200 or visibility == 'public'):
        raise ValueError('Private source requires a private package and anonymous denial')
    if visibility == 'private' and anonymous_status == 200:
        raise ValueError('Package claims private visibility but anonymous access succeeds')
    return {'source_repository': REPOSITORY, 'source_repository_private': private,
            'package_name': PACKAGE, 'package_visibility': visibility,
            'anonymous_registry_http': anonymous_status}


def anonymous_status():
    token_url = ('https://ghcr.io/token?service=ghcr.io&'
                 f'scope=repository:p4ul-m/{PACKAGE}:pull')
    try:
        with urllib.request.urlopen(token_url, timeout=30) as response:
            token = json.load(response)['token']
        request = urllib.request.Request(f'https://ghcr.io/v2/p4ul-m/{PACKAGE}/tags/list',
                                         headers={'Authorization': 'Bearer ' + token})
        with urllib.request.urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise ValueError('Unexpected anonymous registry response')
            return 200
    except urllib.error.HTTPError as error:
        if error.code not in (403, 404):
            raise ValueError(f'Anonymous registry check failed: HTTP {error.code}')
        return error.code


def github(path):
    request = urllib.request.Request('https://api.github.com/' + path,
        headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--allow-absent', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        repository = github('repos/' + REPOSITORY)
        status = anonymous_status()
        try:
            package = github(f'users/P4UL-M/packages/container/{PACKAGE}')
        except urllib.error.HTTPError as error:
            if error.code == 404 and args.allow_absent:
                package = None
            else:
                raise ValueError(f'Package visibility cannot be verified: HTTP {error.code}')
        result = check_policy(repository, package, status)
    except (ValueError, urllib.error.HTTPError) as error:
        parser.exit(1, str(error) + '\n')
    if args.output:
        if result['package_visibility'] is None:
            parser.exit(1, 'Cannot record an unverified package visibility\n')
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
