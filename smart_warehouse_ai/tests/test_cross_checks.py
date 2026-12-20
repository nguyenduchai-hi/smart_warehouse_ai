"""Cross-check cases for reviewers. Running these automatically does not certify
that any named person personally performed a review.
"""
import csv
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import unittest

from core.environment import Warehouse, Config, ACTIONS
from core.runner import run_episode
from agent import Agent as VI
from agent_baseline import Agent as BFS, bfs_first_action
from compare_algorithms import summarize
import test_planning

ROOT = Path(__file__).resolve().parents[1]


class HaiReviewsValueIteration(unittest.TestCase):
    def test_bellman_matches_engine(self):
        # Independent oracle across unseen grids, deadlines and reward changes.
        test_planning.PlanningTests("test_policy_against_engine").test_policy_against_engine()

    def test_delivery_reward_once(self):
        test_planning.PlanningTests("test_terminal_reward_is_paid_once").test_terminal_reward_is_paid_once()

    def test_new_map_and_seed(self):
        env = Warehouse(grid=["S..#", ".#P.", "...G"], seed=91,
                        config=Config(slip_probability=.2))
        obs = env.reset()
        agent = VI()
        agent.reset(obs)
        while not env.done:
            action = agent.act(obs)
            self.assertIn(action, ACTIONS)
            obs, _, _, info = env.step(action)
        self.assertTrue(info["success"])


class NamReviewsComparison(unittest.TestCase):
    def test_metrics_when_no_episode_succeeds(self):
        result = summarize([{"success":False,"steps":100,"total_reward":-15.0}])
        self.assertEqual(result["mean_steps"],100)
        self.assertIsNone(result["mean_steps_successful"])
        self.assertEqual(result["success_rate"],0)
        self.assertEqual(result["successes"],0)

    def test_cli_and_independent_calculation(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            subprocess.run([sys.executable,"-B",str(ROOT/"compare_algorithms.py"),
                            "--seeds","10","--slips","0.2","0.7","--out",d],
                           check=True,capture_output=True,text=True,cwd=ROOT)
            report = json.loads((out/"summary.json").read_text(encoding="utf-8"))
            self.assertEqual(report["maps"],["warehouse_a","warehouse_b","warehouse_c"])
            self.assertEqual(report["seeds"],list(range(10)))
            rows = report["episodes"]
            self.assertEqual(len(rows),120)
            keys={(r["algorithm"],r["slip_probability"],r["map"],r["seed"]) for r in rows}
            self.assertEqual(len(keys),120)
            self.assertEqual(len(report["paired_differences"]),60)
            self.assertEqual(len(report["by_map"]),12)
            for s in report["summaries"]:
                group=[r for r in rows if r["algorithm"]==s["algorithm"] and r["slip_probability"]==s["slip_probability"]]
                ok=[r for r in group if r["success"]]
                self.assertEqual(len(group),30)
                self.assertEqual(s["successes"],len(ok))
                self.assertEqual(s["success_rate"],round(len(ok)/30,4))
                self.assertEqual(s["mean_reward"],round(sum(r["total_reward"] for r in group)/30,3))
                self.assertEqual(s["mean_steps"],round(sum(r["steps"] for r in group)/30,2))
                self.assertEqual(s["mean_steps_successful"],round(statistics.mean(r["steps"] for r in ok),2) if ok else None)
            idx={(r["algorithm"],r["slip_probability"],r["map"],r["seed"]):r for r in rows}
            for x in report["paired_differences"]:
                k=(x["slip_probability"],x["map"],x["seed"])
                b,v=idx[("BFS",*k)],idx[("Value Iteration",*k)]
                self.assertEqual(x["success_delta_VI_minus_BFS"],int(v["success"])-int(b["success"]))
                self.assertEqual(x["reward_delta_VI_minus_BFS"],round(v["total_reward"]-b["total_reward"],3))
                self.assertEqual(x["steps_delta_VI_minus_BFS"],v["steps"]-b["steps"])
            with (out/"paired_differences.csv").open(encoding="utf-8") as f:
                self.assertEqual(len(list(csv.DictReader(f))),60)
            for name in ("success_rate","mean_reward","mean_steps","mean_steps_successful"):
                self.assertTrue((out/f"{name}.svg").read_text().startswith("<svg"))

    def test_cli_rejects_repeated_probability(self):
        res=subprocess.run([sys.executable,"-B",str(ROOT/"compare_algorithms.py"),
                            "--slips","0.2","0.2"],capture_output=True,text=True,cwd=ROOT)
        self.assertNotEqual(res.returncode,0)
        self.assertIn("Do not repeat",res.stderr)


class KienReviewsBFS(unittest.TestCase):
    def test_replan_and_change_target(self):
        test_planning.PlanningTests("test_bfs_replans_and_switches_target").test_bfs_replans_and_switches_target()

    def test_shortest_path_on_three_maps(self):
        expected={"warehouse_a":13,"warehouse_b":15,"warehouse_c":14}
        for name, steps in expected.items():
            result=run_episode(BFS,name,seed=91,slip_probability=0)
            self.assertTrue(result["success"])
            self.assertEqual(result["steps"],steps)

    def test_no_path_returns_valid_action(self):
        grid=["S#P","###","G.."]
        self.assertIsNone(bfs_first_action(grid,(0,0),(0,2)))
        env=Warehouse(grid=grid,config=Config(slip_probability=0))
        obs=env.reset(); agent=BFS(); agent.reset(obs)
        self.assertIn(agent.act(obs),ACTIONS)

    def test_replay_after_slip(self):
        a=run_episode(BFS,"warehouse_b",seed=17,slip_probability=.2)
        b=run_episode(BFS,"warehouse_b",seed=17,slip_probability=.2)
        self.assertEqual(a,b)

