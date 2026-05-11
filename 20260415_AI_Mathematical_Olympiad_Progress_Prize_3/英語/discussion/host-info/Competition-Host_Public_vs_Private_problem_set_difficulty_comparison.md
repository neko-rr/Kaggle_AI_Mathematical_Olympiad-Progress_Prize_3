# Public vs Private problem set difficulty comparison

- Category: `host-info`
- Posted: `2026/02/28 UTC` approx.
- Latest comment: `2026/03/30 UTC` approx.
- Topic author: `Simon Frieder` (Competition Host)

## Original Thread Summary

This thread shares a host-side empirical comparison between the `public` and `private` problem sets.

The goal is to address a recurring participant concern: whether strong public leaderboard performance is actually predictive of private leaderboard performance.

The host explains that:

- two open-source models were selected, one weaker and one stronger
- both were run out of the box on public and private problems
- each model was run `100 times per problem`
- `bootstrapping` with `1000 samples` was used to compute `95% confidence intervals` for `pass@n`
- no tool calling, fine-tuning, or advanced optimization tricks were used

The main conclusion is that the public and private sets are of `comparable difficulty`. The private set appears slightly harder in these runs, but the difference is within expected variability. The host also argues that `47/50` is still realistically within reach, because the stronger model already averages `45.5` at `pass@20` on private and reaches `49/50` at `pass@100`.

## Key Discussion Points

- `Simon Frieder` argues that strong public scores should carry over to private, as long as approaches generalize and are not overly public-set-specific.
- He also frames the real challenge not as whether the problems are solvable at all, but whether teams can achieve high performance consistently within Kaggle runtime limits.

- `Gabriel Mirea` pushes back and argues that the real competition may reward access to high-pass stochasticity rather than consistency, since a highly variable strong submission could still win by getting lucky twice.

- `Parthg_0106` replies that this has effectively already happened.

- `Tong Hui Kang` notes that the host experiment differs from actual Kaggle submissions in important ways, including tool calling, context usage, and the difference between `pass@100` and a single submitted answer.

- `Durga Kumari` interprets the analysis as evidence that engineering for reliability under runtime constraints may now matter more than simply finding harder-problem capability gains.

- `Fabian Henning` asks for additional runtime-related analysis.
- `Aneesh` asks detailed methodology questions about token limits, sampling settings, bootstrapping behavior, and a small inconsistency in the unsolved-problem wording.

## Practical Takeaways

- This thread is important because it reduces uncertainty about whether private difficulty is fundamentally different from public difficulty.
- Practical implications:
  - strong public performance is likely meaningful
  - `pass@n` results should not be naively treated as equivalent to single-submission Kaggle performance
  - runtime constraints, answer stability, and consistency engineering remain central
  - the decisive edge may come from converting broad solvability into reliable score under limited-budget inference

## Follow-up (approx. `2026/03/26`–`2026/03/30 UTC`)

- **Tong Hui Kang** (`278th`, ~`2026/03/29 UTC`): notes the chart on X (`https://x.com/AIMOprize/status/2039441022996934783`) differs from the originally posted forum analysis (same color scheme, different content).

- **Fabian Henning** (`486th`, ~`2026/03/30 UTC`): cites the AIMO Prize X thread clarifying **`gpt-oss-120b`** was used because it is widely used by AIMO3 contestants and quick to run; evaluation is similar in spirit to an earlier forum post.

- **Simon Frieder** (Host, ~`2026/03/30 UTC`): encourages following **X/Twitter** for faster updates; forum posts may lag.

- **Simon Frieder** to **Van-Phuc Huynh** (~`2026/03/26 UTC`): important nuance — **`pass@100` does not mean a problem is easy**; often only **1–3** samples are correct out of 100, with wrong answers **clustering** around incorrect modes, so **majority voting alone may not recover** the right answer. The real challenge includes **raising base accuracy** so correct traces appear often enough, and/or **scoring/likelihood** methods to amplify the right signal — beyond “pure variance reduction.”

- **Simon Frieder** to **Aneesh** (~`2026/03/26 UTC`): confirms **yes** to questions about time constraints / full context / max-output style setup; **default** sampling parameters; bootstrapping procedural details to be answered by an MLE in the following days.

- **lakshmig82** (`352nd`) asks Math Corpus Prize timeline; **Simon Frieder**: **rebuttal phase first**, then final winners — likely **within a few weeks**.

- **Fabian Henning** (~`2026/03/27 UTC`) asks whether the host tested picking from e.g. 100 traces and how public accuracy/variance maps to private — **no host reply in the provided capture**.

## Source Notes

- This is a host analysis thread, not a final proof that public and private behavior are identical in all practical setups.
- The timestamps on the page are relative, so exact timestamps are not available from the provided capture. This note normalizes them approximately as `2026/02/28 UTC`, `2026/03/17 UTC`, and follow-ups as `2026/03/26`–`2026/03/30 UTC`.
