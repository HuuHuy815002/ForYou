import os
import numpy as np
from typing import Dict, List, Tuple
from sklearn.metrics.pairwise import cosine_similarity
from recommenders.base import BaseRecommender
from actions.utils import split_values, BASE_DIR

class DenseEmbeddingRecommender(BaseRecommender):
    def __init__(self, movies: List[Dict]):
        super().__init__(movies)
        self.cache_path = BASE_DIR / "movie_embeddings.npy"
        
        # Chỉ nạp model khi thực sự cần (Lazy loading) để tránh chậm
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
        
        self.movie_docs = [self._build_movie_text(m) for m in movies]
        
        # Load hoặc build embeddings
        if self.cache_path.exists():
            print("Loading cached dense embeddings...")
            self.embeddings = np.load(str(self.cache_path))
            if self.embeddings.shape[0] != len(self.movies):
                print("Cache mismatch, rebuilding embeddings...")
                self.embeddings = self._build_embeddings()
        else:
            print("Building dense embeddings for the first time...")
            self.embeddings = self._build_embeddings()

    def _build_embeddings(self) -> np.ndarray:
        embeddings = self.model.encode(self.movie_docs, show_progress_bar=True)
        np.save(str(self.cache_path), embeddings)
        return embeddings

    def _build_movie_text(self, movie: Dict) -> str:
        # Đối với Dense Embeddings, viết thành câu văn tự nhiên sẽ tốt hơn là nối từ khóa
        genres = ", ".join(split_values(movie["genres"]))
        moods = ", ".join(split_values(movie["moods"]))
        tags = movie["tags"]
        director = movie["director"]
        desc = movie["description"]
        text = f"Phim {movie['title']} của đạo diễn {director}. Thể loại: {genres}. Cảm giác: {moods}. Nội dung: {desc}. Từ khóa: {tags}"
        return text

    def _build_query_text(self, profile: Dict) -> str:
        parts = []
        if profile.get("genres"):
            parts.append("Thể loại: " + ", ".join(profile["genres"]))
        if profile.get("moods"):
            parts.append("Cảm giác: " + ", ".join(profile["moods"]))
        if profile.get("keywords"):
            parts.append("Từ khóa: " + " ".join(profile["keywords"]))
        if profile.get("director"):
            parts.append("Đạo diễn: " + profile["director"])
            
        text = ". ".join(parts)
        if not text:
            # Fallback
            text = " ".join(profile.get("tags", []))
        return text

    def recommend_by_profile(self, profile: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        query_text = self._build_query_text(profile)
        if not query_text.strip():
            return []
            
        query_vec = self.model.encode([query_text])
        similarities = cosine_similarity(query_vec, self.embeddings).flatten()
        
        scored = []
        for i, movie in enumerate(self.movies):
            score = float(similarities[i])
            if score > 0:
                reasons = self._generate_reasons(movie, profile)
                if not reasons:
                    reasons.append("ngữ nghĩa tương đồng")
                scored.append((movie, score, reasons))
                
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]

    def recommend_similar(self, source_movie: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        idx = next((i for i, m in enumerate(self.movies) if m["id"] == source_movie["id"]), -1)
        if idx == -1:
            return []
            
        source_vec = self.embeddings[idx].reshape(1, -1)
        similarities = cosine_similarity(source_vec, self.embeddings).flatten()
        
        scored = []
        source_profile = {
            "genres": split_values(source_movie["genres"]),
            "moods": split_values(source_movie["moods"]),
            "tags": split_values(source_movie["tags"]),
            "director": source_movie["director"]
        }
        
        for i, movie in enumerate(self.movies):
            if movie["id"] == source_movie["id"]:
                continue 
            score = float(similarities[i])
            if score > 0:
                reasons = self._generate_reasons(movie, source_profile)
                if not reasons:
                    reasons.append("nội dung và phong cách tương đồng")
                scored.append((movie, score, reasons))
                
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]
