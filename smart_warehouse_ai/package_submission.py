"""Package a review ZIP or the Canvas ZIP once all actual member reviews exist."""
from pathlib import Path
import argparse
import json
from zipfile import ZipFile, ZIP_DEFLATED

from crosscheck import ROLES, TRACKED, digest
ROOT=Path(__file__).resolve().parent
MARKER="<!-- CROSSCHECK_RECORDS -->"

def records(root):
    rows=[]
    for role,(name,scope) in ROLES.items():
        path=root/"results"/"crosschecks"/f"{role}.json"
        if not path.is_file():
            rows.append((role,name,None))
            continue
        try:
            doc=json.loads(path.read_text(encoding="utf-8"))
            valid=(doc["reviewer"]==name and doc["role"]==role and doc["scope"]==scope
                   and doc["self_attested"] is True and doc["result"]=="PASS"
                   and bool(doc["observations"].strip()) and "OK" in doc["test_output"]
                   and doc["source_sha256"]=={f:digest(root/f) for f in TRACKED})
        except (KeyError,ValueError,TypeError,AttributeError):
            valid=False
        rows.append((role,name,doc if valid else None))
    return rows

def render_contributions(root, rows):
    template=(root/"contributions.md").read_text(encoding="utf-8")
    scopes={"hai":"Value Iteration của Nam","nam":"Script so sánh của Kiên","kien":"BFS của Hải"}
    text=["| Người kiểm thử | Phần được kiểm | Trạng thái | Minh chứng |",
          "|---|---|---|---|"]
    for role,name,doc in rows:
        if doc:
            text.append(f"| {name} | {scopes[role]} | Đã tự xác nhận PASS | `results/crosschecks/{role}.json` |")
        else:
            text.append(f"| {name} | {scopes[role]} | Chưa tự xác nhận | Chạy `python crosscheck.py {role} --record` |")
    if any(doc is None for _,_,doc in rows):
        text.append("\n**Chưa hoàn tất điều kiện kiểm thử chéo cá nhân. Bản này chỉ dùng để duyệt.**")
    for role,name,doc in rows:
        if doc:
            text.extend(["",f"### {name}",f"- Thời điểm (UTC): {doc['timestamp']}",
                         f"- Nhận xét của người kiểm thử: {doc['observations']}",
                         f"- Log, lệnh, mã băm nguồn: `results/crosschecks/{role}.json`."])
    if MARKER not in template:
        raise SystemExit("Thiếu marker kiểm thử trong contributions.md")
    return template.replace(MARKER,"\n".join(text))

def build(root, output, review=False):
    fixed=[root/"agent.py",root/"slide_report.pdf",root/"contributions.md"]
    if any(not x.is_file() for x in fixed):
        raise SystemExit("Thiếu agent.py, slide_report.pdf hoặc contributions.md.")
    if not fixed[1].read_bytes().startswith(b"%PDF-"):
        raise SystemExit("slide_report.pdf không phải PDF.")
    rows=records(root)
    missing=[name for _,name,doc in rows if doc is None]
    if missing and not review:
        raise SystemExit("Chưa có xác nhận kiểm thử chéo hợp lệ: "+", ".join(missing)+
                         ". Chạy crosscheck.py theo README; dùng --review để tạo bản duyệt.")
    files=[root/"results"/"README.md"]
    for folder in ("comparison","verification"):
        files.extend(x for x in sorted((root/"results"/folder).rglob("*"))
                     if x.is_file() and x.suffix.lower() in {".csv",".json",".txt",".svg",".png"})
    files.extend(root/"results"/"crosschecks"/f"{role}.json" for role,_,doc in rows if doc)
    with ZipFile(output,"x",ZIP_DEFLATED) as z:
        z.write(fixed[0],"agent.py")
        z.write(fixed[1],"slide_report.pdf")
        z.writestr("contributions.md",render_contributions(root,rows))
        for path in files:
            if path.is_file(): z.write(path,path.relative_to(root))
    with ZipFile(output) as z:
        assert z.testzip() is None
        assert {"agent.py","slide_report.pdf","contributions.md"} <= set(z.namelist())
    return output

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--review",action="store_true",help="Build an explicitly named review ZIP")
    p.add_argument("--out-dir",type=Path,default=ROOT)
    a=p.parse_args()
    a.out_dir.mkdir(parents=True,exist_ok=True)
    output=a.out_dir/("AI_Warehouse_Group21_REVIEW.zip" if a.review else "AI_Warehouse_Group21.zip")
    print(build(ROOT,output,a.review))
