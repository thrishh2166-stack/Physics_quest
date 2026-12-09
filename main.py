
import os
import sqlite3
from datetime import datetime

from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

Window.clearcolor = (0.06, 0.09, 0.15, 1)

CHAPTERS = [
    "Physical World",
    "Units and Measurements",
    "Motion in a Straight Line",
    "Motion in a Plane",
    "Laws of Motion",
    "Work, Energy and Power",
    "Rotational Motion",
    "Gravitation",
    "Mechanical Properties of Solids",
    "Mechanical Properties of Fluids",
    "Thermal Properties of Matter",
    "Thermodynamics",
    "Kinetic Theory",
    "Oscillations"
]

QUESTIONS = [
    ("Which is a scalar quantity?",
     ["Velocity", "Speed", "Displacement", "Acceleration"],
     1, "Speed has magnitude only."),

    ("The slope of a position-time graph gives:",
     ["Distance", "Acceleration", "Velocity", "Force"],
     2, "The slope represents velocity."),

    ("What is the SI unit of acceleration?",
     ["m/s", "m/s²", "km/h", "m²/s"],
     1, "Acceleration is measured in m/s²."),

    ("Constant velocity means:",
     ["Zero acceleration", "Increasing acceleration",
      "Changing velocity", "Changing direction"],
     0, "Constant velocity means zero acceleration."),

    ("A student travels 100 m in 20 seconds. Find speed.",
     ["2 m/s", "4 m/s", "5 m/s", "10 m/s"],
     2, "Speed = 100/20 = 5 m/s."),

    ("An object starts from rest. Acceleration is 3 m/s². Find velocity after 4 s.",
     ["7 m/s", "12 m/s", "15 m/s", "3 m/s"],
     1, "v = u + at = 0 + 3 × 4 = 12 m/s."),

    ("Velocity changes from 10 to 20 m/s in 5 s. Find acceleration.",
     ["1 m/s²", "2 m/s²", "5 m/s²", "10 m/s²"],
     1, "a = (20 - 10)/5 = 2 m/s²."),

    ("An object starts from rest with acceleration 2 m/s². Find displacement in 5 s.",
     ["10 m", "20 m", "25 m", "50 m"],
     2, "s = ½at² = ½ × 2 × 25 = 25 m."),

    ("Constant velocity in a straight line is:",
     ["Uniform motion", "Random motion",
      "Circular motion", "Rest"],
     0, "This is uniform motion."),

    ("At the highest point of a vertically thrown ball, its velocity is:",
     ["Maximum", "Zero", "Infinite", "Unchanged"],
     1, "Its instantaneous vertical velocity is zero.")
]


class PhysicsQuest(App):

    def build(self):
        self.title = "Physics Quest"
        self.username = ""
        self.score = 0
        self.q_index = 0
        self.selected = None
        self.answered = False
        self.option_buttons = []

        db_path = os.path.join(self.user_data_dir, "physics_quest.db")
        self.db = sqlite3.connect(db_path)
        self.cur = self.db.cursor()

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS students(
                name TEXT PRIMARY KEY,
                xp INTEGER DEFAULT 0
            )
        """)

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS quiz_results(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT,
                score INTEGER,
                total INTEGER,
                date TEXT
            )
        """)

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS completed_chapters(
                student_name TEXT,
                chapter TEXT,
                PRIMARY KEY(student_name, chapter)
            )
        """)

        self.db.commit()

        self.manager = ScreenManager()
        self.manager.add_widget(Screen(name="login"))
        self.manager.add_widget(Screen(name="dashboard"))
        self.manager.add_widget(Screen(name="chapters"))
        self.manager.add_widget(Screen(name="quiz"))
        self.manager.add_widget(Screen(name="result"))
        self.manager.add_widget(Screen(name="history"))
        self.manager.add_widget(Screen(name="leaderboard"))

        self.login_screen()
        return self.manager

    def new_layout(self, screen_name):
        screen = self.manager.get_screen(screen_name)
        screen.clear_widgets()

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )
        screen.add_widget(layout)
        return layout

    def label(self, layout, text, size=18, height=dp(55)):
        item = Label(
            text=text,
            font_size=sp(size),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=height,
            halign="center",
            valign="middle"
        )
        item.bind(size=lambda obj, val: setattr(
            obj, "text_size", val
        ))
        layout.add_widget(item)
        return item

    def button(self, layout, text, action, color=(0.12, 0.38, 0.75, 1)):
        btn = Button(
            text=text,
            font_size=sp(16),
            size_hint_y=None,
            height=dp(54),
            background_normal="",
            background_color=color,
            color=(1, 1, 1, 1)
        )
        btn.bind(on_release=lambda instance: action())
        layout.add_widget(btn)
        return btn

    def login_screen(self):
        layout = self.new_layout("login")

        self.label(layout, "⚡ PHYSICS QUEST ⚡", 28, dp(90))
        self.label(layout, "Learn Physics. Practise. Earn XP.", 16)

        self.name_input = TextInput(
            hint_text="Enter your student name",
            multiline=False,
            size_hint_y=None,
            height=dp(55),
            font_size=sp(17)
        )
        layout.add_widget(self.name_input)

        self.button(
            layout, "START LEARNING",
            self.login,
            (0.08, 0.60, 0.30, 1)
        )

    def login(self):
        name = self.name_input.text.strip()

        if not name:
            self.label(
                self.new_layout("login"),
                "Please enter your name."
            )
            return

        self.username = name

        self.cur.execute(
            "INSERT OR IGNORE INTO students(name, xp) VALUES(?, 0)",
            (name,)
        )
        self.db.commit()

        self.dashboard()

    def get_xp(self):
        self.cur.execute(
            "SELECT xp FROM students WHERE name=?",
            (self.username,)
        )
        row = self.cur.fetchone()
        return row[0] if row else 0

    def get_badge(self, xp):
        if xp >= 250:
            return "Physics Master"
        if xp >= 100:
            return "Physics Explorer"
        if xp >= 50:
            return "Beginner"
        return "New Learner"

    def dashboard(self):
        layout = self.new_layout("dashboard")

        xp = self.get_xp()

        self.cur.execute(
            "SELECT COUNT(*) FROM quiz_results WHERE student_name=?",
            (self.username,)
        )
        attempts = self.cur.fetchone()[0]

        self.cur.execute(
            "SELECT COUNT(*) FROM completed_chapters WHERE student_name=?",
            (self.username,)
        )
        completed = self.cur.fetchone()[0]

        self.label(layout, "STUDENT DASHBOARD", 25, dp(65))
        self.label(layout, "Welcome, " + self.username, 19)
        self.label(layout, "⭐ Total XP: " + str(xp), 20)
        self.label(layout, "🏆 " + self.get_badge(xp), 18)
        self.label(layout, "Quiz attempts: " + str(attempts))
        self.label(
            layout,
            "Completed chapters: " + str(completed) + "/14"
        )

        self.button(layout, "Explore Chapters", self.chapter_screen)
        self.button(layout, "Quiz History", self.history_screen)
        self.button(layout, "Leaderboard", self.leaderboard_screen)
        self.button(
            layout, "Logout", self.login_screen,
            (0.45, 0.20, 0.20, 1)
        )

    def chapter_screen(self):
        layout = self.new_layout("chapters")
        self.label(layout, "CLASS 11 PHYSICS", 24)

        scroll = ScrollView()
        chapter_list = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            size_hint_y=None
        )
        chapter_list.bind(
            minimum_height=chapter_list.setter("height")
        )

        for chapter in CHAPTERS:
            if chapter == "Motion in a Straight Line":
                action = self.start_quiz
                color = (0.08, 0.60, 0.30, 1)
                title = chapter + " - Start Quiz"
            else:
                action = lambda c=chapter: self.coming_soon(c)
                color = (0.20, 0.28, 0.40, 1)
                title = chapter + " - Coming Soon"

            btn = Button(
                text=title,
                size_hint_y=None,
                height=dp(55),
                font_size=sp(14),
                background_normal="",
                background_color=color
            )
            btn.bind(on_release=lambda instance, a=action: a())
            chapter_list.add_widget(btn)

        scroll.add_widget(chapter_list)
        layout.add_widget(scroll)

        self.button(layout, "Back to Dashboard", self.dashboard)

    def coming_soon(self, chapter):
        from kivy.uix.popup import Popup

        box = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(10)
        )
        box.add_widget(Label(
            text=chapter + "\nComing soon!",
            font_size=sp(18)
        ))

        popup = Popup(
            title="Physics Quest",
            content=box,
            size_hint=(0.85, 0.35)
        )
        self.button(box, "OK", popup.dismiss)
        popup.open()

    def start_quiz(self):
        self.score = 0
        self.q_index = 0
        self.show_question()

    def show_question(self):
        layout = self.new_layout("quiz")
        self.selected = None
        self.answered = False
        self.option_buttons = []

        question, options, correct, explanation = QUESTIONS[self.q_index]

        self.label(layout, "MOTION IN A STRAIGHT LINE", 20)
        self.label(
            layout,
            "Question " + str(self.q_index + 1) + "/10",
            16
        )
        self.label(layout, question, 17, dp(110))

        for i, option in enumerate(options):
            btn = Button(
                text=option,
                size_hint_y=None,
                height=dp(50),
                font_size=sp(15),
                background_normal="",
                background_color=(0.18, 0.25, 0.38, 1)
            )
            btn.bind(
                on_release=lambda instance, n=i: self.select_option(n)
            )
            layout.add_widget(btn)
            self.option_buttons.append(btn)

        self.feedback = Label(
            text="",
            font_size=sp(14),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=dp(85)
        )
        layout.add_widget(self.feedback)

        self.check_button = self.button(
            layout, "CHECK ANSWER", self.check_answer,
            (0.12, 0.38, 0.75, 1)
        )

        self.next_button = self.button(
            layout, "NEXT QUESTION", self.next_question,
            (0.08, 0.60, 0.30, 1)
        )
        self.next_button.disabled = True

    def select_option(self, number):
        if self.answered:
            return

        self.selected = number

        for i, btn in enumerate(self.option_buttons):
            if i == number:
                btn.background_color = (0.08, 0.48, 0.75, 1)
            else:
                btn.background_color = (0.18, 0.25, 0.38, 1)

    def check_answer(self):
        if self.answered:
            return

        if self.selected is None:
            self.feedback.text = "Please select an answer."
            return

        self.answered = True

        question, options, correct, explanation = QUESTIONS[self.q_index]

        if self.selected == correct:
            self.score += 1
            self.feedback.text = "Correct! " + explanation
            self.feedback.color = (0.3, 1, 0.5, 1)
        else:
            self.feedback.text = (
                "Incorrect. Correct answer: "
                + options[correct] + "\n" + explanation
            )
            self.feedback.color = (1, 0.5, 0.5, 1)

        self.check_button.disabled = True
        self.next_button.disabled = False

    def next_question(self):
        self.q_index += 1

        if self.q_index < len(QUESTIONS):
            self.show_question()
        else:
            self.finish_quiz()

    def finish_quiz(self):
        earned_xp = self.score * 10

        self.cur.execute(
            "UPDATE students SET xp=xp+? WHERE name=?",
            (earned_xp, self.username)
        )

        self.cur.execute("""
            INSERT INTO quiz_results
            (student_name, score, total, date)
            VALUES (?, ?, ?, ?)
        """, (
            self.username,
            self.score,
            len(QUESTIONS),
            datetime.now().strftime("%d-%m-%Y %H:%M")
        ))

        self.cur.execute("""
            INSERT OR IGNORE INTO completed_chapters
            (student_name, chapter)
            VALUES (?, ?)
        """, (
            self.username,
            "Motion in a Straight Line"
        ))

        self.db.commit()

        layout = self.new_layout("result")
        self.label(layout, "QUIZ COMPLETED!", 26, dp(80))
        self.label(
            layout,
            "Your score: " + str(self.score) + "/10",
            22
        )
        self.label(
            layout,
            "🎉 You earned " + str(earned_xp) + " XP!",
            21
        )
        self.label(
            layout,
            "Every practice deserves a reward!",
            16
        )

        self.button(layout, "TRY AGAIN", self.start_quiz,
                    (0.08, 0.60, 0.30, 1))
        self.button(layout, "DASHBOARD", self.dashboard)

        self.manager.current = "result"

    def history_screen(self):
        layout = self.new_layout("history")
        self.label(layout, "QUIZ HISTORY", 24)

        scroll = ScrollView()
        items = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(8)
        )
        items.bind(minimum_height=items.setter("height"))

        self.cur.execute("""
            SELECT score, total, date
            FROM quiz_results
            WHERE student_name=?
            ORDER BY id DESC LIMIT 30
        """, (self.username,))

        records = self.cur.fetchall()

        if not records:
            items.add_widget(Label(
                text="No quiz attempts yet.",
                size_hint_y=None,
                height=dp(50)
            ))
        else:
            for score, total, date in records:
                items.add_widget(Label(
                    text=f"{date}   Score: {score}/{total}",
                    size_hint_y=None,
                    height=dp(45),
                    font_size=sp(14)
                ))

        scroll.add_widget(items)
        layout.add_widget(scroll)
        self.button(layout, "Back", self.dashboard)

    def leaderboard_screen(self):
        layout = self.new_layout("leaderboard")
        self.label(layout, "🏆 LEADERBOARD", 24)

        scroll = ScrollView()
        items = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(8)
        )
        items.bind(minimum_height=items.setter("height"))

        self.cur.execute(
            "SELECT name, xp FROM students ORDER BY xp DESC LIMIT 20"
        )

        for rank, (name, xp) in enumerate(self.cur.fetchall(), 1):
            items.add_widget(Label(
                text=f"{rank}. {name} - {xp} XP",
                size_hint_y=None,
                height=dp(45),
                font_size=sp(15)
            ))

        scroll.add_widget(items)
        layout.add_widget(scroll)
        self.button(layout, "Back", self.dashboard)

    def on_stop(self):
        self.db.close()


if __name__ == "__main__":
    PhysicsQuest().run()
