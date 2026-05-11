# Welcome to AIMO3: IMO-level problems, H100s, ecosystem, extra prizes

- 分類: `host-info`
- 投稿日: `2025/11/29 UTC` 頃
- 最新コメント日時: `2026/01/29 UTC` 頃
- トピック主: `Simon Frieder`（Competition Host）

## 要約

- このスレッドは、AIMO3 開始時の `Competition Host` による総合案内です。
- AIMO2 からの主な変更点、計算資源、評価方針、提出運用、追加賞、ライセンス方針などがまとめて説明されています。
- 特に、`5桁回答`、`private 2回実行による安定性評価`、`H100 利用可能`、`whitelisting 廃止` が大きな変更点として強調されています。

## 重要コメント

- `Simon Frieder`（Competition Host、`2025/11/29 UTC` 頃）
  - AIMO3 の全体像として、AIMO2 からの改善点を整理しています。
  - `5桁回答` によってランダム当てが現実的でなくなるようにしたと説明しています。
  - private leaderboard を `2回実行` し、1回だけ正解した場合は `0.5点` とすることで、安定性を重視すると述べています。
  - `2026/03/15` までは、ライセンス要件を満たす限り幅広いモデル利用を認める方針を説明しています。
  - `128 H100 GPUs` と `Tinker credits` を提供し、大規模研究室以外にも戦える機会を広げたいと述べています。
  - 追加賞として、モデル精度以外の貢献も評価する仕組みを導入したと説明しています。
  - 問題難易度は AIMO2 よりさらに上がっており、IMO 級に近いことを強調しています。
  - 総計算時間内で問題ごとの時間配分を自由に決められるとも説明しています。

- `AlgoHertz`（`988位`、`2026/01/29 UTC` 頃）
  - private rerun を上位だけ追加で複数回回す方式を提案し、luck の影響をさらに減らせないかと質問しています。

- `Simon Frieder`（Competition Host、`2026/01/29 UTC` 頃）
  - より多く回せれば理想だが、現実的な計算資源制約から `N=2` が限界だったと回答しています。
  - より良い評価法については今後も働きかけたいと述べています。

- `Nadine Squires`（`3208位`、`2026/01/29 UTC` 頃）
  - `Kaggle Error` が続き、提出できない問題を相談しています。

- `Simon Frieder`（Competition Host、`2026/01/29 UTC` 頃）
  - Kaggle インフラ自体はホスト側で制御できないため、他参加者や `@ryanholbrook` に相談するよう案内しています。

- `Dustin`（Kaggle Staff、`2026/01/29 UTC` 頃）
  - `Kaggle Error` はインフラ障害だけでなく、`inference server が起動しない` 場合にも起こりうると補足しています。
  - `submission demo notebook` を土台にするのが安全だと勧めています。

- `Ayaka Kirima`（`1658位`、`2025/11/29 UTC` 頃）
  - Math Corpus Prize の `50k characters` 制限は厳しすぎるのではと提案しています。

- `Simon Frieder`（Competition Host、`2025/12/29 UTC` 頃）
  - 後に `100k characters` へ緩和したと回答しています。

- `FullEmpty`（`298位`、`2025/11/29 UTC` 頃）
  - CUDA / driver 更新の見通しを質問しています。

- `Dustin`（Kaggle Staff、`2025/11/29 UTC` 頃）
  - Notebook は通常 dependency が pin されるため、後続の環境更新でも既存 notebook が壊れにくいと説明しています。
  - driver / CUDA 更新は案内付きで進める方針を示しています。

- `Yang Wei Hao`（`1086位`、`2025/11/29 UTC` 頃）と `Aneesh`（`606位`、`2025/11/29 UTC` 頃）
  - H100 を fine-tuning に使えるか質問しています。

- `Ryan Holbrook`（Kaggle Staff、`2025/11/29 UTC` 頃）
  - AIMO3 関連用途であれば H100 を fine-tuning に使ってよいと明言しています。
  - ただし、乱用監視はあると補足しています。

- `Shashank Shukla`（`2025/11/29 UTC` 頃）
  - H100 の 5時間制限と quota を質問しています。

- `Ryan Holbrook`（Kaggle Staff、`2025/11/29 UTC` 頃）
  - 提出時の H100 `5時間制限` は weekly GPU quota に含まれないと説明しています。
  - 一方で、interactive 利用の H100 は通常 quota を消費し、`2倍レート` だと補足しています。

- `Muhammad Ibrahim`（`748位`、`2025/11/29 UTC` 頃）
  - reference set と public LB の乖離について質問しています。

- `Simon Frieder`（Competition Host、`2025/11/29 UTC` 頃）
  - reference set は validation 用ではなく、あくまで reference 用だと明確化しています。
  - 自前 validation set を作るべきだと述べています。

- `Muhammad`（`2773位`、`2025/11/29 UTC` 頃）
  - `no more whitelisting` と `compatible license` の意味を質問しています。

- `Simon Frieder`（Competition Host、`2025/11/29 UTC` 頃）
  - 事前承認が無いだけで、ライセンス適合性の確認は残ると説明しています。

## スコア向上にとって重要な点

- このスレッドは、AIMO3 の設計思想と運用前提を理解するうえで重要です。
- 特に以下が実戦上重要です。
  - `安定性` が private 評価で重要になる
  - reference 10問は validation 用としては小さすぎる
  - 提出は `demo notebook` ベースで進める方が安全
  - H100 の提出制限と interactive quota の違いを理解して運用する
  - whitelist 廃止でも、ライセンス確認は必要

## 効果的ではなかった取り組み、または注意点

- reference set の結果だけで notebook の強さを判断するのは危険です。
- 提出テンプレートを大きく崩すと `Kaggle Error` の切り分けが難しくなります。
- whitelist 廃止を、ライセンス確認不要と誤解してはいけません。
- 本文の一部情報は後続スレッドで更新されています。
  - 例: `team size = 8` は後に `20` へ変更
  - 例: Math Corpus の `50k` 制限は後に `100k` へ変更

## AIMO2 Whitelist Thread からの補足

- AIMO3 では事前ホワイトリスト制度は不要ですが、AIMO2 の whitelist thread は `ライセンス確認の実務ガイド` として今でも有用です。
- 特に役立つ点は以下です。
  - `trusted source` の URL と、可能なら `特定 commit` まで固定して管理すると再現性確認がしやすい
  - HuggingFace 上でライセンス表示が `other` のように曖昧だったり、ライセンスファイル自体が無いモデルは危険
  - `custom licence` でも、`revocable` のような文言や解釈が不安定な条項があるとリスクが高い
  - 量子化版、変換版、distill 版などの派生モデルでも、元モデルのライセンス制約を引き継ぐ可能性がある
  - 派生モデルを公開する際は、元ライセンスより緩いライセンスを安易に付けない方が安全
- つまり AIMO3 では「承認を取りに行く必要はない」が、「自分でライセンスの危険信号を見抜く必要はある」と考えるのが実務的です。
- 特に `Unsloth` 変換版や量子化モデル、独自アップロードの派生モデルを使う場合は、元モデル・派生モデルの両方でライセンス表記を確認した方が安全です。

## 補足

- このスレッドは開始時の包括案内として有用ですが、一部は後続の公式スレッドで更新されています。
- AIMO2 の whitelist thread は現行ルールそのものではありませんが、`どのようなライセンスが危険か` を具体例つきで把握する資料として価値があります。
- 本メモでは会話時点から `2025/11/29 UTC` 頃と `2026/01/29 UTC` 頃で正規化しています。
