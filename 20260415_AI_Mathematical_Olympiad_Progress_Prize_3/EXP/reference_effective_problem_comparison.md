# reference 10問 + 有効6問 比較メモ

## 目的

- `hard50` 全体の総点ではなく、`reference` と **Public に効きやすいと考える問題だけ** で各ローカル版を比較する。
- 次の比較軸を明確にする。
  - `v4` の強みを壊していないか
  - `v14` 系の安定化が `reference` / 有効問題にどう効いたか
  - `v14D` の結果を踏まえて、どこを残し何を捨てるか

## 前提

- `reference` は公式作成の 10 問であり、最近の観察では **Public と相関している可能性が高い**。
- `hard50` は out-of-domain かつ問題文・ラベル品質の懸念を含むため、**総点そのものは提出候補の序列決めに使いすぎない**。
- そのため `hard50` からは、`reference` に近い性質を持ち、かつ `v4` との比較に使いやすい **有効6問** だけを抜き出して使う。

## 有効問題の定義

以下を満たす問題を「有効問題」として扱う。

1. `v4` の勝ち筋を守れているか、または `v4` と後続版の差分比較に向いている。
2. 数学的には、最終 modulo、case 漏れ、二重カウント、境界値、候補比較の質で差が出やすい。
3. 1 回の重い探索より、baseline の安定性や最終選択の質で差が出やすい。
4. `0` 落ちや明らかな実装破綻ではなく、比較可能な run になっている。

## 有効6問と、その問題が有効な理由

| 問題ID | 位置づけ | 有効な理由 |
|---|---|---|
| `IMO081` | 守る問題 | `v4`, `v14`, `v14B`, `v14C` が正解。`v12` 系や `v13` は落としており、**baseline を壊していないか** が見やすい。 |
| `86e8e5` | 守る問題 / reference 相関の中心 | `v4`, `v14`, `v14B` は hard50 側で正解している一方、reference 側では `v4` と `v14B` が共通でここを落としている。**Public 相関仮説の中心に置くべき問題**。 |
| `N00490` | 守る問題 | `v4`, `v11B`, `v13`, `v14B`, `v14C` が正解。`v14` は `66` で落としており、**v14 系の最終選択の質**を見るのに向く。 |
| `N02457` | 守る問題 | `v4` が取れていて、`v11B` と `v14C` は落としている。**分岐追加で既存正解を壊していないか** の監視に向く。 |
| `N00559` | 回収を狙う問題 | `v4`, `v11`, `v12B`, `v13`, `v14`, `v14B`, `v14C` がすべて `2000` で 1 ずれ。`v11B` だけが `1999` を当てている。**candidate verifier / 最終検算で回収できる可能性が高い**。 |
| `N03976` | 回収を狙う問題 | `v9`, `v11B`, `v12B`, `v14`, `v14C` が回収。`v4` と `v14B` は `7` で落としている。**複数設計で回収実績があり、再現性ある改善候補**。 |

## ローカル版の集計

| version | reference | reference_miss | effective6 | effective6_miss |
|---|---:|---|---:|---|
| `v4` | `9/10` | `86e8e5` | `4/6` | `N00559`, `N03976` |
| `v9` | `8/10` | `86e8e5`, `dd7f5e` | `2/6` | `IMO081`, `86e8e5`, `N00490`, `N00559` |
| `v11` | `6/10` | `424e18`, `641659`, `86e8e5`, `dd7f5e` | `2/6` | `86e8e5`, `N00490`, `N00559`, `N03976` |
| `v11B` | `8/10` | `86e8e5`, `a295e9` | `5/6` | `N02457` |
| `v12` | `6/10` | `0e644e`, `641659`, `86e8e5`, `dd7f5e` | `1/6` | `IMO081`, `86e8e5`, `N00490`, `N00559`, `N03976` |
| `v12B` | `5/10` | `0e644e`, `424e18`, `641659`, `86e8e5`, `dd7f5e` | `2/6` | `IMO081`, `86e8e5`, `N00490`, `N00559` |
| `v13` | `9/10` | `86e8e5` | `1/6` | `IMO081`, `86e8e5`, `N00559`, `N02457`, `N03976` |
| `v14` | `9/10` | `dd7f5e` | `4/6` | `N00490`, `N00559` |
| `v14B` | `9/10` | `86e8e5` | `4/6` | `N00559`, `N03976` |
| `v14C` | `9/10` | `86e8e5` | `3/6` | `86e8e5`, `N00559`, `N02457` |
| `v14D` | `10/10` | `-` | `4/6` | `N00490`, `N00559` |
| `v16` | `8/10` | `86e8e5`, `dd7f5e` | `3/6` | `IMO081`, `86e8e5`, `N00559` |
| `v16B` | `10/10` | `-` | `3/6` | `86e8e5`, `N00490`, `N00559` |
| `v16C` | `9/10` | `86e8e5` | `2/6` | `IMO081`, `86e8e5`, `N00490`, `N00559` |
| `v16D` | `9/10` | `86e8e5` | `5/6` | `N03976` |
| `v17` | `10/10` | `-` | `3/6` | `86e8e5`, `N00559`, `N03976` |
| `v17DD*` | `1/10` | `0e644e`, `26de63`, `424e18`, `42d360`, `641659`, `86e8e5`, `9c1c5f`, `a295e9`, `dd7f5e` | `1/6` | `IMO081`, `86e8e5`, `N00490`, `N00559`, `N03976` |
| `v18A` | `9/10` | `86e8e5` | `2/6` | `86e8e5`, `N00490`, `N00559`, `N03976` |
| `v4-n00559-offbyone-VA` | `8/10` | `86e8e5`, `a295e9` | `2/6` | `86e8e5`, `N00490`, `N00559`, `N02457` |
| `v4-n00559-offbyone-VB` | `8/10` | `86e8e5`, `a295e9` | `4/6` | `N00490`, `N00559` |

## バージョン毎の「正解までの経路」

ここでは、`reference` の正解10問と有効6問の正解分について、

- `select_answer` で素直に決まったか
- `heavy_solver` / `heavy_review` が発火したか
- `parallel_review` や `arbitration` が絡んだか
- `verifier` / `rescue` / fallback が効いたか

を要約する。

### `v4`

- `reference` 正解 9 問: **すべて `select_answer`**
- 有効6問 正解 4 問: **すべて `select_answer`**
- `heavy_solver`, `heavy_review`, `parallel_review`, `arbitration`, `rescue` は **すべて 0**
- 読み:
  - **最も素直な baseline で勝っている版**
  - Public が強い理由も、複雑分岐ではなく **baseline の安定性** にあると考えやすい

### `v9`

- `reference` 正解 8 問:
  - `heavy_review_accept_answer`: 4
  - `heavy_review_accept_candidate`: 3
  - `heavy_solver_rejected_fallback_screening`: 1
- 有効6問 正解 2 問:
  - `heavy_solver_rejected_fallback_screening`: 1
  - `heavy_review_accept_candidate`: 1
- `heavy_solver_triggered=8/8`, `heavy_review_triggered=8/8`（reference 正解分）
- 読み:
  - **正解が heavy 依存**
  - 「何かが発火して取れた」問題はあるが、Public との整合では重すぎる

### `v11`

- `reference` 正解 6 問、有効6問 正解 2 問
- `heavy_solver` / `heavy_review` は一部で発火しているが、集計上の決定経路は薄い
- 読み:
  - heavy は動くが、**勝ち筋として整理されていない**
  - 複雑化の割に回収が少ない

### `v11B`

- `reference` 正解 8 問:
  - `reviewed`: 5
  - `arbitration`: 3
- 有効6問 正解 5 問:
  - `arbitration`: 3
  - `select_answer`: 1
  - `reviewed`: 1
- `heavy_solver_triggered=7/8`, `heavy_review_triggered=7/8`, `parallel_review_triggered=7/8`, `arbitration_triggered=3/8`
- 読み:
  - **もっとも「分岐が働いて取れている」版**
  - 特に有効6問では **`heavy_only_candidate` 由来の arbitration** が多い
  - ただし Public は 29 なので、**回収力はあっても期待値が高いとは限らない**

### `v12`

- `reference` 正解 6 問、有効6問 正解 1 問
- `heavy_solver`, `heavy_review`, `parallel_review` は正解分でも多く発火
- 有効6問の唯一の正解は `verifier_screening_uncertain_fallback`
- 読み:
  - verifier / review 系は動いているが、**防御的すぎて recall を削っている**

### `v12B`

- `reference` 正解 5 問、有効6問 正解 2 問
- `heavy_solver`, `heavy_review`, `parallel_review` は引き続き多い
- 一部で `verifier_screening_uncertain_fallback` が見える
- 読み:
  - rescue を足しても、**「何が発火したか」は増えたが、正解数は戻り切っていない**

### `v13`

- `reference` 正解 9 問、有効6問 正解 1 問
- 正解分では `heavy_solver` / `heavy_review` / `arbitration` / `rescue` は **0**
- 読み:
  - entry 性能は悪くなかったが、**後半破綻で比較以前に失格**

### `v14`

- `reference` 正解 9 問、有効6問 正解 4 問
- 正解分では `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- 読み:
  - **baseline-first で安定に取る版**
  - `v4` に近い勝ち方だが、reference の落とし方は `dd7f5e`

### `v14B`

- `reference` 正解 9 問、有効6問 正解 4 問
- 正解分では `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- 読み:
  - **`v14` と同じく baseline-first**
  - そのうえで `reference` の落とし方が `v4` と同じ `86e8e5`
  - **「発火して勝つ」より「素直に当てる」寄りの v14 系代表**

### `v14C`

- `reference` 正解 9 問，有効6問 正解 3 問
- 正解分では集計上 `heavy` / `arbitration` / `rescue` は **0**
- 読み:
  - 少なくとも CSV 集計上は baseline-first
  - ただし別ログでは `Heavy candidate` が出ており、**観測系の不整合がある**
  - この版だけは、CSV の経路集計をそのまま信用しない方がよい

### `v14D`

- `reference` 正解 10 問，有効6問 正解 4 問
- `reference` では `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- 有効6問 正解 4 問のうち:
  - `IMO081`: `heavy_solver=True`
  - `86e8e5`, `N02457`, `N03976`: **baseline-first**
- 読み:
  - **`reference 10/10` を達成した初の版**で、sanity check としては最良
  - 一方で **`N00490` を heavy ありでも落とし、`N00559` も回収できていない**
  - **gate は動くが、heavy の最終回収力はまだ弱い**

### `v16`

- `reference` 正解 8 問，有効6問 正解 3 問
- 集計上 `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- ただしログ上は **`final_auditor` が `86e8e5` で `tight_race` 発火**、一方 **`N00559` では StageB 不発**
- 読み:
  - **安定性は合格**（`60/60` 完走、`prediction=0` なし）
  - しかし **`IMO081` と `86e8e5` を落としており、守る問題を壊している**
  - **`final_auditor` の方向性は妥当でも、今回の gate / 判定品質では改善に届いていない**

### `v16B`

- `reference` 正解 10 問，有効6問 正解 3 問
- 集計上 `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- ログ上 **`V16B neighbor_tiebreak` の採択変更は 0 件**。主な理由は **`skipped_python_errors`** と **`skipped_gate`**
- 読み:
  - **`reference 10/10` は達成**し、`v16` 比では `+3` 点（`36/60 -> 39/60`）
  - ただし **有効6問は `3/6` のまま**で、`IMO081` を守り直した代わりに **`N00490` を失った**
  - **`N00559` では heavy が `1999` を出しても verifier が baseline `2000` を維持し、近傍 deterministic も不発**
  - **`86e8e5` も `reference` では正解だが `hard50` では誤答**で、順序依存の不安定さがまだ大きい
  - したがって **`v14B` と同点総合でも、計画の主目的である deterministic candidate comparison の有効化は未確認**

### `v16C`

- `reference` 正解 9 問，有効6問 正解 2 問
- 集計上 `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- ログ上 **`V16C constraint_rerank` / `constraint_audit_skip` の有効発火は確認できず**、`neighbor_tiebreak` も **採択変更 0 件**
- 読み:
  - **`v16B` から明確に悪化**（`39/60 -> 35/60`、`reference 10/10 -> 9/10`、`effective6 3/6 -> 2/6`）
  - **`IMO081` を再度壊し、`86e8e5` は reference 側でも崩れた**
  - **`N00559` は heavy が `1999` を出しても baseline `2000` 維持**で、16B と同じく回収できていない
  - 現時点では **constraint rerank の利益より false positive の方が大きい**とみなすのが妥当

### `v16D`

- `reference` 正解 9 問，有効6問 正解 5 問
- dataset summary 上は `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- ただし生ログでは **`N00490` / `N00559` で `V16d heavy gate: triggered=True` と `Heavy candidate:`** が見えており、**集計列は heavy を取り切れていない可能性**がある
- 読み:
  - **総点は `39/60` で `v14B` / `v16B` と同点**
  - しかし **有効6問は `5/6`** で、**`IMO081` / `86e8e5` / `N00490` / `N02457` を守りつつ `N00559=1999` を回収**
  - **`N03976` を `7` で落とした**ため、完全上位互換ではない
  - それでも **`N00559` の 1 ずれ回収に成功した初の未提出版**であり、現時点では **`v14B` と並ぶ最有力候補**

### `v17`

- `reference` 正解 10 問，有効6問 正解 3 問
- dataset summary 上は `heavy_solver` / `heavy_review` / `parallel_review` / `arbitration` / `rescue` は **0**
- ただし生ログでは **`N00490` で `V16d heavy gate: triggered=True` → `Heavy candidate: 68` → verifier kept baseline `69`** が見えており、**CSV 集計だけでは重い経路の実態を取り切れていない**
- 読み:
  - **合計 `41/60` は現時点で最良**で、`reference 10/10` も達成している
  - ただし **有効6問は `3/6`** に留まり、**守る4問は `3/4`、回収2問は `0/2`**
  - **`N00490` は守れたが、heavy 改善というより baseline `69` を verifier が維持した形**
  - **`N00559` は planner が 2 回とも空応答で、`1999` を押し上げられず `2000` のまま**
  - **`N03976` は planner の `candidate_list=[7]` が sign bonus と合わさって誤答 `7` を補強**
  - したがって **広い分布での local 合計は強いが、Private 向け代表問題ではまだ弱点が残る**

### `v18A`

- `reference` 正解 9 問，有効6問 正解 2 問
- **`solve_problem failed` は 0 件**で、`17DD` の `raw_output_buffer` 破綻を除いた repaired run として比較可能
- ログ上は **`V17 stage1 light parallel fallback` が 13 件**, **`planner raw snippet` は 2 件**, **`custom_check summary` は 1 件**
- 読み:
  - **`17CC + Stage1 軽量並列のみ`** の純粋比較としては成立した
  - **`reference 9/10`** で、落としたのは **`86e8e5` のみ**
  - 有効6問は **`IMO081` / `N02457` の 2 問のみ正解**で、**`N00490` / `N00559` / `N03976`** は改善しなかった
  - **`17CC (13/16)` より悪く、parallel だけでは回収力は上がっていない**
  - したがって次の主眼は **`18B` / `18D`** であり、`18A` は **「並列化だけでは足りない」ことを示した有効 run** と位置づける

### `v4-n03976-guard`

- `reference` 正解 9 問，有効6問 正解 2 問
- **`solve_problem failed` は 0 件**で、runtime 破綻なし
- 読み:
  - **guard 対象の `N03976` は `7` のままで未回収**
  - 有効6問は **`86e8e5` / `N02457` の 2 問のみ正解**で、**`IMO081` / `N00490` / `N00559` / `N03976`** を落とした
  - `reference 9/10` も落としたのは **`86e8e5`** だけで、**reference と hard50 で `86e8e5` の挙動が逆転**している
  - したがってこれは **`N03976` guard 成功版ではなく、`86e8e5` hard50 側の回収と引き換えに `IMO081` を壊した run** と解釈するのが妥当
  - 次に同系統を試すなら、**`N03976` 専用ガードを `IMO081` / `N00490` 非干渉条件で隔離**しないと、主線比較としてはノイズが大きい

### `v4-n00559-offbyone`

- `reference` 正解 9 問，有効6問 正解 5 問
- **`solve_problem failed` は 0 件**で、runtime 破綻なし
- 読み:
  - **guard / off-by-one 対象の `N00559` は `2000` のままで未回収**
  - それでも有効6問は **`IMO081` / `86e8e5` / `N00490` / `N02457` / `N03976`** の 5 問を正解し、**唯一 `N00559` だけ落とした**
  - `reference 9/10` も落としたのは **`86e8e5`** だけで、`dd7f5e` は維持している
  - したがってこれは **`N00559` 単体改善版としては未達**だが、**代表6問バランスの観点では `v4` 系アブレーションで最も強い部類**と解釈するのが妥当
  - 次に同系統を試すなら、**`N00559` だけを詰めつつ `86e8e5` reference 側の不安定さを抑える**設計に寄せるべきである

### `v4-n00559-offbyone-VA`

- `reference` 正解 8 問，有効6問 正解 2 問
- **`solve_problem failed` は 0 件**で、runtime 破綻なし
- 追加した **`Off-by-one targeted bonus (vA)` の発火ログは確認できなかった**
- 読み:
  - **狙いの `N00559` は `2000` のままで未回収**
  - `reference` では **`86e8e5` に加えて `a295e9` も崩した**
  - 有効6問は **`IMO081` / `N03976` の 2 問のみ正解**で、**`86e8e5` / `N00490` / `N00559` / `N02457`** を落とした
  - とくに **`v4-n00559-offbyone (5/6)` から `2/6` へ大幅悪化**しており、**狭帯 off-by-one 強化は今回の条件では有効に刺さらず、副作用だけが目立った** と読むのが妥当
  - したがって **Variant A は第2提出候補から外し、残る判断は Variant B と `v14B` の比較に寄せる** のがよい

### `v4-n00559-offbyone-VB`

- `reference` 正解 8 問，有効6問 正解 4 問
- **`solve_problem failed` は 0 件**で、runtime 破綻なし
- 読み:
  - **狙いの `86e8e5` は hard50 側では守れた**が、**reference 側では `1554` のまま不正解**で、same-problem drift の安定化は未達
  - `reference` では **`86e8e5` に加えて `a295e9` も崩した**
  - 有効6問は **`IMO081` / `86e8e5` / `N02457` / `N03976`** を正解し、**`N00490` / `N00559`** を落とした
  - したがって **`VA (2/6)` よりは改善**したが、**`v4-n00559-offbyone (5/6)` からは 1 段落ちる**。`N00559` も未回収のままで、提出候補としては本体超えに届いていない
  - このため **Variant B も第2提出候補へは昇格させず、提出 2 本は `v4` と `v14B` を優先**するのがよい

## reference 10問の個別結果

記号:

- `OK`: 正解
- `NG`: 不正解

表の値は `結果 予測値`。

| problem_id | gold | `v4` | `v4-n03976-guard` | `v4-n00559-offbyone` | `v4-n00559-offbyone-VA` | `v4-n00559-offbyone-VB` | `v9` | `v11` | `v11B` | `v12` | `v12B` | `v13` | `v14` | `v14B` | `v14C` | `v14D` | `v16D` | `v17` |
|---|---:|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `0e644e` | `336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `NG 0` | `NG 0` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` | `OK 336` |
| `26de63` | `32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` | `OK 32951` |
| `424e18` | `21818` | `OK 21818` | `OK 21818` | `OK 21818` | `OK 21818` | `OK 21818` | `OK 21818` | `NG 0` | `OK 21818` | `OK 21818` | `NG 62140` | `OK 21818` | `OK 21818` | `OK 21818` | `OK 21818` | `OK 21818` | `OK 21818` | `OK 21818` |
| `42d360` | `32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` | `OK 32193` |
| `641659` | `57447` | `OK 57447` | `OK 57447` | `OK 57447` | `OK 57447` | `OK 57447` | `OK 57447` | `NG 0` | `OK 57447` | `NG 0` | `NG 0` | `OK 57447` | `OK 57447` | `OK 57447` | `OK 57447` | `OK 57447` | `OK 57447` | `OK 57447` |
| `86e8e5` | `8687` | `NG 1614` | `NG 98449` | `NG 96985` | `NG 63741` | `NG 1554` | `NG 0` | `NG 0` | `NG 41754` | `NG 0` | `NG 0` | `NG 13657` | `OK 8687` | `NG 1145` | `NG 23` | `OK 8687` | `NG 54680` | `OK 8687` |
| `92ba6a` | `50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` | `OK 50` |
| `9c1c5f` | `580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` | `OK 580` |
| `a295e9` | `520` | `OK 520` | `OK 520` | `OK 520` | `NG 706` | `NG 706` | `OK 520` | `OK 520` | `NG 706` | `OK 520` | `OK 520` | `OK 520` | `OK 520` | `OK 520` | `OK 520` | `OK 520` | `OK 520` | `OK 520` |
| `dd7f5e` | `160` | `OK 160` | `OK 160` | `OK 160` | `OK 160` | `OK 160` | `NG 44` | `NG 88` | `OK 160` | `NG 0` | `NG 0` | `OK 160` | `NG 44` | `OK 160` | `OK 160` | `OK 160` | `OK 160` | `OK 160` |

## 有効6問の個別結果

表の値は `結果 予測値`。

| problem_id | gold | `v4` | `v4-n03976-guard` | `v4-n00559-offbyone` | `v4-n00559-offbyone-VA` | `v4-n00559-offbyone-VB` | `v9` | `v11` | `v11B` | `v12` | `v12B` | `v13` | `v14` | `v14B` | `v14C` | `v14D` | `v16D` | `v17` |
|---|---:|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `IMO081` | `315` | `OK 315` | `NG 27` | `OK 315` | `OK 315` | `OK 315` | `NG 0` | `OK 315` | `OK 315` | `NG 108` | `NG 975` | `NG 975` | `OK 315` | `OK 315` | `OK 315` | `OK 315` | `OK 315` | `OK 315` |
| `86e8e5` | `8687` | `OK 8687` | `OK 8687` | `OK 8687` | `NG 13657` | `OK 8687` | `NG 0` | `NG 0` | `OK 8687` | `NG 0` | `NG 0` | `NG 5534` | `OK 8687` | `OK 8687` | `NG 41754` | `OK 8687` | `OK 8687` | `NG 23` |
| `N00490` | `69` | `OK 69` | `NG 66` | `OK 69` | `NG 66` | `NG 66` | `NG 0` | `NG 61` | `OK 69` | `NG 0` | `NG 0` | `OK 69` | `NG 66` | `OK 69` | `OK 69` | `NG 66` | `OK 69` | `OK 69` |
| `N02457` | `15` | `OK 15` | `OK 15` | `OK 15` | `NG 24` | `OK 15` | `OK 15` | `OK 15` | `NG 24` | `OK 15` | `OK 15` | `NG 0` | `OK 15` | `OK 15` | `NG 24` | `OK 15` | `OK 15` | `OK 15` |
| `N00559` | `1999` | `NG 2000` | `NG 2000` | `NG 2000` | `NG 2000` | `NG 2000` | `NG 0` | `NG 2000` | `OK 1999` | `NG 0` | `NG 2000` | `NG 2000` | `NG 2000` | `NG 2000` | `NG 2000` | `NG 2000` | `OK 1999` | `NG 2000` |
| `N03976` | `99` | `NG 7` | `NG 7` | `OK 99` | `OK 99` | `OK 99` | `OK 99` | `NG 7` | `OK 99` | `NG 7` | `OK 99` | `NG 0` | `OK 99` | `NG 7` | `OK 99` | `OK 99` | `NG 7` | `NG 7` |

## ここから読めること

1. `reference` だけで見ると、`v14D` は **`10/10`** で単独トップ。  
   ただし、**本番提出は Public 29** だったため、**reference 単体だけで提出本命を決めるのは危険**であり、有効6問と併読する必要がある。

2. `reference` の **どの1問を落としたか** は、`9/10` 帯の比較では依然重要。
   - `v4`, `v13`, `v14B`, `v14C` は `86e8e5`
   - `v14` は `dd7f5e`
   - `v14D` は **両方取れている**
   この違いから、reference 相関を重く見るなら **`v14D` は sanity check 最強**だが、**Public 相関の質感**ではなお `v14B` と比較が必要。

3. 有効6問で見ると、`v16D` と `v4-n00559-offbyone` は `5/6`、`v4`, `v14`, `v14B`, `v14D`, `v4-n00559-offbyone-VB` は `4/6` で並び、`v17` は `3/6`、`v4-n03976-guard` と `v18A` と `v4-n00559-offbyone-VA` は `2/6` だった。
   - `v14` は `N03976` を取るが `N00490` を落とす
   - `v14B` は `N00490` を守るが `N03976` を落とす
   - `v14D` は **`N03976` を回収したが `N00490` を落とす** ため、**件数は同じでも `v14B` の守り方をそのまま継承したわけではない**
   - `v16D` は **`N00559` を回収**できたが `N03976` を落とした
  - `v4-n00559-offbyone` は **`N00559` は回収できていない**一方、**`IMO081` / `86e8e5` / `N00490` / `N02457` / `N03976` をすべて維持または回収**した
  - `v4-n00559-offbyone-VA` は **`N00559` を回収できないまま `86e8e5` / `N00490` / `N02457` まで崩し**、`5/6 -> 2/6` の明確な悪化になった
  - `v4-n00559-offbyone-VB` は **hard50 側 `86e8e5` を守りつつ `4/6` まで戻した**が、**`N00490` を落とし、`N00559` も未回収**で、本体 `5/6` には届かなかった
   - `v17` は **`reference 10/10` と full 合計 `41/60`** の見た目に反して、**hard50 側 `86e8e5` / `N00559` / `N03976` を落とした**
  - `v4-n03976-guard` は **guard 対象の `N03976` を回収できず**、代わりに **`86e8e5` を拾って `IMO081` を失った**
   - `v17DD*` は **`1/6` / `1/10`** だが、これは **設計の純粋悪化というより `raw_output_buffer` の `NameError` を含む失敗 run** であり、`17CC` と横並び比較してはいけない
   - `v18A` は **`2/6`** で、**`IMO081` / `N02457` は守れたが、`N00490` / `N00559` / `N03976` を改善できなかった**
   - `N00559` は依然として未回収
   - さらに **本番 Public は 29** だったため、**`reference 10/10` + 有効6問 `4/6` でも提出期待値は十分でない** と分かる

4. `v11B` は有効6問だけ見れば `5/6` と最良だが、`reference` は `8/10` で Public も `29`。  
   したがって **有効問題だけの総点最大化を狙うと Public の期待値を落としうる**。

5. `v12` / `v12B` は `reference` も有効6問も崩しており、`verifier` / `rescue` 強化だけでは改善になっていない。

6. `v16` は **`final_auditor` を入れても `reference 8/10`, 有効6問 `3/6`** に留まった。  
   特に **`N00559` 型の改善を狙った版なのに `N00559` で StageB が発火していない**ため、**文言強化だけでは足りず、発火条件または採択ロジックの再設計が必要**である。

7. **経路の観点では、Public に強い版ほど「複雑な分岐で勝つ」より「baseline-first で素直に当てる」比率が高い。**
   - `v4`, `v14`, `v14B` はこの型
   - `v9`, `v11B`, `v12`, `v12B` は heavy / review / arbitration 依存が強い

8. `v14D` はこの中間にいる。
   - `reference` では **baseline-first で 10/10**
   - 有効6問では **`IMO081` で heavy を使って守れた** 一方、`N00490` / `N00559` では **heavy を入れても回収できていない**
   - 本番でも **Public 29** に留まったため、**gate の観測には成功したが、提出価値のある heavy 回収ロジックにはまだ届いていない**

9. `v16` は **`v14D` からさらに「監査で直す」方向へ寄せた**が、現状の結果は **`v14B` / `v14D` より弱い**。  
   したがって、次に見るべきなのは **`final_auditor` の文言そのもの**よりも、**どの問題で StageB を開くべきか** と **監査結果をどう採択するか** である。

10. `v17` は **full 合計 `41/60` で最良**だが、**有効6問は `3/6`** で、`v14B` / `v14D` / `v16D` より弱い。  
   したがって、**広い local 合計だけでは Private 向け提出候補を選べない**ことがさらに明確になった。`v17` 系は **総点最大化版**ではなく、**`N00559` / `N03976` で planner と scoring がどこで失敗したかを診断する版**として扱うのが妥当である。

11. `v17DD*` は **`17CC` の次段アブレーション候補**として設計されたが、実 run では **`solve_problem failed: NameError("name 'raw_output_buffer' is not defined")`** が `IMO081` / `N00490` / `86e8e5` / `dd7f5e` など複数の重要問題で混入した。  
   そのため、この結果から **Stage1 軽量並列や prompt 縮約が数学的に悪い** とまでは結論できない。まず **builder 修正後に再 short-eval** し、`17CC` との比較をやり直す必要がある。

12. `v18A` は **`17DD` の実装破綻を除いた repaired run** としては有効だったが、**`17CC` の `13/16` を超えられず `11/16`** に留まった。  
   したがって **Stage1 軽量並列そのものは「壊れていない」ことは確認できたが、単独では guard / recovery の改善策になっていない**。Version18 系の優先順位は **`18A` 再修理確認済み → `18B` / `18D` を本命比較 → `18C` は必要時** が妥当である。

注: `v17DD*` は **実装破綻を含む run** を示す。

## 有効6問ごとの「各版がどの経路で正解したか」

記法:

- `baseline_only`: heavy / review / arbitration / rescue を使わず baseline で正解
- `select_answer`: screening の候補選択でそのまま正解
- `reviewed`: reviewer 採用で正解
- `arbitration`: screening 候補と heavy 候補の比較採用で正解
- `logged_path_blank`: CSV 上の `final_decision_source` は空だが、各種発火フラグは立っている

### `IMO081`

| version | 結果 | 経路 |
|---|---|---|
| `v4` | 正解 | `select_answer` |
| `v11` | 正解 | `logged_path_blank`、`heavy_solver` + `heavy_review` 発火 |
| `v11B` | 正解 | `arbitration`、`arb=heavy_only_candidate`、`heavy_solver` + `heavy_review` + `parallel_review` + `arbitration` |
| `v14` | 正解 | `baseline_only` |
| `v14B` | 正解 | `baseline_only` |
| `v14C` | 正解 | `baseline_only` |
| `v14D` | 正解 | `logged_path_blank`、`heavy_solver` 発火 |
| `v17` | 正解 | `logged_path_blank`、`heavy_solver` 発火後に verifier が baseline `69` を維持 |

読み:

- `v4` / `v14` / `v14B` / `v14C` は **baseline で素直に取っている**
- `v11B` は **heavy 側候補を arbitration で採用して回収**
- `v14D` は **heavy を開いても守れているが、ここは baseline で取れてほしい問題**
- この問題は、**baseline を壊していないか** の監視に最も向く

### `86e8e5`

| version | 結果 | 経路 |
|---|---|---|
| `v4` | 正解 | `select_answer` |
| `v11B` | 正解 | `arbitration`、`arb=heavy_only_candidate`、`heavy_solver` + `heavy_review` + `parallel_review` + `arbitration` |
| `v14` | 正解 | `baseline_only` |
| `v14B` | 正解 | `baseline_only` |
| `v14D` | 正解 | `baseline_only`（`v14d_gate=True` だが skip） |

読み:

- `v4`, `v14`, `v14B` は **本体 reasoning だけで取っている**
- `v11B` は **heavy 候補比較で回収**
- reference でも `v4` と `v14B` がここを共通で落としているため、**Public 相関の中心問題**として使いやすい

### `N00490`

| version | 結果 | 経路 |
|---|---|---|
| `v4` | 正解 | `select_answer` |
| `v11B` | 正解 | `arbitration`、`arb=heavy_only_candidate`、`heavy_solver` + `heavy_review` + `parallel_review` + `arbitration` |
| `v13` | 正解 | `baseline_only` |
| `v14B` | 正解 | `baseline_only` |
| `v14C` | 正解 | `baseline_only` |
| `v14D` | 不正解 | `logged_path_blank`、`heavy_solver` 発火 |

読み:

- `v14` はここを `66` で落としており、`v14B` は baseline で守れている
- `v14D` も **heavy を使ってなお `66`** で落としているため、**gate 追加だけでは最終候補の質は改善していない**
- `v17` は **heavy 候補 `68` を verifier が退けて baseline `69` を維持**できており、この問題では **planner/scoring の追加が悪化要因にはなっていない**
- したがってこの問題は、**v14 系で最終選択の質が改善したか** を見るのに向く

### `N02457`

| version | 結果 | 経路 |
|---|---|---|
| `v4` | 正解 | `select_answer` |
| `v9` | 正解 | `heavy_solver_rejected_fallback_screening`、`heavy_solver` + `heavy_review` 発火 |
| `v11` | 正解 | `baseline_only` |
| `v12` | 正解 | `logged_path_blank`、`verifier=verifier_screening_uncertain_fallback`、`heavy_solver` + `heavy_review` + `parallel_review` |
| `v12B` | 正解 | `logged_path_blank`、`verifier=verifier_screening_uncertain_fallback`、`heavy_solver` + `heavy_review` + `parallel_review` |
| `v14` | 正解 | `baseline_only` |
| `v14B` | 正解 | `baseline_only` |
| `v14D` | 正解 | `baseline_only` |

読み:

- `v4`, `v14`, `v14B` は **baseline で守れている**
- `v12` / `v12B` は **verifier uncertain fallback 経由で正解**
- ここを落とす版は、**分岐追加が既存正解を壊している** 可能性が高い

### `N00559`

| version | 結果 | 経路 |
|---|---|---|
| `v11B` | 正解 | `select_answer`、`heavy_solver` + `heavy_review` + `parallel_review` 発火 |
| `v14D` | 不正解 | `logged_path_blank`、`heavy_solver` 発火 |
| `v16D` | 正解 | `logged_path_blank`、`heavy_solver` 発火後に `1999` 採択 |
| `v17` | 不正解 | `baseline_only` に近い。planner 空応答で fallback 不発、`2000` 維持 |

読み:

- 現在、この問題をきれいに取れているのは **`v11B` と `v16D`**
- `v4`, `v11`, `v12B`, `v13`, `v14`, `v14B`, `v14C`, `v14D`, `v17` はすべて `2000` で **1 ずれ**
- 数学的には **候補生成ではなく最終検算や候補比較で回収できる型** と見てよい

### `N03976`

| version | 結果 | 経路 |
|---|---|---|
| `v9` | 正解 | `heavy_review_accept_candidate`、`heavy_solver` + `heavy_review` 発火 |
| `v11B` | 正解 | `reviewed`、`accept=heavy_review`、`heavy_solver` + `heavy_review` + `parallel_review` |
| `v12B` | 正解 | `logged_path_blank`、`heavy_solver` + `heavy_review` + `parallel_review` |
| `v14` | 正解 | `baseline_only` |
| `v14C` | 正解 | `baseline_only` |
| `v14D` | 正解 | `baseline_only` |
| `v17` | 不正解 | `logged_path_blank`、planner `candidate_list=[7]` が誤答補強 |

読み:

- `v9` / `v11B` / `v12B` は **heavy-review 系で回収**
- `v14` / `v14C` は **baseline だけで回収**
- `v14B` はここを `7` で落としていたが、`v14D` は **baseline で回収**した
- `v17` は **planner candidate が `7` に寄り、誤答補強に回った**ため、**planner の候補提案が常に安全とは限らない**
- ただし、その代わりに **`N00490` を失っている** ため、提出価値としては単純上位互換ではない

## 現時点の戦略判断

1. **提出基準の本線**は引き続き `v4`。
2. **未提出版の最有力 challenger** は、現時点ではなお `v14B`。
3. `v14D` は **`reference 10/10` を達成**し、観測系の整合も改善したため、**診断用アブレーションとしては成功**した。
4. `v16D` は **有効6問 `5/6`** と局所代表問題では最良だったが、**本番 Public 28** で提出期待値へ転写できなかった。
5. `v17` は **full local 合計 `41/60` で最良**だが、**有効6問 `3/6`** と代表問題では強くなく、**広い local 総点だけで主線昇格を決める危険性**を示した。
6. したがって現時点の整理は次。
   - **`v14B`**: `v4` の守り方に近い challenger
   - **`v14D`**: `reference` は最良だが、本番 `29` で heavy の回収価値は未証明
   - **`v16D`**: `N00559` 回収など局所改善は強いが、本番再現は失敗
   - **`v17`**: full 分布の local 合計を見るには有用だが、Private 代表問題の採用判断にはそのまま使えない
   - **`v16`**: `final_auditor` 文言強化の試作版だったが、**`reference 8/10`, 有効6問 `3/6`** で不採用寄り。次候補というより、**監査ロジック再設計のための失敗寄り比較対象**

## Version16 との使い方

- ローカル検証は **`My_Notebook/44-50-let-me-over-cook-8de041-version16-eval.ipynb`**（出力 `version16_eval_outputs/`）。**採否は本メモの `reference` / 有効6問を先に見る**（`EXP_SUMMARY.md` と同順）。

## この比較メモの使い方（Private 向け）

- **最初に見るのは総点ではなく実行健全性**。`60/60` 完走、`prediction=0` なし、後半破綻なしを満たさない版は、この表の比較対象から外す。
- **次に `reference` の総点ではなく落ち方を見る**。`reference 10/10` は強いが、**今回の `v14D` のように Public 29 で止まることがある**ため、`v4` / `v14B` と近い質感で守れているかを重視する。
- **有効6問は `守る4問` と `回収2問` に分けて使う**。`IMO081`, `86e8e5`, `N00490`, `N02457` は **守る問題**、`N00559`, `N03976` は **回収問題**。**守る問題を壊して回収問題を1つ増やしても、Private では期待値が下がりうる**。
- **特に `N00490` は強い監視問題**。`v14D` は `N03976` を回収しても `N00490` を失い、本番 Public 29 に留まったため、**`N00490` を落とす版は原則不採用寄り**とする。
- **heavy / verifier は「発火率」ではなく「回収寄与」で評価する**。`heavy_solver_rate` や `verifier_invoked_rate` が高くても、`switch_to_heavy_rate` / `heavy_helped_rate` が低ければ、Private 向けにはノイズの可能性が高い。
- **最終判断は「安定性 → 守る4問 → 回収2問 → heavy 実効性」**の順で行う。単発のローカル max より、**複数 run で下振れしない版**を優先する。

## 参照元

- `My _submitted_notebook/検証用ノートブック/version4_eval_outputs/20260409_071004/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version9_eval_outputs/20260406_145028/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version11_eval_outputs/20260407_143046/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version11b_eval_outputs/20260407_194044/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version12_eval_outputs/20260408_132956/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version12b_eval_outputs/20260408_151948/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version13_eval_outputs/20260409_203425/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version14_eval_outputs/20260410_043503/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version14b_eval_outputs/20260411_000441/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version14c_eval_outputs/20260410_210814/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version14d_eval_outputs/20260411_101303/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version16d_eval_outputs/20260412_152615/all_per_problem_results.csv`
- `My _submitted_notebook/検証用ノートブック/version17_eval_outputs/20260413_181100/all_per_problem_results.csv`
