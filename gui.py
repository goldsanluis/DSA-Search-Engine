"""gui.py - Member 3: Graphical interface (Tkinter).

Search bar with live autocomplete, a "Did you mean?" prompt,
and a ranked results list. Click a result title to read the full document.
"""
import re
import tkinter as tk
from tkinter import scrolledtext

from autocorrect import correct
from index import tokenize

# ---- colors and fonts -------------------------------------------------------
BG = "#f4f6fb"
CARD = "#ffffff"
ACCENT = "#2f5fd0"
TEXT = "#1f2430"
MUTED = "#6b7280"
HIGHLIGHT = "#fff3a3"
FONT = ("Segoe UI", 11)
FONT_BOLD = ("Segoe UI", 11, "bold")
FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_SMALL = ("Segoe UI", 9)

MAX_SUGGESTIONS = 5


def pretty_name(filename):
    """'doc08_binary_search_algorithm.txt' -> 'Binary Search Algorithm'."""
    name = re.sub(r"^doc\d+_", "", filename).replace(".txt", "")
    return name.replace("_", " ").title()


class SearchApp(tk.Tk):
    def __init__(self, index, trie):
        super().__init__()
        self.index = index
        self.trie = trie
        self.title("DSA Search Engine")
        self.geometry("820x640")
        self.minsize(600, 480)
        self.configure(bg=BG)
        self.suggestions = []
        self.build_widgets()
        self.show_message("Type a word to search the 30 documents.")
        self.entry.focus_set()

    # ---- building the window ------------------------------------------------
    def build_widgets(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(18, 6))
        tk.Label(header, text="DSA Search Engine", font=FONT_TITLE,
                 bg=BG, fg=ACCENT).pack(anchor="w")
        tk.Label(header, text="Inverted index  |  Trie autocomplete  |  Edit-distance autocorrect",
                 font=FONT_SMALL, bg=BG, fg=MUTED).pack(anchor="w")

        # search bar
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=24, pady=(10, 0))
        self.query_var = tk.StringVar()
        self.entry = tk.Entry(bar, textvariable=self.query_var, font=("Segoe UI", 13),
                              relief="flat", bg=CARD, fg=TEXT, insertbackground=TEXT,
                              highlightthickness=2, highlightbackground="#d5dbe8",
                              highlightcolor=ACCENT)
        self.entry.pack(side="left", fill="x", expand=True, ipady=8)
        tk.Button(bar, text="Search", font=FONT_BOLD, bg=ACCENT, fg="white",
                  activebackground="#244aa5", activeforeground="white",
                  relief="flat", padx=20, cursor="hand2",
                  command=self.do_search).pack(side="left", padx=(10, 0), ipady=6)

        # suggestion dropdown (hidden until there are suggestions)
        self.suggest_box = tk.Listbox(self, font=FONT, height=1, bg=CARD, fg=TEXT,
                                      selectbackground=ACCENT, selectforeground="white",
                                      relief="flat", highlightthickness=1,
                                      highlightbackground="#d5dbe8", activestyle="none",
                                      exportselection=False)
        self.suggest_box.bind("<ButtonRelease-1>", self.on_suggestion_click)
        self.suggest_box.bind("<Return>", self.on_suggestion_click)
        self.suggest_box.bind("<Escape>", lambda e: self.hide_suggestions())

        # "Did you mean?" prompt
        self.did_you_mean = tk.Label(self, text="", font=FONT, bg=BG, fg=MUTED,
                                     anchor="w", cursor="hand2")

        # status line
        self.status = tk.Label(self, text="", font=FONT_SMALL, bg=BG, fg=MUTED, anchor="w")

        # results area
        self.results_frame = tk.Frame(self, bg=CARD, highlightthickness=1,
                                      highlightbackground="#d5dbe8")
        self.results = tk.Text(self.results_frame, font=FONT, bg=CARD, fg=TEXT,
                               relief="flat", wrap="word", padx=16, pady=12,
                               state="disabled", cursor="arrow", spacing3=2)
        scroll = tk.Scrollbar(self.results_frame, command=self.results.yview)
        self.results.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.results.pack(side="left", fill="both", expand=True)
        self.results.tag_configure("rank", font=FONT_BOLD, foreground=MUTED)
        self.results.tag_configure("score", font=FONT_SMALL, foreground=MUTED)
        self.results.tag_configure("snippet", foreground=TEXT, lmargin1=24, lmargin2=24)
        self.results.tag_configure("hit", background=HIGHLIGHT)
        self.results.tag_configure("message", font=FONT, foreground=MUTED)

        self.pack_results_area()

        # events
        self.entry.bind("<KeyRelease>", self.on_key_release)
        self.entry.bind("<Return>", lambda e: self.do_search())
        self.entry.bind("<Down>", self.focus_suggestions)
        self.entry.bind("<Escape>", lambda e: self.hide_suggestions())
        self.did_you_mean.bind("<Button-1>", self.accept_correction)
        self.corrected_query = ""

    def pack_results_area(self):
        """Pack the lower widgets in order (called again after the dropdown hides)."""
        for w in (self.did_you_mean, self.status, self.results_frame):
            w.pack_forget()
        self.did_you_mean.pack(fill="x", padx=24, pady=(8, 0))
        self.status.pack(fill="x", padx=24)
        self.results_frame.pack(fill="both", expand=True, padx=24, pady=(4, 18))

    # ---- autocomplete -------------------------------------------------------
    def on_key_release(self, event):
        if event.keysym in ("Return", "Escape", "Down", "Up", "Tab"):
            return
        text = self.query_var.get()
        # only suggest for the word being typed (last word, no trailing space)
        if not text or text.endswith(" "):
            self.hide_suggestions()
            return
        prefix = text.split()[-1].lower()
        self.suggestions = self.trie.suggest(prefix, MAX_SUGGESTIONS)
        # nothing to suggest if the only match is the word itself
        self.suggestions = [s for s in self.suggestions if s != prefix]
        if not self.suggestions:
            self.hide_suggestions()
            return
        self.suggest_box.delete(0, "end")
        for word in self.suggestions:
            self.suggest_box.insert("end", word)
        self.suggest_box.configure(height=len(self.suggestions))
        self.suggest_box.pack(fill="x", padx=24, before=self.did_you_mean)

    def hide_suggestions(self):
        self.suggest_box.pack_forget()

    def focus_suggestions(self, event):
        if self.suggest_box.winfo_ismapped():
            self.suggest_box.focus_set()
            self.suggest_box.selection_clear(0, "end")
            self.suggest_box.selection_set(0)
            self.suggest_box.activate(0)
        return "break"

    def on_suggestion_click(self, event):
        if event.type == tk.EventType.ButtonRelease:
            choice = self.suggest_box.nearest(event.y)
        else:
            sel = self.suggest_box.curselection()
            choice = sel[0] if sel else 0
        if not 0 <= choice < len(self.suggestions):
            return
        words = self.query_var.get().split()
        words[-1:] = [self.suggestions[choice]]
        self.query_var.set(" ".join(words) + " ")
        self.hide_suggestions()
        self.entry.focus_set()
        self.entry.icursor("end")

    # ---- searching ----------------------------------------------------------
    def do_search(self):
        self.hide_suggestions()
        query = self.query_var.get().strip()
        self.did_you_mean.configure(text="")
        if not query:
            self.status.configure(text="")
            self.show_message("Please type a word or phrase to search.")
            return
        terms = tokenize(query)
        if not terms:
            self.status.configure(text="")
            self.show_message("Please use letters or numbers in your search.")
            return

        corrected = self.check_spelling(terms)
        results = self.index.search(query)

        if corrected:
            self.corrected_query = corrected
            self.did_you_mean.configure(
                text=f'Did you mean:  {corrected}  ?  (click to search)',
                fg=ACCENT, font=("Segoe UI", 11, "underline"))
        if not results:
            self.status.configure(text="0 results")
            self.show_message(f'No documents match "{query}".'
                              + ("\nTry the suggestion above." if corrected else
                                 "\nTry a different word."))
            return
        self.status.configure(text=f"{len(results)} document(s) found, ranked by TF-IDF")
        self.show_results(results, terms)

    def check_spelling(self, terms):
        """Return a corrected query string if any word is misspelled, else ''."""
        fixed, changed = [], False
        for t in terms:
            match = correct(t, self.index.word_freq)
            if match:
                fixed.append(match[0])
                changed = True
            else:
                fixed.append(t)
        return " ".join(fixed) if changed else ""

    def accept_correction(self, event):
        if self.corrected_query:
            self.query_var.set(self.corrected_query)
            self.do_search()

    # ---- showing results ----------------------------------------------------
    def show_message(self, message):
        self.results.configure(state="normal")
        self.results.delete("1.0", "end")
        self.results.insert("end", message, "message")
        self.results.configure(state="disabled")

    def show_results(self, results, terms):
        self.results.configure(state="normal")
        self.results.delete("1.0", "end")
        for i, (filename, score, snippet) in enumerate(results, start=1):
            link = f"link{i}"
            self.results.insert("end", f"{i}.  ", "rank")
            self.results.insert("end", pretty_name(filename), (link,))
            self.results.tag_configure(link, font=("Segoe UI", 12, "bold"), foreground=ACCENT)
            self.results.tag_bind(link, "<Button-1>",
                                  lambda e, f=filename: self.open_document(f))
            self.results.tag_bind(link, "<Enter>",
                                  lambda e: self.results.configure(cursor="hand2"))
            self.results.tag_bind(link, "<Leave>",
                                  lambda e: self.results.configure(cursor="arrow"))
            self.results.insert("end", f"    score {score}   ({filename})\n", "score")
            self.insert_snippet(snippet, terms)
            self.results.insert("end", "\n")
        self.results.configure(state="disabled")
        self.results.yview_moveto(0)

    def insert_snippet(self, snippet, terms):
        """Insert the snippet and highlight the query words inside it."""
        start = self.results.index("end-1c")
        self.results.insert("end", snippet + "\n", "snippet")
        lower = snippet.lower()
        for t in set(terms):
            pos = 0
            while True:
                found = lower.find(t, pos)
                if found == -1:
                    break
                a = f"{start}+{found}c"
                b = f"{start}+{found + len(t)}c"
                self.results.tag_add("hit", a, b)
                pos = found + len(t)

    def open_document(self, filename):
        """Open the full text of a document in a new window."""
        win = tk.Toplevel(self)
        win.title(pretty_name(filename))
        win.geometry("640x460")
        box = scrolledtext.ScrolledText(win, font=FONT, wrap="word", padx=14, pady=12)
        box.insert("1.0", self.index.docs[filename].strip())
        box.configure(state="disabled")
        box.pack(fill="both", expand=True)
