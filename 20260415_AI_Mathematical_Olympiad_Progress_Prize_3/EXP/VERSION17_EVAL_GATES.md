# Version17 ローカル検証ゲート（Python 優先・スコアリング採択）

## 目的

- **Version17** は **16D の延長パッチではなく別系統**として、`16D` の heavy gate / off-by-one / narrow `final_auditor` を **ベースに残しつつ**、次を満たすことを合格条件とする。
  - **最終候補の主な根拠を Python 側（候補プール＋制約ボーナス＋任意の狭帯域サンドボックス走査）に寄せる**
  - **LLM の `planner` は JSON 計画のみ**（**提出 `Version17` では `CFG.v17_enable_planner = True` が既定**。`Version17B` / **短期 `17BB` / `17CC`** で切り分け）
  - **`0` は「候補集合が空で `top_answer` も無い」等の既存経路のみ**（`few_answers` / `low_votes` / `UNCERTAIN` を理由にした **自動 `0` 採択経路を新設しない**）

## 評価ノートと出力先

| 版 | eval ノート | 成果物ルート（Kaggle `working` 想定） |
|----|-------------|----------------------------------------|
| 17 | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17-eval.ipynb` | `/kaggle/working/version17_eval_outputs/` |
| 17B | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17b-eval.ipynb` | `/kaggle/working/version17b_eval_outputs/` |
| 17BB（短期専用） | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17BB-short-eval.ipynb` | `/kaggle/working/version17bb_short_eval_outputs/` |
| 17CC（短期提出候補） | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17CC-short-eval.ipynb` | `/kaggle/working/version17cc_short_eval_outputs/` |
| 17DD（短期提出候補） | `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17DD-short-eval.ipynb` | `/kaggle/working/version17dd_short_eval_outputs/` |

## Version17 vs Version17B vs Version17BB（比較観点）

| 観点 | Version17（本線） | Version17B | Version17BB（短期診断） |
|------|---------------------|------------|-------------------------|
| **役割** | フル `60/60` ローカル・提出候補の本線 | planner OFF + **v4 安定寄り**（`temperature=0`, `min_p=0.02`, `attempts=8`, `early_stop=4`）の **対照系** | **reference 10 + 追跡 hard50 のみ**で多回回す **診断**（フル前のゲート） |
| **`planner`** | 既定 **ON**（`build_version17_notebooks.py`） | **OFF 固定**（assert で確認） | 生成物は **既定 OFF**（solve セル先頭の `CFG.v17_enable_planner` を **手で True** にすれば ON 実験可） |
| **runtime guard** | `V17 runtime guard` / `_version17_*` | `V17B runtime guard` ＋ **`v17_enable_planner is False`** | `V17BB short-eval runtime guard`（solve/role は 17 と同じ `_version17_*`） |
| **問題集合** | `reference` + `hard50` 全問 | 同上 | `reference` 全行 + hard50 は **`IMO081` / `N00490` / `N02457` / `86e8e5` / `dd7f5e` / `N00559` / `N03976`** のみ（`build_version17bb_short_eval_notebook.py` 内 `HARD50_FILTER_BLOCK` にハードコード。`dd7f5e` は reference にもあるが hard50 側でも追跡） |
| **合格の見方** | ゲート全体（完走・守る群・reference 等） | **17 と同じ軸**だが **planner 由来の差分が消える**ため、**V17 sandbox / scoring の単体挙動**と **安定性**にフォーカス | **完走は短セット**前提。`prediction=0` 多発なし・**守る群**・`86e8e5`/`dd7f5e` 質感・**V17 ログの意味**を優先し、良い差分だけを 17 / 17B へ戻す |

## Version17CC（短期提出候補）追加方針

- **safe planner**: `template` は **`none` / `neighbor_expand` / `candidate_list` / `custom_check`** のみ許可し、`brute_local` / `step_scan` / `bounded_fullscan` は短期提出候補では無効化。
- **LLM の役割**: 答え当てより **`check_expr` / `candidate_values` 生成**を優先し、Python 側で候補検証に寄せる。
- **スコア補助**: `custom_check` 通過候補の加点に加え、**逆向き確かめ算（近傍 `x±1` 比較）**の一致度を score に反映。単一の式のみで hard reject しない。
- **問題集合**: hard50 は **6 問**（`IMO081` / `N00490` / `N02457` / `86e8e5` / `N00559` / `N03976`）を追跡対象に設定する。`dd7f5e` は **reference 側 bridge 問題**として `run_metadata` / `all_per_problem_results.csv` で明示追跡する。
- **出力集約**: 問題別 `stdout.log` / `attempts.csv` / `votes.csv` は廃止し、`per_problem_diagnostics.jsonl` へ集約。`run_metadata.json` / `final_status.json` / `dataset_summary.csv` / `all_per_problem_results.csv` は維持。

## Version17DD（短期提出候補）追加方針

- **safe planner の役割を固定**: planner は「解法生成」ではなく **candidate validation helper** として運用し、`none` / `candidate_list` / `custom_check` / `neighbor_expand` の安全テンプレのみを使う。
- **短い if-then 規則**: planner prompt は長いテンプレ集を避け、`none > candidate_list > custom_check > neighbor_expand` の優先順位で JSON を返す。
- **JSON 契約の縮約**: `template` / `candidate_values` / `check_expr` を主役にし、`candidate_hint` / `constraints` は prompt 契約から外す。
- **Stage1 限定並列**: planner と独立な `v17_sandbox_band_scan`（`x±1` を含む軽量比較）のみを並列候補とし、retry/fallback/heavy の多重並列は採らない。
- **判定軸**: wall time の短縮より **skip 減少**（`skipped_reason=insufficient_problems_remaining_buffer`）を優先し、guard 問題 `IMO081` / `N00490` / `N02457` を壊さないことを最上位に置く。

## ゲート（この順で確認）

1. **完走**: `60/60`、`stop_reason=null`、**`prediction=0` がローカル診断上「不自然に多発」していない**（16D 同等で **無し**を目標）。
2. **runtime guard**: eval 先頭セルで **`_version17_solve_problem`** / **`_version17_get_role_config`** が通ること。
3. **守る問題群**: `IMO081` / `N00490` / `N02457` を **維持**（`local_lb_inferred_problem_groups.md`・16D ゲートと整合）。
4. **質感確認**: `86e8e5` / `dd7f5e` の挙動が **16D から意図せず壊れていないか**。
5. **回収加点**: `N00559` / `N03976` の改善は **加点**（守る群を壊さないことが前提）。
6. **`reference`**: **16D ライン**（例: `9/10` 前後）を大きく下回らないこと。
7. **Python 実効性（Version17 固有ログ）**:
   - `V17 scoring [...]`（`high_confidence` / `pre_submit_merge` で **pool サイズと pick** が出るか）
   - `V17 sandbox band scan` が **`v17_sandbox_bruteforce_band > 0` のときエラーなく動き、採択に寄与したか**（空回りばかりなら要調整）
   - `v17_enable_planner=True` 実験時は **planner 出力 JSON** が **`template` / `radius` / `local_low` / `local_high`** 契約に沿うか

## 実測結果メモ（2026-04-14 更新）

### Version17 full-eval 初版

- run: `version17_eval_outputs/20260413_181100`
- 結果: **`reference 10/10`, `hard50 31/50`, 合計 `41/60`**
- 完走性: **約 `4h17m38s`**, `stop_reason=null`, `prediction=0` なし
- 代表問題:
  - **守れた**: `IMO081`, `N00490`, `N02457`
  - **落とした**: hard50 側 `86e8e5`, `N00559`, `N03976`
- 重要ログ:
  - `N00490`: **`V16d heavy gate: triggered=True` → `Heavy candidate: 68` → verifier kept baseline `69`**
  - `N00559`: **high-confidence baseline `2000`** の後、planner は **2 回とも空応答**で fallback も不発
  - `N03976`: planner が **`candidate_list=[7]`** を返し、**誤答 `7` を補強**
- 読み:
  - **full local 合計は強い**
  - ただし **守る/回収代表問題では `3/6`** で、**Private 向けの最終候補としてはまだ粗い**

### short-eval と full-eval の差分

- **結論**: **短期ローカル検証と full ローカル検証で、共通に見ている hard50 6 問の正答内容は異なる**
- 比較対象:
  - `17BB planner OFF`: `12/16`
  - `17BB planner ON`: `11/16`
  - `17CC`: `13/16`
  - `17 full`: `41/60` のうち、共通 hard50 6 問で比較

| 版 | 共通 hard50 6 問で正解した問題 | 補足 |
|----|-------------------------------|------|
| `17BB planner OFF` | `IMO081`, `N03976` | planner 無し。`N03976` は取れたが `N00490` / `N00559` / `N02457` を落とした |
| `17BB planner ON` | `IMO081` | planner を入れても hard case 回収へほぼ繋がらなかった |
| `17CC` | `IMO081`, `N00559`, `N02457` | safe planner + `custom_check` が実際に効き、`N00559` を回収 |
| `17 full` | `IMO081`, `N00490`, `N02457` | full 分布では `N00490` を守れた一方、`N00559` / `N03976` を落とした |

### 数学的・Kaggle 的な読み

1. **`N02457` は short / full で比較的一貫して守れている**  
   ここは `Version17` 系の baseline-first + 軽い V17 scoring が壊していない問題と見てよい。

2. **`N00490` は `17CC` short では落ち、`17 full` では守れている**  
   したがって `17CC` の safe planner / reverse-check 系は、少なくともこの問題では **full 本線の baseline 維持力をまだ再現できていない**。

3. **`N00559` は逆に `17CC` short では取れ、`17 full` では落ちている**  
   これは重要で、`17CC` の **`custom_check` ベースの candidate validation** は **`N00559` 型の 1 ずれ修正には効く可能性**がある。一方で full `17` の planner はここで **空応答**になり、改善が発火していない。

4. **`N03976` は `17BB OFF` でのみ取れ、`17CC` と `17 full` はどちらも `7` 系で落ちている**  
   つまり **planner を足したこと**や **candidate scoring を厚くしたこと**が、この問題では少なくとも現 run では改善になっていない。`17 full` では **planner candidate が逆効果**、`17CC` でも未回収だった。

5. **`86e8e5` は short 系も full の hard50 側も未回収**  
   ただし **full `17` の reference 側では正解**している。したがってこの問題は、**問題文差・分布差・時間配分差で揺れやすい**ままで、`reference 10/10` をそのまま hard50 / Public 期待値へ写せないことを再確認する材料である。

6. **実験管理上の含意**  
   - `17 full` は **広い分布の総点確認**には有用
   - `17CC` short は **`N00559` 型の candidate validation 効き**を見るのに有用
   - よって両者は **代替関係ではなく補完関係**として扱うべきで、**short の勝ち筋をそのまま full に移植できているか**を別途確認する必要がある

## Planner JSON 契約（`role == 'planner'`）

モデルは **1 個の JSON オブジェクトのみ**（フェンスなし）。キー:

| キー | 型 | 意味 |
|------|-----|------|
| `template` | 文字列 | `none` / `neighbor_expand` / `brute_local` |
| `radius` | 整数 | `neighbor_expand` 時 `0..6` |
| `local_low` / `local_high` | 整数または null | `brute_local` 時、**幅 ≤ 600**・`[0,99999]` にクリップ |

> 17DD short-eval では safe planner を優先するため、運用上は `none` / `candidate_list` / `custom_check` / `neighbor_expand` を主に使う。`candidate_values` / `check_expr` の実効性を最優先で観測する。

## スコアリング（実装概要）

- 候補プール: **scored_answers 上位**＋ **top / heavy / final** の近傍（`v17_neighbor_radius_default`）＋ **planner 追加**＋ **サンドボックス帯域で通過した整数**。
- スコア: **baseline 重み（票・スコア）** ＋ **parity / sign / modulus ヒントのボーナス** ＋ **top と法一致ボーナス**。
- **高確信早期 return 前**と **最終 `finalize_answer` 直前**の **2 箇所**で `v17_pick_best` を挟み、**より高スコアの整数があれば差し替え**。

## 再生成

- **Version17**: `My_Notebook/build_version17_notebooks.py` → 提出 `44-50-let-me-over-cook-8de041-version17.ipynb` と eval `44-50-let-me-over-cook-8de041-version17-eval.ipynb`（**Version16 基体 → 16D パッチ → V17 パッチ**）。
- **Version17B**: `My_Notebook/build_version17b_notebooks.py` → 提出 `44-50-let-me-over-cook-8de041-version17B.ipynb` と eval `44-50-let-me-over-cook-8de041-version17b-eval.ipynb`（V17 と同一パッチ経路、**CFG だけ 17B 仕様**）。
- **Version17BB（短期のみ）**: `My_Notebook/build_version17bb_short_eval_notebook.py` → eval **`44-50-let-me-over-cook-8de041-version17BB-short-eval.ipynb` のみ**（提出用は増やさない）。hard50 の追跡 id は **`HARD50_FILTER_BLOCK` にハードコード**。
- **Version17CC（短期提出候補）**: `My_Notebook/build_version17cc_short_eval_notebook.py` → eval **`44-50-let-me-over-cook-8de041-version17CC-short-eval.ipynb` のみ**。safe planner / reverse-check scoring / diagnostics 集約を含む。
- **Version17DD（短期提出候補）**: `My_Notebook/build_version17dd_short_eval_notebook.py` → eval **`44-50-let-me-over-cook-8de041-version17DD-short-eval.ipynb` のみ**。safe planner の if-then 規則、JSON 縮約、Stage1 軽量並列（限定）を含む。

## 段階的並列化ロールアウト（設計メモ・実装は段階導入）

フル本番へ一括投入せず、**ログ・時間・守る問題群**を見ながら進める。

### Stage 1

- **baseline solver**・**planner**（ON のとき）・**狭帯域の軽量 Python**（`v17_sandbox_band_scan` 相当）を **同時開始可能なら並列化**する設計を許容する。
- 狙い: **planner の JSON 待ちで全体が止まらない**こと、**時間増を抑える**こと。

### Stage 2

- planner JSON 待ちに依存せず、**top 近傍**と **候補プールの `custom_check`** 等、**候補爆発しにくいテンプレ**から並列化する。
- `brute_local` / `step_scan` / `bounded_fullscan` は **問題別制限ログ**を見てから解放。

### Stage 3

- LLM 由来と Python 由来の候補を **`v17_pick_best` に合流**し、**verdict よりスコア最大**で採択を強める。
- `heavy_solver` / `candidate_verifier` / `final_auditor` は **採否二択より追加候補・スコア補助**へ寄せる（長文化は抑制）。

## 16D ゲートとの関係

- **16D のログ（heavy gate / off_by_one / narrow audit）**は引き続き参照し、**Version17 では上記に加えて `V17` 系ログ**を必須確認とする。
- 詳細は `EXP/VERSION16D_EVAL_GATES.md` を併読すること。

## フェーズ2以降（計画メモ・現状未パッチ）

- **`heavy_solver` / `candidate_verifier` / `final_auditor` の system 文面を JSON-first・Python 実行優先へ全面差し替え**する作業は、**回帰リスク低減のため現状は 16D のまま**とし、ローカル eval で **V17 採択層の効き**を確認してから段階導入する。
