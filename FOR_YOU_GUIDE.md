# Hướng dẫn ForYou

File này là bản hướng dẫn phụ cho ForYou.

## Kiến trúc

1. Người dùng nhập câu hỏi trên giao diện web.
2. ForYou API Server nhận câu hỏi và xác định ý định như hỏi theo thể loại, tâm trạng, đạo diễn hoặc phim tương tự.
3. ForYou Action Server đọc dữ liệu từ `movies.db`.
4. Thuật toán gợi ý sử dụng **TF-IDF (Machine Learning)**:
   - Các phim được vector hóa (TF-IDF Vectorization) dựa trên thể loại, tâm trạng, tag, đạo diễn và mô tả.
   - Câu hỏi của người dùng được phân tích thành các từ khóa và cũng được vector hóa.
   - Sử dụng **Cosine Similarity** để tìm ra những phim có vector gần giống với yêu cầu của người dùng nhất.
5. Bot trả lời bằng danh sách phim kèm lý do (các keyword trùng khớp).

## Ví dụ giải thích khi vấn đáp

Nếu người dùng nhập `tôi muốn xem anime u ám`, hệ thống nhận ra:

- thể loại: `anime`
- tâm trạng: `u ám`

Hệ thống sẽ chuyển thành query text `"anime u ám"` và so sánh Cosine Similarity với toàn bộ database.
Đồng thời, hệ thống giữ lại logic an toàn: giảm điểm các phim có mood ngược (như `nhẹ nhàng`, `ấm áp`, `vui vẻ`).

Vì vậy ForYou sẽ ưu tiên các phim như `Perfect Blue`, `Akira`, `Ghost in the Shell`, thay vì `Ponyo` hoặc `Totoro`.

## Đánh giá hệ thống AI (Evaluation)

Để chạy hệ thống đánh giá các chỉ số Precision@K, Recall@K, và NDCG@K, sử dụng lệnh:
```powershell
$env:PYTHONUTF8="1"
.\.venv\Scripts\python -m actions.evaluate
```
