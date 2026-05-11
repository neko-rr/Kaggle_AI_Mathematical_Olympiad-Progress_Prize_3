# AIMO3 実験サマリー（EXP_SUMMARY）

- **最終更新**: `2026/04/15`（**本番提出 `Version 18` を反映**。提出実体 `44-50-let-me-over-cook-8de041-Version18_n00559-offbyone-onefile.ipynb` は **Public `34/50`** だった。これは直前の short-eval `version4-short-eval-n00559-offbyone-onefile` の **`13/16`** に対し、**`v16D=28`** や **`v17CC=26`** よりは本番転写が良く、**v4 系 narrow 派生は少なくとも有害ではなかった**ことを示す。一方で **`v4=38`** や **`v5=35`** は超えられず、**最上位主線を更新する結果ではない**。したがって **`v4` 優位は維持**しつつ、**`Version 18` は「最近の派生群では上位だが決定打ではない」**と整理する）
- **`Version17DD`（2026-04-14、short-eval 実行結果あり）**: `My_Notebook/build_version17dd_short_eval_notebook.py` を追加し、eval `.../44-50-let-me-over-cook-8de041-version17DD-short-eval.ipynb` を生成。`17CC` からの差分は次の通り。  
  1) **planner 役割の固定**: planner を **candidate validation helper** と明示し、`none > candidate_list > custom_check > neighbor_expand` の短い if-then 規則を追加。  
  2) **JSON 契約の縮約**: `template` / `candidate_values` / `check_expr` を主役にし、`candidate_hint` / `constraints` を prompt 契約から除外。  
  3) **Stage1 限定並列**: planner と独立な `v17_sandbox_band_scan` のみを軽量並列化（`CFG.v17_stage1_light_parallel=True`）。retry/fallback/heavy の多重並列は採らない。  
  4) **判定軸の明確化**: wall time 短縮よりも `skip` 減少（`skipped_reason=insufficient_problems_remaining_buffer`）を優先し、guard 問題 `IMO081` / `N00490` / `N02457` を最上位で監視。  
  しかし今回の short-eval 実測は **`reference 1/10`, `hard50 1/6`, 合計 `2/16`**, **約 `1h37m27s`**, **`stop_reason=null`** で、正解は **`92ba6a`** と **`N02457`** のみだった。`IMO081` / `N00490` / `86e8e5` / `dd7f5e` では **stage1 light parallel 実行後に `solve_problem failed: NameError("name 'raw_output_buffer' is not defined")`** が見えており、原因は builder 内の **`raw_output_buffer.getvalue()` 参照**と判断される。したがって **今回の `17DD` run は `17CC (13/16)` との優劣比較には使えず、まず実装修正後の再 short-eval が必要**である。
- **`Version18A`（2026-04-14、run `20260414_044222`、short-eval）**: **`17CC` + Stage1 軽量並列のみ**を切り出した比較版。`CFG.v17_stage1_light_parallel=True`, `CFG.v17_stage1_parallel_timeout_sec=16.0` を有効化し、planner と `v17_sandbox_band_scan` の軽量並列を導入する一方、prompt / scoring の本体は `17CC` に寄せている。今回の run では **`reference 9/10`, `hard50 2/6`, 合計 `11/16`**, **約 `1h28m02s`**, **`stop_reason=null`** を確認し、**`solve_problem failed` は 0 件**で repaired run として成立した。`reference` は **`86e8e5` のみ不正解**で **`dd7f5e` は正解**、hard50 は **`IMO081` と `N02457` を維持**した一方、**`86e8e5` / `N00490` / `N00559` / `N03976`** を落とした。ログ上は **`V17 stage1 light parallel fallback` が 13 回**、**`planner raw snippet` は 2 件**、**`custom_check summary` は 1 件**に留まり、実態としては **並列化が planner 活用率や回収力を押し上げたというより、band scan を先に混ぜても `17CC` の弱点を解消できなかった** と読むのが妥当である。したがって **`18A` は `17DD` の実装破綻を除いた有効な比較 run** だが、**`17CC (13/16)` より悪く、Version18 の本線は `18B` / `18D` へ寄せるべき**である。
- **`version4-short-eval-n03976-guard`（2026-04-14、short-eval）**: **`v4` 系の軽量比較版**として、`N03976` を guard する意図で切った短期ローカル検証。実測は **`reference 9/10`, `hard50 2/6`, 合計 `11/16`**, **約 `1h07m52s`**, **`stop_reason=null`**, **`solve_problem failed` 0 件**。`reference` は **`86e8e5=98449`** のみ不正解で **`dd7f5e=160` は維持**、hard50 は **`86e8e5=8687`** と **`N02457=15`** を正解した一方、**`IMO081=27`**, **`N00490=66`**, **`N00559=2000`**, **`N03976=7`** を落とした。特に **guard 目標だった `N03976` は改善せず**、代わりに **bridge 問題 `86e8e5` を回収**しているため、これは **`N03976` 専用ガードというより「`86e8e5` 寄りの選択を強めた」run** と読むのが自然である。したがって **target 未達のまま `IMO081` を壊しており、この方向を主線にはしない**。今後この枝を掘るなら **`N03976` 固有の候補比較だけを隔離**し、`IMO081` と `N00490` を壊さない条件で再設計すべきである。
- **`version4-short-eval-n00559-offbyone`（2026-04-14、short-eval）**: **`v4` 系の off-by-one 比較版**として、`N00559` を `1999/2000` 近傍で改善する意図で切った短期ローカル検証。実測は **`reference 9/10`, `hard50 5/6`, 合計 `14/16`**, **約 `1h11m02s`**, **`stop_reason=null`**, **`solve_problem failed` 0 件**。`reference` は **`86e8e5=96985`** のみ不正解で **`dd7f5e=160` は維持**、hard50 は **`IMO081=315` / `86e8e5=8687` / `N00490=69` / `N02457=15` / `N03976=99`** を正解し、**唯一 `N00559=2000` だけ未回収**だった。したがって **狙った `N00559` 自体は直っていない**が、**`N03976` を維持したまま `IMO081` / `86e8e5` / `N00490` / `N02457` を通しており、有効6問バランスは非常に強い**。このため **`v4` 系の局所比較としては `v4-n03976-guard` より明確に有望**で、今後は **`86e8e5` の reference 側不安定性を抑えつつ `N00559` だけを詰める枝**として扱うのがよい。
- **`version4-short-eval-n00559-offbyone-va`（2026-04-14、run `20260414_173456`、short-eval）**: **`v4-n00559-offbyone` を起点にした Variant A** として、`N00559` の narrow off-by-one をさらに強める意図で切った短期ローカル検証。実測は **`reference 8/10`, `hard50 2/6`, 合計 `10/16`**, **約 `1h24m15s`**, **`stop_reason=null`**, **`solve_problem failed` 0 件**。`reference` は **`86e8e5=63741`** と **`a295e9=706`** を落とし、hard50 は **`IMO081=315`** と **`N03976=99`** だけ正解、**`86e8e5=13657` / `N00490=66` / `N00559=2000` / `N02457=24`** を落とした。特に **狙いの `N00559` は未改善**で、しかも **`v4-n00559-offbyone` が守れていた `86e8e5` / `N00490` / `N02457` まで崩した**。さらに **`Off-by-one targeted bonus (vA)` の発火ログが見えず**、今回の run では追加した narrow gate 自体が有効に踏めていないと読むのが自然である。したがって **Variant A は「`N00559` に刺さらず、周辺だけ壊した」悪化 run**であり、**第2提出候補から外す**。
- **`version4-short-eval-n00559-offbyone-vb`（2026-04-14、run `20260414_212819`、short-eval）**: **`v4-n00559-offbyone` を起点にした Variant B** として、`86e8e5` の narrow-race 安定化を狙って切った短期ローカル検証。実測は **`reference 8/10`, `hard50 4/6`, 合計 `12/16`**, **約 `1h08m08s`**, **`stop_reason=null`**, **`solve_problem failed` 0 件**。`reference` は **`86e8e5=1554`** と **`a295e9=706`** を落とし、hard50 は **`IMO081=315` / `86e8e5=8687` / `N02457=15` / `N03976=99`** を正解、**`N00490=66`** と **`N00559=2000`** を落とした。したがって **`VA (10/16)` よりは改善**し、**hard50 側の `86e8e5` は守れた**が、**reference 側では同じ `86e8e5` が依然反転**しており、狙いの same-problem drift 安定化は未達である。さらに **`v4-n00559-offbyone (14/16)` からは `reference -1`, effective6 `-1`** の悪化で、**`N00559` も未回収のまま**。よって **Variant B も第2提出候補へは昇格させず、提出判断は `v4` / `v14B` を優先**する。
- **`version4-short-eval-n00559-offbyone-onefile`（2026-04-15、run `20260415_031951`、short-eval）**: **`v4-n00559-offbyone` の onefile 出力版**として、問題別 CSV / log を廃止し、**bundle JSON 1 ファイル**へ集約した短期ローカル検証。保存 bundle の実測は **`reference 8/10`, `hard50 5/6`, 合計 `13/16`**, **約 `1h08m14s`**, **`stop_reason=null`**, **`solve_problem failed` 0 件**。`reference` は **`86e8e5`** と **`92ba6a`** を落とし、**`a295e9` / `dd7f5e` は維持**。hard50 は **`IMO081=315` / `86e8e5=8687` / `N00490=69` / `N02457=15` / `N03976=99`** を正解し、**`N00559=2000`** のみ未回収だった。したがって **onefile 化による評価運用の簡素化には成功**し、**guard 群 5/6 は維持**したが、**狙いの `N00559` を直した証拠は出ていない**。中身としては **Variant B (12/16) よりは改善**した一方、**基準版 `v4-n00559-offbyone (14/16)` には届かず**、**提出候補を押し上げる追加根拠にはならない**。
- **`Version16`（2026-04-12、`Version15` から名称繰り上げ）**: **`v14B` 母体**のまま **StageB（決定論的な危険信号）＋1 回だけ `final_auditor`（ACCEPT/REJECT/UNCERTAIN）** を維持。**`14D` 結果を受け、`final_auditor` の system/tool/preference 文言と監査用 `audit_prompt` を **1 ずれ・mod・境界条件**寄りに最小強化（ゲート閾値・予算ロジックは未変更）。ローカル `Version16_eval`（run `20260411_182149`）では **`reference 8/10`, `hard50 28/50`, 合計 `36/60`**, **約 `3h49m46s`**, **`stop_reason=null`**, **`prediction=0` なし**。ただし **有効6問は `3/6`** で、**`IMO081` と `86e8e5` を落とし、`N00559` も未回収**。**`final_auditor` は `86e8e5` で発火しても誤答維持、`N00559` では StageB 不発**だったため、**Private 観点では不採用寄り**。**提出**: `My _submitted_notebook/未提出/44-50-let-me-over-cook-8de041-version16.ipynb`。**旧 `version15` ノートブックは履歴として残置**。
- **`Version16B`（2026-04-12、run `20260412_091914`）**: **`v16` + 近傍 `{top, second, top±1}` の deterministic tie-break**。ローカル `version16b-eval` では **`reference 10/10`, `hard50 29/50`, 合計 `39/60`**, **約 `4h06m02s`**, **`stop_reason=null`**, **`prediction=0` なし**。一方で **有効6問は `3/6`** のままで、**`IMO081` / `N02457` / `N03976` は維持したが、`86e8e5` / `N00490` / `N00559` を落とした**。ログ上 **`V16B neighbor_tiebreak` による採択変更は 0 件**で、`N00559` では **heavy が `1999` を出しても verifier が baseline `2000` を維持し、その後の近傍 gate も `skipped_gate`**。`86e8e5` と `N00490` でも **`skipped_python_errors` + `final_auditor kept_uncertain`** に留まった。したがって **合計点は `v14B` と同点まで回復**したが、**計画の主目的だった deterministic 比較の有効化は確認できず、Private 主線への昇格はまだ弱い**。
- **`Version16C`（2026-04-12、run `20260412_093845`）**: **`v16` を基に、`need_final_audit` 呼び出し前に remainder/parity の **軽量抽出＋制約違反ペナルティで `scored_answers` を並べ替え**、違反トップから非違反トップへの入れ替えで **監査スキップ**可。近傍は **2 候補かつ隣接ならゲート緩和**。ローカル `version16c-eval` では **`reference 9/10`, `hard50 26/50`, 合計 `35/60`**, **約 `3h45m37s`**, **`stop_reason=null`**, **`prediction=0` なし**。しかし **有効6問は `2/6`** で、**`IMO081` / `86e8e5` / `N00490` / `N00559` を落とし、守る4問を壊した**。`N00559` では **heavy が `1999` を出しても verifier が baseline `2000` を維持**し、`86e8e5` は **reference でも `41754` に崩れた**。さらに **stdout 上 `V16C constraint_rerank` / `constraint_audit_skip` の発火ログが確認できず**、少なくとも今回の run では **constraint rerank の有効性を示せなかった**。したがって **16C は false positive リスクだけを増やして悪化した版**として、現時点では **不採用寄り**。
- **`Version16D`（2026-04-12、run `20260412_152615` / 2026-04-13 本番反映）**: **`v14B` 型 baseline-first**を維持しつつ、**`v14D` 型の明示制約ブロックを baseline / heavy / verifier に注入**し、**heavy gate（compound + `adj_disagree`）**、**off-by-one deterministic**、**狭い `final_auditor`** を追加した版。ローカル `version16d-eval` では **`reference 9/10`, `hard50 30/50`, 合計 `39/60`**, **約 `3h54m43s`**, **`stop_reason=null`**, **`prediction=0` なし**。特に **有効6問は `5/6`** で、**`IMO081` / `86e8e5` / `N00490` / `N02457` を守りつつ、`N00559=1999` を回収**できた。`N00559` ではログ上 **`V16d heavy gate: triggered=True` → `Heavy candidate: 1999` → `Final Answer: 1999`** となっており、**これまで弱かった 1 ずれ候補比較に初めて前進**が見えた。一方で **`N03976` は `7` で落としており**、`reference` も **`86e8e5` を落とした**。さらに **本番提出 `44-50-let-me-over-cook-8de041-version16D.ipynb` の Public は `28/50`** で、**`v14=32` や `v14D=29` を下回った**。したがって **局所問題の改善は確認できたが、提出物全体としては悪化**であり、**`v14B` と並ぶ主線候補とはもう見なさない**。また dataset summary 上は **`heavy_solver_rate=0.0`** だが、生ログでは少なくとも `N00490` / `N00559` で heavy 実行が見えるため、**16D 系でも heavy 集計列は過小計上の疑い**がある。
- **`Version17`（2026-04-13、run `20260413_181100`、full-eval）**: **`Version16D` 固定版の上に planner と Python-first scoring を載せた初版**。ローカル `version17-eval` では **`reference 10/10`, `hard50 31/50`, 合計 `41/60`**, **約 `4h17m38s`**, **`stop_reason=null`**, **`prediction=0` なし**で、**full local の合計点だけ見れば現時点で最良**だった。特に **`reference` を 10/10 に戻しつつ `N00490` と `N02457` を維持**できた点は強い。一方で **有効6問は `3/6`** に留まり、**hard50 側 `86e8e5=23`**, **`N00559=2000`**, **`N03976=7`** を落としている。`N00490` では **`V16d heavy gate: triggered=True` → `Heavy candidate: 68` → verifier kept baseline `69`** と守れたが、**回収改善ではなく baseline 維持**に近い。`N00559` では planner が **2 回とも空応答**で fallback も不発、**`1999` を押し上げられず `2000` を維持**した。`N03976` では終盤に **`candidate_list=[7]`** が入り、**sign bonus と合わせて誤答 `7` を補強**している。したがって **広い分布では強く、sanity check も優秀**だが、**Private 向けの守る/回収代表問題では `v14B` や `v16D` をそのまま置き換える根拠にはまだ足りない**。
- **`Version17BB`（2026-04-13、run `20260413_113542`、planner OFF short-eval）**: **`Version17` の solve セルを流用**しつつ、**`CFG.v17_enable_planner = False`** を既定にし、**reference 10 問 + hard50 の追跡 6 問**だけを見る短期診断版。ローカル `version17BB-short-eval` では **`reference 10/10`, `hard50 2/6`, 合計 `12/16`**, **約 `1h07m55s`**, **`stop_reason=null`**, **`prediction=0` なし**。**`IMO081` は維持**、**`N03976=99` は回収**できた一方、**`86e8e5`（hard50 側）**, **`N00490`**, **`N00559`**, **`N02457`** を落とした。`stdout` には **`V17 sandbox band summary`** と **`V17 scoring detail`** が全問題で見え、**17BB を短期ログ診断に使う**という plan の目的自体は満たしている。ただし **heavy / verifier / rescue 系は実質不発**で、`heavy_solver_rate=0.0` かつ生ログでも **`V16d heavy gate` は trigger しても `skipped_reason=insufficient_problems_remaining_buffer`** が並び、**`N00559` でも `1999` を拾えず `2000` を維持**した。さらに plan で橋渡し問題に入れていた **`dd7f5e` は hard50 側の元 CSV に存在せず**、実 run は **17 問ではなく 16 問**になった。したがって **17BB planner OFF は「reference sanity と V17 ログ確認には成功したが、守る問題群の診断としてはまだ弱い」**と評価し、**この結果だけで `Version17B` やフル `Version17` へ進める段階ではない**。
- **`Version17BB`（2026-04-13、run `20260413_131136`、planner ON short-eval）**: **`Version17BB` の solve セル先頭で `CFG.v17_enable_planner = True` に切り替えた ON 版**。ローカル `version17BB-short-eval` では **`reference 10/10`, `hard50 1/6`, 合計 `11/16`**, **約 `1h31m36s`**, **`stop_reason=null`**, **`prediction=0` なし**。`reference` は **10/10 を維持**し、`dd7f5e` も正解した一方、`hard50` は **`IMO081` のみ正解**で、**`86e8e5` / `N00490` / `N00559` / `N02457` / `N03976`** を落とした。planner は **16 問すべてで起動**したが、**`V17 planner raw snippet` が出たのは `9c1c5f` と `N02457` の 2 問だけ**で、accepted candidates もそれぞれ **288** と **1**。さらに **`V17 custom_check summary` は 0 件**で、今回の ON 版は **式生成ベースの Python 検証にほぼ到達していない**。数学的には、**reference は baseline + 軽い制約ボーナスだけで十分に通る**一方、hard50 は **問題理解のずれ・off-by-one・候補比較の弱さ**が残り、planner ON だけでは埋まらなかったと読むのが妥当である。特に **`N00559` は `2000` が `base=5.914`、`1999` が `base=2.765` で依然 baseline 優勢**、**`N03976` も high-confidence baseline `7` が `99` を上回って誤答維持**だった。したがって **現状の planner ON は「公式参考問題には無害寄りだが、hard50 回収には未到達」**であり、**`Python の式を生成させること` 自体が即 `public/private` 有利とはまだ言えない**。有利になりうるのは **式が安定に生成され、`custom_check` や reverse-check が実際に候補淘汰へ効いた場合に限る**。
- **`Version17CC`（2026-04-13、run `20260413_153618`、short-eval）**: `My_Notebook/build_version17cc_short_eval_notebook.py` を追加し、eval `.../44-50-let-me-over-cook-8de041-version17CC-short-eval.ipynb` を生成。`17BB` からの主な変更は次の通り。  
  1) **planner 安全化**: `template` は `none` / `neighbor_expand` / `candidate_list` / `custom_check` のみ許可し、`brute_local` / `step_scan` / `bounded_fullscan` は短期提出候補でブロック。  
  2) **LLM 役割の明確化**: planner prompt を **`check_expr` / `candidate_values` 優先**に修正。  
  3) **多方向スコア補助**: `v17_pick_best` に `custom_check` 通過候補の加点と、`top±1` 近傍の逆向き確かめ算由来ペナルティを追加（単一式だけで hard reject しない）。さらに **`check_expr` 不成立時の明示ログ**, **少数 `candidate_list`（最大 3 個）への弱い加点**, **`N00559` 型 1 ずれ penalty の微強化**を追加。  
  4) **出力集約**: 問題別 `stdout.log` / `attempts.csv` / `votes.csv` は廃止し、`per_problem_diagnostics.jsonl` へ集約。`run_metadata.json` / `final_status.json` / `dataset_summary.csv` / `all_per_problem_results.csv` は維持。  
  5) **追跡区分の明示**: `tracking_group`（guard/bridge/recovery）を metadata/CSV に保持。`dd7f5e` は **reference 側 bridge 問題**として明示追跡する。  
  ローカル `version17CC-short-eval` では **`reference 10/10`, `hard50 3/6`, 合計 `13/16`**, **約 `1h22m18s`**, **`stop_reason=null`**, **`prediction=0` なし**。**`IMO081` / `N00559` / `N02457` を正解**し、**`17BB OFF (12/16)` / `17BB ON (11/16)` より改善**した。さらに **planner raw snippet 5 件 / accepted candidates 3 件 / `custom_check summary` 4 件**で、**17BB ON では不発だった式生成ベースの Python 検証が実際に動いた**ことを確認した。一方で **`N00490` / `N03976` / `86e8e5` は未回収**で、守る問題群は **`2/3`** に留まる。その後、本番提出 `My _submitted_notebook/44-50-let-me-over-cook-8de041-version17CC.ipynb`（Kaggle 表示は **`Version 17`**）は **Public `26/50`** だった。したがって **17CC は short-eval では前進したが、提出本番では false positive / 順序依存 / 時間配分相互作用を打ち消せず、主線へ昇格できなかった** と評価する。
- **`Version14D` との位置づけ**: `Version14D_eval`（run `20260411_101303`）では **`reference 10/10`**, **有効6問 `4/6`**, **`hard50 26/50`**, **合計 `36/60`**, **約 `4h21m52s`**, **`stop_reason=null`**, **`prediction=0` なし**を確認した一方、本番提出 `44-50-let-me-over-cook-8de041-version14D.ipynb`（Kaggle 表示名は **`Version 15`**）の **Public は 29** だった。**sanity check と観測系は前進**したが、**提出期待値としては `v14B` を超えていない**。したがって `Version16`（旧 `Version15` 系）は **`v14B` 母体の別系統**として引き続き有力。

## 戦略（評価基準・Discussion / Host 知見に基づく）

コンペの**正式な解釈は Rules / Overview に従う**。以下は実験・提出の**意思決定用メモ**。

### 評価を意思決定の軸にする

- **Private**: 選んだ **1 本の Notebook を 2 回**実行。両方正で 1、片方のみ正で 0.5。**「1 回当てる」より「同じ 1 本でもう 1 回通る」**期待値が効く。
- **Public LB**: 多提出の **max に近い見え方**になりやすい。**Private はスナップショット**（Simon: 2 回実行で平均寄りには少し近いが、public 順位と 1:1 ではない）。
- **優先順位**: 最終的に **選ぶ 1 本の期待性能と run 間安定性**を上げる。public の山登りだけにリソースを割かない。

### 分散・順序・時間予算

- **Public**: 問題順は **ランダム**。**Private**: **fixed random order**（全チーム同一順序の解釈。要: 最新 Overview で再確認）。
- 動的時間予算では **順序 × 残り時間**でスコアが変わる。同一 Notebook の **41 / 38 / 35 / 34 / 33 / 29**（v3–v8 うち 8de041）のようなブレは Discussion 上**よくある**。
- **対策**: 低温・決定論寄りの ablation、**試行数と時間のワーストケース**設計、**集約**はデータで検証（エントロピー重みは人によって悪化の報告あり）。

### 多数決・pass@n との関係（Host）

- **pass@100 が高い＝易問**ではない。正解が少数・**誤答がクラスタ**する場合、**多数決だけでは復元できない**。
- 打ち手は **ベース精度の向上**（正解トレースが十分出る設定）と **信頼度・検証**の両輪を意識する（分散低減だけに寄せすぎない）。

### ルール・モデル（3/15）

- **Runtime** で使う外部モデルは **2026-03-15 前公開の AMLT** 等、Rules 準拠。**学習のみ**の post-cutoff 利用と線引きを混同しない。
- **提出の定義**は「最後の 1 本」だけでない。**グレーな検証用途**の post-cutoff は Host も非推奨。

### 実装・提出（実行チェックリスト）

| 項目 | 内容 |
|------|------|
| 安定提出 | 公式 demo 起点、**interactive / commit 両方**、OOM・**5h**・private 2 回失敗を最優先で潰す（`My_Notebook/SUBMISSION_STABILITY_CHECKLIST.md`）。 |
| 計算方針 | **H100 主戦**（`cursor.md`）。Fallback は保険。 |
| 最終 1 本の選定 | public max だけでなく、**複数回・reference・自前 val** で分散を見る。必要なら **古めの安定スコア**を選ぶ判断も検討（Discussion: Fabian ほか）。 |
| ハイパラ | 数学では **温度の乱立が投票を汚す**実例あり。**固定低温 + seed / 試行数**を基準に ablation。 |
| オフライン | reference 10 問だけでは不足。**自前セット + run 間分散**（`My_Notebook/local_validation.py`）。 |

### 避けること

- **「提出を量産すれば private でも当たる」**への過信（Host が弱める）。
- **公開 44/50 タイトル**をそのまま再現デフォルトとみなす（実測は **34–42 帯**の報告が多い）。
- **Tinker 等マージ済み重み**を検証なしで本番（壊れたマージで 0 多発・異常高速の報告）。

### 自チーム向け即応（提出履歴との接続）

- **8de041 v3（41）** をベースライン。**v4/v5/v6/v7/v8** は diff で意図と運を切り分け（**`temperature=0` 帯のベストは v4=38**；v8 は **複合変更で 29**）。
- **AIMO3_submit_strategy の 4** は戦略以前に **パイプライン・マージ・サーバ**を疑い interactive で切り分け。

---

## 競技状況（公開 LB）

- **スナップショット時点**（残り約 13 日）の **Public 1 位**: **46** / 50（`ippeiogawa` ほか転記: `leaderboard_snapshots/Public_LB_snapshot_20260402_approx.md`）。
- **45** が数チーム、**44** が厚い帯、**43** が続く分布。
- **private** は **1 提出・2 回実行のペナライズド精度**であり、public の順位・最大スコアと **1:1 ではない**（Host / Discussion で繰り返し言及）。

## 実験結果（提出ベース）

| 試行 | Public | 結果の読み |
|------|--------|------------|
| 8de041 **v3** | **41** | **現時点ベスト**（同一系内） |
| 8de041 v4 | 38 | 悪化（要因: 順序・乱数・時間予算などの非制御要因の可能性） |
| 8de041 v5 | 35 | さらに悪化 |
| 8de041 **Version 18** | **34** | **提出実体**: `44-50-let-me-over-cook-8de041-Version18_n00559-offbyone-onefile.ipynb`。`v4-n00559-offbyone-onefile` 系の本番版で、直前 short-eval は **`reference 8/10`, `hard50 5/6`, 合計 `13/16`**。本番 **Public 34** は **`v16D=28`** や **`v17CC=26`** より良く、**v4 系 narrow 派生は提出50問でも一定の強さを保てた**ことを示す。一方で **`v4=38`** や **`v5=35`** は超えられず、**「悪くはないが純改善ではない」**結果だった |
| 8de041 v7 | 34 | **v4 相当 + `early_stop` 4→3** の ablation。v4（38）より **-4**。早期停止を締める方向はこのログでは不利 |
| 8de041 v6 | 33 | **v3 から -8**。設定変更の影響と public ノイズの切り分けが必要 |
| 8de041 v8 | 29 | **v4 親の複合変更**（二段階時間・検証強化・途中 `\boxed{}` 即終了緩和・5h 安全化）。**大幅悪化**。複合変更は切り分け不能で失敗寄り |
| 8de041 v11B | 29 | **Version11 の arbitration / parallel review 強化版**。ローカルでは `reference 8/10`、`hard50 20/50`、約 `3h19m` と改善したが、**Public は改善せず 29** |
| 8de041 v12C | 29 | **提出実体**: `44-50-let-me-over-cook-8de041-version12C.ipynb`。`Version12B` 系の **fallback / rescue / candidate handoff** 補強を入れたが、**Public は 29 の同点帯**に留まった |
| 8de041 v13 | 9 | **v4 本線回帰 + 限定 `heavy_solver` + `candidate_verifier`** の再構築版。ローカルでは `reference 9/10` だった一方、**hard50 の途中で大量の即時 `0` が発生**し、**Public 9** と大幅破綻 |
| 8de041 **v14** | **32** | **予算予約の緩和**、`finalize_answer` での **`problems_remaining` 減算**、`budget<=0` 時の軽量 baseline、`candidate_verifier` の **`ACCEPT/REJECT/UNCERTAIN` + `ReviewVerdict` 解釈** 等。ローカル `Version14_eval`（`20260410_043503`）では **`reference 9/10`, `hard50 30/50`, 合計 39/60**, 約 **3h54m**、`budget_guard_rate=0`、**後半の `solver_attempts=0` 連発は解消**。**Public では 32** で、**v8 / v11B / v12C（29）や v13（9）からは回復**した一方、**v4 / v5 / v7 / v6 には届かなかった** |
| 8de041 **v14B** | （未提出・ローカル検証のみ） | `Version14B_eval`（run `20260411_000441`）では **`reference 9/10`, `hard50 30/50`, 合計 39/60**, 約 **3h53m11s**。**`v14` と同じ総点**だが、`reference` の誤答が **`86e8e5`** で **`v4` と一致**し、`v14` の誤答 `dd7f5e` より **Public の当たり方に近い可能性**がある。**Public 未提出**だが、reference 相関重視なら **`v14` より有望な challenger** |
| 8de041 **v14C** | （未提出・ローカル検証のみ） | `version14c-eval.log` では **`reference 9/10`, `hard50 28/50`, 合計 37/60**, 約 **3h50m**。**60 問完走・`stop_reason=null`・後半破綻なし**で、実験結果としては有効。ただし **ログ上は `Escalation triggered=True` / `Heavy candidate` が 17 件あるのに、dataset summary は `heavy_solver_rate=0.0`** で、**eval 側の heavy 集計に不整合**がある。**v14 には届かず、本命昇格までは至らない** |
| 8de041 **v14D** | **29** | **提出実体**: `My _submitted_notebook/44-50-let-me-over-cook-8de041-version14D.ipynb`（Kaggle 表示名は **`Version 15`**）。ローカル `Version14D_eval`（run `20260411_101303`）では **`reference 10/10`, `hard50 26/50`, 合計 36/60**, 約 **4h21m52s**、**60 問完走・`stop_reason=null`・`prediction=0` なし**。`hard50` では **`heavy_solver_rate=0.40`**, **`v14d_verifier_invoked_rate=0.10`** と **観測系は機能**した一方、**`v14d_switch_to_heavy_rate=0.0`**, **`v14d_heavy_helped_rate=0.0`** で、heavy は **回収力に結び付かなかった**。本番 **Public 29** は、**`reference 10/10` でも提出期待値の改善には不十分**だったことを示す。`reference_effective_problem_comparison` 観点でも **有効6問は `4/6`** だが **`N00490` を失い `N00559` を未回収**。**診断用 run としては有効**だが、**提出本命はなお `v14B` 優位** |
| 8de041 **v16** | （未提出・ローカル検証済み） | **`v14B` 相当 + `final_auditor`（1 回・狭条件）**。**StageB**: `off_by_one_race` / `tight_race` / `python_error_high_vote` のときだけ最終監査。**candidate_verifier で heavy に切り替えた場合は監査省略**（二重レビュー抑制）。**`14D` 反映**: `final_auditor` 文言を **1 ずれ・mod・境界・二重数え**寄りに最小強化（閾値は据え置き）。ローカル `Version16_eval`（run `20260411_182149`）では **`reference 8/10`, `hard50 28/50`, 合計 36/60**, **約 `3h49m46s`**, **`stop_reason=null`**, **`prediction=0` なし**。ただし **有効6問は `3/6`** で、**`IMO081` / `86e8e5` を壊し、`N00559` も未回収**。**`final_auditor` は狙い通りの改善を出せず、Private 観点では `v14B` / `v14D` より弱い**。**LB 未計測**（**旧 `v15` 実装ファイルは名称繰り上げ前のコピーとして残置**） |
| 8de041 **v16B** | （未提出・ローカル検証済み） | **`v16` + deterministic near-neighbor tie-break**。ローカル `Version16B_eval`（run `20260412_091914`）では **`reference 10/10`, `hard50 29/50`, 合計 `39/60`**, **約 `4h06m02s`**, **`stop_reason=null`**, **`prediction=0` なし**。ただし **有効6問は `3/6`** で、**`IMO081` を守り直した一方、`N00490` を失い、`86e8e5` / `N00559` も未回収**。ログ上 **`V16B neighbor_tiebreak` の採択変更は 0 件**で、`N00559` では **heavy=1999 を verifier が採らず、その後の近傍も `skipped_gate`**。したがって **総点は `v14B` と同点まで回復**したが、**計画上の「deterministic 比較で 1 ずれを回収する」証拠はまだ出ていない** |
| 8de041 **v16C** | （未提出・ローカル検証済み） | **`v16B` + remainder/parity の deterministic rerank**。ローカル `Version16C_eval`（run `20260412_093845`）では **`reference 9/10`, `hard50 26/50`, 合計 `35/60`**, **約 `3h45m37s`**, **`stop_reason=null`**, **`prediction=0` なし**。ただし **有効6問は `2/6`** で、**`IMO081` / `86e8e5` / `N00490` / `N00559` を落とした**。`N00559` は **heavy=1999** を verifier が採らず、`86e8e5` は **reference でも崩壊**。**`constraint_rerank` の有効発火ログも確認できず**、現状は **false positive を増やした不採用寄りの版** |
| 8de041 **v16D** | **28** | **`v14B` 型 baseline-first + `v14D` 型制約注入 + heavy gate + off-by-one deterministic + 狭い `final_auditor`**。ローカル `Version16D_eval`（run `20260412_152615`）では **`reference 9/10`, `hard50 30/50`, 合計 `39/60`**, **約 `3h54m43s`**, **`stop_reason=null`**, **`prediction=0` なし**。**有効6問は `5/6`** で、**`IMO081` / `86e8e5` / `N00490` / `N02457` を維持しつつ、`N00559=1999` を回収**。しかし **本番 Public は 28** で、**`v14=32` や `v14D=29` を下回った**。よって **ローカルの局所改善を提出全体へ転写できなかった版**として整理する。dataset summary の `heavy_solver_rate=0.0` は生ログと食い違っており、**heavy 集計列は引き続き要注意** |
| 8de041 **v17CC** | **26** | **提出実体**: `My _submitted_notebook/44-50-let-me-over-cook-8de041-version17CC.ipynb`（Kaggle 表示名は **`Version 17`**）。short-eval `Version17CC`（run `20260413_153618`）では **`reference 10/10`, `hard50 3/6`, 合計 `13/16`**, **`custom_check summary 4件`** まで改善し、**`N00559` と `N02457` を回収**できていた。にもかかわらず本番 **Public 26** に沈んだことは、**safe planner + custom_check の局所改善だけでは、提出50問での false positive・順序依存・時間配分悪化を打ち消せない**ことを示す。少なくとも現時点では **診断価値は高いが、提出主線には置かない** |
| 8de041 **v17** | （未提出・ローカル検証済み） | **`v16D` 固定 + planner + Python-first scoring**。ローカル `Version17_eval`（run `20260413_181100`）では **`reference 10/10`, `hard50 31/50`, 合計 `41/60`**, **約 `4h17m38s`**, **`stop_reason=null`**, **`prediction=0` なし**で、**full local 合計は最良**。一方で **有効6問は `3/6`** に留まり、**`IMO081` / `N00490` / `N02457` は守ったが、hard50 側 `86e8e5`, `N00559`, `N03976` を落とした**。`N00490` は **heavy=68 を verifier が退けて baseline `69` を維持**、`N00559` は **planner 不発で `2000` のまま**、`N03976` は **`candidate_list=[7]` が誤答補強**に回った。したがって **広い local では強いが、Private の代表問題ではなお弱点が残る診断版** |
| AIMO3_submit_strategy **v2** | **4** | **失敗扱い**（設定劣化というより **パイプライン障害**の疑い：サーバ・重み・例外処理） |

## LB と「CV」（オフライン指標）のギャップ

- **`Version9_eval.ipynb` のローカル検証結果（2026/04/06 UTC）**:
  - `reference.csv`: **8 / 10 = 0.80**
  - `hard_50_math_problems_set_v6.csv`: **17 / 50 = 0.34**
  - 合計 `60` 問を **16925.75 sec（約 4h42m06s）** で完走。`global_time_limit_sec=17400` に対して **約 7m54s** 残し。
- **`Version11_eval.ipynb` のローカル検証結果（2026/04/07 UTC）**:
  - `reference.csv`: **6 / 10 = 0.60**
  - `hard_50_math_problems_set_v6.csv`: **16 / 50 = 0.32**
  - 合計 `60` 問を **17049.90 sec（約 4h44m10s）** で完走。`parallel_review_rate=0.0`、`review_stop_rate=0.0` で、追加した並列 reviewer 系は実運用ではほぼ機能しなかった。
- **`Version11B_eval.ipynb` のローカル検証結果（2026/04/07 UTC）**:
  - `reference.csv`: **8 / 10 = 0.80**
  - `hard_50_math_problems_set_v6.csv`: **20 / 50 = 0.40**
  - 合計 `60` 問を **11953.79 sec（約 3h19m14s）** で完走。`parallel_review_rate` は **reference 0.90 / hard50 0.76**、`review_stop_rate` は **reference 0.50 / hard50 0.48** で、`Version11` より分岐が実際に稼働した。
- **`Version12_eval.ipynb` のローカル検証結果（2026/04/08 UTC）**:
  - `reference.csv`: **6 / 10 = 0.60**
  - `hard_50_math_problems_set_v6.csv`: **15 / 50 = 0.30**
  - 合計 `60` 問を **12401.96 sec（約 3h26m42s）** で完走。`hard50` では `verifier_used_rate=0.52`、`select_answer_block_rate=0.20`、`fallback_screening_verifier_rate=0.0`、`arbitration_rate=0.0` で、**防御 verifier は多く動いた一方、blocked 後の救済がほぼ機能しなかった**。
- **`Version12B_eval.ipynb` のローカル検証結果（2026/04/08 UTC）**:
  - `reference.csv`: **5 / 10 = 0.50**
  - `hard_50_math_problems_set_v6.csv`: **17 / 50 = 0.34**
  - 合計 `60` 問を **11996.47 sec（約 3h19m56s）** で完走。`hard50` では `verifier_used_rate=0.24`、`select_answer_block_rate=0.16`、`rescue_trigger_rate=0.04`、`rescue_adopted_rate=0.04`、`rescue_avg_elapsed_sec=14.35` で、**`Version12` よりは微改善したが、rescue reviewer の実発火は少なく、正答回復にはほぼ繋がらなかった**。
- **`Version13_eval.ipynb` のローカル検証結果（2026/04/09 UTC）**:
  - `reference.csv`: **9 / 10 = 0.90**
  - `hard_50_math_problems_set_v6.csv`: **12 / 50 = 0.24**
  - 合計 `60` 問を **8582.79 sec（約 2h23m03s）** で終了。`stop_reason=null` だが、`hard50` の **21 問目以降で `elapsed_sec` が 1e-5 秒台・`solver_attempts=0`・`prediction=0` の行が大量発生**しており、**時間切れではなく実行フロー破綻を疑うログ**だった。
- **`Version14_eval.ipynb` のローカル検証結果（2026/04/10 UTC、run `20260410_043503`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version14-eval.ipynb`。出力: `version14_eval_outputs/20260410_043503/`。
  - `reference.csv`: **9 / 10 = 0.90**（誤答は `dd7f5e`、gold `160` / pred `44`）
  - `hard_50_math_problems_set_v6.csv`: **30 / 50 = 0.60**
  - 合計 `60` 問を **14071.24 sec（約 3h54m31s）** で完走。`global_time_limit_sec=17400` に対して **約 3329 sec 残し**。`final_status.json` の `stop_reason=null`。
  - `dataset_summary.csv` では **reference / hard50 とも `budget_guard_rate=0.0`**。`all_per_problem_results.csv` 上 **全問 `solver_attempts>=4`**、`budget_guard_triggered=False` が並び、**v13 で見えた「後半だけ即時 0」のパターンは消えた**。
  - 集計列では `heavy_solver_rate=0.0` 等（この run では heavy 系分岐が集計上ほぼ発火していない解釈。パイプラインは screening + light 主軸で完走）。
- **`Version14` 提出結果（2026/04/11 反映）**:
  - Kaggle 提出: `Notebook [44/50] LET ME (over)COOK!!! 8de041 | Version 14`
  - **Public Score: 32 / 50**
  - 読み: **ローカルで確認した「後半破綻の解消」は本番でも一定の価値があり、v8 / v11B / v12C の 29 帯よりは上振れた**。一方で、**ローカル `39/60` の手応えをそのまま Public 上位帯へ転写するには足りず**、現状の baseline 精度と候補比較ロジックでは **v4（38）系の壁を越えられていない**。
- **`Version14B_eval.ipynb` のローカル検証結果（2026/04/11 UTC、run `20260411_000441`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version14b-eval.ipynb`。出力: `version14_eval_outputs/20260411_000441/`。
  - `reference.csv`: **9 / 10 = 0.90**（誤答は **`86e8e5`**）
  - `hard_50_math_problems_set_v6.csv`: **30 / 50 = 0.60**
  - 合計 `60` 問を **13990.59 sec（約 3h53m11s）** で完走。`final_status.json` の `stop_reason=null`。
  - 重要な読み: **総点は `v14` と同じ 39/60** だが、`reference` の取りこぼしが **`v4` と同じ `86e8e5`** であり、**reference 相関を重く見るなら `v14` より `v4` に近い性質**を持つ。したがって、**未提出の中では `v14B` を `v14D` 評価の比較基準に置く価値が高い**。
- **`Version14C_eval` のローカル検証結果（2026/04/11 UTC、log `version14c_eval_outputs/44-50-let-me-over-cook-8de041-version14c-eval.log`）**:
  - `reference.csv`: **9 / 10 = 0.90**
  - `hard_50_math_problems_set_v6.csv`: **28 / 50 = 0.56**
  - 合計 `60` 問を **13833.89 sec（約 3h50m34s）** で完走。`global_time_limit_sec=17400` に対して **約 3566 sec 残し**。`stop_reason=null`。
  - `v13` のような後半破綻や即時 `0` 量産は見えず、**評価 run としては有効**。この点では **v14 系の安定化路線が維持**されている。
  - 一方で **`v14` の 39/60 に対して `v14C` は 37/60** と、**安定性は保ちつつも精度面では上積みが確認できない**。
  - **重要な注意**: ログ本文には **`Escalation decision: triggered=True` と `Heavy candidate:` がそれぞれ 17 件**ある一方、dataset summary では **`heavy_solver_rate=0.0`** になっており、**eval 側の heavy 集計列はこの run では信用しない方がよい**。heavy の挙動確認は個別ログベースで読む必要がある。
- **`Version14D_eval.ipynb` のローカル検証結果（2026/04/11 UTC、run `20260411_101303`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version14d-eval.ipynb`。出力: `version14d_eval_outputs/20260411_101303/`。
  - `reference.csv`: **10 / 10 = 1.00**
  - `hard_50_math_problems_set_v6.csv`: **26 / 50 = 0.52**
  - 合計 `60` 問を **15712.48 sec（約 4h21m52s）** で完走。`global_time_limit_sec=17400` に対して **約 1688 sec 残し**。`stop_reason=null`。
  - `prediction=0` は見当たらず、**v13 型の後半破綻は引き続き抑えられている**。
  - `dataset_summary` 上、`hard50` では **`heavy_solver_rate=0.40`**, **`v14d_verifier_invoked_rate=0.10`**, **`v14d_heavy_skipped_due_to_time_rate=0.18`**, **`v14d_baseline_kept_after_verifier_rate=0.74`**。**v14C と違って観測系の不整合は目立たず、gate の診断用途としては改善**。
  - ただし **`v14d_switch_to_heavy_rate=0.0`**, **`v14d_heavy_helped_rate=0.0`** で、heavy を開いても **最終回収には繋がっていない**。`reference_effective_problem_comparison.md` 観点でも **有効6問は `4/6`** だが、**`v14B` が守れていた `N00490` を失い、`N00559` も回収できていない**。
- **`Version14D` 提出結果（2026/04/12 反映）**:
  - 提出実体: `My _submitted_notebook/44-50-let-me-over-cook-8de041-version14D.ipynb`
  - Kaggle 表示名: `Notebook [44/50] LET ME (over)COOK!!! 8de041 | Version 15`
  - **Public Score: 29 / 50**
  - 読み: **`reference 10/10` と本番 Public は直結しなかった**。heavy gate の観測・diagnostics は改善したが、**`N00490` / `N00559` 型の最終候補比較を改善できていない**ため、提出期待値としては **v8 / v11B / v12C と同じ 29 帯**に留まった。よって **`v14D` は「観測系を整えた診断 run」としては成功**だが、**提出主線としては `v14B` より後ろ**に置く。
- **`Version16_eval.ipynb` のローカル検証結果（2026/04/11 UTC、run `20260411_182149`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version16-eval.ipynb`。出力: `version16_eval_outputs/20260411_182149/`。
  - `reference.csv`: **8 / 10 = 0.80**（誤答は **`86e8e5`**, **`dd7f5e`**）
  - `hard_50_math_problems_set_v6.csv`: **28 / 50 = 0.56**
  - 合計 `60` 問を **13786.37 sec（約 3h49m46s）** で完走。`global_time_limit_sec=17400` に対して **約 3614 sec 残し**。`stop_reason=null`。
  - `prediction=0` は見当たらず、**実行安定性は合格**。
  - ただし **有効6問は `3/6`** で、**`IMO081` / `86e8e5` / `N00559` を落とし、`N00490` / `N02457` / `N03976` を正解**。**`v14B=4/6`, `v14D=4/6` を下回る**。
  - ログ上、`final_auditor` は **`86e8e5` で `tight_race` 発火後も誤答 `6825` を維持**し、**`N00559` では StageB が不発**で誤答 `2000` をそのまま採用した。**狙っていた `N00559` 型の最終検算改善は確認できない**。
  - 読み: **壊れない版にはなったが、Private 向けに重要な「守る問題」を壊している**。**`final_auditor` の方向性自体は妥当でも、現在の gate と判定品質では `v14B` を超える改善になっていない**。
- **`Version16D_eval.ipynb` のローカル検証結果（2026/04/12 UTC、run `20260412_152615`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version16d-eval.ipynb`。出力: `version16d_eval_outputs/20260412_152615/`。
  - `reference.csv`: **9 / 10 = 0.90**（誤答は **`86e8e5`**）
  - `hard_50_math_problems_set_v6.csv`: **30 / 50 = 0.60**
  - 合計 `60` 問を **14083.14 sec（約 3h54m43s）** で完走。`global_time_limit_sec=17400` に対して **約 3317 sec 残し**。`stop_reason=null`。
  - **`prediction=0` なし**で、**実行安定性は引き続き合格**。
  - **有効6問は `5/6`** で、**`IMO081` / `86e8e5` / `N00490` / `N02457` を守りつつ、`N00559` を `1999` で回収**。落としたのは **`N03976`** のみ。
  - `N00559` では **`V16d heavy gate: triggered=True` → `Heavy candidate: 1999` → `Final Answer: 1999`** が確認でき、**今回初めて `1` ずれ代表問題で heavy 候補比較が正答に結び付いた**。
  - 一方で `reference` は **`v14B` と同じ `86e8e5`** を落としており、**reference の質感は強い**が **`10/10` ではない**。また `N03976` を `7` で落としたため、**完全上位互換とはまだ言えない**。
  - さらに dataset summary の **`heavy_solver_rate=0.0`** は、`N00490` / `N00559` の生ログに見える heavy 実行と食い違うため、**この系統でも heavy 集計列は盲信しない**。
  - 読み: **総点 `39/60` は `v14B` / `v16B` と同点**だが、**有効6問 `5/6` と `N00559` 回収**の中身は明確に強かった。ただし、このローカル優位は **本番提出では再現せず**、次項の Public `28` を踏まえると **「局所改善を確認する診断 run」以上には評価しない**。
- **`Version16D` 提出結果（2026/04/13 反映）**:
  - 提出実体: `My _submitted_notebook/44-50-let-me-over-cook-8de041-version16D.ipynb`
  - Kaggle 表示名: `Notebook [44/50] LET ME (over)COOK!!! 8de041 | Version 16`
  - **Public Score: 28 / 50**
  - 読み: **ローカル `39/60`・有効6問 `5/6` でも、本番提出期待値には直結しなかった**。特に **`v14=32` や `v14D=29` を下回った**ため、**`N00559` のような局所回収成功を全体の得点へ転写できていない**。今回の結果は、**heavy gate / off-by-one deterministic / narrow audit の方向性自体は診断価値があるが、公開50問全体では false positive や時間配分悪化を打ち消せていない**ことを示す。よって **`v16D` は提出主線から外し、`v14B` / `v4` 系を優先**する。
- **`Version17_eval.ipynb` のローカル検証結果（2026/04/13 UTC、run `20260413_181100`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17-eval.ipynb`。出力: `version17_eval_outputs/20260413_181100/`。
  - `reference.csv`: **10 / 10 = 1.00**
  - `hard_50_math_problems_set_v6.csv`: **31 / 50 = 0.62**
  - 合計 `60` 問を **15458.24 sec（約 4h17m38s）** で完走。`global_time_limit_sec=17400` に対して **約 1942 sec 残し**。`stop_reason=null`。
  - **`prediction=0` なし**で、**実行安定性は合格**。
  - ただし **有効6問は `3/6`** で、**`IMO081` / `N00490` / `N02457` を守る一方、hard50 側 `86e8e5` / `N00559` / `N03976` を落とした**。**守る4問は `3/4`、回収2問は `0/2`**。
  - `N00490` では **`V16d heavy gate: triggered=True` → `Heavy candidate: 68` → `Candidate verifier was uncertain, kept baseline: 69`** と守れた。一方 `N00559` では **high-confidence baseline `2000`** の後に planner が **2 回とも空応答**で fallback も不発、`1999` を押し上げられなかった。`N03976` では **`candidate_list=[7]`** が入り、**sign bonus** とともに誤答 `7` を補強した。
  - 読み: **full local の総点だけ見れば現時点で最良**だが、**Private 向けの代表問題ではまだ粗い**。特に **`N00559` / `N03976` のような回収問題で planner/scoring が安定に効いていない**ため、**`41/60` をそのまま提出期待値に読み替えない**方がよい。
- **`Version17BB-short-eval.ipynb` のローカル検証結果（2026/04/13 UTC、run `20260413_113542`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17BB-short-eval.ipynb`。ダウンロードされた出力は `.../検証用ノートブック/44-50-let-me-over-cook-8de041-version17bb-short-ev-version2/`。
  - `reference.csv`: **10 / 10 = 1.00**
  - `hard50` 追跡集合: **2 / 6 = 0.333...**（正解は **`IMO081`**, **`N03976`**。誤答は **`86e8e5`**, **`N00490`**, **`N00559`**, **`N02457`**）
  - 合計 **`12 / 16`**。`final_status.json` は **`stop_reason=null`**、`prediction=0` は見当たらない。`total_elapsed_sec=4075.23`（約 **1h07m55s**）。
  - **重要な注意**: plan では `reference 10 + hard50 7 = 17 問` を想定していたが、実ダウンロードの `dataset_summary.csv` では **hard50 の `num_rows=6`**。これは **`dd7f5e` が hard50 元 CSV に存在しない**ためで、今回の short-eval は **16 問 run** である。
  - `stdout (n).log` では **`V17 sandbox band summary`** と **`V17 scoring detail`** が各問題で確認でき、**V17 採択層のログ確認**という 17BB の役割は果たした。一方、planner OFF のため **`V17 planner ...` 系ログは当然出ていない**。
  - **数学的な読み**: `reference 10/10` は優秀だが、**守る問題群 `IMO081` / `N00490` / `N02457` が `1/3`** で、**`N00559` も `2000` のまま未回収**。`86e8e5` は **reference 側では `8687` で正解**した一方、**hard50 側では `92310` に崩れており**、短期診断としては **問題文表現差への脆さ**が残る。したがって **planner OFF の 17BB は「短期ログ診断としては合格、昇格判定としては不合格」**とみなす。
- **`Version17BB-short-eval.ipynb` のローカル検証結果（2026/04/13 UTC、run `20260413_131136`, planner ON）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17bb-short-ev-version3.ipynb`。
  - `reference.csv`: **10 / 10 = 1.00**
  - `hard50` 追跡集合: **1 / 6 = 0.166...**（正解は **`IMO081`**。誤答は **`86e8e5`**, **`N00490`**, **`N00559`**, **`N02457`**, **`N03976`**）
  - 合計 **`11 / 16`**。`final_status.json` は **`stop_reason=null`**、`prediction=0` は見当たらない。`total_elapsed_sec=5495.89`（約 **1h31m36s**）。
  - planner は **16 問すべてで起動**したが、**`V17 planner raw snippet` は 2 件、`accepted candidates` も 2 件、`V17 custom_check summary` は 0 件**で、**式生成ベースの Python 検証へほぼ繋がらなかった**。
  - **重要な読み**: `reference 10/10` を維持しているため **sanity check としては無害寄り**だが、hard50 では **`N00559` の `1999` を押し上げられず `2000` 維持**、**`N03976` も baseline `7` を崩せず**、**候補比較の弱さ**が残った。したがって **planner ON そのものは有望でも、現 run は「式生成が働かなかった ON 版」**と解釈すべきで、**これだけで `Python 式生成 = public/private 有利` とは結論しない**。
- **`Version17CC-short-eval.ipynb` のローカル検証結果（2026/04/13 UTC、run `20260413_153618`）**:
  - 評価 Notebook: `My _submitted_notebook/検証用ノートブック/44-50-let-me-over-cook-8de041-version17cc-short-ev-version2.ipynb`。
  - **重要な判定**: source に **`V17 planner check_expr result` / `V17 small candidate_list detected` / `hard_pen = -7.5` / `hard_pen = -2.4`** が含まれており、**今回修正後の最新版 17CC が実行された**と判断できる。
  - `reference.csv`: **10 / 10 = 1.00**
  - `hard50` 追跡集合: **3 / 6 = 0.500...**（正解は **`IMO081`**, **`N00559`**, **`N02457`**。誤答は **`86e8e5`**, **`N00490`**, **`N03976`**）
  - 合計 **`13 / 16`**。`final_status.json` は **`stop_reason=null`**、`prediction=0` は見当たらない。`total_elapsed_sec=4938.48`（約 **1h22m18s**）。
  - planner は **16 問すべてで起動**し、**`V17 planner raw snippet` 5 件**, **`accepted candidates` 3 件**, **`V17 custom_check summary` 4 件**まで改善した。**`V17 custom_check unavailable` は 0 件、`V17 check_expr gap` も 0 件**で、**式生成と scoring 連携が今回 run では成立している**。
  - **重要な読み**: `N00559` は **`1999` を回収**し、17BB で弱かった 1 ずれ対策が前進した。`N02457` も **正答化**し、少数候補 / planner 補助が無駄打ちではなかったことを示す。一方で **`N00490` と `N03976` は未回収**、`86e8e5` も hard50 側では未解決で、**guard 問題の維持は `2/3`** に留まる。したがって **17CC は 17BB 系では現時点の最良 short-eval**だが、**提出主線へ昇格させるには `N00490` と `N03976` の残課題を引き続き監視**すべきである。
- **注意**:
  - `hard50` は out-of-domain かつ問題文不備疑いを含むため、**絶対スコアではなく挙動確認用**。
  - `reference` は公式 10 問の sanity check としては有用。
- **LB–オフラインギャップ**:
  - `reference 0.80` は「完全破綻ではない」ことを示す一方、Public `v9=19` との整合では、**重い reviewer の過剰発火や本番順序での時間配分悪化**が依然有力。
  - `Version11B` は **`Version11` よりローカルで明確に改善**した一方、**Public は 29 で v8 と同点帯**に留まった。今回のケースでは、**reference / hard50 の改善がそのまま Public へ転写されない**こと、ならびに **順序依存・本番分布差・heavy 分岐の run 間ばらつき**が依然大きいことが示唆される。
  - `Version12` は **`Version11B` よりローカルで大きく悪化**し、`21/60` に低下した。これは **verifier による弱回答ブロックが recall を削った一方、fallback verifier が救済に結び付かなかった**ことを示しており、**「防御だけを強める」方針は失敗寄り**と判断できる。
  - `Version12B` は **`Version12` の 21/60 から 22/60 へは戻した**が、**`Version11B` の 28/60 には遠い**。`rescue reviewer` を足しても `rescue_trigger_rate=0.04` と発火自体が少なく、採用された 2 件も正答化に繋がらなかったため、**「局所救済の追加だけ」では candidate handoff や 0 落ち問題を十分に解消できていない**。
  - **提出実体の `v12C` も Public 29** に留まった。`Version12B` 系で狙っていた **fallback / rescue / candidate handoff の補強**を提出物に入れても即座の Public 改善には繋がらず、**本体の精度不足・順序依存・run 間ばらつき**の寄与がなお大きい可能性が高い。
  - **`Version13` は `reference 9/10` と入口性能自体は悪くなかった**が、`hard50` の途中から **即時 `0` が連続発生**し、`Public 9` に沈んだ。今回のケースでは、**精度改善の成否以前に、提出物としての実行安定性が破綻した**とみなすべきである。
  - **`Version14_eval` は `39/60` とローカル合計が `Version11B` の `28/60` を上回った**が、`hard50` は分布が荒く **絶対スコアの大小だけで本番優劣を決めない**ことに注意。ここでの主な読みは **実行フローが v13 比で正常化したこと** と、**同じ sanity 条件で比較可能な「生きた」hard50 スコアが得られたこと**である。
  - **提出した `Version14` は Public 32** で、**v8 / v11B / v12C の 29 帯よりは改善**したが、**v4 / v5 / v7 / v6 には届かなかった**。したがって、`Version14_eval` の **39/60 は「提出可能レベルへの復旧」を示した点では有効**だが、**本番で勝ち切る proxy としてはまだ甘い**。
  - **`Version14B_eval` は `v14` と同じ `39/60`** だが、`reference` の落とし方が **`v4` と同じ `86e8e5`** だった。もし **reference が Public に相関する**という仮説を採るなら、**`v14B` は `v14` よりも Public 側の質感に近い可能性**がある。
  - **`Version14C_eval` は `37/60` で、`Version14_eval` の `39/60` を下回った**。したがって、**v14 の安定化を維持したまま精度を上積みする**という `v14C` の期待は、この run では達成できていない。
  - ただし `Version14C_eval` は **60 問完走・後半破綻なし**で、**実験失敗として捨てる run ではない**。`v14C` の評価価値は、**「heavy を少し戻しても壊れはしないが、現状の gate / 採用では純改善に届かない」**ことを示した点にある。
  - `Version14C_eval` では **heavy 実行ログと dataset summary の `heavy_solver_rate` が食い違う**ため、**この系統では eval パーサの整合性確認が必須**である。`v14D` 以降は **heavy 発火率の数字だけで結論を出さず、`Heavy candidate` / `switch` 系の生ログと併読**すべきである。
  - **`Version14D_eval` は `reference 10/10` を達成**したため、sanity check としては `v14B` / `v14C` より強い。しかし **合計は `36/60`** で `v14B=39/60`, `v14C=37/60` を下回り、**その改善は hard50 全体へは波及していない**。
  - **`reference_effective_problem_comparison.md` で見ると `v14D` は有効6問 `4/6`** で `v14B` と並ぶが、**`N03976` を回収した代わりに `N00490` を失っている**。したがって、**件数の同点だけで `v14B` と同格以上とは判断しない**。
  - `v14D` の重要な教訓は、**「不確実性 gate を入れるだけ」では足りず、heavy を開いたあとに何を採るかの最終比較ロジックが本体**だという点にある。特に **`N00490` と `N00559`** は、今後も **最終検算・候補比較の質**を見る代表問題として残す価値が高い。
- **本番提出した `Version14D` も Public 29** に留まった。これは、**`reference 10/10` がそのまま提出期待値を保証しない**こと、また **観測系の改善と Public 改善は別物**であることを補強する。したがって、`v14D` の価値は **次版の比較軸を絞るための診断情報**にあり、**そのまま主線へ昇格させる理由にはならない**。
- **`Version16_eval` は合計 `36/60` で `v14D` と同点**だが、**`reference 8/10` と有効6問 `3/6`** で中身はより弱い。特に **`IMO081` と `86e8e5` を落とし、`N00559` も未回収**で、Private 向けローカル基準の **守る4問** を壊している。
- **`final_auditor` は `86e8e5` で監査発火しても誤答維持、`N00559` では StageB 不発**だった。したがって、今回の `v16` から得られる教訓は、**文言強化だけでは足りず、StageB の発火条件か監査採択ロジックのどちらかが弱い**という点である。
- **`Version16D` はローカル `39/60`・有効6問 `5/6` と非常に良く見えたが、本番は Public 28** に沈んだ。これは、**有効問題 subset での改善や `N00559` 回収だけでは公開50問全体の期待値を保証しない**ことを示している。少なくとも現時点では、**`reference` + 有効6問 + hard50 合計**の組み合わせでも `v16D` の本番悪化を見抜けなかった。
- **`Version17_eval` は `reference 10/10`, `hard50 31/50`, 合計 `41/60` と full local 合計では最良**だったが、**有効6問は `3/6`** で、**hard50 側 `86e8e5` / `N00559` / `N03976` を落とした**。したがって **広い local 総点と Private 向けの代表問題セットは別物**であり、**`41/60` の見た目だけで主線昇格を決めると誤る**可能性が高い。
- **`Version17CC` は short-eval `13/16` に反して本番 Public 26** だった。これは、**局所的に効いた `N00559` / `N02457` 回収や `custom_check` の観測成功**が、そのまま提出50問全体の期待値を保証しないことをさらに強く示す。特に **守る問題 `N00490` / `86e8e5` と `N03976` の未回収**を残したまま提出した場合、**safe planner が一部問題で利益を出しても全体の false positive や順序依存悪化に負けうる**。
- **`Version 18` は short-eval `13/16` から本番 Public 34** へ繋がり、**`v16D` や `v17CC` よりは local の良さを本番へ転写できた**。したがって **v4 系 baseline-first + 狭い差分**の方向性自体は依然有力で、**「narrow 修正は全部 false positive で死ぬ」とまでは言えない**。ただし **`v4=38` を超えられていない**以上、**`N00559` 1 点を狙う局所修正より、v4 本体の広い安定性の方がまだ優勢**と読むべきである。
- したがって **LB–CV ギャップ**の読みはさらに厳しくすべきで、**局所代表問題の回収成功を過信しない**、**false positive を増やす分岐追加は Public で逆噴射しうる**、**最終的には提出ベースの実測をより強く重み付ける**方針が必要である。

## 結果に関する考察

1. **同じ 8de041 系でも 41 / 38 / 35 / 34 / 33 / 29 と振れる**のは、Discussion で整理されている **問題順 × 動的時間予算 × サンプリング**と整合的。**private 用には「1 本の期待値」**を意識した選定が必要。
2. **ローカル ipynb の `CFG` 照合結果（確定）**: v3 は **`temperature=1.0`**。v4 で **`temperature=0`**、v5 で **`high_problem_timeout` 900→1200**、v6 で **high 戻し + `min_p=0` + `attempts` 10**、v7 で **`early_stop` 4→3**、v8 で **二段階時間 + 検証強化 + 途中 `\boxed{}` 即終了緩和 + 5h 安全化**を同時導入。さらに v11B では **arbitration / parallel review / review stop** を導入し、`light_review_turns=24`、`parallel_review_min_budget=180`、`parallel_review_accept_wait=6`、`heavy_solver_budget_ratio=0.60` 等に調整した。
3. **`temperature=0` 固定で進める場合**の Public 実測ランキングは、依然 **v4 ＞ v5 ＞ v7 ＞ v6 ＞ v8 = v11B**（38＞35＞34＞33＞29=29）。少なくとも現状では、**v4 からの大きな路線変更は Public では未回収**で、最終提出の主戦は引き続き **v4 系の安定性重視**が妥当。
4. **時間の安全性と精度改善を同じ 1 本で同時に追う**と、今回のように Public を大きく落とすリスクがある。5h 安全化は重要だが、**精度検証とは分離**して切り分ける方がよい。
5. **戦略 Notebook の 4 点**は、ハイパラ探索の結果としてではなく **デバッグ対象**が妥当。interactive で **reference 部分実行**し、ベース 8de041 と **差分最小化**で切り分けする。
6. **最上位 41** は public 全体では **中位〜下位寄りの帯**（スナップショットでは 41 付近が **800 台**に例）と推測されるが、**自チームの正確な順位は Kaggle で確認**すること。
7. **`Version9_eval` のローカル検証**では、`reference=8/10` と最低限の解答能力は残っていたが、`heavy_solver_rate` が **reference 1.0 / hard50 0.9**、`heavy_review_rate` が **両方 1.0** と極めて高い。これは **「怪しい問題だけ重くする」設計が実際にはほぼ全問 heavy 化している**ことを示唆する。
8. `light_accept_rate` は **reference 0.10 / hard50 0.22** と低く、`light-reviewer` が screening 後の軽査読として十分に機能していない可能性が高い。現状では **light-reviewer が絞り込めず、heavy-reviewer に流しすぎている**。
9. `avg_elapsed_sec` は **reference 377.6 sec / hard50 263.0 sec**、`avg_python_calls` は **reference 80.5 / hard50 29.64**。特に `reference` での Python 呼び出しと reviewer 系の長文化が大きく、**時間安全性と reviewer 過剰発火が Public 低下の主因候補**である。
10. ただし、`global_time_limit_sec=17400` に対して `Version11` / `Version11B` ともローカル検証 `60` 問を完走できたため、**インフラ起動と評価ハーネス自体は安定化した**。以後の主課題は **起動安定性ではなく、heavy 発火条件と reviewer の軽量化** に移った。
11. **`Version11B` はローカルでは最も筋が良かった**。`reference 8/10`、`hard50 20/50`、約 `3h19m` と、`Version11` の `22/60`・約 `4h44m` を上回った。しかし Public は **29** に留まり、**ローカルの改善が本番で再現されるとは限らない**ことを再確認した。特に **順序依存の時間配分**と **parallel review / arbitration の run 依存性**が疑わしい。
12. **`Version12` の verifier-based blocking は失敗寄り**だった。`reference 6/10`、`hard50 15/50`、約 `3h26m` と `Version11B` から明確に悪化し、`select_answer_block_rate=0.20` に対して `fallback_screening_verifier_rate=0.0` だったため、**危険回答を止める効果より、救える回答を落とした悪影響の方が大きい**と考えられる。
13. **`Version12B` の targeted rescue review も回復幅は限定的**だった。`hard50` は `15/50→17/50` と少し戻したが、`reference` は `6/10→5/10` に下がり、合計でも `22/60` に留まった。`prediction=0` が **13 件**、`low_votes,few_answers` ブロックが **12 件で正答率 0%** だったため、**rescue reviewer を追加しても「候補を落として 0 に流れる」本体問題が残った**とみるべきである。
14. **提出した `Version12C` でも Public は 29** だった。`44-50-let-me-over-cook-8de041-version12C.ipynb` では **fallback kept candidate / rescue reviewer / arbitration 後の handoff** を含む保守を入れていたが、少なくとも今回の提出では **v8 / v11B の 29 帯を抜けられなかった**。よって、**0 落ち対策の追加だけでは足りず、ベース精度か時間配分の問題も並行して疑うべき**である。
15. **`Version13` は「設計方針の失敗」より「実装安定性の失敗」寄り**だった。`v4` 本線回帰 + 限定 `heavy_solver` + `candidate_verifier` という方向自体は妥当だったが、`hard50` 21 問目以降で **`solver_attempts=0` のまま `prediction=0` が連続**したため、**候補比較ロジックを評価する前段でフローが壊れた**。これは **精度比較対象ではなく、まずデバッグ対象**として扱うべきである。
16. **`Version14` は上記デバッグの帰結として、ローカルでは明確に「生き返った」**。`reserved_time` 過大・`problems_remaining` 減算漏れに起因する **`Budget=0` → 求解スキップ**を抑え、**60 問すべてで通常の `solver_attempts` が走った**。その結果、`hard50` の **12/50（v13・後半データ汚染あり）** から **30/50** へ戻り、数学的には **モデルが一気に賢くなった**というより **評価対象として意味のあるサンプルになった**と読むのが妥当。`reference` は引き続き **9/10** で、`dd7f5e` の取りこぼしは **整数答の桁・検算・別解探索**の典型で、パイプライン修復とは独立に残る課題になりうる。
17. **`Version14C` は「失敗 run」ではなく、「v14 より弱いが有効な比較 run」**である。`reference 9/10`・`hard50 28/50`・**37/60**・約 **3h50m**で完走し、**安定性は維持**した一方、**v14 の 39/60 を上回れなかった**。現状の heavy 条件では **誤答回収のリターンより複雑化コストが勝っている**可能性がある。
18. **`Version14C` の最大の教訓は、精度そのものより「観測系の信用性」**である。ログ上は heavy が **17 件**動いているのに summary は **0.0** を返しており、ここを誤読すると「heavy が全く走らなかった」と誤判断する。**候補比較系の実験では、まずロギングと集計の整合を取らないと改善判断がぶれる**。
19. **提出 `Version14` の Public 32 は、「v13 の実装破綻を直した価値はあったが、それだけではトップ帯に届かない」**ことをはっきり示した。**29 帯からは回復**した一方、**v4=38 / v5=35 / v7=34 / v6=33** を超えられていないため、今後は **安定化の恩恵を維持しつつ baseline 精度そのものを押し上げる**必要がある。
20. **数学的な読みとしては、v14 の改善は主に「取りこぼし防止」側で効き、難問の正答密度そのものを押し上げるにはまだ弱い**。このギャップを埋めるには、**heavy を広く足す**よりも、**本当に分岐が必要な問題だけを厳密に拾う gate** と **baseline の最後の検算品質** を優先する方が期待値が高い。
21. **`v14B` の価値は、点数の上積みより「`v4` に近い落ち方で 39/60 を出している」点**にある。reference の誤答が `86e8e5` に揃うなら、**`v14B` は `v4` の強みを比較的保ったまま v14 系の安定化を載せた版**とみなせる。
22. **`Version14D` は `reference 10/10` という明確な前進を出した**が、`effective6 4/6` の中身は **`N03976` 回収と `N00490` 喪失のトレード**であり、本番提出でも **Public 29** に留まった。したがって、**提出候補としてはまだ `v14B` を上回らない**。以後、**reference と有効問題だけで次の戦略を決める比較軸は `v4` vs `v14B` vs `v16D` が主線**、`v14D` は **観測と課題抽出の比較対象**として残すのが合理的である。
23. **`Version16`**: **`v14B` を母体に parallel / arbitration を増やさず**、**狭い StageB 条件でのみ `final_auditor` を 1 回**呼ぶ方針だったが、ローカル `Version16_eval` は **`reference 8/10`, 有効6問 `3/6`, 合計 `36/60`** に留まり、**`final_auditor` も `N00559` 型の改善を示せなかった**。一方で **`Version16D`** は **同じ `v14B` 系のまま `N00559` を回収して `effective6 5/6`** を出し、**改善余地が「監査文言」より「constraint 注入 + heavy gate + 候補比較設計」にあった**こと自体は示した。
24. ただし **提出した `Version16D` の Public は 28** で、**局所改善がそのまま公開50問全体の改善にはならなかった**。この結果から、**`N00559` / 有効6問 / hard50 合計の改善を強く見すぎると、false positive や別分布での悪化を見落とす**と分かる。今後の主線は **`v4` と `v14B`** を中心に置き、**`v16D` は「何が局所的に効いたか」を抽出する診断比較用**に下げるのが妥当である。
25. **`Version17` は full local 合計 `41/60` で最も強く見えた**が、**中身は `reference 10/10` + `守る4問 3/4` + `回収2問 0/2`** だった。特に **`N00559` では planner が空振りし、`N03976` では planner candidate が逆効果**だったため、**planner を入れれば自動的に hard case が改善するわけではない**。今後の `v17` 系は、**総点最大化より `N00559` / `N03976` で何が最終採択を押し切れなかったか** を重視して詰めるべきである。
26. **`Version17CC` の Public 26** は、**safe planner + custom_check + reverse-check** の方向性が **局所的には有効でも、提出本番では未完成**だったことを示す。数学的には **`N00559` 型の 1 ずれ補正には効く**一方、**`N00490` / `86e8e5` のような守る問題や `N03976` 型の誤候補抑制にはまだ弱い**。Kaggler 実務としては、**「短期セットで 1 問直せた」より「公開50問で余計な誤答を増やさない」方を重く見る**べきで、`17CC` は本命ではなく **診断版 / 部分採用候補**に下げるのが妥当である。

## モデル・ベースライン比較（簡易）

| 名称 | 内容 | Public（自己提出） | 備考 |
|------|------|-------------------|------|
| 8de041 派生 | コミュニティ高得点ベースの verbose / 並列 TIR 系 | **41**（v3） | 主戦検討の中心。`temperature=0` 限定なら **v4=38** が暫定ベース。`v8 / v11B / v12C / v14D` は **29**、**`v16D` は 28**、**`v17CC` は 26**、`v13` は **9** で実装破綻寄り。**v14** は **Public 32** で 29 帯からは回復し、ローカル `Version14_eval` でも **39/60**・後半破綻解消を確認。**v14B** も **39/60** で、`reference` の誤答が **`v4` と同じ `86e8e5`**。**v16D** はローカルでは **39/60** かつ **有効6問 `5/6` で `N00559` を回収**したが、**本番 Public 28** で再現せず、現時点では **提出候補より診断比較用**。**v17CC** は short-eval **`13/16`** で 17 系短期最良だったが、**本番 Public 26** でさらに悪化し、**safe planner の局所改善を提出期待値へ転写できなかった**。**v14C** は **37/60** で完走したが `v14` / `v14B` を超えず、heavy 集計には不整合あり。**v14D** は **`reference 10/10`** と観測系改善を出した一方、本番 **Public 29** で **`v14B` の提出優位は崩せていない**。**v16** は **`reference 8/10`, 有効6問 `3/6`, 合計 `36/60`** で、**`final_auditor` の文言強化だけでは `v14B` を超えられなかった** |
| AIMO3_submit_strategy_H100 | 分散低減・多数決優先・低温度 等 | **4**（v2） | 要修正・再検証 |

## これまでに試みたこと（把握範囲）

- 8de041 系の **複数バージョン提出**（v3–v8）。
- ローカル戦略に沿った **別 Notebook（submit_strategy）** の提出（**大幅劣化**）。

## うまくいったこと / いかなかったこと

- **うまくいった**: v3 で **41** を記録。同一アーキテクチャでも再現性のある「良い帯」に乗せる余地あり。
- **うまくいった**: `Version9_eval` で `reference 8/10`、`hard50 17/50`、`60` 問を **約 4h42m** で完走。評価 Notebook の kernel 初期化・時間ログ・heavy 発火ログ取得には成功。
- **うまくいった**: `Version11B_eval` では `reference 8/10`、`hard50 20/50`、`60` 問を **約 3h19m** で完走し、`Version11` より **精度と時間効率の両方**で改善した。
- **うまくいった（ローカル）**: **`Version14_eval` で v13 の後半 `solver_attempts=0` 連発が解消**し、`reference 9/10`・`hard50 30/50`・合計 **39/60**・約 **3h54m** で **`budget_guard_rate=0`** のまま完走した。提出前の **実行安定性**観点では大きな前進。
- **うまくいった（ローカル）**: **`Version14B_eval` も `reference 9/10`・`hard50 30/50`・合計 **39/60**・約 **3h53m**で完走**し、**`v4` と同じ `reference` 取りこぼし (`86e8e5`)** を示した。reference 相関仮説を置くなら、**`v14B` は `v14` より比較価値が高い**。
- **うまくいった（提出）**: **`Version14` は Public 32** で、**v8 / v11B / v12C の 29 帯**や **v13 の 9** からは回復した。**v13 の破綻修復が Public 上でも無意味ではなかった**ことを示す。
- **うまくいった（ローカル）**: **`Version14C_eval` も `reference 9/10`・`hard50 28/50`・合計 **37/60**・約 **3h50m**で完走**し、`v13` 型の後半崩壊は見られなかった。少なくとも **比較実験としては有効な run** を取れている。
- **うまくいった（ローカル）**: **`Version14D_eval` は `reference 10/10`・有効6問 `4/6`・`hard50 26/50`・合計 **36/60**・約 **4h21m52s**で完走**し、**`prediction=0` なし**・**`v14d_*` 集計列が読める** run を取得できた。**heavy gate の観測系修正**という目的では前進。
- **うまくいった（ローカル）**: **`Version16D_eval` は `reference 9/10`・`hard50 30/50`・合計 **39/60**・約 **3h54m43s**で完走**し、**有効6問 `5/6`** を達成した。特に **`N00559` を `1999` で回収**できたのは大きく、**constraint 注入 + heavy gate + 候補比較**の方向性に局所的な実利が出た。
- **うまくいった（ローカル）**: **`Version17_eval` は `reference 10/10`・`hard50 31/50`・合計 **41/60**・約 **4h17m38s**で完走**し、**`prediction=0` なし**・**実行安定性も合格**だった。**full local 合計では現時点の最高値**であり、**`N00490` と `N02457` を守ったまま広い hard50 全体の点を伸ばせた**のは前進である。
- **うまくいった（ローカル）**: **`Version16_eval` は `60/60` 完走・`stop_reason=null`・`prediction=0` なし**で、**実行安定性そのものは合格**だった。`Version14D` より短い **約 `3h49m46s`** で完走しており、監査ロール追加でフローが壊れていない点は確認できた。
- **うまくいった（ローカル）**: **`Version17BB` planner OFF short-eval** は **`reference 10/10`・合計 `12/16`・約 `1h07m55s`** で完走し、**`prediction=0` なし**・**`V17 sandbox band summary` / `V17 scoring detail` のログ確認**にも成功した。**短期診断ノートとしては目的どおり機能**している。
- **うまくいった（ローカル）**: **`Version17CC` short-eval** は **`reference 10/10`・`hard50 3/6`・合計 `13/16`・約 `1h22m18s`** で完走し、**`prediction=0` なし**・**`custom_check summary` 4 件**を確認した。**`N00559` と `N02457` を回収**し、**17BB OFF/ON を上回る短期結果**になった点は前進である。
- **いかなかった**: v4/v5/**v6**/**v7**/**v8** の低下（v8 は **29**・二段階時間/検証強化/5h 安全化の複合変更）、**v11B と提出実体の v12C と提出した `Version14D` は Public 29**、**提出した `Version16D` は Public 28**、**提出した `Version17CC` は Public 26** に留まり、さらに **`Version13` は Public 9 まで崩れ**、`reference 9/10` に対して `hard50 12/50`・後半大量 `0` と **実行フロー破綻疑い**を示したこと、**提出した `Version14` も Public 32 で v4=38 を超えられなかった**こと、戦略版の **4**（インフラ or 実装バグ優先で調査）、`Version9_eval` での **heavy-reviewer 全問発火**・`light-reviewer` の低 accept 率、**`Version12_eval` の verifier 強化で `21/60` まで悪化**したこと、さらに **`Version12B_eval` でも `22/60` に留まり `Version11B` を回復できなかった**こと、**`Version14C_eval` で heavy の生ログと summary 集計が食い違い、観測系のままでは改善判断がぶれる**こと、**`Version14D` は `reference 10/10` にもかかわらず Public 29 で、heavy を開いた `N00490` / `N00559` を回収できず、gate の追加だけでは提出価値のある改善に届かなかった**こと、さらに **`Version16_eval` も `reference 8/10`, 有効6問 `3/6` に留まり、`final_auditor` が `N00559` 型の改善を示せなかった**こと、**`Version16D` もローカル `39/60`・有効6問 `5/6` に反して Public 28 で、局所改善を公開50問へ転写できなかった**こと、**`Version17BB` planner ON も `reference 10/10` を維持した一方で hard50 が `1/6` まで落ち、planner は起動しても `custom_check` が 0 件で式生成ベースの検証へ繋がらなかった**こと、そして **`Version17CC` も short-eval `13/16` の改善を示しながら本番 Public 26 に沈み、safe planner + custom_check の局所改善が提出全体の期待値を保証しないことを再確認した**こと。加えて **`Version16D_eval` は内容自体は強い一方、dataset summary の `heavy_solver_rate=0.0` が生ログと食い違っており、heavy 集計列の解釈には引き続き注意が必要**。

## 現在の最善アプローチ（方針）

上記 **「戦略」** と同一線上で運用する。

- **ベースライン**: 全体では **v3（41）**。**`temperature=0` 継続なら実測では v4（38）が最良**。v8 / v11B / **v12C / v14D** は **29**、**v16D は 28**、**v17CC は 26**、**v13 は 9**、**提出した v14 は 32** で **29 帯からは回復したが v4 / v5 / v7 / v6 は未超過**。未提出版では **`v14B`** が **`39/60` + `reference miss=86e8e5`** で長く最有力で、**`v16D`** はローカルでは並んだものの **本番 Public 28** で後退した。今回 **`Version17` full-eval** は **`reference 10/10`, `hard50 31/50`, 合計 `41/60`** と full local 合計では最良だったが、**有効6問は `3/6`** で、**hard50 側 `86e8e5` / `N00559` / `N03976`** を落とした。さらに **`Version17CC`** は short では **`13/16`** まで改善したのに **本番 Public 26** で、**safe planner の局所改善を提出期待値へ転写できなかった**。つまり **広い local 総点も短期 guard 改善も、そのまま本番主線の根拠にはならない**。**`Version17BB` planner OFF / ON** はどちらも **`reference 10/10`** と **V17 観測ログ確認**には使えるが、**hard50 は OFF が `2/6`、ON が `1/6`** で弱かった。したがって、今後の主比較軸は **`v4`** と **`v14B`** を中心に置き、**`v17` / `17CC` は提出候補ではなく診断版**, **`v16D` は局所改善メカニズム**, **`17BB` は planner / sandbox / scoring の短期診断**として使い分けるのが妥当である。
- **戦略版 Notebook**: 原因特定まで **本番投入を保留**。直す場合は **v3 と推論経路を 1 ステップずつ揃える**。
- **ローカル評価の使い方**: `Version9_eval` / `Version11_eval` / `Version11B_eval` / `Version12_eval` / `Version12B_eval` / **`Version13_eval` / `Version14_eval`** は本番スコア推定ではなく、**heavy-solver / heavy-reviewer / parallel review / verifier / rescue の発火率・時間消費・採用経路の確認**に使う。`Version11B` でローカル改善が見えても Public は伸びず、`Version12B` でも局所救済だけでは回復幅が小さかったため、次は **ローカルスコアそのもの**より **0 落ち抑制・candidate handoff 修正・run 間安定性** を重視する。**`Version14_eval` は v13 比で「後半が死ぬ」系のバグ検出に特に有効だった**。

### Private 向けローカル検証基準

- **第1ゲートは実行健全性**: `60/60` 完走、`stop_reason=null`、`prediction=0` なし、後半の `solver_attempts=0` 連発なしを満たさない版は、点数を見ずに不採用とする。**Private は 2 回実行**のため、単発精度より **壊れないこと**を優先する。
- **`reference` は総点より落ち方を重視**: 目安は **`reference >= 9/10`**。ただし **`10/10` だけで採用しない**。`v4` / `v14B` のような **強い版と近い落ち方**を高く評価し、`reference` 単体の満点は補助指標として扱う。
- **有効6問は `守る4問` と `回収2問` に分けて評価**: `IMO081`, `86e8e5`, `N00490`, `N02457` は **守る問題**、`N00559`, `N03976` は **回収問題**とする。**守る問題を壊してまで回収問題を増やした版は Private 期待値が低い**。特に **`N00490` を落とす版は強く減点**する。
- **heavy / verifier 系は「動いたか」ではなく「効いたか」で見る**: `heavy_solver_rate` や `verifier_invoked_rate` は診断用。採用判断では **`switch_to_heavy_rate` / `heavy_helped_rate` / `baseline_kept_after_verifier_rate`** を優先し、**分岐を増やしたのに最終採択が改善しない版は不採用寄り**とする。
- **最終採用は単発 max ではなく複数 run の下振れで決める**: Public は 1 回、Private は 2 回実行なので、**最高点より最低点と平均点**を重視する。run 間で大きく揺れる版より、**baseline-first で安定して守れる版**を優先する。

### 実務上の採用ルール

1. **Gate 0**: `60/60` 完走、`prediction=0` なし、後半破綻なし。
2. **Gate 1**: `reference >= 9/10`。
3. **Gate 2**: 守る4問で **baseline 以上**。できれば `4/4`、最低でも `3/4`。
4. **Gate 3**: **`N00490` を落とした版は原則不採用**。
5. **Gate 4**: `N00559` / `N03976` の回収は加点。ただし守る問題を壊したら無効。
6. **Gate 5**: heavy / final reviewer 系は **実際に回収へ寄与した場合のみ**加点。

## 学んだ教訓・特定された問題

- **public の 1 発スコアだけ**で優劣を決めにくい（複数 run または安定性指標が欲しい）。
- **private は 1 本選定**なので、**max LB ハンティング**と **最終提出の堅さ**のバランスが必要（Discussion: Simon / Fabian ほか）。
- **hard50 のような難問セット**は、絶対精度よりも **heavy 発火率・時間・採用経路**を見る用途に向く。
- `EXP/reference_effective_problem_comparison.md` に、**`reference 10問` と `hard50` の有効6問だけを使った横比較表**を作成した。`Version14D_eval` と本番 **Public 29** を併読すると、**`v14D` は `reference 10/10` だが有効6問は `v14B` と同点 `4/6`** で、**`N00490` 喪失と `N03976` 回収のトレード**だった。一方で **`v16D` は `reference 9/10`, 有効6問 `5/6`** で、**`N00559` 回収と守る4問維持**を両立したが、**本番 Public 28** だった。したがって、**有効6問だけでは提出期待値を過大評価しうる**。以後は **`v4` / `v14B` を主線**に置き、`v16D` は **heavy 回収ロジックの課題抽出**に使う。
- `EXP/reference_effective_problem_comparison.md` に、**`reference 10問` と `hard50` の有効6問だけを使った横比較表**を作成した。`Version16_eval` 反映後の読みでは、**`v16` は `reference 8/10`, 有効6問 `3/6`** で、**`IMO081` / `86e8e5` を壊し、`N00559` も未回収**だった。`final_auditor` は `86e8e5` で監査発火しても誤答維持、`N00559` では StageB が発火しなかったため、**文言強化だけでは Private 向け改善にならない**ことが分かった。
- **Private 向けのローカル基準**としては、**`reference` 総点最大化より `壊れないこと`・`守る問題を守ること`・`heavy が実際に効いていること`** を優先する。今回の `v14D` で **`reference 10/10` + Public 29** が出たため、以後は **安定性 → 守る4問 → 回収2問 → heavy 実効性** の順で評価する。
- **heavy-reviewer を全問に近く発火させる設計**は、`reference 8/10` のような部分的成功があっても Public ではコスト過多になりやすい。
- **parallel review / arbitration のような高度な分岐**は、ローカルの sanity set では効いて見えても、本番では分布差や順序依存のため期待ほど回収できない可能性がある。
- **防御 verifier を単独で強めるだけ**では、`select_answer` 系や弱票ケースで recall を削りやすい。**blocked 後に救済が刺さらない設計は、ローカルでも明確に悪化しうる**。
- **rescue reviewer を足すだけ**でも十分ではなかった。今回の `Version12B` では **発火率が低すぎる**うえ、**採用された救済も正答回復に寄与しなかった**ため、改善対象は reviewer の追加より **candidate handoff と final answer への受け渡し** にある可能性が高い。
- **candidate handoff / fallback の補強を入れた提出実体 `v12C` でも Public は 29** だったため、handoff 修正は必要条件でも **十分条件ではない**。今後は **ベース精度・時間配分・分岐発火条件**の寄与をまとめて切り分ける必要がある。
- **`Version13` のように途中から `solver_attempts=0` が連続するケース**は、ハイパラの優劣ではなく **提出物の実行安定性バグ**として扱うべきである。こうした run は Private 期待値が極端に低いため、以降は **フル実行で後半の `0` 多発有無**を必須確認項目に加える。**`Version14` は同じチェックを通過したローカル例**として、`reserved_time` / `problems_remaining` / `budget<=0` 分岐の見直しが効いた。

## 今後の実験の提案

1. Kaggle で **自チームの Leaderboard 順位**を確認し、`hyperparameter-table.md` の「全参加者中順位」を更新する。
2. `Version9_eval` の結果を踏まえ、**light-reviewer の accept 率改善**または **heavy-reviewer 発火条件の厳格化**を最優先で検討する。
3. `Version9_eval` と同じ評価 Notebook で、**reference のみ**・**hard50 のみ**を分けて再実行し、どの条件で heavy が発火しているかを個別に確認する。
4. **8de041 v8 / v11B / v12C / v14D** は Public **29**、**v16D は 28**、**v13 は 9**、**v14 は 32** だった。よって、提出候補は引き続き **v4 起点で 1 変更のみ**を原則としつつ、別軸で **v14 系の安定化を維持したまま baseline 精度を上げる**比較を続ける。現時点の主候補は **`v4` と `v14B`** であり、**`v16D` は本命ではなく診断比較用**に下げる。次に `v16` 系を触るなら、目的は **提出候補の昇格**ではなく **「constraint 注入のどこが局所的には効いて、本番全体では何を壊したか」を切り分けること**である。`v16E` を `v16D` 基準で比べる場合も、見るべき点は **reference 維持**, **有効問題 subset の正解維持/回収**, **`N03976` を戻しつつ `N00559` を保持できるか**, **0 落ちなし**, **そして Public 悪化要因を説明できるか** の5つ。
5. 余力があれば `local_validation.py` + 自前 JSONL で **run 間分散**を記録し、EXP_SUMMARY の **LB–オフライン**欄を継続拡充する。
6. **`Version12` / `Version12B` はともに不採用寄り**とし、次は **`Version12C` のように `heavy_solver_top_answer` の handoff 欠落、`uncertain fallback`、`0` 落ち分岐を直接直す方向**を優先する。`rescue reviewer` の再強化は、その本体修正後に限定的に再評価する。

## 失敗実験（記録）

- **AIMO3_submit_strategy_H100 v2（Public 4）**  
  - **中止理由**: スコアが実用レベルに達せず（要因調査前）。  
  - **学んだこと**: 戦略変更は **動くベースライン**上で段階的に入れる。  
  - **提言**: OOM・サーバ起動・`predict` 経路をログで確認後に再提出。
