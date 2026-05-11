---
name: version18_short_eval_plan
overview: Version17/17CC/17DD の学びを踏まえ、Private スコア改善に直結する代表問題の再現性を短期ローカル検証で切り分ける。Version18 は full 合計最大化ではなく、守る問題を壊さずに `N00559` / `N03976` の回収メカニズムを特定し、最終日中に回せる約6回の short-eval を最大効率で配分する。
todos:
  - id: read-17dd-result
    content: 進行中の 17DD short-eval の結果を guard 問題と回収問題で評価する
    status: completed
  - id: define-v18a
    content: 17CC ベースの『並列だけ』短期検証版を Version18A として定義する
    status: completed
  - id: define-v18b
    content: 17CC ベースの『prompt/JSON 縮約だけ』短期検証版を Version18B として定義する
    status: completed
  - id: define-v18c
    content: 必要時のみ N03976 対策の candidate_list 加点抑制版を Version18C として定義する
    status: completed
isProject: false
---

# Version18 短期ローカル検証案

## 目的
- `Version18` は **full local 総点**ではなく、**Private 代表問題の期待値**を上げるための短期検証版として切る。
- 判定軸は次の順に置く。
  - 実行安定性
  - 守る問題: `IMO081`, `N00490`, `N02457`
  - 質感監視: `86e8e5`
  - 回収問題: `N00559`, `N03976`
- 特に `N00490` を壊さずに、`N00559` / `N03976` のどちらかを改善できるかを最重要とする。
- 本日が最終提出日なので、**1 回ごとに次の意思決定が明確になる short-eval** だけを回す。

## 現時点の読み
- `Version17` full-eval は `reference 10/10`, `hard50 31/50`, `41/60` と強いが、有効6問は `3/6` で、`86e8e5`, `N00559`, `N03976` を落としている。
- `Version17CC` short-eval は `13/16` で、`N00559` と `N02457` を回収した。
- `Version17DD` は現在 short-eval 実行中で、狙いは次の3点。
  - planner を candidate validation helper に固定
  - JSON 契約を縮約
  - Stage1 の軽量比較を限定並列化
- したがって `Version18` では、[build_version17dd_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17dd_short_eval_notebook.py) と [build_version17cc_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17cc_short_eval_notebook.py) の差分を、**1 仮説 1 変更**で分離するのが最適。

## 推奨する Version18 候補

### 案A: 17DD の「並列だけ」検証版
- ベース: `17CC`
- 変更: Stage1 の軽量並列だけ入れる
- 目的:
  - 並列化そのものが `N00490` / `N00559` / `N03976` に効くのかを確認
  - prompt 文言変更の影響を混ぜない
- 成功条件:
  - `N00490` を維持
  - `N00559` または `N03976` のどちらか改善
  - `17DD` より結果が安定するなら、失敗要因は並列以外と判断できる

### 案B: 17DD の「prompt/JSON 縮約だけ」検証版
- ベース: `17CC`
- 変更:
  - planner helper 化
  - `none > candidate_list > custom_check > neighbor_expand`
  - `candidate_hint` / `constraints` を除外
  - 並列は入れない
- 目的:
  - planner の空振りや unsafe candidate の発生が prompt 側由来かを確認
- 成功条件:
  - `N00559` の `custom_check` 系再現
  - `N03976` の誤答補強を減らす
  - `N00490` を壊さない

### 案C: 17CC ベースで `N03976` 専用ガードを入れる対照版
- ベース: `17CC`
- 変更:
  - planner `candidate_list` をそのまま強く採点しない
  - `candidate_list` の弱い加点をさらに落とす、または `check_expr` 成立時のみ優遇する
- 目的:
  - `N03976` の `7` 補強が scoring 側の問題かを切り分ける
- 成功条件:
  - `N03976` を戻す
  - `N00559` の改善を失いすぎない
  - `N00490` を壊さない

### 案D: 17CC ベースで `N00490` 守りを優先する対照版
- ベース: `17CC`
- 変更:
  - planner / scoring が baseline を上書きしにくい条件を `N00490` 型に寄せて厳格化する
  - 具体的には、`custom_check` や `candidate_list` の bonus より **baseline 明確優勢時の維持条件**を強める
- 目的:
  - `17CC` の `N00559` 回収を残しつつ、full `17` の `N00490` 維持力を short 側に取り込めるかを確認
- 成功条件:
  - `N00490` を守る
  - `N00559` を維持
  - `N03976` を大きく悪化させない

## 6回回せる前提の実戦的な run 配分

### 基本方針
- **同時並行**で回す価値が高いのは、結果待ちの間にも次の分岐が決まる run。
- 逆に、**前 run の結果を見ないと意味が薄い run** は後ろに置く。
- 6 回すべてを使い切るより、**3〜4 回で勝ち筋が見えたら残りを再現確認に回す**方が Private 向けには有利。

### 推奨順

1. **Run 1: 17DD short-eval（進行中）**
   - 目的: `17CC` に対して **並列 + helper planner + JSON 縮約**の複合差分が有効か確認
   - 判定:
     - `N00490` 維持 + `N00559` 改善なら主軸候補
     - `N00490` 喪失なら 17DD 複合差分はそのまま採らない

2. **Run 2: Version18A = 17CC + 並列だけ**
   - 目的: `17DD` の勝ち負けのうち、**並列化だけの寄与**を切り出す
   - 判定:
     - ここで改善するなら、prompt ではなく **Stage1 並列**が本体
     - ここで悪化するなら、並列は不要寄り

3. **Run 3: Version18B = 17CC + prompt/JSON 縮約だけ**
   - 目的: `17DD` のうち、**planner helper 化と JSON 縮約**だけの寄与を見る
   - 判定:
     - `N00559` 改善なら planner 契約側が効いている
     - `N00490` 悪化なら helper 化だけでは守りが弱い

4. **Run 4: Version18C = 17CC + `N03976` ガード**
   - 目的: `candidate_list=[7]` 系の誤答補強を止められるか
   - 判定:
     - `N03976` だけ改善し、`N00559` が維持されるなら有力
     - `N00559` が消えるなら bonus 抑制が強すぎる

5. **Run 5: Version18D = 17CC + `N00490` 守り優先**
   - 目的: `17CC` の弱点である `N00490` を short 側でも維持できるか
   - 判定:
     - `N00490` と `N00559` の両立が見えたら最優先候補

6. **Run 6: 再現確認 run**
   - 用途:
     - 5 回の中で最も良かった版を **再実行**
     - もしくは **2 位の版**を再実行してブレを見る
   - 理由:
     - Private は **2 回実行**なので、最終日ほど **最高点より再現性**が重要

## 6-run の意思決定ルール

### 早期終了条件
- 3〜4 回の時点で、次を満たす版が出たら **残りは再現確認に回す**。
  - `IMO081`, `N00490`, `N02457` を維持
  - `N00559` または `N03976` を改善
  - `86e8e5` を極端に悪化させない

### 強制除外条件
- 次のどれかが起きた版は、それ以上派生させない。
  - `N00490` を落とす
  - `planner raw text empty` が多く、差分が実際に発火していない
  - `candidate_list` が誤答補強に回る
  - 守る問題を壊して回収問題1問だけ増やす

### 最終候補の選び方
- 最優先:
  - `N00490` を維持
  - `N00559` を回収
- 次点:
  - `N03976` を改善
  - `86e8e5` の悪化が小さい
- 同点なら:
  - **再現 run の安定性**
  - planner / scoring のログが自然で、空振り依存が少ない版

## 実験の優先順位
1. **最優先**: `17DD` short-eval の結果を読む
2. **同時並行の主軸**: `Version18A`（並列だけ）を切る
3. **次点**: `Version18B`（prompt/JSON 縮約だけ）を切る
4. **局所対策**: `Version18C`（`N03976` ガード）を切る
5. **守り補強**: `Version18D`（`N00490` 守り優先）を切る
6. **最後は再現確認**に回す

## 短期検証で見るべきログ
- `V17 planner raw snippet` / `raw text empty`
- `V17 planner json: template=...`
- `V17 custom_check summary`
- `V17 planner accepted candidates`
- `V17 stage1 light parallel ...`
- `V17 scoring detail [high_confidence]` / `[pre_submit_merge]`
- `Heavy candidate:` と `verifier kept baseline`

## 判定ルール
- 採用候補:
  - `IMO081`, `N00490`, `N02457` を維持
  - `N00559` または `N03976` のどちらかを改善
  - `86e8e5` を極端に悪化させない
- 不採用候補:
  - `N00490` を落とす
  - `planner raw text empty` が多く、改善が発火していない
  - `candidate_list` が誤答補強に回る

## 推奨結論
- 現時点での `Version18` 最有力方針は、**`17CC` を母体にした「1変更だけの切り分け版」を複数本並列で回すこと**。
- 本日中に 6 回回せるなら、**複合改善 1 本を当てにいくより、4 本で因子分解 + 2 本で再現確認**の方が Private 向けには強い。
- 実装順は **`17DD` 結果確認 → 並列だけ版 → prompt/JSON だけ版 → `N03976` ガード版 → `N00490` 守り優先版 → ベスト版再実行** を推奨する。
- これにより、`17CC` の `N00559` 改善を残しつつ、`17 full` の `N00490` 維持力と両立できるかを、最終提出日でも短時間で見極められる。