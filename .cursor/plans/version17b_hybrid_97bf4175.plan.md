---
name: version17b hybrid
overview: `Version17` は現在フルローカル実験中とし、次の新規実験軸は `17BB` を短期ローカル検証専用の診断版として多く回す方針に切り替える。`17BB` は v4 の安定寄り要素を部分的に取り込みつつ、短い検証サイクルで planner / Python 探索 / 並列化の効き方を観察し、良い要素だけを後でフル版へ戻す。
todos:
  - id: copy-v17b-builder
    content: "`build_version17_notebooks.py` を基に `build_version17b_notebooks.py` を作り、出力先・guard・関数名を `17B` 用に分岐する"
    status: pending
  - id: set-v17b-cfg
    content: "`Version17B` の CFG を `planner OFF + v4 安定寄り（temperature=0, min_p=0.02, attempts=8, early_stop=4）` に固定する"
    status: pending
  - id: generate-v17b-notebooks
    content: "`Version17B` の submit/eval notebook を再生成できる状態にする"
    status: pending
  - id: document-v17b-gates
    content: "`VERSION17_EVAL_GATES.md` に `17` vs `17B` の比較観点を追記する"
    status: pending
  - id: design-staged-parallel-rollout
    content: "LLM と Python 探索の並列化を Stage 1→2→3 の順で安全に導入する設計を固める"
    status: pending
  - id: design-short-local-eval
    content: "reference + 有力問題だけを見る短期ローカル検証用 17BB notebook / builder の設計を固める"
    status: pending
isProject: false
---

# Version17BB Short-Eval Plan

## 目的
- `Version17` は **フルローカル実験を継続**し、並行する新規実験は **`17BB` を短期ローカル検証専用版**として進める。
- `17BB` では **新規取り組みを一度に本番サイズへ入れず**、短い検証セットを何度も回して、`planner` / Python 探索 / 段階的並列化 / `v4` 安定寄り設定のどれが効くかを切り分ける。
- 目的は、**短期診断で良かった要素だけを後からフル `17` / 将来の `17B` へ戻す**こと。

## 実装方針
- 新規 builder を追加: [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17bb_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17bb_short_eval_notebook.py)
- ベースは [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py) を使い、**短期ローカル検証専用**に次を差し替える。
  - 出力先ファイル名
  - `/kaggle/working/version17bb_short_eval_outputs/`
  - notebook title / runtime guard 表示
  - データセット絞り込み（reference + 有力問題）
- `17BB` の `CFG` は **短期診断で差を見やすい最小差分**に限定する。
  - `planner OFF` 版
  - `planner ON` 版
  - `v4` 安定寄り要素（`temperature=0`, `min_p=0.02`, `attempts=8`, `early_stop=4`）を載せた版
- いきなり 1 本に決めず、**複数の 17BB を短いセットで多く回す前提**にする。

## 段階的並列化の順番
### Stage 1
- **baseline solver** と **planner** と **軽量 Python 探索**を同時開始する。
- ここでいう軽量 Python 探索は、まず [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py) にある **`v17_sandbox_band_scan`** のような狭帯域走査に限定する。
- 狙いは、**planner の JSON 待ちで完全停止しないこと**と、**時間増加を小さく保つこと**。

### Stage 2
- planner の JSON を待たずに、**top_answer 周辺の近傍探索**と **既存 candidate pool の custom_check** を並列で進める。
- ここでは **`neighbor_expand` / `candidate_list` / `custom_check`** のような「候補数を爆発させにくいテンプレ」だけを先に使う。
- `brute_local` / `step_scan` / `bounded_fullscan` は、問題ごとの制限ログを見てから開く。

### Stage 3
- Stage 1, 2 で得た **LLM由来候補** と **Python由来候補** を最後に **`v17_pick_best`** へ合流し、**verdict ではなく score 最大で採択**する。
- `heavy_solver` / `candidate_verifier` / `final_auditor` の役割は、採否2択ではなく **追加候補生成 or score補助**に寄せる。
- いきなり全部同時化せず、各段階で **時間 / ログ / 守る問題群** を見てから次段へ進む。

## 短期ローカル検証の設計
- フル `60/60` の前に、**reference + 有力問題数問**だけを回す短期検証用 notebook を別で持つ。
- 新規候補:
  - [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17bb_short_eval_notebook.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17bb_short_eval_notebook.py)
  - 出力先: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17BB-short-eval.ipynb`
- 短期検証で先に見る集合:
  - `reference` 10問
  - 守る問題群: `IMO081`, `N00490`, `N02457`
  - 橋渡し問題: `86e8e5`, `dd7f5e`
  - 回収問題: `N00559`, `N03976`
- `dd7f5e` は `reference` 側にも含まれるが、**橋渡し問題として明示的に追跡対象に入れる**。

## 短期検証からフル検証を決める基準
- まず短期検証で次を確認する。
  - `prediction=0` が出ていない
  - `planner` / `sandbox` / `custom_check` のログが意味を持っている
  - 守る問題群 `IMO081` / `N00490` / `N02457` を壊していない
  - `86e8e5` / `dd7f5e` の質感が大きく悪化していない
  - `N00559` / `N03976` は加点対象として見る
- そのうえで、次のどちらをフル `60/60` へ進めるか決める。
  - **Version17**: planner ON が実際に候補改善へ寄与しているとき
  - **Version17B**: planner OFF の方が安定し、守る問題群を壊さないとき

## 比較軸
- `Version17`: フルローカル実験中の本線
- `17BB`: 短期ローカルで多く回す診断版
- 同一の判断軸は [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md) を基準にしつつ、短期セット向けに縮約して使う。
- 重点観測:
  - `reference` / `hard50` 合計
  - 守る問題群 `IMO081` / `N00490` / `N02457`
  - `86e8e5` / `dd7f5e` の質感
  - `N00559` / `N03976` の回収
  - `V17 planner ...` 系ログの有無と、planner ON/OFF の安定性差
  - 短期検証での **`V17 scoring detail`** と **テンプレ別の実効性**
  - planner ON/OFF / v4 安定寄り設定での **時間増加** と **正答の増減**

## 重要ファイル
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION17_EVAL_GATES.md)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\hyperparameter-table.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\hyperparameter-table.md)

## 実装メモ
- `v4` はこのリポジトリ上では **全体ベストではなく `temperature=0` 帯の最良**として扱われているため、`17BB` では **sampling / early-stop の安定寄り要素だけを借りる**。
- `high_problem_timeout=900` のような大きい差分は短期検証の初手では入れず、まずは **`temperature / attempts / early_stop / planner`** に差分を絞る。
- `17BB` の役割は **本命版を直接作ることではなく、短期診断で傾向を掴むこと**である。
- したがって、短期検証で良かった差分だけを、後で `Version17` のフルローカル or 将来の `17B` へ戻す。
- **短期ローカル検証用の新規ファイルは `17BB` を含む命名**に固定し、通常の `17` / `17B` フル検証ノートと混同しないようにする。