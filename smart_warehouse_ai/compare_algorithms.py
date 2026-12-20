"""Compare BFS and finite-horizon Value Iteration with the unchanged official runner.

Each episode is executed exactly once; paired results and summaries use the same
episode records. Standard library only. Run with Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import statistics
from xml.sax.saxutils import escape

from core.environment import MAPS
from core.runner import evaluate, load_agent

ROOT = Path(__file__).resolve().parent
AGENTS = {"BFS": ROOT / "agent_baseline.py", "Value Iteration": ROOT / "agent.py"}
DEFAULT_SLIPS = [0.0, 0.2, 0.4, 0.6, 0.7, 0.8]
METRICS = ("success_rate", "mean_reward", "mean_steps", "mean_steps_successful")


def summarize(rows):
    """Calculate all four metrics for a nonempty group, using runner precision."""
    if not rows:
        raise ValueError("Cannot summarize an empty group")
    ok_steps = [r["steps"] for r in rows if r["success"]]
    return {
        "episodes": len(rows),
        "successes": len(ok_steps),
        "success_rate": round(len(ok_steps)/len(rows), 4),
        "mean_reward": round(statistics.mean(r["total_reward"] for r in rows), 3),
        "mean_steps": round(statistics.mean(r["steps"] for r in rows), 2),
        "mean_steps_successful": round(statistics.mean(ok_steps), 2) if ok_steps else None,
    }


def compare(seeds, slips, maps=None):
    maps = list(MAPS if maps is None else maps)
    seeds = list(seeds)
    classes = {name: load_agent(str(path)) for name, path in AGENTS.items()}
    summaries, episodes, by_map = [], [], []
    for p in slips:
        for name, cls in classes.items():
            report = evaluate(cls, maps=maps, seeds=seeds, slip_probability=p)
            rows = [{"algorithm": name, "slip_probability": p,
                     "map": r["map"], "seed": r["seed"], "success": r["success"],
                     "steps": r["steps"], "total_reward": r["total_reward"]}
                    for r in report["results"]]
            summary = summarize(rows)
            assert all(summary[k] == report[k] for k in METRICS)
            summaries.append({"algorithm": name, "slip_probability": p, **summary})
            episodes.extend(rows)
            for m in maps:
                by_map.append({"algorithm": name, "slip_probability": p, "map": m,
                               **summarize([r for r in rows if r["map"] == m])})
    index = {(r["algorithm"], r["slip_probability"], r["map"], r["seed"]): r
             for r in episodes}
    paired = []
    for p in slips:
        for m in maps:
            for seed in seeds:
                b = index[("BFS", p, m, seed)]
                v = index[("Value Iteration", p, m, seed)]
                paired.append({"slip_probability": p, "map": m, "seed": seed,
                    "success_delta_VI_minus_BFS": int(v["success"]) - int(b["success"]),
                    "reward_delta_VI_minus_BFS": round(v["total_reward"] - b["total_reward"], 3),
                    "steps_delta_VI_minus_BFS": v["steps"] - b["steps"]})
    return {"maps": maps, "seeds": seeds, "slips": list(slips),
            "max_steps": 100, "summaries": summaries, "by_map": by_map,
            "episodes": episodes, "paired_differences": paired}


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def chart_svg(rows, metric, title, path):
    """Draw labelled line charts as portable SVG, with no optional libraries."""
    w, h = 920, 500
    L, R, T, B = 86, 875, 85, 420
    pp = sorted({r["slip_probability"] for r in rows})
    values = [r[metric] for r in rows if r[metric] is not None]
    scale = 100 if metric == "success_rate" else 1
    if metric == "success_rate":
        lo, hi = 0, 100
    elif metric == "mean_steps" or metric == "mean_steps_successful":
        lo, hi = 0, 100
    else:
        lo = min(-40, int(min(values)//10)*10) if values else -40
        hi = max(20, int(max(values)//10+1)*10) if values else 20
    def xx(p): return L+(R-L)*(p-min(pp))/(max(pp)-min(pp)) if len(pp)>1 else (L+R)/2
    def yy(v): return B-(B-T)*(v-lo)/(hi-lo)
    def txt(x,y,s,sz=18,c="#34465A",anchor="middle",weight="normal"):
        return f'<text x="{x}" y="{y}" fill="{c}" font-size="{sz}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(s))}</text>'
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="white"/><g font-family="Arial, sans-serif">',txt(L,42,title,27,"#14293D","start","bold")]
    for i in range(5):
        v = lo+(hi-lo)*i/4; y=yy(v)
        a.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="#DFE7ED"/>')
        a.append(txt(L-12,y+6,f"{v:g}"+("%" if scale==100 else ""),17,anchor="end"))
    for p in pp:
        x=xx(p); a.append(txt(x,B+29,f"{p:.0%}",17))
    a.append(txt((L+R)/2,485,"Slip probability",18))
    for j,(name,color) in enumerate([("BFS","#64748B"),("Value Iteration","#087F8C")]):
        rows2=sorted([r for r in rows if r["algorithm"]==name and r[metric] is not None],key=lambda r:r["slip_probability"])
        coords=[(xx(r["slip_probability"]),yy(r[metric]*scale)) for r in rows2]
        if coords:
            a.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in coords)}" fill="none" stroke="{color}" stroke-width="4"/>')
        for x,y in coords: a.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}"/>')
        x=500+j*150; a.append(f'<line x1="{x}" y1="60" x2="{x+32}" y2="60" stroke="{color}" stroke-width="4"/>')
        a.append(txt(x+39,66,name,17,anchor="start"))
    a.append("</g></svg>")
    path.write_text("\n".join(a),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Compare BFS and Value Iteration fairly")
    parser.add_argument("--seeds", type=int, default=10)
    parser.add_argument("--slips", nargs="+", type=float, default=DEFAULT_SLIPS)
    parser.add_argument("--out", type=Path, default=ROOT/"results"/"comparison")
    args = parser.parse_args()
    if args.seeds < 1 or any(not 0 <= p <= 1 for p in args.slips):
        parser.error("Need seeds >= 1 and slip probabilities in [0,1]")
    if len(set(args.slips)) != len(args.slips):
        parser.error("Do not repeat slip probabilities")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    report = compare(range(args.seeds), sorted(args.slips))
    for key, filename in [("summaries","summary.csv"),("by_map","by_map.csv"),
                          ("episodes","episodes.csv"),("paired_differences","paired_differences.csv")]:
        write_csv(out/filename,report[key])
    (out/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for key,title in [("success_rate","Success rate (%)"),("mean_reward","Mean reward"),
                      ("mean_steps","Mean steps (all episodes)"),
                      ("mean_steps_successful","Mean steps (successful episodes)")]:
        chart_svg(report["summaries"],key,title,out/f"{key}.svg")
    for r in report["summaries"]:
        print(f"{r['algorithm']:16s} p={r['slip_probability']:.1f} "
              f"success={r['successes']}/{r['episodes']} reward={r['mean_reward']:.3f} "
              f"steps={r['mean_steps']:.2f} successful_steps={r['mean_steps_successful']}")
    print(f"Unique episodes: {len(report['episodes'])}; paired map/seed cases: {len(report['paired_differences'])}")
    print(f"Saved: {out}")

if __name__ == "__main__":
    main()
