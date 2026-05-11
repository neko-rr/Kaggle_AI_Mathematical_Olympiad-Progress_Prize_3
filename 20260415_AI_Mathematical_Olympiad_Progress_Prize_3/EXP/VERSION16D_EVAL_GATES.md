# Version16D ローカル検証ゲート（v14B baseline-first + 狭い StageB）

## 目的

- **`Version16D`** を **`v14B` の baseline-first** を主軸に据えつつ、**`v14D` 型の観測ログ**と **隣接 1 差専用の決定論＋狭い `final_auditor`** で評価するための合格条件を固定する。
- **`v16C` 型の post-hoc constraint rerank は入れない**（計画どおり不採用）。

## 評価ノートと出力先

| 版 | eval ノート | 成果物ルート（Kaggle `working` 想定） |
|----|-------------|----------------------------------------|
| 16D | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version16d-eval.ipynb` | `/kaggle/working/version16d_eval_outputs/` |

## ゲート（この順で確認）

1. **完走**: `60/60`、`stop_reason=null`、**`prediction=0` が存在しない**。
2. **守る4問**: `IMO081` / `86e8e5` / `N00490` / `N02457` が **いずれも維持**（1 問でも落ちたら要レビュー）。
3. **回収2問**: `N00559` / `N03976` の **回収状況**（`reference_effective_problem_comparison.md` の **effective6** で記録）。
4. **`reference`**: **`9/10` 以上**（`v14B` ライン）。
5. **ログ（発火と採択変更の追跡）**:
   - `V16d heavy gate:`（`adj_disagree` / `skipped_reason` / `heavy_budget_sec`）
   - `V16d off_by_one_resolve:`（決定論が **top vs heavy** を動かしたか）
   - `V16d narrow final audit:`（**`tie_scored` / `tie_votes` / `heavy_outside_baseline_pool`** で狭い監査が走ったか）
   - `V16d observability:` 1 行サマリ

## 採用判断（計画メモ）

- **広い `final_auditor`（tight_race / python_error_high_vote）に戻さない**。16D は **隣接＋UNCERTAIN＋小 vote_margin＋決定論同率** のみ。
- **`N00559` を回収しても守る4問を壊す**場合は **不採用寄り**。
- **`reference` と effective6 が `v14B` 未満**なら主線にしない。

## 再生成

- `My_Notebook/build_version16d_notebooks.py` を実行すると、提出 `44-50-let-me-over-cook-8de041-version16D.ipynb` と eval `44-50-let-me-over-cook-8de041-version16d-eval.ipynb` を **Version16 から再生成**する。

---

## Version16E（16D 対照・同時ローカル検証用）

### 目的

- **16D と同じ heavy gate / off-by-one / narrow `final_auditor`** のまま、**差分を 1 点に固定**する。
- **baseline の screening `solver` だけ**は **素の `problem`**（**constraint ブロックを付けない**）。**`heavy_solver` / `candidate_verifier` / narrow 監査**は引き続き **`problem_for_model`**（v14D 型の注入あり）。

### 評価ノートと出力先

| 版 | eval ノート | 成果物ルート（Kaggle `working` 想定） |
|----|-------------|----------------------------------------|
| 16E | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version16e-eval.ipynb` | `/kaggle/working/version16e_eval_outputs/` |

### 16D と 16E を並べたときの読み筋（同一ゲートで比較）

上記 **「ゲート（この順で確認）」を 16E にもそのまま適用**し、ログは **`V16e` 接頭辞**（`V16e heavy gate:` / `V16e off_by_one_resolve:` 等）で追う。

- **16D が 16E より良い**  
  baseline にも **mod/parity/range の注入**が solver の票・top に効いている。
- **16E が 16D より良い**（特に守る4問）  
  baseline への注入が **誤誘導**していた可能性。提出候補は **16E 寄り**を検討。
- **ほぼ同点**  
  差分は注入ではなく **off-by-one / narrow audit / heavy gate** 側。以降はそこを詰める。

### 再生成

- `My_Notebook/build_version16e_notebooks.py` を実行すると、提出 `44-50-let-me-over-cook-8de041-version16E.ipynb` と eval `44-50-let-me-over-cook-8de041-version16e-eval.ipynb` を **Version16 から再生成**する。
