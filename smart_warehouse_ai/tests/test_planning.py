"""Independent checks using the official transition function as an oracle."""
import unittest
from functools import lru_cache

from core.environment import ACTIONS, MAPS, Config, Warehouse
from core.runner import run_episode
from agent import Agent
from agent_baseline import Agent as BFS


class PlanningTests(unittest.TestCase):
    def test_both_agents_without_slip(self):
        for name in MAPS:
            baseline = run_episode(BFS, name, slip_probability=0)
            planned = run_episode(Agent, name, slip_probability=0)
            for result in (baseline, planned):
                self.assertTrue(result['success'])
                self.assertTrue(result['trajectory'][-1]['carrying'])
            self.assertEqual(planned['steps'], baseline['steps'])

    def test_bfs_replans_and_switches_target(self):
        env = Warehouse(grid=['S.P', '.#.', '..G'])
        agent = BFS()
        obs = env.reset()
        agent.reset(obs)
        self.assertEqual(agent.act(obs), 'RIGHT')
        # A slip moved the robot down instead of right.
        self.assertEqual(agent.act(dict(obs, position=[1, 0])), 'UP')
        self.assertEqual(agent.act(dict(obs, position=[0, 2], carrying=True)), 'DOWN')

    def test_terminal_reward_is_paid_once(self):
        env = Warehouse(grid=['SPG'], config=Config(slip_probability=0, max_steps=2))
        agent = Agent()
        obs = env.reset()
        agent.reset(obs)
        for expected, done in [(1.9, False), (10.05, True)]:
            obs, reward, ended, _ = env.step(agent.act(obs))
            self.assertAlmostEqual(reward, expected)
            self.assertEqual(ended, done)

    def test_policy_against_engine(self):
        # Reuse one agent across maps, slip levels, deadlines and reward changes.
        agent = Agent()
        for grid in (['S..P', '.##.', 'G...'], ['S#G', 'P..']):
            for slip in (0, .2, .7, 1):
                for penalty in (-.5, -2):
                    config = Config(slip_probability=slip, max_steps=8,
                                    collision_penalty=penalty)
                    env = Warehouse(grid=grid, config=config)
                    obs = env.reset()
                    agent.reset(obs)

                    def q(s, a, h):
                        return sum(p * (r + value(ns, h - 1))
                                   for p, ns, r, _ in env.transition_outcomes(s, a))

                    @lru_cache(None)
                    def value(s, h):
                        if not h or env.terminal(s):
                            return 0.
                        return max(q(s, a, h) for a in ACTIONS)

                    for state in env.all_states():
                        if env.terminal(state):
                            continue
                        for h in range(1, 9):
                            current = dict(obs, position=list(state[:2]),
                                           carrying=state[2], steps_remaining=h, step=8-h)
                            action = agent.act(current)
                            self.assertAlmostEqual(q(state, action, h), value(state, h),
                                                   msg=str((grid, config, state, h, action)))

    def test_replay(self):
        for cls in (Agent, BFS):
            self.assertEqual(run_episode(cls, 'warehouse_c', 8, .7),
                             run_episode(cls, 'warehouse_c', 8, .7))
