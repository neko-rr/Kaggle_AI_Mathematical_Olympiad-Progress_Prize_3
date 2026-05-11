# How stable is the 44/50 public notebook for you?

- Category: `community`
- Posted: ~`2026/03/22 UTC` (OP `Andreas Bisiadis`)
- Latest comment: ~`2026/04/03 UTC`
- Topic author: `Andreas Bisiadis` (`142nd`)

## Thread Summary

The OP reports that when using the main feature of the well-known **44/50** public notebook—the **three verbose prompts**—their **public LB** results land around **34–35 every time**, and asks whether others see the same instability versus the headline score.

Replies show **wide empirical spread**: many users report **35–42** (single runs or bands), while some mention **39** stabilizing, **40–41** on private experiments, or **one-off 41**. Several participants argue **44 is unusually lucky** given thousands of forks and high variance. Themes include **problem order / time budgeting** (hard problems starving later easy ones), **generating correct reasoning but selecting the wrong final answer**, and **entropy-weighted aggregation hurting** one user’s score.

There is also a strategic sub-thread (`Vladimir Demidov`, `Fabian Henning`) on whether to stop “LB chasing” and instead weigh **submission age, variance, and resubmission policy**, noting **private may differ substantially from public**.

## Notable Comments (selected)

- **`parthenos` (`6th`)**: similar experience; considers the **44/50** outcome **lucky**; private notebook varies **40–41**, wants lower variance.
- **`Fabian Henning` (`486th`)**: **one submission scored 41**; argues **44** is **extremely lucky** given copies, time evolution of LB, and variance; imagines a broad distribution **~34–44** with **very low mass at the top**.
- **`GG Ayo (AyoGG)` (`376th`)**: reports **41 and 42** on 50 problems; elsewhere **37–42** across submissions.
- **`Rustam Bazarbayev` (`29th`)**: **ordering matters**; stuck on hard problems → less time for easier ones; model may produce correct work but **pick the wrong answer**; ~**41** with inconsistency; **entropy weighting decreased** his score; `Fabian` points to `discussion/686541`.
- **`Fabian` / `Vladimir Demidov` (`42nd`)**: discuss preferring an **older, steadier ~39** over a **recent ~40** when late competition forks are high-variance; **private leaderboard need not track public 1:1**.
- **`Overthinker` (`771st`)**: second submit **36**; first crashed (**server error**).

## Practical Takeaways

- Treat **44/50** as a **rare tail outcome**, not a reproducible default for the verbose configuration.
- Expect **strong sensitivity** to **budgeting, serving order, and aggregation**.
- For final submission selection, consider **stability over single-run peaks**, consistent with the two-run private evaluation design.

## Source Notes

- Relative Kaggle timestamps normalized approximately to `2026/03/22 UTC` through `2026/04/03 UTC`.
