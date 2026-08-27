# Modern Quiz App

A feature-rich, clean, and extensible Python Quiz Application built with `tkinter` and modular Python architecture.

## Features
- 🎯 **Category Selection**: Choose from multiple topics or take an all-round quiz.
- ⏱️ **Timed Questions**: Challenge yourself with dynamic countdown timers.
- 🔥 **Streak & Score System**: Earn bonus points for consecutive correct answers.
- 📊 **Detailed Summary**: Review your correct/incorrect answers and explanations.
- 🏆 **Leaderboard / History**: Persistent JSON score tracking.
- 🧪 **Unit Tested**: Core logic covered by automated tests.

## Project Structure
```text
. 
├── data/
│   └── quiz_data.json      # Question dataset
├── src/
│   ├── __init__.py
│   ├── models.py           # Domain models (Question, QuizSession, ScoreRecord)
│   ├── storage.py          # Persistence & file operations
│   └── gui.py              # Modern Tkinter user interface
├── tests/
│   └── test_main.py        # Pytest unit tests
├── main.py                 # Application entry point
├── requirements.txt
└── README.md
```

## Requirements
- Python 3.8+
- `tkinter` (usually bundled with Python)

## Installation & Running
1. Install dependencies (optional for testing):
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python main.py
   ```

3. Run tests:
   ```bash
   pytest
   ```
