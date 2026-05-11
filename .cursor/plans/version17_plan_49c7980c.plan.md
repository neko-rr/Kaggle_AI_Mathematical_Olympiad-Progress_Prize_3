---
name: version17 plan
overview: Version17 を 16D 追加版ではなく、LLM を主解答者から外して Python 解法設計者として使う新系統として組み立て直す計画です。自然言語の長い推論より Python に時間を配り、近傍探索・条件判定・部分探索・全数探索で答えを取りにいく構成を主軸にします。
todos:
  - id: define-v17-architecture
    content: Version17 を『LLM解答中心』ではなく『LLMが Python 解法と探索計画を出す』新アーキテクチャとして定義する
    status: completed
  - id: design-python-first-pipeline
    content: solver / planner / verifier それぞれで Python 実行を主役にする推論フローを設計する
    status: completed
  - id: design-template-library
    content: Python 解法テンプレ群と JSON パラメータ仕様を新規定義する
    status: completed
  - id: design-scoring-runtime
    content: Python 検証結果を中心に候補を採択する scoring と runtime 予算配分を設計する
    status: completed
  - id: define-v17-eval-gates
    content: Version17 用のローカル評価ゲートを『守る問題群 + Python 実効性』中心に再定義する
    status: completed
isProject: false
---

# Version17 再構成計画

## 目的
- Version17 は [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16d_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16d_notebooks.py) の単純延長ではなく、**別思想の新系統**として設計する。
- 中心思想は次の 3 点に置く。
  - **LLM は答えを出す役ではなく、Python 解法を設計する役**
  - **答えの採択根拠は自然言語の説得力ではなく、Python 検証結果**
  - **時間は LLM の長文推論より Python 探索・検証に優先配分**
- Version17 の最終採択ポリシーは次で固定する。
  - **Python 検証結果 + スコアリングで、少しでも正答確率が高い候補を選ぶ**
  - **自動 `0` 回答は、候補が 0 個のときだけ最終安全弁として残す**

## Version17 の基本思想

### 1. LLM の役割を変える
- 現状の `solver` / `heavy_solver` は、自然言語でかなり答えまで押し切ろうとしている。
- Version17 では LLM に期待する役割を次へ縮める。
  - 問題構造の分類
  - 有効そうな探索方針の選択
  - Python 解法テンプレの選択
  - JSON パラメータの生成
  - Python 実行結果の要約
- つまり **「LLM が答える」ではなく「LLM が Python で答えを取りに行く」**設計にする。

### 2. Python の役割を上げる
- Python を補助ツールではなく、**最終候補の主要生成器**にする。
- 特に次の処理を Python 主体へ寄せる。
  - 近傍探索
  - 条件判定関数による候補ふるい
  - 部分探索
  - 全数探索
  - 候補の代入検証
  - modulo / parity / range / divisibility / count の検算

### 3. 自然言語 reviewer の役割を下げる
- `final_auditor` 的な自然言語の追加監査は、Version17 では主役にしない。
- reviewer / verifier は残すとしても、**Python を実行するための薄いオーケストレータ**へ寄せる。
- `UNCERTAIN` や曖昧なコメントで時間を消費する流れは避ける。

## 新アーキテクチャ案

```mermaid
flowchart TD
    problem[Problem]
    classifier[LLMClassifier]
    templatePicker[TemplatePicker]
    jsonPlan[JsonPlan]
    pySolver[PythonSolver]
    pyVerifier[PythonVerifier]
    scoreLayer[ScoreLayer]
    finalPick[FinalPick]

    problem --> classifier
    classifier --> templatePicker
    templatePicker --> jsonPlan
    jsonPlan --> pySolver
    pySolver --> pyVerifier
    pyVerifier --> scoreLayer
    scoreLayer --> finalPick
```

### 各段の役割
- `LLMClassifier`
  - 問題を「全探索向き」「近傍探索向き」「式変形後に候補検証向き」などへ分類
- `TemplatePicker`
  - 適切な Python テンプレを選ぶ
- `JsonPlan`
  - Python に渡すパラメータを JSON で作る
- `PythonSolver`
  - 候補生成・探索実行
- `PythonVerifier`
  - 生成候補の条件判定・順位付け
- `ScoreLayer`
  - Python で得た根拠に重みを付けて採択

## 変更の主軸

### 1. Version17 を新規 builder で生成する
- 新規スクリプト候補:
  - [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version17_notebooks.py)
- 参照元:
  - [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16d_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16d_notebooks.py)
  - [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16e_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16e_notebooks.py)
- 方針:
  - `_version17_solve_problem` を新設し、solve セル内で **planner -> python solve -> python verify -> scoring** の流れを定義する
  - submit notebook と eval notebook を同時生成する
  - eval 側 guard は `solve_problem` だけでなく、**Python-first role config** と `CFG.v17_*` を確認する

### 2. LLM answer generation を planner 型へ置換する
- 主変更箇所:
  - [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\44-50-let-me-over-cook-8de041-version16D.ipynb](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\44-50-let-me-over-cook-8de041-version16D.ipynb) の solve セル相当部分
- 設計方針:
  - `solver` は自然言語で最終答案を出すのではなく、**どの Python テンプレを選ぶべきか**を返す
  - 出力形式は JSON を基本にする
  - 例:
    - `template_name`
    - `search_space`
    - `candidate_hint`
    - `constraints`
    - `need_local_search`
    - `need_bruteforce`

### 3. Python テンプレライブラリを主戦力にする
- Version17 で持つテンプレ候補:
  - 近傍探索テンプレ
  - 部分探索テンプレ
  - 全数探索テンプレ
  - 条件判定関数テンプレ
  - 候補比較テンプレ
  - 剰余 / 偶奇 / 範囲 / 単調性チェックテンプレ
  - 連立条件フィルタテンプレ
- すべて **JSON 代入前提**にして、Python コード生成の自由度を下げる
- これにより
  - コードの不安定さ
  - 無駄な長文思考
  - Python 呼び出しごとの品質ばらつき
  を抑える

### 4. Python の実行優先順位を上げる runtime 設計にする
- Version17 では LLM ターン数を抑え、Python 実行予算を厚くする
- 方針:
  - baseline phase でも Python を早めに許可する
  - heavy phase は「より長く考える」ではなく「より広く探索する」にする
  - final verification も自然言語 review ではなく Python 条件判定を優先
- `CFG.v17_*` で持たせたいもの:
  - planner turns 上限
  - Python template 実行回数上限
  - 近傍探索幅
  - 部分探索 budget
  - 全探索許可条件
  - 候補再検証回数

### 5. scoring を Python 根拠中心に組み直す
- scoring は残すが、中心は LLM 評価ではなく **Python で観測できた事実**に置く
- 例:
  - 条件を何個満たしたか
  - 反例が見つかったか
  - 近傍でより良い候補があるか
  - 全探索済みであるか
  - 候補が複数テンプレで再現したか
- `UNCERTAIN` のような自然言語 verdict は補助に下げる
- 採択方針:
  - **Python で肯定根拠が強い候補を優先**
  - **自然言語だけ強い候補は下げる**
  - baseline 候補にも Python で最低限の検算を掛ける
  - 候補が 1 個以上ある限り **`0` をデフォルト採択しない**
  - 最終的には **候補集合の中で最も確率が高いものを必ず 1 つ返す**
- 明示的に廃止するもの:
  - `few_answers` や `low_votes` を理由にした **自動 `0` フォールバック**
  - 「安全のため `0`」という保守的停止
  - Python 未検証を理由とした **即 `0` 返却**
- 代替方針:
  - 候補が少ない場合でも **既存候補へ追加 Python 検証**を掛ける
  - 候補が 1 つしかなくても **近傍探索・条件判定・簡易 brute force** で補強する
  - 候補の確度が低い場合でも **スコア最上位を返す**
  - `0` は **LLM / scorer / verifier の評価対象に入れず**、**候補集合が空のときだけ最後に返す**

### 6. role を Python-first に再設計する
- 想定ロール:
  - `planner`
    - 問題分類とテンプレ選択のみ担当
  - `python_solver`
    - 候補生成・探索担当
  - `python_verifier`
    - 条件判定・候補比較担当
  - `fallback_reasoner`
    - Python で詰まったときだけ短く使う保険ロール
- 重要判断:
  - `final_auditor` は主役から外す
  - `candidate_verifier` も自然言語 verdict ではなく、**Python 実行結果をまとめる役**へ寄せる

### 7. Version17 のローカル評価基準を作り直す
- 参照資料:
  - [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\local_lb_inferred_problem_groups.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\local_lb_inferred_problem_groups.md)
  - [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION16D_EVAL_GATES.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION16D_EVAL_GATES.md)
- 判定順:
  1. 完走、`prediction=0` なし、後半破綻なし
  2. 守る問題群 `IMO081` / `N00490` / `N02457` を維持
  3. `86e8e5` / `dd7f5e` の質感確認
  4. `N00559` / `N03976` の回収は加点
  5. Python 探索が **実際に採択改善へ寄与したか** を確認
- 追加の必須確認:
  - **`few_answers` / `low_votes` / `UNCERTAIN` を理由にした自動 `0` 採択経路が存在しない**
  - `prediction=0` が出た場合、それは **候補集合が空だった最後の安全弁だけ**である
- 追加ログ:
  - 使用テンプレ名
  - JSON plan
  - Python 実行成功/失敗
  - 近傍探索で候補が変わったか
  - 部分探索 / 全数探索で絞れたか
  - 最終採択の score 内訳

### 8. 実装は段階導入にする
- Phase 1:
  - planner + Python テンプレ 1〜2 本で動く最小 Version17 を作る
- Phase 2:
  - 近傍探索テンプレと条件判定テンプレを追加
- Phase 3:
  - 部分探索 / bounded brute force を heavy 系へ追加
- Phase 4:
  - 全数探索を許す条件を限定導入
- こうすることで、**どの層が本当に効いたか** を見失わないようにする

## 重要ファイル
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16d_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16d_notebooks.py)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16e_notebooks.py](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version16e_notebooks.py)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\44-50-let-me-over-cook-8de041-version16D.ipynb](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\44-50-let-me-over-cook-8de041-version16D.ipynb)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\local_lb_inferred_problem_groups.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\local_lb_inferred_problem_groups.md)
- [20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION16D_EVAL_GATES.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\VERSION16D_EVAL_GATES.md)

## リスク
- Python 探索を広げすぎると、時間だけ使って候補が増えない危険がある
- テンプレを増やしすぎると、運用が複雑化してかえって失敗する
- LLM の planner が曖昧な JSON を出すと、Python 実行品質まで崩れる
- `N00559` のような診断価値の高い問題に引っ張られすぎると、`N00490` や `IMO081` を壊す危険がある
- `0` を候補評価から外して最後の安全弁に限定するため、**候補集合を空にしない探索設計**と **低確率候補の序列付け品質**がより重要になる

## 実装後の確認項目
- Version17 submit/eval notebook が再生成できること
- eval guard が `solve_problem` と `v17` の role config を正しく見ていること
- ローカルで `60/60` 完走し、`prediction=0` がないこと
- 守る問題群を落としていないこと
- Python テンプレが実際に使われ、空回りしていないこと
- 自然言語 verdict ではなく、Python 根拠で最終採択できていること
- `0` は **候補 0 件時の最終安全弁にのみ残り**、通常の最終候補は常に scoring から選ばれていること