---
name: discussion-summary
description: KaggleコンペのDiscussionの要約
---

入力のDiscussionを日本語で要約して下さい。
その上で何がスコア向上にとって重要か、また、効果的ではなかった取り組みについてもまとめて下さい。

# 出力時注意点

- UTCの時間表記で、yyyy/mm/dd形式で統一してください
  - 投稿日時を意識して、要約してください。最新情報で判断するために必要です。
  - 最新コメント日時は必須（重要なコメントは、コメント日時を明記）
- 誰が書いた意見かと内容を重視してください
  - Competition HostやKaggle rank上位者の意見は、有効な可能性があります
  - コメント者名とコンペ順位を記載してください
- 過去に作成された同じdiscussionが無いかを確認してください。もし、存在する場合は、新規情報があれば、追記してください

## 出力ファイル形式

- 「yyyymmdd\_コンペ名/日本語/discussion/」フォルダに、マークダウン形式で、「discussion名.md」ファイルに日本語要約を作成する
- 「yyyymmdd\_コンペ名/英語/discussion/」フォルダに、原文をマークダウン形式で、「discussion名.md」ファイルとして格納する
- もし、「Competition Host」がトピック主の場合は、「Competition-Host_discussion名.md」ファイルとする
- もし、「Kaggle Staff」がトピック主の場合は、「Kaggle Staff_discussion名.md」ファイルとする
- もし、「エラー」に関する事が主題のトピックの場合は、「～/discussion/error/」フォルダに作成する
