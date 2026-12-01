# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""One source of release naming; repertoire and layout remain separately frozen."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
RELEASE = json.loads((ROOT / 'release.json').read_text('utf-8'))
VERSION = RELEASE['version']
FONT_REVISION = RELEASE['font_revision']
UNIQUE_ID = RELEASE['unique_id']
VERSION_STRING = f'Version {FONT_REVISION:.3f}; Moira Astro {VERSION}'
