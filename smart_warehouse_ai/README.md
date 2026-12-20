# Smart Warehouse AI Challenge — Nhóm 21 (INT3401 7)

Nguyễn Đức Hải — Lê Mậu Nam — Hoàng Trung Kiên

Agent cuối cùng: Value Iteration hữu hạn. Baseline: BFS lập lại kế hoạch mỗi bước.
Python 3.9+; các script bên dưới chỉ dùng thư viện chuẩn. Engine và web giữ nguyên.

## Tổ chức thư mục

- `agent.py`: agent nộp, độc lập.
- `agent_baseline.py`: BFS.
- `core/`, `web/`, `evaluate.py`: công cụ của giảng viên.
- `compare_algorithms.py`: đánh giá cùng seed, xuất dữ liệu, chênh lệch cặp, biểu đồ SVG.
- `tests/`, `crosscheck.py`: kiểm thử và minh chứng tự xác nhận.
- `results/comparison/`: dữ liệu 360 episode.
- `results/verification/`: log kiểm tra độc lập.
- `results/crosschecks/`: chỉ chứa log cá nhân thật sau khi từng thành viên xác nhận.
- `docs/archive/`: báo cáo và dữ liệu cũ (không dùng để chấm kết quả VI).
- `slide_report.pdf`, `contributions.md`, `package_submission.py`: tài liệu và đóng gói.

## Chạy

Mở terminal trong thư mục `smart_warehouse_ai/`:

```bash
python -m unittest discover -s tests -v
python evaluate.py --agent agent.py --seeds 10 --slip 0.2
python compare_algorithms.py --seeds 10 --slips 0 0.2 0.4 0.6 0.7 0.8
python web/server.py
```

Giao diện mô phỏng: http://127.0.0.1:8765 .

## Hoàn thành kiểm thử chéo

Chạy trên **bản code cùng phiên bản**, mỗi người tự đọc code phần được giao, tự chạy đúng lệnh và nhập tên đầy đủ, nhận xét thực tế khi được hỏi:

| Thành viên | Phần xem lại | Lệnh |
|---|---|---|
| Nguyễn Đức Hải | Value Iteration của Nam | `python crosscheck.py hai --record` |
| Lê Mậu Nam | Script so sánh của Kiên | `python crosscheck.py nam --record` |
| Hoàng Trung Kiên | BFS của Hải | `python crosscheck.py kien --record` |

Mỗi lệnh ghi log kiểm thử, thời điểm, nhận xét tự xác nhận và SHA-256 của các file liên quan. Chỉ người thực hiện mới tự xác nhận; `python crosscheck.py all` chỉ chạy kiểm tra tự động. Sau khi 3 người chạy xong, tập hợp `hai.json`, `nam.json`, `kien.json` vào cùng `results/crosschecks/`. Kiểm tra log và nhận xét trước khi nộp; tool không xác minh danh tính.

```bash
python package_submission.py --review  # ZIP để nhóm duyệt (không nộp)
python package_submission.py           # ZIP Canvas, yêu cầu đủ 3 log hợp lệ
```

Nộp `AI_Warehouse_Group21.zip` trên Canvas sau khi duyệt nội dung. ZIP gồm agent, slide báo cáo, bảng đóng góp và dữ liệu/log. Không sửa engine, không dùng số liệu cũ có nhãn VI khi agent thực tế còn là BFS.
