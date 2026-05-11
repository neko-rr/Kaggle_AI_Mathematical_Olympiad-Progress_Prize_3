# 15th March Cutoff Rule for New Models. A FAQ to clarify.

- Category: `rules`
- Posted: `2026/03/10 UTC` approx.
- Latest comment: `2026/03/31 UTC` approx.
- Topic author: `Simon Frieder` (Competition Host)

## Original Thread Summary

This thread is a host FAQ clarifying how the `15 March cutoff` for new runtime `AMLTs` should be interpreted.

Core rule summary:

- external models released after `2026/03/15` cannot be used directly at `runtime`
- those same models may still be used for `training-only` purposes such as distillation or synthetic data generation
- anything your own team genuinely creates is not treated as an external AMLT
- software and libraries such as `vLLM` are not AMLTs and are therefore not restricted by this rule

The host explains that the purpose of the rule is to stop the end of the competition from turning into a pure chase for the newest public model release, and to instead push teams toward optimizing and extending the models already available before the cutoff.

## Key Discussion Points

- `IceBeam777` asked whether `nvidia/gpt-oss-puzzle-88B` should be allowed because its ingredients, methods, and upstream components appear open.
- `Simon Frieder` answered that the model is `ineligible`, but said that if a team recreates it themselves from open training scripts and data, then that recreated artifact could be used because it would be their own creation.

- `Aaditya Paudel` and `Chan Kha Vu` asked about `nvidia/Nemotron-Cascade-2-30B-A3B`, especially because it is fully open-source.
- `Simon Frieder` clarified that it is still `not allowed` at runtime because it was released after the cutoff date.
- He added an edit to the main post explicitly stating that even fully open-source post-cutoff models do not become eligible automatically.

- `AlgoHertz` asked whether post-cutoff updates to `vLLM` or other software would also be disallowed.
- `Simon Frieder` answered that software, libraries, and similar tooling are not AMLTs, so `vLLM` can be used at any version.

- `Jan Disselhoff` asked whether personally quantizing a post-cutoff model would make it allowed.
- `Simon Frieder` answered no, because the base model itself would still be post-cutoff.

- `Chan Kha Vu` later criticized the rule as permitting a kind of soft-copy through aggressive distillation.
- `Michael Poluektov` (`2890th`) commented that the edited wording appeared to contradict an earlier version.

## Follow-up (approx. `2026/03/29`–`2026/03/31 UTC`)

- **`Aneesh` (`627th`)** asked whether fully fine-tuning *all* weights starting from a post-cutoff base model would become eligible if no original parameters remain, and how that differs from “recreating” a checkpoint.

- **`Simon Frieder` (Host, ~`2026/03/30 UTC`)** answered **no**: using a runtime fine-tuned model created that way still counts as **essential use** of a post-`2026/03/15` model under the competition rules (cites rules language on finetuned LLMs and the requirement that runtime AMLTs be released before the cutoff). He contrasts this with **distillation into a different model**, which is not the same kind of essential use. Corner cases may be handled case-by-case; he points to discussion `687017` and related write-ups.

- **`Aneesh`** also shared anecdotal experience that **`gpt-oss-puzzle-88B`** was not worth the hype in their tests (somewhat faster but ~**1.2× more tokens** on average). **`Chew Kok Wah` (`57th`)** asked for scores; **`Aneesh`** replied they lost several days on it.

- **`Mirza Milan Farabi` (`243rd`)** asked whether it is OK to use post-`15 March` models for experiments while keeping an older model for the “final” submission.

- **`Simon Frieder` (Host, ~`2026/03/30 UTC`)** called this a **gray area** and **advised against** it: the rules’ definition of a **Submission** covers more than just the last notebook/model.

- **`Simon Frieder` (Host, ~`2026/03/27`–`2026/03/30 UTC`)** re-confirmed to **`Chan Kha Vu`**: if a post-cutoff model is used only as a **teacher** and the **submitted runtime model** is the distilled/smaller student (not the post-cutoff weights), that is allowed. He reiterated the anti–copy-and-submit intent of the rule. A short reply **“Yes, distillation is permitted.”** was also posted.

## Practical Takeaways

- For runtime use, teams should stay anchored to models released on or before `2026/03/15`.
- Post-cutoff strong models can still be valuable as:
  - teachers for distillation
  - synthetic data generators
  - offline research references
- Toolchain upgrades remain allowed, so inference optimization via software updates is still on the table.
- The rule shifts the endgame from "import the newest model" toward "optimize or recreate your own system".
- **Full finetunes** of a post-cutoff base model intended for **runtime** remain **disallowed** even if weights are completely rewritten (per host clarification); **distillation into a separate runtime model** is the supported pattern.
- Using post-cutoff models **only for offline benchmarking** while “keeping” a compliant final submission is **not clearly safe**; host discourages relying on that interpretation.

## Source Notes

- This thread is especially important because it addresses several borderline cases that are easy to misread from the Rules tab alone.
- The timestamps on the page are relative, so exact timestamps are not available from the provided capture. This note normalizes them approximately as `2026/03/10 UTC`, `2026/03/29 UTC`, and follow-ups as `2026/03/29`–`2026/03/31 UTC`.
