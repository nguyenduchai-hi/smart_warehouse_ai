# Nhóm 21 • Smart Warehouse AI Challenge

Bảng theo dõi trước khi nộp. Nhóm cần xác nhận phần trực tiếp lập trình và kết quả kiểm thử của từng người. Các thay đổi về Value Iteration, test và tài liệu trong bản làm việc này có hỗ trợ của AI.

| Thành viên | Phạm vi | Minh chứng hiện có | Việc cần xác nhận |
|---|---|---|---|
| Nguyễn Đức Hải | BFS, quét mức trượt, phân tích thất bại | agent_baseline.py, sweep.py, analyze_failures.py, inspect_episode.py trong lịch sử 6010ee2 và báo cáo 1732d01 | Kiểm thử Value Iteration và ghi nhận kết quả |
| Lê Mậu Nam | Mô hình MDP, Value Iteration hữu hạn, phân tích chính sách | agent.py, tests/test_planning.py, docs/Nam_Hai.pdf, results/verification/ | Trực tiếp lập trình hoặc viết test, kiểm tra script của Kiên khi có |
| Hoàng Trung Kiên | So sánh hai thuật toán, biểu đồ, tổng hợp báo cáo | Chưa nhận mã so sánh mới | Viết script, kiểm thử BFS và hoàn thiện báo cáo |

## Kiểm thử chéo cá nhân

Kết quả chạy tự động trong thư mục verification là dữ liệu tham chiếu. Mỗi người cần kiểm thử phần của người khác, ghi ngày, phiên bản, lệnh, kỳ vọng, kết quả quan sát, lỗi và cách xử lý nếu có. Có thể dẫn đường dẫn commit hoặc log. Không dùng kết quả của người khác để xác nhận thay.

| Người kiểm thử | Tác giả phần được kiểm | Kịch bản và tiêu chí | Kết quả cá nhân |
|---|---|---|---|
| Hải | Nam | Chạy test_policy_against_engine và thử bản đồ mới. Đối chiếu kỳ vọng Bellman với engine khi đổi mức trượt và thời hạn. | Chờ Hải |
| Nam | Kiên | Đối chiếu từng cặp kho và seed với evaluate.py. Kiểm tra loại lượt thất bại khi tính mean_steps_successful và báo giá trị thiếu nếu không có lượt thành công. | Chờ script của Kiên |
| Kiên | Hải | Chạy test_bfs_replans_and_switches_target. Xác minh đổi hướng sau trượt, chuyển đích khi lấy hàng và đường ngắn nhất khi không trượt. | Chờ Kiên |
