"""Dual exact orbit replay. No inputs except the public ternary data and both sources."""
from collections import Counter
import json
from pathlib import Path
import subprocess


def orbit_proof(src1,src2,public):
    reps=Counter(w[:7] for w in public)
    old=sorted(x for x in reps if reps[x]==3 and len(set(x[:5]))!=1)
    if len(old)!=180:
        raise ValueError("R")
    zero=[0]*2187
    for w in old:
        zero[int(w,3)]=1
    def compile_check(name,source):
        Path(name+".cc").write_text(source)
        subprocess.run(["g++","-Wall","-Wextra","-Werror","-std=c++17","-O2",name+".cc","-o",name],check=True,timeout=40)
    def invoke(name,data,want):
        p=subprocess.run(["./"+name],input=data,capture_output=True,text=True,timeout=60)
        if p.returncode!=want:
            raise RuntimeError(name+" "+str(p.returncode))
        return p.stdout
    compile_check("dsu",src1)
    compile_check("canonical",src2)
    a=invoke("dsu"," ".join(map(str,zero)),0)
    b=invoke("canonical","\n".join(old),0)
    if a!=b:
        print("DSU",a,flush=True)
        print("CANON",b,flush=True)
        raise ValueError("different quotient")
    broken=zero.copy()
    broken[int(old[0],3)]=0
    broken[0]=1
    invoke("dsu"," ".join(map(str,broken)),4)
    invoke("canonical","\n".join(["0000000",*old[1:]]),4)
    invoke("canonical","\n".join(old[1:]),2)
    rows=[line.split() for line in a.splitlines()]
    groups=[[int(t) for t in r[1:]] for r in rows if r[0]=="orbit"]
    results=[[int(t) for t in r[1:]] for r in rows if r[0]=="size"]
    nodes,depth=map(int,rows[-1][1:])
    if sum(r[1] for r in groups)!=2187 or len(groups)!=depth or rows[-1][0]!="nodes":
        raise ValueError("size")
    if results[0][:3]!=[0,1,2187] or not any(r[0]==180 and r[2]<=9 for r in results):
        raise ValueError("baseline")
    data=dict(groups=groups,results=results,nodes=nodes,depth=depth,
              leaves=sum(r[1] for r in results),controls=3)
    print("FLATS",json.dumps(data),flush=True)
    return data


ORBIT_DATA=orbit_proof(SRC_DSU,SRC_CANON,PUBLIC)
