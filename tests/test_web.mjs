import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import test from "node:test";
import vm from "node:vm";

class Element {
  children = [];
  events = {};
  textContent = "";
  attrs = {};

  constructor(tag) { this.tag = tag; }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  addEventListener(name, callback) { this.events[name] = callback; }
  setAttribute(name, value) { this.attrs[name] = String(value); }
  getAttribute(name) { return this.attrs[name] ?? null; }
  remove() {}

  all(tag) {
    return [...(this.tag === tag ? [this] : []), ...this.children.flatMap((child) => child.all(tag))];
  }
}

const now = 1_000_000;
const zeroQuest = {progress: 0, target: 0};
const uid = "s1.m03.u01";
const summary = {
  unit: {id: uid, title: "Lists", completed: 2, total: 2, status: "completed"},
  recommended: [], xp: 0, due: 0, streak: 0,
  quests: {step: zeroQuest, code: zeroQuest, review: zeroQuest},
};

async function boot(responses) {
  const main = new Element("main");
  const xp = new Element("span");
  const session = new Map();
  const context = vm.createContext({
    Date: {now: () => now},
    document: {
      querySelector: (selector) => selector === "#main" ? main : xp,
      querySelectorAll: () => [],
      createElement: (tag) => new Element(tag),
      createTextNode: (text) => Object.assign(new Element("#text"), {textContent: text}),
    },
    window: {addEventListener() {}},
    location: {hash: "#today"},
    localStorage: {getItem: () => "1", setItem() {}},
    sessionStorage: {
      getItem: (key) => session.get(key), setItem: (key, value) => session.set(key, value),
    },
    setInterval() {},
    fetch: async (path, options) => {
      const response = responses(options.method ?? "GET", path, options.body);
      assert.ok(response, `Unexpected request ${path}`);
      return {ok: true, json: async () => response};
    },
  });
  const source = await readFile(new URL("../web/app.js", import.meta.url), "utf8");
  const editor = await readFile(new URL("../web/editor.js", import.meta.url), "utf8");
  const markdown = await readFile(new URL("../web/markdown.js", import.meta.url), "utf8");
  const lab = await readFile(new URL("../web/lab.js", import.meta.url), "utf8");
  const app = new vm.SourceTextModule(source + "\nexport {load};", {context});
  const modules = {
    "/editor.js": new vm.SourceTextModule(editor, {context}),
    "/markdown.js": new vm.SourceTextModule(markdown, {context}),
    "/lab.js": new vm.SourceTextModule(lab, {context}),
  };
  await app.link((specifier) => {
    const mod = modules[specifier];
    assert.ok(mod, `Unexpected module import: ${specifier}`);
    return mod;
  });
  await app.evaluate();
  return {main, session, load: app.namespace.load};
}

test("Play replaces an expired deadline and keeps an active deadline", async () => {
  let index = 1;
  const {main, session, load} = await boot((_, path) => path === "/api/today" ? summary : {
    completed_steps: [], unit: "Lists", index, total: 2, step: {type: "read", title: "Read"},
  });
  const key = "academy-15-deadline";
  session.set(key, String(now));
  await load("play");
  assert.equal(session.get(key), String(now + 900_000));
  assert.ok(main.all("span").some((item) => item.textContent === "15分モード · 残り 15:00"));
  session.set(key, String(now + 60_000));
  index = 2;
  await load("play");
  assert.equal(session.get(key), String(now + 60_000));
  assert.ok(main.all("span").some((item) => item.textContent === "15分モード · 残り 1:00"));
});

test("Parsons reveals the next hint on request", async () => {
  const step = {id: uid + "/st06", type: "parsons", title: "Count the levels",
    lines: ["print(levels)", "levels = 0"], hints: ["Start with a count."], max_hints: 3};
  const {main, load} = await boot((method, path, body) => {
    if (method === "POST") {
      assert.equal(path, "/api/play");
      assert.deepEqual(JSON.parse(body), {unit: uid, step: step.id, action: "hint", level: 2});
      return {hint: "Print after the loop."};
    }
    return {unit: "Lists", index: 1, total: 1, completed_steps: [], step};
  });
  await load("play", uid);
  const hint = main.all("button").find((item) => item.textContent === "ヒント 2 / 3");
  assert.ok(hint);
  await hint.events.click();
  assert.ok(main.all("li").some((item) => item.textContent === "Print after the loop."));
  assert.equal(hint.textContent, "ヒント 3 / 3");
});

test("Today only selects quests with work left in 15-minute mode", async () => {
  let data = summary;
  const {main, load} = await boot(() => data);
  await load("today");
  assert.ok(main.all("li").some((item) => item.textContent === "今日取り組めるクエストはありません。"));
  assert.equal(main.all("li").length, 1);
  data = {...summary, unit: {...summary.unit, completed: 1, status: "draft"}, quests: {
    step: {progress: 0, target: 1}, code: zeroQuest, review: {progress: 1, target: 1},
  }};
  await load("today");
  assert.deepEqual(main.all("li").flatMap((item) => item.all("span").map((span) => span.textContent)),
    ["ステップを進める"]);
});

test("Play reopens a completed code solution in read-only mode", async () => {
  const id = "s1.m03.u01/st14";
  const title = "<strong>Code</strong>";
  const play = {completed_steps: [{id, title}], unit: "Lists", total: 1};
  const solution = "def last_and_first(items): ...";
  const {main, load} = await boot((method, path, body) => {
    if (path === "/api/today") return summary;
    if (method === "POST") {
      assert.deepEqual(JSON.parse(body), {unit: uid, step: id, action: "solution"});
      return {solution, explanation: "Explanation"};
    }
    if (path === `/api/play?unit=${uid}&step=${encodeURIComponent(id)}`) return {
      ...play, index: 1, step: {
        id, type: "code", title, starter: "pass", complete: true, can_open_solution: true,
      },
    };
    if (path === `/api/play?unit=${uid}`) return {...play, step: null};
  });
  await load("play");
  const [select] = main.all("select");
  assert.equal(select.all("option")[1].textContent, title);
  select.value = id;
  await select.events.change();
  assert.equal(main.all("h1")[0].textContent, title);
  assert.equal(main.all("textarea").length, 0);
  const [open] = main.all("button");
  assert.equal(open.textContent, "模範解答を開く");
  await open.events.click();
  assert.ok(main.all("code").some((item) => item.textContent === solution));
});


test("Path shows prerequisites and only links playable units that are open", async () => {
  const stages = [{number: 1, title: "Python", modules: [{title: "Control flow", units: [
    {id: "outline", title: "Conditions", status: "outline", blockers: [], total: 0},
    {id: "for", title: "For loops", status: "published", blockers: [], total: 20, placement: true},
    {id: "while", title: "While loops", status: "draft", blockers: [{id: "for", title: "For loops"}], total: 20},
  ]}]}];
  const {main, load} = await boot((_, path) => path === "/api/today" ? summary : {stages});
  await load("path");
  assert.deepEqual(main.all("strong").map((item) => item.textContent), ["Conditions", "For loops", "While loops"]);
  assert.deepEqual(main.all("a").map((item) => item.href), ["#play/for", "#placement/for"]);
  assert.ok(main.all("p").some((item) => item.textContent.includes("For loops")));
});

test("Opening a unit and submitting a checked explanation use the same unit ID", async () => {
  const unit = "s2.m05.u01";
  const step = {
    id: unit + "/st21", type: "explain", title: "Explain", prompt: "Write 2–3 sentences.",
    rubric: ["Name the base case."],
  };
  const posts = [];
  const {main, load} = await boot((method, path, body) => {
    if (path === "/api/today") return summary;
    if (method === "POST") {
      posts.push(JSON.parse(body));
      return {complete: true};
    }
    assert.equal(path, `/api/play?unit=${unit}`);
    return {unit: "Thinking recursively", total: 1, index: 1, completed_steps: [], step};
  });
  await load("play", unit, undefined, true);
  main.all("textarea")[0].value = "The base case ends the work. Here it returns zero.";
  const [finish] = main.all("button");
  await finish.events.click();
  assert.equal(posts.length, 1);
  main.all("input")[0].checked = true;
  await finish.events.click();
  assert.deepEqual(posts, [
    {unit, action: "start"},
    {unit, step: step.id, action: "explain", self_checked: true,
      response: "The base case ends the work. Here it returns zero."},
  ]);
});

test("Terminal step submits notes and confirmation", async () => {
  const unit = "s1.m03.u01";
  const step = {
    id: unit + "/st20", type: "terminal", title: "Hands-on",
    guide: "## Steps\nRun python3.", check: "See output 4.", notes: "",
  };
  const posts = [];
  const {main, load} = await boot((method, path, body) => {
    if (path === "/api/today") return summary;
    if (method === "POST") {
      posts.push(JSON.parse(body));
      return {complete: true};
    }
    return {unit: "Lists", total: 1, index: 1, completed_steps: [], step};
  });
  await load("play", unit);
  main.all("textarea")[0].value = "output: 4";
  main.all("input")[0].checked = true;
  const [finish] = main.all("button");
  await finish.events.click();
  assert.deepEqual(posts, [
    {unit, step: step.id, action: "terminal", notes: "output: 4", self_checked: true},
  ]);
});

test("Boss step submits quiz answers and code sources", async () => {
  const unit = "s1.m03.u01";
  const probId = `${unit}/st22/plus-0`;
  const step = {
    id: unit + "/st22", type: "boss", title: "Boss", time_limit_minutes: 10,
    pass_rule: "Pass all", minimum_correct: 1,
    questions: [{id: `${unit}/st04`, title: "Q1", choices: ["A", "B", "C", "D"]}],
    problems: [{id: probId, title: "Fix top_two", task: "Fix it", starter: "def f(): pass"}],
  };
  const posts = [];
  const {main, load} = await boot((method, path, body) => {
    if (path === "/api/today") return summary;
    if (method === "POST") {
      posts.push(JSON.parse(body));
      return {complete: true, correct: 1, questions: 1, minimum_correct: 1, code_passed: true,
        executions: [{id: probId, status: "passed", stdout: "ok", stderr: "", truncated: false}]};
    }
    return {unit: "Lists", total: 1, index: 1, completed_steps: [], step};
  });
  await load("play", unit);
  const radios = main.all("input");
  radios[1].events.change();
  main.all("textarea")[0].value = "def f(): return 1";
  const submit = main.all("button").find((item) => item.textContent === "Boss に挑戦");
  await submit.events.click();
  assert.deepEqual(posts, [
    {unit, step: step.id, action: "boss", answers: [1], sources: {[probId]: "def f(): return 1"}},
  ]);
});

test("Path filters by query and completion status", async () => {
  const pathData = {
    stages: [{
      number: 1, title: "Python", completed_units: 1, playable_units: 2,
      modules: [{
        id: "s1.m03", title: "Collections",
        units: [
          {id: "s1.m03.u01", title: "Lists", total: 5, completed: 5, status: "completed", blockers: [], stars: 2},
          {id: "s1.m03.u02", title: "Tuples", total: 5, completed: 0, status: "draft", blockers: [], stars: 0},
        ],
      }],
    }],
  };
  const {main, load} = await boot((_, path) => path === "/api/path" ? pathData : summary);
  await load("path");
  assert.equal(main.all("li").length, 2);
  const unfinished = main.all("button").find((item) => item.textContent === "未修了");
  unfinished.events.click();
  assert.deepEqual(main.all("li").map((li) => li.all("strong")[0].textContent), ["Tuples"]);
  const search = main.all("input")[0];
  search.value = "nomatch";
  search.events.input();
  assert.equal(main.all("li").length, 0);
});

test("Today renders learning calendar and mobile code toolbar inserts snippets", async () => {
  const calData = {
    ...summary,
    calendar: [
      {date: "2026-12-10", xp: 0, level: 0},
      {date: "2026-12-11", xp: 20, level: 2},
    ],
  };
  const {main, load} = await boot((_, path) => path === "/api/today" ? calData : {
    unit: "Lists", index: 1, total: 1, completed_steps: [],
    step: {id: uid + "/st02", type: "try", title: "Try", starter: "x"},
  });
  await load("today");
  assert.ok(main.all("h2").some((h) => h.textContent.includes("学習カレンダー")));
  await load("play", uid);
  const area = main.all("textarea")[0];
  const tabBtn = main.all("button").find((b) => b.textContent === "Tab");
  assert.ok(tabBtn);
  tabBtn.events.click();
  assert.equal(area.value, "x    ");
});

test("Vocab trainer renders flashcards and toggles meaning", async () => {
  const vocabData = {
    stages: [{number: 1, title: "Python"}],
    terms: [{stage: 1, unit_id: uid, unit_title: "Lists", en: "append", ja: "末尾に追加する"}],
  };
  const {main, load} = await boot((_, path) => path === "/api/vocab" ? vocabData : summary);
  await load("vocab");
  assert.ok(main.all("p").some((p) => p.textContent === "append"));
  const toggle = main.all("button").find((b) => b.textContent === "意味を表示/隠す");
  assert.ok(toggle);
  toggle.events.click();
  assert.ok(main.all("p").some((p) => p.textContent === "末尾に追加する"));
});

test("Path unlock button opens a prerequisite-blocked unit directly", async () => {
  const posts = [];
  const pathData = {
    stages: [{
      number: 7, title: "System Design", completed_units: 0, playable_units: 1,
      modules: [{
        id: "s7.m03", title: "System Design Practice",
        units: [{
          id: "s7.m03.u07", title: "Rate Limiter", total: 10, completed: 0,
          status: "draft", blockers: [{id: "s7.m03.u01", title: "Framework"}], stars: 0,
        }],
      }],
    }],
  };
  const {main, load} = await boot((method, path, body) => {
    if (path === "/api/today") return summary;
    if (path === "/api/path") return pathData;
    if (method === "POST") {
      posts.push(JSON.parse(body));
      return {unlocked: true, unit: "s7.m03.u07"};
    }
    return {unit: "Rate Limiter", index: 1, total: 1, completed_steps: [], step: {type: "read", title: "Overview", body: "hi"}};
  });
  await load("path");
  const unlock = main.all("button").find((b) => b.textContent === "今すぐ開く");
  assert.ok(unlock);
  await unlock.events.click();
  assert.deepEqual(posts[0], {unit: "s7.m03.u07", action: "unlock"});
});

test("Try it step distinguishes partial run from step completion", async () => {
  const step = {id: uid + "/st02", type: "try", title: "Try", starter: "print(3)"};
  const {main, load} = await boot((method) => {
    if (method === "POST") return {status: "passed", stdout: "3\n", stderr: "", truncated: false, complete: false};
    return {unit: "Lists", index: 1, total: 1, completed_steps: [], step};
  });
  await load("play", uid);
  const runBtn = main.all("button").find((b) => b.textContent === "▶ Run");
  await runBtn.events.click();
  assert.ok(main.all("strong").some((s) => s.textContent.includes("クリアするには左の課題どおりに編集")));
  assert.ok(!main.all("strong").some((s) => s.textContent.includes("✓ 合格")));
});

test("Play loads without calling AI endpoints until drawer is opened, then asks Q&A", async () => {
  const requests = [];
  const {main, load} = await boot((method, path, body) => {
    requests.push(`${method} ${path}`);
    if (path.startsWith("/api/play?") && method === "GET") {
      return {
        unit: "Lists", index: 1, total: 1, completed_steps: [],
        step: {id: uid + "/st01", type: "read", title: "Lists overview", body: "Intro"},
      };
    }
    if (path === "/api/ai/status") {
      return {resolved_provider: "agy", resolved_name: "Antigravity CLI (agy)", providers: [], settings: {}};
    }
    if (path.startsWith("/api/ai/unit")) {
      return {unit: uid, title: "Lists", messages: [], supplements: [], drills: []};
    }
    if (path === "/api/ai/ask" && method === "POST") {
      const payload = JSON.parse(body);
      assert.equal(payload.unit, uid);
      return {
        provider: "agy",
        answer: "リストは可変長配列です。",
        messages: [
          {id: 1, role: "user", provider: "agy", body: payload.question, created_at: "2026-12-20T10:00:00Z"},
          {id: 2, role: "assistant", provider: "agy", body: "リストは可変長配列です。", created_at: "2026-12-20T10:00:01Z"},
        ],
      };
    }
    return {};
  });
  await load("play", uid);
  assert.equal(requests.some((r) => r.includes("/api/ai/")), false);

  const aiBtn = main.all("a").find((a) => a.textContent === "🤖 AI");
  assert.ok(aiBtn);
  aiBtn.events.click();
  await new Promise((r) => setTimeout(r, 0));
  assert.ok(requests.includes("GET /api/ai/status"));
  assert.ok(requests.includes(`GET /api/ai/unit?unit=${uid}`));

  const qInput = main.all("textarea")[0];
  qInput.value = "リストとは？";
  const sendBtn = main.all("button").find((b) => b.textContent === "送信");
  await sendBtn.events.click();
  assert.ok(main.all("#text").some((t) => t.textContent.includes("リストは可変長配列です。")));
});

test("Reference renders handson, supplements, and interactive AI drills", async () => {
  const posts = [];
  const {main, load} = await boot((method, path, body) => {
    if (path.startsWith("/api/reference")) {
      return {
        title: "Big-O",
        lesson: "# Big-O\nOverview",
        handson: "# Hands-on\nRun REPL",
        vocab: [{en: "complexity", ja: "計算量"}],
        supplements: [{id: 1, title: "日本語深掘り", body: "詳しい解説", provider: "agy", created_at: "2026-12-20T10:00:00Z"}],
        drills: [{
          id: 2, unit_id: "s2.m02.u01", kind: "quiz", title: "O(n) check", difficulty: "basic",
          completed: false,
          definition: {
            prompt: "1 loop over n?",
            choices: [
              {text: "O(1)", why: "Constant"},
              {text: "O(n)", why: "Linear scan"},
              {text: "O(n^2)", why: "Nested"},
              {text: "O(log n)", why: "Halving"},
            ],
            answer: 1,
          },
        }],
      };
    }
    if (method === "POST") {
      posts.push([path, JSON.parse(body)]);
      return {completed: true};
    }
    return {};
  });
  await load("reference", "s2.m02.u01");
  const handsonTab = main.all("button").find((b) => b.textContent.includes("ハンズオン手順"));
  const supTab = main.all("button").find((b) => b.textContent.includes("補足ノート (1)"));
  const drillTab = main.all("button").find((b) => b.textContent.includes("追加問題 (1)"));
  assert.ok(handsonTab && supTab && drillTab);
  drillTab.events.click();
  const choiceBtn = main.all("button").find((b) => b.textContent === "O(n)");
  assert.ok(choiceBtn);
  await choiceBtn.events.click();
  assert.deepEqual(posts[0], ["/api/ai/drill/complete", {id: 2}]);
});

test("AI Studio renders providers and tests connection", async () => {
  const {main, load} = await boot((method, path) => {
    if (path === "/api/ai/status") {
      return {
        settings: {provider: "auto", model: "", base_url: "", custom_cmd: "", language: "ja", api_key_set: false},
        providers: [{id: "agy", name: "Antigravity CLI (agy)", kind: "cli", available: true, detail: "検出済み"}],
        resolved_provider: "agy",
        resolved_name: "Antigravity CLI (agy)",
      };
    }
    if (path === "/api/ai/library") return {supplements: [], drills: []};
    if (path === "/api/ai/test" && method === "POST") {
      return {ok: true, provider: "agy", provider_name: "Antigravity CLI (agy)", latency_ms: 42, reply: "OK"};
    }
    return {};
  });
  await load("ai");
  assert.ok(main.all("strong").some((s) => s.textContent === "Antigravity CLI (agy)"));
  const testBtn = main.all("button").find((b) => b.textContent === "接続テスト");
  await testBtn.events.click();
  assert.ok(main.all("p").some((p) => p.textContent.includes("接続成功")));
});

test("Today renders stage progress dashboard and bookmarks, and Path filters favorites", async () => {
  const posts = [];
  const todayData = {
    ...summary,
    bookmarks: [{id: uid, title: "Lists", stage: 1, status: "published"}],
    stage_progress: [{number: 1, title: "Python", completed: 2, playable: 10}],
  };
  const pathData = {
    stages: [{
      number: 1, title: "Python", completed_units: 0, playable_units: 2,
      modules: [{
        id: "s1.m03", title: "Collections",
        units: [
          {id: uid, title: "Lists", total: 5, completed: 0, status: "published", blockers: [], bookmarked: false},
          {id: "s1.m03.u02", title: "Tuples", total: 5, completed: 0, status: "draft", blockers: [], bookmarked: true},
        ],
      }],
    }],
  };
  const {main, load} = await boot((method, path, body) => {
    if (path === "/api/today") return todayData;
    if (path === "/api/path") return pathData;
    if (path === "/api/bookmark" && method === "POST") {
      posts.push(JSON.parse(body));
      return {unit: uid, bookmarked: true};
    }
    return {};
  });
  await load("today");
  assert.ok(main.all("h2").some((h) => h.textContent.includes("ブックマークした単元")));
  assert.ok(main.all("h2").some((h) => h.textContent.includes("Stage 0〜7 進捗ダッシュボード")));

  await load("path");
  const favFilter = main.all("button").find((b) => b.textContent === "★ お気に入り");
  assert.ok(favFilter);
  favFilter.events.click();
  assert.deepEqual(main.all("li").map((li) => li.all("strong")[0].textContent), ["Tuples"]);
  const allFilter = main.all("button").find((b) => b.textContent === "すべて");
  allFilter.events.click();
  const starBtn = main.all("button").find((b) => b.textContent === "☆");
  await starBtn.events.click();
  assert.deepEqual(posts[0], {unit: uid});
});

test("Reference saves personal note and Review runs timed mock drill", async () => {
  const posts = [];
  const {main, load} = await boot((method, path, body) => {
    if (path.startsWith("/api/reference")) {
      return {title: "Lists", lesson: "# Lists", handson: "# Lab", vocab: [], bookmarked: false, note: "", supplements: [], drills: []};
    }
    if (path === "/api/note" && method === "POST") {
      posts.push(JSON.parse(body));
      return {unit: uid, body: JSON.parse(body).body};
    }
    if (path === "/api/reviews") return {due: [], retries: []};
    if (path.startsWith("/api/mock")) {
      return {
        stage: "all",
        questions: [{
          id: uid + "/st04", unit_id: uid, unit_title: "Lists", stage: 1,
          title: "What prints?", code: "print(len([1, 2]))",
          choices: ["1", "2", "3", "Error"], why: ["No", "Yes", "No", "No"], answer: 1,
        }],
      };
    }
    return {};
  });
  await load("reference", uid);
  const noteTab = main.all("button").find((b) => b.textContent.includes("自分のメモ"));
  noteTab.events.click();
  main.all("textarea")[0].value = "append is amortized O(1)";
  const saveNote = main.all("button").find((b) => b.textContent === "メモを保存");
  await saveNote.events.click();
  assert.deepEqual(posts[0], {unit: uid, body: "append is amortized O(1)"});

  await load("review");
  const startMock = main.all("button").find((b) => b.textContent === "5問スタート");
  await startMock.events.click();
  const ans = main.all("button").find((b) => b.textContent === "2");
  ans.events.click();
  const finish = main.all("button").find((b) => b.textContent === "結果を見る");
  finish.events.click();
  assert.ok(main.all("h2").some((h) => h.textContent.includes("スコア: 1 / 1（正答率 100%）")));
});

test("Today renders level, weekly goal strip, and in-progress lessons", async () => {
  const data = {
    ...summary,
    xp: 75,
    level: 2,
    level_xp: 25,
    level_target: 50,
    total_completed_steps: 12,
    week_days: [
      {label: "月", date: "2026-12-28", xp: 10, done: true, is_today: false},
      {label: "火", date: "2026-12-29", xp: 0, done: false, is_today: true},
    ],
    in_progress: [{id: uid, title: "Lists", stage: 1, completed: 3, total: 10, percent: 30}],
  };
  const {main, load} = await boot((_, path) => path === "/api/today" ? data : {});
  await load("today");
  assert.ok(main.all("span").some((s) => s.textContent === "Lv. 2"));
  assert.ok(main.all("h2").some((h) => h.textContent.includes("学習中のユニット (1)")));
});

test("Play opens slide modal, Reference toggles slides, and Solution shows diff", async () => {
  const lesson = "# Lists Intro\nOverview text\n\n## Indexing\nUse 0-based index\n\n## Slicing\nUse start:stop";
  const step = {
    id: uid + "/st14", type: "code", title: "Last", starter: "def f(x):\n    return 0\n",
    tests: true, can_open_solution: true,
  };
  const {main, load} = await boot((method, path) => {
    if (path === "/api/today") return summary;
    if (path.startsWith("/api/play?") && method === "GET") {
      return {unit: "Lists", index: 1, total: 1, completed_steps: [], step, resources: {lesson, vocab: []}};
    }
    if (method === "POST") {
      return {solution: "def f(x):\n    return x[-1]\n", explanation: "Use -1"};
    }
    if (path.startsWith("/api/reference")) {
      return {title: "Lists", lesson, vocab: [], supplements: [], drills: []};
    }
    return {};
  });
  await load("play", uid);
  const slideLink = main.all("a").find((a) => a.textContent === "📖 スライド");
  assert.ok(slideLink);
  slideLink.events.click();
  assert.ok(main.all("span").some((s) => s.textContent === "スライド 1 / 3"));
  const nextSlide = main.all("button").find((b) => b.textContent === "次へ →");
  nextSlide.events.click();
  assert.ok(main.all("h2").some((h) => (h.textContent + h.all("#text").map((t) => t.textContent).join("")) === "Indexing"));

  const openSol = main.all("button").find((b) => b.textContent === "模範解答を開く");
  await openSol.events.click();
  const diffTab = main.all("button").find((b) => b.textContent.includes("差分 (Diff)"));
  assert.ok(diffTab);
  diffTab.events.click();
  assert.ok(main.all("div").some((d) => d.textContent.includes("+     return x[-1]")));

  await load("reference", uid);
  const toggleBtn = main.all("button").find((b) => b.textContent.includes("スライド表示"));
  assert.ok(toggleBtn);
  toggleBtn.events.click();
  assert.ok(main.all("span").some((s) => s.textContent === "スライド 1 / 3"));
});

test("Play renders structured test cases, try comparison, trace viewer, and submitted code diff", async () => {
  const tryStep = {
    id: uid + "/st02", type: "try", title: "Try", starter: "print(3)",
    check: {stdout_line: "4"},
  };
  const codeStep = {
    id: uid + "/st14", type: "code", title: "Last", starter: "def f(x):\n    pass\n",
    tests: true, can_open_solution: true,
  };
  const doneStep = {
    ...codeStep, complete: true, submitted_source: "def f(x):\n    return x[-1] # mine\n",
  };
  let phase = "try";
  const {main, load} = await boot((method, path) => {
    if (path === "/api/today") return summary;
    if (path.startsWith("/api/play?") && method === "GET") {
      const step = phase === "try" ? tryStep : phase === "code" ? codeStep : doneStep;
      return {unit: "Lists", index: 1, total: 1, completed_steps: [], step, resources: {vocab: []}};
    }
    if (path === "/api/lab/trace" && method === "POST") {
      return {
        status: "passed", elapsed_ms: 85, truncated: false, stdout: "3\n", error: null,
        steps: [
          {
            line: 1, event: "line", func: "<module>", stdout: "3\n", error: null,
            stack: [{func: "<module>", line: 1, vars: [
              {name: "a", type: "list", value: "[1, 2]", id: 1},
              {name: "b", type: "list", value: "[1, 2]", id: 1},
            ]}],
          },
        ],
      };
    }
    if (path === "/api/play" && method === "POST") {
      if (phase === "try") return {status: "passed", stdout: "3\n", stderr: "", truncated: false, complete: false, elapsed_ms: 40};
      if (phase === "code") {
        return {
          status: "failed", stdout: "", stderr: "trace details", truncated: false, complete: false,
          failures: 1, can_open_solution: true, elapsed_ms: 120,
          test_cases: [
            {name: "test_basic", status: "passed", message: ""},
            {name: "test_empty", status: "failed", message: "AssertionError: [] != None"},
          ],
        };
      }
      return {solution: "def f(x):\n    return x[-1]\n", explanation: "Model"};
    }
    return {};
  });

  await load("play", uid);
  await main.all("button").find((b) => b.textContent === "▶ Run").events.click();
  assert.ok(main.all("span").some((s) => s.textContent.includes("期待される出力条件")));
  assert.ok(main.all("code").some((c) => c.textContent.includes("行が完全一致: 4")));

  await main.all("button").find((b) => b.textContent === "🔍 Trace").events.click();
  assert.ok(main.all("strong").some((s) => s.textContent.includes("Python ステップ実行ビジュアライザ")));
  assert.ok(main.all("span").some((s) => s.textContent.includes("🔗 #1 (alias)")));

  phase = "code";
  await load("play", uid);
  await main.all("button").find((b) => b.textContent === "✓ Run tests").events.click();
  assert.ok(main.all("p").some((p) => p.textContent === "テストケース結果: 1 / 2 合格"));
  assert.ok(main.all("span").some((s) => s.textContent.includes("AssertionError: [] != None")));
  assert.ok(main.all("span").some((s) => s.textContent === "⏱ 120 ms"));

  phase = "done";
  await load("play", uid);
  assert.ok(main.all("p").some((p) => p.textContent === "あなたの合格コード"));
  assert.ok(main.all("code").some((c) => c.textContent.includes("# mine")));
  await main.all("button").find((b) => b.textContent === "模範解答を開く").events.click();
  main.all("button").find((b) => b.textContent.includes("差分 (Diff)")).events.click();
  assert.ok(main.all("div").some((d) => d.textContent.includes("-     return x[-1] # mine")));
});

test("Reference shows objectives, estimated time, references, and formatted slide headings", async () => {
  const {main, load} = await boot((_, path) => {
    if (path.startsWith("/api/reference")) {
      return {
        title: "Lists",
        estimated_minutes: 90,
        skills: ["python.lists.basic"],
        objectives: ["Explain indexes"],
        references: [{kind: "official_doc", title: "Python Lists Docs", url: "https://docs.python.org/3/tutorial/"}],
        lesson: "# Overview\nIntro\n\n## Using `enumerate` and `zip`\nLoop cleanly",
        vocab: [], supplements: [], drills: [],
      };
    }
    return {};
  });
  await load("reference", uid);
  assert.ok(main.all("span").some((s) => s.textContent.includes("約90分")));
  assert.ok(main.all("li").some((li) => li.textContent === "Explain indexes"));
  const refsTab = main.all("button").find((b) => b.textContent.includes("公式資料・練習 (1)"));
  assert.ok(refsTab);
  const slideBtn = main.all("button").find((b) => b.textContent.includes("スライド表示"));
  slideBtn.events.click();
  main.all("button").find((b) => b.textContent === "次へ →").events.click();
  assert.ok(main.all("code").some((c) => c.textContent === "enumerate"));
  refsTab.events.click();
  assert.ok(main.all("a").some((a) => a.href === "https://docs.python.org/3/tutorial/"));
});

test("Today renders career tracks, mastery KPIs, and weak spots", async () => {
  const data = {
    ...summary,
    mastery: {
      completed_steps: 10, total_steps: 100, completed_minutes: 120, total_minutes: 600,
      predict_accuracy: 80, predict_attempts: 5,
      code_pass_rate: 60, code_attempts: 5,
      review_retention: 90, review_attempts: 10,
    },
    tracks: [
      {
        id: "cs-starter", group: "foundation_path", badge: "STEP 1",
        prereq_note: "前提なし", next_track_id: "python-pro", next_track_title: "Python プログラミング",
        title: "基礎①｜CS 入門と開発環境", subtitle: "Foundations",
        completed: 2, total: 10, percent: 20, next_unit_id: uid,
      },
      {
        id: "gpu-k8s-infra", group: "specialist", badge: "独立コース",
        prereq_note: "単体スタート可", next_track_id: null, next_track_title: null,
        title: "GPU の仕組み・CUDA・クラスター運用", subtitle: "GPU Ops",
        completed: 0, total: 10, percent: 0, next_unit_id: uid,
      },
      {
        id: "system-design-prep", group: "interview", badge: "面接対策",
        prereq_note: "推奨前提: Web API", next_track_id: null, next_track_title: null,
        title: "システムデザイン面接対策", subtitle: "System Design",
        completed: 0, total: 14, percent: 0, next_unit_id: uid,
      },
    ],
    weak_spots: [{unit_id: uid, unit_title: "Lists", stage: 1, failures: 2, wrong_answers: 1, reason: "テスト失敗 2回 · 四択/復習ミス 1回"}],
  };
  const {main, load} = await boot((_, path) => path === "/api/today" ? data : {});
  await load("today");
  assert.ok(main.all("h2").some((h) => h.textContent.includes("学習コース一覧")));
  assert.ok(main.all("h3").some((h) => h.textContent.includes("ステップアップ型")));
  assert.ok(main.all("h3").some((h) => h.textContent.includes("独立・専門分野")));
  assert.ok(main.all("h3").some((h) => h.textContent.includes("面接・試験対策")));
  assert.ok(main.all("span").some((s) => s.textContent === "Python プログラミング"));
  const specialistBtn = main.all("button").find((b) => b.textContent.includes("独立・専門分野 (1)"));
  assert.ok(specialistBtn);
  specialistBtn.events.click();
  assert.ok(main.all("h3").some((h) => h.textContent.includes("独立・専門分野")));
  assert.ok(!main.all("h3").some((h) => h.textContent.includes("面接・試験対策")));
  assert.ok(main.all("h2").some((h) => h.textContent.includes("学習分析 & 苦手克服")));
  assert.ok(main.all("strong").some((s) => s.textContent === "80%"));
  assert.ok(main.all("span").some((s) => s.textContent.includes("テスト失敗 2回")));
});

test("Lab renders Python Playground, SQL Lab tables/quest grading, and CS Visualizers", async () => {
  const {main, load} = await boot((method, path) => {
    if (path === "/api/lab") {
      return {
        python_presets: [{id: "aliasing", title: "Aliasing", source: "a = [1]\nb = a\n"}],
        datasets: [{
          id: "ecommerce", title: "E-Commerce", description: "Orders",
          tables: [{name: "users", columns: ["id", "name"]}],
          starter_sql: "SELECT name FROM users;",
        }],
        quests: [{
          id: "q1", dataset: "ecommerce", title: "Q1 Users", difficulty: "basic",
          prompt: "List names", hint: "SELECT name", solution_sql: "SELECT name FROM users;",
          expected_columns: ["name"],
        }],
      };
    }
    if (path === "/api/lab/sql" && method === "POST") {
      return {
        status: "passed", elapsed_ms: 95, quest_passed: true, quest_feedback: "✓ クエストクリア！",
        results: [{columns: ["name"], rows: [["Aoi"]], rowcount: -1, truncated: false, plan: []}],
      };
    }
    return {};
  });
  await load("lab");
  assert.ok(main.all("h1").some((h) => h.textContent.includes("インタラクティブ CS ラボ")));
  main.all("button").find((b) => b.textContent.includes("SQLite SQL ラボ")).events.click();
  const qSel = main.all("select").find((s) => s.children.some((o) => o.value === "q1"));
  qSel.value = "q1";
  qSel.events.change();
  await main.all("button").find((b) => b.textContent.includes("SQL 実行 (Docker)")).events.click();
  assert.ok(main.all("strong").some((s) => s.textContent.includes("クエストクリア")));
  assert.ok(main.all("td").some((td) => td.textContent === "Aoi"));

  main.all("button").find((b) => b.textContent.includes("CS ビジュアライザ")).events.click();
  assert.ok(main.all("h2").some((h) => h.textContent.includes("二分探索")));
  main.all("button").find((b) => b.textContent.includes("ハッシュ表")).events.click();
  assert.ok(main.all("h2").some((h) => h.textContent.includes("ハッシュテーブル")));
});

test("Review runs mistake drill mode and coding/system-design mock interview simulator", async () => {
  const calls = [];
  const {main, load} = await boot((method, path) => {
    calls.push(`${method} ${path}`);
    if (path === "/api/reviews") return {due: [], retries: []};
    if (path.startsWith("/api/mock?")) {
      return {questions: []};
    }
    if (path.startsWith("/api/mock/interview?kind=coding")) {
      return {
        kind: "coding", time_limit_minutes: 30,
        problems: [{id: uid + "/st14", unit_id: uid, unit_title: "Lists", stage: 1, title: "Last", task: "Return last", starter: "def f(x):\n    pass\n"}],
      };
    }
    if (path === "/api/mock/run" && method === "POST") {
      return {complete: true, execution: {status: "passed", stdout: "", stderr: "", elapsed_ms: 88, test_cases: [{name: "test_ok", status: "passed", message: ""}]}};
    }
    return {};
  });
  await load("review");
  main.all("select")[1].value = "mistakes";
  await main.all("button").find((b) => b.textContent === "5問スタート").events.click();
  assert.ok(calls.some((c) => c.includes("mode=mistakes")));
  assert.ok(main.all("p").some((p) => p.textContent.includes("まだ間違えた問題はありません")));

  await main.all("button").find((b) => b.textContent === "模擬面接を開始").events.click();
  assert.ok(main.all("h3").some((h) => h.textContent.includes("Q1. Last")));
  await main.all("button").find((b) => b.textContent === "✓ Docker でテスト").events.click();
  assert.ok(main.all("strong").some((s) => s.textContent.includes("test_ok")));
});

test("Syntax editor disables Grammarly, highlights Python/SQL, handles IDE keys, and Parsons removes placed lines", async () => {
  const editorSrc = await readFile(new URL("../web/editor.js", import.meta.url), "utf8");
  const ctx = vm.createContext({
    document: {createTextNode: (t) => Object.assign(new Element("#text"), {textContent: t})},
    Object, Set, RegExp, Math, Array, String,
  });
  const mod = new vm.SourceTextModule(editorSrc, {context: ctx});
  await mod.link(() => { throw new Error("unexpected import"); });
  await mod.evaluate();
  const {highlightTokens, handleEditorKeydown, createCodeEditor} = mod.namespace;

  const pyToks = highlightTokens("def f(x): # note\n    return x + 42", "python");
  assert.ok(pyToks[0].some(([c, t]) => c === "tok-kw" && t === "def"));
  assert.ok(pyToks[0].some(([c, t]) => c === "tok-com" && t === "# note"));
  assert.ok(pyToks[1].some(([c, t]) => c === "tok-num" && t === "42"));

  const sqlToks = highlightTokens("SELECT COUNT(*) FROM users -- all", "sql");
  assert.ok(sqlToks[0].some(([c, t]) => c === "tok-kw" && t === "SELECT"));
  assert.ok(sqlToks[0].some(([c, t]) => c === "tok-bi" && t === "COUNT"));
  assert.ok(sqlToks[0].some(([c, t]) => c === "tok-com" && t === "-- all"));

  const makeNode = (tag, text, cls) => {
    const el = new Element(tag);
    if (text !== undefined) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  };
  const makeBtn = (text, fn, cls) => {
    const b = makeNode("button", text, cls);
    b.addEventListener("click", fn);
    return b;
  };
  const [box, area] = createCodeEditor({
    label: "Python 3", value: "a = 1\nb = 2", rows: 5, lang: "python",
    node: makeNode, button: makeBtn,
  });
  assert.equal(area.getAttribute("data-gramm"), "false");
  assert.equal(area.getAttribute("data-enable-grammarly"), "false");
  assert.ok(box.all("span").some((s) => s.textContent === "PY"));

  // Multi-line Tab indent + Cmd+/ comment toggle
  area.selectionStart = 0;
  area.selectionEnd = area.value.length;
  handleEditorKeydown({key: "Tab", preventDefault() {}}, area, {lang: "python"});
  assert.equal(area.value, "    a = 1\n    b = 2");
  area.selectionStart = 0;
  area.selectionEnd = area.value.length;
  handleEditorKeydown({key: "/", metaKey: true, preventDefault() {}}, area, {lang: "python"});
  assert.equal(area.value, "    # a = 1\n    # b = 2");
  handleEditorKeydown({key: "/", metaKey: true, preventDefault() {}}, area, {lang: "python"});
  assert.equal(area.value, "    a = 1\n    b = 2");

  // Auto-pair bracket wrapping selection
  area.value = "abc";
  area.selectionStart = 0;
  area.selectionEnd = 3;
  handleEditorKeydown({key: "(", preventDefault() {}}, area, {lang: "python"});
  assert.equal(area.value, "(abc)");

  // Parsons click-to-remove placed line
  const step = {id: uid + "/st06", type: "parsons", title: "Order", lines: ["x = 1", "print(x)"]};
  const {main, load} = await boot((_, path) => path === "/api/today" ? summary : {
    unit: "Lists", index: 1, total: 1, completed_steps: [], step,
  });
  await load("play", uid);
  const firstPool = main.all("button").find((b) => b.textContent === "x = 1");
  firstPool.events.click();
  assert.equal(firstPool.disabled, true);
  const placedBtn = main.all("button").find((b) => b.className === "placed-code");
  assert.ok(placedBtn);
  placedBtn.events.click();
  assert.equal(firstPool.disabled, false);
});

test("Play shows lecture-first intro gate before step 1 and reopens from topbar", async () => {
  const unitId = "s6.m05.u00";
  const payload = {
    unit: "How GPUs Actually Work",
    stage: 6,
    stage_title: "Linux・Kubernetes・GPU インフラ運用",
    module: "GPU Cluster Infrastructure",
    index: 1,
    total: 2,
    completed_steps: [],
    steps: [
      {id: `${unitId}/st01`, index: 1, type: "read", title: "Brightening a photo", complete: false, current: true},
      {id: `${unitId}/st02`, index: 2, type: "predict", title: "Check parallelism", complete: false, current: false},
    ],
    step: {id: `${unitId}/st01`, type: "read", title: "Brightening a photo", body: "Pixels run in parallel.", complete: false},
    resources: {
      objectives: ["Explain why GPUs shine on parallel pixels.", "Describe shared memory tiling."],
      estimated_minutes: 75,
      vocab: [{en: "warp", ja: "32スレッドの実行単位"}],
      lesson: "# Overview\nStart from an everyday group photo.\n## Memory\nKeep neighbor pixels on the table.",
      handson: "",
    },
  };
  const {main, session, load} = await boot((_, path) => path === "/api/today" ? summary : payload);
  await load("play", unitId);
  assert.ok(main.all("h2").some((h) => h.textContent.includes("この単元で学ぶこと")));
  assert.ok(main.all("li").some((li) => li.textContent.includes("Explain why GPUs shine")));
  assert.ok(main.all("strong").some((s) => s.textContent === "warp"));
  assert.ok(main.all("h2").some((h) => h.textContent.includes("学習の流れ")));

  const startBtn = main.all("button").find((b) => b.textContent.includes("ステップ 1（座学）から始める"));
  assert.ok(startBtn);
  await startBtn.events.click();
  assert.equal(session.get(`academy-intro-${unitId}`), "1");
  assert.ok(main.all("h1").some((h) => h.textContent === "Brightening a photo"));
  assert.ok(main.all("p").some((p) => p.textContent.includes("クイズ（予測）：Check parallelism")));

  const reopenBtn = main.all("a").find((a) => a.textContent === "📋 導入");
  assert.ok(reopenBtn);
  reopenBtn.events.click({preventDefault() {}});
  assert.ok(main.all("h2").some((h) => h.textContent.includes("この単元で学ぶこと")));
});
