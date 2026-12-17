/* Smart Text Editor - browser UI client */

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => Array.from(document.querySelectorAll(selector));

const editor = $("#editor");
let state = null;
let syncTimer = null;

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function toast(message) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = message;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 2600);
}

async function api(path, payload = null) {
  const options = payload === null
    ? {}
    : {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      };
  const response = await fetch(path, options);
  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error("Server returned an invalid response.");
  }
  if (!response.ok || data.ok === false) {
    throw new Error(data.error || "Request failed.");
  }
  return data;
}

function applyResult(result, message) {
  if (result && result.state) {
    state = result.state;
    renderState(editor.value === state.text);
  } else {
    state = result;
    renderState();
  }
  if (message) toast(message);
}

function renderState(syncEditor = true) {
  if (!state) return;
  if (syncEditor && editor.value !== state.text) editor.value = state.text;

  const stats = state.stats;
  $("#filePill").textContent = state.fileName;
  $("#dirtyPill").textContent = state.dirty ? "Unsaved changes" : "Saved";
  $("#dirtyPill").classList.toggle("dirty", Boolean(state.dirty));

  $("#statWords").textContent = stats.words;
  $("#statChars").textContent = stats.characters;
  $("#statLines").textContent = stats.lines;
  $("#statUnique").textContent = stats.unique_words;
  $("#statUndo").textContent = state.undoCount;
  $("#statRedo").textContent = state.redoCount;

  const topWords = $("#topWords");
  topWords.innerHTML = state.topWords.length
    ? state.topWords.map(([word, count]) => `<li><strong>${escapeHtml(word)}</strong> &mdash; ${count}</li>`).join("")
    : '<li class="empty">No words yet</li>';

  const snaps = $("#snapshotList");
  snaps.innerHTML = state.snapshots.length
    ? state.snapshots.map((s) => `
        <div class="snapshot-item ${s.is_current ? "current" : ""}">
          <strong>${s.index}. ${escapeHtml(s.label)}</strong>
          <span>${escapeHtml(s.timestamp)} &bull; ${s.chars} chars / ${s.words} words${s.is_current ? " &bull; current" : ""}</span>
        </div>`).join("")
    : '<div class="snapshot-item">No snapshots</div>';

  if (state.githubUrl) {
    $("#githubLink").href = state.githubUrl;
    $("#sideGithub").href = state.githubUrl;
  }

  const currentSnap = state.snapshots.findIndex((s) => s.is_current) + 1;
  $("#statusText").textContent =
    `${state.fileName}${state.dirty ? " *" : ""}  |  Words: ${stats.words}  |  ` +
    `Chars: ${stats.characters}  |  Snapshot: ${currentSnap}/${state.snapshots.length}`;

  updateCursorInfo();
}

function updateCursorInfo() {
  const caret = editor.selectionStart;
  const before = editor.value.slice(0, caret);
  const lines = before.split("\n");
  $("#cursorInfo").textContent = `Ln ${lines.length}, Col ${lines[lines.length - 1].length + 1}`;
  const selected = editor.value.slice(editor.selectionStart, editor.selectionEnd).length;
  $("#selectionInfo").textContent = `${selected} character${selected === 1 ? "" : "s"} selected`;
}

function scheduleSync() {
  clearTimeout(syncTimer);
  syncTimer = setTimeout(async () => {
    try {
      const result = await api("/api/text", { text: editor.value, cursor: editor.selectionStart });
      state = result.state;
      renderState(editor.value === state.text);
      if (editor.value !== state.text) scheduleSync();
    } catch (error) {
      toast(error.message);
    }
  }, 180);
}

/* ------------------------- Modal helpers ------------------------- */
function openModal(title, bodyHtml, actions) {
  $("#modalTitle").textContent = title;
  $("#modalBody").innerHTML = bodyHtml;
  const container = $("#modalActions");
  container.innerHTML = "";

  actions.forEach((action) => {
    const button = document.createElement("button");
    button.textContent = action.label;
    if (action.className) button.className = action.className;
    button.addEventListener("click", async () => {
      try {
        const keepOpen = await action.handler();
        if (!keepOpen) closeModal();
      } catch (error) {
        toast(error.message);
      }
    });
    container.appendChild(button);
  });

  $("#modalBackdrop").hidden = false;
  const firstInput = $("#modalBody input");
  if (firstInput) firstInput.focus();
}

function closeModal() {
  $("#modalBackdrop").hidden = true;
}

$("#modalClose").addEventListener("click", closeModal);
$("#modalBackdrop").addEventListener("click", (event) => {
  if (event.target.id === "modalBackdrop") closeModal();
});

/* ------------------------- Dialogs ------------------------- */
function openDialog() {
  openModal("Open Text File", `
    <p>Enter a path relative to the project folder (for example <code>notes.txt</code>).</p>
    <div class="field"><label>File path</label><input id="openPath" placeholder="notes.txt"></div>`, [
    { label: "Cancel", handler: () => true },
    {
      label: "Open",
      className: "primary",
      handler: async () => {
        const path = $("#openPath").value.trim();
        if (!path) throw new Error("Enter a file path.");
        applyResult(await api("/api/open", { path }), "File opened.");
        return false;
      },
    },
  ]);
}

function saveDialog() {
  const suggested = state?.filePath || "notes.txt";
  openModal("Save Text File", `
    <p>Enter a path inside the project folder. Leave the current path to overwrite.</p>
    <div class="field"><label>File path</label><input id="savePath" value="${escapeHtml(suggested)}"></div>`, [
    { label: "Cancel", handler: () => true },
    {
      label: "Save",
      className: "primary",
      handler: async () => {
        const path = $("#savePath").value.trim();
        applyResult(await api("/api/save", { path }), "File saved.");
        return false;
      },
    },
  ]);
}

function findDialog() {
  openModal("Find (KMP Search)", `
    <div class="field"><label>Pattern</label><input id="findPattern" placeholder="Text to find"></div>
    <label class="check"><input type="checkbox" id="findCase"> Case sensitive</label>
    <p id="findResult" style="margin-top:14px">Enter a pattern and click Find.</p>`, [
    { label: "Close", handler: () => true },
    {
      label: "Find",
      className: "primary",
      handler: async () => {
        const pattern = $("#findPattern").value;
        if (!pattern) throw new Error("Enter a pattern.");
        const result = await api("/api/find", {
          pattern,
          caseSensitive: $("#findCase").checked,
        });
        state = result.state;
        renderState(false);
        if (result.matches.length) {
          const start = result.matches[0];
          editor.focus();
          editor.setSelectionRange(start, start + pattern.length);
          $("#findResult").textContent = `${result.matches.length} match(es). First match selected at index ${start}.`;
        } else {
          $("#findResult").textContent = "No matches found.";
        }
        return true;
      },
    },
  ]);
}

function replaceDialog() {
  openModal("Replace (KMP)", `
    <div class="field"><label>Find</label><input id="repPattern" placeholder="Text to find"></div>
    <div class="field"><label>Replace with</label><input id="repText" placeholder="Replacement"></div>
    <div class="field">
      <label>Amount</label>
      <select id="repCount" style="padding:10px;border-radius:9px;border:1px solid #dbe4f0">
        <option value="all">Replace all</option>
        <option value="1">Replace first only</option>
      </select>
    </div>
    <label class="check"><input type="checkbox" id="repCase"> Case sensitive</label>
    <p id="repResult" style="margin-top:14px">KMP finds matches, then replacement is applied safely.</p>`, [
    { label: "Close", handler: () => true },
    {
      label: "Replace",
      className: "primary",
      handler: async () => {
        const pattern = $("#repPattern").value;
        if (!pattern) throw new Error("Enter a pattern.");
        const result = await api("/api/replace", {
          pattern,
          replacement: $("#repText").value,
          caseSensitive: $("#repCase").checked,
          count: $("#repCount").value,
        });
        applyResult(result, `Replaced ${result.changed} occurrence(s).`);
        $("#repResult").textContent = `Replaced ${result.changed} occurrence(s).`;
        return true;
      },
    },
  ]);
}

function autocompleteDialog() {
  openModal("Autocomplete (Trie)", `
    <div class="field"><label>Prefix</label><input id="prefixInput" placeholder="Type a prefix"></div>
    <div id="suggestions"></div>`, [
    { label: "Close", handler: () => true },
    {
      label: "Suggest",
      className: "primary",
      handler: async () => {
        const prefix = $("#prefixInput").value;
        const result = await api("/api/autocomplete", { prefix, limit: 12 });
        $("#suggestions").innerHTML = result.suggestions.length
          ? `<ul>${result.suggestions.map((word) => `<li>${escapeHtml(word)}</li>`).join("")}</ul>`
          : "<p>No suggestions found.</p>";
        return true;
      },
    },
  ]);
}

function wordIndexDialog() {
  openModal("Word Line Index (Hash Map)", `
    <div class="field"><label>Word</label><input id="wordInput" placeholder="Word to locate"></div>
    <div id="wordLines"></div>`, [
    { label: "Close", handler: () => true },
    {
      label: "Look up",
      className: "primary",
      handler: async () => {
        const word = $("#wordInput").value.trim();
        if (!word) throw new Error("Enter a word.");
        const result = await api("/api/word-index", { word });
        $("#wordLines").innerHTML = result.lines.length
          ? `<p>Found on line(s): <strong>${result.lines.join(", ")}</strong></p>`
          : `<p>'${escapeHtml(word)}' was not found in the inverted index.</p>`;
        return true;
      },
    },
  ]);
}

async function clipboardDialog() {
  const result = await api("/api/clipboard");
  const items = result.items;
  openModal("Clipboard History (Queue)", items.length
    ? `<ol>${items.map((item) => `<li>${escapeHtml(item.slice(0, 160))}${item.length > 160 ? "..." : ""}</li>`).join("")}</ol>`
    : "<p>Clipboard history is empty. Use browser copy/cut in the editor.</p>", [
    { label: "Close", handler: () => true },
  ]);
}

function kmpDialog() {
  openModal("KMP Algorithm Visualizer", `
    <div class="field"><label>Pattern</label><input id="kmpPattern" placeholder="Pattern to analyze"></div>
    <label class="check"><input type="checkbox" id="kmpCase"> Case sensitive</label>
    <div id="kmpOutput"></div>`, [
    { label: "Close", handler: () => true },
    {
      label: "Visualize",
      className: "primary",
      handler: async () => {
        const pattern = $("#kmpPattern").value;
        if (!pattern) throw new Error("Enter a pattern.");
        const params = new URLSearchParams({
          pattern,
          caseSensitive: String($("#kmpCase").checked),
        });
        const response = await fetch(`/api/kmp?${params}`);
        const result = await response.json();
        if (!response.ok || result.ok === false) throw new Error(result.error || "KMP request failed.");
        const traceRows = result.trace.slice(0, 60).map((step, index) =>
          `<tr><td>${index + 1}</td><td>${step.index}</td><td>${step.j}</td>` +
          `<td>${escapeHtml(step.textChar)}</td><td>${escapeHtml(step.patternChar)}</td>` +
          `<td>${escapeHtml(step.action)}</td><td>${escapeHtml(step.note)}</td></tr>`
        ).join("");
        $("#kmpOutput").innerHTML = `
          <p><strong>Matches:</strong> ${result.matches.length} at ${result.matches.length ? result.matches.join(", ") : "[]"}</p>
          <pre>${escapeHtml(result.explanation)}</pre>
          <h3>Trace</h3>
          <div style="max-height:260px;overflow:auto">
            <table style="width:100%;border-collapse:collapse;font-size:.76rem">
              <thead><tr><th>#</th><th>i</th><th>j</th><th>Text</th><th>Pattern</th><th>Action</th><th>Note</th></tr></thead>
              <tbody>${traceRows || "<tr><td colspan='7'>No comparison steps.</td></tr>"}</tbody>
            </table>
          </div>
          ${result.traceTotal > 60 ? `<p class="small">Showing 60 of ${result.traceTotal} steps.</p>` : ""}`;
        if (result.matches.length) {
          editor.focus();
          editor.setSelectionRange(result.matches[0], result.matches[0] + pattern.length);
        }
        return true;
      },
    },
  ]);
}

/* ------------------------- Actions ------------------------- */
const actions = {
  new: async () => {
    if (!confirm("Start a new document? Unsaved changes will be lost.")) return;
    applyResult(await api("/api/new"), "New document created.");
  },
  open: openDialog,
  save: saveDialog,
  download: () => window.open("/api/download", "_blank"),
  undo: async () => applyResult(await api("/api/undo")),
  redo: async () => applyResult(await api("/api/redo")),
  find: findDialog,
  replace: replaceDialog,
  autocomplete: autocompleteDialog,
  "word-index": wordIndexDialog,
  clipboard: clipboardDialog,
  kmp: kmpDialog,
  snapshot: async () => applyResult(await api("/api/snapshot", { label: "Manual snapshot" }), "Snapshot saved."),
  "snapshot-prev": async () => applyResult(await api("/api/snapshot/prev")),
  "snapshot-next": async () => applyResult(await api("/api/snapshot/next")),
};

$$("[data-action]").forEach((button) => {
  button.addEventListener("click", () => {
    const action = actions[button.dataset.action];
    if (action) action();
  });
});

/* ------------------------- Events ------------------------- */
editor.addEventListener("input", () => {
  updateCursorInfo();
  scheduleSync();
});
editor.addEventListener("keyup", updateCursorInfo);
editor.addEventListener("click", updateCursorInfo);
document.addEventListener("selectionchange", () => {
  if (document.activeElement === editor) updateCursorInfo();
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeModal();
  if (!(event.ctrlKey || event.metaKey)) return;
  const map = {
    n: "new",
    o: "open",
    s: "save",
    z: "undo",
    y: "redo",
    f: "find",
    h: "replace",
  };
  const key = event.key.toLowerCase();
  if (map[key]) {
    event.preventDefault();
    actions[map[key]]();
  }
});

/* ------------------------- Boot ------------------------- */
(async () => {
  try {
    state = await api("/api/state");
    renderState();
  } catch (error) {
    toast(error.message);
  }
})();
