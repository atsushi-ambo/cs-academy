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
    "academy": {
        "id": "academy",
        "title": "CS Academy（コース・受講生・履修成績）",
        "description": "courses / students / enrollments の 3 テーブル。加重平均・未履修検出・コース別トップ抽出（ウィンドウ関数）を練習できます。",
        "tables": [
            {"name": "courses", "columns": ["id (PK)", "code", "title", "category", "credits"]},
            {"name": "students", "columns": ["id (PK)", "name", "major", "cohort"]},
            {"name": "enrollments", "columns": ["id (PK)", "student_id (FK)", "course_id (FK)", "score", "completed"]},
        ],
        "starter_sql": (
            "SELECT c.code, c.category, s.name, e.score, e.completed\n"
            "FROM enrollments AS e\n"
            "JOIN courses AS c ON c.id = e.course_id\n"
            "JOIN students AS s ON s.id = e.student_id\n"
            "ORDER BY c.id, e.score DESC;"
        ),
        "setup_sql": """
CREATE TABLE courses (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    credits INTEGER NOT NULL
);
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    major TEXT NOT NULL,
    cohort INTEGER NOT NULL
);
CREATE TABLE enrollments (
    id INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    course_id INTEGER NOT NULL REFERENCES courses(id),
    score INTEGER NOT NULL,
    completed INTEGER NOT NULL
);

INSERT INTO courses VALUES
    (1, 'CS101', 'CS Foundations', 'Foundations', 4),
    (2, 'ALG201', 'Algorithms', 'Algorithms', 4),
    (3, 'PY102', 'Python Design', 'Programming', 4),
    (4, 'DB301', 'Database Systems', 'Data', 3),
    (5, 'NET302', 'Computer Networks', 'Systems', 3);

INSERT INTO students VALUES
    (1, 'Aoi', 'CS', 2026),
    (2, 'Ren', 'CS', 2026),
    (3, 'Mina', 'Data', 2025),
    (4, 'Ken', 'Systems', 2025),
    (5, 'Sora', 'AI', 2026);

INSERT INTO enrollments VALUES
    (1, 1, 1, 95, 1),
    (2, 1, 2, 88, 1),
    (3, 1, 4, 92, 1),
    (4, 2, 1, 82, 1),
    (5, 2, 3, 91, 1),
    (6, 3, 2, 96, 1),
    (7, 3, 4, 84, 1),
    (8, 4, 4, 90, 1),
    (9, 4, 2, 75, 0);
""",
    },
    "gpu_cluster": {
        "id": "gpu_cluster",
        "title": "GPU Cluster（ノード BOM・ジョブ Goodput・Xid 障害ログ）",
        "description": "gpu_nodes / gpu_jobs / gpu_incidents の 3 テーブル。BOM ドリフト検知・ラック別 Goodput 集計・RMA 対象抽出・チーム別トップジョブを練習できます。",
        "tables": [
            {"name": "gpu_nodes", "columns": ["id (PK)", "name", "rack", "driver_ver", "bom_ok", "status"]},
            {"name": "gpu_jobs", "columns": ["id (PK)", "team", "node_id (FK)", "allocated_gpu_h", "goodput_gpu_h", "status"]},
            {"name": "gpu_incidents", "columns": ["id (PK)", "node_id (FK)", "xid_code", "action", "mttr_min"]},
        ],
        "starter_sql": (
            "SELECT n.name, n.rack, n.driver_ver, n.bom_ok, n.status\n"
            "FROM gpu_nodes AS n\n"
            "ORDER BY n.rack, n.name;"
        ),
        "setup_sql": """
CREATE TABLE gpu_nodes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    rack TEXT NOT NULL,
    driver_ver TEXT NOT NULL,
    bom_ok INTEGER NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE gpu_jobs (
    id INTEGER PRIMARY KEY,
    team TEXT NOT NULL,
    node_id INTEGER NOT NULL REFERENCES gpu_nodes(id),
    allocated_gpu_h REAL NOT NULL,
    goodput_gpu_h REAL NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE gpu_incidents (
    id INTEGER PRIMARY KEY,
    node_id INTEGER NOT NULL REFERENCES gpu_nodes(id),
    xid_code INTEGER NOT NULL,
    action TEXT NOT NULL,
    mttr_min INTEGER NOT NULL
);

INSERT INTO gpu_nodes VALUES
    (1, 'gpu-r1-01', 'rack-01', '570.124', 1, 'ready'),
    (2, 'gpu-r1-02', 'rack-01', '570.124', 1, 'ready'),
    (3, 'gpu-r1-03', 'rack-01', '565.57',  0, 'cordoned'),
    (4, 'gpu-r2-01', 'rack-02', '570.124', 1, 'ready'),
    (5, 'gpu-r2-02', 'rack-02', '570.124', 1, 'quarantined');

INSERT INTO gpu_jobs VALUES
    (101, 'training',  1, 40.0, 36.0, 'completed'),
    (102, 'training',  2, 40.0, 34.0, 'completed'),
    (103, 'inference', 4, 20.0, 18.0, 'completed'),
    (104, 'eval',      1, 10.0,  7.0, 'completed'),
    (105, 'training',  4, 30.0, 24.0, 'completed'),
    (106, 'inference', 2, 16.0, 12.0, 'failed');

INSERT INTO gpu_incidents VALUES
    (1, 3, 64, 'drain_reset_retest', 35),
    (2, 5, 79, 'rma_quarantine',    180),
    (3, 5, 48, 'rma_quarantine',    240),
    (4, 2, 13, 'app_or_driver_check', 20);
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
    {
        "id": "academy-course-avg",
        "dataset": "academy",
        "title": "Q9: 修了済み受講生のコース別平均スコア",
        "difficulty": "basic",
        "prompt": "completed = 1 の履修だけを対象に、コースごとの `code` と平均点 `avg_score`（小数第1位で丸め）を `avg_score` 降順・`code` 昇順で返してください。",
        "hint": "courses と enrollments を JOIN し、WHERE e.completed = 1 と ROUND(AVG(e.score), 1) を使います。",
        "solution_sql": (
            "SELECT c.code, ROUND(AVG(e.score), 1) AS avg_score\n"
            "FROM courses AS c\n"
            "JOIN enrollments AS e ON e.course_id = c.id\n"
            "WHERE e.completed = 1\n"
            "GROUP BY c.id, c.code\n"
            "ORDER BY avg_score DESC, c.code ASC;"
        ),
        "expected_columns": ["code", "avg_score"],
        "expected_rows": [["ALG201", 92.0], ["PY102", 91.0], ["DB301", 88.7], ["CS101", 88.5]],
        "ordered": True,
    },
    {
        "id": "academy-unclaimed-courses",
        "dataset": "academy",
        "title": "Q10: まだ履修者がいないコース",
        "difficulty": "basic",
        "prompt": "enrollments に1件も登録がないコースの `code` と `category` を `code` 昇順で返してください。",
        "hint": "courses LEFT JOIN enrollments ON e.course_id = c.id とし、WHERE e.id IS NULL で絞り込みます。",
        "solution_sql": (
            "SELECT c.code, c.category\n"
            "FROM courses AS c\n"
            "LEFT JOIN enrollments AS e ON e.course_id = c.id\n"
            "WHERE e.id IS NULL\n"
            "ORDER BY c.code ASC;"
        ),
        "expected_columns": ["code", "category"],
        "expected_rows": [["NET302", "Systems"]],
        "ordered": True,
    },
    {
        "id": "academy-weighted-score",
        "dataset": "academy",
        "title": "Q11: 単位加重平均スコア（7単位以上修了者）",
        "difficulty": "standard",
        "prompt": "completed = 1 のコースのみを集計し、合計単位数が 7 以上の受講生について `name`, `total_credits`, `weighted_avg`（単位加重平均を小数第1位丸め）を `weighted_avg` 降順・`name` 昇順で返してください。",
        "hint": "1.0 * SUM(e.score * c.credits) / SUM(c.credits) を ROUND(..., 1) で丸め、HAVING SUM(c.credits) >= 7 で絞り込みます。",
        "solution_sql": (
            "SELECT s.name, SUM(c.credits) AS total_credits,\n"
            "       ROUND(1.0 * SUM(e.score * c.credits) / SUM(c.credits), 1) AS weighted_avg\n"
            "FROM students AS s\n"
            "JOIN enrollments AS e ON e.student_id = s.id\n"
            "JOIN courses AS c ON c.id = e.course_id\n"
            "WHERE e.completed = 1\n"
            "GROUP BY s.id, s.name\n"
            "HAVING SUM(c.credits) >= 7\n"
            "ORDER BY weighted_avg DESC, s.name ASC;"
        ),
        "expected_columns": ["name", "total_credits", "weighted_avg"],
        "expected_rows": [["Aoi", 11, 91.6], ["Mina", 7, 90.9], ["Ren", 8, 86.5]],
        "ordered": True,
    },
    {
        "id": "academy-top-per-course",
        "dataset": "academy",
        "title": "Q12: コースごとの最高得点者（ウィンドウ関数）",
        "difficulty": "advanced",
        "prompt": "completed = 1 の履修について、各コースで最もスコアが高い受講生の `code`, `name`, `score`（同点は `name` 昇順）を `code` 昇順で返してください。",
        "hint": "WITH ranked AS (...) 内で ROW_NUMBER() OVER (PARTITION BY c.id ORDER BY e.score DESC, s.name ASC) AS rn を使います。",
        "solution_sql": (
            "WITH ranked AS (\n"
            "    SELECT c.code, s.name, e.score,\n"
            "           ROW_NUMBER() OVER (PARTITION BY c.id ORDER BY e.score DESC, s.name ASC) AS rn\n"
            "    FROM enrollments AS e\n"
            "    JOIN courses AS c ON c.id = e.course_id\n"
            "    JOIN students AS s ON s.id = e.student_id\n"
            "    WHERE e.completed = 1\n"
            ")\n"
            "SELECT code, name, score\n"
            "FROM ranked\n"
            "WHERE rn = 1\n"
            "ORDER BY code ASC;"
        ),
        "expected_columns": ["code", "name", "score"],
        "expected_rows": [
            ["ALG201", "Mina", 96],
            ["CS101", "Aoi", 95],
            ["DB301", "Aoi", 92],
            ["PY102", "Ren", 91],
        ],
        "ordered": True,
    },
    {
        "id": "gpu-bom-drift",
        "dataset": "gpu_cluster",
        "title": "Q13: BOM ドリフト・非 Ready ノードの抽出",
        "difficulty": "basic",
        "prompt": "bom_ok = 0 または status != 'ready' のノードについて、`name`, `rack`, `driver_ver`, `status` を `name` 昇順で返してください。",
        "hint": "WHERE bom_ok = 0 OR status != 'ready' と ORDER BY name ASC を使います。",
        "solution_sql": (
            "SELECT name, rack, driver_ver, status\n"
            "FROM gpu_nodes\n"
            "WHERE bom_ok = 0 OR status != 'ready'\n"
            "ORDER BY name ASC;"
        ),
        "expected_columns": ["name", "rack", "driver_ver", "status"],
        "expected_rows": [
            ["gpu-r1-03", "rack-01", "565.57", "cordoned"],
            ["gpu-r2-02", "rack-02", "570.124", "quarantined"],
        ],
        "ordered": True,
    },
    {
        "id": "gpu-rack-goodput",
        "dataset": "gpu_cluster",
        "title": "Q14: ラック別の完了ジョブ Goodput 率",
        "difficulty": "standard",
        "prompt": "status = 'completed' のジョブだけを対象に、ラックごとの `rack`、総割当 GPU 時間 `total_alloc_h`、Goodput 率 `goodput_pct`（100.0 * 合計goodput / 合計alloc を小数第1位丸め）を `goodput_pct` 降順・`rack` 昇順で返してください。",
        "hint": "gpu_nodes と gpu_jobs を JOIN し、WHERE j.status = 'completed' と GROUP BY n.rack を使います。",
        "solution_sql": (
            "SELECT n.rack,\n"
            "       SUM(j.allocated_gpu_h) AS total_alloc_h,\n"
            "       ROUND(100.0 * SUM(j.goodput_gpu_h) / SUM(j.allocated_gpu_h), 1) AS goodput_pct\n"
            "FROM gpu_nodes AS n\n"
            "JOIN gpu_jobs AS j ON j.node_id = n.id\n"
            "WHERE j.status = 'completed'\n"
            "GROUP BY n.rack\n"
            "ORDER BY goodput_pct DESC, n.rack ASC;"
        ),
        "expected_columns": ["rack", "total_alloc_h", "goodput_pct"],
        "expected_rows": [["rack-01", 90.0, 85.6], ["rack-02", 50.0, 84.0]],
        "ordered": True,
    },
    {
        "id": "gpu-xid-rma-nodes",
        "dataset": "gpu_cluster",
        "title": "Q15: RMA 隔離対象 Xid のノード別集計",
        "difficulty": "basic",
        "prompt": "action = 'rma_quarantine' のインシデントについて、ノードごとの `name`、発生件数 `rma_events`、累計 MTTR 分 `total_mttr_min` を `total_mttr_min` 降順・`name` 昇順で返してください。",
        "hint": "gpu_nodes と gpu_incidents を JOIN し、WHERE i.action = 'rma_quarantine' で絞り込みます。",
        "solution_sql": (
            "SELECT n.name, COUNT(i.id) AS rma_events, SUM(i.mttr_min) AS total_mttr_min\n"
            "FROM gpu_nodes AS n\n"
            "JOIN gpu_incidents AS i ON i.node_id = n.id\n"
            "WHERE i.action = 'rma_quarantine'\n"
            "GROUP BY n.id, n.name\n"
            "ORDER BY total_mttr_min DESC, n.name ASC;"
        ),
        "expected_columns": ["name", "rma_events", "total_mttr_min"],
        "expected_rows": [["gpu-r2-02", 2, 420]],
        "ordered": True,
    },
    {
        "id": "gpu-team-top-job",
        "dataset": "gpu_cluster",
        "title": "Q16: チーム別の最高 Goodput 完了ジョブ（ウィンドウ関数）",
        "difficulty": "advanced",
        "prompt": "status = 'completed' のジョブについて、チームごとに `goodput_gpu_h` が最大のジョブ（同点はジョブ id 昇順）の `team`, `node_name`, `goodput_gpu_h` を `team` 昇順で返してください。",
        "hint": "CTE 内で ROW_NUMBER() OVER (PARTITION BY j.team ORDER BY j.goodput_gpu_h DESC, j.id ASC) AS rn を計算し rn = 1 を抽出します。",
        "solution_sql": (
            "WITH ranked AS (\n"
            "    SELECT j.team, n.name AS node_name, j.goodput_gpu_h,\n"
            "           ROW_NUMBER() OVER (PARTITION BY j.team ORDER BY j.goodput_gpu_h DESC, j.id ASC) AS rn\n"
            "    FROM gpu_jobs AS j\n"
            "    JOIN gpu_nodes AS n ON n.id = j.node_id\n"
            "    WHERE j.status = 'completed'\n"
            ")\n"
            "SELECT team, node_name, goodput_gpu_h\n"
            "FROM ranked\n"
            "WHERE rn = 1\n"
            "ORDER BY team ASC;"
        ),
        "expected_columns": ["team", "node_name", "goodput_gpu_h"],
        "expected_rows": [
            ["eval", "gpu-r1-01", 7.0],
            ["inference", "gpu-r2-01", 18.0],
            ["training", "gpu-r1-01", 36.0],
        ],
        "ordered": True,
    },
]


PYTHON_PRESETS = [
    {
        "id": "aliasing",
        "title": "Python基礎: リストのエイリアス vs コピー（#id を確認）",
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
        "title": "Python基礎: 再帰のコールスタック（階乗 / 合計）",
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
        "title": "アルゴリズム: Two Pointers（ソート済み配列のペア探索）",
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
        "title": "アルゴリズム: Sliding Window（連続 k 要素の最大和）",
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
        "title": "アルゴリズム: Binary Search（探索範囲の半分化）",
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
        "title": "アルゴリズム: BFS グラフ探索（deque の動き）",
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
    {
        "id": "higher-order-closure",
        "title": "Python応用: 高階関数とカリー化（クロージャ）",
        "source": (
            "def make_adder(k):\n"
            "    def adder(n):\n"
            "        return n + k\n"
            "    return adder\n"
            "\n"
            "def compose(f, g):\n"
            "    return lambda x: f(g(x))\n"
            "\n"
            "double = lambda x: x * 2\n"
            "pipe = compose(make_adder(10), double)\n"
            "print('pipe(7):', pipe(7))\n"
        ),
    },
    {
        "id": "nand-adder",
        "title": "コンピュータ基礎: NAND ゲートから全加算器",
        "source": (
            "def nand(a, b):\n"
            "    return 0 if (a and b) else 1\n"
            "\n"
            "def gate_xor(a, b):\n"
            "    t = nand(a, b)\n"
            "    return nand(nand(a, t), nand(b, t))\n"
            "\n"
            "def gate_and(a, b):\n"
            "    t = nand(a, b)\n"
            "    return nand(t, t)\n"
            "\n"
            "a, b = 1, 1\n"
            "print('sum:', gate_xor(a, b), 'carry:', gate_and(a, b))\n"
        ),
    },
    {
        "id": "edit-distance",
        "title": "アルゴリズム: 編集距離 Edit Distance（2D DP テーブル）",
        "source": (
            "a, b = 'cat', 'cut'\n"
            "dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]\n"
            "for i in range(len(a) + 1):\n"
            "    dp[i][0] = i\n"
            "for j in range(len(b) + 1):\n"
            "    dp[0][j] = j\n"
            "for i in range(1, len(a) + 1):\n"
            "    for j in range(1, len(b) + 1):\n"
            "        cost = 0 if a[i - 1] == b[j - 1] else 1\n"
            "        dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)\n"
            "print('distance:', dp[len(a)][len(b)])\n"
        ),
    },
    {
        "id": "cpu-round-robin",
        "title": "OS: CPU Round-Robin スケジューリング",
        "source": (
            "from collections import deque\n"
            "q = deque([('A', 5), ('B', 3), ('C', 2)])\n"
            "quantum = 2\n"
            "t = 0\n"
            "done = []\n"
            "while q:\n"
            "    name, left = q.popleft()\n"
            "    run = min(left, quantum)\n"
            "    t += run\n"
            "    left -= run\n"
            "    if left > 0:\n"
            "        q.append((name, left))\n"
            "    else:\n"
            "        done.append((name, t))\n"
            "print('done:', done)\n"
        ),
    },
    {
        "id": "astar-grid",
        "title": "探索AI: A* グリッド最短経路探索",
        "source": (
            "import heapq\n"
            "grid = [[0, 0, 0], [1, 1, 0], [0, 0, 0]]\n"
            "start, goal = (0, 0), (2, 0)\n"
            "h = lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1])\n"
            "pq = [(h(start), 0, start)]\n"
            "dist = {start: 0}\n"
            "while pq:\n"
            "    f, g, (r, c) = heapq.heappop(pq)\n"
            "    if (r, c) == goal:\n"
            "        print('cost:', g)\n"
            "        break\n"
            "    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:\n"
            "        nr, nc = r + dr, c + dc\n"
            "        if 0 <= nr < 3 and 0 <= nc < 3 and grid[nr][nc] == 0:\n"
            "            ng = g + 1\n"
            "            if ng < dist.get((nr, nc), 999):\n"
            "                dist[(nr, nc)] = ng\n"
            "                heapq.heappush(pq, (ng + h((nr, nc)), ng, (nr, nc)))\n"
        ),
    },
    {
        "id": "k8s-reconcile",
        "title": "Kubernetes: Desired State リコンシリエーション",
        "source": (
            "desired = 3\n"
            "pods = [\n"
            "    {'name': 'api-a', 'status': 'Running'},\n"
            "    {'name': 'api-b', 'status': 'Failed'},\n"
            "    {'name': 'api-c', 'status': 'Pending'},\n"
            "]\n"
            "active = [p['name'] for p in pods if p['status'] in ('Running', 'Pending')]\n"
            "to_create = max(0, desired - len(active))\n"
            "print('active:', active, 'create:', to_create)\n"
        ),
    },
    {
        "id": "k8s-taint-drain",
        "title": "Kubernetes: ノード段階更新（cordon→drain→gate）",
        "source": (
            "nodes = ['gpu-01', 'gpu-02', 'gpu-03', 'gpu-04']\n"
            "gates = {'gpu-01': True, 'gpu-02': False, 'gpu-03': True, 'gpu-04': True}\n"
            "upgraded, failed = [], None\n"
            "for i, node in enumerate(nodes):\n"
            "    if not gates[node]:\n"
            "        failed = node\n"
            "        untouched = nodes[i + 1:]\n"
            "        break\n"
            "    upgraded.append(node)\n"
            "print('upgraded:', upgraded, 'failed:', failed, 'untouched:', untouched)\n"
        ),
    },
    {
        "id": "nccl-busbw",
        "title": "GPU通信: NCCL AllReduce 帯域（algbw → busbw）",
        "source": (
            "bytes_count = 4_000_000_000\n"
            "elapsed_sec = 0.02\n"
            "ranks = 8\n"
            "algbw = (bytes_count / 1e9) / elapsed_sec\n"
            "busbw = algbw * (2 * (ranks - 1) / ranks)\n"
            "print('algbw:', round(algbw, 1), 'GB/s')\n"
            "print('busbw:', round(busbw, 1), 'GB/s')\n"
        ),
    },
    {
        "id": "gpu-acceptance-gate",
        "title": "GPU運用: 自動検収ゲート & Xid トリアージ",
        "source": (
            "report = {'bom_ok': True, 'dcgm_ok': True, 'temp_c': 76, 'xids': [79]}\n"
            "rma_codes = {48, 74, 79, 95}\n"
            "reasons = []\n"
            "if not report['bom_ok']:\n"
            "    reasons.append('bom_mismatch')\n"
            "if report['temp_c'] > 85:\n"
            "    reasons.append('over_temperature')\n"
            "if any(code in rma_codes for code in report['xids']):\n"
            "    reasons.append('rma_quarantine')\n"
            "print('passed:', len(reasons) == 0, 'reasons:', reasons)\n"
        ),
    },
    {
        "id": "edmonds-karp",
        "title": "アルゴリズム: Edmonds-Karp 最大フロー（BFS 増加道）",
        "source": (
            "from collections import deque\n"
            "n = 4\n"
            "cap = [[0] * n for _ in range(n)]\n"
            "for u, v, c in [(0, 1, 3), (0, 2, 2), (1, 2, 1), (1, 3, 2), (2, 3, 3)]:\n"
            "    cap[u][v] += c\n"
            "flow = 0\n"
            "while True:\n"
            "    parent = [-1] * n\n"
            "    parent[0] = 0\n"
            "    q = deque([0])\n"
            "    while q and parent[3] == -1:\n"
            "        u = q.popleft()\n"
            "        for v in range(n):\n"
            "            if parent[v] == -1 and cap[u][v] > 0:\n"
            "                parent[v] = u\n"
            "                q.append(v)\n"
            "    if parent[3] == -1:\n"
            "        break\n"
            "    add = 10**9\n"
            "    v = 3\n"
            "    while v != 0:\n"
            "        u = parent[v]\n"
            "        add = min(add, cap[u][v])\n"
            "        v = u\n"
            "    v = 3\n"
            "    while v != 0:\n"
            "        u = parent[v]\n"
            "        cap[u][v] -= add\n"
            "        cap[v][u] += add\n"
            "        v = u\n"
            "    flow += add\n"
            "print('max_flow:', flow)\n"
        ),
    },
    {
        "id": "vdom-diff",
        "title": "フロントエンド: Virtual DOM 差分 & Keyed List 再調整",
        "source": (
            "old_keys = ['a', 'b', 'c', 'd']\n"
            "new_keys = ['c', 'a', 'e', 'd']\n"
            "old_set, new_set = set(old_keys), set(new_keys)\n"
            "added = [k for k in new_keys if k not in old_set]\n"
            "removed = [k for k in old_keys if k not in new_set]\n"
            "reused = [k for k in new_keys if k in old_set]\n"
            "print('added:', added, 'removed:', removed, 'reused:', reused)\n"
        ),
    },
    {
        "id": "paged-attention-batch",
        "title": "LLM推論: Continuous Batching スロット回転",
        "source": (
            "queue = [('r1', 3), ('r2', 1), ('r3', 2)]\n"
            "max_batch = 2\n"
            "active = []\n"
            "done = {}\n"
            "tick = 0\n"
            "while queue or active:\n"
            "    while len(active) < max_batch and queue:\n"
            "        active.append(list(queue.pop(0)))\n"
            "    tick += 1\n"
            "    nxt = []\n"
            "    for req in active:\n"
            "        req[1] -= 1\n"
            "        if req[1] == 0:\n"
            "            done[req[0]] = tick\n"
            "        else:\n"
            "            nxt.append(req)\n"
            "    active = nxt\n"
            "print('ticks:', tick, 'done:', done)\n"
        ),
    },
    {
        "id": "gpu-warp-tiling",
        "title": "GPU基礎: タイル化によるメモリ参照削減（ぼかし処理）",
        "source": (
            "w, h, tile_w, tile_h, radius = 16, 16, 4, 4, 1\n"
            "kernel = (2 * radius + 1) ** 2\n"
            "naive = w * h * kernel\n"
            "tiled = 0\n"
            "for y0 in range(0, h, tile_h):\n"
            "    for x0 in range(0, w, tile_w):\n"
            "        x1, y1 = min(w, x0 + tile_w), min(h, y0 + tile_h)\n"
            "        lw = min(w, x1 + radius) - max(0, x0 - radius)\n"
            "        lh = min(h, y1 + radius) - max(0, y0 - radius)\n"
            "        tiled += lw * lh\n"
            "print('naive:', naive, 'tiled:', tiled, 'saving:', round(naive / tiled, 2), 'x')\n"
        ),
    },
]


CAREER_TRACKS = [
    # --- 1. Sequential Foundation-to-Senior Path (ステップアップ型) ---
    {
        "id": "cs-starter",
        "group": "foundation_path",
        "badge": "STEP 1",
        "prereq_note": "前提なし（完全未経験からスタート）",
        "next_track_id": "python-pro",
        "title": "🌱 基礎①｜CS 入門と開発環境",
        "subtitle": "計算論的思考・データ表現・最初の Python・デバッグ・Git・エラーの読み方をまとめて習得",
        "units": [
            "s0.m00.u01", "s0.m00.u02", "s0.m00.u03", "s0.m00.u04",
            "s0.m01.u03", "s0.m02.u01", "s0.m04.u01", "s0.m05.u01",
            "s1.m01.u01", "s1.m01.u03", "s1.m02.u01", "s1.m02.u02",
        ],
    },
    {
        "id": "python-pro",
        "group": "foundation_path",
        "badge": "STEP 2",
        "prereq_note": "推奨前提: 基礎① CS 入門と開発環境",
        "next_track_id": "web-db-sec",
        "title": "🐍 基礎②｜Python プログラミング",
        "subtitle": "リスト・辞書・関数設計・スコープ・例外処理・型ヒント・テスト・CLI ツール開発まで",
        "units": [
            "s1.m03.u01", "s1.m03.u03", "s1.m03.u05", "s1.m03.u06",
            "s1.m04.u01", "s1.m04.u02", "s1.m04.u05", "s1.m04.u06",
            "s1.m05.u01", "s1.m05.u02", "s1.m07.u02", "s1.m07.u05", "s1.boss.u01",
        ],
    },
    {
        "id": "web-db-sec",
        "group": "foundation_path",
        "badge": "STEP 3",
        "prereq_note": "推奨前提: 基礎② Python プログラミング",
        "next_track_id": "systems-infra",
        "title": "🌐 基礎③｜Web・SQL・セキュリティ",
        "subtitle": "HTTP・フロントエンド・SQL 設計・インデックス・Web API・リアルタイム通信・脆弱性対策",
        "units": [
            "s3.m01.u01", "s3.m01.u06", "s3.m01.u07", "s3.m02.u01", "s3.m02.u02",
            "s3.m02.u04", "s3.m02.u05", "s3.m03.u01", "s3.m03.u02", "s3.m03.u10",
            "s3.m04.u02", "s3.m04.u03", "s3.m04.u05",
        ],
    },
    {
        "id": "systems-infra",
        "group": "foundation_path",
        "badge": "STEP 4",
        "prereq_note": "推奨前提: 基礎③ Web・SQL・セキュリティ",
        "next_track_id": "sysdesign-ai",
        "title": "🖥 応用①｜OS・ネットワーク・設計・コンテナ",
        "subtitle": "C とメモリ・プロセス/並行処理・TCP/IP・ソフトウェア設計・CI/CD・Docker・Kubernetes 基礎",
        "units": [
            "s4.m01.u01", "s4.m01.u03", "s4.m03.u01", "s4.m04.u01",
            "s4.m05.u03", "s5.m02.u01", "s5.m03.u03", "s5.m04.u01",
            "s5.m05.u06", "s6.m02.u01", "s6.m03.u00", "s6.m03.u02",
        ],
    },
    {
        "id": "sysdesign-ai",
        "group": "foundation_path",
        "badge": "STEP 5",
        "prereq_note": "推奨前提: 応用① OS・ネットワーク・設計",
        "next_track_id": None,
        "title": "🏛 総合｜分散基盤・大規模アーキテクチャ",
        "subtitle": "分散データ基盤・合意アルゴリズム・大規模システム設計の統合演習・Capstone プロジェクト",
        "units": [
            "s7.m01.u01", "s7.m02.u01", "s7.m02.u03", "s7.m02.u05",
            "s7.m02.u08", "s7.m02.u12", "s7.m02.u15", "s7.m03.u01",
            "s7.m03.u07", "s7.capstone.u01", "s7.capstone.u05",
        ],
    },
    # --- 2. Independent Specialist Courses (独立・専門分野) ---
    {
        "id": "gpu-k8s-infra",
        "group": "specialist",
        "badge": "独立コース",
        "prereq_note": "単体スタート可（GPU の仕組み入門から）",
        "next_track_id": None,
        "title": "🚀 GPU の仕組み・CUDA・クラスター運用",
        "subtitle": "並列計算・CUDA・メモリ階層から、ラック/BMC・ドライバ・GPU Operator・NVLink/RDMA・自動検収まで",
        "units": [
            "s6.m05.u00", "s6.m05.u01", "s6.m05.u02", "s6.m05.u03",
            "s6.m05.u04", "s6.m05.u05", "s6.m05.u06",
            "s6.m03.u00", "s6.m03.u08", "s6.m01.u09",
        ],
    },
    {
        "id": "k8s-cloud-sre",
        "group": "specialist",
        "badge": "独立コース",
        "prereq_note": "単体スタート可（Linux 基本があると楽）",
        "next_track_id": None,
        "title": "☸️ Kubernetes・IaC・SRE 可観測性",
        "subtitle": "コンテナ基礎・K8s 構築と段階更新・IaC/GitOps・OpenTelemetry・SLI/SLO・障害演習",
        "units": [
            "s6.m01.u01", "s6.m02.u01", "s6.m03.u00", "s6.m03.u01",
            "s6.m03.u02", "s6.m03.u03", "s6.m03.u04", "s6.m03.u06",
            "s6.m03.u08", "s6.m04.u02", "s6.m04.u04", "s6.m04.u05", "s6.m04.u06",
        ],
    },
    {
        "id": "ai-llm-eng",
        "group": "specialist",
        "badge": "独立コース",
        "prereq_note": "単体スタート可（Python 基本があると楽）",
        "next_track_id": None,
        "title": "🤖 AI / LLM エンジニアリング & 推論基盤",
        "subtitle": "LLM 基礎・RAG/ハイブリッド検索・MCP・評価・安全性・ML 実装・分散学習・推論サービング",
        "units": [
            "s7.m04.u01", "s7.m04.u02", "s7.m04.u03", "s7.m04.u08",
            "s7.m04.u09", "s7.m04.u10", "s7.m04.u11", "s7.m04.u16",
            "s7.m04.u19", "s7.m04.u20", "s7.m04.u21", "s7.m04.u22",
            "s7.m04.u23", "s7.m04.u24",
        ],
    },
    {
        "id": "cs-core-deep-dive",
        "group": "specialist",
        "badge": "独立コース",
        "prereq_note": "単体スタート可（仕組みを自作して理解）",
        "next_track_id": None,
        "title": "🎓 コンピュータ内部構造 & CS 深掘り",
        "subtitle": "NAND→ALU・仮想マシン・OS スケジューラ・TCP 再構築・DB ストレージ内部・WAL・Raft を実装",
        "units": [
            "s1.m04.u07", "s2.m07.u03", "s2.m06.u14", "s2.m06.u15",
            "s3.m02.u11", "s3.m02.u12", "s4.m02.u04", "s4.m02.u05",
            "s4.m03.u07", "s4.m05.u09", "s7.m02.u15",
        ],
    },
    # --- 3. Interview & Exam Prep Courses (面接・試験対策) ---
    {
        "id": "coding-interview-prep",
        "group": "interview",
        "badge": "試験対策",
        "prereq_note": "推奨前提: Python の基本文法",
        "next_track_id": None,
        "title": "⚡ コーディング試験・アルゴリズム対策",
        "subtitle": "計算量・頻出パターン・二分探索・ハッシュ・再帰・木・グラフ・DP・最大フロー・時間制限演習",
        "units": [
            "s2.m02.u01", "s2.m03.u03", "s2.m03.u04", "s2.m04.u01",
            "s2.m05.u01", "s2.m06.u01", "s2.m06.u02", "s2.m06.u03",
            "s2.m06.u04", "s2.m06.u09", "s2.m06.u16", "s2.m07.u01",
            "s2.m08.u01", "s2.m08.u02", "s2.m08.u03", "s2.m08.u04",
            "s2.m08.u05", "s2.boss.u01",
        ],
    },
    {
        "id": "system-design-prep",
        "group": "interview",
        "badge": "面接対策",
        "prereq_note": "推奨前提: Web API・DB の基本",
        "next_track_id": None,
        "title": "🏛 システムデザイン面接対策",
        "subtitle": "設計フレームワーク・容量見積もり・Consistent Hashing・頻出 10 題以上を体系的に訓練",
        "units": [
            "s7.m03.u01", "s7.m03.u05", "s7.m03.u06", "s7.m03.u07",
            "s7.m03.u02", "s7.m03.u08", "s7.m03.u09", "s7.m03.u03",
            "s7.m03.u04", "s7.m03.u10", "s7.m03.u11", "s7.m03.u12",
            "s7.m03.u13", "s7.m03.u16",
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
    {
        "id": "sd-mapreduce-batch",
        "title": "大規模 MapReduce バッチ集計基盤の設計",
        "unit_id": "s7.m02.u15",
        "prompt": "1 日 50 TB の Web アクセスログを集計する分散バッチ処理基盤（MapReduce / Shuffle / Reduce）を設計してください。入力スプリット、パーティション関数、Straggler（遅いワーカー）対策、ワーカー障害時の再実行と冪等出力（atomic rename）を説明しましょう。",
        "rubric": [
            "Map / Shuffle / Reduce のデータフローとネットワーク転送量のボトルネックを説明している",
            "決定的なパーティショニングと Combiner による事前集約を検討している",
            "ワーカー障害時のハートビート検知・タスク再割り当て・冪等コミットを説明している",
            "Straggler 対策（backup / speculative execution）やデータスキュー対策に触れている",
            "ディスク永続化・一時ファイルの atomic rename など障害安全性を考慮している",
        ],
    },
    {
        "id": "sd-oltp-storage",
        "title": "OLTP 向けページストレージ & WAL リカバリ基盤の設計",
        "unit_id": "s3.m02.u11",
        "prompt": "メモリ容量より大きいデータセットを扱う OLTP リレーショナル DB のストレージエンジンを設計してください。Slotted Page レイアウト、Buffer Pool の置換戦略（LRU-K / CLOCK）、WAL（Write-Ahead Logging）と ARIES 方式クラッシュリカバリ（Analysis / Redo / Undo）を説明しましょう。",
        "rubric": [
            "Slotted Page 構造により可変長レコード更新・削除と断片化対策を説明している",
            "Buffer Pool のページピン管理と逐次スキャン耐性（LRU-K / CLOCK）に触れている",
            "WAL の原則（データページ書き戻し前にログ永続化）と fsync トレードオフが明確",
            "クラッシュ後の Redo（History 再現）と Undo（未コミット巻き戻し）の役割が正しい",
            "チェックポイントによる復旧時間短縮とスループット影響を検討している",
        ],
    },
    {
        "id": "sd-gpu-cloud-cluster",
        "title": "マルチテナント GPU クラウド基盤の設計（K8s / Slurm / 検収）",
        "unit_id": "s6.m05.u03",
        "prompt": "512 GPU 規模の AI 学習・推論向けマルチテナント GPU クラウド基盤を設計してください。ベアメタルプロビジョニング（BMC/Redfish/PXE/Golden BOM）、高速インターコネクト（NVLink/IB/RoCEv2）と並列ストレージ、Kubernetes（GPU Operator/MIG/DRA）と Slurm の棲み分け、テナント分離、検収・RMA フローを説明しましょう。",
        "rubric": [
            "物理ラック（電源冗長・液冷・OOB 管理網）から OS・ドライバまでの階層構造が明確",
            "Golden BOM による版管理とベアメタル自動展開・途中再開設計がある",
            "NVLink ドメイン内とノード間 RDMA 通信・ストレージ I/O（チェックポイント）のボトルネックに触れている",
            "専有 / MIG / time-slicing の使い分けと Namespace/RBAC/NetworkPolicy によるテナント分離が適切",
            "自動検収ゲート（DCGM / nccl-tests / Xid）と隔離・RMA・再検収フローを定義している",
        ],
    },
    {
        "id": "sd-gpu-node-upgrade",
        "title": "無停止に近づける GPU ノード段階ソフト更新パイプラインの設計",
        "unit_id": "s6.m03.u08",
        "prompt": "稼働中の GPU Kubernetes クラスタ（64 ノード）に対し、OS カーネル・NVIDIA ドライバ・GPU Operator を安全に更新する自動化パイプラインを設計してください。cordon/drain/PDB、Ansible の serial/canary 実行と冪等性、更新後ゲート判定、失敗時の即時停止・ロールバック・運用指標（Goodput/MTTR）を説明しましょう。",
        "rubric": [
            "cordon → drain → 更新 → 受け入れゲート → uncordon の1台/少数波単位の手順が明確",
            "PodDisruptionBudget（PDB）や長時間学習ジョブのチェックポイント退避への配慮がある",
            "Ansible の check/diff・冪等性・serial / max_fail_percentage=0 による爆風半径制御がある",
            "失敗ノードの隔離・証跡保存・原因解消後の限定再実行（--limit）手順が設計されている",
            "Goodput・ノード復旧時間（MTTR）・BOM ドリフト率など運用改善 KPI を定義している",
        ],
    },
    {
        "id": "sd-llm-serving-vllm",
        "title": "高スループット LLM 推論サービング基盤の設計（PagedAttention / Disaggregated）",
        "unit_id": "s7.m04.u24",
        "prompt": "同時 1,000 リクエスト、p95 TTFT <= 400ms・p95 TPOT <= 35ms を満たす LLM 推論サービング基盤を設計してください。Continuous Batching、PagedAttention（KV キャッシュの断片化解消）、Prefill/Decode 分離（Disaggregated Serving）、オートスケール指標とモデルフォールバックを説明しましょう。",
        "rubric": [
            "Prefill（compute-bound）と Decode（memory-bandwidth-bound）の特性差を説明している",
            "PagedAttention による KV キャッシュのブロック管理と断片化削減が明確",
            "Continuous Batching によるスロット即時再利用と Tail Latency 改善を述べている",
            "TTFT / TPOT / KV キャッシュ使用率を SLO およびオートスケール指標に置いている",
            "過負荷時のアドミッション制御・キューイング・モデルフォールバックを考慮している",
        ],
    },
    {
        "id": "sd-observability-otel",
        "title": "大規模マイクロサービス可観測性 & SLO アラート基盤の設計（OpenTelemetry）",
        "unit_id": "s6.m04.u06",
        "prompt": "100 サービス・毎秒 50 万スパンを生成する本番環境向けに、OpenTelemetry ベースの可観測性基盤と SLI/SLO アラート設計を行ってください。テールベースサンプリング、Trace/Metric/Log の相関（trace_id）、エラーバジェット管理とマルチウィンドウ Burn Rate アラートを説明しましょう。",
        "rubric": [
            "Collector・サンプリング（head vs tail）・バックエンドストレージの負荷とコストを見積もっている",
            "Metric → Trace → Log の相関（exemplars / trace_id）による原因調査導線がある",
            "SLO とエラーバジェットを定量定義し、リリース凍結・運用改善判断に接続している",
            "マルチウィンドウ Burn Rate アラートでページ疲れ（false positive）と検知遅延を両立している",
            "高カーディナリティラベルの抑制などメトリクス設計のガードレールに触れている",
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
