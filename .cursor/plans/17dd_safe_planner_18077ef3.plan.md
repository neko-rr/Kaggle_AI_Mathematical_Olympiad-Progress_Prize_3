---
name: 17DD safe planner
overview: Version17DD は 17CC を土台に、planner を安全なテンプレと短い if-then 規則に限定し、Python 側の候補比較を補助する用途へ絞る。目的は planner の積極化ではなく、guard 問題を壊さずに `check_expr` / `candidate_list` の実効率を上げ、本番候補を見極める short-eval を作ること。
todos:
  - id: dd-safe-prompt
    content: planner を candidate validation helper に限定する if-then 規則を設計する
    status: completed
  - id: dd-json-contract
    content: 17DD で重視する JSON キーを整理し、不要キーの扱いを縮小する
    status: completed
  - id: dd-builder-scope
    content: 17CC ベースの 17DD builder 差分を定義する
    status: completed
  - id: dd-selective-parallel
    content: planner と独立な軽量 Python 比較のみを対象にした限定並列の方針を整理する
    status: completed
  - id: dd-short-eval-gates
    content: guard 問題優先の 17DD short-eval 判定基準を整理する
    status: completed
isProject: false
---

# 17DD Safe Planner Plan

## 目的
- `17BB ON` の反省を踏まえ、`planner` を強くするのではなく、**安全な場面でだけ Python 候補比較を補助する役**に限定する。
- ベースは [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17cc_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17cc_short_eval_notebook.py) とし、`17CC` の safe planner / scoring / diagnostics 集約を継承する。
- 目標は、`reference 10/10` と guard 問題の維持を優先しつつ、`custom_check` を **少数でも有効に発火**させること。

## 基本方針
- planner は **新しい解法を作る役ではなく、既存候補の比較材料を返す役**にする。
- 使うテンプレは `none` / `candidate_list` / `custom_check` / `neighbor_expand` のみ。
- 優先順位は次の通りに固定する。
  - 1. 安全な gain が見えないなら `none`
  - 2. 少数候補に自然に絞れるなら `candidate_list`
  - 3. 短い真偽式で候補確認できるなら `custom_check`
  - 4. off-by-one 型だけが主リスクなら `neighbor_expand`
- `brute_local` / `step_scan` / `bounded_fullscan` は 17DD の planner 規則本文から外し、短期本番候補では使わない。
- 並列化は **答えを増やすため**ではなく、**独立な軽量比較を前倒しして skip を減らすため**にだけ使う。

## 実装範囲
### 1. planner prompt を安全限定へ修正
- 対象は [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py) の `PLANNER_BRANCH` と `v17_run_planner_stage`。
- system prompt / user prompt に、**短い if-then 規則**を追加する。
- 規則文は「問題型を長文で説明する」方式ではなく、1 行 1 ルールの短文にする。
- planner の役割を `solve` ではなく **candidate validation helper** と明示する。

### 2. JSON 契約を実質的に細くする
- `template`, `candidate_values`, `check_expr` を主役にする。
- `radius` は `neighbor_expand` 時のみ使う前提に寄せる。
- `candidate_hint` / `constraints` は削除または重要度を下げ、**JSON の本命キーへの集中**を優先する。
- parser 側は大きく変えず、既存の `v17_parse_planner_extra` と scoring 連携をなるべくそのまま使う。

### 3. 17CC ベースの 17DD builder を分離
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17cc_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17cc_short_eval_notebook.py) を土台に、17DD 用 builder / notebook 名 / runtime guard / 出力先を分ける。
- 維持するもの:
  - safe template 制限
  - `v17_pick_best` の `expr` / `small candidate_list` / 1ずれ penalty
  - `per_problem_diagnostics.jsonl`
  - tracking group の metadata
- 変更するもの:
  - planner prompt の if-then 規則
  - planner の役割説明
  - 17DD 用ラベルと runtime guard

### 4. 限定並列を Stage 制で整理する
- 17DD では **Stage 1 を主案**として扱い、**Stage 2 は条件付き検討**、**Stage 3 は今回見送る**。
- Stage 1:
  - planner と独立な **cheap band scan** や `x±1` 比較だけを並列化候補にする。
  - 目的は `N00559` 型の 1 ずれ確認を早め、planner 待ち時間を少し隠すこと。
- Stage 2:
  - planner 非依存の軽量 deterministic 比較だけを追加候補にする。
  - 例: `top`, `second`, `top±1` と既知制約の cheap filtering。
  - planner が空振りでも最低限の候補比較を残す設計として扱う。
- Stage 3:
  - planner retry / fallback solver / heavy 系の多重並列は、run 間ブレと資源競合の危険が大きいため 17DD では採らない。
- 実装判断:
  - まずは **直列版の safe planner を主線**に置き、並列化は差分が小さい Stage 1 から検証する。
  - Stage 2 に進む条件は、Stage 1 で guard 問題を壊さず、wall time または skip 指標に改善が出た場合に限る。

## 観測ポイント
- 17DD short-eval では、結果そのものより **planner が安全に働いたか** を先に見る。
- 必須ログ:
  - `V17 planner raw snippet`
  - `V17 planner accepted candidates`
  - `V17 custom_check summary`
  - `V17 custom_check unavailable`
  - `V17 check_expr gap`
  - `V17 final constraint effect`
  - `skipped_reason=insufficient_problems_remaining_buffer` の件数
- 期待値:
  - `17BB ON` のような `custom_check=0` は避ける
  - `17CC` の `custom_check=4` を目安に、**少数でも質の良い発火**を狙う
  - `accepted candidates` が増えすぎず、誤った候補膨張を起こさない
  - 並列化を入れる場合でも、**wall time 改善より skip 減少を優先指標**にする

## short-eval 判定基準
- 最低条件:
  - `reference 10/10`
  - `stop_reason=null`
  - `prediction=0` なし
  - `17CC` 比で壁時計が不必要に悪化しない
  - 並列化を入れる場合は、`skip` や timeout が増えていない
- 問題別優先順位:
  - 最優先: `IMO081`, `N00490`, `N02457`
  - 次点: `86e8e5`, `dd7f5e`
  - 加点: `N00559`, `N03976`
- 採用判断:
  - `N00559` を回収しても `N00490` を壊すなら不採用寄り
  - `custom_check` 件数が増えても guard 問題が悪化するなら不採用寄り

## リスク
- planner 規則が長くなると、かえって JSON 品質が落ちる。
- `custom_check` を増やそうとしすぎると、弱い式で誤候補を支える危険がある。
- `accepted candidates` の件数だけ追うと、候補爆発による false positive を見逃す。
- 並列化は GPU / sandbox / CPU の競合で、速くならずに run 間のブレや timeout を増やす危険がある。

## 実装イメージ
```mermaid
flowchart TD
    problemText[ProblemText] --> safePlanner[SafePlannerWithIfThenRules]
    safePlanner --> plannerJson[PlannerJson]
    problemText --> lightParallel[LightParallelChecks]
    plannerJson --> plannerParse[v17ParsePlannerExtra]
    plannerParse --> candidateCompare[PythonCandidateComparison]
    lightParallel --> candidateCompare
    candidateCompare --> pickBest[v17PickBest]
    pickBest --> diagnostics[ShortEvalDiagnostics]
```

## 対象ファイル
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17cc_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17cc_short_eval_notebook.py)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\EXP_SUMMARY.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\EXP_SUMMARY.md)
- [cursor.md](cursor.md)