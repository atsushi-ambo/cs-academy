# Statistical ML from Scratch: Naive Bayes and Gradient Descent

機械学習ライブラリを `import` する前に、たった数十行の純粋な Python で **統計的機械学習の二大エンジン** を自作してみましょう。Stanford CS229 と Harvard CS50 AI の定番テーマである **多項ナイーブベイズ（Multinomial Naive Bayes）** と **バッチ勾配降下法（Batch Gradient Descent）＋ バイナリ交差エントロピー（Binary Cross-Entropy）** は、生成モデルと識別モデルという対照的なアプローチを象徴しています。

---

## 1. 多項ナイーブベイズ（Generative Classification）

スパム判定や問い合わせ振り分けのように「文章（単語の集合）からラベルを予測する」タスクを考えます。ベイズの定理を使うと、文書 $x = (t_1, t_2, \dots, t_k)$ を観測したあとの **事後確率（posterior probability）** は次のように書けます。

$$
P(y \mid x) \propto P(y) \cdot P(x \mid y)
$$

ここで $P(y)$ が **事前確率（prior probability）**、$P(x \mid y)$ が **尤度（likelihood）** です。ナイーブベイズは「クラス $y$ が決まれば各単語の出現は互いに独立」という大胆な **条件付き独立（conditional independence）** の仮定を置き、尤度を単語ごとの積に分解します。

```text
文書 x = ["free", "offer", "now"]
   |
   +--> P(spam) * P("free"|spam) * P("offer"|spam) * P("now"|spam)
   |
   +--> P(ham)  * P("free"|ham)  * P("offer"|ham)  * P("now"|ham)
```

「単語の順番や共起を無視する」ので "Naive（素朴）" と呼ばれますが、高次元・少データのテキスト分類では驚くほど堅牢で、現在でもスパムフィルタの強力なベースラインとして活躍します。

### そのまま掛け算すると壊れる 2 つの理由

1. **未出現単語によるゼロ落ち**：学習時に `spam` に 1 度も出てこなかった単語がテスト文書に 1 個入るだけで、$P(t \mid \text{spam}) = 0$ になり、他の単語がどれほどスパムらしくても全体の積が `0` に消滅します。
   - 解決策：**ラプラス平滑化（Laplace smoothing）**。訓練語彙サイズを $|V|$、クラス $y$ の総単語数を $N_y$ として、擬似カウント $\alpha > 0$ を足します。

$$
P(t \mid y) = \frac{\text{count}(t, y) + \alpha}{N_y + \alpha \cdot |V|}
$$

2. **アンダーフロー（underflow）**：`0.001` のような小さい確率を 200 回掛けると $10^{-600}$ になり、64bit 浮動小数点（下限およそ $10^{-308}$）では完全に `0.0` に潰れて比較できなくなります。
   - 解決策：**対数空間（log-space）** で計算する。$\log$ は単調増加なので大小関係は保存され、掛け算が安全な足し算に変わります。

$$
\text{score}(y) = \log P(y) + \sum_{t \in x} \log P(t \mid y)
$$

### 実装の細部：OOV 単語とタイブレーク

- 訓練データのどの文書にも出てこなかった語彙外単語（OOV）は、本ユニットの実装では無視します（`if tok in vocab:`）。これにより訓練語彙が空の極端なケースでもゼロ除算が起きず、クラス間の長さに依存した不要な偏りも防げます。
- 複数クラスのスコアが完全に一致した場合は、`sorted(doc_counts)` の順で走査し、**厳密な不等号 `score > best_score`** を使うことで辞書順で先頭のラベルを決定的に選びます。

---

## 2. バッチ勾配降下法（Batch Gradient Descent）

ナイーブベイズが「回数を数えるだけ」で学習するのに対し、線形回帰 $y = wx + b$ は損失関数（**MSE: Mean Squared Error**）という滑らかな谷を下ってパラメータ $(w, b)$ を求めます。

$$
L(w, b) = \frac{1}{n} \sum_{i=1}^{n} (w x_i + b - y_i)^2
$$

```text
損失 L(w)
   ^
   | \               /
   |  \  ← lr*dw    /
   |   o ---> *    /        左すぎれば右へ、右すぎれば左へ
   |           \__/         底（最小値）へ少しずつ収束
   +------------------------> パラメータ w
```

### 偏微分（Partial Derivatives）の導出

誤差を $e_i = w x_i + b - y_i$ と置くと、連鎖律（chain rule）から勾配はシンプルに求まります。

$$
\frac{\partial L}{\partial w} = \frac{2}{n} \sum_{i=1}^{n} e_i x_i, \qquad
\frac{\partial L}{\partial b} = \frac{2}{n} \sum_{i=1}^{n} e_i
$$

勾配ベクトル $(\frac{\partial L}{\partial w}, \frac{\partial L}{\partial b})$ は「損失が最も急に増える上り坂の向き」を指すため、**必ずマイナス符号で引いて** 同時に更新します。

```python
dw = (2 / n) * sum((w * x + b - y) * x for x, y in zip(xs, ys))
db = (2 / n) * sum((w * x + b - y) for x, y in zip(xs, ys))
w -= lr * dw
b -= lr * db
```

### 学習率 `lr` のトレードオフと発散（Divergence）

- **`lr` が小さすぎる**：安全だが収束に何万ステップもかかる。
- **`lr` が大きすぎる**：谷の底を毎回飛び越えて反対側のさらに高い壁へ跳ね上がり、損失が指数的に爆発する（**divergence**）。

注意すべき落とし穴として、`w` を先に書き換えてから `db` を計算してしまうバグがあります。それでは厳密な同時更新（simultaneous update）にならないため、必ず **`dw` と `db` の両方を古い `(w, b)` で計算し終えてから** 更新してください。

---

## 3. バイナリ交差エントロピー（Binary Cross-Entropy）

2 値分類（正解ラベル $y \in \{0, 1\}$、予測確率 $p \in [0, 1]$）では、MSE の代わりに **バイナリ交差エントロピー（BCE）** が標準の損失関数です。

$$
\text{BCE}(y, p) = -\bigl(y \log p + (1 - y) \log(1 - p)\bigr)
$$

| 正解 `y` | 予測 `p` | BCE 損失 | 解釈 |
| ---: | ---: | ---: | --- |
| 1 | 0.99 | `0.0101` | 自信を持って正解（ほぼ罰なし） |
| 1 | 0.50 | `0.6931` | 迷って五分五分 |
| 1 | 0.10 | `2.3026` | 外している（重い罰） |
| 1 | 0.01 | `4.6052` | 自信満々に誤答（非常に重い罰） |

対数関数は $p \to 0$ で $-\infty$ に発散するため、そのまま `math.log(0.0)` や `math.log(1.0 - 1.0)` を呼ぶと Python は `ValueError: math domain error` でクラッシュします。実務コード（PyTorch の `BCELoss` や scikit-learn の `log_loss` と同様）では、**確率クリッピング（probability clamping）** で `p` を $[\varepsilon, 1 - \varepsilon]$（本ユニットでは `eps = 1e-12`）に収めてから対数を取ります。

```python
eps = 1e-12
p_clamped = min(max(p, eps), 1.0 - eps)
```

---

## 4. 実世界との接続

- **Naive Bayes**: メールスパムフィルタ、高速なニュース記事タグ付け、LLM を呼ぶ前の軽量ルーティング分類器として今なお実務で現役です。
- **Gradient Descent**: 線形回帰の 2 パラメータ `(w, b)` から数十億パラメータの LLM 学習（AdamW などの変種）まで、「勾配の逆向きへ少しずつパラメータを動かす」原理は完全に同じです。
- **Binary Cross-Entropy**: 広告クリック率（CTR）予測、不正検知、医療スクリーニングなど確率を出力するあらゆる 2 値分類モデルの標準目的関数です。

---

## ポイント要約（日本語）

- **Naive Bayes**：条件付き独立の仮定のもとで、**ラプラス平滑化（`+ alpha`）** でゼロ落ちを防ぎ、**対数空間（`math.log` の足し算）** でアンダーフローを防ぐ。同点は辞書順（`sorted` + 厳密 `>`）で決める。
- **Batch Gradient Descent**：MSE の偏微分 `dw`, `db` を全データで同時計算し、`w -= lr * dw`, `b -= lr * db` で谷を下る。符号ミスは勾配上昇、大きすぎる `lr` は発散を招く。
- **Binary Cross-Entropy**：`-(y * log(p) + (1 - y) * log(1 - p))` は自信満々な誤答を強く罰する。`eps = 1e-12` で **probability clamping** を行い、`log(0)` クラッシュを防ぐ。
