from typing import Dict, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from recommenders.base import BaseRecommender
from actions.utils import normalize_text, split_values, OPPOSITE_MOODS

class TFIDFRecommender(BaseRecommender):
    def __init__(self, movies: List[Dict]):
        super().__init__(movies)
        self.vectorizer = TfidfVectorizer()
        # Xây dựng văn bản mô tả tổng hợp cho mỗi phim để vector hóa
        self.movie_docs = [self._build_movie_text(m) for m in movies]
        # Tạo TF-IDF matrix một lần duy nhất lúc khởi tạo
        self.tfidf_matrix = self.vectorizer.fit_transform(self.movie_docs)

    def _build_movie_text(self, movie: Dict) -> str:
        # Gộp tất cả text features, có thể nhân bản để tăng trọng số cho các field quan trọng
        genres = " ".join([movie["genres"]] * 3)
        moods = " ".join([movie["moods"]] * 4)
        tags = movie["tags"]
        director = " ".join([movie["director"]] * 3)
        desc = movie["description"]
        text = f"{genres} {moods} {tags} {director} {desc}"
        return normalize_text(text)

    def _build_query_text(self, profile: Dict) -> str:
        genres = " ".join(profile.get("genres", []))
        moods = " ".join(profile.get("moods", []))
        tags = " ".join(profile.get("tags", []))
        keywords = " ".join(profile.get("keywords", []))
        director = profile.get("director", "")
        text = f"{genres} {moods} {tags} {keywords} {director}"
        return normalize_text(text)

    def recommend_by_profile(self, profile: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        query_text = self._build_query_text(profile)
        if not query_text.strip():
            return []
            
        # Vector hóa user query
        query_vec = self.vectorizer.transform([query_text])
        # Tính Cosine Similarity giữa query và toàn bộ database
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        scored = []
        profile_moods = set(profile.get("moods", []))
        
        for i, movie in enumerate(self.movies):
            score = similarities[i]
            if score <= 0:
                continue
                
            penalty = 0
            movie_moods = set(split_values(movie["moods"]))
            for requested_mood in profile_moods:
                opposite = OPPOSITE_MOODS.get(requested_mood, set())
                conflict = movie_moods.intersection(opposite)
                mood_overlap = movie_moods.intersection(profile_moods)
                if conflict and not mood_overlap:
                    penalty = 0.5 
            
            final_score = score - penalty
            if final_score > 0:
                reasons = self._generate_reasons(movie, profile)
                scored.append((movie, final_score, reasons))
                
        # Sắp xếp theo score giảm dần
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]

    def recommend_similar(self, source_movie: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        # Tìm vị trí phim nguồn trong TF-IDF matrix
        idx = next((i for i, m in enumerate(self.movies) if m["id"] == source_movie["id"]), -1)
        if idx == -1:
            return []
            
        source_vec = self.tfidf_matrix[idx]
        # Tính Cosine Similarity
        similarities = cosine_similarity(source_vec, self.tfidf_matrix).flatten()
        
        scored = []
        source_profile = {
            "genres": split_values(source_movie["genres"]),
            "moods": split_values(source_movie["moods"]),
            "tags": split_values(source_movie["tags"]),
            "director": source_movie["director"]
        }
        
        for i, movie in enumerate(self.movies):
            if movie["id"] == source_movie["id"]:
                continue # Bỏ qua chính phim đó
            score = similarities[i]
            if score > 0:
                reasons = self._generate_reasons(movie, source_profile)
                scored.append((movie, score, reasons))
                
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]
