#!/usr/bin/env python3
"""Record tested image identity and verify a registry pull matches it exactly."""
import json
import os
from pathlib import Path
import subprocess
import sys
mode, reference, output = sys.argv[1:4]
image = json.loads(subprocess.run(['docker', 'image', 'inspect', reference],
                                check=True, capture_output=True, text=True).stdout)[0]
labels = image['Config'].get('Labels', {})
if image['Architecture'] != 'amd64' or image['Os'] != 'linux':
    raise SystemExit('Expected linux/amd64 image')
if labels.get('org.opencontainers.image.revision') != os.environ['GITHUB_SHA']:
    raise SystemExit('Image source revision differs from this workflow')
if labels.get('org.opencontainers.image.source') != 'https://github.com/P4UL-M/Online-chat':
    raise SystemExit('Unexpected image source repository')
result = {'image_id': image['Id'], 'architecture': image['Architecture'],
          'os': image['Os'], 'source_revision': os.environ['GITHUB_SHA'],
          'production_source_revision': 'b21b5e87751add22296447cea2016627ae188b9e',
          'source_repository': 'https://github.com/P4UL-M/Online-chat',
          'run_url': 'https://github.com/P4UL-M/Online-chat/actions/runs/' + os.environ['GITHUB_RUN_ID']}
if mode == 'verify':
    expected = json.loads(Path(sys.argv[4]).read_text())
    if result['image_id'] != expected['image_id']:
        raise SystemExit('Registry image differs from the tested image')
    if '@sha256:' not in reference:
        raise SystemExit('Registry verification requires an immutable digest')
    visibility = json.loads(Path('package-policy.json').read_text())
    result.update(registry_reference=reference, package_visibility=visibility['package_visibility'],
                  source_repository_private=visibility['source_repository_private'],
                  anonymous_registry_http=visibility['anonymous_registry_http'],
                  tested_image_id=expected['image_id'], pulled_image_id=image['Id'])
elif mode != 'capture':
    raise SystemExit('Unknown metadata mode')
Path(output).write_text(json.dumps(result, indent=2) + '\n')
