import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from recommenders.hybrid import HybridRecommender
from actions.utils import BASE_DIR, DB_PATH, normalize_text, split_values, GENRE_ALIASES, MOOD_ALIASES


class MovieRepository:
    def __init__(self, db_path: Path):
        self.db_path = db_path

    def all_movies(self) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT id, title, original_title, director, year, genres, moods,
                       tags, description, poster
                FROM movies
                ORDER BY title
                """
            ).fetchall()
        return [dict(row) for row in rows if "anime" in split_values(dict(row)["genres"])]

    def find_by_director(self, query: str) -> List[Dict]:
        query_norm = normalize_text(query)
        return [
            movie
            for movie in self.all_movies()
            if query_norm in normalize_text(movie["director"])
            or normalize_text(movie["director"]) in query_norm
        ]

    def find_movie_in_text(self, text: str) -> Optional[Dict]:
        text_norm = normalize_text(text)
        best_match: Optional[Tuple[int, Dict]] = None
        for movie in self.all_movies():
            for name in [movie["title"], movie["original_title"]]:
                name_norm = normalize_text(name)
                if name_norm and name_norm in text_norm:
                    score = len(name_norm)
                    if best_match is None or score > best_match[0]:
                        best_match = (score, movie)
        return best_match[1] if best_match else None





class ActionGoiYPhim(Action):
    def name(self) -> str:
        return "action_goi_y_phim"

    async def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        if not DB_PATH.exists():
            dispatcher.utter_message(
                text="ForYou chưa tìm thấy movies.db. Bạn chạy scripts/create_movies_db.py để tạo cơ sở dữ liệu phim nhé."
            )
            return []

        text = tracker.latest_message.get("text", "")
        intent = tracker.latest_message.get("intent", {}).get("name", "")
        entities = tracker.latest_message.get("entities", [])
        repo = MovieRepository(DB_PATH)
        movies = repo.all_movies()
        recommender = HybridRecommender(movies)

        source = repo.find_movie_in_text(text) or self._entity_movie(repo, entities)
        if intent == "goi_y_phim_tuong_tu" or source:
            if not source:
                dispatcher.utter_message(text="Bạn cho mình biết tên phim bạn thích nhé, ví dụ: 'mình thích Ponyo'.")
                return []
            results = recommender.recommend_similar(source)
            dispatcher.utter_message(
                text=self._format_results(
                    results,
                    f"Nếu bạn thích {source['title']}, mình sẽ đi theo chất phim của nó để gợi ý:",
                    conversational=True,
                )
            )
            return []

        profile = self._build_profile(text, entities)
        director = self._entity_value(entities, "dao_dien") or self._detect_director(text, movies)
        if intent == "goi_y_phim_theo_dao_dien" and director:
            profile["director"] = director
            direct_matches = repo.find_by_director(director)
            if direct_matches:
                results = [(movie, 10.0, ["đúng đạo diễn bạn hỏi"]) for movie in direct_matches[:4]]
                dispatcher.utter_message(
                    text=self._format_results(results, f"Có. Với đạo diễn {director}, mình chọn vài phim đáng xem nhất:")
                )
                return []

        results = recommender.recommend_by_profile(profile)
        if not results:
            dispatcher.utter_message(
                text="Mình chưa bắt được gu phim trong câu này. Bạn thử nói rõ hơn như 'anime u ám', 'phim nhẹ nhàng chữa lành', hoặc 'phim giống Ponyo' nhé."
            )
            return []

        intro = self._intro_from_profile(profile)
        dispatcher.utter_message(text=self._format_results(results, intro, conversational=True))
        return []

    def _entity_value(self, entities: List[Dict], name: str) -> Optional[str]:
        for entity in entities:
            if entity.get("entity") == name:
                return entity.get("value")
        return None

    def _entity_movie(self, repo: MovieRepository, entities: List[Dict]) -> Optional[Dict]:
        value = self._entity_value(entities, "ten_phim")
        return repo.find_movie_in_text(value or "") if value else None

    def _detect_director(self, text: str, movies: List[Dict]) -> Optional[str]:
        text_norm = normalize_text(text)
        for movie in movies:
            director_norm = normalize_text(movie["director"])
            last_name = director_norm.split()[-1]
            if director_norm in text_norm or last_name in text_norm:
                return movie["director"]
        return None

    def _build_profile(self, text: str, entities: List[Dict]) -> Dict:
        text_norm = normalize_text(text)
        genres = self._extract_aliases(text_norm, GENRE_ALIASES)
        moods = self._extract_aliases(text_norm, MOOD_ALIASES)

        entity_genre = self._entity_value(entities, "the_loai")
        entity_mood = self._entity_value(entities, "tam_trang")
        if entity_genre:
            genres.extend(self._extract_aliases(normalize_text(entity_genre), GENRE_ALIASES) or [entity_genre])
        if entity_mood:
            moods.extend(self._extract_aliases(normalize_text(entity_mood), MOOD_ALIASES) or [entity_mood])

        keywords = text_norm.split()
        return {
            "genres": sorted(set(genres)),
            "moods": sorted(set(moods)),
            "tags": sorted(set(genres + moods + keywords)),
            "keywords": keywords,
        }

    def _extract_aliases(self, normalized_text: str, alias_map: Dict[str, List[str]]) -> List[str]:
        matches = []
        for canonical, aliases in alias_map.items():
            if any(normalize_text(alias) in normalized_text for alias in aliases):
                matches.append(canonical)
        return matches

    def _intro_from_profile(self, profile: Dict) -> str:
        moods = ", ".join(profile.get("moods", []))
        genres = ", ".join(profile.get("genres", []))
        if moods and genres:
            return f"Mình hiểu là bạn đang muốn {genres} có không khí {moods}. Mình nghiêng về các phim này:"
        if moods:
            return f"Mình bắt được mood {moods}. Đây là vài lựa chọn hợp hơn:"
        if genres:
            return f"Với thể loại {genres}, mình gợi ý:"
        return "Mình chọn vài phim có tín hiệu gần nhất với gu bạn vừa mô tả:"

    def _format_results(self, results: List[Tuple[Dict, float, List[str]]], intro: str, conversational: bool = False) -> str:
        lines = [intro]
        for index, (movie, score, reasons) in enumerate(results, start=1):
            reason_text = "; ".join(reasons) if reasons else "gần với tín hiệu sở thích trong câu hỏi"
            if conversational:
                lines.append(
                    f"{index}. {movie['title']} ({movie['year']}) của {movie['director']} - {movie['description']} "
                    f"Mình chọn vì {reason_text}."
                )
            else:
                lines.append(
                    f"{index}. {movie['title']} ({movie['year']}) - {movie['director']}. Lý do: {reason_text}. {movie['description']}"
                )
        return "\n".join(lines)
