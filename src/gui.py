import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
import random

from src.models import QuizSession, ScoreRecord
from src.storage import QuizStorage

# Modern Color Palette
BG_DARK = "#1E1E2E"
CARD_BG = "#252637"
TEXT_COLOR = "#CDD6F4"
TEXT_MUTED = "#A6ADC8"
ACCENT_BLUE = "#89B4FA"
ACCENT_GREEN = "#A6E3A1"
ACCENT_RED = "#F38BA8"
BUTTON_BG = "#313244"
BUTTON_HOVER = "#45475A"

class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python Quiz Application")
        self.geometry("720x560")
        self.configure(bg=BG_DARK)
        self.resizable(False, False)

        self.storage = QuizStorage()
        self.session: Optional[QuizSession] = None
        self.timer_id = None
        self.time_remaining = 0

        self.container = tk.Frame(self, bg=BG_DARK)
        self.container.pack(fill="both", expand=True, padx=20, pady=20)

        self.show_welcome_screen()

    def clear_container(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None
        for widget in self.container.winfo_children():
            widget.destroy()

    # --- WELCOME SCREEN ---
    def show_welcome_screen(self):
        self.clear_container()

        card = tk.Frame(self.container, bg=CARD_BG, padx=30, pady=30)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="✨ Modern Quiz App", font=("Helvetica", 22, "bold"), bg=CARD_BG, fg=ACCENT_BLUE).pack(pady=(0, 15))
        tk.Label(card, text="Test your knowledge and build streaks!", font=("Helvetica", 12), bg=CARD_BG, fg=TEXT_MUTED).pack(pady=(0, 20))

        # Form Fields
        form_frame = tk.Frame(card, bg=CARD_BG)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Player Name:", font=("Helvetica", 11), bg=CARD_BG, fg=TEXT_COLOR).grid(row=0, column=0, sticky="w", pady=5)
        name_entry = tk.Entry(form_frame, font=("Helvetica", 11), bg=BUTTON_BG, fg=TEXT_COLOR, insertbackground=TEXT_COLOR, borderwidth=0, relief="flat")
        name_entry.insert(0, "Player 1")
        name_entry.grid(row=0, column=1, padx=10, pady=5, ipady=4)

        tk.Label(form_frame, text="Category:", font=("Helvetica", 11), bg=CARD_BG, fg=TEXT_COLOR).grid(row=1, column=0, sticky="w", pady=5)
        categories = self.storage.get_categories()
        category_var = tk.StringVar(value=categories[0] if categories else "All")
        cat_dropdown = ttk.Combobox(form_frame, textvariable=category_var, values=categories, state="readonly", font=("Helvetica", 10))
        cat_dropdown.grid(row=1, column=1, padx=10, pady=5)

        btn_frame = tk.Frame(card, bg=CARD_BG)
        btn_frame.pack(pady=30)

        start_btn = tk.Button(
            btn_frame,
            text="Start Quiz 🚀",
            font=("Helvetica", 12, "bold"),
            bg=ACCENT_BLUE,
            fg=BG_DARK,
            activebackground="#B4BEFE",
            bd=0,
            padx=20,
            pady=8,
            cursor="hand2",
            command=lambda: self.start_quiz(name_entry.get().strip() or "Player", category_var.get())
        )
        start_btn.pack(side="left", padx=10)

        history_btn = tk.Button(
            btn_frame,
            text="Scores 🏆",
            font=("Helvetica", 12),
            bg=BUTTON_BG,
            fg=TEXT_COLOR,
            activebackground=BUTTON_HOVER,
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.show_leaderboard
        )
        history_btn.pack(side="left", padx=10)

    # --- START QUIZ ---
    def start_quiz(self, name: str, category: str):
        questions = self.storage.load_questions(category)
        if not questions:
            messagebox.showerror("Error", f"No questions found for category '{category}'!")
            return
        
        random.shuffle(questions)
        self.session = QuizSession(questions=questions, player_name=name)
        self.show_question_screen()

    # --- QUESTION SCREEN ---
    def show_question_screen(self):
        self.clear_container()
        q = self.session.current_question
        if not q or self.session.is_finished:
            self.finish_quiz()
            return

        # Header Frame (Progress & Score)
        header = tk.Frame(self.container, bg=BG_DARK)
        header.pack(fill="x", pady=(0, 10))

        progress_str = f"Question {self.session.current_index + 1} of {len(self.session.questions)}"
        tk.Label(header, text=progress_str, font=("Helvetica", 11, "bold"), bg=BG_DARK, fg=TEXT_MUTED).pack(side="left")
        
        self.timer_label = tk.Label(header, text="⏱️ 15s", font=("Helvetica", 11, "bold"), bg=BG_DARK, fg=ACCENT_RED)
        self.timer_label.pack(side="right")

        score_str = f"Score: {self.session.score}  | 🔥 Streak: {self.session.streak}"
        tk.Label(header, text=score_str, font=("Helvetica", 11, "bold"), bg=BG_DARK, fg=ACCENT_GREEN).pack(side="right", padx=20)

        # Question Card
        card = tk.Frame(self.container, bg=CARD_BG, padx=20, pady=20)
        card.pack(fill="both", expand=True)

        tk.Label(card, text=f"[{q.category} - {q.difficulty}]", font=("Helvetica", 9, "italic"), bg=CARD_BG, fg=ACCENT_BLUE).pack(anchor="w")
        tk.Label(card, text=q.question, font=("Helvetica", 14, "bold"), bg=CARD_BG, fg=TEXT_COLOR, wraplength=640, justify="left").pack(anchor="w", pady=(10, 20))

        # Options Buttons
        self.option_buttons = []
        for i, option_text in enumerate(q.options):
            btn = tk.Button(
                card,
                text=f"{chr(65+i)}. {option_text}",
                font=("Helvetica", 11),
                bg=BUTTON_BG,
                fg=TEXT_COLOR,
                activebackground=BUTTON_HOVER,
                activeforeground=TEXT_COLOR,
                anchor="w",
                bd=0,
                padx=15,
                pady=10,
                cursor="hand2",
                command=lambda idx=i: self.handle_answer(idx)
            )
            btn.pack(fill="x", pady=5)
            self.option_buttons.append(btn)

        self.time_remaining = self.session.time_per_question
        self.update_timer()

    def update_timer(self):
        if self.time_remaining <= 0:
            self.handle_answer(None)
            return
        self.timer_label.config(text=f"⏱️ {self.time_remaining}s")
        self.time_remaining -= 1
        self.timer_id = self.after(1000, self.update_timer)

    def handle_answer(self, selected_idx: Optional[int]):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None

        q = self.session.current_question
        correct = self.session.submit_answer(selected_idx)

        # Highlight answers
        for i, btn in enumerate(self.option_buttons):
            btn.config(state="disabled")
            if i == q.correct_idx:
                btn.config(bg=ACCENT_GREEN, fg=BG_DARK)
            elif i == selected_idx and not correct:
                btn.config(bg=ACCENT_RED, fg=BG_DARK)

        # Feedback popup area
        feedback_msg = f"✓ Correct! ({q.explanation})" if correct else (
            f"❌ Time's Up! Correct was: {q.options[q.correct_idx]}" if selected_idx is None
            else f"❌ Incorrect. {q.explanation}"
        )
        feedback_fg = ACCENT_GREEN if correct else ACCENT_RED

        feedback_lbl = tk.Label(self.container, text=feedback_msg, font=("Helvetica", 10), bg=BG_DARK, fg=feedback_fg, wraplength=640)
        feedback_lbl.pack(pady=5)

        self.after(1800, self.show_question_screen)

    # --- FINISH QUIZ ---
    def finish_quiz(self):
        self.clear_container()
        perc = self.session.get_percentage()
        record = ScoreRecord(
            player_name=self.session.player_name,
            category="Mixed" if len({q.category for q in self.session.questions}) > 1 else self.session.questions[0].category,
            score=self.session.score,
            total_questions=len(self.session.questions),
            percentage=perc
        )
        self.storage.save_score(record)

        card = tk.Frame(self.container, bg=CARD_BG, padx=30, pady=30)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="🎉 Quiz Completed!", font=("Helvetica", 22, "bold"), bg=CARD_BG, fg=ACCENT_GREEN).pack(pady=(0, 10))
        tk.Label(card, text=f"Great effort, {self.session.player_name}!", font=("Helvetica", 13), bg=CARD_BG, fg=TEXT_COLOR).pack(pady=(0, 20))

        stats_frame = tk.Frame(card, bg=BUTTON_BG, padx=20, pady=15)
        stats_frame.pack(fill="x", pady=10)

        tk.Label(stats_frame, text=f"Final Score: {self.session.score}", font=("Helvetica", 12, "bold"), bg=BUTTON_BG, fg=ACCENT_BLUE).pack(anchor="w")
        tk.Label(stats_frame, text=f"Accuracy: {perc}% ({self.session.get_correct_count()}/{len(self.session.questions)} Correct)", font=("Helvetica", 11), bg=BUTTON_BG, fg=TEXT_COLOR).pack(anchor="w", pady=2)
        tk.Label(stats_frame, text=f"Max Streak: {self.session.max_streak} 🔥", font=("Helvetica", 11), bg=BUTTON_BG, fg=TEXT_COLOR).pack(anchor="w")

        tk.Button(
            card,
            text="Back to Home",
            font=("Helvetica", 11, "bold"),
            bg=ACCENT_BLUE,
            fg=BG_DARK,
            bd=0,
            padx=20,
            pady=8,
            cursor="hand2",
            command=self.show_welcome_screen
        ).pack(pady=(25, 0))

    # --- LEADERBOARD DIALOG ---
    def show_leaderboard(self):
        scores = self.storage.load_scores()
        win = tk.Toplevel(self)
        win.title("Score History")
        win.geometry("480x360")
        win.configure(bg=BG_DARK)

        tk.Label(win, text="🏆 Past Results", font=("Helvetica", 16, "bold"), bg=BG_DARK, fg=ACCENT_BLUE).pack(pady=10)

        cols = ("Player", "Category", "Score", "%")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=10)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor="center")
        tree.pack(fill="both", expand=True, padx=15, pady=10)

        for s in reversed(scores[-15:]):  # show last 15 scores
            tree.insert("", "end", values=(s.player_name, s.category, s.score, f"{s.percentage}%"))
