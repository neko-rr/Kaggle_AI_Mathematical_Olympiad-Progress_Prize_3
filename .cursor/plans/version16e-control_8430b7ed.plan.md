---
name: version16e-control
overview: "`Version16D` と同時に回すもう1本は、`16D` の off-by-one / narrow-audit ロジックを維持しつつ、baseline solver だけを `v14B` 型の素の problem に戻す `Version16E` が最も情報価値が高い。これにより `N00559` 回収ロジックと guardrail 4 問の悪化要因を最小差分で切り分けられる。"
todos:
  - id: define-16e-delta
    content: "`Version16D` との差分を baseline solver の constraint 注入有無だけに固定する"
    status: completed
  - id: generate-16e-notebooks
    content: "`Version16E` の提出ノートと eval ノートの生成方針を `16D` と同型で定義する"
    status: completed
  - id: compare-16d-16e-gates
    content: "`16D` と `16E` を同一ゲートで比較する観点を確定する"
    status: completed
isProject: false
---

# Version16E 対照戦略

## 狙い
- `Version16D` は新規性が 2 つある。
- 1つ目は `N00559` 向けの `top_answer vs heavy_candidate` 局所比較と狭い `final_auditor`。
- 2つ目は `v14D` 型の constraint ブロックを baseline / heavy / verifier に流している点。
- もう1本はこの 2 つを同時にいじらず、**2つ目だけを切る**べき。

## 推奨するもう1本
- **`Version16E = 16D のロジックそのまま + baseline solver だけ raw problem に戻す対照群`**
- 具体的には [build_version16d_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16d_notebooks.py) の次の差分だけを変える。

```703:706:20260415_AI_Mathematical_Olympiad_Progress_Prize_3/My_Notebook/build_version16d_notebooks.py
OLD_EFFECTIVE = """        effective_problem = problem if custom_problem is None else custom_problem
"""

NEW_EFFECTIVE = """        effective_problem = problem_for_model if custom_problem is None else custom_problem
"""
```

- `Version16E` では baseline の `effective_problem` は `problem` のままにする。
- 一方で `heavy_solver` / `candidate_verifier` / `narrow_final_auditor` の custom prompt は **`problem_for_model` を維持**する。
- `v16d_offbyone_deterministic`、`adj_disagree`、狭い `final_auditor`、heavy gate 閾値 `0.09 / 0.065` は **16D と同一**に保つ。

## なぜこの 1 本が最適か
- `v14B` 再評価は安定性の床を見るには有用だが、`16D` のどの変更が効いたかは切れない。
- `Version16` 再評価は direct parent 比較には良いが、`N00559` 用 comparator を消してしまうため、16D の本命仮説を同時比較しにくい。
- `Version16E` なら **16D と 1 変数だけ違う**。
- これにより次の問いに直接答えられる。
- `N00559` 回収に効いているのは off-by-one 経路か、baseline への constraint 注入か。
- `IMO081` / `86e8e5` / `N00490` / `N02457` を壊す主因は baseline prompt 汚染か、それとも新ロジック全体か。

## 期待される読み筋
- **16D > 16E**:
- baseline にも constraint を入れた方が有効。mod/parity/range の誘導が solver 自体に効いている。
- **16E > 16D**:
- baseline 汚染が guardrail 問題を壊していた可能性が高い。提出本命は `16E` 寄り。
- **16D ≒ 16E で両方ダメ**:
- 問題は constraint 注入ではなく、off-by-one comparator / narrow audit そのものの採択規則か heavy gate 幅。
- **16D ≒ 16E で両方改善**:
- baseline 注入は二次要素。以後は 16D 系で gate と prompt を詰めればよい。

## ローカル評価の見方
- `EXP/VERSION16D_EVAL_GATES.md` をそのまま使い、`16E` にも同じ観点を適用する。
- 優先順:
- `60/60` 完走、`prediction=0` なし
- 守る4問: `IMO081` / `86e8e5` / `N00490` / `N02457`
- 回収2問: `N00559` / `N03976`
- `reference >= 9/10`
- `V16d off_by_one_resolve` / `V16d narrow final audit` 相当ログがどの問題で採択変更したか

## 実装方針
- 新規生成スクリプト候補: [My_Notebook](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook) に `build_version16e_notebooks.py`
- 出力候補:
- `My _submitted_notebook/未提出/44-50-let-me-over-cook-8de041-version16E.ipynb`
- `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version16e-eval.ipynb`
- `EXP` には 16D と対で比較できるゲートメモを追記する。

## 結論
- `16D` と同時に回すべきもう1本は、**新ロジックを消す版ではなく、baseline constraint 注入だけを切った `Version16E`**。
- これは `16D` の情報価値を最大化する最小差分の対照群であり、Private 志向の判断に最も効く。