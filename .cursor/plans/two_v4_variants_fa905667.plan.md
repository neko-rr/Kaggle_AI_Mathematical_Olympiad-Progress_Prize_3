---
name: two v4 variants
overview: 残り2本の v4 改良案を、`v4-n00559-offbyone` を起点にしつつ baseline-first の強みを壊さない前提で役割分担させる。1本は N00559 系の微調整、もう1本は 86e8e5 系の narrow-race 安定化に特化し、提出2本選定に直結する比較にする。
todos:
  - id: define-variant-a
    content: "`v4-n00559-offbyone` を本命として、N00559 狙いの narrow off-by-one 版を定義する"
    status: completed
  - id: define-variant-b
    content: "`v4-n00559-offbyone` を起点に、`86e8e5` の narrow-race 安定化を狙う保守的な 1点改良版を定義する"
    status: completed
  - id: decide-submission-pair
    content: Variant A / Variant B / v14B の勝ち筋を比較し、提出2本の選定ルールを確定する
    status: completed
isProject: false
---

# 残り2本の `v4-n00559-offbyone` 改良案

## 基本方針
`[EXP/reference_effective_problem_comparison.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\reference_effective_problem_comparison.md)` の整理どおり、`v4` の強みは **baseline-first** と **`select_answer` だけで勝っていること** にある。  
そのうえで、今回の起点は **初期 `v4` ではなく `v4-n00559-offbyone`** とする。理由は、この版がすでに **有効6問 `5/6`** まで来ており、`v4` の強みを最も壊していない改良土台だからである。

ここから言えること:
- **heavy / review / arbitration を増やす方向は採らない**
- **複合変更は採らない**
- **`_select_answer()` 周辺の 1 変更だけ**を入れる
- 2 本は同じ目的にしない。**役割を分ける**

## 他版からの教訓
### 採らない変更
- `v9` / `v11B` 型の heavy・review 依存: local で効くことがあっても Public に転写しにくい
- `v12` / `v12B` 型の verifier 強化: recall を削りやすい
- `v17CC` 型の planner / custom_check: short-eval で見えても本番 50 問では false positive を増やしやすい
- `n03976-guard` 系: `IMO081` / `N00490` を壊しやすい

### 採る価値がある教訓
- `v16D` は **`N00559=1999` 回収**に成功した。つまり **1 ずれ比較の設計自体には価値がある**
- `v4-n00559-offbyone` は **有効6問 `5/6`** を出しており、`v4` の強みを最も壊していない
- `v14B` は **`v4` と同じ `reference_miss=86e8e5`** で、**v4 互換の保険候補**として使える

## 2 本の役割分担

## Variant A: `v4-n00559-offbyone` + `N00559` narrow off-by-one 微調整
### 目的
- **`v4-n00559-offbyone` を起点**に、**`N00559` の `1999/2000`** だけをさらに詰める
- 既存の off-by-one 仮説を壊さずに、閾値や bonus の微調整で前進を狙う

### 変更内容
- 隣接候補 (`abs(top-second)==1`) のときだけ発火
- `vote_gap` と `score_gap` が狭いときだけ発火
- **lower 側へ弱い bonus** を与える
- それ以外は **`v4-n00559-offbyone` と同じ**

### 期待する効用
- `N00559` の 1 ずれ回収
- `N03976` / `IMO081` / `N00490` / `N02457` を壊しにくい
- `v16D` の教訓を、heavy なしで最小限だけ移植する形

### リスク
- `86e8e5` のように lower 側補正が無関係な問題には効かない
- `N00559` 以外の 1 ずれ問題で lower 側へ誤誘導する可能性がある

## Variant B: `v4-n00559-offbyone` + `86e8e5` narrow-race stability
### 目的
- `reference` 側の恒常的弱点である **`86e8e5`** を狙う
- ただし problem-specific hardcode ではなく、**narrow race の安定化**として設計する

### 変更内容
- 発火対象は **少数候補 (`candidate_count <= 3` 目安)** かつ **`vote_margin <= 1`** の narrow race のみ
- **adjacent 限定にはしない**
- score の並び替えは最小限にし、まずは **再比較ログを強化**しつつ、必要なら **同票時の保守的タイブレーク** を 1 つだけ追加する
- `N03976` 専用 guard のような「高い方へ寄せる」「広域条件で swap」は禁止

### 期待する効用
- `86e8e5` の `reference/hard50` 逆転の悪化を抑える
- `v4-n00559-offbyone` の baseline-first を大きく壊さず、**same problem drift** を少し減らす
- Discussion のいう **順序 × 時間予算 × 分散**に対して、問題固有解法ではなく**最終選択の保守性**で寄与する

### リスク
- `N00559` の改善にはほぼ直接効かない
- `86e8e5` は順序・残り時間依存も強いため、短期ローカルでは利益が見えにくい可能性がある

## 2 本をこう分ける理由
- **Variant A** は **回収問題 `N00559`** を狙う版
- **Variant B** は **守る問題 `86e8e5` の安定性** を狙う版

この分け方なら、2 本の結果から次を判断できる。
- `N00559` を詰めるべきか
- `86e8e5` の不安定性を抑えるべきか
- どちらもダメなら `v14B` を第2提出にすべきか

## 比較で重視する項目
### Variant A
- `N00559` が `1999` に寄るか
- `IMO081`, `N00490`, `N02457`, `N03976` を壊さないか
- `reference 9/10` 維持

### Variant B
- `86e8e5` の final answer と `vote_margin` の安定化
- `reference 9/10` 維持
- `N00559`, `N03976` を余計に悪化させないか

## 最終的な提出2本の選び方
### 採用優先順
1. まず **`v4`** は固定で 1 本残す
2. 残り 1 本は次で決める
- Variant A が `v4-n00559-offbyone` の守る問題を壊さず `N00559` に前進を出したら **Variant A**
- Variant A が微妙で、Variant B が `86e8e5` の不安定性を悪化させず `reference` を維持したら **Variant B**
- 両方とも曖昧なら **`v14B`**

## 実務上の注意
- 2 本とも **`v4-n00559-offbyone` から 1 変更だけ**
- 変更箇所は **同じ関数内でも、ロジックの役割が重ならないようにする**
- 「局所で 1 問直った」より **守る4問を壊していないか** を優先する
- `v16D` / `v17CC` のように、局所改善を全体へ転写できなかった版の再発を避ける