# ui.py
import random
import customtkinter as ctk
from supabase import create_client
from models import VocabSet
from storage import save_local, load_local
from supabase_sync import upload_to_supabase, download_from_supabase


class VocabApp(ctk.CTk):
    def __init__(self, supabase_url, supabase_key):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.title("Vocab")
        self.geometry("1200x800")

        # Supabase connection
        self.supabase = create_client(supabase_url, supabase_key)

        # Load local data
        self.sets = load_local()
        self.current = None
        self.feedback_text = ctk.StringVar(value="")

        # Build UI
        self.build_topbar()
        self.show_main_menu()

    # ---------- Layout ----------
    def build_topbar(self):
        top = ctk.CTkFrame(self, height=60, fg_color="#f0f4f7")
        top.pack(fill="x", side="top")

        ctk.CTkLabel(
            top,
            text="Vocab",
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color="#003366"
        ).pack(side="left", padx=20)

        ctk.CTkButton(
            top,
            text="✖ Quit",
            width=100,
            height=36,
            fg_color="#e63946",
            hover_color="#c9184a",
            command=self.destroy
        ).pack(side="right", padx=20, pady=10)

        self.topbar = top

    def clear_screen(self):
        for w in self.winfo_children():
            if w != self.topbar:
                w.destroy()

    # ---------- Feedback Helper ----------
    def show_feedback(self, message):
        self.feedback_text.set(message)
        self.after(1500, lambda: self.feedback_text.set(""))

    # ---------- Main Menu ----------
    def show_main_menu(self):
        self.clear_screen()
        frame = ctk.CTkFrame(self, fg_color="white")
        frame.pack(expand=True, fill="both", padx=100, pady=60)

        ctk.CTkLabel(
            frame,
            text="Welcome!",
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color="#003366"
        ).pack(pady=(60, 30))

        buttons = [
            ("🧠 Learn", self.show_learn_screen),
            ("➕ Create New", self.create_new),
            ("✏️ Edit", self.edit_menu),
            ("⬆ Upload", lambda: upload_to_supabase(self.supabase, self.sets, save_local, self.show_feedback)),
            ("⬇ Download", self.download_sets),
        ]
        for t, cmd in buttons:
            ctk.CTkButton(
                frame,
                text=t,
                width=340,
                height=60,
                font=("Arial", 20),
                fg_color="#0077b6",
                hover_color="#0096c7",
                command=cmd
            ).pack(pady=12)

        ctk.CTkLabel(
            frame,
            textvariable=self.feedback_text,
            text_color="gray20",
            font=ctk.CTkFont(size=16)
        ).pack(pady=40)

    # ---------- Supabase ----------
    def download_sets(self):
        new_sets = download_from_supabase(
            self.supabase,
            VocabSet,
            save_local,
            self.show_feedback
        )
        if new_sets:
            self.sets = new_sets
            self.show_main_menu()

    # ---------- Learn/Test ----------
    def show_learn_screen(self):
        self.clear_screen()
        frame = ctk.CTkFrame(self, fg_color="white")
        frame.pack(expand=True, fill="both", padx=150, pady=80)

        ctk.CTkLabel(
            frame,
            text="Select a set to learn",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#003366"
        ).pack(pady=30)

        if not self.sets:
            ctk.CTkLabel(frame, text="No sets available.", font=ctk.CTkFont(size=18)).pack(pady=20)
        else:
            for s in self.sets:
                ctk.CTkButton(
                    frame,
                    text=s.title or "(Untitled)",
                    width=400,
                    height=50,
                    fg_color="#00b4d8",
                    hover_color="#0096c7",
                    command=lambda set=s: self.start_test(set)
                ).pack(pady=10)

        ctk.CTkButton(
            frame,
            text="← Back",
            width=150,
            fg_color="#adb5bd",
            hover_color="#6c757d",
            command=self.show_main_menu
        ).pack(pady=40)

    def start_test(self, vocab_set):
        self.clear_screen()
        self.current_test = vocab_set
        self.pairs = list(zip(vocab_set.words, vocab_set.translations))
        random.shuffle(self.pairs)

        self.index = 0
        self.correct = 0

        frame = ctk.CTkFrame(self, fg_color="white")
        frame.pack(expand=True, fill="both", padx=150, pady=80)

        self.input = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=26, weight="bold"))
        self.input.pack(pady=30)

        self.answer = ctk.StringVar()
        entry = ctk.CTkEntry(
            frame,
            textvariable=self.answer,
            height=42,
            placeholder_text="Type the original word here..."
        )
        entry.pack(fill="x", padx=200, pady=10)
        entry.bind("<Return>", lambda ev: self.check_answer())

        self.feedback = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=20))
        self.feedback.pack(pady=10)

        ctk.CTkButton(frame, text="Submit", width=180, fg_color="#0077b6",
                      hover_color="#0096c7", command=self.check_answer).pack(pady=15)
        ctk.CTkButton(frame, text="← Back", width=180, fg_color="#adb5bd",
                      hover_color="#6c757d", command=self.show_learn_screen).pack(pady=20)
        self.show_card()

    def show_card(self):
        if self.index >= len(self.pairs):
            self.show_feedback(f"✅ Finished! Score: {self.correct}/{len(self.pairs)}")
            self.show_learn_screen()
            return

        _, translation = self.pairs[self.index]
        self.input.configure(text=f"Translate: {translation}")
        self.answer.set("")
        self.feedback.configure(text="")

    def check_answer(self):
        word, _ = self.pairs[self.index]
        if self.answer.get().strip() == word:
            self.correct += 1
            self.feedback.configure(text="✅ Correct", text_color="green")
        else:
            self.feedback.configure(text=f"❌ Correct answer: {word}", text_color="red")
        self.index += 1
        self.after(1500, self.show_card)

    # ---------- Edit/Create ----------
    def create_new(self):
        self.current = None
        self.edit_screen(is_new=True)

    def edit_menu(self):
        self.clear_screen()
        frame = ctk.CTkFrame(self, fg_color="white")
        frame.pack(expand=True, fill="both", padx=150, pady=80)

        ctk.CTkLabel(frame, text="Select a set to edit",
                     font=ctk.CTkFont(size=28, weight="bold")).pack(pady=30)
        for s in self.sets:
            ctk.CTkButton(frame, text=s.title or "(Untitled)", width=400, height=50,
                          fg_color="#0077b6", hover_color="#0096c7",
                          command=lambda set=s: self.open_edit(set)).pack(pady=10)
        ctk.CTkButton(frame, text="← Back", width=180, fg_color="#adb5bd",
                      hover_color="#6c757d", command=self.show_main_menu).pack(pady=40)

    def open_edit(self, s):
        self.current = s
        self.edit_screen(is_new=False)

    def edit_screen(self, is_new=False):
        self.clear_screen()
        s = self.current if self.current else VocabSet(title="Title", words=[], translations=[])

        card = ctk.CTkFrame(self, fg_color="white", corner_radius=15)
        card.pack(expand=True, pady=40)

        btn_row = ctk.CTkFrame(card, fg_color="white")
        btn_row.pack(pady=10)

        ctk.CTkButton(btn_row, text="← Back", width=160, fg_color="#adb5bd",
                      hover_color="#6c757d", command=self.show_main_menu).pack(side="left", padx=10)
        if not is_new:
            ctk.CTkButton(btn_row, text="🗑 Delete", width=160, fg_color="#e63946",
                          hover_color="#c9184a", command=self.delete_current_set).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text="💾 Save", width=160, fg_color="#00b4d8",
                      hover_color="#0096c7",
                      command=lambda: self._save_current_set(title_var, entry_rows, is_new)).pack(side="left", padx=10)

        title_var = ctk.StringVar(value=s.title)
        ctk.CTkEntry(card, textvariable=title_var, placeholder_text="Title",
                     height=40, width=510).pack(pady=(10, 15))

        # --- Column headers above the input rows ---
        header = ctk.CTkFrame(card, fg_color="white")
        header.pack(pady=(5, 0))
        ctk.CTkLabel(header, text="Original", font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="#003366", width=250, anchor="center").pack(side="left", padx=(0, 5))
        ctk.CTkLabel(header, text="Translation", font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="#003366", width=250, anchor="center").pack(side="left", padx=(5, 0))

        # --- Word/Translation rows ---
        self.rows_frame = ctk.CTkFrame(card, fg_color="white")
        self.rows_frame.pack(pady=10)
        entry_rows = []
        if s.words and s.translations:
            for w, t in zip(s.words, s.translations):
                self.add_row(entry_rows, w, t)
        else:
            self.add_row(entry_rows, "", "")

        ctk.CTkButton(card, text="＋ Add Row", width=510, fg_color="#0077b6",
                      hover_color="#0096c7",
                      command=lambda: self.add_row(entry_rows)).pack(pady=(15, 10))

        ctk.CTkLabel(card, textvariable=self.feedback_text,
                     text_color="gray20", font=ctk.CTkFont(size=16)).pack(pady=5)
        self._edit_refs = (title_var, entry_rows)

    def add_row(self, entry_rows, w="", t=""):
        row = ctk.CTkFrame(self.rows_frame, fg_color="#ffffff")
        row.pack(fill="x", pady=6)
        wv, tv = ctk.StringVar(value=w), ctk.StringVar(value=t)
        ctk.CTkEntry(row, textvariable=wv, placeholder_text="Word",
                     width=250, height=38).pack(side="left", padx=(0, 5))
        ctk.CTkEntry(row, textvariable=tv, placeholder_text="Translation",
                     width=250, height=38).pack(side="left", padx=(5, 0))
        entry_rows.append((wv, tv))

    def _save_current_set(self, title_var, entry_rows, is_new):
        if is_new:
            s = VocabSet(title=title_var.get().strip() or "Untitled", words=[], translations=[])
            self.sets.append(s)
            self.current = s
        else:
            s = self.current
        s.title = title_var.get().strip() or "Untitled"
        s.words, s.translations = [], []
        for wv, tv in entry_rows:
            w, t = wv.get().strip(), tv.get().strip()
            if w or t:
                s.words.append(w)
                s.translations.append(t)
        save_local(self.sets)
        self.show_feedback("✅ Saved locally.")

    def delete_current_set(self):
        if self.current in self.sets:
            self.sets.remove(self.current)
            save_local(self.sets)
            self.show_feedback("🗑 Deleted set.")
            self.show_main_menu()