import pytest
import os
from src.models import Question, QuizSession, ScoreRecord
from src.storage import QuizStorage

@pytest.fixture
def sample_questions():
    return [
        Question(
            question="What is 2 + 2?",
            options=["3", "4", "5", "6"],
            correct_idx=1,
            category="Math",
            difficulty="Easy",
            explanation="2 + 2 equals 4."
        ),
        Question(
            question="What is the capital of France?",
            options=["Berlin", "Madrid", "Paris", "Rome"],
            correct_idx=2,
            category="General",
            difficulty="Easy",
            explanation="Paris is the capital of France."
        )
    ]

def test_question_correctness(sample_questions):
    q = sample_questions[0]
    assert q.is_correct(1) is True
    assert q.is_correct(0) is False

def test_quiz_session_flow(sample_questions):
    session = QuizSession(questions=sample_questions, player_name="Alice")
    assert not session.is_finished
    assert session.current_index == 0
    
    # Correct answer
    is_correct = session.submit_answer(1)
    assert is_correct is True
    assert session.score == 10
    assert session.streak == 1
    
    # Incorrect answer
    is_correct = session.submit_answer(0)
    assert is_correct is False
    assert session.streak == 0
    assert session.is_finished is True
    
    assert session.get_correct_count() == 1
    assert session.get_percentage() == 50.0

def test_storage_save_load(tmp_path):
    data_file = tmp_path / "quiz_data.json"
    history_file = tmp_path / "history.json"
    
    # Initialize storage with temp paths
    storage = QuizStorage(data_path=str(data_file), history_path=str(history_file))
    
    record = ScoreRecord(player_name="Bob", category="Math", score=20, total_questions=2, percentage=100.0)
    storage.save_score(record)
    
    loaded_scores = storage.load_scores()
    assert len(loaded_scores) == 1
    assert loaded_scores[0].player_name == "Bob"
    assert loaded_scores[0].score == 20
