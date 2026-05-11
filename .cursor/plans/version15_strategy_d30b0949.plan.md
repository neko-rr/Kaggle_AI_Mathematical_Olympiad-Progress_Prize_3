---
name: Version15 strategy
overview: Version15 は `v14B` を母体に、baseline-first の安定性を維持したまま、`v11B` が回収できた一部ケースだけを低コストで拾う方針で設計する。主目的は Public/private の期待値改善であり、heavy の広域化ではなく、最終選択と限定的な再確認の質を上げる。
todos:
  - id: freeze-v14d-baseline-comparison
    content: Version14D のローカル結果を `reference 10問 + 有効6問` で v14B と比較し、Version15 の出発点を確定する
    status: completed
  - id: design-minimal-correction-gate
    content: v11B の回収要素を分解し、baseline-first を壊さない one-shot correction 分岐の条件を定義する
    status: completed
  - id: implement-v15-from-v14b
    content: Version15 は v14B 母体に 1 変更だけ加える形で設計し、parallel/arbitration 系は持ち込まない
    status: completed
  - id: evaluate-with-effective6-first
    content: Version15 の採否は hard50 総点より先に `reference` と有効6問の維持・回収で判断する
    status: completed
  - id: promote-safe-telemetry-only
    content: v14D 由来の要素は観測ログと late-stage stability に限定して取り込み、重い gate や強い constraint 変換は後回しにする
    status: completed
isProject: false
---

# Version15 戦略案

## 目標
- 第一目標は **`v4` / `v14B` 型の baseline-first 安定性を守る**こと。
- 第二目標は **`N00559` のような 1 ずれ・候補比較で回収できる問題だけを限定的に拾う**こと。
- `reference` と [reference_effective_problem_comparison.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\reference_effective_problem_comparison.md) の読みから、**heavy を広げる戦略は避ける**。

## reference 10問の読み
- **安定に取れている問題**: `26de63`, `42d360`, `92ba6a`, `9c1c5f` は全版またはほぼ全版で安定しており、Version15 では変更影響を最小化する対象。
- **ゼロ落ち監視問題**: `0e644e`, `424e18`, `641659` は `v11` / `v12` 系で `0` や明確な破綻が出ている。Version15 では **防御しすぎ・分岐しすぎで落とさない**ことを優先する。
- **最終選択・検算品質の監視問題**: `dd7f5e` は `v14` が `44` に落ちており、**baseline reasoning の質だけでなく final selection / last check** が重要。
- **最重要の難所**: `86e8e5` は版ごとの揺れが大きく、reference 相関の中心。ここを狙って全体を複雑化しすぎると期待値を落としやすいため、Version15 では **主ターゲットではなく副次ターゲット**に置く。
- **reference から見える方針**: 10/10 を目指すにしても、まずは **0 落ち防止 + 最終選択の改善 + 境界検算の補強** を優先し、その後に `86e8e5` のような難所へ進む。

## ベースライン選定
- Version15 の母体は [44-50-let-me-over-cook-8de041-version14b-eval.ipynb](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My _submitted_notebook\検証用ノートブック\44-50-let-me-over-cook-8de041-version14b-eval.ipynb) 相当の `v14B` に置く。
- 理由は、`EXP_SUMMARY.md` と比較メモの両方で **`v14B` は `39/60` かつ `reference` の落とし方が `v4` と一致**しており、現状もっとも「v4 の強みを残した安定 challenger」だから。
- `v14D` の全部を継ぐのではなく、**観測と安全化だけを借りる**。

## Version15 の設計方針
- **残すもの**
- `v14B` の baseline-first 本体。
- `v14D` の観測系ログ思想。特に `heavy gate reason`、`switch evidence`、`baseline kept reason` のような診断ログ。
- `late_stage_stability` の考え方。終盤や safe time が厳しいときは heavy を抑える。

- **入れないもの**
- `v11B` 型の広い `parallel_review` / `arbitration` 常用。
- `v12` 系の防御 verifier 強化や rescue 追加中心の設計。
- `v14D` の重い条件分岐をそのまま全量移植すること。

- **新しく入れるもの**
- **限定 one-shot correction 分岐**: baseline を採用する直前に、ごく狭い条件でだけ短い再確認を入れる。
- 対象は `N00559` 型を想定した **「高票だが危険な 1 ずれ候補」**。
- 分岐条件は `top_votes` が十分高いのに、問題文から抽出した明示条件・簡単な整合チェック・候補差分の形が不自然なケースに限定する。
- heavy solver を再度広く回すのではなく、**1 回だけの短い reviewer / verifier で「baseline 維持 or corrected answer へ差し替え」**を判定する。
- ここでの原則は **`UNCERTAIN` なら baseline 維持**。`REJECT` かつ corrected integer が明確なときだけ切り替える。

## Step 1: 構造変更
- Version15 は **3 段構造**にする。
- `Stage A`: 既存 `v14B` の baseline screening をそのまま使う。
- `Stage B`: baseline の上位候補に対して、**決定論的な軽い整合チェック**だけを行う。
- `Stage C`: `Stage B` で危険信号が出たときだけ **one-shot correction reviewer** を 1 回だけ呼ぶ。
- これにより、`v11B` のような `parallel_review` / `arbitration` 常用を避けつつ、**最終回答の質だけを少し上げる**。

## Step 2: 条件変更
- heavy 発火条件は `v14D` のように広げず、**baseline 採用直前の限定条件**に落とす。
- Version15 で correction を許す条件候補:
- `top_votes` は高いが、回答候補が **境界値・端点・±1 差**で揺れやすい形。
- 問題文から抽出できる **明示制約** と回答の整合が弱い。
- Python 実行は通っているが、**説明内の式変形と最終整数が噛み合っていない**。
- `candidate_count` が少なくても、**全候補が同じ誤差方向に寄っている**気配がある。
- 一方で、以下では correction を禁止する:
- `safe_left` が小さい終盤。
- `top_answer` が十分強く、かつ明示制約にも矛盾しないとき。
- `0e644e`, `424e18`, `641659` のように **複雑分岐で壊しやすい型**では危険信号が弱ければ baseline 維持。

## Step 3: プロンプト変更
- **solver prompt** は「難問を広く掘る」方向ではなく、**最終整数の自己検算を必須化**する方向に寄せる。
- 特に次を短く入れる:
- 「最終回答の直前に、mod・端点・偶奇・個数条件・重複計数を再確認する」
- 「幾何では候補長の整数条件、組合せでは過不足 1、数論では valuation / modulo の取り違えを再確認する」
- **candidate verifier / correction prompt** は `v11B` の回収力だけを小さく再利用する。
- 役割は **baseline を壊す reviewer** ではなく、**“この整数をそのまま出してよいか” を判定する監査役**に限定する。
- 出力方針は以下に固定する:
- `ACCEPT`: baseline をそのまま採用してよい。
- `REJECT`: baseline は不適切で、代替整数を 1 つだけ返す。
- `UNCERTAIN`: 根拠不足なので baseline 維持。
- `REJECT` の閾値は高くし、**強い根拠がない限り答えを変えない**。

## Step 4: reference 問題類型ごとの狙い
- **幾何 + 整数条件**: `0e644e`, `641659`
- 目的は新規 heavy ではなく、**整数条件と最終代入の確認強化**。
- **valuation / 数論 floor / divisor 構造**: `26de63`, `86e8e5`
- `26de63` は守るだけ。`86e8e5` は将来の重点候補だが、Version15 では無理に特攻しない。
- **組合せカウント / 順序 / 10-adic**: `424e18`, `a295e9`, `dd7f5e`
- `dd7f5e` のような **最後の指数・個数・係数ミス**を減らすため、最終検算文言を強める。
- **構成・不変量・関数方程式**: `42d360`, `92ba6a`, `9c1c5f`
- 既存で強いので、余計な verifier を入れない。

## Step 5: Version15 の評価順
- まず `reference 10問` で **10/10 を理想、最低でも 9/10 維持**を確認する。
- 次に [reference_effective_problem_comparison.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\reference_effective_problem_comparison.md) の有効6問で、守る問題を落としていないかを見る。
- その後に `hard50` 全体を見るが、総点より **heavy 発火率・switch 件数・0 落ちの有無** を優先する。
- 特に `dd7f5e` と `N00559` を **Version15 が改善できるか** を重点観察点に置く。

## 数学的に狙う改善点
- **`N00559` 型**: `2000 -> 1999` のような境界・端点・off-by-one を拾う。
- **`N03976` 型**: baseline で取れる run を壊さず、必要時のみ candidate review を許す。
- **`86e8e5` 型**: 現時点では `v4` / `v14B` / `v14` でも挙動が揺れているため、Version15 の主ターゲットにしない。ここを無理に取りに行くために全体を複雑化しない。
- **守る問題**: `IMO081`, `N00490`, `N02457` は最優先で維持。これらを落とす変更は不採用。

## 実験の順序
1. **v14D の結果を `reference 10問 + 有効6問` で確定比較**する。
2. Version15 は **`v14B + 最小 correction 分岐` の 1 変更だけ**で作る。
3. ローカル評価では総点より先に、以下を判定する。
- `reference 9/10` 以上を維持。
- 有効6問で `IMO081`, `N00490`, `N02457` を維持。
- `N00559`, `N03976` のどちらか一方でも改善兆候がある。
- heavy / review の発火率が `v11B` 型まで増えていない。
- `0` 落ち、後半破綻、即時終了系がない。
4. これを満たした場合のみ、次の小変更として **明示制約抽出のうち安全なものだけ**を採用検討する。

## 採否基準
- **採用候補**
- `reference >= 9/10`
- effective6 で `>= 4/6` を維持しつつ、`N00559` または `N03976` の改善がある
- run 間で heavy 発火件数や switch 件数が暴れない
- 60 問完走、`stop_reason=null`、後半 `solver_attempts=0` なし

- **不採用条件**
- `86e8e5` を取る代わりに守る問題を落とす
- correction 分岐が複数問題で baseline 正答を壊す
- heavy gate が拡がりすぎて `v11B` 的な重さに戻る
- constraint 推定や reviewer correction が誤差し込みを増やす

## 期待する Version15 の立ち位置
- `v11B` の「回収力」は参考にするが、**実装は持ち込まない**。
- `v14D` の「観測のしやすさ」と「終盤安定化」は参考にする。
- 本体はあくまで **`v14B` を少しだけ賢くした版**に留め、`v4` / `v14B` の勝ち筋を壊さない範囲で精度を上げる。

## Step 6: Version15 で最初に試す 1 変更
- 最初の実験は **`v14B + 最終回答直前の one-shot correction reviewer` のみ**。
- 追加する判定は 1 箇所だけに絞る。
- これで `reference` の守る問題を維持しつつ `dd7f5e` か `N00559` に改善兆候が出るなら、次段階で **安全な明示制約抽出** を少量追加する。
- 逆に reference の既存正解を 1 問でも壊すなら、その分岐は即撤回し、Version15 は **prompt の自己検算強化だけ**に戻す。