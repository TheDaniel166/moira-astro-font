# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Create a local Word QA document with explicit all-ligature runs.

This writes DOCX/expectations only. Open/export the document in native Word.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import hashlib,json,zipfile
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/release'

def run(text,font='Arial',size=18,ligatures=False):
    properties=f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:cs="{font}"/><w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    if ligatures:properties+='<w14:ligatures w14:val="all"/>'
    return f'<w:r><w:rPr>{properties}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'

def para(text,font='Arial',size=18,ligatures=False):
    return '<w:p><w:pPr><w:spacing w:after="40"/></w:pPr>'+run(text,font,size,ligatures)+'</w:p>'

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    catalog=json.loads((ROOT/'guide/assets/catalog.json').read_text('utf-8'))
    rows=[]
    for entry in catalog['entries']:
        routes=entry['routes']
        route=next((r for kind in ['word_alias','token','unicode'] for r in routes if r['kind']==kind),None)
        if not route:continue
        rows.append({'glyph':entry['glyph_name'],'name':entry['name'],'text':route['text'],'kind':route['kind']})
    cells=[]
    for row in rows:
        cell='<w:tc><w:tcPr><w:tcW w:w="3120" w:type="dxa"/></w:tcPr>'
        cell+=para(row['text'],'Moira Astro',36,True)+para(row['name'],size=16)+para(row['glyph'],size=12)+'</w:tc>'
        cells.append(cell)
    table='<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'+('<w:gridCol w:w="3120"/>'*3)+'</w:tblGrid>'
    for offset in range(0,len(cells),3):table+='<w:tr><w:trPr><w:cantSplit/></w:trPr>'+''.join(cells[offset:offset+3])+'</w:tr>'
    table+='</w:tbl>'
    title='Moira Astro '+catalog['font_version']+' — native Word specimen'
    body=para(title,size=30)+para('All-ligature mode. Exact recommended Word aliases are used when available. Rendering construction; no personal chart data.',size=18)+table
    body+='<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="720" w:right="1440" w:bottom="720" w:left="1440"/></w:sectPr>'
    document='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" mc:Ignorable="w14"><w:body>'+body+'</w:body></w:document>'
    types='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'
    rels='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'
    core='<?xml version="1.0" encoding="UTF-8"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>'+escape(title)+'</dc:title><dc:creator>Moira Astro validation</dc:creator><cp:lastModifiedBy>Moira Astro validation</cp:lastModifiedBy></cp:coreProperties>'
    target=OUT/'MoiraAstro-Word-beta.docx'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as archive:
        for name,text in {'[Content_Types].xml':types,'_rels/.rels':rels,'word/document.xml':document,'docProps/core.xml':core}.items():archive.writestr(name,text)
    result={'font_version':catalog['font_version'],'font_sha256':hashlib.sha256((ROOT/'fonts/MoiraAstro-Regular.ttf').read_bytes()).hexdigest(),'document':target.name,'entries':rows,'omissions':[{'glyph':e['glyph_name'],'reason':'Feature-only slashed zero requires a zero feature control; not claimed for Word'} for e in catalog['entries'] if not any(r['kind'] in ['unicode','token','word_alias'] for r in e['routes'])]}
    (OUT/'word-expectations.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Wrote {len(rows)} Word forms and {len(result["omissions"])} explicit feature-only omission: {target}')
