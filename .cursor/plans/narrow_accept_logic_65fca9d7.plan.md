---
name: narrow_accept_logic
overview: "`v4` 系ログを見ると、採択ロジックで触る価値があるのは `N00559` のような『隣接 1 差・ほぼ同票・候補が収束している』局面だけで、`86e8e5` や `N03976` のような分散/別構造の誤答には触らない方が安全です。そこで、baseline-first を維持しつつ、最終採択への介入条件を ultra-narrow に絞る設計にします。"
todos:
  - id: define-strict-near-tie-gate
    content: "`N00559` 型だけに効く strict gate（隣接1差・票差1・second_votes>=3・候補集中・高値top/低値second）を確定する"
    status: completed
  - id: replace-bonus-with-switch
    content: 加点方式をやめ、発火時だけ lower を採る deterministic switch に設計変更する
    status: completed
  - id: verify-non-target-abstention
    content: "`86e8e5` / `N03976` / `N00490` では不発になることを short/full ログ基準で確認する"
    status: completed
isProject: false
---

# Narrow Accept Logic Design

## 結論
採択ロジックは、`lower優遇` の一般ルールではなく、**near-tie 専用の ultra-narrow ルール**に狭めるべきです。

現状ログから見ると、誤答は次の3型に分かれます。
- `N00559`: `1999/2000` のような **隣接1差 + 候補集中 + 票差1** の near-tie
- `N03976`: `7/99` のような **僅差ではあるが off-by-one ではない** 型
- `86e8e5`: **候補が分散して収束していない** 型

したがって、最終採択で介入してよいのは **隣接1差 + 候補集中 + 僅差** の局面だけです。  
ただし、最終1提出で検証時間がない前提では、**高い方がギリ勝ち**を主ルールにしつつ、**逆向き（低い方がギリ勝ち）はより厳しい条件でのみ採用**する。

## 設計原則
- **baseline-first** を維持する。既定は今までどおり `score` 最大を採る。
- 最終採択での補正は **abstain-first** にする。条件を満たさなければ一切触らない。
- `86e8e5` や `N03976` にも効くような汎用ルールは入れない。
- Python 最終検証は採択部には入れない。時間・誤検証・run間ブレの副作用が大きい。
- 残り1提出・追加検証なしなので、**局所改善より誤爆回避を優先**する。

## 推奨ゲート
実装対象は [`My_Notebook/build_version4_narrow_short_eval_notebooks.py`](20260415_AI_Mathematical_Olympiad_Progress_Prize_3\My_Notebook\build_version4_narrow_short_eval_notebooks.py) の `_select_answer` 相当。

### 共通ゲート
補正は **次をすべて満たすときのみ** 発火する。
- `len(scored_answers) == 2` を原則とする。
  - 妥協案でも `<= 3` まで。3位がある場合は `third_votes <= 1` かつ `third_score << second_score` を要求する。
- `abs(top.answer - second.answer) == 1`
- 候補が実質 `top/second` に集中していること
  - 原則 `len(scored_answers) == 2`
  - もしくは 3 位以下がノイズ (`third_votes <= 1` かつ `third_score` が明確に小さい)
- `top.votes - second.votes == 1`
- `second.votes >= 3`
  - `4 vs 1` や `3 vs 1` のような擬似 near-tie を除外する。
- `top.score - second.score <= 1.65` 前後
  - `v4 full` の `N00559` は入るが、`short-eval` の `4 vs 1` は外れやすくする。

### 主ルール（高い方がギリ勝ち）
次を満たすとき、**低い方へ deterministic switch** する。
- **高い方が top**、**低い方が second**
- `top.score - second.score <= 1.65`
- 追加条件なし

理由:
- ここは実観測の根拠が最も強い
- `1999/2000` 型の「+1 側がギリ勝ち」を狙い撃ちできる

### 逆向きルール（低い方がギリ勝ち）
次を満たすときだけ、**高い方へ deterministic switch** を許可する。
- **低い方が top**、**高い方が second**
- `top.score - second.score <= 0.55` など、主ルールよりかなり厳しいしきい値
- `top.votes == second.votes + 1` に加え、`top.score / max(second.score, 1e-9)` が 1.20 未満
- 可能なら `third_votes == 0 or third_votes <= 1`

理由:
- 「逆向きも理論上はありうる」は正しい
- ただし現観測の証拠は弱いため、**主ルールよりかなり厳しい条件**に落とす
- 検証なし1提出で対称設計にすると、`N00490` 型の誤爆が増える

### 補正内容
ボーナス加点ではなく、**条件成立時だけ deterministic switch** に寄せる。

理由:
- 現行の `+0.45` は `v4 full` の `N00559 (2000: 5.228, 1999: 3.657)` をひっくり返せない。
- 逆にボーナスを大きくすると、条件が広い場合の副作用が増える。
- したがって、**発火条件を極端に狭くし、その代わり発火時は明示的に switch** する方が安全。

### ログ
発火時は必ず理由を残す。
- `Narrow adjacent override applied: high=2000 low=1999 votes=4:3 score_gap=1.571`
- 不発でも必要なら `skipped_reason` を残す。
- 逆向き near-tie も、override した／しなかった両方でログを残す。
  - `Adjacent reverse near-tie observed: low_top=1999 high_second=2000 votes=4:3 score_gap=... action=skip`
  - `Adjacent reverse near-tie override applied: low_top=... high_second=...`

## 逆向きパターンの扱い
「小さい方がギリ勝ち」パターンも構造としてはありうるため、**完全に無視はしない**。

理由:
- 今回の観測だけでは `-1 側へずれる` 一般傾向はまだ弱い
- ただし、最終1提出・追加検証なしなら、**十分に狭い逆向きルールを持っておく価値**はある
- 一方で対称ルールにすると、`N00490` のような別原因の隣接/準隣接問題を誤って触りやすい

したがって逆向きは、
- **主ルールより厳しい条件付きの補助ルール**
- 発火しなければ **ログ収集対象**

## 触らない領域
次の型には最終採択ロジックで介入しない。
- `86e8e5` のような **候補分散型**
- `N03976` のような **非隣接誤答型**
- `N00490` のような **誤答候補が強く優勢な型**

これらは採択部ではなく、**上流の candidate generation / heavy gate / reviewer** で改善すべき領域。

## 実験判定ルール
この設計が通る条件は、少なくとも次。
- `N00559` のみ改善候補になる
- `IMO081`, `86e8e5`, `N00490`, `N02457`, `N03976` を壊さない
- `86e8e5` の reference 側崩れを増やさない
- `VA` / `VB` のような `4/1` や候補分散の局面で発火しない
- 逆向き near-tie でも、**主ルールと同じ広さでは発火しない**

## 推奨の実装順
1. 既存 off-by-one ロジックを削り、上記の **strict common gate + two-way deterministic switch** に置き換える。
2. 主ルールは `N00559` 型でのみ発火、逆向きは原則不発か超狭発火に抑える。
3. `86e8e5` / `N03976` / `N00490` のような非対象型には発火しないことを確認する。
4. 時間がなければしきい値調整はせず、**保守的固定値**で本番へ持ち込む。

## 重要な判断
今回の設計では、**直せない run はそのまま直さない** ことを基本にします。

理由は、`short-eval` の `N00559` はすでに `4 vs 1` で、最終採択だけで救う局面ではないためです。ここを無理に直そうとすると、他の守る問題を壊す可能性の方が高いです。

ただし、最終1提出で検証なしという条件のため、**逆向き near-tie も「証拠がかなり強いときだけ」拾う余地は残す** 設計にします。ここでの狙いは generalization であり、双方向対称化ではありません。