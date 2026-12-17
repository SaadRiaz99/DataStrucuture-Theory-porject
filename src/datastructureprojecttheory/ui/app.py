"""Tkinter-based desktop UI for the Smart Text Editor."""

from __future__ import annotations

import tkinter as tk
import webbrowser
from tkinter import filedialog, font as tkfont, messagebox, simpledialog, ttk

from datastructureprojecttheory.editor.document import EditorDocument

GITHUB_URL = "https://github.com/SaadRiaz99/DataStrucuture-Theory-porject.git"
STUDENT_NAME = "Saad Bin Riaz"
STUDENT_ID = "____________________"
INSTRUCTOR_NAME = "____________________"


class SmartTextEditorApp:
    """A modern desktop text editor that exposes the project's DS features."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Smart Text Editor - Untitled")
        self.root.geometry("1280x760")
        self.root.minsize(980, 620)
        self.root.configure(bg="#eef3f9")

        self.document = EditorDocument()
        self._suspend_sync = False
        self._last_text = ""

        self._setup_styles()
        self._build_menu()
        self._build_layout()
        self._bind_shortcuts()
        self._set_text_widget("")
        self._refresh_status()

    def _setup_styles(self) -> None:
        style = ttk.Style()
        try:
            if "clam" in style.theme_names():
                style.theme_use("clam")
        except tk.TclError:
            pass
        self.colors = {
            "bg": "#eef3f9", "panel": "#ffffff", "panel_alt": "#f8fafc",
            "sidebar": "#111827", "sidebar_alt": "#1f2937", "accent": "#2563eb",
            "text": "#0f172a", "muted": "#64748b", "border": "#dbe4f0",
        }

    def _build_menu(self) -> None:
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self.save_file_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_exit)
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=False)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=self.cut, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Find...", command=self.open_find_dialog, accelerator="Ctrl+F")
        edit_menu.add_command(label="Replace...", command=self.open_replace_dialog, accelerator="Ctrl+H")
        menubar.add_cascade(label="Edit", menu=edit_menu)

        view_menu = tk.Menu(menubar, tearoff=False)
        view_menu.add_command(label="Word Wrap", command=self.toggle_wrap)
        view_menu.add_command(label="Font...", command=self.choose_font)
        menubar.add_cascade(label="View", menu=view_menu)

        tools_menu = tk.Menu(menubar, tearoff=False)
        tools_menu.add_command(label="Word Frequency...", command=self.show_frequency)
        tools_menu.add_command(label="Autocomplete Suggestion...", command=self.show_autocomplete)
        tools_menu.add_command(label="Clipboard History...", command=self.show_clipboard_history)
        tools_menu.add_separator()
        tools_menu.add_command(label="Save Snapshot", command=self.save_snapshot)
        tools_menu.add_command(label="Snapshot History...", command=self.show_snapshots)
        tools_menu.add_command(label="Previous Snapshot", command=self.goto_prev_snapshot)
        tools_menu.add_command(label="Next Snapshot", command=self.goto_next_snapshot)
        tools_menu.add_separator()
        tools_menu.add_command(label="Word Line Index Lookup...", command=self.show_word_index)
        tools_menu.add_command(label="KMP Algorithm Visualizer...", command=self.show_kmp_visualizer)
        menubar.add_cascade(label="Tools", menu=tools_menu)

        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="Open GitHub Repository", command=self.open_github)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=menubar)

    def _build_layout(self) -> None:
        c = self.colors
        outer = tk.Frame(self.root, bg=c["bg"], padx=10, pady=10)
        outer.pack(fill=tk.BOTH, expand=True)

        header = tk.Frame(outer, bg=c["panel"], highlightbackground=c["border"], highlightthickness=1)
        header.pack(fill=tk.X, pady=(0, 10))
        header_inner = tk.Frame(header, bg=c["panel"], padx=16, pady=12)
        header_inner.pack(fill=tk.X)
        title_left = tk.Frame(header_inner, bg=c["panel"])
        title_left.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(title_left, text="Smart Text Editor", bg=c["panel"], fg=c["text"], font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(title_left, text="Data Structures Project  •  Stack • Queue • Doubly Linked List • Hash Map • Max Heap • Trie • KMP",
                 bg=c["panel"], fg=c["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))
        title_right = tk.Frame(header_inner, bg=c["panel"])
        title_right.pack(side=tk.RIGHT)
        tk.Button(title_right, text="Open GitHub", command=self.open_github, bg=c["accent"], fg="white",
                  activebackground="#1d4ed8", activeforeground="white", relief="flat", padx=14, pady=8,
                  font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side=tk.RIGHT, padx=(8, 0))
        tk.Label(title_right, text=f"Student: {STUDENT_NAME}", bg=c["panel"], fg=c["muted"], font=("Segoe UI", 9)).pack(side=tk.RIGHT, padx=10)

        content = tk.Frame(outer, bg=c["bg"])
        content.pack(fill=tk.BOTH, expand=True)

        sidebar = tk.Frame(content, bg=c["sidebar"], width=250, padx=14, pady=16)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="Workspace", bg=c["sidebar"], fg="#ffffff", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(sidebar, text="Quick actions & DS tools", bg=c["sidebar"], fg="#94a3b8", font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 14))
        for txt, cmd in [("New File", self.new_file), ("Open File", self.open_file), ("Save File", self.save_file)]:
            self._sidebar_btn(sidebar, txt, cmd)
        tk.Frame(sidebar, bg="#334155", height=1).pack(fill=tk.X, pady=12)
        tk.Label(sidebar, text="DATA STRUCTURE TOOLS", bg=c["sidebar"], fg="#93c5fd", font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 8))
        for txt, cmd in [("Undo (Stack)", self.undo), ("Redo (Stack)", self.redo), ("Find / KMP", self.open_find_dialog),
                         ("Autocomplete (Trie)", self.show_autocomplete), ("Top Words (Heap)", self.show_frequency),
                         ("Word Index (Map)", self.show_word_index), ("Snapshots (DLL)", self.show_snapshots),
                         ("KMP Visualizer", self.show_kmp_visualizer)]:
            self._sidebar_btn(sidebar, txt, cmd)
        tk.Frame(sidebar, bg=c["sidebar"]).pack(fill=tk.BOTH, expand=True)
        info = tk.Frame(sidebar, bg=c["sidebar_alt"], padx=10, pady=10, highlightbackground="#334155", highlightthickness=1)
        info.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(info, text="Project Info", bg=c["sidebar_alt"], fg="#e2e8f0", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(info, text=f"Name: {STUDENT_NAME}", bg=c["sidebar_alt"], fg="#cbd5e1", font=("Segoe UI", 8), wraplength=200, justify="left").pack(anchor="w", pady=(4, 0))
        tk.Label(info, text=f"ID: {STUDENT_ID}", bg=c["sidebar_alt"], fg="#cbd5e1", font=("Segoe UI", 8), wraplength=200, justify="left").pack(anchor="w")
        tk.Label(info, text=f"Instructor: {INSTRUCTOR_NAME}", bg=c["sidebar_alt"], fg="#cbd5e1", font=("Segoe UI", 8), wraplength=200, justify="left").pack(anchor="w")

        editor_shell = tk.Frame(content, bg=c["bg"])
        editor_shell.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        toolbar = tk.Frame(editor_shell, bg=c["panel"], highlightbackground=c["border"], highlightthickness=1, padx=8, pady=8)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        for label, cmd in [("New", self.new_file), ("Open", self.open_file), ("Save", self.save_file), ("Undo", self.undo), ("Redo", self.redo),
                           ("Find", self.open_find_dialog), ("Replace", self.open_replace_dialog), ("Snap Save", self.save_snapshot),
                           ("Snap Prev", self.goto_prev_snapshot), ("Snap Next", self.goto_next_snapshot), ("KMP Demo", self.show_kmp_visualizer)]:
            tk.Button(toolbar, text=label, command=cmd, bg="#f8fafc", fg=c["text"], relief="flat", padx=10, pady=6,
                      font=("Segoe UI", 9), cursor="hand2", activebackground="#e2e8f0").pack(side=tk.LEFT, padx=3)

        editor_card = tk.Frame(editor_shell, bg=c["panel"], highlightbackground=c["border"], highlightthickness=1)
        editor_card.pack(fill=tk.BOTH, expand=True)
        editor_top = tk.Frame(editor_card, bg="#f8fafc", padx=12, pady=8)
        editor_top.pack(fill=tk.X)
        tk.Label(editor_top, text="Document Workspace", bg="#f8fafc", fg=c["text"], font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        self.doc_label_var = tk.StringVar(value="Untitled")
        tk.Label(editor_top, textvariable=self.doc_label_var, bg="#f8fafc", fg=c["muted"], font=("Segoe UI", 9)).pack(side=tk.RIGHT)

        text_frame = tk.Frame(editor_card, bg=c["panel"], padx=10, pady=10)
        text_frame.pack(fill=tk.BOTH, expand=True)
        self.text_font = tkfont.Font(family="Consolas", size=12)
        self.text = tk.Text(text_frame, wrap=tk.WORD, undo=False, font=self.text_font, padx=14, pady=14, bg="#fcfcfd", fg="#1e293b",
                            insertbackground=c["accent"], selectbackground="#bfdbfe", relief="flat", highlightthickness=1,
                            highlightbackground="#dbe4f0", highlightcolor="#93c5fd", spacing1=2, spacing3=2)
        y_scroll = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.text.yview)
        self.text.configure(yscrollcommand=y_scroll.set)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<KeyRelease>", lambda _e: self._refresh_status())
        self.text.bind("<ButtonRelease>", lambda _e: self._refresh_status())

        right = tk.Frame(content, bg=c["bg"], width=280)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right.pack_propagate(False)
        stats_card = tk.Frame(right, bg=c["panel"], highlightbackground=c["border"], highlightthickness=1, padx=14, pady=14)
        stats_card.pack(fill=tk.X, pady=(0, 10))
        tk.Label(stats_card, text="Live Document Stats", bg=c["panel"], fg=c["text"], font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(stats_card, text="Updates as you type", bg=c["panel"], fg=c["muted"], font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
        self.stats_vars = {}
        for key in ["Words", "Characters", "Lines", "Unique Words", "Undo Stack", "Redo Stack", "Snapshots"]:
            row = tk.Frame(stats_card, bg=c["panel"])
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=key, bg=c["panel"], fg=c["muted"], font=("Segoe UI", 9)).pack(side=tk.LEFT)
            var = tk.StringVar(value="0")
            self.stats_vars[key] = var
            tk.Label(row, textvariable=var, bg=c["panel"], fg=c["text"], font=("Segoe UI", 9, "bold")).pack(side=tk.RIGHT)

        ds_card = tk.Frame(right, bg=c["panel"], highlightbackground=c["border"], highlightthickness=1, padx=14, pady=14)
        ds_card.pack(fill=tk.BOTH, expand=True)
        tk.Label(ds_card, text="DS Feature Map", bg=c["panel"], fg=c["text"], font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 8))
        for feat, ds in [("Undo / Redo", "Stack"), ("Clipboard history", "Queue"), ("Snapshot timeline", "Doubly Linked List"),
                         ("Word frequency", "Hash Map"), ("Word line index", "Inverted Index (Map)"),
                         ("Top-k ranking", "Max Heap"), ("Autocomplete", "Trie"), ("Find / Replace", "KMP Algorithm")]:
            row = tk.Frame(ds_card, bg="#f8fafc", padx=8, pady=6)
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=feat, bg="#f8fafc", fg=c["text"], font=("Segoe UI", 9)).pack(anchor="w")
            tk.Label(row, text=ds, bg="#f8fafc", fg=c["accent"], font=("Segoe UI", 8, "bold")).pack(anchor="w")

        status_bar = tk.Frame(outer, bg=c["panel"], highlightbackground=c["border"], highlightthickness=1)
        status_bar.pack(fill=tk.X, pady=(10, 0))
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(status_bar, textvariable=self.status_var, bg=c["panel"], fg=c["muted"], anchor="w", padx=10, pady=6, font=("Segoe UI", 9)).pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(status_bar, text="Smart Text Editor • DS Project", bg=c["panel"], fg="#94a3b8", padx=10, pady=6, font=("Segoe UI", 9)).pack(side=tk.RIGHT)

    def _sidebar_btn(self, parent: tk.Frame, text: str, command) -> None:
        btn = tk.Button(parent, text=text, command=command, anchor="w", bg="#111827", fg="#e5e7eb",
                        activebackground="#1f2937", activeforeground="#ffffff", relief="flat", padx=10, pady=8,
                        font=("Segoe UI", 9), cursor="hand2", bd=0)
        btn.pack(fill=tk.X, pady=2)
        btn.bind("<Enter>", lambda _e: btn.configure(bg="#1f2937"))
        btn.bind("<Leave>", lambda _e: btn.configure(bg="#111827"))

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-n>", lambda e: self._handle(self.new_file))
        self.root.bind("<Control-o>", lambda e: self._handle(self.open_file))
        self.root.bind("<Control-s>", lambda e: self._handle(self.save_file))
        self.root.bind("<Control-S>", lambda e: self._handle(self.save_file_as))
        self.root.bind("<Control-z>", lambda e: self._handle(self.undo))
        self.root.bind("<Control-y>", lambda e: self._handle(self.redo))
        self.root.bind("<Control-f>", lambda e: self._handle(self.open_find_dialog))
        self.root.bind("<Control-h>", lambda e: self._handle(self.open_replace_dialog))

    def _handle(self, func):
        func()
        return "break"

    def _on_modified(self, _event: object = None) -> None:
        if self._suspend_sync:
            self.text.edit_modified(False)
            return
        if not self.text.edit_modified():
            return
        current = self.text.get("1.0", "end-1c")
        if current != self._last_text:
            self.document.set_text(current, cursor_index=self._current_cursor_index())
            self._last_text = current
            self._update_title()
        self.text.edit_modified(False)
        self._refresh_status()

    def _current_cursor_index(self) -> int:
        index = self.text.index(tk.INSERT)
        line, col = (int(x) for x in index.split("."))
        count = 0
        for i in range(1, line):
            count += int(self.text.index(f"{i}.end").split(".")[1]) + 1
        return count + col

    def _set_text_widget(self, content: str) -> None:
        self._suspend_sync = True
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.text.edit_modified(False)
        self._suspend_sync = False
        self._last_text = content
        self._update_title()
        self._refresh_status()

    def _refresh_status(self) -> None:
        s = self.document.stats()
        name = self.document.file_path.name if self.document.file_path else "Untitled"
        dirty = "*" if self.document.dirty else ""
        snap_idx = self.document.snapshots.index_of_current() + 1
        snap_total = len(self.document.snapshots)
        self.status_var.set(f"{name}{dirty}  |  Lines: {s.lines}  Words: {s.words}  Chars: {s.characters}  Unique: {s.unique_words}  |  Undo: {len(self.document.undo_stack)}  Redo: {len(self.document.redo_stack)}  |  Snapshot: {snap_idx}/{snap_total}")
        if hasattr(self, "stats_vars"):
            self.stats_vars["Words"].set(str(s.words))
            self.stats_vars["Characters"].set(str(s.characters))
            self.stats_vars["Lines"].set(str(s.lines))
            self.stats_vars["Unique Words"].set(str(s.unique_words))
            self.stats_vars["Undo Stack"].set(str(len(self.document.undo_stack)))
            self.stats_vars["Redo Stack"].set(str(len(self.document.redo_stack)))
            self.stats_vars["Snapshots"].set(f"{snap_idx}/{snap_total}")
        if hasattr(self, "doc_label_var"):
            self.doc_label_var.set(f"{name}{dirty}")

    def _update_title(self) -> None:
        name = self.document.file_path.name if self.document.file_path else "Untitled"
        dirty = "*" if self.document.dirty else ""
        self.root.title(f"Smart Text Editor - {name}{dirty}")

    def new_file(self) -> None:
        if not self._confirm_discard():
            return
        self.document.new()
        self._set_text_widget("")

    def open_file(self) -> None:
        if not self._confirm_discard():
            return
        path = filedialog.askopenfilename(title="Open File", filetypes=[("Text Files", "*.txt"), ("Markdown", "*.md"), ("All Files", "*.*")])
        if not path:
            return
        try:
            self.document.load_from_file(path)
            self._set_text_widget(self.document.text)
        except OSError as exc:
            messagebox.showerror("Open failed", str(exc))

    def save_file(self) -> None:
        if self.document.file_path is None:
            self.save_file_as()
            return
        try:
            self.document.save_to_file()
            self._update_title()
            self._refresh_status()
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))

    def save_file_as(self) -> None:
        path = filedialog.asksaveasfilename(title="Save As", defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("Markdown", "*.md"), ("All Files", "*.*")])
        if not path:
            return
        try:
            self.document.save_to_file(path)
            self._update_title()
            self._refresh_status()
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))

    def _confirm_discard(self) -> bool:
        if not self.document.dirty:
            return True
        answer = messagebox.askyesnocancel("Unsaved changes", "Save changes before continuing?")
        if answer is None:
            return False
        if answer:
            self.save_file()
            return not self.document.dirty
        return True

    def on_exit(self) -> None:
        if self._confirm_discard():
            self.root.destroy()

    def undo(self) -> None:
        if self.document.undo():
            self._set_text_widget(self.document.text)

    def redo(self) -> None:
        if self.document.redo():
            self._set_text_widget(self.document.text)

    def cut(self) -> None:
        try:
            selected = self.text.get(tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            return
        self.document.copy_to_clipboard(selected)
        self.text.delete(tk.SEL_FIRST, tk.SEL_LAST)
        self._on_modified()

    def copy(self) -> None:
        try:
            selected = self.text.get(tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            return
        self.document.copy_to_clipboard(selected)
        self.root.clipboard_clear()
        self.root.clipboard_append(selected)
        self._refresh_status()

    def paste(self) -> None:
        try:
            content = self.root.clipboard_get()
        except tk.TclError:
            content = self.document.last_clipboard() or ""
        if not content:
            return
        try:
            self.text.delete(tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            pass
        self.text.insert(tk.INSERT, content)
        self._on_modified()

    def open_find_dialog(self) -> None:
        pattern = simpledialog.askstring("Find (KMP Search)", "Find text:", parent=self.root)
        if not pattern:
            return
        matches = self.document.find(pattern, case_sensitive=False)
        if not matches:
            messagebox.showinfo("Find", f"No matches found for '{pattern}'.")
            return
        self._highlight_matches(pattern, matches)
        messagebox.showinfo("Find", f"Found {len(matches)} match(es) for '{pattern}'.")

    def open_replace_dialog(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("Find and Replace (KMP)")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        dialog.configure(bg="#f8fafc")
        frm = tk.Frame(dialog, bg="#f8fafc", padx=16, pady=14)
        frm.pack(fill=tk.BOTH, expand=True)
        tk.Label(frm, text="Find:", bg="#f8fafc", fg="#0f172a", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w", pady=6)
        find_var = tk.StringVar()
        ttk.Entry(frm, textvariable=find_var, width=36).grid(row=0, column=1, padx=8, pady=6)
        tk.Label(frm, text="Replace:", bg="#f8fafc", fg="#0f172a", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w", pady=6)
        replace_var = tk.StringVar()
        ttk.Entry(frm, textvariable=replace_var, width=36).grid(row=1, column=1, padx=8, pady=6)
        case_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frm, text="Case sensitive", variable=case_var).grid(row=2, column=1, sticky="w", padx=8, pady=4)
        def do_replace_one() -> None:
            pattern = find_var.get()
            if not pattern:
                return
            n = self.document.replace(pattern, replace_var.get(), case_sensitive=case_var.get(), count=1)
            if n:
                self._set_text_widget(self.document.text)
            else:
                messagebox.showinfo("Replace", "No match found.", parent=dialog)
        def do_replace_all() -> None:
            pattern = find_var.get()
            if not pattern:
                return
            n = self.document.replace(pattern, replace_var.get(), case_sensitive=case_var.get(), count=None)
            self._set_text_widget(self.document.text)
            messagebox.showinfo("Replace", f"Replaced {n} occurrence(s).", parent=dialog)
        btns = tk.Frame(frm, bg="#f8fafc")
        btns.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(btns, text="Replace", command=do_replace_one).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Replace All", command=do_replace_all).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Close", command=dialog.destroy).pack(side=tk.LEFT, padx=4)

    def _highlight_matches(self, pattern: str, matches: list[int]) -> None:
        self.text.tag_remove("match", "1.0", tk.END)
        self.text.tag_configure("match", background="#fde68a", foreground="#1f2937")
        for start in matches:
            self.text.tag_add("match", f"1.0+{start}c", f"1.0+{start + len(pattern)}c")
        if matches:
            self.text.see(f"1.0+{matches[0]}c")

    def toggle_wrap(self) -> None:
        current = self.text.cget("wrap")
        self.text.configure(wrap=tk.NONE if current == tk.WORD else tk.WORD)

    def choose_font(self) -> None:
        family = simpledialog.askstring("Font family", "Font family:", initialvalue=self.text_font.actual("family"), parent=self.root)
        if not family:
            return
        size = simpledialog.askinteger("Font size", "Font size:", initialvalue=int(self.text_font.actual("size")), minvalue=8, maxvalue=48, parent=self.root)
        if not size:
            return
        self.text_font.configure(family=family, size=size)

    def show_frequency(self) -> None:
        stats = self.document.stats()
        top_words = self.document.frequency_map.top_words(10)
        lines = ["Document Statistics (Hash Map + Max Heap)", "=========================================",
                 f"Characters: {stats.characters}", f"Characters (no spaces): {stats.characters_no_spaces}",
                 f"Words: {stats.words}", f"Unique words: {stats.unique_words}", f"Lines: {stats.lines}", "",
                 "Top words (ranked via MaxHeap):"]
        lines += [f"  - {word}: {count}" for word, count in top_words] if top_words else ["  (none)"]
        self._show_info_window("Word Frequency / Stats", "\n".join(lines))

    def show_autocomplete(self) -> None:
        prefix = simpledialog.askstring("Autocomplete (Trie)", "Enter a prefix:", parent=self.root)
        if prefix is None:
            return
        suggestions = self.document.autocomplete(prefix.strip(), limit=10)
        if not suggestions:
            messagebox.showinfo("Autocomplete", f"No suggestions for '{prefix}'.")
            return
        messagebox.showinfo("Autocomplete", "Suggestions (Trie):\n\n" + "\n".join(f"- {s}" for s in suggestions))

    def show_clipboard_history(self) -> None:
        items = self.document.clipboard_items()
        if not items:
            messagebox.showinfo("Clipboard History", "Clipboard history is empty.")
            return
        lines = [f"{i + 1}. {item[:80]}{'...' if len(item) > 80 else ''}" for i, item in enumerate(items)]
        self._show_info_window("Clipboard History (Queue)", "\n".join(lines))

    def show_snapshots(self) -> None:
        snaps = self.document.snapshot_entries()
        if not snaps:
            self._show_info_window("Snapshot History (Doubly Linked List)", "(none)")
            return
        lines = ["Snapshot timeline (Doubly Linked List):", ""]
        for s in snaps:
            marker = "  <- CURRENT" if s["is_current"] else ""
            lines.append(f"{s['index']}. [{s['timestamp']}] {s['label']}  ({s['chars']} chars, {s['words']} words){marker}")
        lines.extend(["", "Use Snap Prev / Snap Next or Tools menu to navigate the timeline."])
        self._show_info_window("Snapshot History (Doubly Linked List)", "\n".join(lines))

    def save_snapshot(self) -> None:
        self.document.save_snapshot("Manual snapshot")
        self._refresh_status()
        messagebox.showinfo("Snapshot", "Snapshot saved to the doubly linked list timeline.")

    def goto_prev_snapshot(self) -> None:
        if self.document.go_to_previous_snapshot():
            self._set_text_widget(self.document.text)
        else:
            messagebox.showinfo("Snapshots", "No previous snapshot.")

    def goto_next_snapshot(self) -> None:
        if self.document.go_to_next_snapshot():
            self._set_text_widget(self.document.text)
        else:
            messagebox.showinfo("Snapshots", "No next snapshot.")

    def show_word_index(self) -> None:
        word = simpledialog.askstring("Word Line Index (Hash Map)", "Enter a word to locate:", parent=self.root)
        if not word:
            return
        word = word.strip()
        lines_found = self.document.lines_for_word(word)
        if not lines_found:
            messagebox.showinfo("Word Line Index", f"'{word}' was not found in the inverted index.")
            return
        preview = ", ".join(str(n) for n in lines_found[:50])
        more = "" if len(lines_found) <= 50 else f" ... (+{len(lines_found) - 50} more)"
        messagebox.showinfo("Word Line Index (Hash Map)", f"Word: {word.lower()}\nAppears on line(s): {preview}{more}\n\nThis lookup uses the hash-map inverted index (word -> line numbers).")

    def show_kmp_visualizer(self) -> None:
        pattern = simpledialog.askstring("KMP Visualizer", "Enter pattern to analyze:", parent=self.root)
        if not pattern:
            return
        from datastructureprojecttheory.algorithms.search import explain_kmp, kmp_search_trace
        text_content = self.document.text
        matches, trace = kmp_search_trace(text_content, pattern, case_sensitive=False)
        lines = [explain_kmp(pattern, case_sensitive=False), "", "3) Live search on current document", "-" * 52,
                 f"Text length: {len(text_content)} characters", f"Pattern length: {len(pattern)}",
                 f"Matches found: {len(matches)}", f"Match indices: {matches if matches else '[]'}", ""]
        if not text_content:
            lines.append("Document is empty. Type some text to see live matching steps.")
        else:
            preview = text_content.replace('\n', '\\n')
            if len(preview) > 120:
                preview = preview[:120] + '...'
            lines.extend([f"Text preview: {preview}", "", "Trace (key steps):"])
            max_steps = 80
            for i, step in enumerate(trace[:max_steps], start=1):
                lines.append(f"{i:>2}. i={step.index:<3} j={step.j:<3} text='{step.text_char}' pattern='{step.pattern_char}' [{step.action}] {step.note}")
            if len(trace) > max_steps:
                lines.append(f"... ({len(trace) - max_steps} more steps omitted)")
            if not trace:
                lines.append("(No comparison steps: pattern may be longer than text.)")
        self._show_info_window("KMP Algorithm Visualizer", "\n".join(lines))
        if matches:
            self._highlight_matches(pattern, matches)

    def open_github(self) -> None:
        webbrowser.open(GITHUB_URL)

    def show_about(self) -> None:
        messagebox.showinfo(
            "About Smart Text Editor",
            "Smart Text Editor\n\n"
            f"Student Name: {STUDENT_NAME}\n"
            f"Student ID: {STUDENT_ID}\n"
            f"Instructor: {INSTRUCTOR_NAME}\n\n"
            "A data-structures-powered text editor built with Python and Tkinter.\n\n"
            "Data structures used:\n"
            "- Stack: undo/redo\n"
            "- Queue: clipboard history\n"
            "- Doubly linked list: snapshot timeline navigation\n"
            "- Hash map: word/character frequency + inverted word index\n"
            "- Max heap: top-k word ranking\n"
            "- Trie: prefix suggestions\n"
            "- KMP: find/replace search\n\n"
            f"GitHub: {GITHUB_URL}",
        )

    def _show_info_window(self, title: str, content: str) -> None:
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.geometry("760x520")
        win.configure(bg="#f8fafc")
        header = tk.Frame(win, bg="#111827", padx=14, pady=10)
        header.pack(fill=tk.X)
        tk.Label(header, text=title, bg="#111827", fg="#ffffff", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        body = tk.Frame(win, bg="#f8fafc", padx=10, pady=10)
        body.pack(fill=tk.BOTH, expand=True)
        text = tk.Text(body, wrap=tk.WORD, padx=10, pady=10, font=("Consolas", 10), bg="#ffffff", fg="#1e293b", relief="flat", highlightthickness=1, highlightbackground="#dbe4f0")
        text.insert("1.0", content)
        text.configure(state=tk.DISABLED)
        text.pack(fill=tk.BOTH, expand=True)
        ttk.Button(win, text="Close", command=win.destroy).pack(pady=8)


def run() -> None:
    """Launch the Smart Text Editor application."""
    root = tk.Tk()
    try:
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        elif "vista" in style.theme_names():
            style.theme_use("vista")
    except tk.TclError:
        pass
    app = SmartTextEditorApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_exit)
    root.mainloop()
