
import tkinter as tk
from tkinter import messagebox
import sqlite3

# DATABASE
db = sqlite3.connect("physics_quest.db")
cur = db.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    xp INTEGER DEFAULT 0
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS quiz_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    chapter TEXT,
    score INTEGER,
    total_questions INTEGER
)
""")
db.commit()

student = ""
current_chapter = ""
question_index = 0
score = 0

# STARTER CHAPTER LIST
chapters = [
    "Units and Measurements",
    "Motion in a Straight Line",
    "Motion in a Plane",
    "Laws of Motion",
    "Work, Energy and Power",
    "System of Particles and Rotational Motion",
    "Gravitation",
    "Mechanical Properties of Solids",
    "Mechanical Properties of Fluids",
    "Thermal Properties of Matter",
    "Thermodynamics",
    "Kinetic Theory",
    "Oscillations",
    "Waves"
]

# STARTER LESSONS
lessons = {
    "Motion in a Straight Line": {
        "formula": "v = u + at",
        "meaning": "v = Final velocity\nu = Initial velocity\na = Acceleration\nt = Time",
        "explanation": (
            "This equation gives the final velocity "
            "of an object moving with constant acceleration."
        ),
        "example": (
            "Given:\nu = 5 m/s\na = 2 m/s²\nt = 3 s\n\n"
            "v = u + at\nv = 5 + (2 × 3)\n"
            "Answer = 11 m/s"
        ),
        "practice": "An object starts at 0 m/s and accelerates at 3 m/s² for 4 seconds. Find final velocity.",
        "practice_answer": "12 m/s"
    },
    "Work, Energy and Power": {
        "formula": "W = F × s",
        "meaning": "W = Work\nF = Force\ns = Displacement",
        "explanation": (
            "Work is done when a force produces "
            "displacement in its direction."
        ),
        "example": (
            "Force = 10 N\nDisplacement = 5 m\n\n"
            "W = F × s\nW = 10 × 5\nAnswer = 50 J"
        ),
        "practice": "A force of 8 N moves an object 4 m in its direction. Find work.",
        "practice_answer": "32 J"
    },
    "Laws of Motion": {
        "formula": "F = ma",
        "meaning": "F = Force\nm = Mass\na = Acceleration",
        "explanation": (
            "Newton's second law connects force, "
            "mass and acceleration."
        ),
        "example": (
            "Mass = 4 kg\nAcceleration = 3 m/s²\n\n"
            "F = ma\nF = 4 × 3\nAnswer = 12 N"
        ),
        "practice": "Find force when mass is 5 kg and acceleration is 2 m/s².",
        "practice_answer": "10 N"
    },
    "Gravitation": {
        "formula": "F = Gm₁m₂/r²",
        "meaning": "F = Gravitational force\nG = Universal gravitational constant\nm₁, m₂ = Masses\nr = Distance between centres",
        "explanation": (
            "Every two masses attract each other "
            "through gravitational force."
        ),
        "example": (
            "If the distance between two objects doubles, "
            "gravitational force becomes one-fourth."
        ),
        "practice": "If distance doubles, what happens to gravitational force?",
        "practice_answer": "It becomes one-fourth."
    }
}

# STARTER QUIZZES
quiz_bank = {
    "Motion in a Straight Line": [
        ("What is the SI unit of velocity?",
         ["m/s", "m/s²", "kg"], 0,
         "Velocity is displacement per unit time."),

        ("Slope of a position-time graph gives?",
         ["Acceleration", "Velocity", "Force"], 1,
         "The slope represents change in position per unit time."),

        ("A body travels 100 m in 20 s. Find speed.",
         ["2 m/s", "5 m/s", "10 m/s"], 1,
         "Speed = Distance / Time = 100 / 20 = 5 m/s."),

        ("What is acceleration when velocity is constant?",
         ["Zero", "One", "Infinite"], 0,
         "Constant velocity means no change in velocity.")
    ],
    "Laws of Motion": [
        ("Newton's second law is?",
         ["F = ma", "V = IR", "W = Fs"], 0,
         "Force equals mass multiplied by acceleration."),

        ("SI unit of force?",
         ["Joule", "Newton", "Watt"], 1,
         "The SI unit of force is Newton."),

        ("Action and reaction are explained by?",
         ["First law", "Second law", "Third law"], 2,
         "Newton's third law describes action and reaction.")
    ],
    "Work, Energy and Power": [
        ("SI unit of work?",
         ["Joule", "Newton", "Watt"], 0,
         "Work is measured in Joules."),

        ("Kinetic energy formula?",
         ["mgh", "1/2 mv²", "ma"], 1,
         "Kinetic energy is half mass times velocity squared."),

        ("SI unit of power?",
         ["Watt", "Joule", "Newton"], 0,
         "Power is measured in Watts.")
    ]
}


def clear():
    for widget in root.winfo_children():
        widget.destroy()


def heading(text):
    tk.Label(
        root, text=text,
        font=("Arial", 20, "bold"),
        wraplength=350
    ).pack(pady=18)


def button(text, command):
    tk.Button(
        root, text=text,
        font=("Arial", 12),
        width=27, command=command
    ).pack(pady=6)


def login():
    global student
    student = name_entry.get().strip()

    if not student:
        messagebox.showwarning("Missing name", "Enter your name.")
        return

    cur.execute(
        "INSERT OR IGNORE INTO students(name) VALUES(?)",
        (student,)
    )
    db.commit()
    home()


def home():
    clear()

    cur.execute(
        "SELECT xp FROM students WHERE name=?",
        (student,)
    )
    xp = cur.fetchone()[0]

    heading("⚡ PHYSICS QUEST")

    tk.Label(
        root, text=f"Welcome, {student}\n⭐ XP: {xp}",
        font=("Arial", 15)
    ).pack(pady=10)

    button("START LEARNING", class_screen)
    button("QUIZ HISTORY", history)
    button("🏆 LEADERBOARD", leaderboard)


def class_screen():
    clear()
    heading("SELECT YOUR CLASS")

    button("CLASS 11 - PHYSICS", chapter_screen)
    button("BACK", home)


def chapter_screen():
    clear()
    heading("CLASS 11 CHAPTERS")

    canvas = tk.Canvas(root, height=440)
    scrollbar = tk.Scrollbar(
        root, orient="vertical", command=canvas.yview
    )
    frame = tk.Frame(canvas)

    frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window((0, 0), window=frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    for chapter in chapters:
        tk.Button(
            frame, text=chapter,
            width=34, font=("Arial", 11),
            command=lambda c=chapter: open_chapter(c)
        ).pack(pady=5)

    button("HOME", home)


def open_chapter(chapter):
    global current_chapter
    current_chapter = chapter
    clear()

    heading(chapter)

    if chapter in lessons:
        button("📖 LEARN LESSON", lesson_screen)
    else:
        tk.Label(
            root,
            text="Lesson content is being prepared for this chapter.",
            wraplength=320, font=("Arial", 12)
        ).pack(pady=15)

    button("START QUIZ", start_quiz)
    button("BACK TO CHAPTERS", chapter_screen)


def lesson_screen():
    clear()
    heading(current_chapter)

    if current_chapter not in lessons:
        tk.Label(
            root,
            text="Lesson coming soon!",
            font=("Arial", 14)
        ).pack(pady=20)
        button("BACK", lambda: open_chapter(current_chapter))
        return

    data = lessons[current_chapter]

    content = (
        "FORMULA\n" + data["formula"] +
        "\n\nSYMBOL MEANINGS\n" + data["meaning"] +
        "\n\nSIMPLE EXPLANATION\n" + data["explanation"] +
        "\n\nSOLVED EXAMPLE\n" + data["example"] +
        "\n\nPRACTICE QUESTION\n" + data["practice"]
    )

    canvas = tk.Canvas(root)
    scrollbar = tk.Scrollbar(
        root, orient="vertical", command=canvas.yview
    )
    frame = tk.Frame(canvas)

    frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window((0, 0), window=frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    tk.Label(
        frame, text=content,
        font=("Arial", 12),
        justify="left", wraplength=340
    ).pack(padx=12, pady=15)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    button("TRY PRACTICE QUESTION", practice)
    button("BACK", lambda: open_chapter(current_chapter))


def practice():
    data = lessons[current_chapter]

    clear()
    heading("PRACTICE TIME")

    tk.Label(
        root, text=data["practice"],
        font=("Arial", 14), wraplength=340
    ).pack(pady=20)

    answer = tk.Entry(root, font=("Arial", 14))
    answer.pack(pady=12)

    def check():
        user_answer = answer.get().strip().lower()
        correct = data["practice_answer"].lower()

        if user_answer == correct:
            messagebox.showinfo("Correct", "Excellent! You solved it.")
            add_xp(5)
        else:
            messagebox.showinfo(
                "Answer",
                "Correct answer: " + data["practice_answer"]
            )

        open_chapter(current_chapter)

    button("CHECK ANSWER", check)
    button("BACK", lesson_screen)


def add_xp(points):
    cur.execute(
        "UPDATE students SET xp=xp+? WHERE name=?",
        (points, student)
    )
    db.commit()


def start_quiz():
    global question_index, score

    if current_chapter not in quiz_bank:
        messagebox.showinfo(
            "Coming soon",
            "Quiz questions for this chapter are being prepared."
        )
        return

    question_index = 0
    score = 0
    show_question()


def show_question():
    clear()

    questions = quiz_bank[current_chapter]

    if question_index >= len(questions):
        finish_quiz()
        return

    question, options, answer, explanation = questions[question_index]

    heading(f"QUESTION {question_index+1}/{len(questions)}")

    tk.Label(
        root, text=question,
        font=("Arial", 14), wraplength=340
    ).pack(pady=20)

    for i, option in enumerate(options):
        button(
            option,
            lambda choice=i: check_answer(choice)
        )


def check_answer(choice):
    global score, question_index

    question, options, answer, explanation = (
        quiz_bank[current_chapter][question_index]
    )

    if choice == answer:
        score += 1
        result = "Correct! +10 XP"
    else:
        result = "Incorrect. Correct answer: " + options[answer]

    clear()
    heading(result)

    tk.Label(
        root, text=explanation,
        font=("Arial", 13), wraplength=340
    ).pack(pady=20)

    question_index += 1
    button("NEXT", show_question)


def finish_quiz():
    questions = quiz_bank[current_chapter]
    earned = score * 10

    add_xp(earned)

    cur.execute("""
        INSERT INTO quiz_results
        (student_name, chapter, score, total_questions)
        VALUES (?, ?, ?, ?)
    """, (student, current_chapter, score, len(questions)))

    db.commit()

    clear()
    heading("🎉 QUIZ COMPLETED!")

    tk.Label(
        root,
        text=f"Score: {score}/{len(questions)}\nXP earned: {earned}",
        font=("Arial", 17)
    ).pack(pady=25)

    button("HOME", home)
    button("RETRY", start_quiz)


def history():
    clear()
    heading("QUIZ HISTORY")

    cur.execute("""
        SELECT chapter, score, total_questions
        FROM quiz_results
        WHERE student_name=?
        ORDER BY id DESC LIMIT 15
    """, (student,))

    results = cur.fetchall()

    if not results:
        tk.Label(root, text="No quizzes completed yet").pack()
    else:
        for chapter, marks, total in results:
            tk.Label(
                root,
                text=f"{chapter}: {marks}/{total}",
                font=("Arial", 11),
                wraplength=340
            ).pack(pady=5)

    button("HOME", home)


def leaderboard():
    clear()
    heading("🏆 LEADERBOARD")

    cur.execute("""
        SELECT name, xp FROM students
        ORDER BY xp DESC LIMIT 10
    """)

    for rank, (name, xp) in enumerate(cur.fetchall(), 1):
        tk.Label(
            root, text=f"{rank}. {name} - {xp} XP",
            font=("Arial", 13)
        ).pack(pady=6)

    button("HOME", home)


def close_app():
    db.close()
    root.destroy()


# MAIN WINDOW
root = tk.Tk()
root.title("Physics Quest")
root.geometry("400x650")
root.protocol("WM_DELETE_WINDOW", close_app)

heading("⚡ PHYSICS QUEST")

tk.Label(
    root, text="Learn Physics. Play. Earn XP!",
    font=("Arial", 12)
).pack(pady=10)

tk.Label(
    root, text="Student Name",
    font=("Arial", 13)
).pack(pady=10)

name_entry = tk.Entry(root, font=("Arial", 16))
name_entry.pack(pady=10)

button("REGISTER / LOGIN", login)

root.mainloop()
