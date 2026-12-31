"""Colab fallback: run the standard-library proof checker in its own isolated interpreter."""
import subprocess
import sys

prelude = """import sys
def no_io(event, args):
    if event.startswith(("socket.", "subprocess.", "os.system", "os.exec", "ctypes.")):
        raise PermissionError(event)
sys.addaudithook(no_io)
try:
    sys.audit("socket.connect",None,None)
except PermissionError as exc:
    if str(exc)!="socket.connect":
        raise
else:
    raise RuntimeError("socket guard")
print("S05 SOCKET GUARD",flush=True)
"""
result=subprocess.run([sys.executable,"-I","-B","-"],input=prelude+MATH,text=True,
                      capture_output=True,timeout=20)
if result.returncode!=0:
    print("CHECK ERROR",result.returncode,result.stderr[-500:],flush=True)
    raise ValueError("incomplete certificate")
if not result.stdout.startswith("S05 SOCKET GUARD\nEXACT ") or result.stderr.strip():
    raise RuntimeError("unexpected checker output")
print(result.stdout,end="",flush=True)
print("S05 CERTIFICATE END",flush=True)
