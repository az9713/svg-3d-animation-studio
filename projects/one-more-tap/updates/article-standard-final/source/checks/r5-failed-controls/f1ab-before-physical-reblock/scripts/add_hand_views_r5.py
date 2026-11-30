from pathlib import Path
p=Path('scripts/actor_evidence_r5.py');s=p.read_text();s=s.replace("if not preview:\n for f in", """if not preview:
 for actor,side in [('ADA',1),('JO',-1)]:
  S.frame_set(344);visible(actor);h=bpy.data.objects[actor+' glove'+str(side)];target=h.matrix_world.translation;R=h.matrix_world.to_3x3()
  view(actor.lower()+'-glove-palm-oblique',target+R@Vector((.4,-1.4,.45)),target,.65);view(actor.lower()+'-glove-dorsal',target+R@Vector((-.3,1.4,.25)),target,.65)
 for f in""");p.write_text(s)
