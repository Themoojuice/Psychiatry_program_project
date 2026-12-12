"""Run the offline comparison suite with no external requests."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
for p in sorted((root/"scripts").glob("[0-9][0-9]_*.py")):
    subprocess.run([sys.executable,str(p)],cwd=root,check=True)
    print(p.name,"OK")
print("Open local/finalist_scorecard.html")
