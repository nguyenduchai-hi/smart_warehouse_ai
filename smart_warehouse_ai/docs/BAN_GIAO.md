# Bàn giao phần thuật toán • Nhóm 21

Chạy từ thư mục chứa agent.py với Python 3.9 trở lên. Hai thuật toán chỉ dùng thư viện chuẩn. Ví dụ dưới đây dành cho Bash. Bản sao của Hải trong agent_baseline.py và toàn bộ core, web được giữ nguyên. Không dùng kết quả cũ mang nhãn agent trong results/sweep_summary.csv để đại diện cho Value Iteration vì khi tạo bảng đó agent.py vẫn là BFS.

## Kiểm chứng bản hiện tại

```bash
python3 -B -m unittest discover -s tests -v
for file in agent_baseline agent; do
  for p in 0.2 0.7; do
    python3 -B evaluate.py --agent "$file.py" --seeds 10 --slip "$p" --output "/tmp/${file}_$p.json"
    diff -u "results/verification/${file}_$p.json" "/tmp/${file}_$p.json"
  done
done
python3 -B analyze_failures.py --agent agent_baseline.py --slip 0.7 --map warehouse_a --seed 0 --detail
python3 -B analyze_failures.py --agent agent.py --slip 0.7 --map warehouse_c --seed 8 --detail
```

Các kiểm tra dùng 3 kho, 10 seed từ 0 đến 9 cho mỗi kho, tối đa 100 bước. Mỗi ô trong bảng tổng hợp 30 lượt cho một thuật toán tại một mức trượt. Không gộp với lần quét 50 seed của Hải.

| Trượt | Agent | Thành công | Thưởng TB | Bước TB | Bước TB khi thành công |
|---|---|---:|---:|---:|---:|
| 20% | BFS | 30/30 | 11,163 | 18,37 | 18,37 |
| 20% | VI | 30/30 | 11,317 | 18,33 | 18,33 |
| 70% | BFS | 19/30 | −15,567 | 76,20 | 62,42 |
| 70% | VI | 28/30 | −3,707 | 61,03 | 58,25 |

Ở mức 20%, lợi thế về điểm chỉ là 0,154. Ở mức 70%, VI tăng 30 điểm phần trăm thành công, giảm 15,17 bước trung bình và tăng 11,860 điểm. Cột cuối có mẫu số khác nhau, nên không dùng riêng cột này để so tốc độ. Các kết luận chỉ áp dụng cho bộ thử trên.

## Ghi chú vấn đáp của Hải

BFS duyệt theo lớp với chi phí mỗi cạnh bằng một. Khi đưa ô mới vào hàng đợi, lưu hành động đầu tiên từ ô xuất phát để không phải dựng lại đường. Hướng đầu tiên được tính lại sau mỗi lần quan sát. Độ phức tạp mỗi quyết định là O(V + E) thời gian, O(V) bộ nhớ. Bản đồ bị chia cắt có thể khiến robot không tìm được đường và chọn hành động dự phòng đến hết giờ.

Ở kho A, seed 0, mức trượt 70%, BFS va chạm 69 lần và chưa lấy được hàng sau 100 bước. VI lấy hàng ở bước 25, giao ở bước 47, va chạm 14 lần và đạt 2,10 điểm. Cùng seed giúp tái lập lần chạy nhưng khi lệnh khác nhau thì hướng vật lý cũng có thể khác.

## Ghi chú vấn đáp của Nam

Gọi h là số bước còn lại, s gồm vị trí và trạng thái mang hàng. Đặt V(0,s) = 0 và giá trị sau khi giao bằng 0. Tại mỗi lớp h, tính cho từng hướng vật lý d đại lượng U(d) = R(s,d) + V(h−1,s′). Khi chọn UP, kỳ vọng là (1−p)U(UP) + p/2 × [U(LEFT) + U(RIGHT)]. Các lệnh khác xoay tương tự. Chọn giá trị lớn nhất và lưu hành động. Nếu bằng nhau, chọn theo thứ tự UP, RIGHT, DOWN, LEFT. Khi hai hướng cùng va tường, cộng cả hai xác suất.

Không chiết khấu vì bài chấm tổng điểm trong thời hạn hữu hạn. Việc lùi từ cuối về đầu tính chính xác kỳ vọng theo mô hình, không cần tiêu chí dừng gần đúng. Chính sách tối ưu cho tổng thưởng kỳ vọng có thể khác chính sách tối ưu tỷ lệ thành công. Ở kho C, seed 8 và 9, mức trượt 70%, cả hai lần VI đều hết giờ sau khi lấy hàng. Có thể thử ưu tiên xác suất giao trước hạn rồi xét điểm khi hòa.

Mỗi lần tính chính sách giữ hai lớp giá trị và một byte hành động cho mỗi trạng thái chưa kết thúc tại mỗi thời hạn. Bộ nhớ đệm dùng lại tối đa 12 cấu hình theo lưới, P, G, thưởng, mức trượt và thời hạn. Không lưu seed hoặc kết quả chạy. Khi chấm chỉ cần agent.py. Bộ test đối chiếu trực tiếp giá trị hành động với engine trên hai lưới mới, hai mức phạt va chạm, bốn mức trượt và tám thời hạn. Test giới hạn 100 bước của agent mẫu vẫn được chạy riêng.

## Kiên tiếp tục từ đây

1. Viết script chạy cặp agent_baseline.py và agent.py với cùng cấu hình. Có thể mở rộng sweep.py. Xuất vào results/comparison/ để bảo toàn dữ liệu gốc. Đề yêu cầu cấu hình chuẩn 0,2 và ít nhất một thay đổi. Kế hoạch nhóm đề xuất các mức 0, 0,2, 0,4, 0,6, 0,7, 0,8 tương ứng 180 lượt mỗi thuật toán.
2. Tổng hợp đủ bốn chỉ số, đối chiếu hai cấu hình đã kiểm chứng. Vẽ biểu đồ tỷ lệ thành công và thưởng trung bình theo xác suất trượt. Giữ số seed cố định trên tất cả các mức. Kiểm thử chéo BFS.
3. Dùng Nam_Hai.html làm nguồn slide, chỉnh văn bản trong mã HTML rồi in PDF ngang, không lề, tắt đầu và chân trang. Có thể dùng trực tiếp Nam_Hai.pdf và chèn phần thực nghiệm trước trang kết luận. Kiểm tra lại kết luận, giữ tối thiểu hai bảng hoặc biểu đồ, xuất slide_report.pdf.
4. Nhóm hoàn tất contributions.md và kiểm thử cá nhân. Sau khi xác nhận nội dung, chạy python3 -B package_submission.py để tạo AI_Warehouse_Group21.zip. Chỉ nộp lên Canvas khi đã kiểm tra ZIP. Không đưa báo cáo cá nhân cũ có chỗ trống vào bài nộp.
