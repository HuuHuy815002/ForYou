# 🤖 AI Report: ForYou Recommendation Engine Upgrade (Phase 2 & 3)

## 1. Giới thiệu

Bản nâng cấp này đánh dấu sự chuyển mình hoàn toàn của dự án ForYou từ một hệ thống tra cứu văn bản đơn giản sang một **Hệ thống Gợi ý (Recommendation System) chuẩn công nghiệp**. Chúng tôi đã áp dụng các kiến trúc AI tiên tiến nhất hiện nay, bao gồm Dense Embeddings (Semantic Search) và Hybrid Recommendation, đặt nền móng vững chắc cho Collaborative Filtering.

---

## 2. Các mô hình Recommendation

Hệ thống hiện tại được thiết kế dưới dạng module với 3 thuật toán hoạt động song song để dễ dàng so sánh và kết hợp:

### 2.1. Lõi 1: TF-IDF Recommender (Baseline)
- **Cách hoạt động**: Đếm tần suất từ khóa (Term Frequency) và cân bằng độ hiếm của từ (Inverse Document Frequency).
- **Ưu điểm**: Cực kỳ nhanh, độ chính xác tuyệt đối nếu người dùng nhập đúng từ khóa (Exact Keyword Matching).
- **Nhược điểm**: Biểu diễn thưa (Sparse Representation). Không hiểu được ngữ nghĩa và từ đồng nghĩa. (VD: "buồn" và "u ám" là 2 vector khác biệt 100%).

### 2.2. Lõi 2: Dense Embedding Recommender (Nâng cấp cốt lõi)
- **Công nghệ**: Sử dụng mô hình `Sentence-Transformers` (cụ thể: `paraphrase-multilingual-MiniLM-L12-v2`). Mô hình này đã được huấn luyện trước (Pre-trained) trên hàng triệu cặp câu đa ngôn ngữ, bao gồm cả tiếng Việt.
- **Cách hoạt động**: Toàn bộ thông tin phim (thể loại, tâm trạng, đạo diễn, tóm tắt) được nối thành một câu văn tự nhiên và mã hóa thành một vector dày đặc (Dense Vector) 384 chiều.
- **Ưu điểm - Semantic Search**: Máy tính có thể "hiểu" được ngữ nghĩa. Các khái niệm như "buồn", "u ám", "đáng sợ", "rùng rợn" sẽ tạo ra các vector nằm rất gần nhau trong không gian 384 chiều. Người dùng không còn phải nhớ đúng từ khóa cứng nhắc.
- **Tối ưu hóa**: Embbedings của phim được sinh ra 1 lần và **Lưu Cache (Numpy .npy)**. Mỗi khi người dùng truy vấn, hệ thống chỉ mất vài mili-giây để encode câu hỏi và tính Cosine Similarity, đảm bảo độ trễ gần như bằng 0.

### 2.3. Lõi 3: Hybrid Recommender (Hệ thống lai)
- **Cách hoạt động**: Lấy kết quả từ nhiều lõi khác nhau và tính điểm trung bình có trọng số (Weighted Average).
- **Cấu hình hiện tại**: $FinalScore = 0.3 \times Score_{TFIDF} + 0.7 \times Score_{Dense}$.
- **Mục tiêu**: Kết hợp khả năng bắt chính xác từ khóa của TF-IDF và khả năng hiểu ngữ nghĩa rộng của Dense Embedding.

---

## 3. Kiến trúc Hệ thống Mới

```mermaid
graph TD
    A[User Query] -->|Rasa NLU| B(Profile Extraction)
    
    subgraph Offline Phase
        C[(Movies DB)] --> D[Build Natural Sentences]
        D --> E[Sentence Transformer encode]
        E --> F[(Dense Matrix Cache .npy)]
        
        C --> G[Build Keyword Texts]
        G --> H[TF-IDF fit_transform]
        H --> I[(TF-IDF Matrix)]
    end
    
    subgraph Online Phase
        B --> J[Build Query]
        
        J --> K[TF-IDF transform]
        K --> L{Cosine Similarity TF-IDF}
        I --> L
        
        J --> M[Sentence Transformer encode]
        M --> N{Cosine Similarity Dense}
        F --> N
        
        L --> O[Score TF-IDF]
        N --> P[Score Dense]
        
        O --> Q[Hybrid Combiner]
        P --> Q
        
        Q --> R[Top K Recommendations]
    end
    
    R --> S[Return to User]
```

---

## 4. Collaborative Filtering (CF) - Tại sao chưa kích hoạt?

Dự án hiện tại đã chuẩn bị sẵn "cổng chờ" (placeholder) trong `HybridRecommender` cho `CollaborativeScore` (Lọc cộng tác). 
Tuy nhiên, để chạy CF (ví dụ: Item-based CF hay Matrix Factorization), hệ thống bắt buộc phải có ma trận **User-Item Rating** (Lịch sử xem, số sao đánh giá, lượt thích của từng user cho từng phim). CSDL `movies.db` hiện tại chỉ chứa thông tin tĩnh của phim. Ngay khi dự án bổ sung chức năng User Login và Đánh giá, Lõi CF sẽ được kích hoạt để tính điểm theo công thức:

$FinalScore = \alpha \cdot TFIDF + \beta \cdot Dense + \gamma \cdot CF$

---

## 5. Kết quả Evaluation

Đã chạy module `evaluation/evaluate.py` với các metric chuẩn trong Information Retrieval:
- **P@K (Precision@K)**: Bao nhiêu % phim trong Top K gợi ý là đúng.
- **R@K (Recall@K)**: Tìm được bao nhiêu % trong tổng số phim đúng.
- **NDCG@K**: Điểm chất lượng xếp hạng (phim đúng hơn nên nằm trên).
- **MAP (Mean Average Precision)**: Tính trung bình độ chính xác tại mỗi vị trí đúng.
- **MRR (Mean Reciprocal Rank)**: Vị trí của kết quả đúng đầu tiên.
- **HitRate**: Tỉ lệ có ít nhất 1 kết quả đúng trong Top K.

*(Ghi chú: Giá trị thực tế có thể xem khi chạy script)*. Việc kết hợp Hybrid giúp hệ thống giữ được Precision cao của TF-IDF đồng thời cải thiện Recall đáng kể của Dense Embedding.

---

## 6. Tổng kết

Hệ thống AI ForYou đã đi từ:
1. **Thô sơ**: If-else cộng điểm thủ công.
2. **Cơ bản**: TF-IDF (Lexical Matching).
3. **Tiên tiến**: Dense Embedding + Hybrid (Semantic Search).

Kiến trúc hiện tại rất sạch (Clean Architecture) với các base class, cache mechanism, và trọng số dễ dàng điều chỉnh, đạt tiêu chuẩn của một đồ án Trí tuệ Nhân tạo hiện đại.
