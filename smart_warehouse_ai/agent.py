"""Finite-horizon Value Iteration for Smart Warehouse. Python 3.9+, standalone."""
from functools import lru_cache

# Clockwise ordering makes index +/- 1 the two perpendicular directions.
ACTIONS = ("UP", "RIGHT", "DOWN", "LEFT")
DELTAS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def _model(grid, pickup, goal, rewards):
    """Precompute the four physical moves once per nonterminal state."""
    step, collision, collect, deliver, weight = rewards
    states = [(r, c, loaded) for r, row in enumerate(grid)
              for c, cell in enumerate(row) if cell != "#"
              for loaded in (False, True)]
    terminal = (*goal, True)
    states.remove(terminal)
    states.append(terminal)  # Last value stays zero for all horizons.
    index = {state: i for i, state in enumerate(states)}
    moves = []
    for r, c, loaded in states[:-1]:
        tr, tc = goal if loaded else pickup
        before = abs(r - tr) + abs(c - tc)
        row = []
        for dr, dc in DELTAS:
            nr, nc = r + dr, c + dc
            reward = step
            if not (0 <= nr < len(grid) and 0 <= nc < len(grid[0])) or grid[nr][nc] == "#":
                nr, nc = r, c
                reward += collision
            cargo = loaded or (nr, nc) == pickup
            if cargo != loaded:
                reward += collect  # No distance bonus on the pickup step.
            else:
                reward += weight * (before - abs(nr - tr) - abs(nc - tc))
            successor = nr, nc, cargo
            if successor == terminal:
                reward += deliver
            row.append((index[successor], reward))
        moves.append(row)
    return index, moves


@lru_cache(maxsize=12)
def _plan(grid, pickup, goal, rewards, slip, horizon):
    """V_0=0. Store optimal actions by remaining time, only two value layers."""
    index, moves = _model(grid, pickup, goal, rewards)
    straight, side = 1 - slip, slip / 2
    values = [0.0] * len(index)
    policy = [None]
    for _ in range(horizon):
        updated = [0.0] * len(index)
        choices = bytearray(len(moves))
        for i, directions in enumerate(moves):
            # Each physical outcome contributes immediate + future reward.
            up, right, down, left = [reward + values[j] for j, reward in directions]
            horizontal = side * (left + right)
            vertical = side * (up + down)
            q = (straight * up + horizontal, straight * right + vertical,
                 straight * down + horizontal, straight * left + vertical)
            updated[i] = max(q)
            choices[i] = q.index(updated[i])
        values = updated
        policy.append(bytes(choices))
    return index, tuple(policy)


class Agent:
    def reset(self, obs):
        rewards = obs["rewards"]
        self.index, self.policy = _plan(
            tuple(map(tuple, obs["grid"])), tuple(obs["pickup"]), tuple(obs["goal"]),
            tuple(rewards[k] for k in ("step", "collision", "pickup", "delivery", "shaping_weight")),
            obs["slip_probability"], obs["steps_remaining"])

    def act(self, obs):
        state = (*obs["position"], obs["carrying"])
        remaining = obs["steps_remaining"]
        return ACTIONS[self.policy[remaining][self.index[state]]]
