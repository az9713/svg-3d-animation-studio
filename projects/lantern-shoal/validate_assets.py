from pathlib import Path
import re,json,xml.etree.ElementTree as ET,resvg_py
R=Path(__file__).resolve().parent
report={}
for p in (R/'svg').glob('*.svg'):
 root=ET.parse(p).getroot();ids=[e.attrib['id'] for e in root.iter() if 'id' in e.attrib]
 report[p.name]=dict(unique_ids=len(ids)==len(set(ids)),unresolved_references=sorted(set(re.findall(r'url\(#([^)]*)\)',p.read_text()))-set(ids)),viewbox=root.attrib['viewBox'],embedded_raster=any(e.tag.endswith('image') for e in root.iter()))
assert all(v['unique_ids'] and not v['unresolved_references'] and not v['embedded_raster'] for v in report.values())
# Representative editable color change, isolated from the production masters.
edited=(R/'svg'/'dad-body.svg').read_text().replace('#edb83b','#6eb7bf')
(R/'checks'/'editable-coat-example.svg').write_text(edited);(R/'checks'/'editable-coat-example.png').write_bytes(resvg_py.svg_to_bytes(svg_string=edited))
(R/'svg-structure-qa.json').write_text(json.dumps(report,indent=2));print(len(report),'SVG structure checks passed; representative coat edit exported')
