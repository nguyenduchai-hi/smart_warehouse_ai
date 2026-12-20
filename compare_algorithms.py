"""Compare BFS and finite-horizon Value Iteration using the official runner.

Run from smart_warehouse_ai/:
    python compare_algorithms.py --seeds 10 --slips 0.2 0.7

The script does not edit core/ or either agent. It writes per-episode data,
summary CSV/JSON and charts under results/kiên_comparison/.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from core.environment import MAPS  # noqa: E402
from core.runner import evaluate, load_agent, run_episode  # noqa: E402

AGENTS = {
    "BFS": ROOT / "agent_baseline.py",
    "Value Iteration": ROOT / "agent.py",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare BFS and Value Iteration fairly")
    parser.add_argument("--seeds", type=int, default=10, help="Seeds per map (default: 10)")
    parser.add_argument("--slips", nargs="+", type=float, default=[0.2, 0.7])
    parser.add_argument("--out", default="results/kien_comparison")
    args = parser.parse_args()
    if args.seeds < 1:
        parser.error("--seeds must be >= 1")
    if any(not 0 <= p <= 1 for p in args.slips):
        parser.error("all slip probabilities must be in [0, 1]")

    out = (ROOT / args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    classes = {name: load_agent(str(path)) for name, path in AGENTS.items()}

    summaries: list[dict] = []
    episodes: list[dict] = []
    for slip in args.slips:
        for name, cls in classes.items():
            # The same public map/seed pairs are used for each algorithm.
            summary = evaluate(cls, maps=list(MAPS), seeds=range(args.seeds),
                               slip_probability=slip)
            summaries.append({
                "algorithm": name,
                "slip_probability": slip,
                "episodes": summary["episodes"],
                "successes": round(summary["success_rate"] * summary["episodes"]),
                "success_rate": summary["success_rate"],
                "mean_reward": summary["mean_reward"],
                "mean_steps": summary["mean_steps"],
                "mean_steps_successful": summary["mean_steps_successful"],
            })
            for map_name in MAPS:
                for seed in range(args.seeds):
                    result = run_episode(cls, map_name=map_name, seed=seed,
                                         slip_probability=slip, capture=False)
                    episodes.append({
                        "algorithm": name, "slip_probability": slip,
                        "map": map_name, "seed": seed,
                        "success": result["success"], "steps": result["steps"],
                        "total_reward": result["total_reward"],
                    })
            print(f"{name:16s} slip={slip:.2f} success={summary['success_rate']:.3f} "
                  f"reward={summary['mean_reward']:.3f} steps={summary['mean_steps']:.2f}")

    def write_csv(filename: str, rows: list[dict]) -> None:
        with (out / filename).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    write_csv("summary.csv", summaries)
    write_csv("episodes.csv", episodes)
    (out / "summary.json").write_text(
        json.dumps({"maps": list(MAPS), "seeds": list(range(args.seeds)),
                    "summaries": summaries, "episodes": episodes},
                   ensure_ascii=False, indent=2), encoding="utf-8")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; CSV/JSON exported, charts skipped")
        return

    metrics = [
        ("success_rate", "Success rate", "Success probability"),
        ("mean_reward", "Mean reward", "Mean episode reward"),
        ("mean_steps", "Mean steps", "Steps per episode"),
    ]
    for key, title, ylabel in metrics:
        fig, ax = plt.subplots(figsize=(7.2, 4.4))
        for name in AGENTS:
            rows = sorted((r for r in summaries if r["algorithm"] == name),
                          key=lambda r: r["slip_probability"])
            ax.plot([r["slip_probability"] for r in rows], [r[key] for r in rows],
                    marker="o", linewidth=2, label=name)
        ax.set(title=title, xlabel="Slip probability", ylabel=ylabel)
        ax.grid(True, alpha=0.25)
        ax.legend()
        fig.tight_layout()
        fig.savefig(out / f"{key}.png", dpi=180)
        plt.close(fig)

    # Paired, per-map/seed differences; positive means VI outperforms BFS.
    index = {(r["algorithm"], r["slip_probability"], r["map"], r["seed"]): r
             for r in episodes}
    paired = []
    for slip in args.slips:
        for map_name in MAPS:
            for seed in range(args.seeds):
                b = index[("BFS", slip, map_name, seed)]
                v = index[("Value Iteration", slip, map_name, seed)]
                paired.append({"slip_probability": slip, "map": map_name, "seed": seed,
                               "success_delta_VI_minus_BFS": int(v["success"]) - int(b["success"]),
                               "reward_delta_VI_minus_BFS": round(v["total_reward"] - b["total_reward"], 3),
                               "steps_delta_VI_minus_BFS": v["steps"] - b["steps"]})
    write_csv("paired_differences.csv", paired)
    print(f"\nSaved comparison artifacts to: {out}")


if __name__ == "__main__":
    main()
