"""gui.py - Member 3: Graphical interface (Tkinter).

Search bar with live autocomplete, a "Did you mean?" prompt,
and a ranked results list. Click a result title to read the full document.

The GUI contains no search or spelling logic of its own. It only calls:
  - Trie.suggest()      (trie.py)        for autocomplete
  - correct()           (autocorrect.py) for "Did you mean?"
  - SearchIndex.search() (index.py)      for ranked results
"""
import re
import tkinter as tk
from tkinter import scrolledtext

from autocorrect import correct
from index import tokenize

# ---- window settings --------------------------------------------------------
WINDOW_SIZE = "820x640"
MIN_WIDTH, MIN_HEIGHT = 600, 480
PAD_X = 24
MAX_SUGGESTIONS = 5

# ---- colors (PUP maroon and gold) -------------------------------------------
BG = "#fffaf0"           # warm cream background
CARD = "#ffffff"
BORDER = "#d4af37"       # gold
ACCENT = "#800000"       # maroon: title, button, links
ACCENT_DARK = "#5c0000"  # button when pressed
TEXT = "#2b1d1d"
MUTED = "#7a6a62"
HIGHLIGHT = "#ffe066"    # gold highlight for matched words

# ---- fonts ------------------------------------------------------------------
FONT = ("Segoe UI", 11)
FONT_BOLD = ("Segoe UI", 11, "bold")
FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_INPUT = ("Segoe UI", 13)
FONT_LINK = ("Segoe UI", 12, "bold")
FONT_PROMPT = ("Segoe UI", 11, "underline")
FONT_SMALL = ("Segoe UI", 9)

# keys that should not trigger a new autocomplete lookup
IGNORED_KEYS = {"Return", "Escape", "Down", "Up", "Left", "Right", "Tab",
                "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"}


def pretty_name(filename):
    """'doc08_binary_search_algorithm.txt' -> 'Binary Search Algorithm'."""
    name = re.sub(r"^doc\d+_", "", filename).replace(".txt", "")
    return name.replace("_", " ").title()


class SearchApp(tk.Tk):
    """Main window of the search engine."""

    def __init__(self, index, trie):
        super().__init__()
        self.index = index
        self.trie = trie
        self.suggestions = []       # words currently shown in the dropdown
        self.corrected_query = ""   # query offered by "Did you mean?" (empty = none)

        self.title("DSA Search Engine")
        self.geometry(WINDOW_SIZE)
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(bg=BG)

        self.build_header()
        self.build_search_bar()
        self.build_suggestion_box()
        self.build_status_area()
        self.build_results_area()
        self.bind_events()

        self.show_message("Type a word to search the 30 documents.")
        self.entry.focus_set()

    # ---- building the window ------------------------------------------------
    def build_header(self):
        """Title and subtitle at the top of the window."""
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=PAD_X, pady=(18, 6))
        tk.Label(header, text="DSA Search Engine", font=FONT_TITLE,
                 bg=BG, fg=ACCENT).pack(anchor="w")
        tk.Label(header,
                 text="Inverted index  |  Trie autocomplete  |  Edit-distance autocorrect",
                 font=FONT_SMALL, bg=BG, fg=MUTED).pack(anchor="w")

    def build_search_bar(self):
        """Text entry and the Search button."""
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=PAD_X, pady=(10, 0))
        self.query_var = tk.StringVar()
        self.entry = tk.Entry(bar, textvariable=self.query_var, font=FONT_INPUT,
                              relief="flat", bg=CARD, fg=TEXT, insertbackground=TEXT,
                              highlightthickness=2, highlightbackground=BORDER,
                              highlightcolor=ACCENT)
        self.entry.pack(side="left", fill="x", expand=True, ipady=8)
        tk.Button(bar, text="Search", font=FONT_BOLD, bg=ACCENT, fg="white",
                  activebackground=ACCENT_DARK, activeforeground="white",
                  relief="flat", padx=20, cursor="hand2",
                  command=self.do_search).pack(side="left", padx=(10, 0), ipady=6)

    def build_suggestion_box(self):
        """Autocomplete dropdown (created hidden; shown when there are suggestions)."""
        self.suggest_box = tk.Listbox(self, font=FONT, height=1, bg=CARD, fg=TEXT,
                                      selectbackground=ACCENT, selectforeground="white",
                                      relief="flat", highlightthickness=1,
                                      highlightbackground=BORDER, activestyle="none",
                                      exportselection=False)
        self.suggest_box.bind("<ButtonRelease-1>", self.choose_suggestion)
        self.suggest_box.bind("<Return>", self.choose_suggestion)
        self.suggest_box.bind("<Escape>", lambda e: self.hide_suggestions())

    def build_status_area(self):
        """'Did you mean?' prompt and the result-count line."""
        self.did_you_mean = tk.Label(self, text="", font=FONT, bg=BG, fg=MUTED,
                                     anchor="w")
        self.did_you_mean.pack(fill="x", padx=PAD_X, pady=(8, 0))
        self.status = tk.Label(self, text="", font=FONT_SMALL, bg=BG, fg=MUTED,
                               anchor="w")
        self.status.pack(fill="x", padx=PAD_X)

    def build_results_area(self):
        """Scrollable text box that shows the ranked results."""
        frame = tk.Frame(self, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        frame.pack(fill="both", expand=True, padx=PAD_X, pady=(4, 18))
        self.results = tk.Text(frame, font=FONT, bg=CARD, fg=TEXT, relief="flat",
                               wrap="word", padx=16, pady=12, state="disabled",
                               cursor="arrow", spacing3=2)
        scroll = tk.Scrollbar(frame, command=self.results.yview)
        self.results.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.results.pack(side="left", fill="both", expand=True)
        self.results.tag_configure("rank", font=FONT_BOLD, foreground=MUTED)
        self.results.tag_configure("score", font=FONT_SMALL, foreground=MUTED)
        self.results.tag_configure("snippet", foreground=TEXT, lmargin1=24, lmargin2=24)
        self.results.tag_configure("hit", background=HIGHLIGHT)
        self.results.tag_configure("message", font=FONT, foreground=MUTED)

    def bind_events(self):
        """Connect keyboard and mouse events to their handlers."""
        self.entry.bind("<KeyRelease>", self.on_key_release)
        self.entry.bind("<Return>", lambda e: self.do_search())
        self.entry.bind("<Down>", self.focus_suggestions)
        self.entry.bind("<Escape>", lambda e: self.hide_suggestions())
        self.did_you_mean.bind("<Button-1>", self.accept_correction)

    # ---- autocomplete -------------------------------------------------------
    def on_key_release(self, event):
        """After each keystroke, show suggestions for the word being typed."""
        if event.keysym in IGNORED_KEYS:
            return
        text = self.query_var.get()
        # only suggest for the last word, and not after a trailing space
        if not text or text.endswith(" "):
            self.hide_suggestions()
            return
        prefix = text.split()[-1].lower()
        found = self.trie.suggest(prefix, MAX_SUGGESTIONS)
        # nothing to suggest if the only match is the word itself
        self.suggestions = [word for word in found if word != prefix]
        if not self.suggestions:
            self.hide_suggestions()
            return
        self.suggest_box.delete(0, "end")
        for word in self.suggestions:
            self.suggest_box.insert("end", word)
        self.suggest_box.configure(height=len(self.suggestions))
        self.suggest_box.pack(fill="x", padx=PAD_X, before=self.did_you_mean)

    def hide_suggestions(self):
        """Hide the autocomplete dropdown."""
        self.suggest_box.pack_forget()

    def focus_suggestions(self, event):
        """Down arrow: move the keyboard focus into the dropdown."""
        if self.suggest_box.winfo_ismapped():
            self.suggest_box.focus_set()
            self.suggest_box.selection_clear(0, "end")
            self.suggest_box.selection_set(0)
            self.suggest_box.activate(0)
        return "break"

    def choose_suggestion(self, event):
        """Mouse click or Enter on a suggestion: put it in place of the last word."""
        if event.type == tk.EventType.ButtonRelease:
            choice = self.suggest_box.nearest(event.y)
        else:
            selected = self.suggest_box.curselection()
            choice = selected[0] if selected else 0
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
        """Validate the query, check the spelling, search, and show the outcome."""
        self.hide_suggestions()
        self.clear_correction()
        query = self.query_var.get().strip()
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
        if corrected:
            self.show_correction(corrected)
        results = self.index.search(query)
        if not results:
            self.status.configure(text="0 results")
            hint = "Try the suggestion above." if corrected else "Try a different word."
            self.show_message(f'No documents match "{query}".\n{hint}')
            return
        self.status.configure(text=f"{len(results)} document(s) found, ranked by TF-IDF")
        self.show_results(results, terms)

    def check_spelling(self, terms):
        """Return the corrected query if any word is misspelled, else ''."""
        fixed, changed = [], False
        for term in terms:
            match = correct(term, self.index.word_freq)
            if match:
                fixed.append(match[0])
                changed = True
            else:
                fixed.append(term)
        return " ".join(fixed) if changed else ""

    def show_correction(self, corrected):
        """Display the clickable 'Did you mean?' prompt."""
        self.corrected_query = corrected
        self.did_you_mean.configure(text=f"Did you mean:  {corrected}  ?  (click to search)",
                                    fg=ACCENT, font=FONT_PROMPT, cursor="hand2")

    def clear_correction(self):
        """Remove the 'Did you mean?' prompt and forget its query."""
        self.corrected_query = ""
        self.did_you_mean.configure(text="", cursor="arrow")

    def accept_correction(self, event):
        """Clicking the prompt searches again with the corrected query."""
        if self.corrected_query:
            self.query_var.set(self.corrected_query)
            self.do_search()

    # ---- showing results ----------------------------------------------------
    def show_message(self, message):
        """Replace the results area with a single plain message."""
        self.results.configure(state="normal")
        self.results.delete("1.0", "end")
        self.results.insert("end", message, "message")
        self.results.configure(state="disabled")

    def show_results(self, results, terms):
        """List every result: rank, clickable title, score, and highlighted snippet."""
        self.results.configure(state="normal")
        self.results.delete("1.0", "end")
        for rank, (filename, score, snippet) in enumerate(results, start=1):
            link = f"link{rank}"
            self.results.insert("end", f"{rank}.  ", "rank")
            self.results.insert("end", pretty_name(filename), (link,))
            self.results.tag_configure(link, font=FONT_LINK, foreground=ACCENT)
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
        for term in set(terms):
            pos = 0
            while True:
                found = lower.find(term, pos)
                if found == -1:
                    break
                self.results.tag_add("hit", f"{start}+{found}c",
                                     f"{start}+{found + len(term)}c")
                pos = found + len(term)

    def open_document(self, filename):
        """Open the full text of a document in a new window."""
        win = tk.Toplevel(self)
        win.title(pretty_name(filename))
        win.geometry("640x460")
        box = scrolledtext.ScrolledText(win, font=FONT, wrap="word", padx=14, pady=12)
        box.insert("1.0", self.index.docs[filename].strip())
        box.configure(state="disabled")
        box.pack(fill="both", expand=True)