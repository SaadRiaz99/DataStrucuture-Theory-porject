"""Tkinter-based desktop UI for the Smart Text Editor."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, font as tkfont, messagebox, simpledialog, ttk

from datastructureprojecttheory.editor.document import EditorDocument


class SmartTextEditorApp:
    """A small desktop text editor that exposes the project's DS features."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Smart Text Editor - Untitled")
        self.root.geometry("1100x700")
        self.root.minsize(800, 500)

        self.document = EditorDocument()
        self._suspend_sync = False
        self._last_text = ""

        self._build_menu()
        self._build_toolbar()
        self._build_editor()
        self._build_statusbar()
        self._bind_shortcuts()
        self._refresh_status()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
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
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def _build_toolbar(self) -> None:
        toolbar = ttk.Frame(self.root, padding=(6, 4))
        toolbar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(toolbar, text="New", command=self.new_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Open", command=self.open_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Save", command=self.save_file).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(toolbar, text="Undo", command=self.undo).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Redo", command=self.redo).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(toolbar, text="Find", command=self.open_find_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Replace", command=self.open_replace_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Stats", command=self.show_frequency).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(toolbar, text="Snap", command=self.save_snapshot).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Snap ◀", command=self.goto_prev_snapshot).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Snap ▶", command=self.goto_next_snapshot).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="KMP Demo", command=self.show_kmp_visualizer).pack(side=tk.LEFT, padx=2)

    def _build_editor(self) -> None:
        container = ttk.Frame(self.root)
        container.pack(fill=tk.BOTH, expand=True)

        self.text_font = tkfont.Font(family="Consolas", size=12)
        self.text = tk.Text(
            container,
            wrap=tk.WORD,
            undo=False,  # we manage undo ourselves via Stack
            font=self.text_font,
            padx=8,
            pady=8,
        )
        y_scroll = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self.text.yview)
        self.text.configure(yscrollcommand=y_scroll.set)

        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<KeyRelease>", lambda _e: self._refresh_status())
        self.text.bind("<ButtonRelease>", lambda _e: self._refresh_status())

    def _build_statusbar(self) -> None:
        self.status_var = tk.StringVar(value="Ready")
        status = ttk.Label(self.root, textvariable=self.status_var, anchor=tk.W, padding=(6, 2))
        status.pack(side=tk.BOTTOM, fill=tk.X)

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-n>", lambda e: self._handle(self.new_file))
        self.root.bind("<Control-o>", lambda e: self._handle(self.open_file))
        self.root.bind("<Control-s>", lambda e: self._handle(self.save_file))
        self.root.bind("<Control-S>", lambda e: self._handle(self.save_file_as))
        self.root.bind("<Control-z>", lambda e: self._handle(self.undo))
        self.root.bind("<Control-y>", lambda e: self._handle(self.redo))
        self.root.bind("<Control-f>", lambda e: self._handle(self.open_find_dialog))
        self.root.bind("<Control-h>", lambda e: self._handle(self.open_replace_dialog))

    def _handle(self, func):  # type: ignore[no-untyped-def]
        func()
        return "break"

    # ------------------------------------------------------------------
    # Sync between Text widget and EditorDocument
    # ------------------------------------------------------------------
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
        # Calculate flat index
        count = 0
        for i in range(1, line):
            count += int(self.text.index(f"{i}.end").split(".")[1]) + 1  # +1 for newline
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
        self.status_var.set(
            f"{name}{dirty}  |  Lines: {s.lines}  Words: {s.words}  "
            f"Chars: {s.characters}  Unique: {s.unique_words}  "
            f"Undo: {len(self.document.undo_stack)}  Redo: {len(self.document.redo_stack)}  "
            f"Snap: {snap_idx}/{snap_total}"
        )

    def _update_title(self) -> None:
        name = self.document.file_path.name if self.document.file_path else "Untitled"
        dirty = "*" if self.document.dirty else ""
        self.root.title(f"Smart Text Editor - {name}{dirty}")

    # ------------------------------------------------------------------
    # File actions
    # ------------------------------------------------------------------
    def new_file(self) -> None:
        if not self._confirm_discard():
            return
        self.document.new()
        self._set_text_widget("")

    def open_file(self) -> None:
        if not self._confirm_discard():
            return
        path = filedialog.askopenfilename(
            title="Open File",
            filetypes=[("Text Files", "*.txt"), ("Markdown", "*.md"), ("All Files", "*.*")],
        )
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
        path = filedialog.asksaveasfilename(
            title="Save As",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("Markdown", "*.md"), ("All Files", "*.*")],
        )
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

    # ------------------------------------------------------------------
    # Edit actions
    # ------------------------------------------------------------------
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

    # ------------------------------------------------------------------
    # Find / Replace
    # ------------------------------------------------------------------
    def open_find_dialog(self) -> None:
        pattern = simpledialog.askstring("Find", "Find text:", parent=self.root)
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
        dialog.title("Find and Replace")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        ttk.Label(dialog, text="Find:").grid(row=0, column=0, sticky=tk.W, padx=8, pady=6)
        find_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=find_var, width=36).grid(row=0, column=1, padx=8, pady=6)

        ttk.Label(dialog, text="Replace:").grid(row=1, column=0, sticky=tk.W, padx=8, pady=6)
        replace_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=replace_var, width=36).grid(row=1, column=1, padx=8, pady=6)

        case_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(dialog, text="Case sensitive", variable=case_var).grid(
            row=2, column=1, sticky=tk.W, padx=8, pady=4
        )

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

        btns = ttk.Frame(dialog)
        btns.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(btns, text="Replace", command=do_replace_one).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Replace All", command=do_replace_all).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Close", command=dialog.destroy).pack(side=tk.LEFT, padx=4)

    def _highlight_matches(self, pattern: str, matches: list[int]) -> None:
        self.text.tag_remove("match", "1.0", tk.END)
        self.text.tag_configure("match", background="#ffe58a")
        for start in matches:
            start_index = f"1.0+{start}c"
            end_index = f"1.0+{start + len(pattern)}c"
            self.text.tag_add("match", start_index, end_index)
        if matches:
            self.text.see(f"1.0+{matches[0]}c")

    # ------------------------------------------------------------------
    # View / Tools
    # ------------------------------------------------------------------
    def toggle_wrap(self) -> None:
        current = self.text.cget("wrap")
        self.text.configure(wrap=tk.NONE if current == tk.WORD else tk.WORD)

    def choose_font(self) -> None:
        families = sorted(set(tkfont.families()))
        family = simpledialog.askstring("Font family", "Font family:", initialvalue=self.text_font.actual("family"), parent=self.root)
        if not family:
            return
        if family not in families:
            # Allow it anyway; Tk may still handle it.
            pass
        size = simpledialog.askinteger("Font size", "Font size:", initialvalue=int(self.text_font.actual("size")), minvalue=8, maxvalue=48, parent=self.root)
        if not size:
            return
        self.text_font.configure(family=family, size=size)

    def show_frequency(self) -> None:
        stats = self.document.stats()
        top_words = self.document.frequency_map.top_words(10)
        lines = [
            "Document Statistics",
            "-------------------",
            f"Characters: {stats.characters}",
            f"Characters (no spaces): {stats.characters_no_spaces}",
            f"Words: {stats.words}",
            f"Unique words: {stats.unique_words}",
            f"Lines: {stats.lines}",
            "",
            "Top words (ranked via MaxHeap):",
        ]
        if top_words:
            for word, count in top_words:
                lines.append(f"  {word}: {count}")
        else:
            lines.append("  (none)")
        self._show_info_window("Word Frequency / Stats", "\n".join(lines))

    def show_autocomplete(self) -> None:
        prefix = simpledialog.askstring("Autocomplete", "Enter a prefix:", parent=self.root)
        if prefix is None:
            return
        suggestions = self.document.autocomplete(prefix.strip(), limit=10)
        if not suggestions:
            messagebox.showinfo("Autocomplete", f"No suggestions for '{prefix}'.")
            return
        messagebox.showinfo("Autocomplete", "Suggestions (Trie):\n\n" + "\n".join(suggestions))

    def show_clipboard_history(self) -> None:
        items = self.document.clipboard_items()
        if not items:
            messagebox.showinfo("Clipboard History", "Clipboard history is empty.")
            return
        lines = [f"{i + 1}. {item[:60]}{'...' if len(item) > 60 else ''}" for i, item in enumerate(items)]
        self._show_info_window("Clipboard History (Queue)", "\n".join(lines))

    def show_snapshots(self) -> None:
        snaps = self.document.snapshot_entries()
        if not snaps:
            self._show_info_window("Snapshot History (Doubly Linked List)", "(none)")
            return
        lines = ["Snapshot timeline (Doubly Linked List):", ""]
        for s in snaps:
            marker = " <CURRENT>" if s["is_current"] else ""
            lines.append(
                f"{s['index']}. [{s['timestamp']}] {s['label']}  ({s['chars']} chars, {s['words']} words){marker}"
            )
        lines.append("")
        lines.append("Use Tools > Previous/Next Snapshot to navigate the timeline.")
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
        word = simpledialog.askstring("Word Line Index", "Enter a word to locate:", parent=self.root)
        if not word:
            return
        word = word.strip()
        lines = self.document.lines_for_word(word)
        if not lines:
            messagebox.showinfo("Word Line Index", f"'{word}' was not found in the inverted index.")
            return
        preview = ", ".join(str(n) for n in lines[:50])
        more = "" if len(lines) <= 50 else f" ... (+{len(lines) - 50} more)"
        messagebox.showinfo(
            "Word Line Index (Hash Map)",
            f"Word: {word.lower()}\nAppears on line(s): {preview}{more}\n\n"
            "This lookup uses the hash-map inverted index (word -> line numbers).",
        )

    def show_kmp_visualizer(self) -> None:
        """Show a step-by-step KMP explanation for a pattern and the current document."""
        pattern = simpledialog.askstring("KMP Visualizer", "Enter pattern to analyze:", parent=self.root)
        if not pattern:
            return

        from datastructureprojecttheory.algorithms.search import explain_kmp, kmp_search_trace

        text_content = self.document.text
        matches, trace = kmp_search_trace(text_content, pattern, case_sensitive=False)

        lines = []
        lines.append(explain_kmp(pattern, case_sensitive=False))
        lines.append("")
        lines.append("3) Live search on current document")
        lines.append("-" * 52)
        lines.append(f"Text length: {len(text_content)} characters")
        lines.append(f"Pattern length: {len(pattern)}")
        lines.append(f"Matches found: {len(matches)}")
        lines.append(f"Match indices: {matches if matches else '[]'}")
        lines.append("")

        if not text_content:
            lines.append("Document is empty. Type some text to see live matching steps.")
        else:
            preview = text_content.replace('\n', '\\n')
            if len(preview) > 120:
                preview = preview[:120] + '...'
            lines.append(f"Text preview: {preview}")
            lines.append("")
            lines.append("Trace (key steps):")
            max_steps = 80
            shown = trace[:max_steps]
            for i, step in enumerate(shown, start=1):
                lines.append(
                    f"{i:>2}. i={step.index:<3} j={step.j:<3} "
                    f"text='{step.text_char}' pattern='{step.pattern_char}' "
                    f"[{step.action}] {step.note}"
                )
            if len(trace) > max_steps:
                lines.append(f"... ({len(trace) - max_steps} more steps omitted)")
            if not trace:
                lines.append("(No comparison steps: pattern may be longer than text.)")

        self._show_info_window("KMP Algorithm Visualizer", "\n".join(lines))

        if matches:
            self._highlight_matches(pattern, matches)

    def show_about(self) -> None:
        messagebox.showinfo(
            "About Smart Text Editor",
            "Smart Text Editor\n\n"
            "A data-structures-powered text editor built with Python and Tkinter.\n\n"
            "Data structures used:\n"
            "- Stack: undo/redo\n"
            "- Queue: clipboard history\n"
            "- Doubly linked list: snapshot timeline navigation\n"
            "- Hash map: word/character frequency + inverted word index\n"
            "- Max heap: top-k word ranking\n"
            "- Trie: prefix suggestions\n"
            "- KMP: find/replace search\n\n"
            "Tip: Use Tools > KMP Algorithm Visualizer to see how KMP works.",
        )

    def _show_info_window(self, title: str, content: str) -> None:
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.geometry("700x480")
        text = tk.Text(win, wrap=tk.WORD, padx=8, pady=8)
        text.insert("1.0", content)
        text.configure(state=tk.DISABLED)
        text.pack(fill=tk.BOTH, expand=True)
        ttk.Button(win, text="Close", command=win.destroy).pack(pady=6)


def run() -> None:
    """Launch the Smart Text Editor application."""
    root = tk.Tk()
    # Use a ttk theme when available for a cleaner look.
    try:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")
    except tk.TclError:
        pass
    app = SmartTextEditorApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_exit)
    root.mainloop()
