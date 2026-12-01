# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Build the candidate's four-size visual acceptance sheets; no font edits."""
from pathlib import Path
import html,json
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parents[1]

def run():
    catalog=json.loads((ROOT/'guide/assets/catalog.json').read_text('utf-8'))
    font=TTFont(ROOT/'fonts/MoiraAstro-Regular.ttf',recalcTimestamp=False)
    rows=[]
    for entry in catalog['entries']:
        preview=entry['preview'];features=preview['features'];advance=font['hmtx'][entry['glyph_name']][0]/font['head'].unitsPerEm
        label=html.escape(entry['name']+' · '+entry['form_label']);glyph=html.escape(entry['glyph_name'],quote=True)
        cells=''.join(f'<td><span data-glyph="{glyph}" data-advance="{advance}" data-size="{size}" style="font-size:{size}px;font-feature-settings:\'dlig\' {int(features["dlig"])},\'zero\' {int(features["zero"])}">{html.escape(preview["text"])}</span></td>' for size in [14,18,24,32])
        rows.append(f'<tr style="scroll-margin-top:64px"><th scope="row">{label}<small>{glyph}</small></th>{cells}</tr>')
    template='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Moira Astro beta acceptance</title>
<style>@font-face{font-family:Moira;src:url('../../fonts/MoiraAstro-Regular.woff2')}*{box-sizing:border-box}body{margin:24px;background:#faf9f4;color:#18271f;font:13px/1.5 system-ui}h1{margin:0}p{max-width:90ch}table{width:100%;table-layout:fixed;border-collapse:collapse}th,td{padding:8px;border-bottom:1px solid #d7dcd4;text-align:left;height:64px}th{font-weight:400;width:36%}small{display:block;color:#526157;font-size:10px}td{width:16%}span{display:inline-block;white-space:pre;font-family:Moira;font-synthesis:none;line-height:1.5}thead{position:sticky;top:0;background:#faf9f4}body.dark{background:#14241c;color:#f6f4e9}body.dark thead{background:#14241c}body.dark small{color:#afc1b3}</style>
<h1>Moira Astro VERSION</h1><p>All 745 usable forms. 14 px is a stress size; 18, 24 and 32 px are intended review sizes. A dense historical sigil may need 24–32 px. Exact identifiers and witness/model policies remain in the character guide. Automated-agent review; human beta-use feedback is separate.</p><table><thead><tr><th>Meaning / form / glyph</th><th>14 px stress</th><th>18 px</th><th>24 px</th><th>32 px</th></tr></thead><tbody>ROWS</tbody></table>
<script>window.betaAudit=async()=>{await document.fonts.ready;await document.fonts.load('32px Moira');const rows=[...document.querySelectorAll('span[data-glyph]')].map(e=>({glyph:e.dataset.glyph,size:+e.dataset.size,advance:e.getBoundingClientRect().width,expected:+e.dataset.advance*+e.dataset.size,clipped:e.getBoundingClientRect().width>e.parentElement.clientWidth-16}));return{status:'MEASURED',fonts:[...document.fonts].map(f=>({family:f.family,status:f.status})),forms:rows.length/4,samples:rows.length,failures:rows.filter(r=>Math.abs(r.advance-r.expected)>.05||r.clipped),userAgent:navigator.userAgent}};</script>'''
    version=json.loads((ROOT/'release.json').read_text('utf-8'))['version']
    target=ROOT/'build/release/beta-size-review.html';target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(template.replace('VERSION',version).replace('ROWS',''.join(rows)),encoding='utf-8')
    print('Built all-form 14/18/24/32 px beta review sheet')

if __name__=='__main__':run()
