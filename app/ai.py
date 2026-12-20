import ast
import json
import os
import re
import shlex
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

PROVIDER_ORDER = (
    "agy",
    "gemini",
    "codex",
    "claude",
    "gemini_api",
    "openai_compat",
    "ollama",
    "custom_cli",
)

PROVIDER_META = {
    "agy": {
        "name": "Antigravity CLI (agy)",
        "kind": "cli",
        "binary": "agy",
        "hint": "契約中の Antigravity CLI (agy) をそのまま利用できます。",
    },
    "gemini": {
        "name": "Gemini CLI (gemini)",
        "kind": "cli",
        "binary": "gemini",
        "hint": "未導入の場合は npm i -g @google/gemini-cli で利用できます。",
    },
    "codex": {
        "name": "OpenAI Codex CLI (codex)",
        "kind": "cli",
        "binary": "codex",
        "hint": "ChatGPT / Codex サブスクの codex CLI を利用できます。",
    },
    "claude": {
        "name": "Claude Code CLI (claude)",
        "kind": "cli",
        "binary": "claude",
        "hint": "Anthropic サブスクの claude CLI を利用できます。",
    },
    "gemini_api": {
        "name": "Gemini REST API",
        "kind": "api",
        "hint": "APIキーまたは環境変数 GEMINI_API_KEY で直接接続します。",
    },
    "openai_compat": {
        "name": "OpenAI 互換 API",
        "kind": "api",
        "hint": "OpenAI / OpenRouter / Groq / LM Studio 等の OpenAI 互換エンドポイント。",
    },
    "ollama": {
        "name": "Ollama (ローカル LLM)",
        "kind": "local",
        "binary": "ollama",
        "hint": "ローカルの Ollama (既定 http://127.0.0.1:11434) を利用します。",
    },
    "custom_cli": {
        "name": "カスタム CLI",
        "kind": "cli",
        "hint": "任意の CLI コマンドを指定（{prompt} 置換または標準入力渡し）。",
    },
}

DEFAULT_SETTINGS = {
    "provider": "auto",
    "model": "",
    "base_url": "",
    "custom_cmd": "",
    "language": "ja",
}

SUPPLEMENT_KINDS = {
    "deep_dive": ("🇯🇵 日本語深掘り解説", "初心者にも直感的にわかるよう、具体例・なぜ重要か・よくある落とし穴を日本語で深く解説してください。"),
    "diagram": ("📊 図解・ステップトレース", "ASCII 図解や表、小規模入力の 1 ステップごとの状態トレースを中心に解説してください。"),
    "interview": ("🎯 面接・実務応用", "LeetCode / システムデザイン面接や実務の本番運用で問われるトレードオフ・エッジケース・計算量比較を解説してください。"),
    "english": ("🔤 技術英語 & Explain 表現", "この単元を英語で説明する際に使える重要フレーズ・技術用語のニュアンス・短い模範説明文（対訳つき）を作ってください。"),
}

DRILL_KINDS = frozenset({"quiz", "code", "explain"})
DIFFICULTIES = {"basic": "基礎", "standard": "標準", "advanced": "応用"}


class AIError(RuntimeError):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def validate_http_url(url, label="Base URL"):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise AIError(f"{label} は http:// または https:// で始まる有効な URL を指定してください。", 400)
    return url.rstrip("/")


def load_raw_settings(db):
    rows = dict(db.execute("SELECT key, value FROM ai_settings").fetchall())
    merged = {**DEFAULT_SETTINGS, **{k: v for k, v in rows.items() if k in DEFAULT_SETTINGS}}
    if rows.get("api_key"):
        merged["api_key"] = rows["api_key"]
    return merged


def sanitize_settings(raw):
    return {
        "provider": raw.get("provider", "auto"),
        "model": raw.get("model", ""),
        "base_url": raw.get("base_url", ""),
        "custom_cmd": raw.get("custom_cmd", ""),
        "language": raw.get("language", "ja"),
        "api_key_set": bool(raw.get("api_key")),
    }


def save_settings(db, body):
    provider = body.get("provider", "auto")
    if provider not in ("auto", *PROVIDER_ORDER):
        raise AIError("Unsupported AI provider", 400)
    model = str(body.get("model", "")).strip()
    base_url = str(body.get("base_url", "")).strip()
    custom_cmd = str(body.get("custom_cmd", "")).strip()
    language = body.get("language", "ja")
    if language not in ("ja", "en"):
        raise AIError("Unsupported language", 400)
    if base_url:
        validate_http_url(base_url)
    if custom_cmd:
        try:
            parts = shlex.split(custom_cmd)
        except ValueError as error:
            raise AIError(f"Invalid custom command: {error}", 400) from error
        if not parts:
            raise AIError("Invalid custom command", 400)

    updates = {
        "provider": provider,
        "model": model,
        "base_url": base_url,
        "custom_cmd": custom_cmd,
        "language": language,
    }
    for key, value in updates.items():
        db.execute(
            "INSERT INTO ai_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )
    if body.get("clear_api_key") is True:
        db.execute("DELETE FROM ai_settings WHERE key='api_key'")
    elif isinstance(body.get("api_key"), str) and body["api_key"].strip():
        db.execute(
            "INSERT INTO ai_settings (key, value) VALUES ('api_key', ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (body["api_key"].strip(),),
        )
    return sanitize_settings(load_raw_settings(db))


def env_api_key(provider_id, settings):
    if settings.get("api_key"):
        return settings["api_key"]
    if provider_id == "gemini_api":
        return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    if provider_id == "openai_compat":
        return os.environ.get("OPENAI_API_KEY") or ""
    return ""


def custom_command_parts(settings):
    cmd = (settings.get("custom_cmd") or os.environ.get("CS_ACADEMY_AI_CUSTOM_CMD", "")).strip()
    if not cmd:
        return []
    try:
        return shlex.split(cmd)
    except ValueError:
        return []


def provider_statuses(settings):
    items = []
    for pid in PROVIDER_ORDER:
        meta = PROVIDER_META[pid]
        available = False
        detail = meta["hint"]
        if meta["kind"] == "cli" and "binary" in meta:
            path = shutil.which(meta["binary"])
            available = bool(path)
            if path:
                detail = f"検出済み ({path})"
        elif pid == "gemini_api":
            available = bool(env_api_key("gemini_api", settings))
            if available:
                detail = "API キー設定済み"
        elif pid == "openai_compat":
            has_url = bool(settings.get("base_url"))
            has_key = bool(env_api_key("openai_compat", settings))
            available = has_url or has_key
            if available:
                detail = "エンドポイント/キー設定済み"
        elif pid == "ollama":
            available = bool(shutil.which("ollama") or settings.get("base_url"))
            if available:
                detail = f"接続先: {settings.get('base_url') or 'http://127.0.0.1:11434'}"
        elif pid == "custom_cli":
            parts = custom_command_parts(settings)
            available = bool(parts and (os.path.isabs(parts[0]) or shutil.which(parts[0])))
            if available:
                detail = f"コマンド: {parts[0]}"
        items.append({
            "id": pid,
            "name": meta["name"],
            "kind": meta["kind"],
            "available": available,
            "detail": detail,
        })
    return items


def resolve_provider(settings, requested=None):
    chosen = requested if requested and requested != "auto" else settings.get("provider", "auto")
    statuses = {item["id"]: item for item in provider_statuses(settings)}
    if chosen != "auto":
        if chosen not in statuses:
            raise AIError(f"Unknown AI provider: {chosen}", 400)
        return chosen
    for pid in PROVIDER_ORDER:
        if statuses[pid]["available"]:
            return pid
    raise AIError(
        "利用可能な AI プロバイダーが見つかりません。AI 設定画面で agy / gemini CLI または API キーを設定してください。",
        503,
    )


def _run_subprocess(argv, *, prompt_stdin=None, timeout=90):
    env = {**os.environ, "TERM": "dumb"}
    try:
        completed = subprocess.run(
            argv,
            input=prompt_stdin,
            text=True,
            capture_output=True,
            stdin=None if prompt_stdin is not None else subprocess.DEVNULL,
            timeout=timeout + 5,
            env=env,
        )
    except FileNotFoundError as error:
        raise AIError(f"CLI が見つかりません: {argv[0]}", 503) from error
    except subprocess.TimeoutExpired as error:
        raise AIError(f"AI CLI がタイムアウトしました ({timeout}s)。", 504) from error
    except OSError as error:
        raise AIError(f"AI CLI 起動に失敗しました: {error}", 502) from error

    stdout = (completed.stdout or "").strip()
    stderr = (completed.stderr or "").strip()
    if completed.returncode != 0:
        detail = stderr or stdout or f"exit code {completed.returncode}"
        raise AIError(f"AI CLI エラー: {detail[:400]}", 502)
    if not stdout:
        raise AIError(stderr[:400] if stderr else "AI CLI から空の応答が返りました。", 502)
    return stdout


def _post_json(url, payload, headers, timeout=90):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")[:400]
        raise AIError(f"AI HTTP エラー ({error.code}): {body}", 502) from error
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        raise AIError(f"AI API 接続エラー: {error}", 502) from error


def default_invoke(provider_id, prompt, settings, timeout=90):
    model = (settings.get("model") or "").strip()
    if provider_id == "agy":
        bin_path = shutil.which("agy")
        if not bin_path:
            raise AIError("Antigravity CLI (agy) が見つかりません。", 503)
        argv = [
            bin_path, "-p", prompt,
            "--output-format", "text",
            "--disable-slash-commands",
            "--effort", "low",
            "--print-timeout", f"{timeout}s",
        ]
        if model:
            argv.extend(["--model", model])
        return _run_subprocess(argv, timeout=timeout)

    if provider_id == "gemini":
        bin_path = shutil.which("gemini")
        if not bin_path:
            raise AIError("Gemini CLI (gemini) が見つかりません。npm i -g @google/gemini-cli", 503)
        argv = [bin_path, "-p", prompt]
        if model:
            argv.extend(["-m", model])
        return _run_subprocess(argv, timeout=timeout)

    if provider_id == "codex":
        bin_path = shutil.which("codex")
        if not bin_path:
            raise AIError("Codex CLI (codex) が見つかりません。", 503)
        argv = [bin_path, "exec", "--skip-git-repo-check"]
        if model:
            argv.extend(["-m", model])
        argv.append("-")
        return _run_subprocess(argv, prompt_stdin=prompt, timeout=timeout)

    if provider_id == "claude":
        bin_path = shutil.which("claude")
        if not bin_path:
            raise AIError("Claude CLI (claude) が見つかりません。", 503)
        argv = [bin_path, "-p", prompt, "--output-format", "text"]
        if model:
            argv.extend(["--model", model])
        return _run_subprocess(argv, timeout=timeout)

    if provider_id == "custom_cli":
        parts = custom_command_parts(settings)
        if not parts:
            raise AIError("カスタム CLI コマンドが未設定です。", 400)
        if any("{prompt}" in part for part in parts):
            argv = [part.replace("{prompt}", prompt) for part in parts]
            return _run_subprocess(argv, timeout=timeout)
        return _run_subprocess(parts, prompt_stdin=prompt, timeout=timeout)

    if provider_id == "ollama":
        base = validate_http_url(settings.get("base_url") or "http://127.0.0.1:11434", "Ollama URL")
        data = _post_json(
            f"{base}/api/generate",
            {"model": model or "llama3.2", "prompt": prompt, "stream": False},
            {},
            timeout=timeout,
        )
        text = str(data.get("response", "")).strip()
        if not text:
            raise AIError("Ollama から空の応答が返りました。", 502)
        return text

    if provider_id == "gemini_api":
        key = env_api_key("gemini_api", settings)
        if not key:
            raise AIError("Gemini API キーが未設定です。", 400)
        chosen_model = urllib.parse.quote(model or "gemini-2.5-flash", safe=".-_")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{chosen_model}:generateContent"
        data = _post_json(
            url,
            {"contents": [{"parts": [{"text": prompt}]}]},
            {"x-goog-api-key": key},
            timeout=timeout,
        )
        candidates = data.get("candidates") or []
        parts = (candidates[0].get("content", {}).get("parts") or []) if candidates else []
        text = "".join(str(p.get("text", "")) for p in parts).strip()
        if not text:
            raise AIError("Gemini API からテキスト応答が返りませんでした。", 502)
        return text

    if provider_id == "openai_compat":
        base = validate_http_url(settings.get("base_url") or "https://api.openai.com/v1", "API Base URL")
        key = env_api_key("openai_compat", settings)
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        data = _post_json(
            f"{base}/chat/completions",
            {
                "model": model or "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "You are a helpful CS Academy tutor."},
                    {"role": "user", "content": prompt},
                ],
            },
            headers,
            timeout=timeout,
        )
        choices = data.get("choices") or []
        text = str(choices[0].get("message", {}).get("content", "")).strip() if choices else ""
        if not text:
            raise AIError("OpenAI 互換 API から空の応答が返りました。", 502)
        return text

    raise AIError(f"Unsupported AI provider: {provider_id}", 400)


def extract_json_object(raw):
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            text = text[start:end + 1]
    try:
        parsed = json.loads(text)
    except ValueError as error:
        raise AIError(f"AI の出力を JSON として解析できませんでした: {error}", 502) from error
    if not isinstance(parsed, dict):
        raise AIError("AI の出力 JSON はオブジェクトである必要があります。", 502)
    return parsed


def _req_str(obj, key):
    val = obj.get(key)
    if not isinstance(val, str) or not val.strip():
        raise AIError(f"生成結果の項目 `{key}` が不正または空です。", 502)
    return val.strip()


def validate_drill(kind, data):
    if kind == "quiz":
        title = _req_str(data, "title")
        prompt = _req_str(data, "prompt")
        code = str(data.get("code", "")).rstrip()
        choices = data.get("choices")
        if not isinstance(choices, list) or len(choices) != 4:
            raise AIError("quiz の choices は 4 つ必要です。", 502)
        clean_choices = []
        for choice in choices:
            if not isinstance(choice, dict):
                raise AIError("quiz の choice 形式が不正です。", 502)
            clean_choices.append({
                "text": _req_str(choice, "text"),
                "why": _req_str(choice, "why"),
            })
        answer = data.get("answer")
        if type(answer) is not int or not (0 <= answer < 4):
            raise AIError("quiz の answer は 0〜3 の整数である必要があります。", 502)
        return {
            "title": title,
            "prompt": prompt,
            "code": code,
            "choices": clean_choices,
            "answer": answer,
        }

    if kind == "code":
        title = _req_str(data, "title")
        task = _req_str(data, "task")
        starter = _req_str(data, "starter") + "\n"
        tests = _req_str(data, "tests") + "\n"
        solution = str(data.get("solution", "")).strip()
        explanation = str(data.get("explanation", "")).strip()
        try:
            ast.parse(starter)
            test_tree = ast.parse(tests)
        except SyntaxError as error:
            raise AIError(f"生成された Python コードに構文エラーがあります: {error}", 502) from error
        if not any(isinstance(node, ast.Assert) for node in ast.walk(test_tree)):
            raise AIError("生成されたテストには assert 文が必要です。", 502)
        raw_hints = data.get("hints") or []
        if not isinstance(raw_hints, list):
            raw_hints = []
        hints = [str(item).strip() for item in raw_hints if str(item).strip()][:3]
        while len(hints) < 3:
            hints.append(f"ステップ {len(hints) + 1}: 入力と戻り値の型・境界条件を確認しましょう。")
        return {
            "title": title,
            "task": task,
            "starter": starter,
            "tests": tests,
            "solution": solution,
            "explanation": explanation,
            "hints": hints,
        }

    if kind == "explain":
        title = _req_str(data, "title")
        prompt = _req_str(data, "prompt")
        rubric = data.get("rubric")
        if not isinstance(rubric, list) or len(rubric) < 2:
            raise AIError("explain の rubric は 2 項目以上必要です。", 502)
        clean_rubric = [str(item).strip() for item in rubric if str(item).strip()][:6]
        if len(clean_rubric) < 2:
            raise AIError("explain の rubric が不足しています。", 502)
        model_answer = _req_str(data, "model_answer")
        return {
            "title": title,
            "prompt": prompt,
            "rubric": clean_rubric,
            "model_answer": model_answer,
        }

    raise AIError(f"Unsupported drill kind: {kind}", 400)


def unit_context_block(title, lesson, vocab, *, step=None, code="", output=""):
    vocab_lines = "\n".join(f"- {v['en']}: {v['ja']}" for v in vocab[:20])
    parts = [
        f"Unit: {title}",
        "Lesson excerpt:\n" + lesson[:2800],
    ]
    if vocab_lines:
        parts.append("Key vocabulary:\n" + vocab_lines)
    if step:
        step_info = f"Current step ({step.get('type')}): {step.get('title')}"
        if step.get("task"):
            step_info += f"\nTask: {step['task']}"
        if step.get("prompt"):
            step_info += f"\nPrompt: {step['prompt']}"
        if step.get("body"):
            step_info += f"\nStep body:\n{step['body'][:1200]}"
        parts.append(step_info)
    if code:
        parts.append(f"Learner code:\n```python\n{code[:2500]}\n```")
    if output:
        parts.append(f"Execution output:\n```text\n{output[:1500]}\n```")
    return "\n\n".join(parts)


def build_ask_prompt(context, question, history, language="ja"):
    hist_lines = [
        f"{'Learner' if m['role'] == 'user' else 'Tutor'}: {m['body'][:600]}"
        for m in history[-6:]
    ]
    hist_block = "\n".join(hist_lines) if hist_lines else "(none)"
    lang_note = "原則日本語で、重要な英語技術用語は英語を併記して" if language == "ja" else "Answer concisely in English"
    return (
        "あなたは CS Academy の専属コンピュータサイエンス講師です。\n"
        f"{lang_note}、分かりやすく簡潔な Markdown で質問に答えてください。\n"
        "学習者がコードを間違えている場合は、いきなり答えを丸投げせず考え方のヒントと具体例を示してください。\n\n"
        f"=== 教材コンテキスト ===\n{context}\n\n"
        f"=== 直近の会話 ===\n{hist_block}\n\n"
        f"=== 学習者の質問 ===\n{question}"
    )


def build_supplement_prompt(context, kind, focus="", language="ja"):
    label, instruction = SUPPLEMENT_KINDS[kind]
    focus_line = f"\n追加フォーカス: {focus}" if focus else ""
    lang_note = "日本語（技術用語は英語併記）" if language == "ja" else "English"
    return (
        f"あなたは CS Academy の教材ライターです。言語: {lang_note}\n"
        f"トピック: {label}\n"
        f"指示: {instruction}{focus_line}\n"
        "既存の解説を丸写しせず、理解が深まる具体例・ASCII図解・比較表・面接/実務チェックポイントを Markdown で作成してください。\n"
        "出力はそのまま教材として保存する Markdown 本文のみ（前置き不要、400〜1200文字程度）にしてください。\n\n"
        f"=== 単元コンテキスト ===\n{context}"
    )


def build_drill_prompt(context, kind, difficulty="standard", focus="", language="ja"):
    diff_label = DIFFICULTIES.get(difficulty, "標準")
    focus_line = f"追加テーマ: {focus}\n" if focus else ""
    lang_note = "説明・選択肢・ヒントは日本語（技術用語は英語併記）" if language == "ja" else "English"
    if kind == "quiz":
        schema = (
            '{"title": "問題タイトル", "prompt": "設問文", "code": "任意の短いコード断片または空文字", '
            '"choices": [{"text": "選択肢1", "why": "正誤理由"}, {"text": "2", "why": "..."}, '
            '{"text": "3", "why": "..."}, {"text": "4", "why": "..."}], "answer": 0}'
        )
    elif kind == "code":
        schema = (
            '{"title": "課題名", "task": "要件と入出力の説明", '
            '"starter": "def solve(nums):\\n    # TODO\\n    pass", '
            '"tests": "assert solve([1, 2]) == 3\\nassert solve([]) == 0", '
            '"solution": "def solve(nums):\\n    return sum(nums)", '
            '"explanation": "計算量と解法の解説", '
            '"hints": ["ヒント1", "ヒント2", "ヒント3"]}'
        )
    else:
        schema = (
            '{"title": "設計・説明テーマ", "prompt": "面接官からの質問文", '
            '"rubric": ["評価観点1", "評価観点2", "評価観点3"], '
            '"model_answer": "模範回答（英語と日本語ポイント）"}'
        )
    extra = (
        "code 問題では tests に unittest や import を使わず、starter の関数を直接呼ぶ純粋な assert 文を3件以上書いてください。"
        if kind == "code" else ""
    )
    return (
        f"あなたは CS Academy の問題作成 AI です。難易度: {diff_label}。{lang_note}。\n"
        f"{focus_line}{extra}\n"
        "出力は必ず **1 つの有効な JSON オブジェクトのみ** にしてください（余計な説明文は不要）。\n"
        f"JSON スキーマ:\n{schema}\n\n"
        f"=== 単元コンテキスト ===\n{context}"
    )


def build_review_prompt(context, rubric, response, language="ja"):
    rubric_text = "\n".join(f"- {item}" for item in rubric)
    lang_note = "日本語で丁寧にフィードバックしてください。" if language == "ja" else "Provide concise feedback in English."
    return (
        f"あなたは技術面接官兼チューターです。{lang_note}\n"
        "学習者の説明を評価項目（Rubric）に照らして採点・添削し、以下を簡潔に出力してください:\n"
        "1. 評価項目ごとの判定（✅ / △）\n"
        "2. 良かった点\n"
        "3. 不足している観点と改善例（英語で説明する場合の自然なフレーズ1つ含む）\n\n"
        f"=== 評価項目 (Rubric) ===\n{rubric_text}\n\n"
        f"=== 学習者の回答 ===\n{response}\n\n"
        f"=== 単元コンテキスト ===\n{context}"
    )


class AIBridge:
    def __init__(self, invoker=None, *, timeout=90):
        self.invoker = invoker or default_invoke
        self.timeout = timeout

    def invoke(self, provider_id, prompt, settings):
        return self.invoker(provider_id, prompt, settings, self.timeout)

    def test_connection(self, settings, requested_provider=None):
        provider_id = resolve_provider(settings, requested_provider)
        started = time.monotonic()
        reply = self.invoke(
            provider_id,
            "Reply with ONLY the word OK.",
            settings,
        )
        latency_ms = int((time.monotonic() - started) * 1000)
        return {
            "ok": True,
            "provider": provider_id,
            "provider_name": PROVIDER_META[provider_id]["name"],
            "latency_ms": latency_ms,
            "reply": reply[:200],
        }
