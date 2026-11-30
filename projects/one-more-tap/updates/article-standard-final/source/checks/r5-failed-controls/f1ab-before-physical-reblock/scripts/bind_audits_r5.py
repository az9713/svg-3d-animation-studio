from pathlib import Path
p=Path('scripts/grip_audit_r5.py');s=p.read_text();s=s.replace('def inside(p,tree):','def inside(p,tree,bounds):\n if any(p[i]<bounds[0][i] or p[i]>bounds[1][i] for i in range(3)):return False')
s=s.replace("rv,rt=geom(rail)","rv,rt=geom(rail);rail_bounds=([min(p[i] for p in rv) for i in range(3)],[max(p[i] for p in rv) for i in range(3)])")
s=s.replace('inside(p,rt)','inside(p,rt,rail_bounds)')
s=s.replace("report=dict(contact_band_m=", "report=dict(native_sha256=hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),contact_band_m=")
s=s.replace('closed-rail BVH ray parity for interior vertices', 'closed-rail BVH ray parity with exact AABB exterior rejection for interior vertices')
p.write_text(s)
p=Path('scripts/audio_contact_audit.py');s=p.read_text().replace('audio-contact-audit-r4','audio-contact-audit-r5');Path('scripts/audio_contact_audit_r5.py').write_text(s)
p=Path('scripts/run_audits_r5.py');s=p.read_text().replace("('proof.py',['measure'])", "('proof.py',['measure']),('audio_contact_audit_r5.py',[])");p.write_text(s)
