import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "movies.db"


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFD", value.lower())
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def split_values(value: str) -> List[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


GENRE_ALIASES: Dict[str, List[str]] = {
    "anime": ["anime", "nhat ban"],
    "hoạt hình": ["hoat hinh", "animation", "cartoon"],
    "gia đình": ["gia dinh", "family"],
    "phiêu lưu": ["phieu luu", "adventure"],
    "kỳ ảo": ["ky ao", "fantasy", "phep thuat", "phép thuật"],
    "lãng mạn": ["lang man", "romance", "tinh cam", "tình cảm"],
    "viễn tưởng": ["vien tuong", "sci fi", "khoa hoc", "khoa học"],
    "tâm lý": ["tam ly", "drama", "doi thuong", "đời thường"],
    "đời thường": ["doi thuong", "đời thường", "slice of life"],
    "hài": ["hai", "comedy", "vui"],
    "hành động": ["hanh dong", "action"],
    "kinh dị": ["kinh di", "horror", "ma"],
    "trinh thám": ["trinh tham", "detective", "dieu tra", "điều tra"],
    "tội phạm": ["toi pham", "crime", "mafia", "sat nhan", "sát nhân"],
    "giật gân": ["giat gan", "thriller", "hoi hop", "hồi hộp"],
}

MOOD_ALIASES: Dict[str, List[str]] = {
    "nhẹ nhàng": ["nhe nhang", "chill", "thu gian", "de chiu", "êm dịu", "em diu"],
    "ấm áp": ["am ap", "de thuong", "gia dinh", "chua lanh", "chữa lành"],
    "vui vẻ": ["vui ve", "hai", "lac quan", "lạc quan"],
    "sâu lắng": ["sau lang", "tram", "suy ngam", "buon", "buồn"],
    "căng thẳng": ["cang thang", "hack nao", "hoi hop", "nghet tho", "nghẹt thở"],
    "lãng mạn": ["lang man", "tinh cam", "tình cảm"],
    "u ám": ["u am", "đen tối", "den toi", "dark", "ảm đạm", "am dam", "nặng đô", "nang do"],
    "rùng rợn": ["rung ron", "kinh di", "ghê", "ám ảnh", "am anh"],
}

OPPOSITE_MOODS = {
    "u ám": {"nhẹ nhàng", "ấm áp", "vui vẻ"},
    "rùng rợn": {"nhẹ nhàng", "ấm áp", "vui vẻ"},
    "căng thẳng": {"nhẹ nhàng", "chữa lành", "vui vẻ"},
    "nhẹ nhàng": {"u ám", "rùng rợn", "căng thẳng"},
    "ấm áp": {"u ám", "rùng rợn"},
}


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


class ContentBasedRecommender:
    def __init__(self, movies: List[Dict]):
        self.movies = movies

    def recommend_by_profile(self, profile: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        scored = []
        for movie in self.movies:
            score, reasons = self._score_movie(movie, profile)
            if score > 0:
                scored.append((movie, score, reasons))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]

    def recommend_similar(self, source_movie: Dict, limit: int = 4) -> List[Tuple[Dict, float, List[str]]]:
        source_profile = {
            "genres": split_values(source_movie["genres"]),
            "moods": split_values(source_movie["moods"]),
            "tags": split_values(source_movie["tags"]),
            "director": source_movie["director"],
            "keywords": normalize_text(source_movie["description"]).split(),
        }
        scored = []
        for movie in self.movies:
            if movie["id"] == source_movie["id"]:
                continue
            score, reasons = self._score_movie(movie, source_profile)
            if score > 0:
                scored.append((movie, score, reasons))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]

    def _score_movie(self, movie: Dict, profile: Dict) -> Tuple[float, List[str]]:
        score = 0.0
        reasons: List[str] = []
        movie_genres = set(split_values(movie["genres"]))
        movie_moods = set(split_values(movie["moods"]))
        movie_tags = set(split_values(movie["tags"]))
        profile_genres = set(profile.get("genres", []))
        profile_moods = set(profile.get("moods", []))
        profile_tags = set(profile.get("tags", []))

        genre_overlap = movie_genres.intersection(profile_genres)
        if genre_overlap:
            score += 3.0 * len(genre_overlap)
            reasons.append("đúng thể loại " + ", ".join(sorted(genre_overlap)))

        mood_overlap = movie_moods.intersection(profile_moods)
        if mood_overlap:
            score += 4.0 * len(mood_overlap)
            reasons.append("đúng không khí " + ", ".join(sorted(mood_overlap)))

        tag_overlap = movie_tags.intersection(profile_tags)
        if tag_overlap:
            score += 1.4 * len(tag_overlap)
            reasons.append("trùng tag " + ", ".join(sorted(tag_overlap)[:4]))

        director = profile.get("director")
        if director and normalize_text(director) in normalize_text(movie["director"]):
            score += 3.0
            reasons.append("cùng đạo diễn")

        # Nếu người dùng nói rõ mood, trừ điểm các phim có mood ngược lại.
        for requested_mood in profile_moods:
            opposite = OPPOSITE_MOODS.get(requested_mood, set())
            conflict = movie_moods.intersection(opposite)
            if conflict and not mood_overlap:
                score -= 6.0
                reasons = [reason for reason in reasons if not reason.startswith("trùng tag")]

        keywords = set(profile.get("keywords", []))
        text_tokens = set(normalize_text(movie["description"] + " " + movie["tags"]).split())
        keyword_overlap = keywords.intersection(text_tokens)
        if keyword_overlap:
            score += min(len(keyword_overlap) * 0.25, 1.5)

        return score, reasons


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
        recommender = ContentBasedRecommender(movies)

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
