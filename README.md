# Smart Warehouse AI – Nhóm 21

## Clone và chạy trên Python 3.9+

```bash
git clone --branch group21-submission-review --single-branch https://github.com/nguyenduchai-hi/smart_warehouse_ai.git warehouse21
cd warehouse21/smart_warehouse_ai
python3 -m unittest discover -s tests -v
```

## Kiểm thử chéo cá nhân

Mỗi người đọc phần code được giao, chạy lệnh của mình, xem kết quả rồi nhập họ tên và nhận xét thực tế.

| Người kiểm thử | Phần cần kiểm tra | Lệnh |
|---|---|---|
| Hải | Value Iteration của Nam | `python3 crosscheck.py hai --record` |
| Nam | So sánh thuật toán của Kiên | `python3 crosscheck.py nam --record` |
| Kiên | BFS của Hải | `python3 crosscheck.py kien --record` |

Gửi riêng file JSON trong `results/crosschecks/` cho người đóng gói. Tập hợp đủ ba log trong cùng thư mục rồi chạy `python3 package_submission.py` để tạo ZIP Canvas.

## Tài liệu và kết quả

Dùng [thư mục dự án](smart_warehouse_ai/), [slide báo cáo](smart_warehouse_ai/slide_report.pdf) và [kết quả 360 lượt](smart_warehouse_ai/results/comparison/). Các file so sánh và phân công ở thư mục ngoài cùng là bản cũ. Chạy mọi lệnh trong thư mục chứa agent.py.
