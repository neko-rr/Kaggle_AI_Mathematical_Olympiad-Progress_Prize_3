---
name: 17cc safe planner
overview: "`17CC` は短期提出候補として、LLM の役割を『答え当て』より『検証式生成』へ寄せ、Python 側で候補の近傍/限定全数検証と確かめ算を行う安全側 planner 版として実装する。既存の集約ログ化・`dd7f5e` 追跡・tracking group 注記に加え、`custom_check` と deterministic re-check を最小差分で組み込み、式が怪しいときは逆向きの確かめ算も使って多方向に採点する。"
todos:
  - id: rename-17cc-builder
    content: "`17BB` 短期 builder / notebook / 出力先 / runtime guard を `17CC` 命名へ統一する"
    status: completed
  - id: planner-checkexpr-focus
    content: planner を `check_expr` / `candidate_values` 重視に寄せ、安全テンプレだけを有効にする
    status: completed
  - id: python-recheck-scoring
    content: Python 検証と確かめ算の pass/fail を最終採点へ反映する
    status: completed
  - id: bundle-diagnostics
    content: 問題別ログを `per_problem_diagnostics.jsonl` に集約し、summary ファイルは維持する
    status: completed
  - id: annotate-tracking-groups
    content: "`dd7f5e` の bridge 追跡と guard/bridge/recovery 区分を metadata / CSV へ反映する"
    status: completed
  - id: document-17cc
    content: "`17CC` の狙い・安全策・観測ポイントを EXP 文書と `cursor.md` に追記する"
    status: completed
isProject: false
---

# 17CC 実装計画

## 方針
- `17CC` は [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py) の既存 `planner` / `custom_check` / `v17_pick_best` を土台にする。
- ただし `planner` は **`neighbor_expand` / `candidate_list` / `custom_check` を主役**に限定し、`brute_local` / `step_scan` / `bounded_fullscan` は短期提出候補では原則使わない。
- LLM の主任務は **短い検証式 (`check_expr`)・候補集合・狭い探索範囲の提案**に寄せ、最終判断は Python に寄せる。

## 実装対象
- 生成系: [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17bb_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17bb_short_eval_notebook.py) を `17CC` 命名へ更新し、出力先・runtime guard・短期セット定義・集約ログ仕様を反映する。
- 主要ロジック: [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py) の次を活用して差分実装する。
  - `_sandbox_expr_filter(...)`: `check_expr` を sandbox で候補に適用
  - `v17_parse_planner_extra(...)`: planner JSON から `candidate_list` / `custom_check` を構築
  - `v17_pick_best(...)`: 最終 score 合流点
- 文書更新: [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md)、[20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\EXP_SUMMARY.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\EXP_SUMMARY.md)、[20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\hyperparameter-table.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\hyperparameter-table.md)、[cursor.md](cursor.md) に `17CC` の意図と観測項目を反映する。

## 反映する追加方針
- **LLM が不安な出力を出した場合は確かめ算する**。
- 具体的には、`top_a` / `heavy_a` / `final_a` / planner 追加候補 / `top_a±1` のような少数候補に対して、`check_expr` と軽量な deterministic 再検算を掛ける。
- 再検算は「広い推論のやり直し」ではなく、**候補比較のための短い Python 検証**に限定する。
- `check_expr` の片方向判定だけでなく、**式が怪しいときは逆向きの確かめ算**も行う。例えば「この `x` が条件を満たすか」に加え、「条件からこの `x` が自然に再構成できるか」「近傍 `x±1` が同様に通ってしまわないか」を見て、多方向の一致度で score を付ける。
- hard reject は **単一の式 1 本だけでは決めず**、`custom_check`・近傍比較・逆向き検証のうち複数が一致したときに限って強く掛ける。

## 17CC で入れる最小差分
1. `planner` プロンプトを修正し、**答えそのものより `check_expr` / `candidate_values` / 狭い範囲提案を優先**させる。
2. `custom_check` を通った候補は最終 score で加点し、**確かめ算に落ちた候補は減点または最終候補から除外**する。式に不安がある場合は、逆向きの確かめ算結果も別軸で score に入れる。
3. `N00559` 型の 1 ずれ対策として、**`top_a` 周辺の近傍比較 (`x`, `x-1`, `x+1`) を deterministic に再点検**し、`check_expr` と逆向き検証の両方で差が付くかを見る。

## 安全策
- hard reject は濫用せず、`check_expr` が成立し候補が十分狭いときだけ使う。基本は **soft penalty / bonus** に寄せる。
- 全数探索は常時 ON にせず、`custom_check` が有効で範囲が十分狭いときだけ実行する。
- LLM が作った式は **そのまま盲信しない**。片方向判定だけでなく、逆向きの確かめ算や近傍比較で矛盾がないかを見てから最終採択へ流す。
- `reference` の安定性を最優先し、守る問題群 `IMO081` / `N00490` / `N02457` を壊さないことを昇格条件に置く。

## 17CC 実行前チェックリスト
- `planner` が安全テンプレだけを使い、`check_expr` 生成を優先している。
- Python 検証結果と逆向きの確かめ算結果が `per_problem_diagnostics.jsonl` と `all_per_problem_results.csv` に残る。
- `dd7f5e` は reference 側の bridge problem として明示追跡し、`N00559` / `N03976` は recovery として別扱いできる。