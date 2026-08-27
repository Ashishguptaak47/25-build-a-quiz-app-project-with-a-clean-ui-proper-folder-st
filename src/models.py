from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime

@dataclass
class Question:
    question: str
    options: List[str]
    correct_idx: int
    category: str
    difficulty: str
    explanation: str = ""

    def is_correct(self, option_idx: int) -> bool:
        return option_idx == self.correct_idx

@dataclass
class ScoreRecord:
    player_name: str
    category: str
    score: int
    total_questions: int
    percentage: float
    date_str: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))

class QuizSession:
    def __init__(self, questions: List[Question], player_name: str = "Player", time_per_question: int = 15):
        self.questions = questions
        self.player_name = player_name
        self.time_per_question = time_per_question
        self.current_index = 0
        self.score = 0
        self.streak = 0
        self.max_streak = 0
        self.user_answers: List[Optional[int]] = []

    @property
    def current_question(self) -> Optional[Question]:
        if 0 <= self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None

    @property
    def is_finished(self) -> bool:
        return self.current_index >= len(self.questions)

    def submit_answer(self, option_idx: Optional[int]) -> bool:
        if self.is_finished:
            return False
        
        self.user_answers.append(option_idx)
        q = self.current_question
        correct = q.is_correct(option_idx) if (q and option_idx is not None) else False
        
        if correct:
            self.streak += 1
            if self.streak > self.max_streak:
                self.max_streak = self.streak
            # Base score + streak multiplier
            self.score += 10 + (self.streak - 1) * 2
        else:
            self.streak = 0
        
        self.current_index += 1
        return correct

    def get_correct_count(self) -> int:
        count = 0
        for idx, q in enumerate(self.questions):
            if idx < len(self.user_answers) and self.user_answers[idx] is not None:
                if q.is_correct(self.user_answers[idx]):
                    count += 1
        return count

    def get_percentage(self) -> float:
        if not self.questions:
            return 0.0
        return round((self.get_correct_count() / len(self.questions)) * 100, 1)
