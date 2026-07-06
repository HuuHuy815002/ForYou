from typing import Dict, List, Tuple
from recommenders.base import BaseRecommender
from recommenders.tfidf import TFIDFRecommender
from recommenders.dense import DenseEmbeddingRecommender

class HybridRecommender(BaseRecommender):
    def __init__(self, movies: List[Dict], tfidf_weight: float = 0.3, dense_weight: float = 0.7, cf_weight: float = 0.0):
        super().__init__(movies)
        self.tfidf_recommender = TFIDFRecommender(movies)
        self.dense_recommender = DenseEmbeddingRecommender(movies)
        
        self.tfidf_weight = tfidf_weight
        self.dense_weight = dense_weight
        self.cf_weight = cf_weight
        
        # Placeholder cho Collaborative Filtering
        # self.cf_recommender = CollaborativeRecommender(users, ratings) if cf_weight > 0 else None

    def _combine_scores(self, tfidf_results, dense_results) -> List[Tuple[Dict, float, List[str]]]:
        scores = {}
        reasons_map = {}
        
        # Hàm normalize scores về [0, 1] để dễ kết hợp
        def _normalize(results):
            if not results: return {}
            max_val = max([res[1] for res in results]) if results[0][1] > 0 else 1.0
            return {res[0]["id"]: (res[1] / max_val if max_val > 0 else 0.0, res[0], res[2]) for res in results}
            
        tfidf_norm = _normalize(tfidf_results)
        dense_norm = _normalize(dense_results)
        
        all_ids = set(tfidf_norm.keys()).union(set(dense_norm.keys()))
        
        scored_list = []
        for mid in all_ids:
            movie = None
            t_score, d_score = 0.0, 0.0
            reasons = []
            
            if mid in tfidf_norm:
                t_score, movie, t_reasons = tfidf_norm[mid]
                reasons.extend(t_reasons)
                
            if mid in dense_norm:
                d_score, movie, d_reasons = dense_norm[mid]
                for dr in d_reasons:
                    if dr not in reasons:
                        reasons.append(dr)
            
            cf_score = 0.0 # Placeholder
            
            final_score = (t_score * self.tfidf_weight) + (d_score * self.dense_weight) + (cf_score * self.cf_weight)
            scored_list.append((movie, final_score, reasons))
            
        scored_list.sort(key=lambda item: item[1], reverse=True)
        return scored_list

    def recommend_by_profile(self, profile: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        # Lấy top 10 từ mỗi mô hình để combine cho chính xác
        t_res = self.tfidf_recommender.recommend_by_profile(profile, limit=10)
        d_res = self.dense_recommender.recommend_by_profile(profile, limit=10)
        
        combined = self._combine_scores(t_res, d_res)
        return combined[:limit]

    def recommend_similar(self, source_movie: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        t_res = self.tfidf_recommender.recommend_similar(source_movie, limit=10)
        d_res = self.dense_recommender.recommend_similar(source_movie, limit=10)
        
        combined = self._combine_scores(t_res, d_res)
        return combined[:limit]
