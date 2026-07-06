from abc import ABC, abstractmethod
from typing import Dict, List, Tuple

class BaseRecommender(ABC):
    def __init__(self, movies: List[Dict]):
        self.movies = movies

    @abstractmethod
    def recommend_by_profile(self, profile: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        """Gợi ý phim dựa trên profile người dùng"""
        pass

    @abstractmethod
    def recommend_similar(self, source_movie: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        """Gợi ý phim tương tự với một phim cho trước"""
        pass

    def _generate_reasons(self, movie: Dict, profile: Dict) -> List[str]:
        """Hàm dùng chung để sinh lý do gợi ý dựa trên keyword matching (để giữ UX gốc)"""
        # Tránh circular import bằng cách import trong hàm
        from actions.actions import split_values, normalize_text
        reasons = []
        movie_genres = set(split_values(movie["genres"]))
        movie_moods = set(split_values(movie["moods"]))
        movie_tags = set(split_values(movie["tags"]))
        profile_genres = set(profile.get("genres", []))
        profile_moods = set(profile.get("moods", []))
        profile_tags = set(profile.get("tags", []))

        genre_overlap = movie_genres.intersection(profile_genres)
        if genre_overlap:
            reasons.append("đúng thể loại " + ", ".join(sorted(genre_overlap)))

        mood_overlap = movie_moods.intersection(profile_moods)
        if mood_overlap:
            reasons.append("đúng không khí " + ", ".join(sorted(mood_overlap)))

        tag_overlap = movie_tags.intersection(profile_tags)
        if tag_overlap:
            reasons.append("trùng tag " + ", ".join(sorted(tag_overlap)[:4]))
            
        director = profile.get("director")
        if director and normalize_text(director) in normalize_text(movie["director"]):
            reasons.append("cùng đạo diễn")
            
        return reasons
