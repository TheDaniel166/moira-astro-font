# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Release naming, immutable v1 contract, and honest stable-promotion gate."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import hashlib, json, re
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads(Path(path).read_text('utf-8'))

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def projection(path):
    data=read(path); data.pop('version',None)
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest()

def stable_blockers(acceptance, fonts):
    blockers=[]
    if acceptance.get('blocking_issues'): blockers.append('Unresolved blocking issues')
    if acceptance.get('candidate_fonts') != fonts: blockers.append('Feedback does not identify these candidate bytes')
    accepted=[item for item in acceptance.get('human_beta_feedback',[]) if
        item.get('accepted') is True and item.get('reviewer_kind')=='human' and item.get('source')
        and item.get('tested_fonts')==fonts and item.get('applications') and not item.get('blocking_issues')]
    if not accepted: blockers.append('No accepted human beta-use report for these exact font files')
    return blockers

def run():
    results=[]
    def check(name,ok):
        results.append({'name':name,'passed':bool(ok)})
        if not ok: raise AssertionError(name)
    release=read(ROOT/'release.json'); freeze=read(ROOT/release['contract']); acceptance=read(ROOT/'release-acceptance.json')
    check('Release naming matches channel',bool(re.fullmatch(r'1\.0\.0-beta\.[1-9][0-9]*',release['version'])) if release['channel']=='beta' else release['channel']=='stable' and release['version']=='1.0.0')
    check('Immutable prior font contract',sha(ROOT/'source/baseline-contract.json')==freeze['baseline_contract_sha256'])
    check('Frozen v1 route/meaning/model contract',projection(ROOT/'entry-map.json')==freeze['registry_projection_sha256'])
    check('Frozen compatibility aliases',projection(ROOT/'aliases.json')==freeze['aliases_projection_sha256'])
    fonts={p.name:sha(p) for p in (ROOT/'fonts').glob('*') if p.suffix in {'.ttf','.woff2'}}
    if release['channel']=='beta':
        check('Acceptance identifies the exact candidate',fonts==acceptance['candidate_fonts'] and acceptance['candidate_version']==release['version'])
    else:
        check('Stable release names the genuinely tested beta bytes',release.get('qualified_beta_fonts')==acceptance['candidate_fonts'] and bool(re.fullmatch(r'1\.0\.0-beta\.[1-9][0-9]*',acceptance['candidate_version'])))
    for extension in ['ttf','woff2']:
        with TTFont(ROOT/f'fonts/MoiraAstro-Regular.{extension}',recalcTimestamp=False) as font:
            check(extension+' candidate version',font['name'].getDebugName(5)==f"Version {release['font_revision']:.3f}; Moira Astro {release['version']}")
            check(extension+' fresh unique font identity',font['name'].getDebugName(3)==release['unique_id'])
            cmap=font.getBestCmap()
            check(extension+' preserved Sun/Moon/zero defaults',(cmap[0x2609],cmap[0x263E],cmap[48])==(freeze['defaults']['sun'],freeze['defaults']['moon'],freeze['defaults']['zero']))
    qualified_fonts=fonts if release['channel']=='beta' else release['qualified_beta_fonts']
    blockers=stable_blockers(acceptance,qualified_fonts)
    check('Stable releases require actual beta feedback',release['channel']!='stable' or not blockers)
    # Synthetic fixtures exercise the gate; they are never release acceptance.
    sample={'candidate_fonts':fonts,'blocking_issues':[],'human_beta_feedback':[
        {'accepted':True,'reviewer_kind':'human','source':'synthetic-gate-fixture','tested_fonts':fonts,'applications':['fixture application'],'blocking_issues':[]}]}
    check('Gate admits complete synthetic evidence',not stable_blockers(sample,fonts))
    sample['blocking_issues']=['synthetic unresolved defect']
    check('Unresolved issues block stable promotion',bool(stable_blockers(sample,fonts)))
    sample['blocking_issues']=[]
    sample['candidate_fonts']={}
    check('Candidate identity cannot be omitted',bool(stable_blockers(sample,fonts)))
    sample['candidate_fonts']=fonts
    sample['human_beta_feedback'][0]['reviewer_kind']='automation'
    check('Automated checks cannot masquerade as human feedback',bool(stable_blockers(sample,fonts)))
    sample['human_beta_feedback'][0]['reviewer_kind']='human'; sample['human_beta_feedback'][0]['tested_fonts']={}
    check('Feedback cannot be reused for different font bytes',bool(stable_blockers(sample,fonts)))
    target=ROOT/'build/release/release-checks.json';target.parent.mkdir(parents=True,exist_ok=True)
    report={'status':'PASS','version':release['version'],'checks':len(results),'results':results,
            'inputs':{p:sha(ROOT/p) for p in ['release.json','release-acceptance.json','source/v1-contract.json','source/baseline-contract.json','entry-map.json','aliases.json']},
            'fonts':fonts,'stable_blockers':blockers}
    target.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'PASS: {len(results)} release checks; v1 contract unchanged; release naming and stable-feedback gate verified')
    return report

if __name__=='__main__': run()
