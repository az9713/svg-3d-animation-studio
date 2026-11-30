from pathlib import Path
p=Path('scripts/build.py');s=p.read_text().replace('(326,xf),(330,xf),(334,1.35),(340,.27)', '(326,xf),(330,xf),(334,1.35),(340,.27)')
# Free shoe makes its final rung placement clear of the other shoe before the pelvis transfer.
s=s.replace('(256,xf),(330,xf),(334,1.35),(340,.27)', '(256,xf),(316,xf),(322,1.60),(328,1.45),(332,1.35),(340,.27)')
s=s.replace('(328,-.20),(334,-.10),(340,0)', '(328,-.35),(332,-.30),(336,-.10),(340,0)')
p.write_text(s)
p=Path('scripts/hem_audit_r5.py');s=p.read_text();s=s.replace("D=Path(__file__).resolve().parents[1];S=bpy.context.scene;args=", "D=Path(__file__).resolve().parents[1];S=bpy.context.scene\n# Only skirt/hem geometry is queried here; unrelated grip bores cannot change these measurements.\nfor ob in bpy.data.objects:\n for mod in ob.modifiers:\n  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=False\nargs=")
p.write_text(s)
