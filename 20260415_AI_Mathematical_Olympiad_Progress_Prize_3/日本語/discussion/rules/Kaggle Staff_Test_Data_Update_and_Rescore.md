# Test Data Update and Rescore

- 分類: `rules`
- 投稿日: `2026/01/29 UTC` 頃
- 最新コメント日時: `2026/01/29 UTC` 頃
- トピック主: `Ryan Holbrook`（Kaggle Staff）

## 要約

- このスレッドは、公開テストの一部問題に誤りが見つかったことに伴う、`test data update` と `rescore` の公式告知です。
- `Ryan Holbrook` は、hidden test set と正答の一部を更新し、既存提出については `prediction file のみ` を新しい正答で再採点すると案内しています。
- 既存提出は `Notebook の再実行なし` で rescore されます。
- 更新後のテストデータで実際に Notebook が実行されるのは、`更新後の新規提出` のみです。

## 重要コメント

- `Ryan Holbrook`（Kaggle Staff、`2026/01/29 UTC` 頃）
  - hidden test set と正答の一部に誤りがあったため、更新と rescore を行うと案内しています。
  - rescore は既存の生成済み prediction file に対して実施し、Notebook は rerun しないと明言しています。
  - `UPDATE 1` `UPDATE 2` `UPDATE 3` で進捗を共有し、最終的に rescore 完了を報告しています。

- `Simon Frieder`（Competition Host、Pinned、`2026/01/29 UTC` 頃）
  - 透明性のために詳細を補足しています。
  - `Problem A` は正答が誤っており、修正後の正答で rescore すると説明しています。
  - `Problem B` は問題文が実際の解に対して不正な解答形式を要求していたため、問題文と要求形式を修正したと説明しています。
  - これらの修正は Leaderboard と `Longest Leader Prize` 計算にも反映されると明言しています。
  - 2問とも難問のため、全体順位への影響は大きくない見込みとも述べています。

- `gguillard`（`831位`、`2026/01/29 UTC` 頃）
  - hidden assumptions が他にもないか確認してほしいと依頼しています。

- `Simon Frieder`（Competition Host、`2026/01/29 UTC` 頃）
  - 懸念を和らげる詳細返信をしたと回答しています。

- `Tong Hui Kang`（`269位`、`2026/01/29 UTC` 頃）
  - 自身の提出履歴を見る限り、「影響を受ける提出は very few」とは言い切れないのではと指摘しています。

- `Simon Frieder`（Competition Host、`2026/01/29 UTC` 頃）
  - 上位勢は多くの提出をしているため影響が見えやすいと説明しています。
  - `Problem B` で変更があったのは `6%未満` の提出だったと補足しています。
  - 現在の誤り率 `1.8%` は極端に悪いわけではないと説明し、難しいベンチマークを完全無欠に作る難しさにも触れています。

- `Nadine Squires`（`3181位`、`2026/01/29 UTC` 頃）
  - 長期間 `Kaggle Error` が続き、提出ができない問題を詳細に相談しています。

- `Chew Kok Wah`（`54位`、`2026/01/29 UTC` 頃）
  - Kaggle 側の一般障害ではなく、Notebook 側の提出ロジックや構成の問題ではないかと指摘しています。
  - `AIMO 3 Submission Demo` をコピーして差分確認する方法を勧めています。

- `Nir Aberman`（`3241位`、`2026/01/29 UTC` 頃）
  - `kaggle_evaluation` とイメージの不整合ではないかという仮説を述べています。

- `Ryan Holbrook`（Kaggle Staff、`2026/01/29 UTC` 頃）
  - 最新イメージでも demo submission は成功したと報告しています。
  - 必要であれば、古いイメージ付き demo notebook を fork して使うよう案内しています。

- `Nadine Squires`（`3181位`、`2026/01/29 UTC` 頃）
  - demo notebook をベースにしたら提出成功したと報告しています。
  - `import` ではなく `Copy and Edit` で始めるのが重要だったと共有しています。

## スコア向上にとって重要な点

- このスレッドは、Leaderboard や Longest Leader Prize に影響する公式修正情報です。
- 既存提出は rerun されないため、修正後の問題文や test data に対応したい場合は `再提出` が必要です。
- 提出エラーに悩んだ場合は、`公式 demo notebook` を fork して最小構成から検証するのが有効です。
- 高スコア用の複雑な notebook でも、submission logic や image 差分が原因で失敗しうるため、提出ロジックの変更は慎重にすべきです。

## 効果的ではなかった取り組み、または注意点

- 既存提出の rescore があるからといって、更新後の問題文への適応まで自動で済むわけではありません。
- 提出エラー時に、複雑 notebook 全体を触り続けるより、まず demo notebook との差分を確認しないのは非効率です。
- 提出失敗をただ Kaggle 側の一般障害と決めつけず、Notebook 構成、image、submission logic を切り分けて確認するべきです。

## 補足

- 元画面は相対日時表示のため、厳密時刻は不明です。
- 本メモでは会話時点から `2026/01/29 UTC` 頃として正規化しています。
