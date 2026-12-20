"""Run a named review scope. Only --record prompts the actual reviewer to attest."""
from pathlib import Path
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
ROLES={
    "hai":("Nguyễn Đức Hải","HaiReviewsValueIteration"),
    "nam":("Lê Mậu Nam","NamReviewsComparison"),
    "kien":("Hoàng Trung Kiên","KienReviewsBFS"),
}
TRACKED=("agent.py","agent_baseline.py","compare_algorithms.py","tests/test_cross_checks.py",
         "tests/test_planning.py","core/environment.py","core/runner.py","crosscheck.py")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=[*ROLES,"all"],help="Scope; all is an automated audit")
    p.add_argument("--record",action="store_true",help="Record actual personal review after confirmation")
    a=p.parse_args()
    if a.record and a.role=="all":
        p.error("Each member must review their own assigned scope separately")
    cmd=[sys.executable,"-B","-m","unittest","discover","-s","tests","-p","test_cross_checks.py","-v"]
    if a.role!="all": cmd+=["-k",ROLES[a.role][1]]
    proc=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
    log=proc.stdout+proc.stderr
    print(log,end="")
    if proc.returncode: return proc.returncode
    if a.record:
        name,scope=ROLES[a.role]
        print(f"Reviewer: {name}. Read the results and review the relevant code.")
        print("Only the person who actually performed the review should confirm.")
        confirm=input("Enter your full name to confirm personal review: ").strip()
        if confirm!=name:
            print("No personal record saved. Use your correct name only if you performed the review.")
            return 1
        note=input("Describe what you verified and any issue found (in your own words): ").strip()
        if not note:
            print("No personal record saved: add your observations.")
            return 1
        doc={"reviewer":name,"role":a.role,"scope":scope,
             "timestamp":dt.datetime.now(dt.timezone.utc).isoformat(),
             "python_version":sys.version,"command":cmd[1:],
             "result":"PASS","self_attested":True,"observations":note,
             "source_sha256":{f:digest(ROOT/f) for f in TRACKED},"test_output":log}
        out=ROOT/"results"/"crosschecks";out.mkdir(parents=True,exist_ok=True)
        path=out/f"{a.role}.json"
        path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print("Saved actual reviewer record:",path)
    return 0

if __name__=="__main__": raise SystemExit(main())
