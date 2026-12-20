# Nhóm 21 — Smart Warehouse AI Challenge (INT3401 7)

## Phân công và minh chứng

| Thành viên | Phạm vi công việc | Minh chứng trên GitHub (main trước rà soát) |
|---|---|---|
| Nguyễn Đức Hải | Baseline BFS, lập lại kế hoạch, khảo sát mức trượt, phân tích thất bại | `agent_baseline.py`, `sweep.py`, `analyze_failures.py`, `inspect_episode.py`; commit `6010ee2`, `1732d01`; báo cáo BFS |
| Lê Mậu Nam | MDP, Value Iteration hữu hạn, kiểm thử chính sách, bàn giao thí nghiệm | `agent.py`, `tests/test_planning.py`, `docs/Nam_Hai.pdf` (bản gốc); commit `8eaaf1b`, `966977a`, `28db10b`, `5ed7ae7` |
| Hoàng Trung Kiên | So sánh thuật toán, dữ liệu cùng map/seed, biểu đồ, tổng hợp báo cáo | `compare_algorithms.py`, `summary.csv`, `episodes.csv`, `paired_differences.csv`, báo cáo tổng hợp; commit `74698eb` |

Các thay đổi về Value Iteration, test và tài liệu ban đầu có hỗ trợ AI theo ghi chú của nhóm. Đợt rà soát tiếp theo có hỗ trợ AI: sửa vị trí và logic script, tạo thêm bài kiểm thử, tái chạy số liệu, thiết kế slide và đóng gói. Đây không phải minh chứng trực tiếp lập trình hay kiểm thử cá nhân thay cho sinh viên.

## Kiểm thử chéo cá nhân

Tại thời điểm tạo nhánh review, cả 3 chưa tự xác nhận kiểm thử chéo. Script đóng gói sẽ đưa các log cá nhân hợp lệ vào bảng bên dưới.

<!-- CROSSCHECK_RECORDS -->

## Kiểm chứng kỹ thuật

Bản rà soát giữ nguyên mã BFS, Value Iteration, core và web của commit `91993742e8e8b4284d7a974099f290165fe55764`. Có 23 unittest đạt (13 bài có sẵn, 10 bài bổ sung theo phạm vi kiểm thử chéo), 360 lượt thí nghiệm (6 mức trượt × 3 map × 10 seed × 2 thuật toán). Xem `results/verification/` và `results/comparison/`. Kết quả kiểm tra tự động không thay thế việc từng thành viên thực sự kiểm thử chéo.
