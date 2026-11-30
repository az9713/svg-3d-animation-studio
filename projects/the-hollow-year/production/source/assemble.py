from pathlib import Path
source_directory=Path(__file__).resolve().parent
for filename in ('build.py','life.py','understory.py','photography.py'):
    f=source_directory/filename
    exec(compile(f.read_text(encoding='utf8'),str(f),'exec'),globals())
