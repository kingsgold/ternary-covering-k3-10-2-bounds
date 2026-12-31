"""Read only the terminal diagnostics of our own named Kaggle kernel; omit account identifiers."""
import json
from pathlib import Path
import re
import subprocess
import sys

folder=Path(__file__).resolve().parent/"cloud"/sys.argv[1]
slug=json.loads((folder/"kaggle.json").read_text())["slug"]
def cli(*args):
    return subprocess.run(["kaggle-wrap","kernels",*args],capture_output=True,text=True,timeout=45)
p=cli("list","--mine","--page-size","100","--csv")
m=re.search(r"([A-Za-z0-9_-]+)/"+re.escape(slug),p.stdout)
if not m:
    raise SystemExit("No matching own kernel: code %d, stdout length %d, stderr length %d"%(p.returncode,len(p.stdout),len(p.stderr)))
if sys.argv[2:]==["--recover"]:
    target=folder/"diagnostic"
    target.mkdir()
    p=cli("output",m[0],"-p",str(target),"--file-pattern","replay[.]txt","--quiet")
    print("recovery exit",p.returncode,"available",(target/"replay.txt").exists())
    sys.exit(p.returncode)
p=cli("logs",m[0])
if p.returncode:
    raise SystemExit("Could not retrieve logs")
log=p.stdout.replace(m[1],"[account]")
for line in log.splitlines()[-55:]:
    line=re.sub(r"https?://\S+","[url]",line)
    line=re.sub(r"(?:/[^\s/]+){2,}","[path]",line)
    if not re.search(r"@|(?i:secret|credential|bearer|password|token)",line):
        print(line[:300])
