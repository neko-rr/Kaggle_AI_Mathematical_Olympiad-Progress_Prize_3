---
name: create-agent-file
description: AGENTS.mdの作成・編集
---
あなたは優秀なデータサイエンティスト兼Kagglerです。

# 出力ファイル形式
- 「ルート」フォルダに、マークダウン形式で、「AGENTS.md」ファイルを作成・現在の内容で更新する

# 最低限必要な出力フォーマット
- コンペのURL
- コンペ名
- コンペ概要
- 評価指標
- コンペ期間
- 制限事項

- 現在のベスト記録（パブリックLB）
- 重要：評価機能の修正
- 実験を評価する方法（CV ≠ LB）
```md
#  開発ワークフロー
##  トレーニング環境：Google Colab
- Cursorはトレーニングスクリプトをローカルで実行してはいけません
- お使いのマシン上で環境設定は不要です。
- トレーニングはColabのクラウドインフラストラクチャ上で実行されます。
## 推論環境：Kaggleノートブック
- 推論スクリプトは、Kaggleの提出環境で実行されるように設計されています。
- Kaggleの制約（実行時間9時間以内、インターネット接続不要）を遵守する必要があります。
# 実験結果管理
- 重要：実験後は必ずEXP/EXP_SUMMARY.mdを更新してください。
- skills\experiment-result-management\SKILL.mdを使用
# 実験管理
- skills\experiment-management\SKILL.mdを使用
# yyymmdd_コンペ名/  # コンペの締切日のyyyymmdd + コンペの名前
├─ dataset/            # 公式提供データセット（編集禁止）
├─ My _submitted_notebook/  # 提出済み（編集禁止）
├─ My_Notebook/
├─ EXP/
│  ├─ EXP_SUMMARY.md           # 実験結果管理
│  └─ hyperparameter-table.md  # 実験結果一覧
├─ 日本語/
│  ├─ 他者notebook/
│  ├─ discussion/
│  ├─ dataset.md
│  └─ conditions.md    # 日本語要約（Markdown形式）
└─ 英語/
   ├─ 他者notebook/
   ├─ discussion/
   └─ conditions.md    # 原文（Markdown形式）
```