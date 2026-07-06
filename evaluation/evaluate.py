import math
from typing import List, Dict, Set
from actions.actions import MovieRepository
from actions.utils import DB_PATH, split_values
from recommenders.tfidf import TFIDFRecommender
from recommenders.dense import DenseEmbeddingRecommender
from recommenders.hybrid import HybridRecommender

def get_movie_features(movie: Dict) -> Set[str]:
    genres = set(split_values(movie["genres"]))
    moods = set(split_values(movie["moods"]))
    tags = set(split_values(movie["tags"]))
    return genres.union(moods).union(tags)

def is_relevant(source: Dict, candidate: Dict, threshold: int = 2) -> bool:
    source_features = get_movie_features(source)
    candidate_features = get_movie_features(candidate)
    return len(source_features.intersection(candidate_features)) >= threshold

def precision_at_k(recommended_ids: List[int], relevant_ids: Set[int], k: int) -> float:
    if k == 0: return 0.0
    hits = sum(1 for doc_id in recommended_ids[:k] if doc_id in relevant_ids)
    return hits / k

def recall_at_k(recommended_ids: List[int], relevant_ids: Set[int], k: int) -> float:
    if not relevant_ids: return 1.0
    hits = sum(1 for doc_id in recommended_ids[:k] if doc_id in relevant_ids)
    return hits / len(relevant_ids)

def ndcg_at_k(recommended_ids: List[int], relevant_ids: Set[int], k: int) -> float:
    dcg = sum(1.0 / math.log2(i + 2) for i, doc_id in enumerate(recommended_ids[:k]) if doc_id in relevant_ids)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(min(len(relevant_ids), k)))
    return dcg / idcg if idcg > 0 else 0.0

def average_precision(recommended_ids: List[int], relevant_ids: Set[int], k: int) -> float:
    hits = 0
    sum_precs = 0.0
    for i, doc_id in enumerate(recommended_ids[:k]):
        if doc_id in relevant_ids:
            hits += 1
            sum_precs += hits / (i + 1.0)
    return sum_precs / min(len(relevant_ids), k) if relevant_ids else 0.0

def reciprocal_rank(recommended_ids: List[int], relevant_ids: Set[int], k: int) -> float:
    for i, doc_id in enumerate(recommended_ids[:k]):
        if doc_id in relevant_ids:
            return 1.0 / (i + 1.0)
    return 0.0

def hit_rate(recommended_ids: List[int], relevant_ids: Set[int], k: int) -> float:
    for doc_id in recommended_ids[:k]:
        if doc_id in relevant_ids:
            return 1.0
    return 0.0

def evaluate_recommender(name: str, recommender, movies: List[Dict], k: int = 4):
    total_precision = total_recall = total_ndcg = total_ap = total_rr = total_hr = 0.0
    valid_queries = 0
    
    for source_movie in movies:
        relevant_ids = {m["id"] for m in movies if m["id"] != source_movie["id"] and is_relevant(source_movie, m)}
        if not relevant_ids: continue
            
        recommendations = recommender.recommend_similar(source_movie, limit=k)
        recommended_ids = [m["id"] for m, _, _ in recommendations]
        
        total_precision += precision_at_k(recommended_ids, relevant_ids, k)
        total_recall += recall_at_k(recommended_ids, relevant_ids, k)
        total_ndcg += ndcg_at_k(recommended_ids, relevant_ids, k)
        total_ap += average_precision(recommended_ids, relevant_ids, k)
        total_rr += reciprocal_rank(recommended_ids, relevant_ids, k)
        total_hr += hit_rate(recommended_ids, relevant_ids, k)
        valid_queries += 1

    if valid_queries == 0: return None
        
    return {
        "Name": name,
        "P@K": total_precision / valid_queries,
        "R@K": total_recall / valid_queries,
        "NDCG@K": total_ndcg / valid_queries,
        "MAP": total_ap / valid_queries,
        "MRR": total_rr / valid_queries,
        "HitRate": total_hr / valid_queries
    }

def main() -> None:
    repo = MovieRepository(DB_PATH)
    movies = repo.all_movies()
    
    print("Khởi tạo các mô hình...")
    tfidf = TFIDFRecommender(movies)
    dense = DenseEmbeddingRecommender(movies)
    hybrid = HybridRecommender(movies, tfidf_weight=0.3, dense_weight=0.7)
    
    models = [
        ("TF-IDF Baseline", tfidf),
        ("Dense Embedding (SBERT)", dense),
        ("Hybrid (TF-IDF 0.3 + Dense 0.7)", hybrid)
    ]
    
    print("\n--- KẾT QUẢ ĐÁNH GIÁ (K=4) ---")
    print(f"{'Mô hình':<35} | P@4    | R@4    | NDCG@4 | MAP    | MRR    | HitRate")
    print("-" * 90)
    for name, model in models:
        res = evaluate_recommender(name, model, movies, k=4)
        if res:
            print(f"{res['Name']:<35} | {res['P@K']:.4f} | {res['R@K']:.4f} | {res['NDCG@K']:.4f} | {res['MAP']:.4f} | {res['MRR']:.4f} | {res['HitRate']:.4f}")

if __name__ == "__main__":
    main()
