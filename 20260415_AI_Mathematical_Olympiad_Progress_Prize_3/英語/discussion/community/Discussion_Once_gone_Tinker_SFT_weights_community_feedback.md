# Once gone, they're gone 😅 (Tinker SFT weights — community testing)

- Category: `community`
- Posted: ~`2026/03/26 UTC` (OP `HARRABI Raouf`)
- Latest comment: ~`2026/03/30 UTC` (`JK-Piece` and others)
- Topic author: `HARRABI Raouf` (`14th`)

## Thread Summary

`HARRABI Raouf` publishes **Tinker SFT** weights trained on a **~1K** dataset (Kaggle **Dataset** / **Models** links in the original thread) and asks the community for help testing because they are **out of Kaggle GPU credits**. They want feedback on **OOM**, **merge vs direct adapter loading**, **code patterns**, and **accuracy** before spending remaining credits—“**once those credits are gone, they’re gone**.”

Community reports cluster into:

- **Adapter naming / merge mechanics**: `JK-Piece` suggests **Tinker LoRA** differs from HF/PEFT mainly by **`attn` vs `self_attn`** naming; after renaming, **standard PEFT merge/unload** works; quantized model scored **37/50** with their own adapters; first attempt with **Tinker cookbook** merge **failed**.
- **Runtime reliability**: `Ali` reports **unmerged** adapters are slow and often cause **server failures**; a submission scored **12/50** (many zeros). **CPU merge** (inspired by another discussion, custom implementation) yielded **9/10** on `reference.csv` and a **36/50** LB submission. They uploaded code via Kaggle’s **code section** and avoid posting direct links here due to a prior **account warning**.
- **Negative merge outcomes**: `Muhammad Ibrahim` fine-tuned on **>83M tokens**, merged “the same way,” saw **2/10** on reference and **9/50** on LB—suspects incorrect merge. Others report **LoRA target name mismatches** for Tinker checkpoints even on newer `vLLM`.
- **OOM / KV cache**: `NNMax` notes **direct LoRA loading** often **OOMs** at longer context; **merging** is the practical path; warns **`merged_4bit_forced`-style** merges can **hurt quality**.
- **Merged public model sanity checks**: `Ali Haydar Özdağ` hits **negative available KV cache memory**; loading the published **merged model** runs much faster than baseline but scores **0/10** on reference—possible **bad merge** or **prompt mismatch**. `Akagha Chimgozirim` sees **all-wrong** predictions, **dominant `0`**, **very fast** generations (~**0.2–2.7s** on many threads), and **repeated spurious answers across problems**—strong signal of a broken pipeline.
- Topic author plans **dequantize → merge → requantize** and acknowledges **merge code needs refinement**.

Training cost anecdote from OP: about **30 minutes** and **~$10** credit on a **laptop**, emphasizing **Harmony + tool calls** in training; evaluation on **50 hard** problems inside Tinker looked fine before Kaggle-side issues.

## Practical Takeaways

- Treat **Tinker → vLLM/Kaggle** as a **high-integration-risk** path: validate on **reference.csv** before trusting LB scores.
- Prefer **merged weights** for **120B + long context** stability, but avoid **forced low-bit merges** that degrade quality.
- **Server failures during submit** can dominate LB if failures return **zero/score collapse**.

## Source Notes

- Relative timestamps normalized approximately to `2026/03/26 UTC`–`2026/03/30 UTC`.
- Exact Kaggle URLs are omitted here; search the competition discussions/datasets for `harrabiraouf` / thread title if needed.
