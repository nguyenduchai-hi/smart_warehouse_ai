"""Phân tích định lượng episode thất bại vs thành công từ trajectory.

Ví dụ:
  python analyze_failures.py --agent agent_baseline.py --slip 0.7 --seeds 50
  python analyze_failures.py --agent agent_baseline.py --slip 0.7 --map warehouse_a --seed 0 --detail
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from core.environment import MAPS
from core.runner import load_agent, run_episode


def analyze(r):
    """Trả về các số liệu của một episode từ trajectory."""
    traj = r['trajectory']
    pos = [tuple(t['position']) for t in traj]
    bumps = sum(1 for i in range(1, len(pos)) if pos[i] == pos[i - 1])  # đứng yên = va tường/ranh giới
    picked = any(t['carrying'] for t in traj)
    first_pick = next((i for i, t in enumerate(traj) if t['carrying']), None)
    visits = Counter(pos)
    return dict(map=r['map'], seed=r['seed'], success=r['success'], steps=r['steps'],
                total_reward=r['total_reward'], picked=picked, first_pick_step=first_pick,
                bumps=bumps, distinct_cells=len(visits),
                max_visits=max(visits.values()), most_visited=visits.most_common(3))


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float('nan')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--agent', default='agent_baseline.py')
    p.add_argument('--slip', type=float, default=0.7)
    p.add_argument('--seeds', type=int, default=50)
    p.add_argument('--map', default='')
    p.add_argument('--seed', type=int, default=-1)
    p.add_argument('--detail', action='store_true')
    args = p.parse_args()
    agent_cls = load_agent(args.agent)

    if args.detail:  # chi tiết một episode
        a = analyze(run_episode(agent_cls, map_name=args.map or 'warehouse_a',
                                seed=max(args.seed, 0), slip_probability=args.slip, capture=True))
        for k, v in a.items():
            print(f'{k}: {v}')
        return

    maps = [args.map] if args.map else list(MAPS)
    rows = [analyze(run_episode(agent_cls, map_name=m, seed=s, slip_probability=args.slip,
                                capture=True)) for m in maps for s in range(args.seeds)]
    fail = [r for r in rows if not r['success']]
    ok = [r for r in rows if r['success']]
    print(f'slip={args.slip} | tổng {len(rows)} | thành công {len(ok)} | thất bại {len(fail)}')
    if fail:
        never = sum(1 for r in fail if not r['picked'])
        print(f'Thất bại và CHƯA nhặt được hàng: {never}/{len(fail)} '
              f'({never / len(fail) * 100:.0f}%)')
        print(f'Thất bại, đã nhặt hàng nhưng chưa giao: {len(fail) - never}/{len(fail)}')
    print('So sánh trung bình (thất bại vs thành công):')
    for key in ('bumps', 'distinct_cells', 'max_visits', 'total_reward'):
        print(f'  {key:15s} fail={mean(r[key] for r in fail):8.2f} | '
              f'ok={mean(r[key] for r in ok):8.2f}')
    print('Số lần va tường trung bình theo bản đồ (thất bại):')
    for m in maps:
        f = [r for r in fail if r['map'] == m]
        print(f'  {m}: {len(f)} thất bại, bumps TB = {mean(r["bumps"] for r in f):.1f}')

    out = ROOT / 'results'
    out.mkdir(exist_ok=True)
        path = out / f'failure_analysis_{Path(args.agent).stem}_slip{args.slip}.csv'
    with open(path, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print('Saved:', path)


if __name__ == '__main__':
    main()