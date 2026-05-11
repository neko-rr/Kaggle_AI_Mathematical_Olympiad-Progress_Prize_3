# Set of 50 hard math problems for competition

- Discussion title: `Set of 50 hard math problems for competition`
- Topic author: `ZFTurbo`（投稿日表示: `2 months ago`, 当時順位: `526th`）
- 最新コメント日時: `2026/04/04 UTC頃`（画面上の `a day ago` ベース）
- 要約作成日: `2026/04/05 UTC`

## 概要
ZFTurbo が、AIMO3 のローカル検証用として使える `hard_50_math_problems_set_v6.csv` を共有している。  
内容は IMO、Nemotron Math v2、ByteDance 由来の難問と、このコンペの hardest sample problem を含む 50 問セットである。加えて、AIMO3 形式に整形した複数データセットも共有している。

主目的は、提出前に手元で難問セットを回し、`GPT-OSS-120B` などの精度と安定性を見ることにある。

## 投稿者の主張
### ZFTurbo（526th, 投稿日表示 `2 months ago`）
- `hard_50_math_problems_set_v6.csv` を共有。
- `GPT-OSS-120B` で問題ごとの success rate を提示。
- 問題ごとの成功率は大きくばらつき、`90%` 近いものから `0%` のものまである。
- ランダム run の全体成績例:
  - `GPT-OSS-120B`: `25/50 = 50.0%`
  - `GPT-OSS-20B`: `21/50 = 42.0%`
  - `Qwen3 30B A3B thinking 2507 fp8`: `9/50 = 18.0%`
- full problem set を `10〜20 runs` 回して問題別成功率を集計したと追記。

## 重要コメント
### konita（339th, 投稿日表示 `a month ago`）
- top public notebook をこの 50 問セットで複数回ベンチマーク。
- 結果は `36, 24, 30, 29, 29, 28, 29 / 50` と大きく変動。
- 実行時間は約 `2h59m〜3h28m`。
- 結論:
  - このセットは out-of-domain の安定性確認には有用。
  - ただし run 間分散が大きく、1回の結果だけで判断するのは危険。

### Van-Phuc Huynh（348th, 投稿日表示 `2 months ago` と `a month ago`）
- `GPT-OSS-120B` で `28/50`, `3h34min` の例を報告。
- その後、誤答問題を見直すと、
  - 問題文が `well-formed` でない
  - 曖昧で AI に解釈を強いる
  - 正答ラベルと合わない
 というケースが多いと指摘。
- より clean で well-defined な約 50 問セットが欲しいと述べている。

### @kaggleqrdl（658th, 投稿日表示 `2 months ago` と `a day ago`）
- ByteDance データセットはエラーが多いと警告。
- 高評価投稿ではあるが、hard case を見た結果、このデータセットの価値に懐疑的とコメント。
- 具体例として、`S(2)` の定義が欠けているように見える問題を挙げ、答えの正当化が見つからないと指摘。

### gguillard（907th, 投稿日表示 `a day ago`）
- 他の math corpus prize 向けデータにも誤りがあるため、こうした外部データセットを過信すべきでないと指摘。

### Kenleung Leung（272nd, 投稿日表示 `2 months ago` と `a day ago`）
- 低精度問題のテスト結果を共有。
- コンテストごとに概念定義の範囲が揺れうる点に注意を促している。
- `S(2)` 問題については、モデルが「定義が欠けていて解けない」と返した例を示し、問題文が不完全な可能性を指摘。

## スコア向上の観点で重要なこと
1. この 50 問セットは、**提出前の挙動確認・安定性確認**には有用である。
2. ただし、**正答率の絶対値をそのまま信用しない**方がよい。問題文ミスや曖昧さが混ざっている可能性が高い。
3. **複数 run で分散を見ること**が重要。konita の結果のように `24〜36/50` まで揺れる。
4. 誤答分析では、**モデル能力不足**と**問題自体の欠陥**を分けて見る必要がある。
5. AIMO3 向けの tuning に使うなら、**易問・中難度・難問で reviewer / heavy-solver の発火率を見る用途**が向いている。

## 効果的ではなかった、または注意が必要な点
- このセットを **厳密な正解付きベンチマーク**として全面的に信頼すること。
- **1回のスコアだけ**で notebook の優劣を判断すること。
- ByteDance 系データを **無検証でそのまま使う**こと。
- 曖昧・欠損問題をそのまま tuning 対象にして、誤った最適化を進めること。

## 自チーム向け示唆
- `Version10` の評価には使える。
- ただし用途は **最終スコアの推定**ではなく、
  - `heavy-solver` / `heavy-reviewer` の発火率確認
  - 易問で軽く止まるかの確認
  - run 間分散の把握
  に置くべき。
- 問題ごとの結果を鵜呑みにせず、**怪しい問題は除外メモを付ける**運用が必要。

## `Version10` の評価手順
### 目的
この 50 問セットは、`Version10` の **heavy-solver 追加設計が狙いどおり動いているか** を見るために使う。  
特に確認したいのは、**易問で軽く止まり、怪しい問題だけ重い回答・重い査読に入るか** である。

### 見るべき指標
1. `heavy_solver=True/False` の発火率
2. `heavy_review=True/False` の発火率
3. `light_review=accept` で止まる問題の割合
4. `Response Length` と `Python Calls`
5. `SafeLeft` と各問題の `Budget`
6. run ごとの合計正答数の分散

### 推奨の見方
#### 1. まずは少数問で interactive 確認
- 易問、典型中難度、難問を数問ずつ選ぶ。
- 各問題で次を確認する。
  - 易問で `heavy_solver=False` か
  - 易問で `heavy_review=False` か
  - trivial 問題で `Python Calls=0` に近いか
  - 難問でだけ `heavy_solver=True` になっているか

#### 2. 次に 50 問通しで 1 run
- 全体の処理時間
- 後半で `SafeLeft` が急減していないか
- 無回答や `0` fallback が増えていないか
を確認する。

#### 3. 可能なら複数 run
- 1 回のスコアではなく、複数回の平均と分散を見る。
- 特に `heavy-solver` が起動する問題の再現性を確認する。

### 良いログの目安
- 易問:
  - `light_review=accept`
  - `heavy_solver=False`
  - `heavy_review=False`
  - `Python Calls=0`
- 中難度:
  - 一部で `heavy_review=True`
  - `heavy_solver` は限定的
- 難問:
  - `heavy_solver=True`
  - その後に `heavy_review=True`
  - reviewer 未通過の heavy-solver 候補は採用されない

### 悪いログの目安
- 易問でも `heavy_solver=True` が多い
- `light-reviewer` が長文化して実質 heavy 化している
- `heavy_review=True` が全体の大半で発火する
- 後半で `SafeLeft` が大きく削られる
- 50 問セットの 1 回スコアだけで notebook の優劣を決めてしまう

### 自チーム向け運用方針
- このセットは **最終提出の採否を決める唯一の基準にはしない**。
- 用途は以下に限定する。
  - `Version10` の制御フロー確認
  - 時間安全性の確認
  - heavy 系の発火閾値調整
- 問題文不備が疑われる問題は、**個別メモを付けて集計から切り離す**。
