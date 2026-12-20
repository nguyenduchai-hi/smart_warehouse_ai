# Nhóm 21 • Smart Warehouse AI Challenge

Bảng theo dõi đóng góp cần được từng thành viên xác nhận bằng hoạt động thực tế.

| Thành viên | Phạm vi | Minh chứng hiện có | Việc cần xác nhận |
|---|---|---|---|
| Nguyễn Đức Hải | BFS, quét mức trượt, phân tích thất bại | `agent_baseline.py`, `sweep.py`, `analyze_failures.py`, `inspect_episode.py`; lịch sử commit `6010ee2` và báo cáo BFS `1732d01` | Kiểm thử chéo Value Iteration; bổ sung log cá nhân nếu có |
| Lê Mậu Nam | Mô hình MDP, Value Iteration hữu hạn, kiểm thử chính sách | `agent.py`, `tests/test_planning.py`, `docs/Nam_Hai.pdf`, `results/verification/`; commit `8eaaf1b`, `966977a`, `5ed7ae7` | Xác nhận kiểm thử chéo script so sánh của Kiên |
| Hoàng Trung Kiên | So sánh hai thuật toán, biểu đồ, tổng hợp báo cáo | `compare_algorithms.py`, `results/kien_comparison/`, báo cáo tổng hợp (sau khi commit) | Chạy script trên máy của Kiên; ghi log cá nhân và xác nhận phần viết/biên tập |

## Kiểm thử chéo cá nhân

Không dùng kết quả chạy của thành viên khác để xác nhận thay. Người kiểm thử tự chạy lệnh, lưu log và ghi ngày/commit đã kiểm tra.

| Người kiểm thử | Tác giả phần được kiểm | Kịch bản và tiêu chí | Kết quả cá nhân |
|---|---|---|---|
| Hải | Nam | Kiểm tra công thức Bellman với engine khi đổi xác suất trượt, thời hạn và reward | Cần Hải tự chạy và xác nhận |
| Nam | Kiên | Chạy `python compare_algorithms.py --seeds 10 --slips 0.2 0.7`; xác minh đúng 3 kho × 10 seed, đối chiếu `success_rate`, `mean_reward`, `mean_steps`, `mean_steps_successful` với `evaluate.py` | Cần Nam tự chạy và xác nhận |
| Kiên | Hải | Chạy `python -m unittest tests.test_planning.PlanningTests.test_bfs_replans_and_switches_target -v`; kiểm tra BFS đổi hướng sau trượt, chuyển đích sau khi nhận hàng và chọn đường ngắn nhất khi slip = 0 | Cần Kiên tự chạy và ghi ngày/kết quả |

> Các dòng “cần xác nhận” không phải minh chứng đã hoàn thành. Chỉ đổi thành “Đạt” sau khi chính người phụ trách chạy và ghi log.
