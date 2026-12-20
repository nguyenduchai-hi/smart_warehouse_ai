# Phần việc của Kiên - Nhóm 21

## Script so sánh

Chạy trong thư mục `smart_warehouse_ai/`:

```bash
python compare_algorithms.py --seeds 10 --slips 0.2 0.7
```

Script sử dụng đúng `core.runner.evaluate`, chạy cả `agent_baseline.py` và `agent.py` trên cùng 3 bản đồ, cùng seed `0..9`, cùng mức trượt. Kết quả nằm trong `results/kien_comparison/` gồm:

- `summary.csv`, `summary.json`: bốn chỉ số tổng hợp.
- `episodes.csv`: kết quả từng bản đồ/seed để truy xuất.
- `paired_differences.csv`: chênh lệch VI trừ BFS trên các cặp cùng seed.
- `success_rate.png`, `mean_reward.png`, `mean_steps.png`: biểu đồ theo xác suất trượt.

## Lưu ý về dữ liệu

Không dùng `results/sweep_summary.csv` cũ để so sánh BFS với VI: ghi chú `docs/BAN_GIAO.md` nói rõ file đó được sinh khi `agent.py` vẫn còn là BFS. Sử dụng các file `results/verification/agent_baseline_*.json` và `agent_*.json` đã tạo bằng hai agent riêng biệt hoặc chạy lại script trên máy nhóm.

Các kết quả đã lưu trong `results/verification/`:

| Slip | Thuật toán | Thành công | Reward TB | Bước TB | Bước TB thành công |
|---:|---|---:|---:|---:|---:|
| 0.2 | BFS | 30/30 (100%) | 11.163 | 18.37 | 18.37 |
| 0.2 | Value Iteration | 30/30 (100%) | 11.317 | 18.33 | 18.33 |
| 0.7 | BFS | 19/30 (63.33%) | -15.567 | 76.20 | 62.42 |
| 0.7 | Value Iteration | 28/30 (93.33%) | -3.707 | 61.03 | 58.25 |

`mean_steps_successful` được tính riêng trên các episode thành công; do đó mẫu số ở mức slip 0.7 khác nhau giữa hai agent. Không dùng riêng chỉ số này để so sánh thời gian hoàn tất giữa toàn bộ episode.

## Nội dung kiểm thử chéo của Kiên

Lệnh cần tự chạy và lưu terminal output trước khi xác nhận đóng góp cá nhân:

```bash
python -m unittest tests.test_planning.PlanningTests.test_bfs_replans_and_switches_target -v
```

Tiêu chí: BFS tính lại từ vị trí mới sau khi trượt; khi `carrying=True` đổi mục tiêu từ P sang G; và khi slip = 0, BFS tìm được đường ngắn nhất. Không ghi kết quả là “đã kiểm thử” chỉ dựa trên log của người khác.
