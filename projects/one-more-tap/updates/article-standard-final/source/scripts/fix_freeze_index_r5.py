from pathlib import Path
p=Path('scripts/freeze_index_r5.py');s=p.read_text().replace("'original_relative_path':str(p.relative_to(snap))","'original_relative_path':str(p.relative_to(snap)) if p.relative_to(snap).parts[0] in ['scripts','svg','references','One More Tap.blend'] else str(Path('checks')/p.relative_to(snap))");p.write_text(s)
