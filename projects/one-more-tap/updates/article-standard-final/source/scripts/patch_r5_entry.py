from pathlib import Path
p=Path('scripts/build.py')
s=p.read_text()
s=s.replace("S.render.threads=4","S.render.threads=3")
s=s.replace("(332,1.35),(344,.27)","(332,1.35),(336,.27),(344,.27)")
s=s.replace("(326,.90),(336,.02),(344,.02)","(326,.90),(332,-.18),(340,-.18),(344,.02)")
s=s.replace("pole=tolocal((polex,poley,max(.65,root.location.z+.65) if f>=308 else root.location.z+.65));knee=solve_joint(hip,foot,pole,.60)","pole=tolocal((polex,poley,max(.65,root.location.z+.65) if f>=308 else root.location.z+.65));natural=Vector((side*.19,-.30,.65));pole=pole.lerp(natural,track(f,[(1,0),(330,0),(340,1),(384,1)]));knee=solve_joint(hip,foot,pole,.54)")
s=s.replace("S.frame_set(1);S.render.filepath=", "import runpy\nrunpy.run_path(str(D/'scripts'/'reconstruct_r5.py'),init_globals={'D':D,'dancer':dancer,'worker':worker,'skin':skin,'white':white,'cloth':cloth,'dress':dress,'cream':cream,'silver':silver,'wood':wood,'black':black,'box':box,'shell':shell,'seam':seam})\nS.frame_set(1);S.render.filepath=")
p.write_text(s)
