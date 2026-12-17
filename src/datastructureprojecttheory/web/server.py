"""Browser-based UI for the Smart Text Editor.

Uses only the Python standard library: a small threaded HTTP server serves a
modern HTML/CSS/JavaScript frontend and exposes the existing ``EditorDocument``
through a JSON API. No third-party packages are required.
"""

from __future__ import annotations

import json
import mimetypes
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from datastructureprojecttheory.algorithms.search import (
    explain_kmp,
    kmp_search_trace,
)
from datastructureprojecttheory.editor.document import EditorDocument

GITHUB_URL = "https://github.com/SaadRiaz99/DataStrucuture-Theory-porject.git"
STUDENT_NAME = "Saad Bin Riaz"
STUDENT_ID = "____________________"
INSTRUCTOR_NAME = "____________________"

STATIC_DIR = Path(__file__).with_name("static")
BASE_DIR = Path.cwd()

# One shared document model for the running web session.
DOCUMENT = EditorDocument()


class EditorRequestHandler(BaseHTTPRequestHandler):
    """Serves static assets and JSON API endpoints for the browser UI."""

    server_version = "SmartTextEditor/1.0"

    def log_message(self, fmt: str, *args: object) -> None:
        """Keep the terminal quiet by suppressing default request logs."""
        return

    # ------------------------------------------------------------------
    # Response helpers
    # ------------------------------------------------------------------
    def _send_bytes(self, body: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, payload: dict[str, object], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(body, "application/json; charset=utf-8", status)

    def _read_json(self) -> dict[str, object]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return {}
        if length <= 0:
            return {}
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {}
        return data if isinstance(data, dict) else {}

    @staticmethod
    def _state() -> dict[str, object]:
        doc = DOCUMENT
        stats = doc.stats()
        return {
            "text": doc.text,
            "fileName": doc.file_path.name if doc.file_path else "Untitled",
            "filePath": str(doc.file_path) if doc.file_path else "",
            "dirty": doc.dirty,
            "canUndo": doc.can_undo(),
            "canRedo": doc.can_redo(),
            "undoCount": len(doc.undo_stack),
            "redoCount": len(doc.redo_stack),
            "stats": stats.as_dict(),
            "topWords": doc.frequency_map.top_words(8),
            "snapshots": doc.snapshot_entries(),
            "canSnapshotPrev": doc.can_snapshot_prev(),
            "canSnapshotNext": doc.can_snapshot_next(),
            "clipboardCount": len(doc.clipboard_items()),
            "githubUrl": GITHUB_URL,
            "student": {
                "name": STUDENT_NAME,
                "id": STUDENT_ID,
                "instructor": INSTRUCTOR_NAME,
            },
        }

    @staticmethod
    def _resolve_project_path(raw: str) -> Path:
        candidate = Path(raw).expanduser()
        if not candidate.is_absolute():
            candidate = BASE_DIR / candidate
        candidate = candidate.resolve()
        try:
            candidate.relative_to(BASE_DIR.resolve())
        except ValueError as exc:
            raise ValueError("Only files inside the project folder are allowed") from exc
        return candidate

    # ------------------------------------------------------------------
    # Routing
    # ------------------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/state":
            self._send_json(self._state())
            return
        if path == "/api/clipboard":
            self._send_json({"items": DOCUMENT.clipboard_items()})
            return
        if path == "/api/download":
            body = DOCUMENT.text.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="smart-text-editor.txt"')
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/kmp":
            query = parse_qs(parsed.query)
            pattern = query.get("pattern", [""])[0]
            case_sensitive = query.get("caseSensitive", ["false"])[0].lower() == "true"
            if not pattern:
                self._send_json({"ok": False, "error": "Pattern is required."}, 400)
                return
            matches, trace = kmp_search_trace(DOCUMENT.text, pattern, case_sensitive=case_sensitive)
            self._send_json(
                {
                    "ok": True,
                    "pattern": pattern,
                    "explanation": explain_kmp(pattern, case_sensitive=case_sensitive),
                    "matches": matches,
                    "trace": [
                        {
                            "index": step.index,
                            "j": step.j,
                            "textChar": step.text_char,
                            "patternChar": step.pattern_char,
                            "action": step.action,
                            "note": step.note,
                        }
                        for step in trace[:120]
                    ],
                    "traceTotal": len(trace),
                }
            )
            return

        self._serve_static(path)

    def do_POST(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler API
        path = urlparse(self.path).path
        data = self._read_json()

        try:
            if path == "/api/text":
                DOCUMENT.set_text(str(data.get("text", "")), cursor_index=data.get("cursor"))
            elif path == "/api/undo":
                DOCUMENT.undo()
            elif path == "/api/redo":
                DOCUMENT.redo()
            elif path == "/api/new":
                DOCUMENT.new()
            elif path == "/api/open":
                DOCUMENT.load_from_file(self._resolve_project_path(str(data.get("path", ""))))
            elif path == "/api/save":
                raw = str(data.get("path", "")).strip()
                DOCUMENT.save_to_file(self._resolve_project_path(raw) if raw else None)
            elif path == "/api/snapshot":
                DOCUMENT.save_snapshot(str(data.get("label", "Manual snapshot")))
            elif path == "/api/snapshot/prev":
                DOCUMENT.go_to_previous_snapshot()
            elif path == "/api/snapshot/next":
                DOCUMENT.go_to_next_snapshot()
            elif path == "/api/snapshot/latest":
                DOCUMENT.go_to_latest_snapshot()
            elif path == "/api/clipboard":
                DOCUMENT.copy_to_clipboard(str(data.get("text", "")))
            elif path == "/api/find":
                pattern = str(data.get("pattern", ""))
                if not pattern:
                    self._send_json({"ok": False, "error": "Pattern is required."}, 400)
                    return
                matches = DOCUMENT.find(pattern, case_sensitive=bool(data.get("caseSensitive", False)))
                self._send_json({"ok": True, "pattern": pattern, "matches": matches, "state": self._state()})
                return
            elif path == "/api/replace":
                pattern = str(data.get("pattern", ""))
                if not pattern:
                    self._send_json({"ok": False, "error": "Pattern is required."}, 400)
                    return
                raw_count = data.get("count", "all")
                count = None if raw_count in (None, "all", -1) else int(raw_count)
                changed = DOCUMENT.replace(
                    pattern,
                    str(data.get("replacement", "")),
                    case_sensitive=bool(data.get("caseSensitive", False)),
                    count=count,
                )
                self._send_json({"ok": True, "changed": changed, "state": self._state()})
                return
            elif path == "/api/autocomplete":
                suggestions = DOCUMENT.autocomplete(
                    str(data.get("prefix", "")), limit=int(data.get("limit", 10))
                )
                self._send_json({"ok": True, "suggestions": suggestions})
                return
            elif path == "/api/word-index":
                word = str(data.get("word", "")).strip()
                self._send_json({"ok": True, "word": word, "lines": DOCUMENT.lines_for_word(word)})
                return
            else:
                self._send_json({"ok": False, "error": "Unknown endpoint"}, 404)
                return
        except (OSError, ValueError, TypeError) as exc:
            self._send_json({"ok": False, "error": str(exc)}, 400)
            return

        self._send_json({"ok": True, "state": self._state()})

    def _serve_static(self, path: str) -> None:
        relative = path.lstrip("/") or "index.html"
        candidate = (STATIC_DIR / relative).resolve()
        try:
            candidate.relative_to(STATIC_DIR.resolve())
        except ValueError:
            self._send_bytes(b"Not found", "text/plain; charset=utf-8", 404)
            return
        if not candidate.is_file():
            self._send_bytes(b"Not found", "text/plain; charset=utf-8", 404)
            return
        content_type = mimetypes.guess_type(str(candidate))[0] or "application/octet-stream"
        self._send_bytes(candidate.read_bytes(), content_type)


def run(*, host: str = "127.0.0.1", port: int = 0, open_browser: bool = True) -> None:
    """Start the web UI, print its URL, and open it in the default browser."""
    global BASE_DIR
    BASE_DIR = Path.cwd()

    server = ThreadingHTTPServer((host, port), EditorRequestHandler)
    actual_port = server.server_address[1]
    url = f"http://{host}:{actual_port}/"
    print(f"Smart Text Editor is running at: {url}")
    print("Press Ctrl+C to stop the server.")

    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
