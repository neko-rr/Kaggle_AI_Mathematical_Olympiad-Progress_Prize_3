# B200 + calls bug fix

- Category: `error`
- Posted: `2026/01/29 UTC` approx.
- Latest comment: `2026/02/28 UTC` approx.
- Topic author: `Simon Frieder` (Competition Host)

## Original Thread Summary

This thread shares a bug report and workaround for teams using `gpt-oss-120b` with `vLLM` on `B200 GPUs`.

Main points:

- on `B200` GPUs (`Blackwell SM100/SM120`), with `tensor parallelism > 1`, subsequent prompts may produce `gibberish output`
- the issue was observed on both `vLLM 0.13` and the latest release at the time
- the easiest workaround is to disable `prefix caching`
  - server mode: `--no-enable-prefix-caching`
  - offline inference: `enable_prefix_caching=False`
- if prompts are short or not frequently repeated within a batch, the slowdown from disabling prefix caching may be limited
- another workaround mentioned in the linked GitHub issue is switching the attention backend to `Triton`, though this may be slower depending on the setup

The host also notes that the same setup did not reproduce the issue on `H100` machines.

## Key Discussion Points

- `Simon Frieder` shared the bug and pointed readers to GitHub issue `vllm-project/vllm#31422`.
- `Tong Hui Kang` said they briefly thought Kaggle had added B200 access, but that was not the case, and added that Triton felt slower in their experience.
- `OverfitOracle` agreed with the impression that Triton backend is slower.
- `Simon Frieder` clarified that there were no B200s on Kaggle.
- Later comments mainly reacted positively to the usefulness of the note.

## Practical Takeaways

- This is most relevant for teams using `B200` outside Kaggle or in other environments.
- If output quality collapses after the first prompt in a multi-GPU B200 setup, `prefix caching` should be one of the first suspects.
- Benchmark both quality and speed after applying the workaround, since some fixes may trade stability for performance.

## Source Notes

- This is not a Kaggle hardware announcement; it is a host-shared bug workaround note.
- The timestamps on the page are relative, so exact timestamps are not available from the provided capture. This note normalizes them approximately as `2026/01/29 UTC` and `2026/02/28 UTC`.
