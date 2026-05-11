# Version16B / Version16C ローカル検証ゲート（v14B 基準）

## 目的

- `Version16B`（低リスク・近傍のみ）と `Version16C`（＋制約 rerank）を **同一手順**で回し、**次の主線**を決めるための合格条件を固定する。

## 評価ノートと出力先

| 版 | eval ノート | 成果物ルート（Kaggle `working` 想定） |
|----|-------------|----------------------------------------|
| 16B | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version16b-eval.ipynb` | `/kaggle/working/version16b_eval_outputs/` |
| 16C | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version16c-eval.ipynb` | `/kaggle/working/version16c_eval_outputs/` |

## ゲート（この順で確認）

1. **完走**: `60/60`、`stop_reason=null`、**`prediction=0` が存在しない**。
2. **`reference`**: **`9/10` 以上**（`v14B` ライン）。
3. **守る4問**: `IMO081` / `86e8e5` / `N00490` / `N02457` が **いずれも維持**（1 問でも落ちたら要レビュー）。
4. **回収2問**: `N00559` / `N03976` の **回収状況**（`reference_effective_problem_comparison.md` の **effective6** で記録）。
5. **ログ**: `heavy` / `final_auditor` / **近傍・制約**（`V16B neighbor_tiebreak` / `V16C constraint_rerank` 等）が **どの問題で採択を変えたか** が追えること。

## 採用判断（計画どおりのメモ）

- **`reference` と effective6 が `v14B` 以上**にならない版は **主線にしない**。
- **`N00559` を回収しても `IMO081` または `86e8e5` を壊す**場合は **不採用寄り**。
- 分岐:
  - **16B だけ改善** → 近傍ロジックを主軸に、ゲート微調整と false positive 抑制へ。
  - **16C だけ改善** → 制約抽出の網羅性・誤検出抑制を詰める。
  - **両方不発** → `final_auditor` 依存を見直し、`v14B` を維持しつつ別の候補比較設計へ。
  - **両方改善** → **守る4問を壊しにくい方**を優先。同点なら低リスクの **16B** を既定主線とし、16C は追加改善が明確なときのみ昇格。

## 再生成

- `My_Notebook/build_version16bc_notebooks.py` を実行すると、提出・eval の 4 ファイルを **Version16 から再生成**する。
