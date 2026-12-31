"""Sanitize and reconstruct a remote candidate, without executing the remote transcript."""
from pathlib import Path
import json
import re
import sys

root = Path(__file__).resolve().parent
folder = root/"cloud"/sys.argv[1]
run = json.loads((folder/"run.json").read_text())
complete = run.get("end_marker") if run.get("provider")=="kaggle" else (folder/"after.json").is_file()
if run["exit"] or not complete:
    raise ValueError("incomplete run")
raw = (folder/"console.log").read_text()
m = re.findall(r'RESULT (\{[^\n]+\})',raw)
if len(m)!=1:
    raise ValueError("no unique result")
packet = json.loads(m[0])
base = (root.parent/"r02/k5/seeds/base0.txt").read_text().splitlines()
patch = packet.pop("words")
code = sorted(set(base+patch))
if not (len(patch)==packet["size"] and len(code)==2500+len(patch)<2750 and
        all(re.fullmatch("[0-4]{11}",w) for w in code)):
    raise ValueError("malformed candidate")
with (folder/"formula.json").open("x") as f:
    json.dump(packet,f,indent=2)
    f.write("\n")
with (folder/"candidate.txt").open("x") as f:
    f.write("\n".join(code)+"\n")
print(packet)
