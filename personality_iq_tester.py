import time
import tkinter as tk
from tkinter import messagebox, ttk

BG, CARD, INK, BRAND, SOFT = "#eef2f7", "#ffffff", "#1f2a44", "#3d5a98", "#dbe4f3"
IQ_SECONDS = 300

PERSONALITY = [
    ("I feel energised after meeting many people.", "E", "I"),
    ("I usually start conversations with strangers.", "E", "I"),
    ("I prefer a quiet evening to a party.", "I", "E"),
    ("I trust facts more than hunches.", "S", "N"),
    ("I often imagine future possibilities.", "N", "S"),
    ("I like step-by-step instructions.", "S", "N"),
    ("I decide with logic more than feelings.", "T", "F"),
    ("Keeping harmony matters more to me than winning.", "F", "T"),
    ("I give direct criticism when it is needed.", "T", "F"),
    ("I plan my day before it starts.", "J", "P"),
    ("I like to keep my options open.", "P", "J"),
    ("I finish work well before the deadline.", "J", "P"),
]
TRAITS = {"E": "Extraverted", "I": "Introverted", "S": "Sensing", "N": "Intuitive",
          "T": "Thinking", "F": "Feeling", "J": "Judging", "P": "Perceiving"}

IQ = [
    ("What comes next: 2, 4, 8, 16, ?", ["18", "24", "32", "30"], 2),
    ("Book is to reading as fork is to:", ["Eating", "Cooking", "Kitchen", "Spoon"], 0),
    ("Which one is different?", ["Apple", "Mango", "Carrot", "Banana"], 2),
    ("What comes next: 1, 1, 2, 3, 5, ?", ["6", "7", "8", "9"], 2),
    ("5 machines make 5 parts in 5 minutes. 100 machines make 100 parts in:",
     ["100 min", "5 min", "20 min", "1 min"], 1),
    ("What comes next: A, C, F, J, ?", ["M", "N", "O", "P"], 2),
    ("All roses are flowers. Some flowers fade fast. So:",
     ["All roses fade fast", "No roses fade fast",
      "It is not certain any rose fades fast", "Some roses must fade fast"], 2),
    ("A bat and ball cost 110. The bat costs 100 more than the ball. Ball = ?",
     ["10", "5", "15", "1"], 1),
    ("What comes next: 81, 27, 9, 3, ?", ["0", "1", "2", "6"], 1),
    ("If CAT = 24, then DOG = ?", ["26", "25", "27", "22"], 0),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Personality Identifier and IQ Tester")
        self.geometry("720x540")
        self.minsize(640, 500)
        self.configure(bg=BG)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 11), padding=8)
        style.configure("TRadiobutton", background=CARD, font=("Segoe UI", 12), padding=5)
        style.configure("Horizontal.TProgressbar", background=BRAND, troughcolor=SOFT)

        self.name_var, self.age_var = tk.StringVar(), tk.StringVar()
        self.choice = tk.IntVar(value=-1)
        self.results = {}
        self.timer_id = None

        self.header = tk.Label(self, bg=BRAND, fg="white", pady=14,
                               font=("Segoe UI", 17, "bold"))
        self.header.pack(fill="x")
        self.body = tk.Frame(self, bg=CARD, padx=30, pady=20)
        self.body.pack(fill="both", expand=True, padx=20, pady=20)
        self.show_welcome()

    def clear(self, title):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None
        for widget in self.body.winfo_children():
            widget.destroy()
        self.header.config(text=title)

    def label(self, text, size=12, bold=False, parent=None, **pack):
        lbl = tk.Label(parent or self.body, text=text, bg=CARD, fg=INK, wraplength=580,
                       justify="center", font=("Segoe UI", size, "bold" if bold else "normal"))
        lbl.pack(**({"pady": 5} | pack))
        return lbl

    def button(self, text, command, parent=None, **pack):
        btn = ttk.Button(parent or self.body, text=text, command=command)
        btn.pack(**({"pady": 6} | pack))
        return btn

    def show_welcome(self):
        self.clear("Welcome")
        self.label("Discover your personality type and test your reasoning.", 13, pady=15)
        form = tk.Frame(self.body, bg=CARD)
        form.pack(pady=15)
        entries = []
        for row, (text, var) in enumerate((("Name", self.name_var), ("Age", self.age_var))):
            tk.Label(form, text=text, bg=CARD, fg=INK, font=("Segoe UI", 12)).grid(
                row=row, column=0, sticky="w", padx=10, pady=8)
            entry = ttk.Entry(form, textvariable=var, width=28, font=("Segoe UI", 12))
            entry.grid(row=row, column=1)
            entry.bind("<Return>", lambda e: self.login())
            entries.append(entry)
        entries[0].focus()
        self.button("Start", self.login, pady=15)

    def login(self):
        name, age = self.name_var.get().strip(), self.age_var.get().strip()
        if not name:
            messagebox.showwarning("Missing name", "Please enter your name.")
        elif not (age.isdecimal() and 10 <= int(age) <= 100):
            messagebox.showwarning("Invalid age", "Enter an age from 10 to 100.")
        else:
            self.show_menu()

    def show_menu(self):
        self.clear("Main menu")
        self.label(f"Hello, {self.name_var.get().strip()}! Choose an option.", 14, pady=20)
        for text, command in (("Personality test", self.start_personality),
                              ("IQ test (5 minutes)", self.start_iq),
                              ("My report", self.show_report),
                              ("Change user", self.change_user),
                              ("Exit", self.destroy)):
            self.button(text, command, ipadx=60)

    def change_user(self):
        self.results.clear()
        self.name_var.set("")
        self.age_var.set("")
        self.show_welcome()

    def start_personality(self):
        self.mode, self.index = "personality", 0
        self.answers = [-1] * len(PERSONALITY)
        self.show_question()

    def start_iq(self):
        self.mode, self.index = "iq", 0
        self.answers = [-1] * len(IQ)
        self.deadline = time.monotonic() + IQ_SECONDS
        self.show_question()

    def show_question(self):
        iq = self.mode == "iq"
        bank = IQ if iq else PERSONALITY
        self.clear("IQ test" if iq else "Personality test")
        self.label(f"Question {self.index + 1} of {len(bank)}")
        ttk.Progressbar(self.body, maximum=len(bank), value=self.index + 1,
                        length=450).pack(pady=5)
        if iq:
            self.timer_label = self.label("", 11, True)
        self.label(bank[self.index][0], 14, True, pady=15)
        options = bank[self.index][1] if iq else ["Agree", "Disagree"]
        self.choice.set(self.answers[self.index])
        box = tk.Frame(self.body, bg=CARD)
        box.pack()
        for value, text in enumerate(options):
            ttk.Radiobutton(box, text=text, value=value,
                            variable=self.choice).pack(anchor="w")
        nav = tk.Frame(self.body, bg=CARD)
        nav.pack(side="bottom", fill="x")
        back = self.button("Back", self.go_back, nav, side="left")
        if self.index == 0:
            back.state(["disabled"])
        last = self.index == len(bank) - 1
        self.button("Finish" if last else "Next", self.go_next, nav, side="right")
        self.button("Quit test", self.show_menu, nav)
        if iq:
            self.tick()

    def tick(self):
        left = max(0, int(self.deadline - time.monotonic()))
        self.timer_label.config(text=f"Time left: {left // 60:02d}:{left % 60:02d}")
        if left == 0:
            self.answers[self.index] = self.choice.get()
            messagebox.showinfo("Time is up", "Your answers will now be scored.")
            self.finish_iq()
        else:
            self.timer_id = self.after(500, self.tick)

    def go_back(self):
        self.answers[self.index] = self.choice.get()
        self.index -= 1
        self.show_question()

    def go_next(self):
        if self.choice.get() == -1:
            messagebox.showwarning("No answer", "Please select an option.")
            return
        self.answers[self.index] = self.choice.get()
        if self.index < len(self.answers) - 1:
            self.index += 1
            self.show_question()
        elif self.mode == "iq":
            self.finish_iq()
        else:
            self.finish_personality()

    def finish_personality(self):
        score = dict.fromkeys(TRAITS, 0)
        for (_, agree, disagree), answer in zip(PERSONALITY, self.answers):
            score[agree if answer == 0 else disagree] += 1
        pairs = ("EI", "SN", "TF", "JP")
        code = "".join(max(p, key=score.get) for p in pairs)
        self.results["Personality"] = f"{code}: " + ", ".join(TRAITS[c] for c in code)

        self.clear("Your personality")
        self.label(code, 36, True)
        for a, b in pairs:
            win = a if score[a] > score[b] else b
            self.label(f"{TRAITS[win]}  ({score[win]} of 3)", 12)
            ttk.Progressbar(self.body, maximum=3, value=score[win], length=350).pack()
        self.label("A simple classroom quiz, not a psychological assessment.", 9, pady=10)
        self.button("Back to menu", self.show_menu)

    def finish_iq(self):
        correct = sum(a == q[2] for a, q in zip(self.answers, IQ))
        estimate = 70 + correct * 6
        band = ("Keep practising" if correct <= 3 else
                "Average" if correct <= 6 else
                "Above average" if correct <= 8 else "Excellent")
        self.results["IQ"] = f"{estimate} ({correct}/{len(IQ)}, {band})"

        self.clear("Your IQ result")
        self.label(str(estimate), 42, True, pady=15)
        self.label(band, 16, True)
        self.label(f"Correct answers: {correct} of {len(IQ)}")
        self.label("Illustrative score only, not a standardised IQ measurement.", 9, pady=15)
        self.button("Back to menu", self.show_menu)

    def show_report(self):
        self.clear("My report")
        self.label(f"Name: {self.name_var.get().strip()}    Age: {self.age_var.get().strip()}",
                   13, True, pady=20)
        table = ttk.Treeview(self.body, columns=("test", "result"), show="headings", height=2)
        table.heading("test", text="Test")
        table.heading("result", text="Result")
        table.column("test", width=130)
        table.column("result", width=430)
        for test in ("Personality", "IQ"):
            table.insert("", "end", values=(test, self.results.get(test, "Not taken yet")))
        table.pack(pady=10)
        self.button("Back to menu", self.show_menu, pady=20)


if __name__ == "__main__":
    App().mainloop()
