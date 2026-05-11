# B200 + calls bug fix

- 分類: `error`
- 投稿日: `2026/01/29 UTC` 頃
- 最新コメント日時: `2026/02/28 UTC` 頃
- トピック主: `Simon Frieder`（Competition Host）

## 要約

- このスレッドは、`gpt-oss-120b` を `vLLM` で使う際の `B200 GPU` 固有の不具合共有です。
- `B200 (Blackwell SM100/SM120)` を使い、かつ `tensor parallelism > 1` の構成では、最初のプロンプト後の後続プロンプトが `gibberish output` になる不具合があると報告されています。
- `Simon Frieder` は、この症状を `vLLM 0.13` と当時の最新版の両方で確認したと述べています。
- もっとも簡単な回避策は、`prefix caching` を無効化することです。
  - server 起動時: `--no-enable-prefix-caching`
  - offline inference: `enable_prefix_caching=False`
- prompt が短いか、バッチ内で繰り返しが少ない場合は、この修正による速度低下は大きくないと説明しています。
- ほかにも、attention backend を `Triton` に切り替える方法があるが、環境によっては遅くなる可能性があると補足しています。

## 重要コメント

- `Simon Frieder`（Competition Host、`2026/01/29 UTC` 頃）
  - `B200` 上で `gpt-oss-120b + vLLM + tensor parallelism > 1` のとき、後続プロンプトが壊れる不具合を共有しています。
  - この問題は GitHub issue `vllm-project/vllm#31422` として既に報告済みだと案内しています。
  - 同じ構成でも `H100` では再現しなかったと述べています。
  - 回避策として、`prefix caching を無効化` する方法を最優先で勧めています。
  - 代替策として `Triton backend` への切り替えにも触れています。

- `Tong Hui Kang`（`272位`、`2026/01/29 UTC` 頃）
  - 一瞬 Kaggle で `B200` が使えるようになったのかと思ったが、そうではなかったとコメントしています。
  - `Triton backend` は遅い印象があるが、厳密なベンチマークはしていないと共有しています。

- `OverfitOracle`（`167位`、`2026/01/29 UTC` 頃）
  - `Triton backend` が遅いという経験に同意しています。

- `Simon Frieder`（Competition Host、`2026/01/29 UTC` 頃）
  - Kaggle に B200 が来たわけではないと軽く補足しています。

- `Sangram Patil`（`1267位`、`2026/02/28 UTC` 頃）
  - 期待してしまった、という軽い反応をしています。

- `Parampreets`（`2026/02/28 UTC` 頃）
  - この情報が参考になったとコメントしています。

## スコア向上にとって重要な点

- このスレッドは Kaggle 本番環境そのものの話ではないですが、`外部環境やローカル環境で B200 を使っているチーム` には重要です。
- 特に以下が実務上重要です。
  - `B200 + tensor parallelism > 1` で推論品質が壊れる可能性を知っておく
  - 原因不明の出力崩壊が出たら、まず `prefix caching` を疑う
  - 速度だけでなく、`後続プロンプトの品質異常` を監視する
  - 回避策適用後に、速度と精度の両方をベンチマークする

## 効果的ではなかった取り組み、または注意点

- `B200` 上で出力が壊れているのに、単にプロンプトやモデル品質の問題だと誤認するのは危険です。
- `Triton backend` への切り替えは代替策ですが、速度低下の可能性があるため無条件に最適とは限りません。
- Kaggle に B200 があると勘違いしやすいですが、このスレッド自体は Kaggle 提供 GPU の告知ではありません。

## 補足

- 画面上の日時は相対表示なので、厳密な時刻は不明です。
- 本メモでは会話時点から `2026/01/29 UTC` 頃および `2026/02/28 UTC` 頃として正規化しています。
