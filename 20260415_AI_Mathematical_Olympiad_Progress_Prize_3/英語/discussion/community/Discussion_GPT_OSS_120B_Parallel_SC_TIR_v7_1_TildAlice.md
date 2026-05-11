# AIMO3: GPT-OSS-120B + Parallel SC-TIR — What Worked and What Didn't (v7.1)

- Category: `community` (implementation notes / lessons learned)
- Posted: ~`2026/02/05 UTC` (OP `TildAlice`, ~“2 months ago”)
- Latest comment: ~`2026/02/05 UTC`
- Topic author: `TildAlice` (`1113th`)

## Original Post (summary)

**TL;DR:** Reverting aggressive “optimizations” helped. **Temperature diversity hurt math reasoning**; **`temperature = 0.6` fixed** with **more attempts** beat mixing temperatures.

**Stack (as stated):** `GPT-OSS-120B` (MXFP4), `vLLM` (FP8 KV, prefix caching), **parallel SC-TIR** (self-consistency + tool-integrated reasoning), **12 Jupyter kernels × 16 attempts/problem**, **entropy-weighted voting**, **early stop when ≥5 identical answers**, `openai_harmony`, `ReasoningEffort.HIGH`, IMO-style system prompt.

**Regressions (v3→v6 example, score ~31→29):**

- Mixed temperatures **0.6/0.8/1.0/1.2** → high temps add noise / pollute voting  
- **early_stop 4** too fragile vs **5**  
- **Fewer workers/attempts (12×12)** weakens voting vs **12×16**  
- **Aggressive context pruning (75%)** removes useful intermediates too early  

**v7.1 choices:** fixed **0.6**, **early_stop=5**, **16 attempts**, **85% pruning**, keep v6 bugfix env vars (`VLLM_TARGET_DEVICE=cuda`, `PYTORCH_ALLOC_CONF=expandable_segments:True`, etc.).

**Time budget (in post):** adaptive per-problem **150–480s**, early problems **1.4×** share, late **0.7×**, totals described as **8h45 of a 9h cap**—**this conflicts with AIMO3’s official GPU notebook limit (5 hours)**; likely **local/off-Kaggle** profiling (see comment below).

**Next ideas:** **GenSelect**-style judging across solution chains; **confidence-based abstention** for penalized accuracy.

## Comments

- **`hongyu Guo` (`537th`)**: notes the mismatch between **GPU notebook ≤5h** (competition rule) and the **9h / 8h45** narrative in the post.

- **`TwangyGarlic449` (`1562nd`)**: experimenting with **random temperatures in ~0.6–1.2**; will check for the same pitfall; thanks for sharing.

## Practical Takeaways

- For **single-answer math**, **multi-temperature ensembles** may **degrade** voting quality—worth ablating on your own pipeline.
- **Sample count** often matters more than shaving workers when using **voting/weighting**.
- Always reconcile reported **runtime budgets** with **Kaggle submission constraints** before copying settings.

## Source Notes

- Self-reported notebook engineering; **not independently verified** here.
- Timestamps normalized approximately to `2026/02/05 UTC`.
