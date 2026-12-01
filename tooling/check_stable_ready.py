# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Audit promotion prerequisites. Never publish 1.0 or invent missing feedback."""
from pathlib import Path
import argparse, importlib.util, json, sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('release_checks',ROOT/'tests/check_release.py')
checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--acceptance',type=Path,default=ROOT/'release-acceptance.json')
    args=parser.parse_args()
    fonts={p.name:checks.sha(p) for p in (ROOT/'fonts').glob('*') if p.suffix in {'.ttf','.woff2'}}
    release=checks.read(ROOT/'release.json')
    blockers=checks.stable_blockers(checks.read(args.acceptance),release.get('qualified_beta_fonts',fonts))
    if blockers:
        print('STABLE PROMOTION PENDING:')
        for blocker in blockers: print('- '+blocker)
        sys.exit(2)
    print('Stable promotion evidence accepted. Prepare 1.0.0 metadata and rerun the release checks before publishing.')
