"""SMART WAREHOUSE AI CHALLENGE - BASELINE AGENT

Phương pháp: BFS (tìm kiếm theo chiều rộng) + replan ở MỖI bước.

Ý tưởng:
  - Mục tiêu hiện tại: P nếu chưa mang hàng (carrying = False), G nếu đã mang hàng.
  - Tìm đường ngắn nhất (theo số bước) từ vị trí hiện tại đến mục tiêu, coi
    ô '#' là vật cản và coi môi trường là XÁC ĐỊNH (bỏ qua xác suất trượt).
  - Chỉ thực hiện hành động đầu tiên của đường đi. Nếu robot bị trượt sang ô
    khác, bước sau BFS tự tính lại từ vị trí mới (không cần nhớ kế hoạch cũ).

Ưu điểm : đơn giản, nhanh, luôn tìm được đường ngắn nhất nếu tồn tại.
Nhược điểm: không xét rủi ro trượt (ví dụ đi sát tường/hành lang hẹp dễ bị
            va chạm và bị phạt), không tối ưu theo kỳ vọng reward.

Agent là không trạng thái (stateless) nên không phụ thuộc seed hay bản đồ cụ thể.
Chỉ dùng thư viện chuẩn của Python.
"""
from collections import deque

ACTIONS = ('UP', 'RIGHT', 'DOWN', 'LEFT')

# (d_row, d_col) của từng hành động. Hàng tăng dần xuống dưới, cột tăng dần sang phải.
DELTAS = {
    'UP': (-1, 0),
    'RIGHT': (0, 1),
    'DOWN': (1, 0),
    'LEFT': (0, -1),
}


def _to_rc(value):
    """Chuyển vị trí về dạng (row, col), chấp nhận tuple/list hoặc dict."""
    if isinstance(value, dict):
        r = value.get('row', value.get('r'))
        c = value.get('col', value.get('column', value.get('c')))
        return int(r), int(c)
    return int(value[0]), int(value[1])


def _is_wall(grid, r, c):
    """Ô (r, c) là vật cản? grid có thể là list[str] hoặc list[list[str]]."""
    return grid[r][c] == '#'


def bfs_first_action(grid, start, target):
    """Trả về hành động đầu tiên trên đường ngắn nhất start -> target.

    Trả về None nếu start == target hoặc không có đường đi.
    """
    if start == target:
        return None
    rows, cols = len(grid), len(grid[0])
    # first[(r, c)] = hành động đầu tiên dẫn tới ô đó từ start
    first = {start: None}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for action in ACTIONS:  # thứ tự cố định -> kết quả tái lập được
            dr, dc = DELTAS[action]
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if _is_wall(grid, nr, nc) or (nr, nc) in first:
                continue
            first[(nr, nc)] = action if (r, c) == start else first[(r, c)]
            if (nr, nc) == target:
                return first[(nr, nc)]
            queue.append((nr, nc))
    return None


class Agent:
    """Baseline: BFS đường ngắn nhất, replan mỗi bước."""

    def __init__(self):
        pass

    def reset(self, obs):
        """Gọi đầu mỗi episode. Baseline không giữ trạng thái nên không cần làm gì."""
        self.last_observation = obs

    def act(self, obs):
        grid = obs['grid']
        pos = _to_rc(obs['position'])
        # Chưa mang hàng -> đi tới P; đã mang hàng -> đi tới G
        target = _to_rc(obs['goal'] if obs['carrying'] else obs['pickup'])

        action = bfs_first_action(grid, pos, target)
        if action is not None:
            return action

        # Dự phòng (không có đường đi / đã ở mục tiêu): chọn hành động hợp lệ đầu tiên
        rows, cols = len(grid), len(grid[0])
        for a in ACTIONS:
            dr, dc = DELTAS[a]
            nr, nc = pos[0] + dr, pos[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and not _is_wall(grid, nr, nc):
                return a
        return 'UP'