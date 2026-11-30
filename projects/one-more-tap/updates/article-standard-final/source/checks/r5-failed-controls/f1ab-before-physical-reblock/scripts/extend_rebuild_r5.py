from pathlib import Path
p=Path('scripts/rebuild_verify.py');s=p.read_text().replace("'isolated-rebuild'","'isolated-rebuild-r5'")
s=s.replace("shutil.copy2(D/'scripts'/'build.py',T/'scripts'/'build.py');", "shutil.copy2(D/'scripts'/'build.py',T/'scripts'/'build.py');shutil.copy2(D/'scripts'/'reconstruct_r5.py',T/'scripts'/'reconstruct_r5.py');shutil.copytree(D/'references'/'r5',T/'references'/'r5',dirs_exist_ok=True);")
s=s.replace("poses=[]", "poses=[];deformed=[]")
s=s.replace(" materials=[]", "  evaluated=[]\n  for ob in sorted(bpy.data.objects,key=lambda x:x.name):\n   if ob.type=='MESH' and ob.name.startswith(('ADA continuous','JO continuous','ADA fluted')):\n    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();evaluated.append([ob.name,hashlib.sha256(str([vals(v.co) for v in me.vertices]).encode()).hexdigest()]);ev.to_mesh_clear()\n  deformed.append([f,evaluated])\n materials=[]")
s=s.replace("'geometry':geometry,'poses':poses", "'geometry':geometry,'poses':poses,'deformed_meshes':deformed")
s=s.replace("'rebuild-check.json'","'rebuild-check-r5.json'");p.write_text(s)
s=Path('scripts/tool_hanger_audit.py').read_text().replace("['JO thigh-1','JO thigh1','JO shin-1','JO shin1']","['JO continuous pelvis articulated legs']").replace('tool-hanger-r4','tool-hanger-r5');Path('scripts/tool_hanger_audit_r5.py').write_text(s)
