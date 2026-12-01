# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Package the clean, qualified commit. Never publish or invent review evidence."""
from pathlib import Path, PurePosixPath
from io import BytesIO
import argparse, hashlib, json, subprocess, sys, zipfile

ROOT=Path(__file__).resolve().parents[1]
RECEIPTS=[
    'build/checks.json','build/project-checks.json','build/native-checks.json',
    'build/chart-pilot/fixture-checks.json','build/chart-pilot/browser-checks.json',
    'build/chart-pilot/interaction-checks.json','build/chart-pilot/pdf-checks.json',
    'build/character-guide/catalog-checks.json','build/character-guide/browser-checks.json',
    'build/character-guide/interaction-checks.json','build/release/release-checks.json',
    'build/release/size-checks.json','build/release/edge-checks.json','build/release/visual-review.json',
]
NOTICES=['OFL.txt','UNICODE-LICENSE.txt','NOTICE.md','FONTLOG.txt','RELEASE_NOTES.md']

def sha(data):return hashlib.sha256(data).hexdigest()
def read(path):return json.loads(Path(path).read_text('utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def safe_name(name):
    path=PurePosixPath(name)
    return bool(name) and not path.is_absolute() and '..' not in path.parts and '\\' not in name and ':' not in name

def zip_bytes(files):
    output=BytesIO()
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for name,data in sorted(files.items()):
            if not safe_name(name):raise ValueError('Unsafe archive member')
            info=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644 << 16
            archive.writestr(info,data,compresslevel=9)
    return output.getvalue()

def verify_directory(directory):
    manifest=read(directory/'release-manifest.json')
    expected=set(manifest['artifacts'])|{'release-manifest.json','SHA256SUMS.txt'}
    actual={p.name for p in directory.iterdir()}
    if actual!=expected:raise ValueError('Unexpected or missing release assets')
    for name,digest in manifest['artifacts'].items():
        if not safe_name(name) or '/' in name:raise ValueError('Unsafe release asset name')
        if sha((directory/name).read_bytes())!=digest:raise ValueError('Release asset checksum mismatch: '+name)
    sums=''.join(f'{sha((directory/name).read_bytes())}  {name}\n' for name in sorted(expected-{'SHA256SUMS.txt'}))
    if (directory/'SHA256SUMS.txt').read_text('utf-8')!=sums:raise ValueError('Release checksum list mismatch')
    return manifest

def package(output):
    if git('status','--porcelain').strip():raise RuntimeError('Commit the exact qualified source before packaging')
    release=read(ROOT/'release.json');version=release['version'];commit=git('rev-parse','HEAD').decode().strip()
    fonts={p.name:sha(p.read_bytes()) for p in (ROOT/'fonts').iterdir() if p.suffix in {'.ttf','.woff2'}}
    checks=read(ROOT/'build/release/release-checks.json')
    if checks.get('fonts')!=fonts:raise RuntimeError('Release checks do not identify these font bytes')
    if release['channel']=='stable' and checks.get('stable_blockers'):raise RuntimeError('Stable feedback gate is pending')
    evidence={}
    for name in RECEIPTS:
        data=(ROOT/name).read_bytes();report=read(ROOT/name)
        if report.get('status')!='PASS':raise RuntimeError('Required review did not pass: '+name)
        inputs=report.get('inputs',{})
        pairs=inputs.items() if isinstance(inputs,dict) else ((i['path'],i['sha256']) for i in inputs)
        for path,digest in pairs:
            if not safe_name(path) or sha((ROOT/path).read_bytes())!=digest:raise RuntimeError('Stale evidence input: '+path)
        public_report={key:value for key,value in report.items() if key not in {'missingFontTree'}}
        evidence[name.removeprefix('build/')]=(json.dumps(public_report,indent=2,ensure_ascii=False)+'\n').encode()
    # Word is deliberately a limitation, not a pass fabricated by another renderer.
    word=ROOT/'build/release/word-checks.json'
    if word.exists():
        if read(word).get('font_sha256')!=fonts['MoiraAstro-Regular.ttf']:raise RuntimeError('Word limitation receipt identifies different font bytes')
        evidence['release/word-checks.json']=word.read_bytes()
    for name in ['balanced','crowded']:
        path=ROOT/f'build/chart-pilot/MoiraAstro-{name}-chart-pilot.pdf'
        pdf_report=read(ROOT/'build/chart-pilot/pdf-checks.json')
        record=next(item for item in pdf_report['documents'] if item['fixture']==name)
        if record['sha256']!=sha(path.read_bytes()):raise RuntimeError('Reviewed chart PDF changed: '+name)
        evidence['specimens/'+path.name]=path.read_bytes()
    for path in (ROOT/'build/release').glob('size-*.png'):
        evidence['build/release/'+path.name]=path.read_bytes()
    evidence['build/release/beta-size-review.html']=(ROOT/'build/release/beta-size-review.html').read_bytes()
    for path in (ROOT/'fonts').iterdir():
        if path.suffix in {'.ttf','.woff2'}:evidence['fonts/'+path.name]=path.read_bytes()
    assets={name:(ROOT/name).read_bytes() for name in NOTICES}
    assets.update({p.name:p.read_bytes() for p in (ROOT/'fonts').iterdir() if p.suffix in {'.ttf','.woff2'}})
    assets['APPLICATION_MATRIX.md']=(ROOT/'docs/APPLICATION_MATRIX.md').read_bytes()
    assets['BETA_FEEDBACK.md']=(ROOT/'docs/BETA_FEEDBACK.md').read_bytes()
    guide_review=read(ROOT/'build/character-guide/browser-checks.json')
    chart_review=read(ROOT/'build/chart-pilot/browser-checks.json')
    qualification_counts='; '.join(f'{read(ROOT/report)["checks"]:,} {label}' for report,label in [
        ('build/checks.json','source/font checks'),('build/project-checks.json','project checks'),
        ('build/chart-pilot/fixture-checks.json','chart-fixture checks'),
        ('build/character-guide/catalog-checks.json','guide checks'),('build/release/release-checks.json','release-contract checks')])
    summary=[f'# Moira Astro {version} validation',f'Source commit: `{commit}`.',
        'The fonts preserve the frozen outlines, metrics, mappings, layout and meaning/access policies.',
        'Passed qualification: '+qualification_counts+'. Packaging integrity guards also run in release CI.',
        f'Browser review: {guide_review["browser_states"]} guide states, {guide_review["all_form_browser_previews"]} detail forms, {guide_review["exact_copy_routes"]} copy routes, {chart_review["browser_states"]} chart states and {guide_review["exact_container_pixel_cases"]+chart_review["exact_container_pixel_cases"]:,} exact TTF/WOFF2 glyph-pixel comparisons. Four-size and installed-Edge receipts record the actual runtime and sample counts.',
        'Windows GDI: exact face/name table, 746 glyph metrics and 184 BMP mappings; temporary resource removed. PDF: 872 checks, six visually inspected Letter-landscape pages and three exact focused/scrolled page comparisons.',
        f'Publication is gated on successful exact-commit [Font checks CI](https://github.com/{release["repository"]}/actions?query=workflow%3A%22Font+checks%22).',
        'Fresh Word qualification is environment-blocked by local licensing. macOS/Safari, Linux desktop, Adobe applications and physical printers remain untested. See APPLICATION_MATRIX.md.',
        'Stable promotion still requires genuine human beta-use feedback. Agent review and automated checks are not human acceptance.',
        'SHA-256 font identities:']
    summary.extend(f'- `{name}`: `{digest}`' for name,digest in sorted(fonts.items()))
    assets['VALIDATION.md']=('\n\n'.join(summary)+'\n').encode()
    prefix=f'MoiraAstro-{version}/'
    assets[f'MoiraAstro-{version}-source.zip']=git('archive','--format=zip','--prefix='+prefix,commit)
    assets[f'MoiraAstro-{version}-validation.zip']=zip_bytes(evidence)
    manifest={'schema_version':1,'version':version,'channel':release['channel'],'source_commit':commit,
              'fonts':fonts,'artifacts':{name:sha(data) for name,data in sorted(assets.items())},
              'evidence':{name:sha(data) for name,data in sorted(evidence.items())},
              'stable_blockers':checks.get('stable_blockers',[])}
    assets['release-manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    assets['SHA256SUMS.txt']=''.join(f'{sha(data)}  {name}\n' for name,data in sorted(assets.items())).encode()
    output.mkdir(parents=True,exist_ok=False)
    for name,data in assets.items():(output/name).write_bytes(data)
    verify_directory(output)
    print(f'PASS: {len(assets)} release assets; exact commit {commit}; all checksums verified')
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path)
    args=parser.parse_args();package(args.output or ROOT/'dist'/read(ROOT/'release.json')['version'])
