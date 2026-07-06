# ForYou - Chatbot gợi ý anime

ForYou là hệ thống gợi ý anime cho báo cáo môn Trí tuệ nhân tạo.

## Điểm chính

- Hiểu câu hỏi tự nhiên bằng tiếng Việt sử dụng Rasa NLU (DIETClassifier).
- Gợi ý anime theo đạo diễn, thể loại, tâm trạng và anime tương tự.
- Lưu dữ liệu anime bằng SQLite trong `movies.db`.
- Lõi Recommendation Engine sử dụng **TF-IDF Vectorization** và **Cosine Similarity** (Machine Learning) để tìm các phim có ngữ nghĩa gần với yêu cầu nhất.
- Có giao diện web tại thư mục `web`.

## Chạy nhanh
.venv\Scripts\activate  

Mở 3 terminal PowerShell.

Trước khi chạy, cả 3 terminal đều cần đứng trong thư mục chứa file README này.

Terminal 1:

```powershell
.\scripts\for_you_action_server.ps1
```

Terminal 2:

```powershell
.\scripts\for_you_api_server.ps1
```

Terminal 3:

```powershell
.\scripts\for_you_web.ps1
```

Sau đó mở trình duyệt:

```text
http://localhost:8080
```

## Đánh giá hệ thống AI (Evaluation)
Để kiểm tra độ chính xác (Precision, Recall, NDCG) của thuật toán TF-IDF, chạy lệnh sau:
```powershell
$env:PYTHONUTF8="1"
.\.venv\Scripts\python -m actions.evaluate
```

## Tạo lại database anime

```powershell
.\.venv\Scripts\python scripts\create_movies_db.py
```

## Train lại mô hình hội thoại

```powershell
.\scripts\for_you_train.ps1
```

## Câu hỏi demo

- `tôi muốn xem anime u ám`
- `tôi thích Ponyo, gợi ý phim tương tự`
- `gợi ý phim của Hayao Miyazaki`
- `cho mình phim trinh thám căng thẳng`
- `mình thích Perfect Blue, có phim nào u ám tương tự không`
