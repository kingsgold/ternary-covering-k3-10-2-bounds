from pathlib import Path
import sys, os, tempfile, traceback
result_dir = Path("/kaggle/working")
os.chdir(tempfile.mkdtemp(prefix="cover-run-"))
stream = (result_dir/"replay.txt").open("w",buffering=1)
sys.stdout = sys.stderr = stream

print("S05 START",flush=True)
try:
    LEAN = {'lean-toolchain': 'leanprover/lean4:v4.36.0\n', 'lakefile.toml': 'name = "support"\nversion = "0.1.0"\ndefaultTargets = ["Defect", "Panel"]\n\n[[lean_lib]]\nname = "Panel"\n\n[[lean_lib]]\nname = "Defect"\n', 'Defect.lean': "import Init\n\n/- Arithmetic cut for the exceptional columns. A 'shift' counted here has\n   nonzero-sum suffix and prefix distance one from a fixed exception. -/\nnamespace Defect\n\nstructure Budget where\n  a : Nat\n  b : Nat\n  c : Nat\n  f : Nat\n  sa : Nat\n  sb : Nat\n  sc : Nat\n\ndef Near (n s : Nat) : Prop := 2 ≤ n ∧ s ≤ n ∧ (n ≤ 4 → s < n)\ndef Good (b : Budget) : Prop :=\n  b.a + b.b + b.c + b.f ≤ 9 ∧ Near b.a b.sa ∧ Near b.b b.sb ∧ Near b.c b.sc\n\ntheorem atLeastTwo (n remote : Nat)\n    (other : n + remote + 2*2 ≤ 9) (enough : 18 ≤ 13*n + remote) : 2 ≤ n := by\n  omega\n\ntheorem shift (n s f : Nat) (n2 : 2 ≤ n) (hs : s ≤ n)\n    (budget : n + f + 4 ≤ 9) (load : 18 ≤ 13*(n-s) + 4*s + f) :\n    Near n s := by\n  unfold Near\n  omega\n\n-- The first two entries are any two groups at distance 3 from a chosen target.\ntheorem narrow (b : Budget) (good : Good b) :\n    b.f ≤ 3 ∧ (0 < b.f → b.f + b.sa + b.sb ≤ 5) ∧\n    (b.f = 3 → b.sa ≤ 1) ∧ (b.f = 2 → b.sa ≤ 2) := by\n  unfold Good Near at good\n  omega\n\n-- A double defect leaves at most one internal suffix at the prefix.\n-- All h hosts have nonzero-sum suffix. Remaining far words are weak at x.\ndef host1 (h : Nat) := min (6 + 4*h) 16\ndef host2 (h : Nat) := min (12 + 2*h) 18\n\ntheorem double_loss (b : Budget) (good : Good b) (h : Nat) (hh : h ≤ b.f)\n    (tight : h = 3 → b.sb = 0) :\n    host1 h + (b.f - h) + b.sa + b.sb < 18 := by\n  have := narrow b good\n  unfold Good Near at good\n  unfold host1\n  omega\n\ntheorem unhosted (b : Budget) (good : Good b) (single : b.f = 0 → b.sb = 0) :\n    host2 0 + b.f + b.sa + b.sb < 18 := by\n  have := narrow b good\n  unfold Good Near at good\n  unfold host2\n  omega\n\ntheorem two_hosts (b : Budget) (good : Good b) (h k : Nat)\n    (one : 1 ≤ h) (two : 1 ≤ k) (sum : h + k ≤ b.f)\n    (least : h ≤ k) : h = 1 ∧ host2 h + (b.f - h) + b.sa < 18 := by\n  have := narrow b good\n  unfold host2\n  omega\n\ntheorem forced_three (u f pinned : Nat) (six : 6 ≤ u) (hit : u ≤ 2 * (f - pinned))\n    (few : f ≤ 3) (ok : pinned ≤ f) : f = 3 ∧ pinned = 0 ∧ u = 6 := by omega\n\ntheorem deficit (r t n : Nat) (small : r + t ≤ 554)\n    (external : 16 ≤ t) (account : 540 ≤ r + n) : 2 ≤ n := by omega\nend Defect\n\n#print axioms Defect.atLeastTwo\n#print axioms Defect.shift\n#print axioms Defect.narrow\n#print axioms Defect.double_loss\n#print axioms Defect.unhosted\n#print axioms Defect.two_hosts\n#print axioms Defect.forced_three\n#print axioms Defect.deficit\n", 'Panel.lean': 'import Init\n\n/- Necessary marginal capacities for the three diagonal demands.\n   The finite suffix mask test discharges the last 16/18/18 case. -/\nnamespace Panel\n\ntheorem shifts (d b s w : Nat) (size : d+b+s+w=6)\n    (vol : 54 ≤ 15*d+12*b+6*s+2*w)\n    (col : d=2 → s=4 → ∃ i j : Nat, 18 = 2 + 12*i + 6*j) :\n    w ≤ 2 ∧ s+w ≤ 3 := by\n  by_cases bad : d=2 ∧ s=4\n  · obtain ⟨i,j,h⟩ := col bad.1 bad.2\n    omega\n  · omega\n\ntheorem four (k0 k1 k2 l0 l1 l2 : Nat)\n    (units : k0+k1+k2 ≤ 8)\n    (capacities : l0 ≤ 4+6*k0 ∧ l1 ≤ 4+6*k1 ∧ l2 ≤ 4+6*k2)\n    (order : l0 ≤ l1 ∧ l1 ≤ l2 ∧ l2 ≤ 18)\n    (many : 52 ≤ l0+l1+l2) :\n    k0=2 ∧ k1=3 ∧ k2=3 ∧ l0=16 ∧ l1=18 ∧ l2=18 := by omega\n\ntheorem rigid (di b s w : Nat)\n    (four : di+b+s+w=4)\n    (two : 2*di+b+s=2)\n    (sat : 16 ≤ 13*di+6*b+6*s+w) :\n    di=1 ∧ b=0 ∧ s=0 ∧ w=3 := by omega\n\ntheorem last_three (b j k : Nat)\n    (z : b+j+k=3) (mid : 2*j+b=3) (high : 2*k+b=3)\n    (cap : 18 ≤ 1+13*j+k+4*b) : b=1 ∧ j=1 ∧ k=1 := by omega\n\n-- If the opposite diagonal is four steps away, every word helping the\n-- private slice contributes at most one to that diagonal by the triangle inequality.\ntheorem opposite (m u : Nat) (budget : m ≤ 6) (part : u ≤ m)\n    (load : 18 ≤ u + 13*(m-u)) : u+2 ≤ m := by omega\n\ntheorem hosted (m h z : Nat) (size : m ≤ 6) (foreign : h ≤ 2)\n    (internal : z ≤ 2) (slots : h+2 ≤ m)\n    (cap : 18 ≤ min (6*z+4*h) (12+2*h) + (m-2-h)) :\n    h=2 ∧ z=2 := by omega\n\ntheorem typeT (main peers localN : Nat) (tight : main ≤ 3) (pair : peers ≤ 1)\n    (host : localN ≤ 1) (takesSlot : localN ≤ main) :\n    12 + 2*localN + (main-localN) + peers < 18 := by omega\n\ntheorem account (outside z loss : Nat) (removed : 540 ≤ z+loss)\n    (budget : outside+z ≤ 554) (few : loss ≤ 1) : outside ≤ 15 := by omega\nend Panel\n#print axioms Panel.shifts\n#print axioms Panel.four\n#print axioms Panel.rigid\n#print axioms Panel.last_three\n#print axioms Panel.opposite\n#print axioms Panel.hosted\n#print axioms Panel.typeT\n#print axioms Panel.account\n'}
    """Recheck both small proof modules in a new project, on one logical core."""
    import json
    import os
    from pathlib import Path
    import re
    import subprocess


    def kernel(sources,folder):
        folder.mkdir()
        for name,s in sources.items():
            if name.endswith(".lean"):
                if re.findall("^import (.*)$",s,re.M)!=["Init"] or re.search(r"\b(axiom|sorry|unsafe|admit|Mathlib|native_decide|extern)\b",s):
                    raise ValueError("trust")
            (folder/name).write_text(s)
        cpu = min(os.sched_getaffinity(0))
        env=dict(os.environ,LEAN_NUM_THREADS="1",OMP_NUM_THREADS="1")
        def run(label, args, want=0, data=None):
            p = subprocess.run(["taskset","-c",str(cpu),*args],cwd=folder,env=env,text=True,input=data,
                               stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
            (folder/(label+".log")).write_text(p.stdout)
            print(label,p.stdout[-2600:],flush=True)
            if p.returncode!=want:
                raise RuntimeError(label+" exit "+str(p.returncode))
            return p.stdout
        version=run("version",["lean","--version"])
        if "Lean (version 4.36.0," not in version:
            raise ValueError("Lean version")
        build = run("build",["lake","build"])
        if "warning:" in build or "Built Defect (" not in build or "Built Panel (" not in build:
            raise ValueError("cold build")
        proofs=dict(re.findall(r"'([\w.]+)' depends on axioms: \[([^]]*)\]",build))
        expected = set(re.findall(r"#print axioms (\S+)","\n".join(sources.values())))
        if set(proofs)!=expected or len(proofs)!=16 or any(set(q.split(", ")) - {"propext","Classical.choice","Quot.sound"} for q in proofs.values()):
            raise ValueError("axioms")
        replay=run("kernel",["lake","env","leanchecker","-v","Defect","Panel"])
        if set(replay.splitlines())!={"replaying Defect","replaying Panel"}:
            raise ValueError("replay")
        wrong = "import Panel\nexample (u m : Nat) (h : m ≤ 6) (p : u ≤ m) (z : 18 ≤ u + 13*(m-u)) : u+3 ≤ m := Panel.opposite m u h p z\n"
        failed=run("negative",["lake","env","lean","-j","1","--stdin"],1,wrong)
        if not all(t in failed for t in ["Type mismatch","u + 2","u + 3"]):
            raise ValueError("negative")
        return {"lean":"4.36.0","cores":1,"kernel":replay.splitlines(),"axioms":proofs,"wrong_strengthening_rejected":True}


    """Colab entry: use the official release tarball, not a mutable default Lean version."""
    from pathlib import Path
    import os
    import subprocess

    version="lean-4.36.0-linux"
    url="https://github.com/leanprover/lean4/releases/download/v4.36.0/"+version+".tar.zst"
    print("LEAN release request",flush=True)
    subprocess.run(["curl","--fail","--silent","--show-error","--location","--max-time","140",url,"-o","lean.tar.zst"],check=True,timeout=150)
    print("LEAN archive received",flush=True)
    if not __import__("shutil").which("zstd"):
        import zstandard as zstd
        with open("lean.tar.zst","rb") as r,open("lean.tar","wb") as w:
            zstd.ZstdDecompressor().copy_stream(r,w)
        subprocess.run(["tar","xf","lean.tar"],check=True,timeout=120)
    else:
        subprocess.run(["tar","--zstd","-xf","lean.tar.zst"],check=True,timeout=120)
    os.environ["PATH"] = str(Path(version).resolve()/"bin")+":"+os.environ["PATH"]
    proof=kernel(LEAN,Path("clean"))
    print("LEANPASS",json.dumps(proof),flush=True)

except BaseException:
    traceback.print_exc(file=stream)
    print("S05 FAILED",file=stream,flush=True)
else:
    print("S05 END",file=stream,flush=True)
stream.flush()
