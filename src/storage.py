import json
import os
from typing import List
from src.models import Question, ScoreRecord

class QuizStorage:
    def __init__(self, data_path: str = "data/quiz_data.json", history_path: str = "data/history.json"):
        self.data_path = data_path
        self.history_path = history_path
        self._ensure_files()

    def _ensure_files(self):
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        os.makedirs(os.path.dirname(self.history_path), exist_ok=True)
        if not os.path.exists(self.history_path):
            with open(self.history_path, "w", encoding="utf-8") as f:
                json.dump([], f)

    def load_questions(self, category: str = "All") -> List[Question]:
        if not os.path.exists(self.data_path):
            return []
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            questions = [Question(**item) for item in raw]
            if category != "All":
                questions = [q for q in questions if q.category == category]
            return questions
        except Exception:
            return []

    def get_categories(self) -> List[str]:
        questions = self.load_questions("All")
        categories = sorted(list({q.category for q in questions}))
        return ["All"] + categories if categories else ["All"]

    def save_score(self, record: ScoreRecord):
        history = self.load_scores()
        history.append(record)
        try:
            with open(self.history_path, "w", encoding="utf-8") as f:
                json.dump([vars(r) for r in history], f, indent=2)
        except Exception as e:
            print(f"Failed to save history: {e}")

    def load_scores(self) -> List[ScoreRecord]:
        if not os.path.exists(self.history_path):
            return []
        try:
            with open(self.history_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            return [ScoreRecord(**item) for item in raw]
        except Exception:
            return []
