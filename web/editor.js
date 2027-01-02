const PY_KEYWORDS = new Set([
  "False", "None", "True", "and", "as", "assert", "async", "await", "break",
  "class", "continue", "def", "del", "elif", "else", "except", "finally",
  "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal",
  "not", "or", "pass", "raise", "return", "try", "while", "with", "yield",
]);

const PY_BUILTINS = new Set([
  "abs", "all", "any", "bool", "dict", "enumerate", "filter", "float", "int",
  "isinstance", "len", "list", "map", "max", "min", "open", "ord", "chr",
  "print", "range", "reversed", "round", "set", "sorted", "str", "sum",
  "tuple", "type", "zip", "ValueError", "KeyError", "IndexError", "TypeError",
  "RuntimeError", "NotImplementedError", "StopIteration",
]);

const SQL_KEYWORDS = new Set([
  "SELECT", "FROM", "WHERE", "JOIN", "INNER", "LEFT", "RIGHT", "FULL", "OUTER",
  "CROSS", "ON", "AS", "GROUP", "BY", "HAVING", "ORDER", "ASC", "DESC", "LIMIT",
  "OFFSET", "UNION", "ALL", "DISTINCT", "WITH", "AND", "OR", "NOT", "IN", "IS",
  "NULL", "LIKE", "BETWEEN", "CASE", "WHEN", "THEN", "ELSE", "END", "EXISTS",
  "OVER", "PARTITION", "ROWS", "RANGE", "CREATE", "TABLE", "INSERT", "INTO",
  "VALUES", "UPDATE", "SET", "DELETE", "EXPLAIN", "QUERY", "PLAN", "PRIMARY",
  "KEY", "FOREIGN", "REFERENCES", "INTEGER", "TEXT", "REAL", "BLOB",
]);

const SQL_BUILTINS = new Set([
  "COUNT", "SUM", "AVG", "MIN", "MAX", "COALESCE", "ROUND", "LOWER", "UPPER",
  "LENGTH", "SUBSTR", "ABS", "IFNULL", "NULLIF", "ROW_NUMBER", "RANK",
  "DENSE_RANK", "LAG", "LEAD", "GROUP_CONCAT",
]);

const PAIRS = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"};
const CLOSERS = new Set([")", "]", "}", '"', "'"]);

function tokenizePythonLine(line) {
  const tokens = [];
  let i = 0;
  const n = line.length;
  while (i < n) {
    const ch = line[i];
    if (ch === "#") {
      tokens.push(["tok-com", line.slice(i)]);
      break;
    }
    if (ch === '"' || ch === "'") {
      const triple = line.slice(i, i + 3);
      if (triple === '"""' || triple === "'''") {
        let end = line.indexOf(triple, i + 3);
        end = end === -1 ? n : end + 3;
        tokens.push(["tok-str", line.slice(i, end)]);
        i = end;
        continue;
      }
      let j = i + 1;
      while (j < n) {
        if (line[j] === "\\") { j += 2; continue; }
        if (line[j] === ch) { j += 1; break; }
        j += 1;
      }
      tokens.push(["tok-str", line.slice(i, j)]);
      i = j;
      continue;
    }
    if ((ch === "f" || ch === "r" || ch === "b" || ch === "F" || ch === "R" || ch === "B")
      && (line[i + 1] === '"' || line[i + 1] === "'")) {
      const quote = line[i + 1];
      let j = i + 2;
      while (j < n) {
        if (line[j] === "\\") { j += 2; continue; }
        if (line[j] === quote) { j += 1; break; }
        j += 1;
      }
      tokens.push(["tok-str", line.slice(i, j)]);
      i = j;
      continue;
    }
    if (ch >= "0" && ch <= "9") {
      let j = i + 1;
      while (j < n && /[0-9_a-fA-FxXoObB.]/.test(line[j])) j += 1;
      tokens.push(["tok-num", line.slice(i, j)]);
      i = j;
      continue;
    }
    if (ch === "@" && (i === 0 || /^\s+$/.test(line.slice(0, i)))) {
      let j = i + 1;
      while (j < n && /[A-Za-z0-9_.]/.test(line[j])) j += 1;
      tokens.push(["tok-fn", line.slice(i, j)]);
      i = j;
      continue;
    }
    if (/[A-Za-z_]/.test(ch)) {
      let j = i + 1;
      while (j < n && /[A-Za-z0-9_]/.test(line[j])) j += 1;
      const word = line.slice(i, j);
      if (PY_KEYWORDS.has(word)) tokens.push(["tok-kw", word]);
      else if (PY_BUILTINS.has(word)) tokens.push(["tok-bi", word]);
      else if (tokens.length >= 2 && tokens[tokens.length - 1][1] === " " && tokens[tokens.length - 2][1] === "def") {
        tokens.push(["tok-fn", word]);
      } else if (tokens.length >= 2 && tokens[tokens.length - 1][1] === " " && tokens[tokens.length - 2][1] === "class") {
        tokens.push(["tok-fn", word]);
      } else if (line[j] === "(") tokens.push(["tok-fn", word]);
      else tokens.push(["", word]);
      i = j;
      continue;
    }
    if ("=+-*/%<>!&|^~:".includes(ch)) {
      tokens.push(["tok-op", ch]);
      i += 1;
      continue;
    }
    tokens.push(["", ch]);
    i += 1;
  }
  return tokens;
}

function tokenizeSqlLine(line) {
  const tokens = [];
  let i = 0;
  const n = line.length;
  while (i < n) {
    const ch = line[i];
    if (ch === "-" && line[i + 1] === "-") {
      tokens.push(["tok-com", line.slice(i)]);
      break;
    }
    if (ch === "'" || ch === '"') {
      let j = i + 1;
      while (j < n) {
        if (line[j] === ch && line[j + 1] === ch) { j += 2; continue; }
        if (line[j] === ch) { j += 1; break; }
        j += 1;
      }
      tokens.push(["tok-str", line.slice(i, j)]);
      i = j;
      continue;
    }
    if (ch >= "0" && ch <= "9") {
      let j = i + 1;
      while (j < n && /[0-9.]/.test(line[j])) j += 1;
      tokens.push(["tok-num", line.slice(i, j)]);
      i = j;
      continue;
    }
    if (/[A-Za-z_]/.test(ch)) {
      let j = i + 1;
      while (j < n && /[A-Za-z0-9_]/.test(line[j])) j += 1;
      const word = line.slice(i, j);
      const upper = word.toUpperCase();
      if (SQL_KEYWORDS.has(upper)) tokens.push(["tok-kw", word]);
      else if (SQL_BUILTINS.has(upper)) tokens.push(["tok-bi", word]);
      else if (line[j] === "(") tokens.push(["tok-fn", word]);
      else tokens.push(["", word]);
      i = j;
      continue;
    }
    if ("=<>!+-*/%|,".includes(ch)) {
      tokens.push(["tok-op", ch]);
      i += 1;
      continue;
    }
    tokens.push(["", ch]);
    i += 1;
  }
  return tokens;
}

export function highlightTokens(source, lang = "python") {
  const tokenizer = lang === "sql" ? tokenizeSqlLine : tokenizePythonLine;
  return (source ?? "").replace(/\r\n/g, "\n").split("\n").map((line) => tokenizer(line));
}

function getCursorPos(area) {
  const pos = typeof area.selectionStart === "number" ? area.selectionStart : area.value.length;
  const before = area.value.slice(0, pos);
  const lines = before.split("\n");
  return {line: lines.length, col: lines[lines.length - 1].length + 1};
}

function getSelectedLineBounds(value, start, end) {
  const lineStart = value.lastIndexOf("\n", Math.max(0, start - 1)) + 1;
  const adjustedEnd = end > start && value[end - 1] === "\n" ? end - 1 : end;
  const nextNl = value.indexOf("\n", adjustedEnd);
  const lineEnd = nextNl === -1 ? value.length : nextNl;
  return {lineStart, lineEnd};
}

function emitInput(area) {
  if (typeof Event === "function" && typeof area.dispatchEvent === "function") {
    area.dispatchEvent(new Event("input", {bubbles: true}));
  }
}

export function insertSnippetInto(area, text, cursorOffset = text.length) {
  const start = typeof area.selectionStart === "number" ? area.selectionStart : area.value.length;
  const end = typeof area.selectionEnd === "number" ? area.selectionEnd : start;
  area.value = area.value.slice(0, start) + text + area.value.slice(end);
  const pos = start + cursorOffset;
  if (typeof area.setSelectionRange === "function") area.setSelectionRange(pos, pos);
  area.focus?.();
  emitInput(area);
}

export function buildCodeToolbar(area, node, button, lang = "python") {
  const bar = node("div", undefined, "code-toolbar");
  bar.setAttribute("role", "toolbar");
  bar.setAttribute("aria-label", "コード入力補助");
  const keys = lang === "sql"
    ? [["Tab", "    ", 4], ["()", "()", 1], ["'", "''", 1], ["=", " = ", 3], [",", ", ", 2], [";", ";", 1], ["*", "*", 1]]
    : [["Tab", "    ", 4], [":", ":", 1], ["()", "()", 1], ["[]", "[]", 1], ["{}", "{}", 1], ['""', '""', 1], ["=", " = ", 3], ["_", "_", 1], ["->", " -> ", 4]];
  for (const [label, snippet, offset] of keys) {
    bar.append(button(label, () => insertSnippetInto(area, snippet, offset), "code-key"));
  }
  return bar;
}

export function handleEditorKeydown(event, area, {lang = "python", onRun, onTest, onChange} = {}) {
  const key = event.key;
  const mod = Boolean(event.metaKey || event.ctrlKey);
  const value = area.value ?? "";
  const start = typeof area.selectionStart === "number" ? area.selectionStart : value.length;
  const end = typeof area.selectionEnd === "number" ? area.selectionEnd : start;

  if (mod && key === "Enter") {
    event.preventDefault();
    if (event.shiftKey && onTest) onTest();
    else if (onRun) onRun();
    return true;
  }

  // Toggle line comment (Cmd+/ or Ctrl+/)
  if (mod && (key === "/" || event.code === "Slash")) {
    event.preventDefault();
    const prefix = lang === "sql" ? "-- " : "# ";
    const bare = lang === "sql" ? "--" : "#";
    const {lineStart, lineEnd} = getSelectedLineBounds(value, start, end);
    const lines = value.slice(lineStart, lineEnd).split("\n");
    const nonEmpty = lines.filter((l) => l.trim().length > 0);
    const shouldUncomment = nonEmpty.length > 0 && nonEmpty.every((l) => l.trimStart().startsWith(bare));
    const updated = lines.map((line) => {
      if (!line.trim()) return line;
      if (shouldUncomment) {
        const ws = line.match(/^ */)?.[0] ?? "";
        const rest = line.slice(ws.length);
        if (rest.startsWith(prefix)) return ws + rest.slice(prefix.length);
        if (rest.startsWith(bare)) return ws + rest.slice(bare.length);
        return line;
      }
      const ws = line.match(/^ */)?.[0] ?? "";
      return ws + prefix + line.slice(ws.length);
    }).join("\n");
    area.value = value.slice(0, lineStart) + updated + value.slice(lineEnd);
    area.setSelectionRange?.(lineStart, lineStart + updated.length);
    onChange?.();
    return true;
  }

  // Duplicate current line (Cmd+D or Ctrl+D)
  if (mod && !event.shiftKey && key?.toLowerCase() === "d") {
    event.preventDefault();
    const {lineStart, lineEnd} = getSelectedLineBounds(value, start, end);
    const block = value.slice(lineStart, lineEnd);
    area.value = value.slice(0, lineEnd) + "\n" + block + value.slice(lineEnd);
    const shift = block.length + 1;
    area.setSelectionRange?.(start + shift, end + shift);
    onChange?.();
    return true;
  }

  // Move line up / down (Alt+ArrowUp / Alt+ArrowDown)
  if (event.altKey && !mod && (key === "ArrowUp" || key === "ArrowDown")) {
    event.preventDefault();
    const {lineStart, lineEnd} = getSelectedLineBounds(value, start, end);
    if (key === "ArrowUp" && lineStart > 0) {
      const prevStart = value.lastIndexOf("\n", Math.max(0, lineStart - 2)) + 1;
      const prevLine = value.slice(prevStart, lineStart - 1);
      const curBlock = value.slice(lineStart, lineEnd);
      area.value = value.slice(0, prevStart) + curBlock + "\n" + prevLine + value.slice(lineEnd);
      const delta = -(prevLine.length + 1);
      area.setSelectionRange?.(start + delta, end + delta);
      onChange?.();
      return true;
    }
    if (key === "ArrowDown" && lineEnd < value.length) {
      const nextEndIdx = value.indexOf("\n", lineEnd + 1);
      const nextEnd = nextEndIdx === -1 ? value.length : nextEndIdx;
      const nextLine = value.slice(lineEnd + 1, nextEnd);
      const curBlock = value.slice(lineStart, lineEnd);
      area.value = value.slice(0, lineStart) + nextLine + "\n" + curBlock + value.slice(nextEnd);
      const delta = nextLine.length + 1;
      area.setSelectionRange?.(start + delta, end + delta);
      onChange?.();
      return true;
    }
    return false;
  }

  // Tab / Shift+Tab (single cursor and multi-line)
  if (key === "Tab") {
    event.preventDefault();
    if (event.shiftKey || (end > start && value.slice(start, end).includes("\n"))) {
      const {lineStart, lineEnd} = getSelectedLineBounds(value, start, end);
      const lines = value.slice(lineStart, lineEnd).split("\n");
      let firstDelta = 0;
      let totalDelta = 0;
      const out = lines.map((line, idx) => {
        if (event.shiftKey) {
          const remove = Math.min(4, line.match(/^ */)?.[0].length ?? 0);
          if (idx === 0) firstDelta = -remove;
          totalDelta -= remove;
          return line.slice(remove);
        }
        if (idx === 0) firstDelta = 4;
        totalDelta += 4;
        return "    " + line;
      }).join("\n");
      area.value = value.slice(0, lineStart) + out + value.slice(lineEnd);
      const ns = Math.max(lineStart, start + firstDelta);
      const ne = Math.max(ns, end + totalDelta);
      area.setSelectionRange?.(ns, ne);
      onChange?.();
    } else {
      insertSnippetInto(area, "    ", 4);
      onChange?.();
    }
    return true;
  }

  // Smart auto-indent on Enter
  if (key === "Enter" && !mod && !event.altKey) {
    const lineStart = value.lastIndexOf("\n", Math.max(0, start - 1)) + 1;
    const before = value.slice(lineStart, start);
    const indent = before.match(/^ */)?.[0] ?? "";
    const extra = lang === "python" && before.trimEnd().endsWith(":") ? "    " : "";
    if (indent || extra) {
      event.preventDefault();
      const insert = `\n${indent}${extra}`;
      area.value = value.slice(0, start) + insert + value.slice(end);
      const pos = start + insert.length;
      area.setSelectionRange?.(pos, pos);
      onChange?.();
      return true;
    }
    return false;
  }

  // Skip over closing delimiter / quote
  if (!mod && !event.altKey && start === end && CLOSERS.has(key) && value[start] === key) {
    event.preventDefault();
    area.setSelectionRange?.(start + 1, start + 1);
    onChange?.();
    return true;
  }

  // Auto-pair brackets & quotes (wraps selection if non-empty)
  if (!mod && !event.altKey && Object.hasOwn(PAIRS, key)) {
    const close = PAIRS[key];
    const selected = value.slice(start, end);
    if (selected.length > 0 || !/[A-Za-z0-9_]/.test(value[start] ?? "")) {
      event.preventDefault();
      area.value = value.slice(0, start) + key + selected + close + value.slice(end);
      if (selected.length > 0) {
        area.setSelectionRange?.(start + 1, end + 1);
      } else {
        area.setSelectionRange?.(start + 1, start + 1);
      }
      onChange?.();
      return true;
    }
  }

  // Backspace deletes empty matched pair
  if (!mod && !event.altKey && key === "Backspace" && start === end && start > 0) {
    const prev = value[start - 1];
    const next = value[start];
    if (Object.hasOwn(PAIRS, prev) && PAIRS[prev] === next) {
      event.preventDefault();
      area.value = value.slice(0, start - 1) + value.slice(start + 1);
      area.setSelectionRange?.(start - 1, start - 1);
      onChange?.();
      return true;
    }
  }

  return false;
}

export function createCodeEditor({
  label,
  value = "",
  rows = 12,
  lang = "python",
  node,
  button,
  onRun,
  onTest,
  onChange,
  onCopy,
}) {
  const box = node("div", undefined, "code-editor-wrap");
  const head = node("div", undefined, "ide-editor-head");
  const langTag = node("span", lang === "sql" ? "SQL" : "PY", "lang-pill");
  const labelWrap = node("span", undefined, "editor-label");
  labelWrap.append(langTag, document.createTextNode(` ${label}`));
  head.append(labelWrap);

  const area = node("textarea", undefined, "editor code-input");
  area.rows = rows;
  area.spellcheck = false;
  area.autocomplete = "off";
  area.setAttribute("autocapitalize", "off");
  area.setAttribute("autocorrect", "off");
  area.setAttribute("data-gramm", "false");
  area.setAttribute("data-gramm_editor", "false");
  area.setAttribute("data-enable-grammarly", "false");
  area.setAttribute("aria-label", label);
  area.value = value;

  const gutter = node("div", undefined, "line-numbers");
  gutter.setAttribute("aria-hidden", "true");
  const hlPre = node("pre", undefined, "code-hl");
  hlPre.setAttribute("aria-hidden", "true");
  const hlCode = node("code");
  hlPre.append(hlCode);

  const statusBar = node("div", undefined, "editor-statusbar");
  const cursorInfo = node("span", "Ln 1, Col 1", "editor-cursor");
  const modeInfo = node(
    "span",
    `${lang === "sql" ? "SQLite" : "Python 3"} · 4 spaces · ⌘/ コメント · ⌘Enter 実行`,
    "editor-mode",
  );
  statusBar.append(cursorInfo, modeInfo);

  function renderHighlight() {
    const src = area.value ?? "";
    const lineTokens = highlightTokens(src, lang);
    const {line: curLine, col: curCol} = getCursorPos(area);
    cursorInfo.textContent = `Ln ${curLine}, Col ${curCol}`;

    // Build highlighted lines with safe DOM nodes
    const fragLines = [];
    for (const tokens of lineTokens) {
      const lineSpan = node("span", undefined, "hl-line");
      if (!tokens.length) {
        lineSpan.append(document.createTextNode(" "));
      } else {
        for (const [cls, text] of tokens) {
          if (cls) lineSpan.append(node("span", text, cls));
          else lineSpan.append(document.createTextNode(text));
        }
      }
      fragLines.push(lineSpan, document.createTextNode("\n"));
    }
    hlCode.replaceChildren(...fragLines);

    // Sync line-number gutter with active line highlight
    const count = Math.max(rows, lineTokens.length);
    const numNodes = [];
    for (let i = 1; i <= count; i += 1) {
      numNodes.push(node("span", String(i), i === curLine ? "ln active" : "ln"));
    }
    gutter.replaceChildren(...numNodes);
  }

  function syncScroll() {
    gutter.scrollTop = area.scrollTop ?? 0;
    hlPre.scrollTop = area.scrollTop ?? 0;
    hlPre.scrollLeft = area.scrollLeft ?? 0;
  }

  const sync = () => {
    renderHighlight();
    syncScroll();
  };

  area.addEventListener("input", () => {
    sync();
    onChange?.(area.value);
  });
  area.addEventListener("click", renderHighlight);
  area.addEventListener("keyup", renderHighlight);
  area.addEventListener("scroll", syncScroll);
  area.addEventListener("keydown", (event) => {
    const handled = handleEditorKeydown(event, area, {
      lang,
      onRun,
      onTest,
      onChange: () => {
        sync();
        onChange?.(area.value);
      },
    });
    if (!handled) renderHighlight();
  });

  const copyBtn = button("📋 コピー", () => {
    if (typeof navigator !== "undefined" && navigator.clipboard?.writeText) {
      navigator.clipboard.writeText(area.value).then(() => onCopy?.("コードをコピーしました")).catch(() => {});
    } else {
      onCopy?.("コードをコピーしました");
    }
  }, "filter-btn copy-btn");
  copyBtn.setAttribute("title", "コードをクリップボードへコピー");
  head.append(copyBtn);

  const stage = node("div", undefined, "code-stage");
  stage.append(hlPre, area);
  const shell = node("div", undefined, "editor-shell");
  shell.append(gutter, stage);

  sync();
  box.append(head, buildCodeToolbar(area, node, button, lang), shell, statusBar);
  return [box, area, head, sync, statusBar];
}
