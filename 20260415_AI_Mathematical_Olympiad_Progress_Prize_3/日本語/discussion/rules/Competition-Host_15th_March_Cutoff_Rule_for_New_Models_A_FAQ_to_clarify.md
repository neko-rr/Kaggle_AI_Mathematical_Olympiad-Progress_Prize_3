# 15th March Cutoff Rule for New Models. A FAQ to clarify.

- 分類: `rules`
- 投稿日: `2026/03/10 UTC` 頃
- 最新コメント日時: `2026/03/31 UTC` 頃
- トピック主: `Simon Frieder`（Competition Host）

## 要約

- このスレッドは、`2026/03/15` の `new models cutoff rule` について、Competition Host が FAQ 形式で解釈を補足したものです。
- ルールの趣旨は、締切直前まで外部の新公開モデルをそのまま runtime に持ち込み続けるのを防ぎ、`既存モデルを自力で最適化する期間` を設けることにあります。
- 重要な結論は次の3点です。
  - `2026/03/15` より後に公開された外部モデルは、`runtime` では使えない
  - ただし、そのようなモデルを `学習用途` に使うことは可能
  - `vLLM` などのライブラリ更新は AMLT ではないため、このルールの対象外
- また、後日公開された fully open-source model であっても、この cutoff rule を回避する理由にはならないと、追記で明示されています。

## FAQ の実務的な意味

- `post-cutoff model` を他組織が公開し、それをそのまま runtime に使うのは不可です。
- 同じモデルでも、自チームが `自力で再構築` したものは、自分たちの成果物として扱われうるため、理論上は使用可能です。
- `distillation` や `synthetic data generation` のように、post-cutoff model を `training only` で使うのは許可されています。
- `vLLM` やその他ライブラリ、ツール、推論基盤の更新は `AMLT` ではないため、cutoff 後も利用可能です。

## 重要コメント

- `Simon Frieder`（Competition Host、`2026/03/10 UTC` 頃）
  - ルールの目的は、終盤まで HuggingFace 等の新モデルを追いかけ続けるのではなく、既存モデルに対する自前の改善を促すことだと説明しています。
  - AIMO2 では model churn が大きかったが、AIMO3 では実際にはあまり問題化していないとも述べています。

- `IceBeam777`（`410位`、`2026/03/27 UTC` 頃）
  - `nvidia/gpt-oss-puzzle-88B` がルール上使えるか、元モデル・手法・データの公開状況を踏まえて詳しく質問しています。

- `Simon Frieder`（Competition Host、`2026/03/28 UTC` 頃）
  - `gpt-oss-puzzle-88B` は `ineligible` と明言しています。
  - ただし、訓練データとスクリプトが公開されているなら、自力で再現することは可能であり、その場合は自分たちの作成物として扱えると説明しています。

- `Aaditya Paudel`（`2026/03/19 UTC` 頃）
  - `nvidia/Nemotron-Cascade-2-30B-A3B` が使えるか質問しています。

- `Chan Kha Vu`（`2969位`、`2026/03/19 UTC` 頃）
  - fully open-source で training regime も公開されているのだから、使えるのではないかと疑問を呈しています。

- `Simon Frieder`（Competition Host、`2026/03/28 UTC` 頃）
  - そのモデルも `3/15 以降` の公開なので `不可` と回答しています。
  - fully open-source であっても例外にはならず、必要なら自分で再訓練して再現するしかないと補足しています。
  - 翌週から `spot checks` と winners の vetting を始めるとも述べています。

- `AlgoHertz`（`1028位`、`2026/03/15 UTC` 頃）
  - `vLLM` のようなライブラリ更新も cutoff 対象なのか質問しています。

- `Simon Frieder`（Competition Host、`2026/03/28 UTC` 頃）
  - `software` や `libraries` は AMLT ではないため対象外で、`vLLM` は任意のバージョンを使ってよいと明言しています。

- `Jan Disselhoff`（`374位`、`2026/03/28 UTC` 頃）
  - 3/15 後に公開されたモデルを、自分で 4bit quantize したら使えるのかという境界例を質問しています。

- `Simon Frieder`（Competition Host、`2026/03/28 UTC` 頃）
  - それは不可と回答しています。
  - 理由は、その作成元が `3/15 前の許可対象モデル` ではないからです。

- `Chan Kha Vu`（`2969位`、`2026/03/29 UTC` 頃）
  - soft copy 的な radical distillation で実質コピーできるのではと反発しています。

- `Michael Poluektov`（`2890位`、`2026/03/29 UTC` 頃）
  - 投稿本文が後から編集され、以前より矛盾したように見えると指摘しています。

## 追記（2026/03/29〜2026/03/31 UTC 頃）

### post-cutoff モデルを「全パラメータ fine-tune」したものの runtime 利用（Host 明確化）

- `Aneesh`（`627位`、`2026/03/29 UTC` 頃）
  - 3/15 以降公開モデルを起点に **全重みを fine-tune** し、元のパラメータが一つも残らないなら runtime 利用できるか、との質問。
  - 併せて、再現・再学習との違いは何か、と尋ねている。

- `Simon Frieder`（Competition Host、`2026/03/30 UTC` 頃）
  - **認められない**と回答。
  - 理由: runtime で使う fine-tuned モデルを作る過程で、**3/15 以降公開のモデルに本質的に依存（essential use）**しているため。
  - Competition Rules にある「runtime で AMLT を本質的に使う例（参加者データで既存 LLM を fine-tune する等）」「runtime に使う AMLT はすべて **2026/03/15 より前に公開**」に該当すると説明。
  - **別モデルへの知識蒸留（distillation）**は、この「essential use」とは異なり得る、と対比している。
  - 境界例は **ケースバイケース**で整理する、とし、別スレッド（discussion `687017` 等）の記述を参照するよう促している。

### 参加者メモ（gpt-oss-puzzle-88B の実感）

- `Aneesh`（`627位`、`2026/03/29 UTC` 頃）
  - 同モデルは期待ほど良くなく、**やや速いが平均トークンは約 1.2 倍**など、コスパは微妙だとする感想。
  - `Chew Kok Wah`（`57位`）がスコアを尋ね、`Aneesh` は試行錯誤に日数を費やした旨を返答。

### 「最終提出以外」に post-cutoff モデルを使った検証は許されるか

- `Mirza Milan Farabi`（`243位`、`2026/03/29 UTC` 頃）
  - 3/15 以降モデルを **動作確認・比較には使うが、最終提出には使わない**、という理解でよいか質問。

- `Simon Frieder`（Competition Host、`2026/03/30 UTC` 頃）
  - **グレーゾーンであり、非推奨**と回答。
  - Kaggle Rules で定義される **「Submission」** は「最後の 1 本」だけでなく **提出物全般**を含むため、解釈が難しい、という趣旨。

### 蒸留（distillation）の再確認（Chan Kha Vu への Host）

- `Simon Frieder`（Competition Host、`2026/03/27 UTC` 頃、`2026/03/30 UTC` 頃）
  - post-cutoff モデルから **知識を蒸留して小さなモデルを学習し、提出 Notebook の runtime でその小モデルを使う**なら **よい**（runtime で post-cutoff 重みを直接使わない限り）、という整理を繰り返し確認。
  - ルールの趣旨は **HuggingFace からのコピー提出**ではなく、**cutoff 前モデルを土台にした自前改善**を促すこと、と再度説明。
  - 短い返信として **「Yes, distillation is permitted.」** も付されている。

### 順位表記の更新（参考）

- スレッド上の表示例: `IceBeam777`（`410位`）、`Chan Kha Vu`（`2969位`）、`Jan Disselhoff`（`374位`）、`AlgoHertz`（`1028位`）、`c-number`（`101位`）など（時点により変動）。

## スコア向上にとって重要な点

- このスレッドは終盤運用に直結します。
- 実務上は以下が重要です。
  - `3/15 以前に公開された runtime model` を基盤に据えて改善する
  - `3/15 後の強い新モデル` は、distillation やデータ生成には使える
  - 推論速度改善のための `vLLM` 更新やその他ソフトウェア改善は継続してよい
  - 勝ち筋は「新モデルを拾うこと」より、「既存モデルの最適化」と「自前の再構築」に移る
  - **post-cutoff モデル起点の full fine-tune を runtime に載せる**のは、パラメータが入れ替わっていても **ルール上 NG**（Host 明示）。蒸留で **別アーキテクチャ／別 checkpoint** に落とす道は別扱い
  - 「最終提出だけ古いモデル」に見せかけて **途中の Submission で新モデルを使う**のはグレーで **避ける**のが無難

## 効果的ではなかった取り組み、または注意点

- `fully open-source` なら post-cutoff でもそのまま使える、という理解は誤りです。
- 他組織の post-cutoff model を、自分で量子化しただけで使える、という理解も誤りです。
- 一方で、training-only 利用まで禁止だと誤解するのも誤りです。
- 本文が編集されており、一部参加者に混乱を生んでいるため、境界例は comment まで含めて読むべきです。
- **post-cutoff を「検証だけ」に使う**のも Host は推奨しない。ルール上の **Submission の定義**が広いため、解釈リスクがある。

## 補足

- 元画面は相対日時表示なので、厳密時刻は不明です。
- 本メモでは会話時点から `2026/03/10 UTC` 頃、`2026/03/29 UTC` 頃、および追記を `2026/03/29〜2026/03/31 UTC` 頃として正規化しています。
