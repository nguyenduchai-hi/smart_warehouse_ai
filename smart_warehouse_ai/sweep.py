"""Quét slip cho một hoặc nhiều agent, xuất CSV + biểu đồ, và tìm episode thất bại.

Đặt file này cạnh evaluate.py (thư mục smart_warehouse_ai). Không sửa core/.

Ví dụ:
  python sweep.py sweep --agents agent_baseline.py --slips 0 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 --seeds 50
  python sweep.py sweep --agents agent_baseline.py agent.py --slips 0 0.2 0.4 0.6 --seeds 50
  python sweep.py failures --agent agent_baseline.py --slip 0.8 --seeds 50
"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from core.environment import MAPS
from core.runner import evaluate, load_agent, run_episode

OUT = ROOT / 'results'


def cmd_sweep(args):
    OUT.mkdir(exist_ok=True)
    rows = []
    for agent_path in args.agents:
        name = Path(agent_path).stem
        agent_cls = load_agent(agent_path)
        for slip in args.slips:
            # Tổng hợp toàn bộ bản đồ
            res = evaluate(agent_cls, maps=list(MAPS), seeds=range(args.seeds),
                           slip_probability=slip)
            rows.append(dict(agent=name, map='ALL', slip=slip, episodes=res['episodes'],
                             success_rate=res['success_rate'], mean_reward=res['mean_reward'],
                             mean_steps=res['mean_steps'],
                             mean_steps_successful=res['mean_steps_successful']))
            # Từng bản đồ riêng
            for m in MAPS:
                r = evaluate(agent_cls, maps=[m], seeds=range(args.seeds), slip_probability=slip)
                rows.append(dict(agent=name, map=m, slip=slip, episodes=r['episodes'],
                                 success_rate=r['success_rate'], mean_reward=r['mean_reward'],
                                 mean_steps=r['mean_steps'],
                                 mean_steps_successful=r['mean_steps_successful']))
            last = [x for x in rows if x['agent'] == name and x['slip'] == slip and x['map'] == 'ALL'][0]
            print(f"{name} slip={slip}: success={last['success_rate']*100:.1f}% "
                  f"reward={last['mean_reward']:.3f} steps={last['mean_steps']:.2f}", flush=True)

    csv_path = OUT / 'sweep_summary.csv'
    with open(csv_path, 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print('Saved:', csv_path)
    plot(rows)


def plot(rows):
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        print('Chưa có matplotlib. Chạy: pip install matplotlib')
        return
    all_rows = [r for r in rows if r['map'] == 'ALL']
    agents = sorted({r['agent'] for r in all_rows})
    metrics = [('success_rate', 'Success rate'), ('mean_reward', 'Mean reward'),
               ('mean_steps', 'Mean steps')]
    for key, title in metrics:
        plt.figure(figsize=(6, 4))
        for a in agents:
            pts = sorted((r['slip'], r[key]) for r in all_rows if r['agent'] == a)
            plt.plot([p[0] for p in pts], [p[1] for p in pts], marker='o', label=a)
        plt.xlabel('slip_probability')
        plt.ylabel(title)
        plt.title(f'{title} theo xác suất trượt')
        plt.grid(alpha=0.3)
        plt.legend()
        plt.tight_layout()
        path = OUT / f'plot_{key}.png'
        plt.savefig(path, dpi=150)
        plt.close()
        print('Saved:', path)


def cmd_failures(args):
    """Chạy từng episode, liệt kê các episode không thành công hoặc nhiều bước nhất."""
    agent_cls = load_agent(args.agent)
    records = []
    first = True
    for m in MAPS:
        for seed in range(args.seeds):
            r = run_episode(agent_cls, map_name=m, seed=seed,
                            slip_probability=args.slip, capture=False)
            if first:
                print('Các khóa trong kết quả một episode:', list(r.keys()))
                first = False
            records.append((m, seed, r))

    def get(r, *keys):
        for k in keys:
            if k in r:
                return r[k]
        return None

    fails = [(m, s, r) for m, s, r in records if not get(r, 'success', 'succeeded', 'done')]
    print(f'Thất bại: {len(fails)}/{len(records)} episode')
    for m, s, r in fails[:20]:
        print(f'  map={m} seed={s} steps={get(r, "steps", "step")} '
              f'reward={get(r, "total_reward", "reward")}')
    longest = sorted(records, key=lambda t: -(get(t[2], 'steps', 'step') or 0))[:5]
    print('5 episode nhiều bước nhất:')
    for m, s, r in longest:
        print(f'  map={m} seed={s} steps={get(r, "steps", "step")} '
              f'reward={get(r, "total_reward", "reward")}')


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('sweep')
    s.add_argument('--agents', nargs='+', required=True)
    s.add_argument('--slips', nargs='+', type=float, required=True)
    s.add_argument('--seeds', type=int, default=50)
    f = sub.add_parser('failures')
    f.add_argument('--agent', required=True)
    f.add_argument('--slip', type=float, default=0.2)
    f.add_argument('--seeds', type=int, default=50)
    args = p.parse_args()
    {'sweep': cmd_sweep, 'failures': cmd_failures}[args.cmd](args)


if __name__ == '__main__':
    main()