# 付帯賞・ドキュメント用アウトライン（AIMO3）

本線スコアと並行する場合の **Math Corpus Prize** と **Writeup / Longest Leader** の最小メモ。

## Math Corpus Prize（概要）

- **新規性 25% / 形式 25% / 性能 50%**（ホスト案内）。
- **長い CoT より短く密度の高い証明・解法**が望ましい。
- **1 datapoint** は通常 **1 問 + 1 解答**；同一問の複数解答は別 datapoint。
- 文字数上限 **100k / datapoint**（緩和済み）。
- 応募は Discussion で明示し、データは Kaggle または Hugging Face で公開。

### 作業チェックリスト（最小）

- [ ] データセット README（ライセンス・出所・再現手順）
- [ ] Discussion write-up（何が新しく、どう性能に効くか）
- [ ] 各 datapoint のメタデータ方針を固定
- [ ] 締切前の **最終コミット**が審査対象

## Writeup（Solution Writeup Prize 想定）

- 学術的な構成：**方法・データ・学習・推論・失敗例・アブレーション**。
- 図表で学習曲線・手法比較・エラー分析を示す。
- **再現性**が評価で重い前提（ホスト案内・賞要項に準拠）。

### 章立てドラフト

1. 概要と貢献
2. データ（自作・外部・ライセンス）
3. ベースモデルと **3/15 cutoff** 遵守の説明
4. 学習（SFT / RL / 蒸留など）
5. 推論パイプライン（ツール、投票、整数抽出）
6. 実験結果（ローカル validation・LB）
7. 限界と今後

## Longest Leader Prize（参考）

- **2026/02/02 UTC** までの **1 位滞在時間の累積**（詳細は rules 要約参照）。
- **Notebook 公開期限**あり。首位を取った版の **保存・紐付け**が重要。
- チームマージ時は **提出回数制限**に注意。

## 内部リンク

- `../日本語/discussion/rules/Competition-Host_The_Math_Corpus_Prize_Repo.md`
- `../日本語/discussion/rules/Kaggle Staff_Longest_Leader_Prize_Clarification.md`
