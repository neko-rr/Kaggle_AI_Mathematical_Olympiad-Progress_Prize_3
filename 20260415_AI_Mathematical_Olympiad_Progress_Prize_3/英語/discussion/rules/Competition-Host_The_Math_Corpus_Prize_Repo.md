# The Math Corpus Prize Repo

- Category: `rules`
- Posted: `2026/01/29 UTC` approx.
- Latest comment: `2026/02/29 UTC` approx.
- Topic author: `Simon Frieder` (Competition Host)

## Original Thread Summary

This thread is an official host guidance post about the `Math Corpus Prize`.

Main points from the host:

- datasets can be updated until the `2026/02/09 UTC` deadline
- evaluation will use the `latest timestamped version` before the deadline
- the host prefers `short, dense, high-signal proofs` over long proof traces
- human-generated data that LLMs cannot easily replicate is likely to be viewed as more novel
- novelty matters, but it counts for only `25%` of the score, while performance improvement is the largest factor
- the per-datapoint character limit was increased from `50k` to `100k`, and will not be raised further

The host also asks contestants to mention their dataset submission in the thread comments.

## Key Discussion Points

- `@kaggleqrdl` asked how the `Performance (50 points)` criterion would actually be judged, including whether harder-question improvements matter more, who should show ablations, and how to separate dataset effects from prompting, tooling, or model-selection improvements.

- `Simon Frieder` replied that because submissions will be highly diverse, it is difficult to define a fully objective hard criterion in advance. He explained that properly measuring dataset value across models, fine-tuning setups, and prompting scenarios would require a very large evaluation effort. So the published criteria are directional, and final assessment will be based on overall judgment.

- `Aneesh` asked how the `100k characters` rule should be interpreted, especially for RL-style data with multiple answers for the same question.

- `Simon Frieder` answered that in most math datasets, `1 datapoint = 1 question + 1 solution`, and if the same question has multiple different answers, those would typically count as separate datapoints.

- `Nayananshu Garai` asked whether datasets could be updated until the deadline.
- `Simon Frieder` confirmed that updates are allowed at any time, but only the last commit before the deadline will be assessed.

- `S J Moudry` asked whether the deadline was indeed `2026/02/09 23:59 UTC`.
- `Simon Frieder` confirmed that it was correct and added that later updates, while not judged for the prize, can still help the community.

- `Aaditya Paudel` explained that they missed the deadline after losing a long discussion draft and asked how they should now share their work.
- After an internal check, `Simon Frieder` clarified that a `PDF counts as a submission`, because no strict submission format had been specified, and what matters most is the quality of the writeup rather than its exact form.

## Practical Takeaways

- This is a host guidance and rules thread, but it also gives useful strategy signals for dataset creation.
- Stronger candidates are likely to emphasize:
  - short, dense, high-information reasoning data
  - human-generated or hard-to-replicate content
  - clear datapoint structure
  - evidence that the dataset improves mathematical reasoning performance
- Contestants should also manage deadline risk carefully and avoid leaving writeup work to the last minute.

## Source Notes

The timestamps on the page are relative, so exact timestamps are not available from the provided capture. This note normalizes them approximately as `2026/01/29 UTC` and `2026/02/29 UTC`.
