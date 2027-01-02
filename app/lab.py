SQL_DATASETS = {
    "ecommerce": {
        "id": "ecommerce",
        "title": "E-Commerce（ECサイト注文データ）",
        "description": "users / products / orders / order_items の 4 テーブル。JOIN・GROUP BY・HAVING・NULL 処理・ウィンドウ関数の練習に最適です。",
        "tables": [
            {"name": "users", "columns": ["id (PK)", "name", "plan", "country", "created_at"]},
            {"name": "products", "columns": ["id (PK)", "name", "category", "price_jpy"]},
            {"name": "orders", "columns": ["id (PK)", "user_id (FK)", "status", "ordered_at"]},
            {"name": "order_items", "columns": ["id (PK)", "order_id (FK)", "product_id (FK)", "qty"]},
        ],
        "starter_sql": (
            "SELECT u.name, o.id AS order_id, o.status, o.ordered_at\n"
            "FROM users AS u\n"
            "LEFT JOIN orders AS o ON o.user_id = u.id\n"
            "ORDER BY u.id, o.id;"
        ),
        "setup_sql": """
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    plan TEXT NOT NULL,
    country TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price_jpy INTEGER NOT NULL
);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    status TEXT NOT NULL,
    ordered_at TEXT NOT NULL
);
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    qty INTEGER NOT NULL
);

INSERT INTO users VALUES
    (1, 'Aoi', 'pro', 'JP', '2026-01-10'),
    (2, 'Ren', 'free', 'JP', '2026-01-15'),
    (3, 'Mina', 'pro', 'US', '2026-02-01'),
    (4, 'Ken', 'free', 'JP', '2026-02-12'),
    (5, 'Sora', 'enterprise', 'SG', '2026-03-03');

INSERT INTO products VALUES
    (10, 'Mechanical Keyboard', 'hardware', 18000),
    (11, 'USB-C Hub', 'hardware', 5000),
    (12, 'CS Handbook', 'book', 4000),
    (13, 'Cloud Credit', 'service', 10000);

INSERT INTO orders VALUES
    (101, 1, 'paid', '2026-03-10'),
    (102, 1, 'paid', '2026-04-02'),
    (103, 2, 'cancelled', '2026-04-05'),
    (104, 3, 'paid', '2026-04-08'),
    (105, 5, 'paid', '2026-04-11'),
    (106, 5, 'pending', '2026-04-15');

INSERT INTO order_items VALUES
    (1, 101, 10, 1),
    (2, 101, 11, 2),
    (3, 102, 12, 2),
    (4, 103, 10, 1),
    (5, 104, 13, 3),
    (6, 105, 10, 2),
    (7, 105, 12, 1);
""",
    },
    "saas_ops": {
        "id": "saas_ops",
        "title": "SaaS Ops（SRE・障害運用ログ）",
        "description": "services / deployments / incidents の 3 テーブル。SLI/MTTR 集計・デプロイ頻度・未解決インシデント検知など実務 SRE 向けクエリを学べます。",
        "tables": [
            {"name": "services", "columns": ["id (PK)", "name", "team", "tier"]},
            {"name": "deployments", "columns": ["id (PK)", "service_id (FK)", "version", "deployed_at", "success"]},
            {"name": "incidents", "columns": ["id (PK)", "service_id (FK)", "severity", "downtime_min", "resolved"]},
        ],
        "starter_sql": (
            "SELECT s.name, s.tier, i.severity, i.downtime_min\n"
            "FROM services AS s\n"
            "LEFT JOIN incidents AS i ON i.service_id = s.id\n"
            "ORDER BY s.id, i.id;"
        ),
        "setup_sql": """
CREATE TABLE services (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    team TEXT NOT NULL,
    tier INTEGER NOT NULL
);
CREATE TABLE deployments (
    id INTEGER PRIMARY KEY,
    service_id INTEGER NOT NULL REFERENCES services(id),
    version TEXT NOT NULL,
    deployed_at TEXT NOT NULL,
    success INTEGER NOT NULL
);
CREATE TABLE incidents (
    id INTEGER PRIMARY KEY,
    service_id INTEGER NOT NULL REFERENCES services(id),
    severity TEXT NOT NULL,
    downtime_min INTEGER NOT NULL,
    resolved INTEGER NOT NULL
);

INSERT INTO services VALUES
    (1, 'auth-api', 'identity', 1),
    (2, 'billing-worker', 'payments', 1),
    (3, 'search-index', 'discovery', 2),
    (4, 'email-relay', 'growth', 3);

INSERT INTO deployments VALUES
    (1, 1, 'v2.1.0', '2026-04-01', 1),
    (2, 1, 'v2.1.1', '2026-04-03', 0),
    (3, 1, 'v2.1.2', '2026-04-04', 1),
    (4, 2, 'v1.4.0', '2026-04-02', 1),
    (5, 3, 'v3.0.0', '2026-04-05', 0),
    (6, 3, 'v3.0.1', '2026-04-06', 1);

INSERT INTO incidents VALUES
    (10, 1, 'SEV1', 42, 1),
    (11, 1, 'SEV2', 18, 1),
    (12, 2, 'SEV1', 15, 0),
    (13, 3, 'SEV2', 30, 1),
    (14, 3, 'SEV3', 10, 1);
""",
    },
    "company": {
        "id": "company",
        "title": "Company（組織階層・給与）",
        "description": "departments / employees の 2 テーブル。自己結合（上司と部下）・部署ごとの最高給与・ウィンドウ関数の練習向けです。",
        "tables": [
            {"name": "departments", "columns": ["id (PK)", "name", "budget_k"]},
            {"name": "employees", "columns": ["id (PK)", "name", "dept_id (FK)", "manager_id (FK)", "salary_k"]},
        ],
        "starter_sql": (
            "SELECT e.name AS employee, m.name AS manager, d.name AS dept, e.salary_k\n"
            "FROM employees AS e\n"
            "JOIN departments AS d ON d.id = e.dept_id\n"
            "LEFT JOIN employees AS m ON m.id = e.manager_id\n"
            "ORDER BY e.id;"
        ),
        "setup_sql": """
CREATE TABLE departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    budget_k INTEGER NOT NULL
);
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    dept_id INTEGER NOT NULL REFERENCES departments(id),
    manager_id INTEGER REFERENCES employees(id),
    salary_k INTEGER NOT NULL
);

INSERT INTO departments VALUES
    (1, 'Platform', 500),
    (2, 'Product', 380),
    (3, 'Security', 240);

INSERT INTO employees VALUES
    (1, 'Haru', 1, NULL, 180),
    (2, 'Yui', 1, 1, 145),
    (3, 'Kai', 1, 1, 130),
    (4, 'Rina', 2, NULL, 170),
    (5, 'Toma', 2, 4, 125),
    (6, 'Natsuki', 3, 1, 155);
""",
    },
}


SQL_QUESTS = [
    {
        "id": "ec-paid-revenue",
        "dataset": "ecommerce",
        "title": "Q1: ユーザー別の支払い済み売上合計",
        "difficulty": "basic",
        "prompt": "orders.status = 'paid' の注文だけを集計し、ユーザーごとに `name` と合計金額 `revenue`（qty * price_jpy）を `revenue` 降順で返してください。",
        "hint": "users → orders → order_items → products を JOIN し、WHERE o.status = 'paid' と GROUP BY u.id, u.name を使います。",
        "solution_sql": (
            "SELECT u.name, SUM(oi.qty * p.price_jpy) AS revenue\n"
            "FROM users AS u\n"
            "JOIN orders AS o ON o.user_id = u.id\n"
            "JOIN order_items AS oi ON oi.order_id = o.id\n"
            "JOIN products AS p ON p.id = oi.product_id\n"
            "WHERE o.status = 'paid'\n"
            "GROUP BY u.id, u.name\n"
            "ORDER BY revenue DESC;"
        ),
        "expected_columns": ["name", "revenue"],
        "expected_rows": [["Sora", 40000], ["Aoi", 36000], ["Mina", 30000]],
        "ordered": True,
    },
    {
        "id": "ec-no-orders",
        "dataset": "ecommerce",
        "title": "Q2: 注文履歴が 0 件のユーザー",
        "difficulty": "basic",
        "prompt": "まだ一度も注文していないユーザーの `name` を昇順で返してください（LEFT JOIN + IS NULL パターン）。",
        "hint": "users LEFT JOIN orders ON o.user_id = u.id とし、WHERE o.id IS NULL で絞り込みます。",
        "solution_sql": (
            "SELECT u.name\n"
            "FROM users AS u\n"
            "LEFT JOIN orders AS o ON o.user_id = u.id\n"
            "WHERE o.id IS NULL\n"
            "ORDER BY u.name ASC;"
        ),
        "expected_columns": ["name"],
        "expected_rows": [["Ken"]],
        "ordered": True,
    },
    {
        "id": "ec-category-qty",
        "dataset": "ecommerce",
        "title": "Q3: 支払い済み注文のカテゴリ別販売数（3個以上）",
        "difficulty": "standard",
        "prompt": "status = 'paid' の注文に限り、products.category ごとの販売総数 `total_qty` を集計し、3個以上のカテゴリだけ `total_qty` 降順・`category` 昇順で返してください。",
        "hint": "集計後の条件絞り込みは WHERE ではなく HAVING を使います。",
        "solution_sql": (
            "SELECT p.category, SUM(oi.qty) AS total_qty\n"
            "FROM products AS p\n"
            "JOIN order_items AS oi ON oi.product_id = p.id\n"
            "JOIN orders AS o ON o.id = oi.order_id\n"
            "WHERE o.status = 'paid'\n"
            "GROUP BY p.category\n"
            "HAVING SUM(oi.qty) >= 3\n"
            "ORDER BY total_qty DESC, p.category ASC;"
        ),
        "expected_columns": ["category", "total_qty"],
        "expected_rows": [["hardware", 5], ["book", 3], ["service", 3]],
        "ordered": True,
    },
    {
        "id": "sre-tier1-unresolved",
        "dataset": "saas_ops",
        "title": "Q4: Tier 1 サービスの未解決インシデント",
        "difficulty": "basic",
        "prompt": "tier = 1 かつ未解決（resolved = 0）のインシデントについて、サービス名 `name`, `severity`, `downtime_min` を返してください。",
        "hint": "services と incidents を JOIN し、WHERE s.tier = 1 AND i.resolved = 0 を指定します。",
        "solution_sql": (
            "SELECT s.name, i.severity, i.downtime_min\n"
            "FROM services AS s\n"
            "JOIN incidents AS i ON i.service_id = s.id\n"
            "WHERE s.tier = 1 AND i.resolved = 0;"
        ),
        "expected_columns": ["name", "severity", "downtime_min"],
        "expected_rows": [["billing-worker", "SEV1", 15]],
        "ordered": False,
    },
    {
        "id": "sre-downtime-summary",
        "dataset": "saas_ops",
        "title": "Q5: 全サービスの累計ダウンタイム（障害0件も含む）",
        "difficulty": "standard",
        "prompt": "障害がないサービスも含めて、すべてのサービス名 `name` と累計ダウンタイム `total_downtime`（NULL は 0）を降順・名前昇順で返してください。",
        "hint": "LEFT JOIN と COALESCE(SUM(i.downtime_min), 0) を組み合わせます。",
        "solution_sql": (
            "SELECT s.name, COALESCE(SUM(i.downtime_min), 0) AS total_downtime\n"
            "FROM services AS s\n"
            "LEFT JOIN incidents AS i ON i.service_id = s.id\n"
            "GROUP BY s.id, s.name\n"
            "ORDER BY total_downtime DESC, s.name ASC;"
        ),
        "expected_columns": ["name", "total_downtime"],
        "expected_rows": [
            ["auth-api", 60],
            ["search-index", 40],
            ["billing-worker", 15],
            ["email-relay", 0],
        ],
        "ordered": True,
    },
    {
        "id": "sre-deploy-success",
        "dataset": "saas_ops",
        "title": "Q6: デプロイ失敗があったサービスの成功率",
        "difficulty": "advanced",
        "prompt": "失敗デプロイ（success = 0）を1回以上経験したサービスについて、`name` と成功デプロイ数 `ok_count`・総デプロイ数 `total_count` を `name` 昇順で返してください。",
        "hint": "GROUP BY した後に HAVING SUM(CASE WHEN d.success = 0 THEN 1 ELSE 0 END) >= 1 で絞り込めます。",
        "solution_sql": (
            "SELECT s.name, SUM(d.success) AS ok_count, COUNT(*) AS total_count\n"
            "FROM services AS s\n"
            "JOIN deployments AS d ON d.service_id = s.id\n"
            "GROUP BY s.id, s.name\n"
            "HAVING SUM(CASE WHEN d.success = 0 THEN 1 ELSE 0 END) >= 1\n"
            "ORDER BY s.name ASC;"
        ),
        "expected_columns": ["name", "ok_count", "total_count"],
        "expected_rows": [["auth-api", 2, 3], ["search-index", 1, 2]],
        "ordered": True,
    },
    {
        "id": "co-self-join",
        "dataset": "company",
        "title": "Q7: 自己結合 — 上司が設定されている社員一覧",
        "difficulty": "standard",
        "prompt": "employees テーブルを自己結合し、上司がいる社員の `employee` 名と上司の `manager` 名を `employee` 昇順で返してください。",
        "hint": "FROM employees AS e JOIN employees AS m ON m.id = e.manager_id を使います。",
        "solution_sql": (
            "SELECT e.name AS employee, m.name AS manager\n"
            "FROM employees AS e\n"
            "JOIN employees AS m ON m.id = e.manager_id\n"
            "ORDER BY e.name ASC;"
        ),
        "expected_columns": ["employee", "manager"],
        "expected_rows": [["Kai", "Haru"], ["Natsuki", "Haru"], ["Toma", "Rina"], ["Yui", "Haru"]],
        "ordered": True,
    },
    {
        "id": "co-top-salary",
        "dataset": "company",
        "title": "Q8: 部署ごとの最高給与社員（ウィンドウ関数）",
        "difficulty": "advanced",
        "prompt": "部署ごとに給与が最も高い社員の `dept`, `name`, `salary_k` を `dept` 昇順で返してください。",
        "hint": "ROW_NUMBER() OVER (PARTITION BY e.dept_id ORDER BY e.salary_k DESC) を CTE で計算して rn = 1 を抽出します。",
        "solution_sql": (
            "WITH ranked AS (\n"
            "    SELECT d.name AS dept, e.name, e.salary_k,\n"
            "           ROW_NUMBER() OVER (PARTITION BY e.dept_id ORDER BY e.salary_k DESC) AS rn\n"
            "    FROM employees AS e\n"
            "    JOIN departments AS d ON d.id = e.dept_id\n"
            ")\n"
            "SELECT dept, name, salary_k\n"
            "FROM ranked\n"
            "WHERE rn = 1\n"
            "ORDER BY dept ASC;"
        ),
        "expected_columns": ["dept", "name", "salary_k"],
        "expected_rows": [["Platform", "Haru", 180], ["Product", "Rina", 170], ["Security", "Natsuki", 155]],
        "ordered": True,
    },
]


PYTHON_PRESETS = [
    {
        "id": "aliasing",
        "title": "リストのエイリアス vs コピー（#id を確認）",
        "source": (
            "a = ['web01', 'web02']\n"
            "b = a          # 同じリストオブジェクトを指す\n"
            "c = a.copy()   # 別オブジェクトを作成\n"
            "b.append('db01')\n"
            "print('a:', a)\n"
            "print('c:', c)\n"
        ),
    },
    {
        "id": "recursion",
        "title": "再帰のコールスタック（階乗 / 合計）",
        "source": (
            "def sum_to(n):\n"
            "    if n <= 1:\n"
            "        return n\n"
            "    sub = sum_to(n - 1)\n"
            "    return n + sub\n"
            "\n"
            "result = sum_to(4)\n"
            "print('result:', result)\n"
        ),
    },
    {
        "id": "two-pointers",
        "title": "Two Pointers（ソート済み配列のペア探索）",
        "source": (
            "nums = [2, 5, 7, 11, 15]\n"
            "target = 18\n"
            "left, right = 0, len(nums) - 1\n"
            "while left < right:\n"
            "    total = nums[left] + nums[right]\n"
            "    if total == target:\n"
            "        print('found:', left, right)\n"
            "        break\n"
            "    if total < target:\n"
            "        left += 1\n"
            "    else:\n"
            "        right -= 1\n"
        ),
    },
    {
        "id": "sliding-window",
        "title": "Sliding Window（連続 k 要素の最大和）",
        "source": (
            "loads = [3, 1, 5, 2, 6, 4]\n"
            "k = 3\n"
            "window = sum(loads[:k])\n"
            "best = window\n"
            "for i in range(k, len(loads)):\n"
            "    window += loads[i] - loads[i - k]\n"
            "    if window > best:\n"
            "        best = window\n"
            "print('best:', best)\n"
        ),
    },
    {
        "id": "binary-search",
        "title": "Binary Search（探索範囲の半分化）",
        "source": (
            "arr = [4, 10, 15, 22, 31, 48, 56]\n"
            "target = 31\n"
            "lo, hi = 0, len(arr) - 1\n"
            "while lo <= hi:\n"
            "    mid = (lo + hi) // 2\n"
            "    if arr[mid] == target:\n"
            "        print('index:', mid)\n"
            "        break\n"
            "    if arr[mid] < target:\n"
            "        lo = mid + 1\n"
            "    else:\n"
            "        hi = mid - 1\n"
        ),
    },
    {
        "id": "bfs",
        "title": "BFS グラフ探索（deque の動き）",
        "source": (
            "from collections import deque\n"
            "graph = {'A': ['B', 'C'], 'B': ['D'], 'C': ['D', 'E'], 'D': [], 'E': []}\n"
            "q = deque(['A'])\n"
            "seen = ['A']\n"
            "while q:\n"
            "    node = q.popleft()\n"
            "    for nxt in graph[node]:\n"
            "        if nxt not in seen:\n"
            "            seen.append(nxt)\n"
            "            q.append(nxt)\n"
            "print('order:', seen)\n"
        ),
    },
]


CAREER_TRACKS = [
    {
        "id": "cs50-zero",
        "title": "🌱 Phase 0: 完全初学者スタート（CS50 流ゼロから入門）",
        "subtitle": "未経験から計算論的思考・文字/色・最初のPython・デバッグ・Git・エラーの読み方まで",
        "units": [
            "s0.m00.u01", "s0.m00.u02", "s0.m00.u03", "s0.m00.u04",
            "s0.m01.u03", "s0.m02.u01", "s0.m04.u01", "s0.m05.u01",
            "s1.m01.u01", "s1.m01.u03", "s1.m02.u01", "s1.m02.u02",
        ],
    },
    {
        "id": "python-pro",
        "title": "🐍 Phase 1: Python 実務マスター（ジュニア基礎）",
        "subtitle": "基本文法から collections・ジェネレータ・型ヒント・pytest・CLI ツールまで",
        "units": [
            "s1.m03.u01", "s1.m03.u03", "s1.m03.u05", "s1.m03.u06",
            "s1.m04.u05", "s1.m04.u06", "s1.m05.u02", "s1.m07.u02",
            "s1.m07.u05", "s1.boss.u01",
        ],
    },
    {
        "id": "algo-interview",
        "title": "⚡ Phase 2: アルゴリズム & データ構造（Recursion / LeetCode 相当）",
        "subtitle": "計算量・ハッシュ・再帰・木・グラフ・DP・頻出 5 パターン",
        "units": [
            "s2.m02.u01", "s2.m03.u03", "s2.m03.u04", "s2.m04.u01",
            "s2.m05.u01", "s2.m06.u01", "s2.m06.u03", "s2.m07.u01",
            "s2.m08.u01", "s2.m08.u02", "s2.m08.u03", "s2.m08.u04",
        ],
    },
    {
        "id": "web-db-sec",
        "title": "🌐 Phase 3: Web・SQL・セキュリティ実践（フルスタック）",
        "subtitle": "HTTP・TypeScript・SQL・インデックス・FastAPI・OWASP 脆弱性対策",
        "units": [
            "s3.m01.u01", "s3.m01.u06", "s3.m02.u01", "s3.m02.u02",
            "s3.m02.u04", "s3.m02.u05", "s3.m03.u01", "s3.m03.u02",
            "s3.m04.u02", "s3.m04.u03", "s3.m04.u05",
        ],
    },
    {
        "id": "systems-infra",
        "title": "🖥 Phase 4: OS・ネットワーク・設計・Docker/K8s（ミドル→シニア）",
        "subtitle": "Cポインタ・プロセス/スレッド・TCP/UDP・設計書/SOLID・CI・デザインパターン・K8s",
        "units": [
            "s4.m01.u01", "s4.m01.u03", "s4.m03.u01", "s4.m04.u01",
            "s4.m05.u03", "s5.m02.u01", "s5.m03.u03", "s5.m04.u01",
            "s5.m05.u06", "s6.m02.u01", "s6.m03.u02",
        ],
    },
    {
        "id": "sysdesign-ai",
        "title": "🏛 Phase 5: システムデザイン & AI エンジニアリング（シニア到達）",
        "subtitle": "DDIA 分散基盤・大規模設計・RAG・A/Bテスト・ML・AI ハーネス・Capstone",
        "units": [
            "s7.m02.u01", "s7.m02.u05", "s7.m02.u08", "s7.m03.u01",
            "s7.m03.u02", "s7.m03.u07", "s7.m04.u03", "s7.m04.u08",
            "s7.m04.u18", "s7.m04.u19", "s7.m04.u20",
            "s7.capstone.u01", "s7.capstone.u05",
        ],
    },
]


SYSTEM_DESIGN_PROMPTS = [
    {
        "id": "sd-rate-limiter",
        "title": "分散 Rate Limiter の設計",
        "unit_id": "s7.m03.u07",
        "prompt": "100 万 req/sec の API ゲートウェイ向けに、ユーザー単位・IP 単位で動作する分散 Rate Limiter を設計してください。アルゴリズム選定（Token Bucket / Sliding Window Log）、Redis 障害時の fail-open / fail-close 判断、レイテンシと整合性のトレードオフを説明しましょう。",
        "rubric": [
            "機能要件・非機能要件（レイテンシ、可用性、QPS）を最初に定量化している",
            "制限アルゴリズムの選定理由とメモリ使用量のトレードオフがある",
            "分散 Redis クラスタやホットキー・レースコンディション（Lua / atomic）への言及がある",
            "障害時の振る舞い（fail-open vs fail-close）と監視指標を説明している",
            "レスポンスヘッダー（429 / Retry-After）などクライアント連携を含めている",
        ],
    },
    {
        "id": "sd-url-shortener",
        "title": "URL Shortener の設計",
        "unit_id": "s7.m03.u02",
        "prompt": "読み取り 100:1、月間 1 億新規短縮 URL をさばく短縮 URL サービスを設計してください。Base62 採番戦略（ハッシュ衝突 vs Snowflake / レンジ採番）、301 と 302 の使い分け、キャッシュ戦略と DB パーティショニングを説明しましょう。",
        "rubric": [
            "トラフィック・ストレージ容量の概算（5 年分など）ができている",
            "一意コード生成方式の衝突・予測可能性・スケーラビリティを比較している",
            "301 vs 302 の選択理由（キャッシュ効率とアクセス解析）が明確",
            "ホット URL のキャッシュ戦略と DB シャーディングキーが適切",
            "悪用防止（レート制限・フィッシング対策）に触れている",
        ],
    },
    {
        "id": "sd-chat",
        "title": "リアルタイム Chat システムの設計",
        "unit_id": "s7.m03.u04",
        "prompt": "1対1 と最大 500 人グループチャットの両方を支えるリアルタイムメッセージング基盤を設計してください。WebSocket 接続管理、メッセージ順序保証・既読同期、オフライン配信、KV ストレージ選定（Cassandra/Scylla vs RDB）を整理しましょう。",
        "rubric": [
            "ステートフルな WebSocket ゲートウェイと Presence サービスの分離ができている",
            "1対1 とグループ（fan-out）の配信経路の違いを説明している",
            "タイムスタンプではなく単調増加 ID 等による順序保証の議論がある",
            "オフライン端末へのプッシュ通知・再同期・冪等性が設計されている",
            "メッセージ履歴のパーティションキーと保持ポリシーが妥当",
        ],
    },
    {
        "id": "sd-news-feed",
        "title": "News Feed システムの設計",
        "unit_id": "s7.m03.u03",
        "prompt": "数億ユーザーの SNS 向けにタイムライン生成システムを設計してください。Fan-out on write（Push）と Fan-out on read（Pull）のハイブリッド戦略、芸能人（Celebrity 問題）への対処、カーソルベースページネーションを説明しましょう。",
        "rubric": [
            "書き込み時ファンアウトと読み込み時ファンアウトのコスト比較が明確",
            "フォロワーが多いアカウント向けのハイブリッド設計ができている",
            "タイムラインキャッシュ（ID リストのみ保存＋ハイドレーション）を説明している",
            "オフセットではなくカーソルベースページネーションを選んでいる",
            "ランキング・障害時フォールバックへの配慮がある",
        ],
    },
    {
        "id": "sd-kv-store",
        "title": "分散 Key-Value ストアの設計",
        "unit_id": "s7.m03.u09",
        "prompt": "高可用性・水平スケールする分散 KV ストア（Dynamo 系）を設計してください。Consistent Hashing と仮想ノード、Quorum（N, W, R）、衝突解消（Vector Clock / LWW）、Gossip プロトコルと Sloppy Quorum + Hinted Handoff を説明しましょう。",
        "rubric": [
            "Consistent Hashing と仮想ノードによる負荷偏り軽減を説明している",
            "N / W / R の関係（W + R > N）と強い整合性 vs 結果整合性の比較がある",
            "書き込み衝突検知（Vector Clock）と LWW の落とし穴を述べている",
            "ノード障害検知（Gossip）と一時障害時の Hinted Handoff を説明している",
            "永続化エンジン（LSM-Tree / WAL / SSTable）への理解が示されている",
        ],
    },
    {
        "id": "sd-hybrid-rag",
        "title": "エンタープライズ向けハイブリッド RAG 検索の設計",
        "unit_id": "s7.m04.u08",
        "prompt": "社内ドキュメント 500 万件を対象に、権限（ACL）を守りながら p95 1.5 秒以内で回答するハイブリッド RAG 検索システムを設計してください。Chunking・BM25+Dense 検索・RRF/Reranker・ACL フィルタ・オフライン評価（evals）を説明しましょう。",
        "rubric": [
            "インデックスパイプライン（更新・重複排除・チャンキング戦略）が設計されている",
            "BM25 と Dense Vector のハイブリッド検索および RRF / Rerank の役割が明確",
            "情報漏洩を防ぐ検索時 ACL 事前フィルタリングの設計がある",
            "ハルシネーション抑制・出典引用・プロンプトインジェクション対策に触れている",
            "Recall@k・Faithfulness など評価指標と継続的 eval ループを定義している",
        ],
    },
]


def _normalize_cell(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        return round(value, 6)
    return value


def grade_sql_quest(quest, results):
    if not results:
        return False, "クエリ結果が返されませんでした。SELECT 文を実行してください。"
    last = results[-1]
    actual_cols = [str(c) for c in last.get("columns", [])]
    expected_cols = quest["expected_columns"]
    if [c.lower() for c in actual_cols] != [c.lower() for c in expected_cols]:
        return False, f"列名が一致しません（期待: {expected_cols} / 実際: {actual_cols}）。"
    actual_rows = [[_normalize_cell(v) for v in row] for row in last.get("rows", [])]
    expected_rows = [[_normalize_cell(v) for v in row] for row in quest["expected_rows"]]
    if quest.get("ordered", True):
        ok = actual_rows == expected_rows
    else:
        ok = sorted(actual_rows, key=lambda r: repr(r)) == sorted(expected_rows, key=lambda r: repr(r))
    if ok:
        return True, "✓ クエストクリア！期待する列と行に完全一致しました。"
    return False, f"行の内容または順序が期待と異なります（期待 {len(expected_rows)} 行 / 実際 {len(actual_rows)} 行）。"
