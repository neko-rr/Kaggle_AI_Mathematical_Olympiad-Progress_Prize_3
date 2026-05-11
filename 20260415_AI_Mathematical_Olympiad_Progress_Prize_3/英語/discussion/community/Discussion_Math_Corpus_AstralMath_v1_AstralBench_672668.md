# [Math Corpus Prize] AstralMath-v1 + AstralBench (discussion/672668)

- Category: `community` (Math Corpus Prize entry / dataset announcement)
- Thread URL: <https://www.kaggle.com/competitions/ai-mathematical-olympiad-progress-prize-3/discussion/672668>
- Posted: ~`2026/02/05 UTC` (OP `Nguyen`, ~“2 months ago”)
- Latest comment: ~`2026/03/27 UTC` (`Nguyen` reply to `jojobagel`, ~“8 days ago”)
- Topic author: `Nguyen` (`406th`)

## Original Post (high-level)

`Nguyen` introduces **AstralMath-v1**, a large **multi-model tool-integrated reasoning (TIR)** dataset for competitive math (JSONL), plus **AstralBench** (50-problem **CSV** benchmark) and **AstralMath-v1-ErrorTraces** (**520k+** failure traces).

Key ideas in the opening write-up:

- **Seven frontier models** independently generate TIR trajectories per question (not single-teacher distillation).
- Heavy **filtering** (length, images, trivial answers, MC formats, duplicates, metadata, and **gpt-oss-120b single-attempt “too easy” removal**).
- **AIMO3-style synthetic transforms** (modular arithmetic, powers, symbol substitution, rewrites) with **12-run consensus verification** for numeric correctness.
- Generation in a **Kaggle-aligned Docker** environment; randomized tool timeouts; **stage1** (broad) vs **stage2** (hardest) splits; detailed **changelog** over time.
- Benchmark numbers appear for **gpt-oss-120b** notebooks on AstralBench (e.g., **~9–15/50** depending on settings/time multipliers, per the thread text).

## Compliance / quality incidents discussed

- **`Ayaka Kirima`**: warns **Project Euler** terms may be violated → **`Nguyen` updates** the dataset and adds **~12k** datapoints (see changelog).
- **`imo-bench-algebra-039`**: **`@baytree1238`** finds a **coefficient typo** inherited from upstream **IMO AnswerBench**; fix noted in **DeepMind AnswerBench-v2**; users told to **upgrade** derived benchmarks.

## Selected Q&A

- **`jojobagel`**: how **AstralBench’s 50** differ from AstralMath.  
  **`Nguyen`**: **not sampled from AstralMath**; curated from **IMO-Bench, HMMT, SMT, …** for difficulty/topic balance simulating AIMO3 LB; uses **gpt-oss-120b** filtering (e.g., **pass@16** difficulty / heavy tool use vs **~12–15/50** correct in the benchmark notebook narrative). Announces **~10k** AstralMath replacements + one AstralBench swap for quality.

- **`Vivek Pandey`**: whether filtering targets **questions gpt-oss cannot solve**.  
  **`Nguyen`**: describes **Pre-Filter 1/2**; notes it’s **hard** to get huge volumes that **fail pass@16** from public pools alone; suggests **`success_rate`**, traces from **other models**, and **stage2** for RL/hard training.

- **`Ayaka Kirima`**: why only **four Euler** items in benchmark.  
  **`Nguyen`**: many Euler items are **ill-suited** (images, enormous numerics); full **981** Euler dump linked separately.

- **`@kaggleqrdl`**: synthetic transforms are **neat but risky**; jokes about **reward hacking** vs **range leakage**; suggests mixing **small-answer** questions.  
  **`Nguyen`**: explains safeguards (**integer answers in a bounded range**, **consensus**, **90–10 mixer** logic) with prompt/code excerpts.

- **`JK-Piece`**: infrastructure for **DeepSeek V3.2** at scale; table interpretation.  
  **`Nguyen`**: **4× B200** + APIs; **DeepSeek run first**, **GPT-OSS-120B** added later; **~50k** GPT traces removed due to extraction bugs; **Step-3.5-Flash** under-run.

- **`Felix Yu`**: **thinking mode** for DeepSeek.  
  **`Nguyen`**: **thinking** + **improvement iterations** until shorter/faster-correct solutions (**GLM-5 / Kimi** exceptions noted).

## Practical Takeaways

- **AstralBench** is positioned as a **50-problem offline probe** compatible with public notebooks’ CSV workflow.
- Treat upstream **benchmark typos** and **license constraints** as **living issues**—follow **changelog** and author notices.
- Reported **finetune experiments** in the thread do **not** always beat base **gpt-oss-120b**; expect **dataset quality ≠ automatic LB gain**.

## Source Notes

- The opening post is extremely long; this file summarizes **discussion dynamics** and **risk notes**, not every table.
- Timestamps normalized approximately to `2026/02/05 UTC`–`2026/03/27 UTC`.
- Teams must independently verify **AMLT / licensing / redistribution** when using traces from multiple external models.
