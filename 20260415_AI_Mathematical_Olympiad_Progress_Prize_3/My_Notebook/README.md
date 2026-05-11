# My_Notebook — AIMO3 戦略プラン実装

[Kaggle AIMO3](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3) の戦略プランに対応した **ローカル用補助ファイル** です。提出 Notebook 本体は Kaggle 上で公式デモを fork して作成してください。

**計算方針**: 本番は **H100** を主戦とする。開発・提出検証も可能な限り H100 に合わせ、軽量 Fallback は保険用。

| プラン項目 | このフォルダの成果物 |
|------------|----------------------|
| 提出安定性 | [SUBMISSION_STABILITY_CHECKLIST.md](SUBMISSION_STABILITY_CHECKLIST.md) |
| 分散低減 | [INFERENCE_VARIANCE_GUIDE.md](INFERENCE_VARIANCE_GUIDE.md), [answer_utils.py](answer_utils.py) |
| 自前 validation | [local_validation.py](local_validation.py), [sample_validation.jsonl](sample_validation.jsonl) |
| Fallback | [FALLBACK_COMPUTE_GUIDE.md](FALLBACK_COMPUTE_GUIDE.md) |
| 付帯賞 | [SIDE_PRIZES_OUTLINE.md](SIDE_PRIZES_OUTLINE.md) |

## ローカル検証の試行

```bash
cd My_Notebook
python local_validation.py --data sample_validation.jsonl --runs 3
```

`default_stub_solve` は常に `0` を返すため、正解率は意味を持ちません。**自前の `solve_fn` に差し替え**て利用してください。

## 提出 Notebook（戦略反映の生成物）

- ベース: `../My _submitted_notebook/44-50-let-me-over-cook-8de041_Version2.ipynb`
- 生成先: `../My _submitted_notebook/AIMO3_submit_strategy_H100_20260330.ipynb`
- 再生成: `python build_submission_notebook.py`（このディレクトリで実行）

## コンペ条件の要約

- `../日本語/conditions.md`
- `../日本語/dataset.md`
