# AIMO3 — Kaggle「AI Mathematical Olympiad - Progress Prize 3」

本リポジトリは、同コンペ向けの**個人研究用**の記録です。提出・評価用 Jupyter Notebook、実験ログ（`EXP/`）、再現用スクリプトをまとめています。

**エージェントとの役割分担（一句）:** 設計メモ・ボイラープレート・ドキュメント整理は **Cursor エージェント**（[`.cursor/plans/`](.cursor/plans/) 等）で反復し、**人間は仮説・優先順位・コンペ Rules の確認・Kaggle 上の検証・提出の最終判断**に集中した。

**推論・評価の前提:** Kaggle **H100**、GPU Notebook **5 時間以内**。締切後の評価は **private で同一提出を 2 回実行する penalized accuracy** のため、単発 Public より **再現性と安定性**を優先する方針。

**自己ベスト（参考・Public LB）:** **41 / 50**（提出 `8de041` v3）。**`temperature=0` に統一した帯**では **38 / 50**（v4）。詳細は [AGENTS.md](AGENTS.md)。

本リポジトリは上記の **提出・評価用 Notebook、実験ログ（`EXP/`）、再現用スクリプト**の記録です。

*English (one line):* AIMO3 — notebook inference pipeline under H100/5h; **two-run stability** over single-run luck; agent-assisted design/docs with **human-gated** Rules & submit. Best public **41/50**; **temperature=0** for comparable evals & deterministic math outputs.

---

## 技術面のハイライト（Technical highlights）

- **パイプライン:** 全問に **`screening + light-review`**。**heavy** は有望なときにだけ。提出用を汚さない **評価専用 Notebook** と、時間・heavy 試行・review 経路・問題別ログの**構造化ログ**。
- **サンプリング（temperature）:** 検証の**比較可能性**のため、実験軸では **`temperature=0` に統一**（変更の効果とサンプリングノイズの切り分け）。数学タスクでは **一意に近い正答**を追う前提とも整合。
- **制約:** **GPU Notebook 5 時間以内**、主戦 **H100**、**Notebook のみ**提出、提出時 **Internet off** 等。細則は [AGENTS.md](AGENTS.md)。
- **2-run 安定性:** private は**同一提出を 2 回**・**penalized accuracy**。「**同じ Notebook が 2 回も通る**」時間配分を意識。
- **観測:** `Version9_eval` / `Version11_eval` 系で `SafeLeft`、`heavy_solver_attempts`、`parallel_review`、`review_stop_triggered` 等を提出前に確認。
- **スタック:** Python 3.12、Jupyter（Kaggle）、vLLM + OpenAI 互換クライアント。ローカル／short-eval で絞り込み（詳細は [AGENTS.md](AGENTS.md)）。

---

## 不確実性の下での実験（Experiment methodology under uncertainty）

**原則（4 点の要約）**

1. **CV ≠ Public LB:** Public は**複数シグナルのひとつ**に過ぎない。
2. **最終指標は 2-run の penalized accuracy:** **同一 Notebook を 2 回**走らせる前提で設計する。
3. **`reference.csv`:** **sanity / スモーク**用。本番評価の代替ではない。
4. **`hard_50` 等:** **heavy 発火率・時間・review 経路・run 間差**の観測用。**private の代理**にはしない。

**このリポジトリでのストーリー（観測 → 仮説 → 打ち手 → 学び）**

- **観測:** ローカルや合成セットでは数値が良く見える変更もあったが、**Public LB へは単純に線形には乗らない**場面があった。コンペは **2-run** で揺れも評価される。
- **仮説:** 短いベンチ・有志セットは **探索とログ観測**には有効だが、**本番スコアの保証**にはならない。改善の効果と **サンプリング由来のブレ**を分離しないと、比較が曖昧になる。
- **打ち手:** **temperature=0 で統一**して変更の差分を比較しやすくした。`reference` / eval ログ（`votes.csv` 等）・時間ログで **挙動を説明可能な形**で検証。最終提出は **説明しやすくブレの少ない軸**（温度0ベース）を選んだ。
- **学び:** **ローカル高得点を Public の代理にしない**。**ログ設計と再現可能な比較条件**を優先し、単発 LB より **安定して通るパイプライン**を選ぶ。

---

## AI エージェントの使い方（このリポジトリ）

採用側には **ツール名より運用**を示す。

| 項目 | 内容 |
|------|------|
| **目的** | 実装・評価ノートの反復を速くし、**設計と EXP の型**を崩さないこと。 |
| **入力（例）** | [AGENTS.md](AGENTS.md) の制約・運用、評価ログのパス規約、`EXP/` の更新ルール。 |
| **出力（例）** | [`.cursor/plans/`](.cursor/plans/) の設計メモ（Markdown）、Notebook のセル案・差分案、`EXP_SUMMARY` のたたき台。 |
| **人間のゲート** | **コンペ Rules・データ取得の確認**、**Kaggle 実行前のチェック**（SafeLeft / heavy / parallel_review 等）、**何を提出するかの最終決定**。数値の根拠と提出ロジックの最終レビューは人間。 |
| **エージェントに任せない例** | 本番提出の合否、評価結果だけを盲信した「勝ち筋」の断定。 |

**再現可能に残す習慣:** プロンプト全文ではなく、**プランを Markdown に残す**（`.cursor/plans`）、レビュー観点は **AGENTS に集約**。

**代表的なプランと、その後の検証（一行ずつ）**

- [short-eval 方向](.cursor/plans/version18_short_eval_plan_7d2c1d7b.plan.md) → 短い問題集合で **変更の当たりを早く切り分け**、必要ならフル eval に接続。
- [Version 17 プラン](.cursor/plans/version17_plan_49c7980c.plan.md) → 方針を言語化したうえで **Version17_eval 系**でログ・時間を確認。

実験の型は [.cursor/skills/experiment-management/SKILL.md](.cursor/skills/experiment-management/SKILL.md) と [.cursor/skills/experiment-result-management/SKILL.md](.cursor/skills/experiment-result-management/SKILL.md) に沿い、`EXP/` と対応。**インスピレーション**（人間／エージェント分業・EXP を記憶にする考え方）は下記 **参考文献**（Zenn 等）。

---

## このリポジトリについて（About this repository）

コンペ本番で使った **Notebook・スクリプト・実験ログ**を、あえて**過度にきれいにしすぎず**残しています。提出候補、**評価専用** Notebook、`EXP/` のサマリが中心です。**コンペデータ本体は同梱しません**（下記メモ・データ節）。

---

## メモ（Notes）

- **[AGENTS.md](AGENTS.md)** に、コンペ制限・自己ベスト・評価 Notebook 名・運用ルールを集約しています（**単一の参照先**）。
- **コンペデータは含みません。** 取得先は下記「データセット」を参照。
- **`.cursor/`** を追跡しているのは、プラン・skills と `EXP/` をどう併用したかを共有するためです。

---

## 実験ワークフロー（Experiment workflow）

```
1. 設計・優先順位（仮説・時間割・heavy 方針）— .cursor/plans / AGENTS.md
2. My_Notebook / My _submitted_notebook で実装・調整（比較条件は temperature=0 統一を軸に）
3. 評価専用 Notebook（Version9_eval / Version11_eval 等）で reference／任意 hard_50＋ログ確認
4. 意味のある run のあと EXP_SUMMARY.md と hyperparameter-table.md を更新
```

---

## ディレクトリ構成（Repository layout）

```text
20260415_AI_Mathematical_Olympiad_Progress_Prize_3/
├── dataset/                 # ローカル専用（公式・有志 CSV は Git に含めない）
├── My _submitted_notebook/  # 提出・検証用 Notebook
├── My_Notebook/             # 下書き・生成・作業用
├── EXP/                     # EXP_SUMMARY.md, hyperparameter-table.md
├── 日本語/                  # conditions、Discussion メモなど
└── 英語/
```

---

## 主要ファイル（Key files）

| ファイル・場所 | 役割 |
|----------------|------|
| [AGENTS.md](AGENTS.md) | コンペ要約、制限、自己ベスト、評価 Notebook 一覧、ワークフロー |
| [20260415_AI_Mathematical_Olympiad_Progress_Prize_3/日本語/conditions.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3/日本語/conditions.md) | 条件の日本語メモ |
| [20260415_AI_Mathematical_Olympiad_Progress_Prize_3/EXP/EXP_SUMMARY.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3/EXP/EXP_SUMMARY.md) | 実験履歴・判断メモ |
| [20260415_AI_Mathematical_Olympiad_Progress_Prize_3/EXP/hyperparameter-table.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3/EXP/hyperparameter-table.md) | ハイパラの整理 |
| `My _submitted_notebook/` | 提出済みの Notebook |
| `My _submitted_notebook/検証用ノートブック/` | 提出せずにローカル検証したNotebook |

---

## データセット（リポジトリには含めない）

- **公式コンペデータ:** [Kaggle — Data タブ](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3/data) から取得。
- **有志「50 hard problems」CSV（任意）:** [Discussion 672643](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3/discussion/672643) 経由（例: `hard_50_math_problems_set_v6.csv`）。

---
## 関連ファイル

| ファイル・場所 | 役割 |
|----------------|------|
| [cursor.md](cursor.md) | 作者個人のUser Rulesにより、自動でcursorからメモが追加されている |

## 参考文献・リンク

- コンペ: [AI Mathematical Olympiad - Progress Prize 3](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3)
- 記事（参考）: [Claude Code / Codex で Kaggle 金メダルを取った話（Zenn / kinosuke）](https://zenn.dev/chiman/articles/b233cc808d6af3)
- 書籍（参考）: [目指せメダリスト！Kaggle実験管理術](https://www.amazon.co.jp/dp/4798187453) — 本リポジトリでは `EXP/` と Cursor skills に近い形で運用
