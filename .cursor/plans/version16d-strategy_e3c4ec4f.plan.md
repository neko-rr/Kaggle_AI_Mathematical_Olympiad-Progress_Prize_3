---
name: version16d-strategy
overview: "`Version16D` は `v14B` の安定 baseline を主軸に、`v14D` の観測ログと `v16` 系の最小限の候補比較改善だけを残す。目標は、`N00559` のような 1 ずれ回収を狙いつつ、`IMO081` / `86e8e5` / `N00490` / `N02457` を壊さない Private 志向の構成にする。"
todos:
  - id: choose-v16d-base
    content: "`v14B` を母体にし、`v14D` から観測ログだけ残す方針で Version16D の骨格を決める"
    status: completed
  - id: design-offbyone-compare
    content: "`N00559` 型の `baseline vs heavy` 1差専用 deterministic comparator の条件と採択規則を設計する"
    status: completed
  - id: narrow-final-audit
    content: final_auditor を広い tight race 用ではなく off-by-one 専用の狭い最終検査へ再定義する
    status: completed
  - id: reuse-constraint-injection
    content: "`v16C` の rerank は捨て、必要なら `v14D` 型の constraint prompt injection を heavy/verifier にだけ戻す"
    status: completed
  - id: define-v16d-eval
    content: Version16D のローカル検証ゲートを守る4問・回収2問・発火ログ中心で確定する
    status: completed
isProject: false
---

# Version16D 戦略計画

## まず確認できたこと
- **最も強い土台**は [v14B 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\未提出\44-50-let-me-over-cook-8de041-version14B.ipynb) の **baseline-first** です。`reference 9/10`、effective6 `4/6`、`N00490` を守れており、heavy や review に依存しません。
- [v14D 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\44-50-let-me-over-cook-8de041-version14D.ipynb) は **観測性**が良く、`reference 10/10` を達成しましたが、heavy は **`switch_to_heavy=0` / `heavy_helped=0`** で、Private 改善の証拠は弱いです。
- [v16 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\未提出\44-50-let-me-over-cook-8de041-version16.ipynb) の **StageB + final_auditor** は発火自体はしますが、`N00559` の回収には届いていません。
- [v16B 生成スクリプト](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16bc_notebooks.py) の **neighbor tie-break** は、今回の run では **採択変更 0 件**でした。主因は `skipped_python_errors` と `skipped_gate` です。
- **`v16C` の constraint rerank は現時点で不採用候補**です。`constraint_rerank` / `constraint_audit_skip` の有効発火ログが見えず、effective6 が `2/6` まで悪化しました。

## 発火機構とプロンプトの整理
- **heavy_solver 発火**:
  - `top_votes <= 1`
  - `vote_margin <= 0`
  - `candidate_count >= 3`
  - `score_gap_ratio < 0.08`
  - `python_error_flag and candidate_count >= 2`
  - さらに時間・残問題数 gate を満たすと実行
- **candidate_verifier 発火**:
  - `heavy_candidate is not None` かつ `heavy_candidate != top_answer`
  - 現状は **UNCERTAIN なら baseline 維持**なので、`N00559` のように heavy が `1999` を出しても `2000` が残りやすいです。
- **final_auditor 発火**:
  - `off_by_one_race`
  - `tight_race`
  - `python_error_high_vote`
  - ただし発火しても **`kept_uncertain` で何も変わらない**ケースが多いです。
- **prompt と仕組みの役割**:
  - `solver` prompt は **一般 sanity check** には効いても、今回の主問題では決定打になっていません。
  - `heavy_solver` / `candidate_verifier` / `final_auditor` は **発火時の比較対象**として意味がありますが、改善の本体は **prompt 単体ではなく採択規則と gate** です。
  - `v14D` のような **constraint 注入を heavy/verifier prompt に渡す設計**は、`v16C` のような **後段 rerank** より安全です。
- **dormant なもの**:
  - `rescue_reviewer` は `v14/v16` の active solve path では実質未使用です。
  - `v16B/v16C` の deterministic 層も、今の条件ではほぼ dormant です。

## Version16D の基本方針
- **母体は `v14B`** にする。
- **`v14D` の観測ログ**は残す。
- **`v16C` の post-hoc constraint rerank は入れない**。
- **`v16B` の neighbor tie-break はそのままではなく、`N00559` 専用に絞って再設計**する。
- **prompt より採択規則と gate を優先して直す**。

## Version16D で組み合わせるべき良い部分
### 残すもの
- [v14B 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\未提出\44-50-let-me-over-cook-8de041-version14B.ipynb) の **baseline-first** の最終選択
- [v14D 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\44-50-let-me-over-cook-8de041-version14D.ipynb) の **観測項目**と、必要なら **constraint を prompt に注入する考え方**
- [v16 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\未提出\44-50-let-me-over-cook-8de041-version16.ipynb) の **StageB / final_auditor の骨格**

### 外すもの
- [v16C 実装元](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16bc_notebooks.py) の **constraint rerank / constraint_audit_skip**
- 発火しても採択に効かない広すぎる deterministic 層

## Version16D の具体策
### 1. `N00559` 専用の deterministic comparator を作る
- 近傍 tie-break を **`python_errors` 全面スキップ**から見直す。
- ただし広げすぎず、以下のような **狭い条件**に限定する。
  - `heavy_candidate` が存在する
  - `heavy_candidate != top_answer`
  - `abs(heavy_candidate - top_answer) == 1`
  - `candidate_verifier == uncertain`
- この場合だけ、**baseline と heavy の 2 候補限定 deterministic compare** を追加する。
- ここでは `scored_answers` の近傍全体ではなく、**`top_answer` vs `heavy_candidate` の局所決定**に寄せる。

### 2. final_auditor は「最後の広い監査」ではなく「狭い 1 ずれ検査」に落とす
- `v16` の final_auditor は **広すぎて kept_uncertain が多い**です。
- `Version16D` では、final_auditor を呼ぶ条件を次に絞る。
  - `abs(candidateA - candidateB) == 1`
  - `candidate_verifier == uncertain`
  - `vote_margin` が小さい
- つまり **off-by-one 専用の最終比較**に限定し、一般 tight race には使わない。

### 3. constraint は rerank ではなく prompt 注入側に戻す
- `v16C` のように **answer list を後から並べ替える**のではなく、`v14D` 方式に近く **heavy_solver` / `candidate_verifier` の custom prompt に constraint ブロックを入れる**。
- 効果がありそうな対象だけに限定する。
  - remainder / modulo
  - parity
  - obvious answer range
- これにより **false positive を後段で強制採択する形を避ける**。

### 4. heavy gate は `v14D` と `v16` の中間にする
- `v16` の heavy gate は `candidate_count >= 3` で広く開きやすいです。
- `v14D` の **uncertainty compound gate** を参考にしつつ、`N00559` 型の **adjacent disagreement** を明示的に加える。
- 目標は「heavy を増やす」ではなく、**heavy が本当に比較価値のある問題だけに使う**ことです。

### 5. 評価は single run の総点ではなく、まず effective6 を優先
- `Version16D` の採否は [VERSION16BC_EVAL_GATES](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION16BC_EVAL_GATES.md) を踏襲しつつ、優先度を明確にする。
1. `60/60` 完走、`prediction=0` なし
2. 守る4問: `IMO081` / `86e8e5` / `N00490` / `N02457`
3. 回収2問: `N00559` / `N03976`
4. `reference >= 9/10`
5. `heavy_helped` / deterministic compare / final_auditor が **どこで最終回答を変えたか**

## 実装対象の中心ファイル
- [v14B 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\未提出\44-50-let-me-over-cook-8de041-version14B.ipynb)
- [v14D 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\44-50-let-me-over-cook-8de041-version14D.ipynb)
- [v16 提出ノート](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\未提出\44-50-let-me-over-cook-8de041-version16.ipynb)
- [v16B/v16C 生成スクリプト](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16bc_notebooks.py)
- [EXP_SUMMARY](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\EXP_SUMMARY.md)
- [reference_effective_problem_comparison](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\reference_effective_problem_comparison.md)

## 設計図
```mermaid
flowchart TD
    base[v14BBaseline]
    heavyGate[v16DHeavyGate]
    heavy[HeavySolver]
    verifier[CandidateVerifier]
    offByOne[DeterministicOffByOneComparator]
    finalAudit[NarrowFinalAuditor]
    finalPick[FinalCandidate]

    base --> heavyGate
    heavyGate -->|"highValueUncertainCase"| heavy
    heavy --> verifier
    verifier -->|"uncertain and absDiff==1"| offByOne
    offByOne -->|"still unresolved"| finalAudit
    verifier -->|"accept or reject clear"| finalPick
    finalAudit --> finalPick
```

## 判断
- **仕組みで解くべきもの**:
  - `N00559` 型の 1 ずれ
  - heavy と baseline が近い値で割れるケース
  - 守る4問を壊さない gate 設計
- **プロンプトで補助すべきもの**:
  - modulo / parity / range の明示
  - final_auditor の「1 ずれ比較」の指示
- **条件パラメータで詰めるべきもの**:
  - heavy gate の幅
  - candidate_verifier 後に deterministic compare を入れる条件
  - final_auditor を呼ぶ条件の狭さ

## 推奨結論
- **Version16D は `v14B` ベース + `v14D` の観測 + `v16` の狭い StageB + `N00559` 専用 comparator** で組む。
- **`v16C` の rerank は採らない**。
- **大域的な prompt 強化ではなく、局所条件の deterministic compare を作る**のが最も期待値が高い。