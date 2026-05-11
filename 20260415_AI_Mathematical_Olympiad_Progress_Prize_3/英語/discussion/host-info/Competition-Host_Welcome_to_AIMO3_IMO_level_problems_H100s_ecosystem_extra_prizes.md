# Welcome to AIMO3: IMO-level problems, H100s, ecosystem, extra prizes

- Category: `host-info`
- Posted: `2025/11/29 UTC` approx.
- Latest comment: `2026/01/29 UTC` approx.
- Topic author: `Simon Frieder` (Competition Host)

## Original Thread Summary

This thread is a broad launch announcement from the competition host for AIMO3.

It explains the main changes from AIMO2, including:

- `5-digit answers` to make random guessing ineffective
- `two private leaderboard runs` to reward stability rather than luck
- `no more pre-whitelisting` of models, while still requiring license compliance
- access to `128 H100 GPUs` and `Tinker credits`
- extra prizes beyond the main leaderboard
- harder, more IMO-level problems
- flexible time allocation across problems within the total runtime budget
- stronger expectations around reproducibility and dissemination of winning solutions

## Key Discussion Points

- `AlgoHertz` suggested running additional private evaluations for top submissions to reduce luck further.
- `Simon Frieder` replied that more reruns would be preferable in theory, but `N=2` was the practical limit under real-world compute constraints.

- `Nadine Squires` reported persistent `Kaggle Error` failures preventing submission.
- `Simon Frieder` said the host team does not control Kaggle infrastructure and suggested checking with other Kagglers and contacting `@ryanholbrook`.
- `Dustin` from Kaggle Staff added that `Kaggle Error` can also occur when the inference server never boots, and recommended rebuilding from the official demo notebook.

- `Ayaka Kirima` argued that the `50k characters` limit for Math Corpus datapoints was too small.
- `Simon Frieder` later confirmed that the limit was increased to `100k`.

- `FullEmpty` asked about possible CUDA / driver upgrades during the competition.
- `Dustin` explained that Kaggle notebooks usually pin dependencies, so existing notebooks should not break when the platform environment is updated, and that upgrade announcements would be made.

- `Yang Wei Hao` and `Aneesh` asked whether H100s could be used for fine-tuning.
- `Ryan Holbrook` confirmed that H100 usage is allowed for any AIMO3-related purpose, including fine-tuning, subject to abuse monitoring.

- `Shashank Shukla` asked about H100 time limits and quota behavior.
- `Ryan Holbrook` clarified that the `5-hour H100 submission window` does not count against the weekly GPU quota, while interactive H100 usage does consume quota at double rate.

- `Muhammad Ibrahim` asked whether the reference set difficulty aligns with the public set closely enough for validation.
- `Simon Frieder` answered that the reference set is not intended as a validation set and that contestants should build their own validation data.

- `Muhammad` asked for clarification on "no more whitelisting" and license compatibility.
- `Simon Frieder` explained that the absence of pre-approval does not remove the need for license compliance checks.

## Practical Takeaways

- This is a foundational host guidance thread for understanding how AIMO3 is designed.
- Important practical lessons include:
  - optimize for stability, not just lucky high runs
  - do not use the 10 reference problems as a real validation set
  - prefer the official demo notebook as a submission base
  - understand the difference between H100 submission runtime limits and weekly quota usage
  - check model and data licenses carefully even without a formal whitelist process

## Useful Supplement From The AIMO2 Whitelist Thread

- AIMO3 no longer requires pre-whitelisting, but the AIMO2 whitelist thread is still useful as a `practical license-review reference`.
- The most useful carry-over lessons are:
  - use a `trusted source` URL and, when possible, pin to a specific `commit` for reproducibility
  - treat models with missing license files or vague HuggingFace labels like `other` as risky
  - be cautious with `custom licenses`, especially if they include terms such as `revocable` or otherwise create legal uncertainty
  - derived models such as quantized, converted, distilled, or repackaged variants may still inherit restrictions from the underlying base model
  - when publishing your own derived model, avoid choosing a license that is looser than what the upstream model permits
- So, in AIMO3, the practical shift is: you do not need advance approval, but you do need to do your own due diligence.
- This is especially relevant for `Unsloth` conversions, quantized variants, and other third-party reuploads where the base-model license and the derivative-model license may not align cleanly.

## Source Notes

- Some information in this thread was later updated in separate official threads.
  - Example: team size later increased beyond what was described here
  - Example: the Math Corpus datapoint character limit was later raised
- The AIMO2 whitelist thread is not the current rulebook for AIMO3, but it remains useful for understanding concrete license-risk patterns.
- The timestamps on the page are relative, so exact timestamps are not available from the provided capture. This note normalizes them approximately as `2025/11/29 UTC` and `2026/01/29 UTC`.
