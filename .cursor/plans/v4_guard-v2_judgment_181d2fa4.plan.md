---
name: v4 guard-v2 judgment
overview: "`version4-short-eval-n03976-guard-v2.ipynb` は未実行のため、ソース差分と Discussion の知見から GPU を使って回す価値を判断し、価値が薄い場合は順序・時間圧を再現できる次の短期検証方針を整理する。"
todos:
  - id: reassess-guardv2-ev
    content: "`v4-n03976-guard-v2` を未実行 notebook として再評価し、GPU を使う優先度を判断する"
    status: pending
  - id: redesign-stability-diagnosis
    content: "`86e8e5` を問題固有 guard ではなく順序・時間予算・answer drift の安定性問題として再定義する"
    status: pending
  - id: design-pressure-matched-shorteval
    content: "時間が余りすぎる短期ローカルの代わりに、本番に近い時間圧を再現する次の短期検証案を設計する"
    status: pending
isProject: false
---

# `v4-n03976-guard-v2` 実行価値判断

## 結論
`[version4-short-eval-n03976-guard-v2.ipynb](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\version4-short-eval-n03976-guard-v2.ipynb)` を **今すぐ GPU を使って回す優先度は低い**。

根拠:
- ソース差分の本体は **`AIMO3Solver._select_answer()` のみ**で、`N03976` 専用分岐ではなく **全問題に効く広域ルール**。
- 変更内容は、従来の `n03976-guard` より **発火条件を広げ**、**score より vote を強めに優先**する方向であり、`N03976` を局所的に直す仮説ではない。
- 既存の `[EXP_SUMMARY.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\EXP_SUMMARY.md)` と `[reference_effective_problem_comparison.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\EXP\reference_effective_problem_comparison.md)` では、すでに **`v4-n00559-offbyone` が `14/16`、有効6問 `5/6`** まで来ており、同じ GPU 枠を使うならこちらの派生の方が期待値が高い。
- Discussion では、**ランダム順 + 動的時間予算** が public / local のばらつきの主要因として何度も指摘されている。したがって、**時間が余りすぎる短期ローカル**で `guard-v2` を回しても、`86e8e5` の本番的な不安定性再現にはなりにくい。

## Discussion から読めること
- `[Discussion_Private_LB_fairness_problem_order.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\日本語\discussion\community\Discussion_Private_LB_fairness_problem_order.md)`:
  - private は **fixed random order** と読むのが自然。
  - ただし、**時間配分型 pipeline では順序の影響自体は依然大きい**。
- `[Discussion_Perplexed_variance_same_notebook_public_score.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\日本語\discussion\community\Discussion_Perplexed_variance_same_notebook_public_score.md)`:
  - 同一 notebook の大きな分散は **サンプリングだけでなく「時間予算 × 問題順」** で説明される。
- `[Discussion_Grandmaster_luck_two_runs_stochasticity.md](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\日本語\discussion\community\Discussion_Grandmaster_luck_two_runs_stochasticity.md)`:
  - 上位勢・Host の論点は、運そのものより **順序・時間予算・2 回実行下での堅牢性設計**。

## 何を診断すべきか
`86e8e5` は単なる guard 問題ではなく、**安定性問題**として扱う。

次に切り出すべきなのは:
- **問題順序の影響**
- **候補数と `vote_margin` の揺れ**
- **same problem での answer drift**

## 次の短期検証方針
### Step 1: `guard-v2` は保留する
- `N03976` 用と見えて実際は **全体選択ルールの緩和版**なので、GPU を使ってまで優先検証する根拠が弱い。
- 実行するなら「余り枠で仮説確認」扱いに留め、本命にはしない。

### Step 2: 短期ローカルを「時間圧あり」に変える
現状の short-eval は本番より **時間が余りすぎる**ため、`86e8e5` の後半失速を再現しにくい。

そのため、次の検証は **問題数を減らす**のではなく、次のいずれかで **圧をかける**方が良い。

候補:
- 難問を前半・中盤・後半に置いた **擬似順序シナリオ** を 2〜3 本用意する
- `base_problem_timeout` や `high_problem_timeout` を下げた **pressure mode** を作る
- `86e8e5` の前に、時間消費が重い tracked 問題を意図的に並べる

### Step 3: 次の短期ローカル検証は 2 本に絞る
1. **`v4-n00559-offbyone` 母体の pressure-mode 版**
- 目標: `N00559` / `N03976` を見つつ、**後半での `86e8e5` 崩れ**を再現できるか確認する

2. **`86e8e5` stability probe 版**
- 目標: 同一問題 `86e8e5` を、**前半配置 / 後半配置 / 低予算配置**で比較する
- `top_votes`, `candidate_count`, `vote_margin`, final answer, time を必須ログにする

## 観測項目
次の改良案では、各 tracked 問題で最低限これを残す。
- `time_sec`
- `top_votes`
- `candidate_count`
- `vote_margin`
- final answer
- `decision`
- 問題の出現位置（前半 / 中盤 / 後半）
- 残り時間 `SafeLeft` 相当
- pressure-mode 発火有無
- 前回 run と比べた answer drift

## 判断基準
次の案を採用候補にする条件:
- `86e8e5` の **reference / hard50 逆転**を、順序・時間圧の差で説明できる
- あるいは `86e8e5` の不安定性を抑えつつ、有効6問 `5/6` を維持する

逆に、
- 時間圧を掛けても現象が再現せず、単なる乱数揺れしか見えない
- `N03976` だけを狙って他を壊す
- `guard-v2` のような広域ルール変更で、原因の切り分けが曖昧なままになる

なら、その枝は打ち切る。