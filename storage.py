#Сохранение и загрузка рекорда очков.
import json
from config import HIGHSCORE_PATH


def load_high_score() -> int:
    if not HIGHSCORE_PATH.is_file():
        return 0
    try:
        data = json.loads(HIGHSCORE_PATH.read_text(encoding="utf-8"))
        return max(0, int(data.get("high_score", 0)))
    except Exception:
        return 0


def save_high_score(value: int) -> None:
    try:
        HIGHSCORE_PATH.write_text(
            json.dumps({"high_score": int(value)}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass
