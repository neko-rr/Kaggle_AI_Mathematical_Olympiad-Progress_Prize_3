# Perplexed at the variance in the public score for the same notebook

- Category: `community`
- Posted: ~`2026/03/17 UTC` (OP `Aradhye Agarwal`, ~“17 days ago”)
- Latest comment: ~`2026/04/03 UTC` (`Simon Frieder`, Competition Host, ~“5 hours ago”)
- Topic author: `Aradhye Agarwal` (`445th`)

## Thread Summary

The OP observes large swings in **public LB** for **the same notebook** resubmitted (example **41 vs 35**) and finds it surprising if problems are processed independently—getting “all six right vs all six wrong” between those scores seems unlikely—yet many report similar behavior.

**`Ali Haydar Özdağ` (`692nd`)** suggests **dynamic time budgeting** interacts with **problem order**: hard items appearing early may starve later work in one run, while a different permutation may allocate time differently. The OP finds this helpful.

**`wolf` (`39th`)** notes **residual variability** can remain **even with identical order and seeds**.

**`Simon Frieder` (Host)** clarifies a common misunderstanding about “harder problems”: **hardness is model-dependent**—ordering that is “hard→easy” for **model A** may not be for **model B**. Therefore **fixed difficulty ordering is not sensible**; **randomization** is used instead. He also mentions a **data-security** argument for randomization.

## Practical Takeaways

- Treat **time budget × serving order** as a major variance source alongside stochastic decoding.
- The host’s message is the authoritative rationale for **randomized ordering** rather than a global fixed difficulty schedule.
- Expect **some irreducible run-to-run variance** even under controlled seeds/order.

## Source Notes

- Relative timestamps normalized approximately to `2026/03/17 UTC` and `2026/04/03 UTC`.
