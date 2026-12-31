"""Bounded, sequential device failover only on confirmed non-allocation."""
import json
from pathlib import Path
import subprocess
import sys


def launch():
    base=Path(__file__).resolve().parent
    slug, payload = sys.argv[1:3]
    for index, (account,device) in enumerate([("any","V5E1"),("any","G4"),("any","A100")]):
        name=slug+str(index)
        folder=base/"cloud"/name
        proc=subprocess.run([sys.executable,"-I","-B",base/"cloud.py",name,account,payload,device])
        if proc.returncode==0:
            return
        if not (folder/"run.json").exists():
            raise SystemExit("account checks failed; no job launched")
        log=(folder/"console.log").read_text()
        if ("Session READY" in log or ("while allocating" not in log and "Allocation refused" not in log)
                or not json.loads((folder/"after.json").read_text())["ok"]):
            raise SystemExit("check exit, no retry")
    raise SystemExit("three different runtimes refused")


if __name__=="__main__":
    launch()
