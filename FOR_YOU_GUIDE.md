# Hướng dẫn ForYou

File này là bản hướng dẫn phụ cho ForYou.

## Kiến trúc

1. Người dùng nhập câu hỏi trên giao diện web.
2. ForYou API Server nhận câu hỏi và xác định ý định như hỏi theo thể loại, tâm trạng, đạo diễn hoặc phim tương tự.
3. ForYou Action Server đọc dữ liệu từ `movies.db`.
4. Thuật toán gợi ý dựa trên nội dung tính điểm theo:
   - thể loại
   - tâm trạng
   - tag nội dung
   - đạo diễn
   - từ khóa trong mô tả
5. Bot trả lời bằng danh sách phim kèm lý do.

## Ví dụ giải thích khi vấn đáp

Nếu người dùng nhập `tôi muốn xem anime u ám`, hệ thống nhận ra:

- thể loại: `anime`
- tâm trạng: `u ám`

Sau đó hệ thống ưu tiên các phim có mood `u ám`, `rùng rợn`, `căng thẳng`, đồng thời trừ điểm các phim có mood ngược như `nhẹ nhàng`, `ấm áp`, `vui vẻ`.

Vì vậy ForYou sẽ ưu tiên các phim như `Perfect Blue`, `Akira`, `Ghost in the Shell`, thay vì `Ponyo` hoặc `Totoro`.
