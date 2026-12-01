# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Publish explicit release assets through the GitHub API, using Git credentials.

The connected GitHub tools do not expose release/asset uploads. Credentials
stay in process memory and are never logged or saved in the project.
"""
from pathlib import Path
import argparse,json,os,subprocess,urllib.request,urllib.parse,urllib.error
from package_release import verify_directory

ROOT=Path(__file__).resolve().parents[1]
REPO='TheDaniel166/moira-astro-font'

def credentials():
    environment={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'never'}
    answer=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\npath='+REPO+'.git\n\n',text=True,capture_output=True,env=environment,timeout=30)
    if answer.returncode:raise RuntimeError('GitHub credentials are unavailable for release publication')
    fields=dict(line.split('=',1) for line in answer.stdout.splitlines() if '=' in line)
    if not fields.get('password'):raise RuntimeError('GitHub credentials did not contain a usable token')
    return fields['password']

def request(token,url,method='GET',body=None,mime='application/json'):
    assert urllib.parse.urlparse(url).hostname in {'api.github.com','uploads.github.com'}
    data=json.dumps(body).encode('utf-8') if isinstance(body,dict) else body
    headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'Moira-Astro-release','Content-Type':mime}
    try:
        with urllib.request.urlopen(urllib.request.Request(url,data=data,headers=headers,method=method),timeout=120) as result:return json.load(result)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f'GitHub release API returned HTTP {error.code}') from None

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish',action='store_true');parser.add_argument('--directory',type=Path)
    args=parser.parse_args();token=credentials();api=f'https://api.github.com/repos/{REPO}'
    if not args.publish:
        repository=request(token,api)
        print('GitHub release authentication ready; repository write access:',repository.get('permissions',{}).get('push',False))
    else:
        if not args.directory:raise RuntimeError('An exact prepared release directory is required')
        metadata=json.loads((ROOT/'release.json').read_text('utf-8'))
        manifest=verify_directory(args.directory)
        assert manifest['version']==metadata['version'] and manifest['source_commit']
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==manifest['source_commit']
        if subprocess.check_output(['git','status','--porcelain'],cwd=ROOT).strip():raise RuntimeError('Release source must be clean')
        remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()[0]
        if remote!=manifest['source_commit']:raise RuntimeError('Release commit is not the published main commit')
        runs=request(token,api+'/actions/runs?head_sha='+manifest['source_commit']+'&per_page=100')['workflow_runs']
        relevant=sorted([r for r in runs if r['path']=='.github/workflows/font-checks.yml'],key=lambda r:r['id'],reverse=True)
        if not relevant or relevant[0]['status']!='completed' or relevant[0]['conclusion']!='success':raise RuntimeError('Exact-commit Font checks CI must pass before publication')
        if metadata['channel']=='stable' and manifest.get('stable_blockers'):raise RuntimeError('Human beta feedback is still required')
        tag='v'+metadata['version']
        existing=request(token,api+'/releases?per_page=100')
        if any(item['tag_name']==tag for item in existing):raise RuntimeError('This release already exists; refusing to replace published assets')
        notes=(args.directory/'RELEASE_NOTES.md').read_text('utf-8')
        release=request(token,api+'/releases','POST',{'tag_name':tag,'target_commitish':manifest['source_commit'],'name':'Moira Astro '+metadata['version'],'body':notes,'draft':True,'prerelease':metadata['channel']!='stable'})
        upload=release['upload_url'].split('{')[0]
        for path in sorted(args.directory.iterdir()):
            if path.is_file():
                request(token,upload+'?name='+urllib.parse.quote(path.name),'POST',path.read_bytes(),'application/octet-stream')
                print('Uploaded',path.name)
        published=request(token,api+'/releases/'+str(release['id']),'PATCH',{'draft':False})
        print('Published',published['html_url'])
