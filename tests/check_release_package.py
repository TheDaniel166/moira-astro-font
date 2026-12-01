# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Exercise packaging integrity without needing desktop-review artifacts in CI."""
from pathlib import Path
import importlib.util, json, tempfile, zipfile
from io import BytesIO

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('package_release',ROOT/'tooling/package_release.py')
package=importlib.util.module_from_spec(spec);spec.loader.exec_module(package)

def run():
    checks=0
    def check(name,condition):
        nonlocal checks
        assert condition,name
        checks+=1
    for name in ['../escape','/absolute','C:/drive','nested/../escape','a\\b','']:
        check('Reject unsafe path '+name,not package.safe_name(name))
    data={'source/font.ttx':b'fixture source','OFL.txt':b'fixture license'}
    first=package.zip_bytes(data)
    check('Deterministic source-independent evidence ZIP',first==package.zip_bytes(dict(reversed(list(data.items())))))
    with zipfile.ZipFile(BytesIO(first)) as archive:
        check('Archive preserves exact payloads',all(archive.read(k)==v for k,v in data.items()))
    with tempfile.TemporaryDirectory() as temporary:
        folder=Path(temporary);payload=b'fixture font';(folder/'font.ttf').write_bytes(payload)
        manifest={'version':'test','artifacts':{'font.ttf':package.sha(payload)}}
        (folder/'release-manifest.json').write_text(json.dumps(manifest),encoding='utf-8')
        names=['font.ttf','release-manifest.json']
        (folder/'SHA256SUMS.txt').write_text(''.join(f'{package.sha((folder/n).read_bytes())}  {n}\n' for n in names),encoding='utf-8')
        check('Accept exact prepared directory',package.verify_directory(folder)==manifest)
        (folder/'font.ttf').write_bytes(b'changed')
        try:package.verify_directory(folder)
        except ValueError:check('Reject changed font bytes',True)
        else:raise AssertionError('Corrupt bytes accepted')
        (folder/'font.ttf').write_bytes(payload);(folder/'private.txt').write_text('not a release artifact')
        try:package.verify_directory(folder)
        except ValueError:check('Reject unlisted private or extra files',True)
        else:raise AssertionError('Unlisted asset accepted')
    print(f'PASS: {checks} release packaging checks')

if __name__=='__main__':run()
