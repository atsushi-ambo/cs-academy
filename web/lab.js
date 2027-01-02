const EVENT_LABELS = {
  call: "CALL",
  line: "LINE",
  return: "RETURN",
  exception: "ERROR",
};

export function renderTraceViewer(traceResult, source, deps) {
  const {node, button, codeBlock} = deps;
  const wrap = node("section", undefined, "trace-viewer");
  if (!traceResult || traceResult.status !== "passed") {
    const err = node("div", undefined, "result-banner failed");
    err.append(node("strong", traceResult?.error || "トレースを実行できませんでした。"));
    wrap.append(err);
    return wrap;
  }
  const steps = Array.isArray(traceResult.steps) ? traceResult.steps : [];
  if (!steps.length) {
    wrap.append(node("p", traceResult.error || "実行ステップがありません。", "meta"));
    return wrap;
  }

  let index = 0;
  let playTimer = null;
  const srcLines = (source ?? "").replace(/\r\n/g, "\n").split("\n");

  const stopPlay = () => {
    if (playTimer !== null && typeof clearInterval === "function") {
      clearInterval(playTimer);
      playTimer = null;
      autoBtn.textContent = "▶ 自動再生";
    }
  };

  const head = node("div", undefined, "trace-head");
  const counter = node("span", "", "meta");
  const timing = typeof traceResult.elapsed_ms === "number" ? ` · ${traceResult.elapsed_ms} ms` : "";
  const controls = node("div", undefined, "trace-controls");
  const firstBtn = button("⏮", () => { stopPlay(); index = 0; draw(); }, "button button-sm secondary");
  const prevBtn = button("← 前", () => { stopPlay(); if (index > 0) { index -= 1; draw(); } }, "button button-sm secondary");
  const autoBtn = button("▶ 自動再生", () => {
    if (playTimer !== null) {
      stopPlay();
      return;
    }
    if (index >= steps.length - 1) index = 0;
    autoBtn.textContent = "⏸ 停止";
    playTimer = setInterval(() => {
      if (!wrap.isConnected || index >= steps.length - 1) {
        stopPlay();
        return;
      }
      index += 1;
      draw();
    }, 550);
  }, "button button-sm secondary");
  const nextBtn = button("次 →", () => { stopPlay(); if (index < steps.length - 1) { index += 1; draw(); } }, "button button-sm");
  const lastBtn = button("⏭", () => { stopPlay(); index = steps.length - 1; draw(); }, "button button-sm secondary");
  controls.append(firstBtn, prevBtn, autoBtn, nextBtn, lastBtn);
  head.append(node("strong", "🔍 Python ステップ実行ビジュアライザ"), counter, controls);

  const grid = node("div", undefined, "trace-grid");
  const codeCol = node("div", undefined, "trace-code");
  const lineEls = srcLines.map((line, i) => {
    const row = node("div", undefined, "trace-line");
    row.append(node("span", String(i + 1), "trace-lineno"), node("code", line || " "));
    codeCol.append(row);
    return row;
  });

  const stateCol = node("div", undefined, "trace-state");
  const eventLine = node("div", undefined, "trace-event-line");
  const framesSlot = node("div", undefined, "trace-frames");
  const stdoutSlot = node("div");
  stateCol.append(eventLine, framesSlot, stdoutSlot);
  grid.append(codeCol, stateCol);

  const notes = [];
  if (traceResult.truncated) {
    notes.push(node("p", `先頭 ${steps.length} ステップのみ表示しています（上限）。`, "meta"));
  }
  if (traceResult.error) {
    const eb = node("div", undefined, "result-banner failed");
    eb.append(node("strong", `最終エラー: ${traceResult.error}`));
    notes.push(eb);
  }
  wrap.append(head, ...notes, grid);

  function draw() {
    const st = steps[index];
    counter.textContent = `ステップ ${index + 1} / ${steps.length}${timing}`;
    prevBtn.disabled = firstBtn.disabled = index === 0;
    nextBtn.disabled = lastBtn.disabled = index >= steps.length - 1;
    lineEls.forEach((el, i) => {
      el.className = i + 1 === st.line ? "trace-line active" : "trace-line";
    });
    const badgeText = EVENT_LABELS[st.event] ?? st.event;
    eventLine.replaceChildren(
      node("span", badgeText, `trace-badge event-${st.event}`),
      node("span", ` ${st.func} (line ${st.line})`, "meta"),
    );
    if (st.error) eventLine.append(node("span", ` · ${st.error}`, "trace-err"));

    // Detect object aliasing across all visible stack frames
    const idCounts = new Map();
    for (const frame of st.stack ?? []) {
      for (const v of frame.vars ?? []) {
        if (v.id !== null && v.id !== undefined) {
          idCounts.set(v.id, (idCounts.get(v.id) ?? 0) + 1);
        }
      }
    }

    const frameCards = (st.stack ?? []).map((frame, fIdx) => {
      const fCard = node("div", undefined, fIdx === st.stack.length - 1 ? "trace-frame current" : "trace-frame");
      fCard.append(node("div", `${frame.func === "<module>" ? "Global (module)" : `${frame.func}()`} · line ${frame.line}`, "trace-frame-head"));
      if (!frame.vars?.length) {
        fCard.append(node("span", "（ローカル変数なし）", "meta"));
      } else {
        const list = node("div", undefined, "trace-vars");
        for (const v of frame.vars) {
          const vRow = node("div", undefined, "trace-var");
          const nameCell = node("span", v.name, "trace-var-name");
          const valCell = node("code", v.value, "trace-var-val");
          const metaCell = node("span", v.type, "trace-var-type");
          vRow.append(nameCell, valCell, metaCell);
          if (v.id !== null && v.id !== undefined) {
            const shared = (idCounts.get(v.id) ?? 0) >= 2;
            const badge = node("span", shared ? `🔗 #${v.id} (alias)` : `#${v.id}`, shared ? "alias-badge shared" : "alias-badge");
            vRow.append(badge);
          }
          list.append(vRow);
        }
        fCard.append(list);
      }
      return fCard;
    });
    framesSlot.replaceChildren(...frameCards);

    if (st.stdout) {
      stdoutSlot.replaceChildren(node("p", "stdout", "meta"), codeBlock(st.stdout));
    } else {
      stdoutSlot.replaceChildren();
    }
  }
  draw();
  return wrap;
}

function renderSqlResultTables(res, deps) {
  const {node, codeBlock} = deps;
  const box = node("div", undefined, "sql-results");
  if (res.quest_feedback) {
    const qBanner = node("div", undefined, `result-banner ${res.quest_passed ? "passed" : "failed"}`);
    qBanner.append(node("strong", res.quest_feedback));
    box.append(qBanner);
  }
  if (res.status !== "passed") {
    const err = node("div", undefined, "result-banner failed");
    err.append(node("strong", res.error || "SQL 実行エラー"));
    box.append(err);
  }
  const timing = typeof res.elapsed_ms === "number" ? ` · ${res.elapsed_ms} ms` : "";
  for (const [idx, item] of (res.results ?? []).entries()) {
    const sec = node("div", undefined, "sql-result-block");
    if (item.columns?.length) {
      sec.append(node("p", `結果 #${idx + 1}: ${item.rows.length} 行${item.truncated ? "（上限200行まで表示）" : ""}${timing}`, "meta"));
      const wrap = node("div", undefined, "sql-table-wrap");
      const tbl = node("table", undefined, "sql-table");
      const thead = node("thead");
      const hr = node("tr");
      for (const col of item.columns) hr.append(node("th", col));
      thead.append(hr);
      const tbody = node("tbody");
      for (const row of item.rows ?? []) {
        const tr = node("tr");
        for (const cell of row) {
          tr.append(node("td", cell === null ? "NULL" : String(cell), cell === null ? "sql-null" : ""));
        }
        tbody.append(tr);
      }
      tbl.append(thead, tbody);
      wrap.append(tbl);
      sec.append(wrap);
    } else {
      sec.append(node("p", `ステートメント #${idx + 1} 実行完了（影響行: ${item.rowcount >= 0 ? item.rowcount : 0}）${timing}`, "meta"));
    }
    if (item.plan?.length) {
      const planWrap = node("details");
      planWrap.open = true;
      planWrap.append(
        node("summary", "EXPLAIN QUERY PLAN"),
        codeBlock(item.plan.map((r) => r.join(" | ")).join("\n")),
      );
      sec.append(planWrap);
    }
    box.append(sec);
  }
  return box;
}

function buildPythonLab(presets, deps) {
  const {node, button, status, api, act, numberedEditor, textarea, output} = deps;
  const wrap = node("div", undefined, "lab-section");
  const topBar = node("div", undefined, "path-controls");
  const presetSel = node("select");
  presetSel.setAttribute("aria-label", "Python プリセットを選択");
  for (const p of presets) {
    const opt = node("option", p.title);
    opt.value = p.id;
    presetSel.append(opt);
  }
  const blankOpt = node("option", "（空のスクリプト）");
  blankOpt.value = "__blank__";
  presetSel.append(blankOpt);

  const initialSource = presets[0]?.source ?? "print('hello')\n";
  const [edBox, source, edHead, syncLines] = numberedEditor("Python 3 Playground (Docker)", initialSource, 13);
  const [, stdin] = textarea("標準入力（任意）", "", 2);
  const stdinDrawer = node("details", undefined, "stdin-drawer");
  stdinDrawer.append(node("summary", "標準入力（任意）"), stdin);

  const msg = status();
  const outBox = node("div", undefined, "lab-output-col");
  outBox.append(node(
    "p",
    "「▶ Run」または「🔍 ステップ実行 (Trace)」を押すと、ここに実行結果・変数・コールスタックが表示されます（⌘Enter: Run / ⌘⇧Enter: Trace）。",
    "meta lab-placeholder",
  ));
  const headActions = node("div", undefined, "ide-head-actions");
  const runBtn = button("▶ Run", () => act(runBtn, msg, async () => {
    msg.textContent = "Docker で実行中…";
    const res = await api("lab/python", {source: source.value, stdin: stdin.value});
    outBox.replaceChildren(output(res.execution, {stepType: "code", complete: false}));
    msg.textContent = "";
  }), "button button-sm secondary");
  const traceBtn = button("🔍 ステップ実行 (Trace)", () => act(traceBtn, msg, async () => {
    msg.textContent = "Docker でステップ実行をトレース中…";
    const res = await api("lab/trace", {source: source.value, stdin: stdin.value});
    outBox.replaceChildren(renderTraceViewer(res, source.value, deps));
    msg.textContent = "";
  }), "button button-sm");
  headActions.append(runBtn, traceBtn);
  edHead.append(headActions);

  presetSel.addEventListener("change", () => {
    const found = presets.find((p) => p.id === presetSel.value);
    source.value = found ? found.source : "";
    syncLines();
    outBox.replaceChildren(node(
      "p",
      "「▶ Run」または「🔍 ステップ実行 (Trace)」を押すと、ここに実行結果・変数・コールスタックが表示されます。",
      "meta lab-placeholder",
    ));
  });
  source.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
      event.preventDefault();
      if (event.shiftKey) traceBtn.click();
      else runBtn.click();
    }
  });
  topBar.append(node("span", "サンプル:", "meta"), presetSel);
  const split = node("div", undefined, "lab-split");
  const editorCol = node("div", undefined, "lab-editor-col");
  editorCol.append(edBox, stdinDrawer);
  split.append(editorCol, outBox);
  wrap.append(topBar, msg, split);
  return wrap;
}

function buildSqlLab(datasets, quests, deps) {
  const {node, button, status, api, act, numberedEditor, codeBlock} = deps;
  const wrap = node("div", undefined, "lab-section");
  const solvedIds = new Set();

  const bar = node("div", undefined, "path-controls");
  const dsSel = node("select");
  dsSel.setAttribute("aria-label", "SQL データセットを選択");
  for (const ds of datasets) {
    const opt = node("option", ds.title);
    opt.value = ds.id;
    dsSel.append(opt);
  }
  dsSel.value = datasets[0]?.id ?? "";
  const questSel = node("select");
  questSel.setAttribute("aria-label", "SQL クエストを選択");
  const explainChk = node("input");
  explainChk.type = "checkbox";
  const explainLbl = node("label", undefined, "toggle");
  explainLbl.append(explainChk, document.createTextNode(" EXPLAIN QUERY PLAN"));
  bar.append(node("span", "DB:", "meta"), dsSel, node("span", "課題:", "meta"), questSel, explainLbl);

  const schemaBox = node("details", undefined, "sql-schema");
  schemaBox.open = true;
  const questBox = node("div", undefined, "sql-quest-card");
  const [edBox, sqlArea, edHead, syncLines] = numberedEditor(
    "SQLite 3 Sandbox (Docker --network none)", datasets[0]?.starter_sql ?? "SELECT 1;", 8,
  );
  const msg = status();
  const outBox = node("div");

  function currentDataset() {
    return datasets.find((d) => d.id === dsSel.value) ?? datasets[0];
  }
  function currentQuest() {
    return quests.find((q) => q.id === questSel.value) ?? null;
  }

  function renderSchema() {
    const ds = currentDataset();
    if (!ds) return;
    const grid = node("div", undefined, "schema-grid");
    for (const t of ds.tables ?? []) {
      const card = node("div", undefined, "schema-table-card");
      card.append(node("strong", t.name), node("span", (t.columns ?? []).join(", "), "meta"));
      grid.append(card);
    }
    schemaBox.replaceChildren(node("summary", `テーブル構造: ${ds.title}`), node("p", ds.description, "meta"), grid);
  }

  function populateQuests() {
    const free = node("option", "（自由クエリモード）");
    free.value = "";
    const matched = quests.filter((q) => q.dataset === dsSel.value);
    questSel.replaceChildren(free, ...matched.map((q) => {
      const opt = node("option", `${solvedIds.has(q.id) ? "✓ " : ""}${q.title} [${q.difficulty}]`);
      opt.value = q.id;
      return opt;
    }));
  }

  function renderQuest() {
    const q = currentQuest();
    if (!q) {
      questBox.replaceChildren();
      questBox.hidden = true;
      return;
    }
    questBox.hidden = false;
    const hintSlot = node("div");
    const solSlot = node("div");
    const btns = node("div", undefined, "track-actions");
    const hintBtn = button("ヒントを見る", () => {
      hintSlot.replaceChildren(node("p", `💡 ${q.hint}`, "notice"));
    }, "button button-sm secondary");
    const solBtn = button("解答 SQL を表示", () => {
      solSlot.replaceChildren(codeBlock(q.solution_sql));
    }, "button button-sm secondary");
    const applyBtn = button("解答をエディタへ", () => {
      sqlArea.value = q.solution_sql;
      syncLines();
    }, "button button-sm secondary");
    btns.append(hintBtn, solBtn, applyBtn);
    questBox.replaceChildren(
      node("strong", `${solvedIds.has(q.id) ? "✓ クリア済み · " : ""}${q.title}`),
      node("p", q.prompt),
      node("p", `期待する列名: ${q.expected_columns.join(", ")}`, "meta"),
      btns, hintSlot, solSlot,
    );
  }

  const headActions = node("div", undefined, "ide-head-actions");
  const resetBtn = button("サンプルSQL", () => {
    sqlArea.value = currentDataset()?.starter_sql ?? "SELECT 1;";
    syncLines();
  }, "filter-btn");
  const runBtn = button("▶ SQL 実行 (Docker)", () => act(runBtn, msg, async () => {
    msg.textContent = "Docker の SQLite で実行中…";
    const payload = {dataset: dsSel.value, sql: sqlArea.value, explain: explainChk.checked};
    const q = currentQuest();
    if (q) payload.quest_id = q.id;
    const res = await api("lab/sql", payload);
    if (q && res.quest_passed) {
      solvedIds.add(q.id);
      populateQuests();
      questSel.value = q.id;
      renderQuest();
    }
    outBox.replaceChildren(renderSqlResultTables(res, deps));
    msg.textContent = "";
  }), "button button-sm");
  headActions.append(resetBtn, runBtn);
  edHead.append(headActions);

  dsSel.addEventListener("change", () => {
    renderSchema();
    populateQuests();
    renderQuest();
    sqlArea.value = currentDataset()?.starter_sql ?? "SELECT 1;";
    syncLines();
    outBox.replaceChildren();
  });
  questSel.addEventListener("change", renderQuest);
  sqlArea.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
      event.preventDefault();
      runBtn.click();
    }
  });

  renderSchema();
  populateQuests();
  renderQuest();
  const sqlSplit = node("div", undefined, "lab-sql-split");
  const leftMeta = node("div", undefined, "lab-schema-col");
  leftMeta.append(schemaBox, questBox);
  const rightQuery = node("div", undefined, "lab-query-col");
  rightQuery.append(msg, edBox, outBox);
  sqlSplit.append(leftMeta, rightQuery);
  wrap.append(bar, sqlSplit);
  return wrap;
}

function buildVisualizers(deps) {
  const {node, button} = deps;
  const wrap = node("div", undefined, "lab-section");
  const tabs = node("div", undefined, "pane-tabs");
  const stage = node("div", undefined, "viz-stage");
  let active = "bsearch";
  const defs = [
    ["bsearch", "二分探索 O(log n)"],
    ["twoptr", "Two Pointers O(n)"],
    ["sort", "ソート比較"],
    ["graph", "BFS vs DFS 探索"],
    ["hash", "ハッシュ表 (Chaining)"],
  ];
  const btns = defs.map(([k, label]) => {
    const b = button(label, () => { active = k; draw(); }, "pane-tab");
    tabs.append(b);
    return [k, b];
  });

  function drawBsearch() {
    const arr = [4, 10, 15, 22, 31, 48, 56, 72, 91];
    let target = 31;
    let steps = [];
    let stepIdx = 0;
    function compute() {
      steps = [];
      let lo = 0;
      let hi = arr.length - 1;
      while (lo <= hi) {
        const mid = Math.floor((lo + hi) / 2);
        steps.push({lo, hi, mid, msg: arr[mid] === target ? `✓ 発見! index=${mid}` : arr[mid] < target ? `${arr[mid]} < ${target} → lo = ${mid + 1}` : `${arr[mid]} > ${target} → hi = ${mid - 1}`});
        if (arr[mid] === target) break;
        if (arr[mid] < target) lo = mid + 1;
        else hi = mid - 1;
      }
      if (!steps.length || arr[steps[steps.length - 1].mid] !== target) {
        steps.push({lo, hi, mid: -1, msg: `✗ ${target} は存在しません`});
      }
      stepIdx = 0;
    }
    const sel = node("select");
    for (const val of [...arr, 40]) {
      const o = node("option", `target = ${val}`);
      o.value = String(val);
      sel.append(o);
    }
    sel.value = String(target);
    const barRow = node("div", undefined, "viz-array");
    const msgEl = node("p", "", "notice");
    const ctrl = node("div", undefined, "track-actions");
    const prev = button("← 前", () => { if (stepIdx > 0) { stepIdx -= 1; paint(); } }, "button button-sm secondary");
    const next = button("次 →", () => { if (stepIdx < steps.length - 1) { stepIdx += 1; paint(); } }, "button button-sm");
    ctrl.append(sel, prev, next);
    function paint() {
      const st = steps[stepIdx];
      barRow.replaceChildren(...arr.map((v, i) => {
        const tags = [];
        if (i === st.lo) tags.push("lo");
        if (i === st.mid) tags.push("mid");
        if (i === st.hi) tags.push("hi");
        const cell = node("div", undefined, i === st.mid ? "viz-cell active" : (i < st.lo || i > st.hi) ? "viz-cell dim" : "viz-cell");
        cell.append(node("strong", String(v)), node("span", tags.join("/") || `[${i}]`, "meta"));
        return cell;
      }));
      msgEl.textContent = `Step ${stepIdx + 1}/${steps.length}: ${st.msg}`;
      prev.disabled = stepIdx === 0;
      next.disabled = stepIdx >= steps.length - 1;
    }
    sel.addEventListener("change", () => { target = Number(sel.value); compute(); paint(); });
    compute();
    paint();
    stage.replaceChildren(node("h2", "二分探索（毎回探索範囲を半分にする）"), ctrl, barRow, msgEl);
  }

  function drawTwoPointers() {
    const arr = [2, 5, 7, 11, 15, 20];
    const target = 22;
    const steps = [];
    let l = 0;
    let r = arr.length - 1;
    while (l < r) {
      const sum = arr[l] + arr[r];
      steps.push({l, r, msg: sum === target ? `✓ 発見! ${arr[l]} + ${arr[r]} = ${target}` : sum < target ? `${sum} < ${target} → left++` : `${sum} > ${target} → right--`});
      if (sum === target) break;
      if (sum < target) l += 1;
      else r -= 1;
    }
    let idx = 0;
    const barRow = node("div", undefined, "viz-array");
    const msgEl = node("p", "", "notice");
    const ctrl = node("div", undefined, "track-actions");
    const prev = button("← 前", () => { if (idx > 0) { idx -= 1; paint(); } }, "button button-sm secondary");
    const next = button("次 →", () => { if (idx < steps.length - 1) { idx += 1; paint(); } }, "button button-sm");
    ctrl.append(prev, next);
    function paint() {
      const st = steps[idx];
      barRow.replaceChildren(...arr.map((v, i) => {
        const cls = i === st.l || i === st.r ? "viz-cell active" : "viz-cell";
        const cell = node("div", undefined, cls);
        cell.append(node("strong", String(v)), node("span", i === st.l ? "L" : i === st.r ? "R" : `[${i}]`, "meta"));
        return cell;
      }));
      msgEl.textContent = `target=${target} · Step ${idx + 1}/${steps.length}: ${st.msg}`;
      prev.disabled = idx === 0;
      next.disabled = idx >= steps.length - 1;
    }
    paint();
    stage.replaceChildren(node("h2", "Two Pointers（ソート済み配列の合計ペア探索）"), ctrl, barRow, msgEl);
  }

  function drawSort() {
    let base = [38, 15, 62, 24, 51, 9, 44];
    let algo = "bubble";
    let steps = [];
    let idx = 0;
    function record(arr, a, b, comps, swaps, msg) {
      steps.push({arr: [...arr], a, b, comps, swaps, msg});
    }
    function build() {
      steps = [];
      const arr = [...base];
      let comps = 0;
      let swaps = 0;
      record(arr, -1, -1, 0, 0, "初期状態");
      if (algo === "bubble") {
        for (let i = 0; i < arr.length; i += 1) {
          for (let j = 0; j < arr.length - i - 1; j += 1) {
            comps += 1;
            if (arr[j] > arr[j + 1]) {
              [arr[j], arr[j + 1]] = [arr[j + 1], arr[j]];
              swaps += 1;
              record(arr, j, j + 1, comps, swaps, `${arr[j + 1]} と ${arr[j]} を交換`);
            } else {
              record(arr, j, j + 1, comps, swaps, "順序 OK");
            }
          }
        }
      } else {
        for (let i = 1; i < arr.length; i += 1) {
          const key = arr[i];
          let j = i - 1;
          while (j >= 0 && (++comps, arr[j] > key)) {
            arr[j + 1] = arr[j];
            swaps += 1;
            record(arr, j, j + 1, comps, swaps, `${key} の挿入位置を探してシフト`);
            j -= 1;
          }
          arr[j + 1] = key;
          record(arr, j + 1, i, comps, swaps, `${key} を位置 ${j + 1} に挿入`);
        }
      }
      record(arr, -1, -1, comps, swaps, "✓ ソート完了");
      idx = 0;
    }
    const sel = node("select");
    for (const [k, l] of [["bubble", "Bubble Sort O(n²)"], ["insertion", "Insertion Sort O(n²)"]]) {
      const o = node("option", l);
      o.value = k;
      sel.append(o);
    }
    const barsEl = node("div", undefined, "viz-bars");
    const msgEl = node("p", "", "notice");
    const ctrl = node("div", undefined, "track-actions");
    const prev = button("← 前", () => { if (idx > 0) { idx -= 1; paint(); } }, "button button-sm secondary");
    const next = button("次 →", () => { if (idx < steps.length - 1) { idx += 1; paint(); } }, "button button-sm");
    const shuf = button("シャッフル", () => {
      base = [...base].sort(() => Math.random() - 0.5);
      build();
      paint();
    }, "button button-sm secondary");
    ctrl.append(sel, shuf, prev, next);
    function paint() {
      const st = steps[idx];
      barsEl.replaceChildren(...st.arr.map((v, i) => {
        const b = node("div", String(v), i === st.a || i === st.b ? "viz-bar active" : "viz-bar");
        if (b.style) b.style.height = `${Math.max(24, v * 2)}px`;
        return b;
      }));
      msgEl.textContent = `Step ${idx + 1}/${steps.length} · 比較 ${st.comps} 回 · 移動 ${st.swaps} 回 · ${st.msg}`;
      prev.disabled = idx === 0;
      next.disabled = idx >= steps.length - 1;
    }
    sel.addEventListener("change", () => { algo = sel.value; build(); paint(); });
    build();
    paint();
    stage.replaceChildren(node("h2", "ソートアルゴリズムの比較"), ctrl, barsEl, msgEl);
  }

  function drawGraph() {
    const adj = {A: ["B", "C"], B: ["D", "E"], C: ["F"], D: [], E: ["F"], F: []};
    const nodes = ["A", "B", "C", "D", "E", "F"];
    let mode = "bfs";
    let steps = [];
    let idx = 0;
    function build() {
      steps = [];
      const frontier = ["A"];
      const seen = new Set(["A"]);
      const order = [];
      while (frontier.length) {
        const cur = mode === "bfs" ? frontier.shift() : frontier.pop();
        order.push(cur);
        for (const nxt of adj[cur]) {
          if (!seen.has(nxt)) {
            seen.add(nxt);
            frontier.push(nxt);
          }
        }
        steps.push({cur, order: [...order], frontier: [...frontier]});
      }
      idx = 0;
    }
    const sel = node("select");
    for (const [k, l] of [["bfs", "BFS（キュー・幅優先）"], ["dfs", "DFS（スタック・深さ優先）"]]) {
      const o = node("option", l);
      o.value = k;
      sel.append(o);
    }
    const gridEl = node("div", undefined, "viz-graph");
    const msgEl = node("p", "", "notice");
    const ctrl = node("div", undefined, "track-actions");
    const prev = button("← 前", () => { if (idx > 0) { idx -= 1; paint(); } }, "button button-sm secondary");
    const next = button("次 →", () => { if (idx < steps.length - 1) { idx += 1; paint(); } }, "button button-sm");
    ctrl.append(sel, prev, next);
    function paint() {
      const st = steps[idx];
      gridEl.replaceChildren(...nodes.map((id) => {
        const cls = id === st.cur ? "viz-node current" : st.order.includes(id) ? "viz-node visited" : "viz-node";
        const box = node("div", undefined, cls);
        box.append(node("strong", id), node("span", adj[id].length ? `→ ${adj[id].join(",")}` : "leaf", "meta"));
        return box;
      }));
      msgEl.textContent = `訪問順: [${st.order.join(" → ")}] · ${mode === "bfs" ? "Queue" : "Stack"}: [${st.frontier.join(", ")}]`;
      prev.disabled = idx === 0;
      next.disabled = idx >= steps.length - 1;
    }
    sel.addEventListener("change", () => { mode = sel.value; build(); paint(); });
    build();
    paint();
    stage.replaceChildren(node("h2", "グラフ探索: BFS (Queue) vs DFS (Stack)"), ctrl, gridEl, msgEl);
  }

  function drawHash() {
    const size = 7;
    const buckets = Array.from({length: size}, () => []);
    const hashFn = (key) => [...key].reduce((acc, ch) => acc + ch.charCodeAt(0), 0) % size;
    for (const seed of ["api", "db", "cache", "web"]) buckets[hashFn(seed)].push(seed);
    const input = node("input", undefined, "ai-input");
    input.type = "text";
    input.placeholder = "追加するキー（例: auth, worker, cdn）";
    const msgEl = node("p", "hash(key) = sum(ord(c)) % 7（衝突はチェイン法で連結）", "meta");
    const grid = node("div", undefined, "viz-hash");
    function paint() {
      grid.replaceChildren(...buckets.map((items, bIdx) => {
        const row = node("div", undefined, "hash-bucket");
        row.append(
          node("strong", `Bucket [${bIdx}]`),
          node("span", items.length ? items.join(" → ") : "（空）", items.length > 1 ? "hash-collision" : "meta"),
        );
        return row;
      }));
    }
    const addBtn = button("挿入", () => {
      const k = input.value.trim();
      if (!k) return;
      const b = hashFn(k);
      if (!buckets[b].includes(k)) buckets[b].push(k);
      msgEl.textContent = `hash("${k}") = ${b}` + (buckets[b].length > 1 ? "（衝突発生！チェイン連結）" : "");
      input.value = "";
      paint();
    }, "button button-sm");
    const ctrl = node("div", undefined, "track-actions");
    ctrl.append(input, addBtn);
    paint();
    stage.replaceChildren(node("h2", "ハッシュテーブル & 衝突解消（Chaining）"), ctrl, msgEl, grid);
  }

  function draw() {
    for (const [k, b] of btns) b.setAttribute("aria-selected", k === active ? "true" : "false");
    if (active === "bsearch") drawBsearch();
    else if (active === "twoptr") drawTwoPointers();
    else if (active === "sort") drawSort();
    else if (active === "graph") drawGraph();
    else drawHash();
  }
  draw();
  wrap.append(tabs, stage);
  return wrap;
}

export async function renderLabPage(view, deps) {
  const {node, button, card, api} = deps;
  view._wide = true;
  const data = await api("lab");
  const quests = data.quests ?? [];
  const questCount = quests.length;
  const panel = card("インタラクティブ CS ラボ", "Lab & Playground");
  panel.append(node(
    "p",
    `Python のステップ実行可視化（Python Tutor 相当）・隔離 SQLite SQL ラボ（${questCount} クエスト付き）・アルゴリズム可視化をすべてローカル完結で利用できます。`,
    "meta",
  ));
  const tabs = node("div", undefined, "pane-tabs");
  const slot = node("div");
  const pyPane = buildPythonLab(data.python_presets ?? [], deps);
  const sqlPane = buildSqlLab(data.datasets ?? [], quests, deps);
  const vizPane = buildVisualizers(deps);
  const defs = [
    ["python", "🐍 Python Playground & Tracer", pyPane],
    ["sql", `🗄 SQLite SQL ラボ (${questCount}課題)`, sqlPane],
    ["viz", "📊 CS ビジュアライザ (5種)", vizPane],
  ];
  let active = "python";
  const tabBtns = defs.map(([k, label]) => {
    const b = button(label, () => { active = k; draw(); }, "pane-tab");
    tabs.append(b);
    return [k, b];
  });
  function draw() {
    for (const [k, b] of tabBtns) b.setAttribute("aria-selected", k === active ? "true" : "false");
    const found = defs.find(([k]) => k === active);
    if (found) slot.replaceChildren(found[2]);
  }
  draw();
  panel.append(tabs, slot);
  view.append(panel);
}
