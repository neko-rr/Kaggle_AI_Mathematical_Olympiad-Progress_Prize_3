# AGENTS.md

## コンペ情報

- コンペ名: `AI Mathematical Olympiad - Progress Prize 3`
- URL: <https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3>

## コンペ概要

- LaTeX 形式で与えられる数学オリンピック級問題を、オープンソースのアルゴリズムやモデルで解く Notebook コンペ。
- 分野は `代数` `組合せ` `幾何` `整数論`。
- 問題の最終回答はすべて `0` から `99999` の整数。
- 目的は、IMO 級問題でのオープンモデルの数学推論性能を高めること。

## 評価指標

- Public Leaderboard は公開テストに対する正解数ベース。
- 最終評価は private test に対して同一提出を `2回実行` し、`penalized accuracy` で評価される。
- 各問題の得点:
  - 2回とも正解: `1.0`
  - 1回だけ正解: `0.5`
  - 2回とも不正解: `0.0`
- 単発の当たりではなく、`同じ Notebook が 2 回通る安定性` が重要。

## コンペ期間

- 開始日: `2025-11-20`
- 参加締切: `2026-04-08`
- チーム統合締切: `2026-04-08`
- 最終提出締切: `2026-04-15`

## 制限事項

- 提出形式は `Notebook のみ`。
- 提出時は `Internet access disabled`。
- 実行制限は `CPU Notebook 9時間以内`、`GPU Notebook 5時間以内`。
- Kaggle 提供の evaluation API に従い、問題は `1問ずつ順に` 渡される。
- Runtime で使う外部モデルや AMLT の扱いは `Rules` 準拠。特に `2026-03-15` より前に公開されたものに関する cutoff に注意。

## 現在のベスト記録

- 現在の自己ベスト Public LB: `41 / 50`
- ベスト提出: `8de041 v3`
- `temperature=0` 帯の自己ベスト: `v4 = 38`

## 重要: 評価機能の修正

- `Version9_eval.ipynb` で、kernel 起動の安定化、時間ログ、heavy 発火ログ、問題別ログ保存を実装済み。
- `Version11_eval.ipynb` ではさらに以下を追跡する:
  - `heavy_solver_attempts_config`
  - `parallel_review_rate`
  - `review_stop_rate`
  - 問題別 `stdout.log` / `attempts.csv` / `votes.csv`
- 評価用 Notebook は `提出用 Notebook を汚さずに挙動確認するための専用ファイル` として扱う。

## 実験を評価する方法

- `CV ≠ LB` を前提に判断する。
- `reference.csv` は公式 sanity check として使う。
- `hard_50_math_problems_set_v6.csv` は絶対スコアではなく、以下の確認用途として使う:
  - heavy 系の発火率
  - 時間消費
  - reviewer の採用経路
  - run 間の挙動差
- public の一発値だけでなく、`ローカル評価` と `run の安定性` を重視する。

## 開発ワークフロー

### トレーニング環境: Google Colab

- Cursor はトレーニングスクリプトをローカルで実行しない。
- ローカルマシン上で学習環境を整えない。
- 学習は Colab のクラウド環境で行う。

### 推論環境: Kaggle Notebook

- 推論スクリプトは Kaggle 提出環境で動くように設計する。
- `H100` を主戦 GPU とする。
- `5時間以内完走` を常に最重要制約として扱う。
- 安定化のため、Jupyter kernel の固定ポート指定は避け、起動競合を抑える。

## 実験結果管理

- 実験後は必ず `20260415_AI_Mathematical_Olympiad_Progress_Prize_3/EXP/EXP_SUMMARY.md` を更新する。
- 併せて `20260415_AI_Mathematical_Olympiad_Progress_Prize_3/EXP/hyperparameter-table.md` を更新する。
- 実験管理は `skills/experiment-management/SKILL.md` の方針に従う。
- 実験結果整理は `skills/experiment-result-management/SKILL.md` の方針に従う。

## フォルダ構成

```text
20260415_AI_Mathematical_Olympiad_Progress_Prize_3/
├─ dataset/                    # 公式提供データセット（編集禁止）
├─ My _submitted_notebook/     # 提出済み・提出用 Notebook
├─ My_Notebook/                # 作業用 Notebook / スクリプト
├─ EXP/
│  ├─ EXP_SUMMARY.md
│  └─ hyperparameter-table.md
├─ 日本語/
│  ├─ discussion/
│  ├─ dataset.md
│  └─ conditions.md
└─ 英語/
   └─ conditions.md
```

## このプロジェクトで重視すること

- 1問の上振れより、`全体の時間配分` と `2回実行での安定性` を優先する。
- heavy 系統は有望問題に絞って使う。
- `screening + light-review` を全問に回し切る設計を優先する。
- 提出前に、評価用 Notebook で `SafeLeft`、`heavy_solver_attempts`、`parallel_review`、`review_stop_triggered` を確認する。
