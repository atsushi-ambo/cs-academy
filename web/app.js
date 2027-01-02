import {createCodeEditor, handleEditorKeydown} from "/editor.js";
import {renderLabPage, renderTraceViewer} from "/lab.js";
import {inline, markdown} from "/markdown.js";

const main = document.querySelector("#main");
const xp = document.querySelector("#xp");
const kinds = {read: "Read", predict: "Predict", try: "Try it", parsons: "Parsons",
  fix: "Fix the bug", code: "Code", terminal: "Terminal", explain: "Explain", boss: "Boss"};
const kindJa = {
  read: "座学",
  predict: "クイズ（予測）",
  try: "ミニ演習",
  parsons: "並べ替えゲーム",
  fix: "バグ修正",
  code: "コード実装",
  terminal: "ハンズオン",
  explain: "説明アウトプット",
  boss: "確認ボス戦",
};
const questNames = {step: "ステップを進める", code: "コード課題に合格", review: "今日の復習"};
let busy = false;
let vocabCache = null;
let pathSearchCache = null;
let pendingPathStage = null;
let pendingReferenceSlide = null;
let suppressNextHash = "";
let activePredictButtons = null;
let activeSlideKeyHandler = null;
let activeNextAction = null;

function showToast(message) {
  const region = document.querySelector?.("#toast-region");
  if (!region) return;
  const item = node("div", message, "toast-item");
  region.append(item);
  if (typeof setTimeout === "function") {
    setTimeout(() => item.remove?.(), 2400);
  }
}

function canSpeak() {
  return typeof window !== "undefined" && typeof window.speechSynthesis !== "undefined"
    && typeof SpeechSynthesisUtterance !== "undefined";
}

function speakEnglish(text) {
  if (!canSpeak() || !text) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "en-US";
  utter.rate = 0.95;
  window.speechSynthesis.speak(utter);
}

function makeSpeakButton(text, label = "🔊") {
  const btn = button(label, (event) => {
    event?.stopPropagation?.();
    speakEnglish(text);
  }, "speak-btn");
  btn.setAttribute("aria-label", `${text} の発音を聞く`);
  btn.setAttribute("title", "英語の発音を聞く");
  return btn;
}

function navigate(target) {
  const nextHash = `#${target}`;
  const [page, uid] = target.split("/");
  if (typeof location !== "undefined" && "hash" in location && location.hash !== nextHash) {
    suppressNextHash = nextHash;
    location.hash = nextHash;
  }
  return load(page, uid, undefined, true);
}

function node(tag, text, className) {
  const item = document.createElement(tag);
  if (text !== undefined) item.textContent = text;
  if (className) item.className = className;
  return item;
}

function readDraft(key, fallback = "") {
  try {
    const raw = localStorage.getItem(key);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && typeof parsed === "object" && parsed.v === 1 && typeof parsed.code === "string") {
        return parsed.code;
      }
    }
  } catch {}
  try {
    const legacy = sessionStorage.getItem(key);
    if (typeof legacy === "string") return legacy;
  } catch {}
  return fallback;
}

function writeDraft(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify({v: 1, code: value}));
  } catch {}
  try {
    sessionStorage.setItem(key, value);
  } catch {}
}

function clearDraft(key) {
  try { localStorage.removeItem?.(key); } catch {}
  try { sessionStorage.removeItem?.(key); } catch {}
}

function handleCodeKeydown(event, area, onChange) {
  return handleEditorKeydown(event, area, {lang: "python", onChange});
}

function makeDeps() {
  return {node, button, card, status, codeBlock, api, act, numberedEditor, textarea, output};
}

function link(text, page, className = "button") {
  const item = node("a", text, className);
  item.href = `#${page}`;
  return item;
}

function button(text, click, className = "button") {
  const item = node("button", text, className);
  item.type = "button";
  item.addEventListener("click", click);
  return item;
}

function card(title, label) {
  const section = node("section", undefined, "card");
  if (label) section.append(node("p", label, "kind"));
  section.append(node("h1", title));
  return section;
}

function status() {
  const item = node("p", "", "status");
  item.setAttribute("role", "status");
  return item;
}

function codeBlock(source) {
  const pre = node("pre");
  pre.append(node("code", source));
  return pre;
}

function meter(value, total, label) {
  const item = node("progress");
  item.value = value;
  item.max = total;
  item.setAttribute("aria-label", label);
  return item;
}

async function api(path, body) {
  const options = {cache: "no-store"};
  if (body !== undefined) {
    options.method = "POST";
    options.headers = {"Content-Type": "application/json", "X-CS-Academy": "1"};
    options.body = JSON.stringify(body);
  }
  const response = await fetch(`/api/${path}`, options);
  const result = await response.json();
  if (!response.ok && response.status !== 503) {
    const error = new Error(result.error ?? "リクエストに失敗しました。");
    error.status = response.status;
    throw error;
  }
  return result;
}

async function hud() {
  const data = await api("today");
  xp.textContent = typeof data.level === "number" ? `Lv.${data.level} · ${data.xp} XP` : `${data.xp} XP`;
  return data;
}

async function act(control, message, callback) {
  if (busy) return;
  busy = true;
  control.disabled = true;
  try {
    await callback();
  } catch (error) {
    message.textContent = error.message;
  } finally {
    control.disabled = false;
    busy = false;
  }
}

async function today(view) {
  view._macWide = true;
  const data = await hud();
  const unit = data.unit;
  const gridRoot = node("div", undefined, "today-grid");
  const mainCol = node("div", undefined, "today-main");
  const sideCol = node("div", undefined, "today-side");

  const panel = card(unit?.title ?? "学習パス", "Today");
  if (unit) {
    const percent = Math.round(100 * unit.completed / unit.total);
    const state = unit.status === "completed" ? "修了" : unit.skipped ? "実力診断でスキップ済み" : "進捗";
    panel.append(node("p", `${state} · ${percent}% · ${unit.completed} / ${unit.total} ステップ`, "meta"),
      meter(unit.completed, unit.total, "Unit の進捗"),
      link(unit.status === "completed" ? "修了を表示" : unit.completed ? "続きから" : "ユニットを開く",
        `play/${unit.id}`),
      link("教材を読む", `reference/${unit.id}`, "button secondary"));
  } else {
    panel.append(link("Path を開く", "path"));
  }
  for (const recommendation of data.recommended) {
    const item = node("p", "復習で間違えた内容を確認する ");
    item.append(link(recommendation.title, `play/${recommendation.id}`, "button secondary"));
    panel.append(item);
  }

  const stats = node("div", undefined, "stats");
  const statItems = [[data.due, "今日の復習"], [data.streak, "学習ストリーク（日）"]];
  if (data.rank) statItems.push([data.rank, `ランク · ${data.completed_units ?? 0}/${data.playable_units ?? 0} Unit`]);
  for (const [value, label] of statItems) {
    const stat = node("div");
    stat.append(node("strong", value), node("span", label));
    stats.append(stat);
  }
  const arena = link("Review Arena を開く", "review", "button secondary");
  stats.append(arena);
  mainCol.append(panel, stats);

  const quests = node("section", undefined, "card compact");
  quests.append(node("h2", "Daily quest"));
  const compact = node("input");
  compact.type = "checkbox";
  compact.checked = localStorage.getItem("academy-15-min") === "1";
  const label = node("label", undefined, "toggle");
  label.append(compact, document.createTextNode(" 15分モード"));
  const list = node("ul", undefined, "quests");
  function draw() {
    localStorage.setItem("academy-15-min", compact.checked ? "1" : "0");
    if (!compact.checked) sessionStorage.removeItem("academy-15-deadline");
    const focus = ["review", "step", "code"].find((key) => {
      const {progress, target} = data.quests[key];
      return progress < target;
    });
    const keys = compact.checked ? (focus ? [focus] : [])
      : Object.keys(questNames).filter((key) => data.quests[key].target > 0);
    list.replaceChildren(...keys.map((key) => {
      const {progress, target} = data.quests[key];
      const item = node("li");
      item.append(node("span", questNames[key]), node("strong", `${progress} / ${target}`));
      return item;
    }));
    if (!focus) list.append(node("li", "今日取り組めるクエストはありません。"));
  }
  compact.addEventListener("change", draw);
  draw();
  quests.append(label, list);

  if (Array.isArray(data.week_days) && data.week_days.length) {
    const levelCard = node("section", undefined, "card compact");
    const lvHead = node("div", undefined, "level-card-head");
    const goalSteps = Number(localStorage.getItem("academy-daily-goal")) || 5;
    lvHead.append(
      node("span", `Lv. ${data.level ?? 1}`, "level-badge"),
      node("span", `次レベルまであと ${(data.level_target ?? 50) - (data.level_xp ?? 0)} XP · 累計 ${data.total_completed_steps ?? 0} ステップ`, "meta"),
    );
    const lvBar = meter(data.level_xp ?? 0, data.level_target ?? 50, "レベル経験値");
    const strip = node("div", undefined, "week-strip");
    for (const d of data.week_days) {
      const cls = ["week-day"];
      if (d.done) cls.push("done");
      if (d.is_today) cls.push("today");
      const cell = node("div", undefined, cls.join(" "));
      cell.setAttribute("title", `${d.date}: ${d.xp} XP`);
      cell.append(node("span", d.label), node("strong", d.done ? "✓" : d.is_today ? "•" : "–"));
      strip.append(cell);
    }
    const goalRow = node("div", undefined, "daily-goal-row");
    const todayDone = data.quests?.step?.progress ?? 0;
    const goalLabel = node("span", `今日のステップ目標: ${todayDone} / ${goalSteps}`, "meta");
    const goalSelect = node("select");
    goalSelect.setAttribute("aria-label", "1日の目標ステップ数");
    for (const n of [3, 5, 10]) {
      const opt = node("option", `1日 ${n} ステップ`);
      opt.value = String(n);
      goalSelect.append(opt);
    }
    goalSelect.value = [3, 5, 10].includes(goalSteps) ? String(goalSteps) : "5";
    goalSelect.addEventListener("change", () => {
      localStorage.setItem("academy-daily-goal", goalSelect.value);
      goalLabel.textContent = `今日のステップ目標: ${todayDone} / ${goalSelect.value}`;
    });
    goalRow.append(goalLabel, goalSelect);
    levelCard.append(lvHead, lvBar, strip, goalRow);
    sideCol.append(levelCard);
  }

  sideCol.append(quests);

  if (Array.isArray(data.calendar) && data.calendar.length) {
    const cal = node("section", undefined, "card compact");
    const activeDays = data.calendar.filter((day) => day.xp > 0).length;
    const recentWeek = data.calendar.slice(-7).filter((day) => day.xp > 0).length;
    const head = node("div", undefined, "calendar-legend");
    head.append(
      node("h2", "学習カレンダー（直近35日）"),
      node("span", `今週 ${recentWeek} 日 · 合計 ${activeDays} 日学習`, "meta"),
    );
    const grid = node("div", undefined, "calendar-grid");
    grid.setAttribute("aria-label", `直近35日の学習記録: ${activeDays}日学習`);
    for (const day of data.calendar) {
      const cell = node("span", "", "calendar-cell");
      cell.setAttribute("data-level", String(day.level));
      cell.setAttribute("title", `${day.date}: ${day.xp} XP`);
      grid.append(cell);
    }
    cal.append(head, grid);
    sideCol.append(cal);
  }

  if (Array.isArray(data.in_progress) && data.in_progress.length) {
    const ipCard = node("section", undefined, "card compact");
    ipCard.append(node("h2", `学習中のユニット (${data.in_progress.length})`));
    const ipList = node("div", undefined, "progress-list");
    for (const item of data.in_progress) {
      const row = node("div", undefined, "progress-row");
      const rHead = node("div", undefined, "progress-row-head");
      const info = node("div");
      info.append(
        node("strong", item.title),
        node("span", ` · Stage ${item.stage} · ${item.completed} / ${item.total} (${item.percent}%)`, "meta"),
      );
      rHead.append(info, link("続きから", `play/${item.id}`, "button button-sm"));
      row.append(rHead, meter(item.completed, item.total, `${item.title} の進捗`));
      ipList.append(row);
    }
    ipCard.append(ipList);
    mainCol.append(ipCard);
  }

  if (Array.isArray(data.bookmarks) && data.bookmarks.length) {
    const bm = node("section", undefined, "card compact");
    bm.append(node("h2", `★ ブックマークした単元 (${data.bookmarks.length})`));
    const grid = node("div", undefined, "track-grid");
    for (const item of data.bookmarks) {
      const btn = node("button", undefined, "track-btn");
      btn.type = "button";
      btn.append(
        node("strong", item.title),
        node("span", `Stage ${item.stage} · ${item.status === "completed" ? "修了済み" : "学習中"}`),
      );
      btn.addEventListener("click", () => navigate(`reference/${item.id}`));
      grid.append(btn);
    }
    bm.append(grid);
    sideCol.append(bm);
  }

  if (Array.isArray(data.stage_progress) && data.stage_progress.length) {
    const prog = node("section", undefined, "card compact");
    prog.append(
      node("h2", "📊 Stage 0〜7 進捗ダッシュボード"),
      node("p", "各 Stage をクリックすると、その Stage で絞り込んだ Path を開きます。", "meta"),
    );
    const sgrid = node("div", undefined, "stage-progress-grid");
    for (const st of data.stage_progress) {
      const row = node("button", undefined, "stage-row-btn");
      row.type = "button";
      const head = node("div", undefined, "stage-row-head");
      head.append(
        document.createTextNode(`Stage ${st.number} · ${st.title}`),
        node("span", `${st.completed}/${st.playable}`),
      );
      row.append(head, meter(st.completed, Math.max(1, st.playable), `Stage ${st.number} の進捗`));
      row.addEventListener("click", () => {
        pendingPathStage = String(st.number);
        navigate("path");
      });
      sgrid.append(row);
    }
    prog.append(sgrid);
    mainCol.append(prog);
  }

  if (Array.isArray(data.tracks) && data.tracks.length) {
    const tCard = node("section", undefined, "card compact");
    tCard.append(
      node("h2", "🗺 学習コース一覧（基礎から順を追う ／ 独立・専門 ／ 面接・試験対策）"),
      node("p", "基礎を順を追って固めるステップアップ型、GPU・K8s・AI など単体で学べる独立専門コース、コーディング／システムデザイン面接対策の 3 軸から目的に合わせて選べます。", "meta"),
    );
    const groupDefs = [
      ["foundation_path", "🛤 基礎から順を追う（ステップアップ型）", "迷ったらここから。STEP 1 → 5 の順に基礎から大規模設計まで積み上げます。"],
      ["specialist", "🧭 独立・専門分野（単体で今すぐOK）", "GPU・Kubernetes・AI/LLM・CS 内部構造など、順番を待たず目的の分野から始められます。"],
      ["interview", "🎯 面接・試験対策（実戦仕上げ）", "コーディング試験やシステムデザイン面接で頻出の型を短期間で集中演習します。"],
    ];
    let activeTrackGroup = "all";
    const filterTabs = node("div", undefined, "course-filter-tabs");
    filterTabs.setAttribute("role", "group");
    filterTabs.setAttribute("aria-label", "コース種別で絞り込む");
    const groupSlot = node("div", undefined, "track-groups-slot");
    const filterDefs = [
      ["all", `すべて (${data.tracks.length})`],
      ...groupDefs.map(([gid, label]) => {
        const cnt = data.tracks.filter((t) => (t.group ?? "specialist") === gid).length;
        return [gid, `${label.split("（")[0]} (${cnt})`];
      }),
    ];
    const filterBtns = filterDefs.map(([gid, text]) => {
      const btn = button(text, () => {
        activeTrackGroup = gid;
        for (const [k, el] of filterBtns) el.setAttribute("aria-pressed", k === activeTrackGroup ? "true" : "false");
        renderTrackGroups();
      }, "filter-btn");
      btn.setAttribute("aria-pressed", gid === activeTrackGroup ? "true" : "false");
      filterTabs.append(btn);
      return [gid, btn];
    });
    function renderTrackGroups() {
      const sections = [];
      for (const [gid, gTitle, gDesc] of groupDefs) {
        if (activeTrackGroup !== "all" && activeTrackGroup !== gid) continue;
        const items = data.tracks.filter((t) => (t.group ?? "specialist") === gid);
        if (!items.length) continue;
        const grp = node("div", undefined, "track-group");
        const gHead = node("div", undefined, "track-group-head");
        gHead.append(node("h3", gTitle), node("span", gDesc, "meta"));
        const tGrid = node("div", undefined, "track-roadmap-grid");
        for (const tr of items) {
          const row = node("div", undefined, `track-roadmap track-group-${gid}`);
          const rHead = node("div", undefined, "progress-row-head");
          const info = node("div", undefined, "track-title-wrap");
          if (tr.badge) info.append(node("span", tr.badge, `track-badge badge-${gid}`));
          info.append(node("strong", tr.title), node("span", ` · ${tr.completed}/${tr.total} (${tr.percent}%)`, "meta"));
          rHead.append(info, ...(tr.next_unit_id ? [link("学ぶ", `play/${tr.next_unit_id}`, "button button-sm secondary")] : []));
          row.append(rHead, node("p", tr.subtitle, "meta"));
          if (tr.prereq_note) row.append(node("p", tr.prereq_note, "track-prereq"));
          row.append(meter(tr.completed, Math.max(1, tr.total), tr.title));
          if (tr.next_track_title && tr.next_track_id) {
            const nextTrackObj = data.tracks.find((x) => x.id === tr.next_track_id);
            const nextRow = node("div", undefined, "track-next-row");
            nextRow.append(node("span", "次のコース → ", "meta"));
            if (nextTrackObj?.next_unit_id) {
              nextRow.append(link(tr.next_track_title, `play/${nextTrackObj.next_unit_id}`, "track-next-link"));
            } else {
              nextRow.append(node("span", tr.next_track_title, "meta"));
            }
            row.append(nextRow);
          }
          tGrid.append(row);
        }
        grp.append(gHead, tGrid);
        sections.push(grp);
      }
      groupSlot.replaceChildren(...sections);
    }
    renderTrackGroups();
    tCard.append(filterTabs, groupSlot);
    mainCol.append(tCard);
  }

  if (data.mastery || (Array.isArray(data.weak_spots) && data.weak_spots.length)) {
    const mCard = node("section", undefined, "card compact");
    mCard.append(node("h2", "🎯 学習分析 & 苦手克服"));
    if (data.mastery) {
      const m = data.mastery;
      const kpis = node("div", undefined, "mastery-grid");
      const doneH = Math.round(((m.completed_minutes ?? 0) / 60) * 10) / 10;
      const totalH = Math.round(((m.total_minutes ?? 0) / 60) * 10) / 10;
      for (const [val, lbl] of [
        [`${m.predict_accuracy ?? "–"}${m.predict_accuracy !== null && m.predict_accuracy !== undefined ? "%" : ""}`, `四択正答率 (${m.predict_attempts ?? 0}回)`],
        [`${m.code_pass_rate ?? "–"}${m.code_pass_rate !== null && m.code_pass_rate !== undefined ? "%" : ""}`, `テスト合格率 (${m.code_attempts ?? 0}回)`],
        [`${m.review_retention ?? "–"}${m.review_retention !== null && m.review_retention !== undefined ? "%" : ""}`, `FSRS 定着率 (${m.review_attempts ?? 0}回)`],
        [`${doneH}h / ${totalH}h`, `完了 / 全推定学習時間`],
      ]) {
        const box = node("div", undefined, "mastery-kpi");
        box.append(node("strong", val), node("span", lbl, "meta"));
        kpis.append(box);
      }
      mCard.append(kpis);
    }
    if (Array.isArray(data.weak_spots) && data.weak_spots.length) {
      mCard.append(node("h3", "つまずきやすい単元（復習おすすめ）"));
      const wList = node("div", undefined, "weak-list");
      for (const w of data.weak_spots) {
        const row = node("div", undefined, "weak-row");
        const info = node("div");
        info.append(node("strong", w.unit_title), node("span", ` · Stage ${w.stage} · ${w.reason}`, "meta"));
        const acts = node("div", undefined, "unit-actions");
        acts.append(
          link("教材", `reference/${w.unit_id}`, "button button-sm secondary"),
          link("再挑戦", `play/${w.unit_id}`, "button button-sm"),
        );
        row.append(info, acts);
        wList.append(row);
      }
      mCard.append(wList);
    }
    sideCol.append(mCard);
  }

  const explore = node("section", undefined, "card compact");
  explore.append(node("h2", "すぐ始めるおすすめ単元"),
    node("p", "気になるテーマがあれば、前提ユニットの完了を待たずにすぐ開いて学習できます。", "meta"));
  const tracks = [
    ["s0.m00.u01", "🌱 CS 入門・最初の1歩", "未経験向け: 計算論的思考・データ表現・最初の Python"],
    ["s1.m03.u01", "🐍 Python 基礎演習", "リスト操作: 基礎から自動テスト合格まで"],
    ["s2.m08.u01", "⚡ アルゴリズム解法パターン", "Two Pointers（頻出パターン演習）"],
    ["s7.m03.u07", "🏛 システム設計演習", "分散 Rate Limiter を設計する"],
    ["s7.m02.u05", "📚 分散データ基盤", "LSM-Tree / SSTable vs B-Tree の仕組み"],
    ["s7.m04.u08", "🤖 AI エンジニアリング", "Embedding & ハイブリッド検索 RAG"],
    ["s4.m02.u04", "🧩 コンピュータ内部構造", "NAND 論理ゲート→ALU・DB 内部・Raft を実装"],
    ["s7.m04.u21", "🧠 探索 AI & 機械学習基礎", "A* 最短経路・Minimax α-β・Naive Bayes"],
    ["s6.m03.u00", "☸️ Kubernetes 入門と運用", "Control Plane・Taint/Drain・無停止更新"],
    ["s6.m05.u00", "🚀 GPU の仕組み & クラスター運用", "並列計算・CUDA・メモリ・LLM から本番構築まで"],
  ];
  const grid = node("div", undefined, "track-grid");
  for (const [uid, title, desc] of tracks) {
    const item = node("button", undefined, "track-btn");
    item.type = "button";
    item.append(node("strong", title), node("span", desc));
    item.addEventListener("click", () => navigate(`play/${uid}`));
    grid.append(item);
  }
  const links = node("div", undefined, "track-actions");
  links.append(
    link("🔤 英単語トレーニング", "vocab", "button secondary"),
    link("🧪 CS ラボ (Python/SQL)", "lab", "button secondary"),
    link(`📚 全 ${data.playable_units ?? 306} ユニットを見る`, "path", "button secondary"),
  );
  explore.append(grid, links);
  mainCol.append(explore);

  gridRoot.append(mainCol, sideCol);
  view.append(gridRoot);
}

async function path(view) {
  view._macWide = true;
  const {stages} = await api("path");
  const panel = card("Path");
  const labels = {outline: "目次のみ", draft: "未着手", published: "学習可", completed: "修了"};
  const controls = node("div", undefined, "path-controls");
  const search = node("input", undefined, "path-search");
  search.type = "search";
  search.placeholder = "ユニット名・モジュール名で検索…";
  search.setAttribute("aria-label", "ユニットを検索");
  const filterGroup = node("div", undefined, "filter-group");
  filterGroup.setAttribute("role", "group");
  filterGroup.setAttribute("aria-label", "表示フィルタ");
  let activeFilter = "all";
  let activeStage = pendingPathStage ?? "all";
  pendingPathStage = null;
  const filterDefs = [["all", "すべて"], ["unfinished", "未修了"], ["bookmarked", "★ お気に入り"], ["playable", "学習可能"]];
  const filterButtons = filterDefs.map(([key, text]) => {
    const btn = button(text, () => {
      activeFilter = key;
      for (const [k, el] of filterButtons) el.setAttribute("aria-pressed", k === activeFilter ? "true" : "false");
      renderStages();
    }, "filter-btn");
    btn.setAttribute("aria-pressed", key === activeFilter ? "true" : "false");
    filterGroup.append(btn);
    return [key, btn];
  });
  let allOpen = null;
  const toggleAll = button("すべて折りたたむ", () => {
    allOpen = allOpen === false;
    toggleAll.textContent = allOpen ? "すべて折りたたむ" : "すべて展開";
    renderStages();
  }, "filter-btn");
  const randomBtn = button("🎲 ランダム1問", () => {
    const query = (search.value ?? "").trim().toLowerCase();
    const candidates = stages
      .filter((st) => activeStage === "all" || String(st.number) === activeStage)
      .flatMap((st) => st.modules.flatMap((m) =>
        m.units.filter((u) => u.total && u.status !== "completed" && matchesUnit(u, m.title, query)),
      ));
    const pool = candidates.length ? candidates
      : stages.flatMap((st) => st.modules.flatMap((m) => m.units.filter((u) => u.total)));
    if (!pool.length) return;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    navigate(`play/${pick.id}`);
  }, "filter-btn");
  controls.append(search, filterGroup, toggleAll, randomBtn);

  const stageTabs = node("div", undefined, "stage-tabs");
  stageTabs.setAttribute("role", "tablist");
  stageTabs.setAttribute("aria-label", "Stage で切り替え");
  const stageDefs = [["all", "全 Stage"], ...stages.map((st) => [String(st.number), `Stage ${st.number}`])];
  const stageButtons = stageDefs.map(([key, text]) => {
    const btn = button(text, () => {
      activeStage = key;
      for (const [k, el] of stageButtons) el.setAttribute("aria-pressed", k === activeStage ? "true" : "false");
      renderStages();
    }, "filter-btn");
    btn.setAttribute("aria-pressed", key === activeStage ? "true" : "false");
    stageTabs.append(btn);
    return [key, btn];
  });

  const stageList = node("div");
  const sidebar = node("aside", undefined, "path-sidebar");
  sidebar.setAttribute("aria-label", "Stage 目次");
  sidebar.append(node("p", "コース目次", "kind"));
  const sidebarBtns = stageDefs.map(([key, text]) => {
    const stageObj = stages.find((st) => String(st.number) === key);
    const meta = stageObj
      ? ` ${stageObj.completed_units ?? 0}/${stageObj.playable_units ?? 0}`
      : "";
    const btn = button("", () => {
      activeStage = key;
      for (const [k, el] of stageButtons) el.setAttribute("aria-pressed", k === activeStage ? "true" : "false");
      for (const [k, el] of sidebarBtns) el.setAttribute("aria-current", k === activeStage ? "true" : "false");
      renderStages();
    }, "sidebar-stage-btn");
    const row = node("span", undefined, "sidebar-stage-row");
    row.append(
      node("span", stageObj ? `Stage ${stageObj.number}` : "全 Stage", "sidebar-stage-name"),
      node("span", meta.trim(), "meta"),
    );
    btn.append(row);
    if (stageObj) btn.append(node("span", stageObj.title, "sidebar-stage-title"));
    btn.setAttribute("aria-current", key === activeStage ? "true" : "false");
    sidebar.append(btn);
    return [key, btn];
  });
  const syncStageButtons = () => {
    for (const [k, el] of sidebarBtns) el.setAttribute("aria-current", k === activeStage ? "true" : "false");
  };
  for (const [, el] of stageButtons) {
    el.addEventListener("click", syncStageButtons);
  }
  const pathLayout = node("div", undefined, "path-layout");
  const pathMain = node("div", undefined, "path-main");
  pathMain.append(controls, stageTabs, stageList);
  pathLayout.append(sidebar, pathMain);
  panel.append(pathLayout);

  function matchesUnit(unit, moduleTitle, query) {
    if (activeFilter === "unfinished" && unit.status === "completed") return false;
    if (activeFilter === "bookmarked" && !unit.bookmarked) return false;
    if (activeFilter === "playable" && !unit.total) return false;
    if (!query) return true;
    const hay = `${unit.id} ${unit.title} ${moduleTitle}`.toLowerCase();
    return hay.includes(query);
  }

  function renderStages() {
    const query = (search.value ?? "").trim().toLowerCase();
    const firstActiveStage = stages.find((st) =>
      st.modules.some((m) => m.units.some((u) => u.total && u.status !== "completed")),
    )?.number ?? stages[0]?.number;
    const sections = [];
    for (const stage of stages) {
      if (activeStage !== "all" && String(stage.number) !== activeStage) continue;
      const matchedModules = stage.modules
        .map((module) => ({
          ...module,
          units: module.units.filter((unit) => matchesUnit(unit, module.title, query)),
        }))
        .filter((module) => module.units.length > 0);
      if (!matchedModules.length) continue;
      const section = node("details");
      section.open = allOpen !== null ? allOpen
        : activeStage !== "all" || Boolean(query) || activeFilter !== "all" || stage.number === firstActiveStage;
      const remHours = stage.remaining_minutes ? ` · 残り約 ${Math.round((stage.remaining_minutes / 60) * 10) / 10}h` : "";
      const stageMeta = stage.playable_units
        ? ` (${stage.completed_units ?? 0} / ${stage.playable_units} 修了${remHours})` : "";
      section.append(node("summary", `Stage ${stage.number} · ${stage.title}${stageMeta}`));
      for (const module of matchedModules) {
        const list = node("ul", undefined, "path-units");
        for (const unit of module.units) {
          const item = node("li", undefined, "unit-card");
          const mainCol = node("div", undefined, "unit-main");
          const title = node("strong", unit.title);
          if (unit.total && typeof unit.stars === "number") {
            const stars = node("span", "★".repeat(unit.stars) + "☆".repeat(3 - unit.stars), "stars");
            stars.setAttribute("title", unit.next_star ?? "");
            title.append(stars);
          }
          const timeLabel = unit.estimated_minutes ? ` · ⏱ 約${unit.estimated_minutes}分` : "";
          const metaText = `${labels[unit.status]}${unit.skipped ? " · スキップ済み" : ""}`
            + timeLabel
            + (unit.total && unit.next_star ? ` · ${unit.next_star}` : "");
          mainCol.append(title, node("span", metaText, "meta"));
          if (unit.blockers.length) {
            mainCol.append(node("p", `推奨の前提: ${unit.blockers.map((other) => other.title).join("、")}`));
          }
          item.append(mainCol);
          const actCol = node("div", undefined, "unit-actions");
          if (unit.total) {
            const starBtn = button(unit.bookmarked ? "★" : "☆", async () => {
              starBtn.disabled = true;
              try {
                const res = await api("bookmark", {unit: unit.id});
                unit.bookmarked = res.bookmarked;
                starBtn.textContent = res.bookmarked ? "★" : "☆";
                starBtn.className = res.bookmarked ? "bookmark-btn active" : "bookmark-btn";
                if (activeFilter === "bookmarked") renderStages();
              } finally {
                starBtn.disabled = false;
              }
            }, unit.bookmarked ? "bookmark-btn active" : "bookmark-btn");
            starBtn.setAttribute("aria-label", unit.bookmarked ? "ブックマーク解除" : "ブックマークに追加");
            starBtn.setAttribute("title", "お気に入り切替");
            actCol.append(starBtn);
          }
          if (unit.blockers.length && unit.total) {
            const unlockBtn = button("今すぐ開く", async () => {
              unlockBtn.disabled = true;
              try {
                await api("play", {unit: unit.id, action: "unlock"});
                await navigate(`play/${unit.id}`);
              } finally {
                unlockBtn.disabled = false;
              }
            }, "button button-sm");
            const studyBtn = button("教材を読む", () => navigate(`reference/${unit.id}`), "button button-sm secondary");
            actCol.append(unlockBtn, studyBtn);
          } else if (unit.total) {
            actCol.append(link(unit.status === "completed" ? "振り返る" : "開く", `play/${unit.id}`, "button button-sm"));
            actCol.append(button("教材を読む", () => navigate(`reference/${unit.id}`), "button button-sm secondary"));
          }
          if (unit.placement) actCol.append(link("実力診断", `placement/${unit.id}`, "button button-sm secondary"));
          if (actCol.children.length) item.append(actCol);
          list.append(item);
        }
        section.append(node("h2", module.title), list);
      }
      sections.push(section);
    }
    if (!sections.length) {
      stageList.replaceChildren(node("p", "条件に一致するユニットはありません。", "meta"));
    } else {
      stageList.replaceChildren(...sections);
    }
  }

  search.addEventListener("input", renderStages);
  renderStages();
  view.append(panel);
}

function choices(parent, values, select) {
  const group = node("div", undefined, "choices");
  const buttons = values.map((value, i) => {
    const item = button(value, () => select(i, item), "choice");
    item.setAttribute("data-key", String(i + 1));
    group.append(item);
    return item;
  });
  parent.append(group);
  return buttons;
}

function feedback(buttons, chosen, result) {
  buttons.forEach((item, index) => {
    item.disabled = true;
    if (index === result.answer) item.classList?.add("correct");
    if (index === chosen && !result.correct) item.classList?.add("incorrect");
    const label = index === result.answer ? "正解 — " : index === chosen ? "選択した回答 — " : "";
    item.append(node("span", label + result.why[index], "why"));
  });
}

function nextButton(view, resume) {
  const next = button("次のステップ", resume, "button button-mobile-full");
  activeNextAction = resume;
  view.append(next);
  next.focus?.();
}

function hints(parent, step, message, send) {
  if (!step.max_hints) return null;
  const list = node("ol", undefined, "hints");
  list.append(...step.hints.map((hint) => node("li", hint)));
  const ask = button("ヒント", () => act(ask, message, async () => {
    const result = await send("hint", {level: list.children.length + 1});
    list.append(node("li", result.hint));
    update();
  }), "button secondary");
  function update() {
    const level = list.children.length + 1;
    ask.hidden = level > step.max_hints;
    ask.textContent = `ヒント ${level} / ${step.max_hints}`;
  }
  update();
  parent.append(list, ask);
  return ask;
}

function parsons(panel, step, send, message, resume) {
  const hint = hints(panel, step, message, send);
  const placed = node("ol", undefined, "placed");
  const order = [];
  const poolButtons = choices(panel, step.lines, (index, item) => {
    order.push(index);
    item.disabled = true;
    renderPlaced();
  });
  function removeAt(pos) {
    const [removed] = order.splice(pos, 1);
    if (poolButtons[removed]) poolButtons[removed].disabled = false;
    renderPlaced();
  }
  function swapAt(pos, target) {
    if (target < 0 || target >= order.length) return;
    [order[pos], order[target]] = [order[target], order[pos]];
    renderPlaced();
  }
  function renderPlaced() {
    const items = order.map((idx, pos) => {
      const li = node("li", undefined, "placed-row");
      const lineBtn = button(step.lines[idx], () => removeAt(pos), "placed-code");
      lineBtn.setAttribute("title", "クリックして戻す");
      const tools = node("span", undefined, "placed-tools");
      const up = button("↑", () => swapAt(pos, pos - 1), "placed-move");
      up.disabled = pos === 0;
      up.setAttribute("aria-label", "1つ上へ");
      const down = button("↓", () => swapAt(pos, pos + 1), "placed-move");
      down.disabled = pos === order.length - 1;
      down.setAttribute("aria-label", "1つ下へ");
      tools.append(up, down);
      li.append(lineBtn, tools);
      return li;
    });
    placed.replaceChildren(...items);
    check.disabled = order.length !== step.lines.length;
  }
  const reset = button("やり直す", () => {
    order.length = 0;
    poolButtons.forEach((item) => { item.disabled = false; });
    renderPlaced();
    message.textContent = "";
  }, "button secondary");
  const check = button("順序を確認", () => act(check, message, async () => {
    const result = await send("order", {order});
    message.textContent = result.complete ? "正しい順序です。" : "コードの順序を見直してください。";
    if (!result.complete) return;
    if (hint) hint.hidden = true;
    check.hidden = reset.hidden = true;
    panel.append(codeBlock(result.stdout));
    nextButton(panel, resume);
    await hud();
  }));
  check.disabled = true;
  panel.append(placed, reset, check);
}

function insertSnippet(area, text, cursorOffset = text.length) {
  const start = area.selectionStart ?? area.value.length;
  const end = area.selectionEnd ?? start;
  area.value = area.value.slice(0, start) + text + area.value.slice(end);
  const pos = start + cursorOffset;
  if (typeof area.setSelectionRange === "function") area.setSelectionRange(pos, pos);
  area.focus?.();
  if (typeof Event === "function" && typeof area.dispatchEvent === "function") {
    area.dispatchEvent(new Event("input", {bubbles: true}));
  }
}

function codeToolbar(area) {
  const bar = node("div", undefined, "code-toolbar");
  bar.setAttribute("role", "toolbar");
  bar.setAttribute("aria-label", "コード入力補助");
  const keys = [
    ["Tab", "    ", 4], [":", ":", 1], ["()", "()", 1], ["[]", "[]", 1],
    ["{}", "{}", 1], ['""', '""', 1], ["=", " = ", 3], ["_", "_", 1], ["->", " -> ", 4],
  ];
  for (const [label, snippet, offset] of keys) {
    const key = button(label, () => insertSnippet(area, snippet, offset), "code-key");
    bar.append(key);
  }
  return bar;
}

function textarea(label, value, rows, code = false) {
  const box = node("label", label, "editor-label");
  const area = node("textarea", undefined, code ? "editor" : "stdin");
  area.rows = rows;
  area.spellcheck = false;
  area.autocomplete = "off";
  area.setAttribute("autocapitalize", "off");
  area.value = value;
  if (code) {
    area.addEventListener("keydown", (event) => {
      handleCodeKeydown(event, area);
    });
    box.append(codeToolbar(area));
  }
  box.append(area);
  return [box, area];
}

function output(result, context = {}) {
  const {stepType, complete, check} = context;
  const isTryPending = stepType === "try" && result.status === "passed" && !complete;
  const isRunOnly = (stepType === "code" || stepType === "fix") && result.status === "passed" && !complete;
  const container = node("div", undefined, "output");
  const labels = {
    passed: complete ? "✓ クリア！次のステップへ進めます" : "✓ 合格 / 実行成功",
    failed: "✗ 失敗（テストまたはエラーを確認）",
    timeout: "⏱ 10秒でタイムアウト",
    unavailable: "⚠ ランナーを起動できません（Docker Engine と make runner-image を確認）",
  };
  const bannerClass = isTryPending || isRunOnly ? "info" : result.status;
  const bannerText = isTryPending
    ? "▶ 実行成功（クリアするには左の課題どおりに編集して再実行）"
    : isRunOnly
      ? "▶ 実行完了（クリアするには「✓ Run tests」で採点してください）"
      : (labels[result.status] ?? result.status);
  const banner = node("div", undefined, `result-banner ${bannerClass}`);
  banner.append(node("strong", bannerText));
  if (typeof result.elapsed_ms === "number") {
    banner.append(node("span", `⏱ ${result.elapsed_ms} ms`, "elapsed-badge"));
  }
  container.append(banner);

  if (isTryPending && check) {
    const expected = check.stdout_line !== undefined
      ? `行が完全一致: ${check.stdout_line}`
      : `含むべき文字: ${check.stdout_contains ?? ""}`;
    const cmp = node("div", undefined, "try-compare");
    const eCol = node("div");
    eCol.append(node("span", "期待される出力条件", "meta"), codeBlock(expected));
    const aCol = node("div");
    aCol.append(node("span", "あなたの出力 (stdout)", "meta"), codeBlock(result.stdout || "（出力なし）"));
    cmp.append(eCol, aCol);
    container.append(cmp);
  }

  const hasCases = Array.isArray(result.test_cases) && result.test_cases.length > 0;
  if (hasCases) {
    const passedCount = result.test_cases.filter((tc) => tc.status === "passed").length;
    const tcWrap = node("div", undefined, "test-cases");
    tcWrap.append(node("p", `テストケース結果: ${passedCount} / ${result.test_cases.length} 合格`, "meta"));
    const list = node("ul", undefined, "test-case-list");
    for (const tc of result.test_cases) {
      const ok = tc.status === "passed";
      const li = node("li", undefined, ok ? "test-case passed" : "test-case failed");
      li.append(node("strong", `${ok ? "✓" : "✗"} ${tc.name}`));
      if (!ok && tc.message) li.append(node("span", tc.message, "test-case-msg"));
      list.append(li);
    }
    tcWrap.append(list);
    container.append(tcWrap);
  }

  if (result.stdout && !(isTryPending && check)) {
    container.append(node("p", "stdout", "meta"), codeBlock(result.stdout));
  }
  if (result.stderr) {
    if (hasCases) {
      const rawBox = node("details", undefined, "stderr-drawer");
      rawBox.append(node("summary", "詳細なトレースバック (stderr)"), codeBlock(result.stderr));
      container.append(rawBox);
    } else {
      container.append(node("p", "stderr", "meta"), codeBlock(result.stderr));
    }
  }
  if (result.truncated) container.append(node("p", "出力の上限を超えた部分を省略しました。"));
  return container;
}

function numberedEditor(label, value, rows, options = {}) {
  return createCodeEditor({
    label,
    value,
    rows,
    lang: options.lang ?? "python",
    node,
    button,
    onRun: options.onRun,
    onTest: options.onTest,
    onChange: options.onChange,
    onCopy: showToast,
  });
}

function renderStepDrawer(steps, uid, activeId) {
  if (!Array.isArray(steps) || !steps.length) return null;
  const drawer = node("details", undefined, "step-drawer");
  drawer.append(node("summary", `ステップ一覧 (${steps.length})`));
  const map = node("div", undefined, "step-map");
  map.setAttribute("aria-label", "ユニットの学習ステップ");
  for (const item of steps) {
    const cls = ["step-pill"];
    if (item.complete) cls.push("done");
    else if (item.current) cls.push("current");
    if (item.id === activeId) cls.push("active");
    const kind = kinds[item.type] ?? item.type;
    const pill = node("a", `${item.index} · ${kind}`, cls.join(" "));
    if (item.complete) {
      pill.href = `#play/${uid}`;
      pill.addEventListener("click", (event) => {
        event?.preventDefault?.();
        load("play", uid, item.id);
      });
    } else if (item.current) {
      pill.href = `#play/${uid}`;
      pill.addEventListener("click", (event) => {
        event?.preventDefault?.();
        load("play", uid);
      });
    }
    pill.setAttribute("title", `${item.index}. [${kind}] ${item.title}`);
    map.append(pill);
  }
  drawer.append(map);
  return drawer;
}

function codingWorkspace(view, step, resources, send, message, resume) {
  view._wide = true;
  const split = node("div", undefined, "ide-split");

  // Left pane: Problem / Lesson / Vocab tabs
  const left = node("section", undefined, "ide-pane");
  left.append(node("p", kinds[step.type], "kind"), node("h1", step.title));
  const tabs = node("div", undefined, "pane-tabs");
  tabs.setAttribute("role", "tablist");
  const bodySlot = node("div");

  const problemPane = node("div");
  if (step.body) problemPane.append(markdown(step.body));
  if (step.task) problemPane.append(node("p", step.task));
  if (step.code) problemPane.append(codeBlock(step.code));
  const hintPanel = node("div");
  const showHint = hints(hintPanel, step, message, send);
  problemPane.append(hintPanel);
  let getEditorSource = () => "";
  const showSolution = solutionButton(problemPane, step, send, message, () => getEditorSource());

  const paneDefs = [["problem", "問題", problemPane]];
  if (resources?.lesson) {
    const lessonPane = node("div");
    lessonPane.append(markdown(resources.lesson));
    paneDefs.push(["lesson", "レッスン解説", lessonPane]);
  }
  if (resources?.handson) {
    const handsonPane = node("div");
    handsonPane.append(markdown(resources.handson));
    paneDefs.push(["handson", "ハンズオン", handsonPane]);
  }
  if (Array.isArray(resources?.vocab) && resources.vocab.length) {
    const vocabPane = node("div", undefined, "vocab-list");
    for (const term of resources.vocab) {
      const cardItem = node("div", undefined, "vocab-item");
      const headRow = node("div", undefined, "vocab-head-row");
      headRow.append(node("strong", term.en));
      if (canSpeak()) headRow.append(makeSpeakButton(term.en));
      cardItem.append(headRow, node("span", term.ja));
      vocabPane.append(cardItem);
    }
    paneDefs.push(["vocab", `英単語 (${resources.vocab.length})`, vocabPane]);
  }

  let activeTab = "problem";
  const tabButtons = paneDefs.map(([key, label]) => {
    const tab = button(label, () => {
      activeTab = key;
      drawTab();
    }, "pane-tab");
    tab.setAttribute("role", "tab");
    tabs.append(tab);
    return [key, tab];
  });
  function drawTab() {
    for (const [key, tab] of tabButtons) tab.setAttribute("aria-selected", key === activeTab ? "true" : "false");
    const found = paneDefs.find(([key]) => key === activeTab);
    if (found) bodySlot.replaceChildren(found[2]);
  }
  drawTab();
  left.append(tabs, bodySlot);

  // Right pane: Actions in top bar + Code editor + Collapsible Stdin + Result
  const right = node("section", undefined, "ide-pane ide-right");
  right.append(message);
  const draft = `academy-draft-${step.id}`;
  let runBtn = null;
  let testBtn = null;
  const [editorBox, source, editorHead, syncLines] = numberedEditor(
    "Python 3",
    readDraft(draft, step.starter),
    12,
    {
      lang: "python",
      onRun: () => runBtn?.click(),
      onTest: () => (testBtn ?? runBtn)?.click(),
      onChange: (val) => writeDraft(draft, val),
    },
  );
  getEditorSource = () => source.value;

  const [, stdin] = textarea("標準入力（Run 用）", "", 2);
  const stdinDrawer = node("details", undefined, "stdin-drawer");
  stdinDrawer.append(node("summary", "標準入力（Run 用）"), stdin);

  const fields = node("fieldset");
  const resultBox = node("div", undefined, "ide-console");
  resultBox.setAttribute("aria-live", "polite");
  resultBox.append(node(
    "p",
    step.tests
      ? "▶ Run（自由実行）または ✓ Run tests（採点）を押すと、ここに結果が表示されます。"
      : "▶ Run を押すと、ここに実行結果 (stdout) が表示されます。",
    "meta lab-placeholder",
  ));

  function runButton(title, name) {
    const trigger = button(title, () => act(trigger, message, async () => {
      message.textContent = "Docker で実行中…";
      resultBox.classList?.add("is-running");
      try {
        const payload = {source: source.value};
        if (name === "run") payload.stdin = stdin.value;
        const result = await send(name, payload);
        resultBox.replaceChildren(output(result, {stepType: step.type, complete: result.complete, check: step.check}));
        message.textContent = name === "tests"
          ? (result.complete ? "すべてのテストに合格しました！" : `Run tests の失敗回数 ${result.failures}`)
          : step.type === "try" && result.status === "passed" && !result.complete
            ? "課題の指示どおりに編集して、もう一度 Run を押してください。" : "";
        if (result.complete) showToast("✓ クリア！次のステップへ進めます");
        if (result.can_open_solution) showSolution.hidden = false;
        if (result.complete) {
          fields.disabled = true;
          if (showHint) showHint.hidden = true;
          clearDraft(draft);
          nextButton(right, resume);
          await hud();
        }
      } finally {
        resultBox.classList?.remove("is-running");
      }
    }), name === "run" && step.tests ? "button button-sm secondary" : "button button-sm");
    return trigger;
  }

  const headActions = node("div", undefined, "ide-head-actions");
  const resetBtn = button("初期に戻す", () => {
    source.value = step.starter;
    clearDraft(draft);
    syncLines();
    showToast("初期コードに戻しました");
  }, "filter-btn");
  const traceBtn = button("🔍 Trace", () => act(traceBtn, message, async () => {
    message.textContent = "Docker でステップ実行をトレース中…";
    resultBox.classList?.add("is-running");
    try {
      const res = await api("lab/trace", {source: source.value, stdin: stdin.value, step: step.id});
      resultBox.replaceChildren(renderTraceViewer(res, source.value, makeDeps()));
      message.textContent = "";
    } finally {
      resultBox.classList?.remove("is-running");
    }
  }), "button button-sm secondary");
  traceBtn.setAttribute("title", "変数・コールスタックを1行ずつ可視化（Python Tutor 相当）");
  runBtn = runButton("▶ Run", "run");
  runBtn.setAttribute("title", "自分の入力でコードを実行（採点はしません）");
  headActions.append(resetBtn, traceBtn, runBtn);
  if (step.tests) {
    testBtn = runButton("✓ Run tests", "tests");
    testBtn.setAttribute("title", "自動テストで採点してクリア");
    headActions.append(testBtn);
  }
  editorHead.append(headActions);

  fields.append(editorBox, stdinDrawer);
  right.append(
    fields,
    resultBox,
  );

  // Draggable split-pane divider (persisted in localStorage)
  const savedSplit = Number(localStorage.getItem("academy-ide-split"));
  if (Number.isFinite(savedSplit) && savedSplit >= 28 && savedSplit <= 68 && split.style) {
    split.style.setProperty("--ide-left", `${savedSplit}%`);
  }
  const resizer = node("div", undefined, "ide-resizer");
  resizer.setAttribute("role", "separator");
  resizer.setAttribute("aria-orientation", "vertical");
  resizer.setAttribute("aria-label", "左右ペインの幅を調整");
  resizer.setAttribute("title", "ドラッグして幅を調整（ダブルクリックでリセット）");
  resizer.addEventListener("dblclick", () => {
    split.style?.removeProperty("--ide-left");
    try { localStorage.removeItem?.("academy-ide-split"); } catch {}
  });
  resizer.addEventListener("pointerdown", (downEvent) => {
    if (!split.getBoundingClientRect || !split.style) return;
    downEvent.preventDefault();
    const rect = split.getBoundingClientRect();
    const onMove = (moveEvent) => {
      const pct = Math.max(28, Math.min(68, ((moveEvent.clientX - rect.left) / rect.width) * 100));
      split.style.setProperty("--ide-left", `${pct.toFixed(1)}%`);
      try { localStorage.setItem("academy-ide-split", pct.toFixed(1)); } catch {}
    };
    const onUp = () => {
      window.removeEventListener?.("pointermove", onMove);
      window.removeEventListener?.("pointerup", onUp);
    };
    window.addEventListener?.("pointermove", onMove);
    window.addEventListener?.("pointerup", onUp);
  });

  split.append(left, resizer, right);
  view._getAiContext = () => ({
    step: step.id,
    code: source.value,
    output: resultBox.textContent ?? "",
  });
  view.append(split);
}

function computeLineDiff(yours, model) {
  const a = (yours ?? "").replace(/\r\n/g, "\n").split("\n");
  const b = (model ?? "").replace(/\r\n/g, "\n").split("\n");
  const m = a.length;
  const n = b.length;
  const dp = Array.from({length: m + 1}, () => new Array(n + 1).fill(0));
  for (let i = m - 1; i >= 0; i -= 1) {
    for (let j = n - 1; j >= 0; j -= 1) {
      dp[i][j] = a[i] === b[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    }
  }
  const out = [];
  let i = 0;
  let j = 0;
  while (i < m && j < n) {
    if (a[i] === b[j]) {
      out.push({type: "same", text: a[i]});
      i += 1;
      j += 1;
    } else if (dp[i + 1][j] >= dp[i][j + 1]) {
      out.push({type: "del", text: a[i]});
      i += 1;
    } else {
      out.push({type: "add", text: b[j]});
      j += 1;
    }
  }
  while (i < m) out.push({type: "del", text: a[i++]});
  while (j < n) out.push({type: "add", text: b[j++]});
  return out;
}

function renderDiffBlock(yours, model) {
  const wrap = node("div", undefined, "diff-view");
  const rows = computeLineDiff(yours, model);
  for (const row of rows) {
    const prefix = row.type === "add" ? "+ " : row.type === "del" ? "- " : "  ";
    wrap.append(node("div", prefix + row.text, `diff-line diff-${row.type}`));
  }
  return wrap;
}

function splitLessonSlides(source) {
  const slides = [];
  let heading = "";
  let buf = [];
  let inFence = false;
  for (const line of (source ?? "").split(/\r?\n/)) {
    if (line.trimStart().startsWith("```")) inFence = !inFence;
    if (!inFence && line.startsWith("## ")) {
      const body = buf.join("\n").trim();
      if (heading || body) slides.push({heading: heading || "Overview", body});
      heading = line.slice(3).trim();
      buf = [];
      continue;
    }
    if (!inFence && line.startsWith("# ") && !heading && !buf.length) {
      heading = line.slice(2).trim();
      continue;
    }
    buf.push(line);
  }
  const body = buf.join("\n").trim();
  if (heading || body) slides.push({heading: heading || "Overview", body});
  return slides;
}

function renderSlideDeck(slides, {initialIndex = 0, onClose, title = ""} = {}) {
  const deck = node("div", undefined, "slide-deck");
  let index = Math.max(0, Math.min(slides.length - 1, initialIndex));
  const head = node("div", undefined, "slide-head");
  const counter = node("span", "", "meta");
  head.append(node("strong", title ? `📖 ${title}` : "📖 スライド解説"), counter);
  if (onClose) head.append(button("演習へ戻る (Esc)", onClose, "button button-sm secondary"));

  const prog = meter(1, Math.max(1, slides.length), "スライド進捗");
  const cardSlot = node("div", undefined, "slide-card");
  const nav = node("div", undefined, "slide-nav");
  const dots = node("div", undefined, "slide-dots");
  const prevBtn = button("← 前へ", () => {
    if (index > 0) { index -= 1; draw(); }
  }, "button button-sm secondary");
  const nextBtn = button("次へ →", () => {
    if (index < slides.length - 1) { index += 1; draw(); }
    else if (onClose) onClose();
  }, "button button-sm");
  const dotBtns = slides.map((s, i) => {
    const dot = button("", () => { index = i; draw(); }, "slide-dot");
    dot.setAttribute("aria-label", `スライド ${i + 1}: ${s.heading}`);
    dot.setAttribute("title", `${i + 1}. ${s.heading}`);
    dots.append(dot);
    return dot;
  });
  nav.append(prevBtn, dots, nextBtn);
  deck.append(head, prog, cardSlot, nav);

  function draw() {
    const slide = slides[index] ?? {heading: "", body: ""};
    counter.textContent = `スライド ${index + 1} / ${slides.length}`;
    prog.value = index + 1;
    const h2 = node("h2");
    inline(h2, slide.heading);
    cardSlot.replaceChildren(h2, markdown(slide.body));
    prevBtn.disabled = index === 0;
    nextBtn.textContent = index === slides.length - 1 ? (onClose ? "演習に進む (Esc)" : "最後のスライド") : "次へ →";
    nextBtn.disabled = !onClose && index === slides.length - 1;
    dotBtns.forEach((dot, i) => {
      dot.className = i === index ? "slide-dot active" : "slide-dot";
    });
  }
  draw();
  return {
    el: deck,
    prev: () => { if (index > 0) { index -= 1; draw(); } },
    next: () => { if (index < slides.length - 1) { index += 1; draw(); } },
  };
}

function solutionButton(panel, step, send, message, getSource) {
  const solution = node("div");
  const showSolution = button("模範解答を開く", () => act(showSolution, message, async () => {
    const result = await send("solution");
    const yours = typeof getSource === "function" ? getSource() : (step.starter ?? "");
    const tabs = node("div", undefined, "pane-tabs");
    const body = node("div");
    let active = "model";
    const modelTab = button("模範解答", () => { active = "model"; drawSol(); }, "pane-tab");
    const diffTab = button("自分のコードとの差分 (Diff)", () => { active = "diff"; drawSol(); }, "pane-tab");
    function drawSol() {
      modelTab.setAttribute("aria-selected", active === "model" ? "true" : "false");
      diffTab.setAttribute("aria-selected", active === "diff" ? "true" : "false");
      if (active === "diff") {
        body.replaceChildren(
          node("p", "緑 (+): 模範解答で追加された行 / 赤 (-): 現在のコードとの違い", "meta"),
          renderDiffBlock(yours, result.solution),
        );
      } else {
        body.replaceChildren(codeBlock(result.solution), markdown(result.explanation ?? ""));
      }
    }
    tabs.append(modelTab, diffTab);
    drawSol();
    solution.replaceChildren(tabs, body);
    showSolution.hidden = true;
  }), "button secondary");
  showSolution.hidden = !step.can_open_solution;
  panel.append(showSolution, solution);
  return showSolution;
}

function sessionTimer() {
  const now = Date.now();
  const stored = Number(sessionStorage.getItem("academy-15-deadline"));
  const deadline = Number.isFinite(stored) && stored > now ? stored : now + 900000;
  sessionStorage.setItem("academy-15-deadline", String(deadline));
  const label = node("span");
  const tick = () => {
    const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    label.textContent = `15分モード · 残り ${minutes(seconds)}`;
    return seconds;
  };
  tick();
  const timer = setInterval(() => {
    if (!label.isConnected || !tick()) clearInterval(timer);
  }, 1000);
  return label;
}

function minutes(seconds) {
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

async function play(view, uid, selected, open) {
  if (!uid) uid = (await hud()).unit?.id;
  if (!uid) {
    view.append(link("Path を開く", "path"));
    return;
  }
  const url = `play?unit=${encodeURIComponent(uid)}`;
  if (open) {
    try {
      await api("play", {unit: uid, action: "start"});
    } catch (error) {
      if (error.status === 409) await api("play", {unit: uid, action: "unlock"});
      else throw error;
    }
  }
  const {
    step, unit, stage, stage_title: stageTitle, module: moduleTitle,
    index, total, completed_steps: completed, steps, resources,
  } = await api(selected ? `${url}&step=${encodeURIComponent(selected)}` : url);
  const resume = () => load("play", uid);
  const hasIntroData = Array.isArray(resources?.objectives) && resources.objectives.length > 0;
  const introKey = `academy-intro-${uid}`;
  const introSeen = sessionStorage.getItem(introKey) === "1";
  let showingIntro = hasIntroData && completed.length === 0 && !selected && !introSeen;
  const topbar = node("div", undefined, "play-topbar");
  topbar.append(
    link("← Path", "path", "topbar-link"),
    node("span", unit, "topbar-title"),
  );
  if (step) {
    const prog = node("div", undefined, "topbar-progress");
    prog.append(node("span", `${index} / ${total}`), meter(completed.length, total, "完了したステップ"));
    if (localStorage.getItem("academy-15-min") === "1") prog.append(sessionTimer());
    topbar.append(prog);
  }
  if (completed.length) {
    const select = node("select");
    select.setAttribute("aria-label", "完了したステップを振り返る");
    const latest = node("option", completed.length === total ? "修了画面" : "続きから");
    latest.value = "";
    select.append(latest);
    for (const {id, title} of completed) {
      const option = node("option", title);
      option.value = id;
      select.append(option);
    }
    select.value = selected ?? "";
    select.addEventListener("change", () => load("play", uid, select.value));
    topbar.append(select);
  }
  const aiSlot = node("div");
  aiSlot.hidden = true;
  let aiOpen = false;
  let aiPanel = null;
  const aiBtn = node("a", "🤖 AI", "topbar-link");
  aiBtn.href = `#play/${uid}`;
  aiBtn.setAttribute("role", "button");
  aiBtn.setAttribute("aria-expanded", "false");
  aiBtn.addEventListener("click", (event) => {
    event?.preventDefault?.();
    aiOpen = !aiOpen;
    aiBtn.setAttribute("aria-expanded", aiOpen ? "true" : "false");
    aiSlot.hidden = !aiOpen;
    if (aiOpen && !aiPanel) {
      aiPanel = buildPlayAiDrawer(uid, unit, () => view._getAiContext?.() ?? {
        step: step?.id ?? "",
        code: step?.code ?? "",
        output: "",
      });
      aiSlot.append(aiPanel);
    }
  });
  const slideSlot = node("div", undefined, "slide-overlay");
  slideSlot.hidden = true;
  let slideOpen = false;
  function closeSlides() {
    slideOpen = false;
    slideSlot.hidden = true;
    slideSlot.replaceChildren();
    activeSlideKeyHandler = null;
  }
  function openSlides() {
    const slides = splitLessonSlides(resources?.lesson ?? "");
    if (!slides.length) return;
    slideOpen = true;
    const modal = node("div", undefined, "slide-modal");
    const deck = renderSlideDeck(slides, {title: unit, onClose: closeSlides});
    modal.append(deck.el);
    slideSlot.replaceChildren(modal);
    slideSlot.hidden = false;
    activeSlideKeyHandler = (event) => {
      if (event.key === "Escape") closeSlides();
      else if (event.key === "ArrowLeft") deck.prev();
      else if (event.key === "ArrowRight") deck.next();
    };
  }
  slideSlot.addEventListener("click", (event) => {
    if (event.target === slideSlot) closeSlides();
  });
  if (hasIntroData) {
    const introBtn = node("a", "📋 導入", "topbar-link");
    introBtn.href = `#play/${uid}`;
    introBtn.setAttribute("role", "button");
    introBtn.setAttribute("title", "この単元で学ぶこと・座学ガイドを表示");
    introBtn.addEventListener("click", (event) => {
      event?.preventDefault?.();
      if (showingIntro) {
        sessionStorage.setItem(introKey, "1");
        resume();
      } else {
        sessionStorage.setItem(introKey, "0");
        showingIntro = true;
        renderIntroView();
      }
    });
    topbar.append(introBtn);
  }
  if (resources?.lesson) {
    const slideBtn = node("a", "📖 スライド", "topbar-link");
    slideBtn.href = `#play/${uid}`;
    slideBtn.setAttribute("role", "button");
    slideBtn.setAttribute("title", "スライドで確認 (Alt+S / Option+S)");
    slideBtn.addEventListener("click", (event) => {
      event?.preventDefault?.();
      if (slideOpen) closeSlides();
      else openSlides();
    });
    topbar.append(slideBtn);
  }
  view._toggleSlides = () => { if (slideOpen) closeSlides(); else openSlides(); };

  topbar.append(link("教材", `reference/${uid}`, "topbar-link"), link("🧪 Lab", "lab", "topbar-link"), aiBtn);
  const drawer = renderStepDrawer(steps, uid, step?.id);
  if (drawer) topbar.append(drawer);
  activeNextAction = null;
  let stepRail = null;
  if (Array.isArray(steps) && steps.length) {
    stepRail = node("div", undefined, "step-rail");
    stepRail.setAttribute("aria-label", "ステップ進捗バー");
    for (const item of steps) {
      const cls = ["rail-dot"];
      if (item.complete) cls.push("done");
      else if (item.current) cls.push("current");
      if (item.id === step?.id) cls.push("active");
      const kind = kindJa[item.type] ?? kinds[item.type] ?? item.type;
      const dot = node("a", "", cls.join(" "));
      dot.setAttribute("title", `${item.index}. [${kind}] ${item.title}`);
      dot.setAttribute("aria-label", `ステップ ${item.index}: ${item.title}`);
      if (item.complete) {
        dot.href = `#play/${uid}`;
        dot.addEventListener("click", (event) => { event?.preventDefault?.(); load("play", uid, item.id); });
      } else if (item.current) {
        dot.href = `#play/${uid}`;
        dot.addEventListener("click", (event) => { event?.preventDefault?.(); load("play", uid); });
      }
      stepRail.append(dot);
    }
  }
  const contentSlot = node("div", undefined, "play-content-slot");
  view.append(topbar, ...(stepRail ? [stepRail] : []), aiSlot, slideSlot, contentSlot);

  function renderIntroView() {
    view._wide = false;
    view._macWide = true;
    const intro = node("section", undefined, "card unit-intro-card");
    const crumbParts = [];
    if (typeof stage === "number") crumbParts.push(stageTitle ? `Stage ${stage} · ${stageTitle}` : `Stage ${stage}`);
    if (moduleTitle) crumbParts.push(moduleTitle);
    const metaRow = node("div", undefined, "unit-intro-meta");
    if (crumbParts.length) metaRow.append(node("span", crumbParts.join(" / "), "kind"));
    const badges = node("div", undefined, "unit-intro-badges");
    if (resources?.estimated_minutes) badges.append(node("span", `⏱ 約 ${resources.estimated_minutes} 分`, "intro-pill"));
    badges.append(node("span", `全 ${total} ステップ`, "intro-pill"));
    const allSteps = Array.isArray(steps) ? steps : [];
    const readCount = allSteps.filter((s) => s.type === "read").length;
    const quizCount = allSteps.filter((s) => s.type === "predict" || s.type === "parsons").length;
    const codeCount = allSteps.filter((s) => s.type === "try" || s.type === "fix" || s.type === "code").length;
    const finishCount = allSteps.filter((s) => s.type === "explain" || s.type === "terminal" || s.type === "boss").length;

    const head = node("div", undefined, "unit-intro-head");
    head.append(
      metaRow,
      node("h1", unit),
      node("p", "まずはこの単元で「何を学ぶのか・どう仕組みが動くのか」を座学で掴みましょう。そのあとにクイズ・並べ替えゲーム・コード演習へ進みます。", "intro-lead"),
      badges,
    );

    const startNow = () => {
      sessionStorage.setItem(introKey, "1");
      showingIntro = false;
      return resume();
    };
    const startBtnTop = button(
      completed.length ? "▶️ 学習に戻る" : "▶️ 理解できた！ステップ 1（座学）から始める",
      startNow,
      "button button-mobile-full",
    );
    const ctaTop = node("div", undefined, "unit-intro-actions");
    ctaTop.append(startBtnTop);
    if (resources?.lesson) {
      ctaTop.append(button("📖 スライドで全体をざっと見る", openSlides, "button secondary"));
    }
    ctaTop.append(link("📄 教材ページを開く", `reference/${uid}`, "button secondary"));
    head.append(ctaTop);
    intro.append(head);

    const grid = node("div", undefined, "unit-intro-grid");

    // 1. Objectives
    const objBox = node("section", undefined, "intro-box");
    objBox.append(node("h2", "🎯 この単元で学ぶこと"));
    const objList = node("ul", undefined, "intro-objectives");
    for (const obj of resources.objectives) objList.append(node("li", obj));
    objBox.append(objList);
    grid.append(objBox);

    // 2. 4-Phase Roadmap
    const flowBox = node("section", undefined, "intro-box");
    flowBox.append(node("h2", "🗺 学習の流れ（座学 → クイズ → 実装 → 仕上げ）"));
    const phaseGrid = node("div", undefined, "intro-phases");
    for (const [icon, title, count, desc] of [
      ["📖", "1. 座学（インプット）", `${readCount} ステップ`, "身近な例や図で仕組みを理解"],
      ["🧠", "2. クイズ・並べ替え", `${quizCount} 問`, "出力予測やコード並べ替えで確認"],
      ["💻", "3. 手を動かす演習", `${codeCount} 問`, "修正・実装して自動テスト合格"],
      ["🏁", "4. 仕上げ・定着", `${finishCount} ステップ`, "説明・ハンズオン・確認ボス戦"],
    ]) {
      const pCard = node("div", undefined, "intro-phase");
      const pHead = node("div", undefined, "intro-phase-head");
      pHead.append(node("strong", `${icon} ${title}`), node("span", count, "meta"));
      pCard.append(pHead, node("span", desc, "meta"));
      phaseGrid.append(pCard);
    }
    flowBox.append(phaseGrid);
    if (allSteps.length) {
      const details = node("details", undefined, "intro-step-preview");
      details.append(node("summary", `全 ${allSteps.length} ステップの内容を先に見る`));
      const ol = node("ol", undefined, "intro-step-list");
      for (const s of allSteps) {
        const li = node("li");
        li.append(
          node("span", kindJa[s.type] ?? kinds[s.type] ?? s.type, `intro-step-badge type-${s.type}`),
          node("span", s.title),
        );
        ol.append(li);
      }
      details.append(ol);
      flowBox.append(details);
    }
    grid.append(flowBox);
    intro.append(grid);

    // 3. Vocabulary preview
    if (Array.isArray(resources?.vocab) && resources.vocab.length) {
      const vocabBox = node("section", undefined, "intro-box");
      vocabBox.append(node("h2", `🔤 先に知っておきたい重要キーワード（${resources.vocab.length} 語）`));
      const vGrid = node("div", undefined, "intro-vocab-grid");
      for (const item of resources.vocab.slice(0, 12)) {
        const chip = node("div", undefined, "intro-vocab-chip");
        const vHead = node("div", undefined, "vocab-head-row");
        vHead.append(node("strong", item.en));
        if (canSpeak()) vHead.append(makeSpeakButton(item.en));
        chip.append(vHead, node("span", item.ja, "meta"));
        vGrid.append(chip);
      }
      vocabBox.append(vGrid);
      intro.append(vocabBox);
    }

    // 4. Embedded Lesson Overview (first 1-2 slides)
    if (resources?.lesson) {
      const slides = splitLessonSlides(resources.lesson);
      if (slides.length) {
        const preview = node("section", undefined, "intro-box intro-lesson-preview");
        preview.append(node("h2", "📖 まず座学から読む（概要プレビュー）"));
        const firstSlide = slides[0];
        const cleanBody = (firstSlide.body ?? "").replace(/(?:\r?\n\s*---+\s*)+$/, "").trim();
        if (cleanBody) preview.append(markdown(cleanBody));
        if (slides.length > 1) {
          const second = slides[1];
          const secDetails = node("details");
          secDetails.append(node("summary", `続きもここで読む：${second.heading}`), markdown(second.body));
          preview.append(secDetails);
        }
        const actions = node("div", undefined, "unit-intro-actions");
        actions.append(
          button("▶️ ステップ 1 から始める", startNow, "button button-mobile-full"),
          button(`📖 全 ${slides.length} 枚のスライドを開く`, openSlides, "button secondary"),
        );
        preview.append(actions);
        intro.append(preview);
      }
    }

    activeNextAction = startNow;
    contentSlot.replaceChildren(intro);
  }

  if (showingIntro) {
    renderIntroView();
    return;
  }

  if (!step) {
    const done = card(`🎉 ${unit}`, "Unit 修了！");
    done.className = "card celebrate-card";
    done.append(
      node("p", "すべてのステップをクリアしました！四択の復習カードは出題日に Review Arena に自動で並びます。"),
      node("div", undefined, "track-actions"),
    );
    done.children[done.children.length - 1].append(
      link("Review Arena で復習", "review"),
      link("教材を読み返す", `reference/${uid}`, "button secondary"),
      link("Path で次の単元へ", "path", "button secondary"),
    );
    contentSlot.append(done);
    return;
  }
  const send = (action, data = {}) => api("play", {unit: uid, step: step.id, action, ...data});
  const message = status();
  if (!step.complete && (step.type === "code" || step.type === "fix" || step.type === "try")) {
    codingWorkspace(contentSlot, step, resources, send, message, resume);
    if (contentSlot._wide) view._wide = true;
    if (contentSlot._getAiContext) view._getAiContext = contentSlot._getAiContext;
    return;
  }
  const panel = card(step.title, kindJa[step.type] ?? kinds[step.type]);
  panel.append(message);
  contentSlot.append(panel);
  if (step.body) panel.append(markdown(step.body));
  if (step.task) panel.append(node("p", step.task));
  if (step.code) panel.append(codeBlock(step.code));
  if (step.type === "explain") {
    explain(panel, step, uid, send, message, resume);
  } else if (step.type === "terminal") {
    terminal(panel, step, send, message, resume);
  } else if (step.type === "boss") {
    boss(panel, step, send, message, resume);
  } else if (step.complete) {
    if (step.choices) feedback(choices(panel, step.choices, () => {}), -1, step.feedback);
    if (step.lines) panel.append(codeBlock(step.lines.join("\n")));
    const shownCode = step.submitted_source ?? step.starter;
    if (shownCode) {
      if (step.submitted_source) panel.append(node("p", "あなたの合格コード", "meta"));
      panel.append(codeBlock(shownCode));
    }
    if (step.can_open_solution) solutionButton(panel, step, send, message, () => shownCode);
  } else if (step.type === "read") {
    const nextMeta = Array.isArray(steps) ? steps.find((item) => item.index === index + 1) : null;
    if (nextMeta && nextMeta.type !== "read") {
      const nextLabel = kindJa[nextMeta.type] ?? kinds[nextMeta.type] ?? nextMeta.type;
      panel.append(node("p", `次のステップは「${nextLabel}：${nextMeta.title}」です。仕組みが分かったら進みましょう。`, "intro-next-hint"));
    }
    const proceed = () => act(next, message, async () => {
      await send("continue");
      await resume();
    });
    const next = button("次のステップ", proceed, "button button-mobile-full");
    activeNextAction = () => next.click();
    panel.append(next);
  } else if (step.type === "predict") {
    const hint = hints(panel, step, message, send);
    const buttons = choices(panel, step.choices, (choice, control) => act(control, message, async () => {
      const result = await send("answer", {choice});
      feedback(buttons, choice, result);
      if (hint) hint.hidden = true;
      activePredictButtons = null;
      message.textContent = result.correct ? "正解です。" : "解説を確認してください。";
      nextButton(panel, resume);
      await hud();
    }).then(() => { if (buttons[choice].querySelector(".why")) control.disabled = true; }));
    activePredictButtons = buttons;
  } else if (step.type === "parsons") {
    parsons(panel, step, send, message, resume);
  }
}

function explain(panel, step, uid, send, message, resume) {
  const draft = `academy-draft-${step.id}`;
  panel.append(node("p", step.prompt));
  const checklist = node("ul", undefined, "rubric");
  const checks = step.rubric.map((criterion) => {
    const item = node("li");
    const label = node("label", undefined, "radio");
    const check = node("input");
    check.type = "checkbox";
    check.disabled = step.complete;
    check.checked = step.complete;
    label.append(check, document.createTextNode(criterion));
    item.append(label);
    checklist.append(item);
    return check;
  });
  const initial = step.response || sessionStorage.getItem(draft) || "";
  const [label, response] = textarea("英語での説明（DBに保存）", initial, 5);
  response.readOnly = step.complete;
  panel.append(label, checklist);
  if (step.complete) return;
  response.addEventListener("input", () => sessionStorage.setItem(draft, response.value));
  const aiFeedbackBox = node("div");
  const actionsRow = node("div", undefined, "track-actions");
  const finish = button("自己評価を完了", () => act(finish, message, async () => {
    if (!response.value.trim() || checks.some((check) => !check.checked)) {
      message.textContent = "説明を書き、評価項目を確認してください。";
      return;
    }
    await send("explain", {response: response.value, self_checked: true});
    sessionStorage.removeItem(draft);
    await resume();
    await hud();
  }));
  const reviewBtn = button("🤖 AI に回答を添削してもらう", () => act(reviewBtn, message, async () => {
    if (!response.value.trim()) {
      message.textContent = "先に説明を入力してください。";
      return;
    }
    message.textContent = "AI が添削中…";
    const result = await api("ai/review", {
      unit: uid,
      prompt: step.prompt,
      rubric: step.rubric,
      response: response.value,
    });
    const box = node("div", undefined, "ai-msg");
    box.append(node("p", `添削 (${result.provider_name})`, "meta"), markdown(result.feedback));
    aiFeedbackBox.replaceChildren(box);
    message.textContent = "";
  }), "button secondary");
  actionsRow.append(finish, reviewBtn);
  panel.append(actionsRow, aiFeedbackBox);
}

function terminal(panel, step, send, message, resume) {
  const draft = `academy-draft-${step.id}`;
  if (step.guide) {
    const details = node("details");
    details.open = true;
    details.append(node("summary", "ハンズオン手順"), markdown(step.guide));
    panel.append(details);
  }
  panel.append(node("p", `確認項目: ${step.check}`, "notice"));
  const initial = step.notes || sessionStorage.getItem(draft) || "";
  const [label, notes] = textarea("端末での実行メモ・出力（任意・DBに保存）", initial, 4);
  notes.readOnly = step.complete;
  const checkLabel = node("label", undefined, "radio");
  const check = node("input");
  check.type = "checkbox";
  check.disabled = step.complete;
  check.checked = step.complete;
  checkLabel.append(check, document.createTextNode(" 自分のターミナルで手順と確認項目を完了した"));
  panel.append(label, checkLabel);
  if (step.complete) return;
  notes.addEventListener("input", () => sessionStorage.setItem(draft, notes.value));
  const finish = button("ハンズオンを完了", () => act(finish, message, async () => {
    if (!check.checked) {
      message.textContent = "確認項目のチェックを入れてください。";
      return;
    }
    await send("terminal", {notes: notes.value, self_checked: true});
    sessionStorage.removeItem(draft);
    await resume();
    await hud();
  }));
  panel.append(finish);
}

function boss(panel, step, send, message, resume) {
  if (step.pass_rule) panel.append(node("p", step.pass_rule, "notice"));
  if (step.complete) {
    panel.append(node("p", "この Boss チャレンジはクリア済みです。", "notice"));
    return;
  }
  const limitSeconds = (step.time_limit_minutes ?? 15) * 60;
  const start = Date.now();
  const timerLabel = node("p", "", "meta");
  const tick = () => {
    const left = Math.max(0, limitSeconds - Math.floor((Date.now() - start) / 1000));
    timerLabel.textContent = `目安時間 · 残り ${minutes(left)}`;
    return left;
  };
  tick();
  const timer = setInterval(() => {
    if (!timerLabel.isConnected || !tick()) clearInterval(timer);
  }, 1000);
  panel.append(timerLabel);

  const selections = [];
  (step.questions ?? []).forEach((question, index) => {
    const group = node("fieldset", undefined, "placement-question");
    group.append(node("legend", `${index + 1}. ${question.title}`));
    if (question.code) group.append(codeBlock(question.code));
    const items = question.choices.map((value, i) => {
      const item = node("label", undefined, "radio");
      const input = node("input");
      input.type = "radio";
      input.name = `boss-q${index}`;
      input.addEventListener("change", () => { selections[index] = i; });
      item.append(input, document.createTextNode(value));
      return item;
    });
    group.append(...items);
    panel.append(group);
  });

  const editors = new Map();
  for (const problem of step.problems ?? []) {
    const box = node("section", undefined, "boss-problem");
    box.append(node("h3", problem.title));
    if (problem.task) box.append(node("p", problem.task));
    const draft = `academy-draft-boss-${step.id}-${problem.id}`;
    const [label, area] = textarea("Python", sessionStorage.getItem(draft) ?? problem.starter, 10, true);
    area.addEventListener("input", () => sessionStorage.setItem(draft, area.value));
    box.append(label);
    panel.append(box);
    editors.set(problem.id, {area, draft});
  }

  const resultBox = node("div");
  resultBox.setAttribute("aria-live", "polite");
  const submit = button("Boss に挑戦", () => act(submit, message, async () => {
    const answers = (step.questions ?? []).map((_, i) => selections[i]);
    if (answers.some((answer) => answer === undefined)) {
      message.textContent = "四択のすべてに回答してください。";
      return;
    }
    const sources = {};
    for (const [id, entry] of editors.entries()) sources[id] = entry.area.value;
    message.textContent = "Boss チャレンジを採点中…";
    const result = await send("boss", {answers, sources});
    resultBox.replaceChildren();
    if (result.status === "unavailable") {
      resultBox.append(output(result.execution));
      message.textContent = "";
      return;
    }
    const summaryText = `四択 ${result.correct} / ${result.questions} 問正解（基準 ${result.minimum_correct} 問） · `
      + (result.complete ? "合格！" : "再挑戦できます。");
    resultBox.append(node("p", summaryText, "notice"));
    for (const exec of result.executions ?? []) resultBox.append(output(exec));
    message.textContent = "";
    if (result.complete) {
      submit.hidden = true;
      for (const entry of editors.values()) sessionStorage.removeItem(entry.draft);
      nextButton(panel, resume);
      await hud();
    }
  }));
  panel.append(submit, resultBox);
}

async function review(view) {
  view._macWide = true;
  let queue = await api("reviews");
  const layout = node("div", undefined, "review-grid");
  const leftCol = node("div", undefined, "review-col");
  const rightCol = node("div", undefined, "review-col");
  const round = card("Review Arena");
  const progress = node("p", "", "meta");
  const questionBox = node("div");
  round.append(progress, questionBox);
  leftCol.append(round);
  layout.append(leftCol, rightCol);
  view.append(layout);
  let combo = 0;
  let answered = 0;
  const start = Date.now();
  function clock() {
    const seconds = Math.max(0, 300 - Math.floor((Date.now() - start) / 1000));
    progress.textContent = `${answered} 問回答 · ${combo} コンボ · 残り ${minutes(seconds)}`;
    return seconds;
  }
  function draw() {
    const retry = !queue.due.length;
    const question = (retry ? queue.retries : queue.due)[0];
    questionBox.replaceChildren();
    clock();
    if (!question) {
      questionBox.append(node("p", answered ? "今日のラウンドが終わりました。" : "今日の復習はありません。"),
        link("Today", "today", "button secondary"));
      return;
    }
    questionBox.append(node("p", question.unit, "meta"), node("h2", question.title));
    if (retry) questionBox.append(node("p", "間違えた問題をもう一度"));
    if (question.code) questionBox.append(codeBlock(question.code));
    const message = status();
    const buttons = choices(questionBox, question.choices, (choice, control) => {
      act(control, message, async () => {
        const result = await api("review", {card: question.id, choice, retry});
        feedback(buttons, choice, result);
        combo = result.correct ? combo + 1 : 0;
        answered += 1;
        clock();
        const next = button("続ける", () => act(next, message, async () => {
          queue = await api("reviews");
          draw();
        }), "button button-mobile-full");
        questionBox.append(next);
        next.focus?.();
        await hud();
      }).then(() => { if (buttons[choice].querySelector(".why")) control.disabled = true; });
    });
    questionBox.append(message);
  }
  draw();
  const timer = setInterval(() => {
    if (!queue.due.length && !queue.retries.length || !progress.isConnected || !clock()) clearInterval(timer);
  }, 1000);

  // Timed Mock Interview / Random Drill section (does not alter FSRS due schedules)
  const mockCard = card("⏱ 模擬演習（5問タイムアタック）", "Mock Drill");
  mockCard.append(node(
    "p",
    "今日の FSRS 復習がない日でも、好きな Stage からランダム 5 問の模擬テストで理解度をチェックできます（復習スケジュールには影響しません）。",
    "meta",
  ));
  const mockControls = node("div", undefined, "path-controls");
  const mockStage = node("select");
  mockStage.setAttribute("aria-label", "模擬演習の Stage を選択");
  for (const [val, label] of [
    ["all", "全 Stage ミックス"],
    ["0", "Stage 0 · CS 入門と開発環境"],
    ["1", "Stage 1 · Python プログラミング"],
    ["2", "Stage 2 · 数学・データ構造・アルゴリズム"],
    ["3", "Stage 3 · Web 開発・データベース・セキュリティ"],
    ["4", "Stage 4 · コンピュータ基礎・OS・ネットワーク"],
    ["5", "Stage 5 · ソフトウェア設計・開発プロセス"],
    ["6", "Stage 6 · Linux・Kubernetes・GPU インフラ運用"],
    ["7", "Stage 7 · システム設計・分散基盤・AI エンジニアリング"],
  ]) {
    const opt = node("option", label);
    opt.value = val;
    mockStage.append(opt);
  }
  const mockMode = node("select");
  mockMode.setAttribute("aria-label", "模擬演習の出題モード");
  for (const [val, label] of [["random", "ランダム 5 問"], ["mistakes", "❌ 間違えた問題だけ集中復習"]]) {
    const opt = node("option", label);
    opt.value = val;
    mockMode.append(opt);
  }
  const mockMsg = status();
  const mockBody = node("div");
  const startMockBtn = button("5問スタート", () => act(startMockBtn, mockMsg, async () => {
    mockMsg.textContent = "問題を抽選中…";
    const data = await api(`mock?stage=${encodeURIComponent(mockStage.value)}&count=5&mode=${encodeURIComponent(mockMode.value)}`);
    mockMsg.textContent = "";
    if (!data.questions?.length) {
      mockBody.replaceChildren(node(
        "p",
        mockMode.value === "mistakes"
          ? "まだ間違えた問題はありません！通常演習を進めると自動で抽出されます。"
          : "選択した Stage には出題可能な問題がありません。",
        "meta",
      ));
      return;
    }
    runMockSession(mockBody, data.questions);
  }));
  mockControls.append(mockStage, mockMode, startMockBtn);
  mockCard.append(mockControls, mockMsg, mockBody);
  rightCol.append(mockCard);

  // Timed Mock Interview Simulator
  const intCard = card("🎯 模擬面接シミュレーター", "Mock Interview");
  intCard.append(node(
    "p",
    "時間制限付きで本番形式の模擬面接（コーディング・システムデザイン・英語技術説明）を練習できます。学習進捗や FSRS スケジュールには影響しません。",
    "meta",
  ));
  const intTabs = node("div", undefined, "pane-tabs");
  const intMsg = status();
  const intBody = node("div");
  let intKind = "coding";
  const intDefs = [
    ["coding", "💻 Coding 30分"],
    ["system_design", "🏛 System Design 45分"],
    ["explain", "🗣 英語技術説明 15分"],
  ];
  const intBtns = intDefs.map(([k, lbl]) => {
    const b = button(lbl, () => {
      intKind = k;
      for (const [key, el] of intBtns) el.setAttribute("aria-selected", key === intKind ? "true" : "false");
    }, "pane-tab");
    b.setAttribute("aria-selected", k === intKind ? "true" : "false");
    intTabs.append(b);
    return [k, b];
  });
  const startIntBtn = button("模擬面接を開始", () => act(startIntBtn, intMsg, async () => {
    intMsg.textContent = "問題セットを準備中…";
    const data = await api(`mock/interview?kind=${encodeURIComponent(intKind)}&stage=all`);
    intMsg.textContent = "";
    renderMockInterview(intBody, data);
  }));
  intCard.append(intTabs, startIntBtn, intMsg, intBody);
  rightCol.append(intCard);
}

function renderMockInterview(container, data) {
  const startedAt = Date.now();
  const limitSec = (data.time_limit_minutes ?? 30) * 60;
  const clockEl = node("p", "", "notice");
  const updateClock = () => {
    const left = Math.max(0, limitSec - Math.floor((Date.now() - startedAt) / 1000));
    clockEl.textContent = `⏱ 残り時間 ${minutes(left)}（制限 ${data.time_limit_minutes} 分）`;
    return left;
  };
  updateClock();
  const timer = setInterval(() => {
    if (!clockEl.isConnected || !updateClock()) {
      if (typeof clearInterval === "function") clearInterval(timer);
    }
  }, 1000);
  const body = node("div", undefined, "interview-body");

  if (data.kind === "coding") {
    if (!data.problems?.length) {
      container.replaceChildren(node("p", "出題可能なコーディング問題が見つかりません。", "meta"));
      return;
    }
    for (const [idx, prob] of data.problems.entries()) {
      const box = node("section", undefined, "boss-problem");
      box.append(
        node("p", `Stage ${prob.stage} · ${prob.unit_title}`, "meta"),
        node("h3", `Q${idx + 1}. ${prob.title}`),
        ...(prob.task ? [node("p", prob.task)] : []),
      );
      const [edBox, area] = textarea("Python 3", prob.starter, 10, true);
      const pMsg = status();
      const resSlot = node("div");
      const testBtn = button("✓ Docker でテスト", () => act(testBtn, pMsg, async () => {
        pMsg.textContent = "採点中…";
        const r = await api("mock/run", {problem_id: prob.id, action: "tests", source: area.value});
        resSlot.replaceChildren(output(r.execution, {stepType: "code", complete: r.complete}));
        pMsg.textContent = r.complete ? "✓ 合格！" : "テスト結果を確認してください。";
      }), "button button-sm");
      box.append(edBox, testBtn, pMsg, resSlot);
      body.append(box);
    }
  } else if (data.kind === "system_design") {
    const scenarios = data.scenarios ?? [];
    const sel = node("select");
    for (const s of scenarios) {
      const opt = node("option", s.title);
      opt.value = s.id;
      sel.append(opt);
    }
    const cardSlot = node("div");
    function drawScenario() {
      const sc = scenarios.find((s) => s.id === sel.value) ?? scenarios[0];
      if (!sc) return;
      const rub = node("ul", undefined, "rubric");
      for (const r of sc.rubric) {
        const lbl = node("label", undefined, "radio");
        const chk = node("input");
        chk.type = "checkbox";
        lbl.append(chk, document.createTextNode(r));
        const li = node("li");
        li.append(lbl);
        rub.append(li);
      }
      const [wLabel, wArea] = textarea("設計ワークシート（要件・容量試算・API・データモデル・ボトルネック対策）", "", 10);
      const fbMsg = status();
      const fbSlot = node("div");
      const aiBtn = button("🤖 AI 面接官に講評してもらう", () => act(aiBtn, fbMsg, async () => {
        if (!wArea.value.trim()) {
          fbMsg.textContent = "先に設計メモを入力してください。";
          return;
        }
        fbMsg.textContent = "AI が講評中…";
        const res = await api("ai/review", {
          unit: sc.unit_id, prompt: sc.prompt, rubric: sc.rubric, response: wArea.value,
        });
        const fb = node("div", undefined, "ai-msg");
        fb.append(node("p", `講評 (${res.provider_name})`, "meta"), markdown(res.feedback));
        fbSlot.replaceChildren(fb);
        fbMsg.textContent = "";
      }), "button button-sm secondary");
      cardSlot.replaceChildren(
        node("h3", sc.title),
        node("p", sc.prompt),
        link("参考ユニットの Study Guide を開く", `reference/${sc.unit_id}`, "button button-sm secondary"),
        wLabel, rub, aiBtn, fbMsg, fbSlot,
      );
    }
    sel.addEventListener("change", drawScenario);
    drawScenario();
    body.append(sel, cardSlot);
  } else {
    for (const [idx, pr] of (data.prompts ?? []).entries()) {
      const box = node("section", undefined, "boss-problem");
      const headRow = node("div", undefined, "card-head-row");
      headRow.append(node("h3", `Q${idx + 1}. ${pr.title} (Stage ${pr.stage})`));
      if (canSpeak()) headRow.append(makeSpeakButton(pr.prompt, "🔊 質問を読み上げる"));
      const rub = node("ul", undefined, "rubric");
      for (const r of pr.rubric) rub.append(node("li", `• ${r}`));
      const [aLabel, aArea] = textarea("英語での回答（2〜4文）", "", 4);
      const aMsg = status();
      const aSlot = node("div");
      const revBtn = button("🤖 AI に英語添削してもらう", () => act(revBtn, aMsg, async () => {
        if (!aArea.value.trim()) {
          aMsg.textContent = "回答を入力してください。";
          return;
        }
        aMsg.textContent = "添削中…";
        const res = await api("ai/review", {
          unit: pr.unit_id, prompt: pr.prompt, rubric: pr.rubric, response: aArea.value,
        });
        const fb = node("div", undefined, "ai-msg");
        fb.append(node("p", `添削 (${res.provider_name})`, "meta"), markdown(res.feedback));
        aSlot.replaceChildren(fb);
        aMsg.textContent = "";
      }), "button button-sm secondary");
      box.append(headRow, node("p", pr.prompt), rub, aLabel, revBtn, aMsg, aSlot);
      body.append(box);
    }
  }
  container.replaceChildren(clockEl, body);
}

function runMockSession(container, questions) {
  let idx = 0;
  let score = 0;
  const missed = [];
  const startedAt = Date.now();
  const statusLine = node("p", "", "meta");
  const stageBox = node("div");
  container.replaceChildren(statusLine, stageBox);

  function elapsed() {
    return Math.max(0, Math.floor((Date.now() - startedAt) / 1000));
  }
  function updateClock() {
    const left = Math.max(0, 300 - elapsed());
    statusLine.textContent = `問題 ${Math.min(idx + 1, questions.length)} / ${questions.length} · 正解 ${score} · 残り ${minutes(left)}`;
    return left;
  }
  const stopTimer = () => {
    if (typeof clearInterval === "function") clearInterval(timer);
  };
  const timer = setInterval(() => {
    if (!statusLine.isConnected || idx >= questions.length || !updateClock()) stopTimer();
  }, 1000);

  function showQuestion() {
    if (idx >= questions.length) {
      stopTimer();
      const pct = Math.round((100 * score) / questions.length);
      statusLine.textContent = `完了 · 所要時間 ${minutes(elapsed())}`;
      const summary = node("div", undefined, "mock-summary");
      summary.append(
        node("h2", `スコア: ${score} / ${questions.length}（正答率 ${pct}%）`),
        node("p", pct >= 80 ? "素晴らしい理解度です！" : "間違えた単元の Study Guide を振り返ってみましょう。", "meta"),
      );
      if (missed.length) {
        const list = node("div", undefined, "track-actions");
        const seen = new Set();
        for (const item of missed) {
          if (seen.has(item.unit_id)) continue;
          seen.add(item.unit_id);
          list.append(link(`復習: ${item.unit_title}`, `reference/${item.unit_id}`, "button button-sm secondary"));
        }
        summary.append(list);
      }
      stageBox.replaceChildren(summary);
      return;
    }
    updateClock();
    const q = questions[idx];
    const box = node("div");
    box.append(node("p", `Stage ${q.stage} · ${q.unit_title}`, "meta"), node("h3", q.title));
    if (q.code) box.append(codeBlock(q.code));
    const qMsg = status();
    const btns = choices(box, q.choices, (chosen) => {
      const ok = chosen === q.answer;
      if (ok) score += 1;
      else missed.push(q);
      feedback(btns, chosen, {answer: q.answer, correct: ok, why: q.why});
      qMsg.textContent = ok ? "正解！" : "不正解 — 解説を確認しましょう。";
      const next = button(idx + 1 < questions.length ? "次の問題 →" : "結果を見る", () => {
        idx += 1;
        showQuestion();
      }, "button button-mobile-full");
      box.append(next);
    });
    box.append(qMsg);
    stageBox.replaceChildren(box);
  }
  showQuestion();
}

async function placement(view, uid) {
  const url = `placement?unit=${encodeURIComponent(uid)}`;
  const data = await api(url);
  const panel = card(data.unit, "Placement");
  const message = status();
  const resultBox = node("div");
  const actions = node("div", undefined, "actions");
  function showResult(result, canSkip, skipped) {
    resultBox.replaceChildren();
    actions.replaceChildren();
    if (result?.passed) {
      const summary = skipped ? "スキップを選択済み" : canSkip ? "合格 · スキップ候補" : "合格";
      resultBox.append(node("p", `${result.correct} / ${result.questions} 問正解 · ${summary}`, "notice"));
    } else if (result && "correct" in result) {
      resultBox.append(node("p", `${result.correct} / ${result.questions} 問正解 · 再挑戦できます。`, "notice"));
    }
    if (result?.execution) resultBox.append(output(result.execution));
    if (canSkip) {
      const skip = button("このユニットをスキップする", () => act(skip, message, async () => {
        await api("placement/skip", {unit: uid});
        showResult(result, false, true);
        message.textContent = "今日から1日2枚ずつ、このユニットの四択が復習に追加されます。";
      }), "button secondary");
      actions.append(skip);
    }
  }
  panel.append(node("p", `四択${data.questions.length}問とコード課題1問に取り組みます。合格ラインは四択${data.minimum_correct}問以上の正解とコード課題の合格です。`));
  const selections = [];
  data.questions.forEach((question, index) => {
    const group = node("fieldset", undefined, "placement-question");
    group.append(node("legend", `${index + 1}. ${question.title}`));
    if (question.code) group.append(codeBlock(question.code));
    const items = question.choices.map((value, i) => {
      const item = node("label", undefined, "radio");
      const input = node("input");
      input.type = "radio";
      input.name = `q${index}`;
      input.addEventListener("change", () => { selections[index] = i; });
      item.append(input, document.createTextNode(value));
      return item;
    });
    group.append(...items);
    panel.append(group);
  });
  const [label, source] = textarea(data.title, data.starter, 10, true);
  const submit = button("診断を提出", () => act(submit, message, async () => {
    const answers = data.questions.map((_, i) => selections[i]);
    if (answers.some((answer) => answer === undefined)) {
      message.textContent = "四択のすべてに回答してください。";
      return;
    }
    message.textContent = "診断のコードを Docker で実行中…";
    const result = await api("placement", {unit: uid, answers, source: source.value});
    const placementState = await api(url);
    showResult({...placementState.result, execution: result.execution}, placementState.can_skip, placementState.skipped);
    message.textContent = "";
  }));
  showResult(data.result, data.can_skip, data.skipped);
  panel.append(label, submit, message, resultBox, actions, link("Path に戻る", "path", "button secondary"));
  view.append(panel);
}

async function backups(view) {
  const panel = card("バックアップと復元");
  const message = status();
  const existing = node("div");
  const create = button("バックアップを作成", () => act(create, message, async () => {
    const saved = await api("backup", {});
    message.textContent = `保存しました · ${saved.backup}`;
    await refresh();
  }));
  async function refresh() {
    const {backups: ids} = await api("backups");
    existing.replaceChildren(node("h2", "保存済みバックアップ"));
    if (!ids.length) {
      existing.append(node("p", "バックアップはまだありません。"));
      return;
    }
    const label = node("label", "復元するバックアップ");
    const select = node("select");
    for (const id of ids) {
      const option = node("option", id);
      option.value = id;
      select.append(option);
    }
    const restore = button("復元する", () => {
      if (!confirm("選んだバックアップに復元しますか？ 現在のデータは先に別のバックアップへ保存されます。")) return;
      act(restore, message, async () => {
        const result = await api("restore", {backup: select.value, confirm: true});
        for (const key of Object.keys(sessionStorage)) {
          if (key.startsWith("academy-draft-")) sessionStorage.removeItem(key);
        }
        message.textContent = `復元しました。${result.saved_previous ? ` 復元前のバックアップ · ${result.saved_previous}` : ""}`;
        await refresh();
        await hud();
      });
    }, "button secondary");
    label.append(select);
    existing.append(label, restore);
  }
  panel.append(node("p", "学習履歴と復習予定をこの Mac に保存します。"), create, message, existing);
  view.append(panel);
  await refresh();
}

const SUPPLEMENT_KINDS = [
  ["deep_dive", "🇯🇵 日本語深掘り"],
  ["diagram", "📊 図解・トレース"],
  ["interview", "🎯 面接・実務"],
  ["english", "🔤 英語表現"],
];
const DIFFICULTY_LABELS = {basic: "基礎", standard: "標準", advanced: "応用"};

function renderSupplementCard(item, {onDelete, unitTitle} = {}) {
  const box = node("article", undefined, "supplement-card");
  const head = node("div", undefined, "card-head-row");
  const left = node("div");
  left.append(node("h3", item.title));
  const metaParts = [item.provider, item.created_at?.slice(0, 10)].filter(Boolean);
  if (unitTitle) metaParts.unshift(unitTitle);
  if (metaParts.length) left.append(node("span", metaParts.join(" · "), "meta"));
  head.append(left);
  if (onDelete) {
    const del = button("削除", async () => {
      del.disabled = true;
      try {
        await api("ai/supplement/delete", {id: item.id});
        onDelete(item.id);
      } finally {
        del.disabled = false;
      }
    }, "button button-sm secondary");
    head.append(del);
  }
  box.append(head, markdown(item.body));
  return box;
}

function renderDrillCard(drill, {onDelete, unitTitle} = {}) {
  const def = drill.definition ?? {};
  const box = node("article", undefined, "drill-card");
  const head = node("div", undefined, "card-head-row");
  const titleWrap = node("div");
  const statusBadge = node("span", drill.completed ? "✓ 完了" : DIFFICULTY_LABELS[drill.difficulty] ?? "標準",
    drill.completed ? "provider-badge ready" : "provider-badge");
  titleWrap.append(node("h3", drill.title || def.title || "AI ドリル"), statusBadge);
  if (unitTitle) titleWrap.append(node("span", ` · ${unitTitle}`, "meta"));
  head.append(titleWrap);
  if (onDelete) {
    const del = button("削除", async () => {
      del.disabled = true;
      try {
        await api("ai/drill/delete", {id: drill.id});
        onDelete(drill.id);
      } finally {
        del.disabled = false;
      }
    }, "button button-sm secondary");
    head.append(del);
  }
  box.append(head);
  const msg = status();
  const markDone = () => {
    drill.completed = true;
    statusBadge.textContent = "✓ 完了";
    statusBadge.className = "provider-badge ready";
  };

  if (drill.kind === "quiz") {
    if (def.prompt) box.append(markdown(def.prompt));
    if (def.code) box.append(codeBlock(def.code));
    const choiceTexts = (def.choices ?? []).map((c) => c.text);
    const feedbackData = {answer: def.answer, why: (def.choices ?? []).map((c) => c.why)};
    const btns = choices(box, choiceTexts, (chosen) => act(btns[chosen], msg, async () => {
      const ok = chosen === def.answer;
      feedback(btns, chosen, {...feedbackData, correct: ok});
      msg.textContent = ok ? "正解です！" : "解説を確認してください。";
      await api("ai/drill/complete", {id: drill.id});
      markDone();
    }));
    box.append(msg);
    return box;
  }

  if (drill.kind === "code") {
    if (def.task) box.append(markdown(def.task));
    const [edLabel, area] = textarea("Python 3 (AI ドリル)", def.starter ?? "", 8, true);
    const [inLabel, stdinArea] = textarea("標準入力（▶ Run 用）", "", 2);
    const resultBox = node("div");
    const runBtn = button("▶ Run", () => act(runBtn, msg, async () => {
      msg.textContent = "Docker で実行中…";
      const res = await api("ai/drill/run", {
        id: drill.id, action: "run", source: area.value, stdin: stdinArea.value,
      });
      resultBox.replaceChildren(output(res.execution, {stepType: "code", complete: false}));
      msg.textContent = "";
    }), "button button-sm secondary");
    const testBtn = button("✓ Run tests", () => act(testBtn, msg, async () => {
      msg.textContent = "Docker でテスト実行中…";
      const res = await api("ai/drill/run", {id: drill.id, action: "tests", source: area.value});
      resultBox.replaceChildren(output(res.execution, {stepType: "code", complete: res.complete}));
      msg.textContent = res.complete ? "すべてのテストに合格しました！" : "テストが失敗しました。";
      if (res.complete) markDone();
    }), "button button-sm");
    const actions = node("div", undefined, "ide-head-actions");
    actions.append(runBtn, testBtn);

    let hintIdx = 0;
    const hintList = node("ol", undefined, "hints");
    if (Array.isArray(def.hints) && def.hints.length) {
      const hintBtn = button("ヒントを見る", () => {
        if (hintIdx < def.hints.length) {
          hintList.append(node("li", def.hints[hintIdx]));
          hintIdx += 1;
        }
        if (hintIdx >= def.hints.length) hintBtn.hidden = true;
      }, "button button-sm secondary");
      actions.append(hintBtn);
    }
    const solSlot = node("div");
    if (def.solution || def.explanation) {
      const solBtn = button("模範解答を表示", () => {
        solSlot.replaceChildren(
          ...(def.solution ? [codeBlock(def.solution)] : []),
          ...(def.explanation ? [markdown(def.explanation)] : []),
        );
        solBtn.hidden = true;
      }, "button button-sm secondary");
      actions.append(solBtn);
    }
    box.append(edLabel, inLabel, actions, msg, hintList, resultBox, solSlot);
    return box;
  }

  // explain drill
  if (def.prompt) box.append(markdown(def.prompt));
  const rubricList = node("ul", undefined, "rubric");
  const checks = (def.rubric ?? []).map((criterion) => {
    const item = node("li");
    const lbl = node("label", undefined, "radio");
    const chk = node("input");
    chk.type = "checkbox";
    chk.checked = Boolean(drill.completed);
    lbl.append(chk, document.createTextNode(criterion));
    item.append(lbl);
    rubricList.append(item);
    return chk;
  });
  const [ansLabel, ansArea] = textarea("あなたの回答・設計メモ", "", 4);
  const aiSlot = node("div");
  const actions = node("div", undefined, "track-actions");
  const doneBtn = button("自己評価で完了", () => act(doneBtn, msg, async () => {
    if (!ansArea.value.trim() || checks.some((c) => !c.checked)) {
      msg.textContent = "回答を入力し、評価観点を確認してください。";
      return;
    }
    await api("ai/drill/complete", {id: drill.id});
    markDone();
    msg.textContent = "完了として記録しました！";
  }), "button button-sm");
  const reviewBtn = button("🤖 AI に添削してもらう", () => act(reviewBtn, msg, async () => {
    if (!ansArea.value.trim()) {
      msg.textContent = "先に回答を入力してください。";
      return;
    }
    msg.textContent = "AI が添削中…";
    const res = await api("ai/review", {
      unit: drill.unit_id,
      prompt: def.prompt ?? drill.title,
      rubric: def.rubric ?? [],
      response: ansArea.value,
    });
    const fb = node("div", undefined, "ai-msg");
    fb.append(node("p", `添削 (${res.provider_name})`, "meta"), markdown(res.feedback));
    aiSlot.replaceChildren(fb);
    msg.textContent = "";
  }), "button button-sm secondary");
  const modelSlot = node("div");
  if (def.model_answer) {
    const modelBtn = button("模範解答例を見る", () => {
      modelSlot.replaceChildren(markdown(def.model_answer));
      modelBtn.hidden = true;
    }, "button button-sm secondary");
    actions.append(doneBtn, reviewBtn, modelBtn);
  } else {
    actions.append(doneBtn, reviewBtn);
  }
  box.append(rubricList, ansLabel, actions, msg, aiSlot, modelSlot);
  return box;
}

function buildPlayAiDrawer(uid, unitTitle, getContext) {
  const wrap = node("section", undefined, "ai-drawer");
  const head = node("div", undefined, "ai-drawer-head");
  const providerPill = node("span", "接続状態を確認中…", "meta");
  head.append(node("h2", `🤖 AI 学習アシスタント · ${unitTitle}`), providerPill);
  const msg = status();
  const miniTabs = node("div", undefined, "pane-tabs");
  const slot = node("div");
  wrap.append(head, msg, miniTabs, slot);

  let mode = "ask";
  let loaded = null;
  const tabDefs = [["ask", "💬 質問する"], ["sup", "✨ 補足を作成"], ["drill", "🧩 問題を作成"]];
  const tabBtns = tabDefs.map(([key, label]) => {
    const btn = button(label, () => { mode = key; drawBody(); }, "pane-tab");
    miniTabs.append(btn);
    return [key, btn];
  });

  function renderMessages(listBox, messages) {
    if (!messages.length) {
      listBox.replaceChildren(node("p", "この単元の質問履歴はまだありません。下のチップや自由質問から聞けます。", "meta"));
      return;
    }
    listBox.replaceChildren(...messages.map((m) => {
      const bubble = node("div", undefined, `ai-msg ${m.role === "user" ? "user" : ""}`);
      const meta = node("div", undefined, "ai-msg-meta");
      meta.append(node("span", m.role === "user" ? "あなた" : `AI (${m.provider || "tutor"})`),
        node("span", m.created_at?.slice(11, 16) ?? ""));
      bubble.append(meta, markdown(m.body));
      return bubble;
    }));
  }

  function drawBody() {
    for (const [key, btn] of tabBtns) btn.setAttribute("aria-selected", key === mode ? "true" : "false");
    if (!loaded) {
      slot.replaceChildren(node("p", "読み込み中…", "meta"));
      return;
    }
    if (mode === "ask") {
      const chatBox = node("div", undefined, "ai-chat");
      renderMessages(chatBox, loaded.unit.messages);
      const chips = node("div", undefined, "ai-chips");
      const quickPrompts = [
        ["たとえ話で解説", "この単元の要点を初心者向けに身近なたとえ話でかみ砕いて教えてください。"],
        ["今のコード/エラー解説", "今開いているステップや私のコード・エラー出力を見て、考え方と次のヒントを教えてください。"],
        ["面接・実務ポイント", "この単元で技術面接や実務において特に問われる落とし穴・トレードオフを教えてください。"],
        ["英語で説明するコツ", "この内容を英語で簡潔に説明するフレーズ例を3つ教えてください。"],
      ];
      const [, qArea] = textarea("質問（現在のステップ・コード・実行結果も自動で共有されます）", "", 2);
      for (const [chipLabel, promptText] of quickPrompts) {
        chips.append(button(chipLabel, () => {
          qArea.value = promptText;
          askBtn.click();
        }, "ai-chip"));
      }
      const row = node("div", undefined, "track-actions");
      const askBtn = button("送信", () => act(askBtn, msg, async () => {
        if (!qArea.value.trim()) {
          msg.textContent = "質問を入力してください。";
          return;
        }
        const ctx = getContext();
        msg.textContent = "AI が回答を作成中…";
        const res = await api("ai/ask", {
          unit: uid,
          question: qArea.value,
          step: ctx.step,
          code: ctx.code,
          output: ctx.output,
        });
        loaded.unit.messages = res.messages;
        qArea.value = "";
        msg.textContent = "";
        renderMessages(chatBox, loaded.unit.messages);
      }), "button button-sm");
      const clearBtn = button("履歴をクリア", () => act(clearBtn, msg, async () => {
        await api("ai/clear", {unit: uid});
        loaded.unit.messages = [];
        renderMessages(chatBox, []);
      }), "button button-sm secondary");
      row.append(askBtn, clearBtn);
      slot.replaceChildren(chips, chatBox, qArea, row);
    } else if (mode === "sup") {
      const bar = node("div", undefined, "ai-gen-bar");
      const focusInput = node("input", undefined, "ai-input");
      focusInput.type = "text";
      focusInput.placeholder = "特定のテーマ（任意：例 ポインタ図解 / 再帰スタック）";
      const outBox = node("div");
      bar.append(focusInput);
      for (const [kindKey, label] of SUPPLEMENT_KINDS) {
        const genBtn = button(label, () => act(genBtn, msg, async () => {
          msg.textContent = "補足ノートを生成中…";
          const created = await api("ai/supplement", {
            unit: uid, kind: kindKey, focus: focusInput.value.trim(),
          });
          loaded.unit.supplements.unshift(created);
          msg.textContent = "Study Guide の「✨ 補足ノート」に保存しました！";
          outBox.replaceChildren(renderSupplementCard(created));
        }), "button button-sm secondary");
        bar.append(genBtn);
      }
      slot.replaceChildren(bar, outBox, link("Study Guide で全体を見る", `reference/${uid}`, "button button-sm secondary"));
    } else {
      const bar = node("div", undefined, "ai-gen-bar");
      const kindSel = node("select");
      for (const [k, l] of [["quiz", "4択クイズ"], ["code", "Python コード問題"], ["explain", "設計・説明ドリル"]]) {
        const opt = node("option", l);
        opt.value = k;
        kindSel.append(opt);
      }
      const diffSel = node("select");
      for (const [k, l] of [["basic", "基礎"], ["standard", "標準"], ["advanced", "応用"]]) {
        const opt = node("option", l);
        opt.value = k;
        diffSel.append(opt);
      }
      diffSel.value = "standard";
      const focusInput = node("input", undefined, "ai-input");
      focusInput.type = "text";
      focusInput.placeholder = "出題テーマ（任意：例 境界値 / 計算量）";
      const outBox = node("div");
      const genBtn = button("✨ 問題を作成", () => act(genBtn, msg, async () => {
        msg.textContent = "AI が問題を作成中（完了後そのまま解けます）…";
        const created = await api("ai/generate", {
          unit: uid, kind: kindSel.value, difficulty: diffSel.value, focus: focusInput.value.trim(),
        });
        loaded.unit.drills.unshift(created);
        msg.textContent = "追加問題を作成・保存しました！";
        outBox.replaceChildren(renderDrillCard(created));
      }), "button button-sm");
      bar.append(kindSel, diffSel, focusInput, genBtn);
      slot.replaceChildren(bar, outBox, link("保存済みの追加問題をすべて見る", `reference/${uid}`, "button button-sm secondary"));
    }
  }

  Promise.all([api("ai/status"), api(`ai/unit?unit=${encodeURIComponent(uid)}`)]).then(([st, unitData]) => {
    loaded = {status: st, unit: unitData};
    providerPill.replaceChildren(
      st.resolved_name
        ? document.createTextNode(`接続先: ${st.resolved_name} `)
        : document.createTextNode("AI 未接続 · "),
      link(st.resolved_name ? "設定変更" : "AI 設定へ", "ai", "topbar-link"),
    );
    drawBody();
  }).catch((error) => {
    msg.textContent = error.message;
  });

  drawBody();
  return wrap;
}

async function reference(view, uid) {
  view._macWide = true;
  const data = await api(`reference?unit=${encodeURIComponent(uid)}`);
  const panel = card(data.title, "Study Guide");
  if (data.estimated_minutes || (Array.isArray(data.skills) && data.skills.length)) {
    const metaBar = node("div", undefined, "skill-tags");
    if (data.estimated_minutes) metaBar.append(node("span", `⏱ 目安 約${data.estimated_minutes}分`, "provider-badge ready"));
    for (const sk of data.skills ?? []) metaBar.append(node("span", sk, "provider-badge"));
    panel.append(metaBar);
  }
  if (Array.isArray(data.objectives) && data.objectives.length) {
    const objBox = node("div", undefined, "objectives-box");
    objBox.append(node("strong", "🎯 この単元で達成すること"));
    const ul = node("ul");
    for (const obj of data.objectives) ul.append(node("li", obj));
    objBox.append(ul);
    panel.append(objBox);
  }
  const topActions = node("div", undefined, "track-actions");
  let isBookmarked = Boolean(data.bookmarked);
  const bmBtn = button(isBookmarked ? "★ ブックマーク済み" : "☆ お気に入りに追加", async () => {
    bmBtn.disabled = true;
    try {
      const res = await api("bookmark", {unit: uid});
      isBookmarked = res.bookmarked;
      bmBtn.textContent = isBookmarked ? "★ ブックマーク済み" : "☆ お気に入りに追加";
      bmBtn.className = isBookmarked ? "button secondary active" : "button secondary";
    } finally {
      bmBtn.disabled = false;
    }
  }, "button secondary");
  topActions.append(link("このユニットの問題を解く (Play)", `play/${uid}`), bmBtn, link("AI 設定 (#ai)", "ai", "button secondary"));
  panel.append(topActions);

  let supplements = [...(data.supplements ?? [])];
  let drills = [...(data.drills ?? [])];
  let savedNote = data.note ?? "";

  const tabs = node("div", undefined, "pane-tabs");
  tabs.setAttribute("role", "tablist");
  const slot = node("div");
  const panes = [];
  if (data.lesson) {
    const p = node("div");
    const slides = splitLessonSlides(data.lesson);
    const initialSlideIdx = pendingReferenceSlide;
    pendingReferenceSlide = null;
    let slideMode = initialSlideIdx !== null;
    const modeRow = node("div", undefined, "track-actions");
    const bodyBox = node("div");
    const toggleBtn = button(slideMode ? "📄 全文表示に戻す" : "📽 スライド表示", () => {
      slideMode = !slideMode;
      drawLesson();
    }, "button button-sm secondary");
    function drawLesson() {
      toggleBtn.textContent = slideMode ? "📄 全文表示に戻す" : `📽 スライド表示 (${slides.length}枚)`;
      if (slideMode && slides.length) {
        const deck = renderSlideDeck(slides, {
          initialIndex: initialSlideIdx ?? 0,
          title: data.title,
        });
        bodyBox.replaceChildren(deck.el);
      } else {
        bodyBox.replaceChildren(markdown(data.lesson));
      }
    }
    modeRow.append(toggleBtn);
    drawLesson();
    p.append(modeRow, bodyBox);
    panes.push(["lesson", () => "📖 レッスン解説", p]);
  }
  if (data.handson) {
    const p = node("div");
    p.append(markdown(data.handson));
    panes.push(["handson", () => "🛠 ハンズオン手順", p]);
  }
  if (data.vocab?.length) {
    const p = node("div", undefined, "vocab-list");
    for (const term of data.vocab) {
      const item = node("div", undefined, "vocab-item");
      const headRow = node("div", undefined, "vocab-head-row");
      headRow.append(node("strong", term.en));
      if (canSpeak()) headRow.append(makeSpeakButton(term.en));
      item.append(headRow, node("span", term.ja));
      p.append(item);
    }
    panes.push(["vocab", () => `🔤 英単語 (${data.vocab.length})`, p]);
  }

  // Personal Note pane (100% offline Markdown notebook per unit)
  const notePane = node("div");
  const noteMsg = status();
  const [noteLabel, noteArea] = textarea("自分用の学習メモ（Markdown 対応・ローカル DB に保存）", savedNote, 6);
  const notePreview = node("div", undefined, "note-preview");
  function renderNotePreview() {
    if (!noteArea.value.trim()) {
      notePreview.replaceChildren(node("p", "メモを入力するとここにプレビューが表示されます。", "meta"));
    } else {
      notePreview.replaceChildren(node("p", "プレビュー", "meta"), markdown(noteArea.value));
    }
  }
  noteArea.addEventListener("input", renderNotePreview);
  renderNotePreview();
  const saveNoteBtn = button("メモを保存", () => act(saveNoteBtn, noteMsg, async () => {
    const res = await api("note", {unit: uid, body: noteArea.value});
    savedNote = res.body;
    noteMsg.textContent = savedNote ? "メモを保存しました。" : "メモをクリアしました。";
    updateTabLabels();
  }), "button button-sm");
  notePane.append(noteLabel, saveNoteBtn, noteMsg, notePreview);
  panes.push(["note", () => savedNote ? "📝 メモあり" : "📝 自分のメモ", notePane]);

  // Supplements pane (offline saved + optional AI generator)
  const supPane = node("div");
  const supMsg = status();
  const supBar = node("div", undefined, "ai-gen-bar");
  const supFocus = node("input", undefined, "ai-input");
  supFocus.type = "text";
  supFocus.placeholder = "AI に補足してほしい観点（任意）";
  supBar.append(supFocus);
  const supList = node("div", undefined, "supplement-list");
  function drawSupList() {
    if (!supplements.length) {
      supList.replaceChildren(node("p", "補足ノートはまだありません。必要なときだけ上のボタンから AI に生成・保存できます。", "meta"));
    } else {
      supList.replaceChildren(...supplements.map((item) => renderSupplementCard(item, {
        onDelete: (id) => {
          supplements = supplements.filter((s) => s.id !== id);
          updateTabLabels();
          drawSupList();
        },
      })));
    }
  }
  for (const [kindKey, label] of SUPPLEMENT_KINDS) {
    const btn = button(label, () => act(btn, supMsg, async () => {
      supMsg.textContent = "AI が補足ノートを作成中…";
      const created = await api("ai/supplement", {unit: uid, kind: kindKey, focus: supFocus.value.trim()});
      supplements.unshift(created);
      supFocus.value = "";
      supMsg.textContent = "保存しました（次回からオフラインでいつでも読めます）。";
      updateTabLabels();
      drawSupList();
    }), "button button-sm secondary");
    supBar.append(btn);
  }
  supPane.append(supBar, supMsg, supList);
  panes.push(["supplements", () => `✨ 補足ノート (${supplements.length})`, supPane]);

  // Drills pane (offline saved + optional AI generator)
  const drillPane = node("div");
  const drillMsg = status();
  const drillBar = node("div", undefined, "ai-gen-bar");
  const drillKind = node("select");
  for (const [k, l] of [["quiz", "4択クイズ"], ["code", "Python コード問題"], ["explain", "設計・説明ドリル"]]) {
    const opt = node("option", l);
    opt.value = k;
    drillKind.append(opt);
  }
  const drillDiff = node("select");
  for (const [k, l] of [["basic", "基礎"], ["standard", "標準"], ["advanced", "応用"]]) {
    const opt = node("option", l);
    opt.value = k;
    drillDiff.append(opt);
  }
  drillDiff.value = "standard";
  const drillFocus = node("input", undefined, "ai-input");
  drillFocus.type = "text";
  drillFocus.placeholder = "追加したい問題テーマ（任意）";
  const drillList = node("div", undefined, "drill-list");
  function drawDrillList() {
    if (!drills.length) {
      drillList.replaceChildren(node("p", "保存済みの AI 追加問題はまだありません。上の「✨ 問題を作成」で練習問題を追加できます。", "meta"));
    } else {
      drillList.replaceChildren(...drills.map((d) => renderDrillCard(d, {
        onDelete: (id) => {
          drills = drills.filter((x) => x.id !== id);
          updateTabLabels();
          drawDrillList();
        },
      })));
    }
  }
  const genDrillBtn = button("✨ 問題を作成", () => act(genDrillBtn, drillMsg, async () => {
    drillMsg.textContent = "AI が練習問題を作成中…";
    const created = await api("ai/generate", {
      unit: uid, kind: drillKind.value, difficulty: drillDiff.value, focus: drillFocus.value.trim(),
    });
    drills.unshift(created);
    drillFocus.value = "";
    drillMsg.textContent = "問題を作成・保存しました！";
    updateTabLabels();
    drawDrillList();
  }), "button button-sm");
  drillBar.append(drillKind, drillDiff, drillFocus, genDrillBtn);
  drillPane.append(drillBar, drillMsg, drillList);
  panes.push(["drills", () => `🧩 追加問題 (${drills.length})`, drillPane]);

  if (Array.isArray(data.references) && data.references.length) {
    const refPane = node("div", undefined, "ref-list");
    const kindLabels = {
      official_doc: "公式ドキュメント",
      course: "コース",
      external_course: "外部コース",
      practice: "練習問題",
      external_practice: "外部練習問題",
      reference: "参考資料",
    };
    for (const ref of data.references) {
      const row = node("div", undefined, "ref-row");
      const badge = node("span", kindLabels[ref.kind] ?? ref.kind, "provider-badge");
      const a = node("a", ref.title);
      a.href = ref.url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      row.append(badge, a);
      refPane.append(row);
    }
    panes.push(["refs", () => `🔗 公式資料・練習 (${data.references.length})`, refPane]);
  }

  let active = panes[0]?.[0] ?? "";
  const btns = panes.map(([key, getLabel]) => {
    const tab = button(getLabel(), () => { active = key; draw(); }, "pane-tab");
    tab.setAttribute("role", "tab");
    tabs.append(tab);
    return [key, getLabel, tab];
  });
  function updateTabLabels() {
    for (const [, getLabel, tab] of btns) tab.textContent = getLabel();
  }
  function draw() {
    for (const [key, , tab] of btns) tab.setAttribute("aria-selected", key === active ? "true" : "false");
    const found = panes.find(([key]) => key === active);
    if (found) slot.replaceChildren(found[2]);
  }
  drawSupList();
  drawDrillList();
  if (panes.length) {
    draw();
    panel.append(tabs, slot);
  }
  view.append(panel);
}

async function vocab(view) {
  view._macWide = true;
  const data = vocabCache ?? (vocabCache = await api("vocab"));
  const panel = card("技術英単語トレーニング", "Vocab Trainer");
  panel.append(node("p", `全 ${data.terms.length} 語の技術英語をフラッシュカード・4択クイズ・一覧で練習できます。`, "meta"));

  const controls = node("div", undefined, "path-controls");
  const stageSelect = node("select");
  stageSelect.setAttribute("aria-label", "Stage で絞り込む");
  const allOpt = node("option", "すべての Stage");
  allOpt.value = "all";
  stageSelect.append(allOpt);
  stageSelect.value = "all";
  for (const st of data.stages) {
    const opt = node("option", `Stage ${st.number} · ${st.title}`);
    opt.value = String(st.number);
    stageSelect.append(opt);
  }
  const search = node("input", undefined, "path-search");
  search.type = "search";
  search.placeholder = "単語・日本語・ユニット名で検索…";
  search.setAttribute("aria-label", "単語を検索");
  controls.append(stageSelect, search);

  const modeTabs = node("div", undefined, "pane-tabs");
  let mode = "flashcard";
  const modes = [["flashcard", "🃏 フラッシュカード"], ["quiz", "❓ 4択クイズ"], ["list", "📋 一覧"]];
  const modeButtons = modes.map(([key, label]) => {
    const btn = button(label, () => { mode = key; draw(); }, "pane-tab");
    modeTabs.append(btn);
    return [key, btn];
  });

  const body = node("div");
  panel.append(controls, modeTabs, body);
  view.append(panel);

  let cardIndex = 0;
  let flipped = false;
  let quizScore = 0;
  let quizTotal = 0;

  function filtered() {
    const st = stageSelect.value;
    const q = (search.value ?? "").trim().toLowerCase();
    return data.terms.filter((t) => {
      if (st !== "all" && String(t.stage) !== st) return false;
      if (!q) return true;
      return `${t.en} ${t.ja} ${t.unit_title}`.toLowerCase().includes(q);
    });
  }

  function draw() {
    for (const [key, btn] of modeButtons) btn.setAttribute("aria-selected", key === mode ? "true" : "false");
    const items = filtered();
    if (!items.length) {
      body.replaceChildren(node("p", "条件に一致する単語がありません。", "meta"));
      return;
    }
    if (mode === "flashcard") {
      if (cardIndex >= items.length) cardIndex = 0;
      const item = items[cardIndex];
      const box = node("div", undefined, "flashcard");
      box.append(
        node("p", `${cardIndex + 1} / ${items.length} · Stage ${item.stage} · ${item.unit_title}`, "meta"),
        node("p", item.en, "flashcard-en"),
        flipped ? node("p", item.ja, "flashcard-ja") : node("p", "タップして日本語の意味を表示", "meta"),
      );
      box.addEventListener("click", () => { flipped = !flipped; draw(); });
      const nav = node("div", undefined, "ide-actions");
      if (canSpeak()) nav.append(button("🔊 発音を聞く", () => speakEnglish(item.en), "button secondary"));
      nav.append(
        button("意味を表示/隠す", () => { flipped = !flipped; draw(); }, "button secondary"),
        button("次の単語 →", () => { cardIndex = (cardIndex + 1) % items.length; flipped = false; draw(); }),
        button("ランダム", () => { cardIndex = Math.floor(Math.random() * items.length); flipped = false; draw(); }, "button secondary"),
        link("このユニットを開く", `play/${item.unit_id}`, "button secondary"),
      );
      body.replaceChildren(box, nav);
    } else if (mode === "quiz") {
      if (items.length < 4) {
        body.replaceChildren(node("p", "4択クイズには4語以上が必要です。絞り込みを緩めてください。", "meta"));
        return;
      }
      const target = items[Math.floor(Math.random() * items.length)];
      const pool = [target];
      while (pool.length < 4) {
        const pick = items[Math.floor(Math.random() * items.length)];
        if (!pool.some((p) => p.ja === pick.ja)) pool.push(pick);
      }
      pool.sort(() => Math.random() - 0.5);
      const answerIdx = pool.indexOf(target);
      const wrap = node("div");
      wrap.append(
        node("p", `スコア: ${quizScore} / ${quizTotal} · Stage ${target.stage} (${target.unit_title})`, "meta"),
        node("h2", target.en),
      );
      const msg = status();
      const btns = choices(wrap, pool.map((p) => p.ja), (chosen) => {
        quizTotal += 1;
        const ok = chosen === answerIdx;
        if (ok) quizScore += 1;
        feedback(btns, chosen, {
          answer: answerIdx,
          correct: ok,
          why: pool.map((p) => `${p.en} = ${p.ja}`),
        });
        msg.textContent = ok ? "正解！" : `正解は「${target.ja}」です。`;
        wrap.append(button("次の問題 →", draw, "button button-mobile-full"));
      });
      wrap.append(msg);
      body.replaceChildren(wrap);
    } else {
      const grid = node("div", undefined, "vocab-list");
      for (const item of items.slice(0, 120)) {
        const el = node("div", undefined, "vocab-item");
        const headRow = node("div", undefined, "vocab-head-row");
        headRow.append(node("strong", item.en));
        if (canSpeak()) headRow.append(makeSpeakButton(item.en));
        el.append(headRow, node("span", item.ja), node("small", `Stage ${item.stage} · ${item.unit_title}`));
        grid.append(el);
      }
      const note = items.length > 120 ? node("p", `全 ${items.length} 語中 120 語を表示（検索や Stage で絞り込めます）`, "meta") : null;
      body.replaceChildren(...(note ? [note, grid] : [grid]));
    }
  }

  stageSelect.addEventListener("change", () => { cardIndex = 0; flipped = false; draw(); });
  search.addEventListener("input", () => { cardIndex = 0; flipped = false; draw(); });
  draw();
}

async function ai(view) {
  view._macWide = true;
  const [st, library] = await Promise.all([api("ai/status"), api("ai/library")]);
  const panel = card("AI アシスタント連携 & 教材生成スタジオ", "AI Studio");
  panel.append(node(
    "p",
    "CS Academy は単体（オフライン）で全 306 ユニットを学習できます。さらに必要なときだけ、ご契約中の Antigravity CLI・Gemini CLI・Codex CLI・Claude CLI・Ollama・各種 API を接続して質問・補足作成・追加問題生成に使えます。",
    "meta",
  ));

  const msg = status();
  const providerGrid = node("div", undefined, "provider-grid");
  function renderProviders(state) {
    providerGrid.replaceChildren(...state.providers.map((p) => {
      const cardEl = node("div", undefined, `provider-card${p.available ? " ready" : ""}`);
      const head = node("div", undefined, "provider-head");
      const active = state.resolved_provider === p.id;
      head.append(
        node("strong", p.name),
        node("span", active ? "使用中" : p.available ? "利用可能" : "未設定",
          `provider-badge${p.available ? " ready" : ""}`),
      );
      cardEl.append(head, node("p", p.detail, "meta"));
      return cardEl;
    }));
  }
  renderProviders(st);

  const form = node("div", undefined, "ai-form");
  const providerSel = node("select");
  const autoOpt = node("option", "自動選択（利用可能なものを優先）");
  autoOpt.value = "auto";
  providerSel.append(autoOpt);
  for (const p of st.providers) {
    const opt = node("option", `${p.name}${p.available ? " ✓" : ""}`);
    opt.value = p.id;
    providerSel.append(opt);
  }
  providerSel.value = st.settings.provider;

  const modelInput = node("input", undefined, "ai-input");
  modelInput.type = "text";
  modelInput.placeholder = "例: gemini-2.5-flash / gpt-4o-mini（空なら既定）";
  modelInput.value = st.settings.model ?? "";

  const baseUrlInput = node("input", undefined, "ai-input");
  baseUrlInput.type = "url";
  baseUrlInput.placeholder = "例: http://127.0.0.1:11434 または https://api.openai.com/v1";
  baseUrlInput.value = st.settings.base_url ?? "";

  const customCmdInput = node("input", undefined, "ai-input");
  customCmdInput.type = "text";
  customCmdInput.placeholder = "例: gemini -p {prompt}（任意 CLI）";
  customCmdInput.value = st.settings.custom_cmd ?? "";

  const apiKeyInput = node("input", undefined, "ai-input");
  apiKeyInput.type = "password";
  apiKeyInput.placeholder = st.settings.api_key_set ? "保存済み（変更時のみ入力）" : "REST API を使う場合のみ入力";

  const langSel = node("select");
  for (const [k, l] of [["ja", "日本語中心（英語用語併記）"], ["en", "English"]]) {
    const opt = node("option", l);
    opt.value = k;
    langSel.append(opt);
  }
  langSel.value = st.settings.language ?? "ja";

  function fieldWrap(textLabel, control) {
    const lbl = node("label");
    lbl.append(document.createTextNode(textLabel), control);
    return lbl;
  }
  form.append(
    fieldWrap("使用する AI プロバイダー", providerSel),
    fieldWrap("モデル名（任意）", modelInput),
    fieldWrap("API Base URL（OpenAI互換 / Ollama用）", baseUrlInput),
    fieldWrap("カスタム CLI コマンド（custom_cli用）", customCmdInput),
    fieldWrap("API キー（ローカルDBに暗号なし保存・任意）", apiKeyInput),
    fieldWrap("回答の言語", langSel),
  );

  const clearKeyChk = node("input");
  clearKeyChk.type = "checkbox";
  const clearKeyLbl = node("label", undefined, "radio");
  clearKeyLbl.append(clearKeyChk, document.createTextNode(" 保存済み API キーを削除する"));
  clearKeyLbl.hidden = !st.settings.api_key_set;

  const actions = node("div", undefined, "track-actions");
  const saveBtn = button("設定を保存", () => act(saveBtn, msg, async () => {
    const payload = {
      provider: providerSel.value,
      model: modelInput.value.trim(),
      base_url: baseUrlInput.value.trim(),
      custom_cmd: customCmdInput.value.trim(),
      language: langSel.value,
    };
    if (clearKeyChk.checked) payload.clear_api_key = true;
    else if (apiKeyInput.value.trim()) payload.api_key = apiKeyInput.value.trim();
    const updated = await api("ai/settings", payload);
    apiKeyInput.value = "";
    apiKeyInput.placeholder = updated.settings.api_key_set ? "保存済み（変更時のみ入力）" : "REST API を使う場合のみ入力";
    clearKeyChk.checked = false;
    clearKeyLbl.hidden = !updated.settings.api_key_set;
    renderProviders(updated);
    msg.textContent = updated.resolved_name
      ? `設定を保存しました · 現在の接続先: ${updated.resolved_name}`
      : "設定を保存しました。";
  }));
  const testBtn = button("接続テスト", () => act(testBtn, msg, async () => {
    msg.textContent = "選択中のプロバイダーへテスト送信中…";
    const res = await api("ai/test", {provider: providerSel.value});
    msg.textContent = `✓ 接続成功 (${res.provider_name} · ${res.latency_ms}ms): ${res.reply}`;
  }), "button secondary");
  actions.append(saveBtn, testBtn);
  panel.append(providerGrid, form, clearKeyLbl, actions, msg);

  // Library card for saved offline supplements and drills
  const libPanel = card("保存済み AI 補足ノート & 追加問題ライブラリ", "Offline Library");
  let sups = [...(library.supplements ?? [])];
  let drills = [...(library.drills ?? [])];
  const libBody = node("div");
  function drawLibrary() {
    const blocks = [];
    if (!sups.length && !drills.length) {
      blocks.push(node("p", "まだ保存された AI ノート・問題はありません。各単元の Study Guide や Play 画面の「🤖 AI」ボタンから追加できます。", "meta"));
    }
    if (drills.length) {
      blocks.push(node("h2", `追加問題 (${drills.length})`));
      for (const d of drills) {
        const wrapper = node("div");
        wrapper.append(
          link(`${d.unit_title} を開く`, `reference/${d.unit_id}`, "button button-sm secondary"),
          renderDrillCard(d, {
            unitTitle: d.unit_title,
            onDelete: (id) => {
              drills = drills.filter((x) => x.id !== id);
              drawLibrary();
            },
          }),
        );
        blocks.push(wrapper);
      }
    }
    if (sups.length) {
      blocks.push(node("h2", `補足ノート (${sups.length})`));
      for (const s of sups) {
        const wrapper = node("div");
        wrapper.append(
          link(`${s.unit_title} を開く`, `reference/${s.unit_id}`, "button button-sm secondary"),
          renderSupplementCard(s, {
            unitTitle: s.unit_title,
            onDelete: (id) => {
              sups = sups.filter((x) => x.id !== id);
              drawLibrary();
            },
          }),
        );
        blocks.push(wrapper);
      }
    }
    libBody.replaceChildren(...blocks);
  }
  drawLibrary();
  libPanel.append(libBody);
  view.append(panel, libPanel);
}

async function lab(view) {
  await renderLabPage(view, makeDeps());
}

const pages = {today, path, play, lab, vocab, review, ai, placement, backups, reference};
async function load(page, uid, selectedStep, open = false) {
  const selected = Object.hasOwn(pages, page) ? page : "today";
  activePredictButtons = null;
  activeSlideKeyHandler = null;
  for (const item of document.querySelectorAll("nav a")) {
    if (item.hash === `#${selected}`) item.setAttribute("aria-current", "page");
    else item.removeAttribute("aria-current");
  }
  const view = node("div", undefined, "view");
  const hasContent = Boolean(main.children?.length);
  if (!hasContent) {
    const loading = status();
    loading.textContent = "読み込み中…";
    view.append(loading);
    main.replaceChildren(view);
  } else {
    main.classList?.add("is-loading");
  }
  try {
    await pages[selected](view, uid, selectedStep, open);
    main.classList?.toggle("ide-wide", Boolean(view._wide));
    main.classList?.toggle("mac-wide", Boolean(view._macWide && !view._wide));
    main.replaceChildren(view);
  } catch (error) {
    const err = status();
    err.textContent = error.message;
    view.replaceChildren(err);
    main.classList?.remove("ide-wide");
    main.classList?.remove("mac-wide");
    main.replaceChildren(view);
  } finally {
    main.classList?.remove("is-loading");
  }
}

function route() {
  if (suppressNextHash && suppressNextHash === location.hash) {
    suppressNextHash = "";
    return;
  }
  const [page, uid] = location.hash.slice(1).split("/");
  return load(page, uid, undefined, true);
}

window.addEventListener("keydown", (event) => {
  if (event.altKey && event.key?.toLowerCase() === "s") {
    const host = main.children?.[0];
    if (host?._toggleSlides) {
      event.preventDefault();
      host._toggleSlides();
      return;
    }
  }
  if (activeSlideKeyHandler && !event.metaKey && !event.ctrlKey) {
    activeSlideKeyHandler(event);
    return;
  }
  const tag = event.target?.tagName;
  if (tag === "TEXTAREA" || tag === "INPUT" || tag === "SELECT") return;
  if (!event.metaKey && !event.ctrlKey && !event.altKey) {
    if (event.key === "Enter" && activeNextAction) {
      event.preventDefault();
      const fn = activeNextAction;
      activeNextAction = null;
      fn();
      return;
    }
    if (!activePredictButtons) return;
    const idx = Number(event.key) - 1;
    if (idx >= 0 && idx < activePredictButtons.length) {
      const btn = activePredictButtons[idx];
      if (btn && !btn.disabled) btn.click();
    }
  }
});

function initFontSize() {
  const buttons = [...document.querySelectorAll("[data-font-size]")];
  if (!buttons.length) return;
  const apply = (size) => {
    if (document.documentElement?.style) document.documentElement.style.fontSize = `${size}px`;
    localStorage.setItem("academy-font-size", String(size));
    for (const btn of buttons) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-font-size") === String(size) ? "true" : "false");
    }
  };
  const saved = Number(localStorage.getItem("academy-font-size"));
  apply([14, 16, 19].includes(saved) ? saved : 16);
  for (const btn of buttons) {
    btn.addEventListener("click", () => apply(Number(btn.getAttribute("data-font-size"))));
  }
}

function initQuickSearch() {
  const trigger = document.querySelector("#quick-search-btn");
  const overlay = document.querySelector("#quick-search-modal");
  if (!trigger || !overlay) return;
  let open = false;
  let mode = "units";
  let inputEl = null;
  let listEl = null;
  let tabUnits = null;
  let tabSlides = null;
  let debounceTimer = null;

  function close() {
    open = false;
    overlay.hidden = true;
  }

  function renderUnitResults(query) {
    if (!listEl || !pathSearchCache) return;
    const q = (query ?? "").trim().toLowerCase();
    const matches = pathSearchCache.filter((u) => !q || u.hay.includes(q)).slice(0, 12);
    if (!matches.length) {
      listEl.replaceChildren(node("p", "一致するユニットがありません。", "meta"));
      return;
    }
    listEl.replaceChildren(...matches.map((u) => {
      const row = node("div", undefined, "search-row");
      const info = node("div", undefined, "search-row-info");
      info.append(node("strong", u.title), node("span", `Stage ${u.stage} · ${u.module} (${u.id})`));
      const acts = node("div", undefined, "unit-actions");
      acts.append(
        button("開く", () => { close(); navigate(`play/${u.id}`); }, "button button-sm"),
        button("教材", () => { close(); navigate(`reference/${u.id}`); }, "button button-sm secondary"),
      );
      row.append(info, acts);
      return row;
    }));
  }

  async function renderSlideResults(query) {
    if (!listEl) return;
    const q = (query ?? "").trim();
    listEl.replaceChildren(node("p", "スライドを検索中…", "meta"));
    try {
      const res = await api(`slides?q=${encodeURIComponent(q)}&stage=all`);
      if (!res.slides?.length) {
        listEl.replaceChildren(node("p", "一致するスライドがありません。", "meta"));
        return;
      }
      listEl.replaceChildren(...res.slides.slice(0, 15).map((s) => {
        const row = node("div", undefined, "search-row");
        const info = node("div", undefined, "search-row-info");
        info.append(
          node("strong", `${s.heading} (${s.slide_index + 1}/${s.total_slides})`),
          node("span", `Stage ${s.stage} · ${s.unit_title}`),
          node("span", s.body.replace(/\s+/g, " ").slice(0, 120), "slide-excerpt"),
        );
        const acts = node("div", undefined, "unit-actions");
        acts.append(
          button("スライドで開く", () => {
            pendingReferenceSlide = s.slide_index;
            close();
            navigate(`reference/${s.unit_id}`);
          }, "button button-sm"),
          button("Play", () => { close(); navigate(`play/${s.unit_id}`); }, "button button-sm secondary"),
        );
        row.append(info, acts);
        return row;
      }));
    } catch (error) {
      listEl.replaceChildren(node("p", error.message, "meta"));
    }
  }

  function refresh() {
    tabUnits?.setAttribute("aria-selected", mode === "units" ? "true" : "false");
    tabSlides?.setAttribute("aria-selected", mode === "slides" ? "true" : "false");
    if (mode === "units") renderUnitResults(inputEl?.value ?? "");
    else renderSlideResults(inputEl?.value ?? "");
  }

  async function show() {
    open = true;
    overlay.hidden = false;
    if (!inputEl) {
      const dialog = node("div", undefined, "search-dialog");
      const head = node("div", undefined, "card-head-row");
      head.append(node("strong", "🔍 クイック検索（単元・スライド横断）"), button("閉じる (Esc)", close, "button button-sm secondary"));
      const tabs = node("div", undefined, "pane-tabs");
      tabUnits = button("📚 単元検索", () => { mode = "units"; refresh(); }, "pane-tab");
      tabSlides = button("📽 スライド検索", () => { mode = "slides"; refresh(); }, "pane-tab");
      tabs.append(tabUnits, tabSlides);
      inputEl = node("input", undefined, "path-search");
      inputEl.type = "search";
      inputEl.placeholder = "キーワード入力（例: Rate Limiter, Big-O, yield, TypeScript…）";
      listEl = node("div", undefined, "search-results");
      inputEl.addEventListener("input", () => {
        if (mode === "units") renderUnitResults(inputEl.value);
        else {
          clearTimeout(debounceTimer);
          debounceTimer = setTimeout(() => renderSlideResults(inputEl.value), 180);
        }
      });
      inputEl.addEventListener("keydown", (event) => {
        if (event.key === "Escape") close();
        if (event.key === "Enter" && mode === "units") {
          const first = listEl.querySelector?.("button");
          if (first) first.click();
        }
      });
      dialog.append(head, tabs, inputEl, listEl);
      overlay.replaceChildren(dialog);
      overlay.addEventListener("click", (event) => {
        if (event.target === overlay) close();
      });
    }
    inputEl.value = "";
    inputEl.focus?.();
    if (!pathSearchCache) {
      listEl.replaceChildren(node("p", "読み込み中…", "meta"));
      const {stages} = await api("path");
      pathSearchCache = stages.flatMap((st) => st.modules.flatMap((m) =>
        m.units.filter((u) => u.total).map((u) => ({
          id: u.id,
          title: u.title,
          stage: st.number,
          module: m.title,
          hay: `${u.id} ${u.title} ${m.title} stage ${st.number}`.toLowerCase(),
        })),
      ));
    }
    refresh();
  }

  trigger.addEventListener("click", show);
  window.addEventListener("hashchange", close);
  window.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key?.toLowerCase() === "k") {
      event.preventDefault();
      if (open) close();
      else show();
    } else if (event.key === "Escape" && open) {
      close();
    }
  });
}

function initTheme() {
  const toggle = document.querySelector?.("#theme-toggle");
  const apply = (theme) => {
    const resolved = theme === "light" ? "light" : "dark";
    document.documentElement?.setAttribute?.("data-theme", resolved);
    try { localStorage.setItem("academy-theme", resolved); } catch {}
    if (toggle) {
      toggle.textContent = resolved === "light" ? "🌙" : "☀️";
      toggle.setAttribute("aria-pressed", resolved === "light" ? "true" : "false");
    }
  };
  let saved = "dark";
  try { saved = localStorage.getItem("academy-theme") || "dark"; } catch {}
  apply(saved);
  toggle?.addEventListener("click", () => {
    const cur = document.documentElement?.getAttribute?.("data-theme") === "light" ? "light" : "dark";
    apply(cur === "light" ? "dark" : "light");
  });
}

initFontSize();
initTheme();
initQuickSearch();
window.addEventListener("hashchange", route);
route();
const initialPage = location.hash.slice(1).split("/")[0];
if (initialPage && initialPage !== "today" && Object.hasOwn(pages, initialPage)) {
  hud().catch(() => {});
}
