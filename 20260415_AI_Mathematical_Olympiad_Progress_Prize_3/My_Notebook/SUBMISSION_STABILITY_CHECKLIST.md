# AIMO3 提出安定性チェックリスト

この文書は [AIMO3 戦略プラン](https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3) の **提出成功率最優先** 方針に沿った実務チェックです。

## 基本原則

1. **Accelerator は H100 を選ぶ**（チーム方針: 本番主戦は H100）。設定・バッチ・TP は H100 VRAM に合わせて調整する。
2. **公式デモ Notebook を `Copy and Edit` で起点にする**（import だけで済ませない）。
3. **`inference_server.serve()` / `run_local_gateway` の流れを変えない**（推論ロジックは `predict` 内に閉じ込める）。
4. **GPU Notebook は提出時 5 時間以内**。interactive と commit の成否は別物として両方確認する。
5. **private 2 回実行のどちらかが失敗すると採点されない**（OOM・timeout・未起動を潰す）。

## 起動前チェック

- [ ] Accelerator が **H100**（主戦方針）で、Notebook メタデータで `isGpuEnabled: true` になっている。
- [ ] **Internet 無効**のまま依存が解決するか（`pip install` はオフライン用 wheel 等）。
- [ ] `kaggle_evaluation` がマウントされる **推奨イメージ** で動いている（問題があればデモ Notebook を fork）。
- [ ] 重いモデル起動（vLLM 等）は **提出前に interactive で 1 周**し、ログに `libcuda` 不足などが出ていない。

## 実行中チェック

- [ ] 問題は **ランダム順** で来る前提で、グローバル状態・キャッシュが順序に依存していない。
- [ ] **時間予算**：50 問 × 平均上限を逆算し、最後の数問で time budget が枯渇しないようリザーブする。
- [ ] **メモリ**：問題ごとに `gc.collect()` 等でリークを防ぐ（過剰に毎回フルクリアすると遅くなるので要調整）。
- [ ] 例外時は **必ず整数 0〜99999 を返す**（クラッシュよりフォールバック回答の方がマシな場合の設計）。

## 提出直前チェック

- [ ] **デモ Notebook 無改変**で 1 回 Submit が通る（環境要因の切り分け）。
- [ ] 自前変更は **差分が最小**か（diff を見て API 周りを触っていないか）。
- [ ] 失敗した Submit が **日次枠を消費する**前提で、本番前に動作確認済みか。
- [ ] H100 **キュー待ち**に備え、締切直前だけに依存しない。

## 既知の論点（discussion 要約）

- `Kaggle Error` はサーバ側だけでなく **推論サーバが起動しない**場合もある。
- **B200 + vLLM + tensor parallel > 1** の環境では **prefix caching 無効化**が必要な場合あり（Kaggle 外の検証時）。
- テストデータ更新後は **rescore は prediction のみ**／**新データで Notebook を回すには再提出**が必要。

## 参照

- コンペ条件: `../日本語/conditions.md`
- データ: `../日本語/dataset.md`
