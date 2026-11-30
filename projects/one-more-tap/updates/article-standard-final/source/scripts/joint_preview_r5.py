from pathlib import Path
p=Path('scripts/joint_evidence_r5.py');s=p.read_text().replace('import bpy,json,hashlib','import bpy,json,hashlib,sys')
s=s.replace("for actor,frame in [('ADA',108),('ADA',254),('JO',154),('JO',280),('JO',320),('JO',338)]:", "preview='preview' in sys.argv\nstates=[('ADA',108),('ADA',254),('JO',338)] if preview else [('ADA',108),('ADA',254),('JO',154),('JO',280),('JO',320),('JO',338)]\nfor actor,frame in states:")
s=s.replace("for label,offset in [('front',(0,-4,.08)),('side',(-4,0,.08)),('rear',(0,4,.08))]:", "for label,offset in ([('side',(-4,0,.08))] if preview else [('front',(0,-4,.08)),('side',(-4,0,.08)),('rear',(0,4,.08))]):")
s=s.replace("(out/'receipt.json')","(out/('preview-receipt.json' if preview else 'receipt.json'))");p.write_text(s)
