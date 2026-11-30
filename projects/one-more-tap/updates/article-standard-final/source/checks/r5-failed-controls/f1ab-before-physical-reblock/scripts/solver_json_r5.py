from pathlib import Path
p=Path('scripts/solve_exit_trajectory_r5.py');s=p.read_text().replace("'passed':not violations and all_constraints(result.x).min()>-1e-6", "'passed':bool(not violations and all_constraints(result.x).min()>-1e-6)")
s=s.replace("X=result.x.reshape(N,11);", "np.save(D/'motion/exit-solver-state-r5.npy',result.x)\nX=result.x.reshape(N,11);")
p.write_text(s)
