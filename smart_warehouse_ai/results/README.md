# Kết quả đánh giá

Dữ liệu chính: `comparison/summary.csv` (12 hàng), `by_map.csv`, `episodes.csv` (360 lượt), `paired_differences.csv` (180 cặp), `summary.json`, 4 biểu đồ SVG. Mỗi mức trượt sử dụng cùng 3 kho và seed 0–9 cho mỗi thuật toán, giới hạn 100 bước.

`verification/`: kết quả chạy lại riêng bằng CLI chính thức ở p = 0,2 và 0,7, log 23 unittest, log 10 kiểm thử chéo tự động, phân tích tình huống thất bại. Đây không phải log cá nhân.

`crosschecks/`: dành cho người thực hiện chạy và tự xác nhận. Bản review chưa có ba log này.

Chạy lại trong thư mục dự án đầy đủ:
```bash
python compare_algorithms.py --seeds 10 --slips 0 0.2 0.4 0.6 0.7 0.8
python -m unittest discover -s tests -v
```

Mã nguồn gốc của engine/agent ở repository https://github.com/nguyenduchai-hi/smart_warehouse_ai, commit 91993742e8e8b4284d7a974099f290165fe55764. Bản review chỉ thay script thí nghiệm, test, tài liệu và tổ chức file.
