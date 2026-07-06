import re
import unicodedata
from pathlib import Path
from typing import Dict, List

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
    "căng thẳng": {"nhẹ nhàng", "chill", "thu gian", "de chiu"},
    "nhẹ nhàng": {"căng thẳng", "u ám", "rùng rợn", "hack nao", "nghet tho"},
    "ấm áp": {"u ám", "rùng rợn", "căng thẳng"},
    "vui vẻ": {"u ám", "rùng rợn", "buồn", "sâu lắng"},
}
