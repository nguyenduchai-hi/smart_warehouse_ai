"""In quỹ đạo của một episode để xem định dạng và phân tích thất bại.

Ví dụ: python inspect_episode.py --agent agent_baseline.py --map warehouse_a --seed 0 --slip 0.7
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from core.runner import load_agent, run_episode

p = argparse.ArgumentParser()
p.add_argument('--agent', default='agent_baseline.py')
p.add_argument('--map', default='warehouse_a')
p.add_argument('--seed', type=int, default=0)
p.add_argument('--slip', type=float, default=0.7)
args = p.parse_args()

r = run_episode(load_agent(args.agent), map_name=args.map, seed=args.seed,
                slip_probability=args.slip, capture=True)
print('success =', r['success'], '| steps =', r['steps'], '| reward =', r['total_reward'])
traj = r['trajectory']
print('Kiểu trajectory:', type(traj).__name__, '| độ dài:', len(traj))
print('--- 3 phần tử đầu ---')
for t in traj[:3]:
    print(t)
print('--- 3 phần tử cuối ---')
for t in traj[-3:]:
    print(t)