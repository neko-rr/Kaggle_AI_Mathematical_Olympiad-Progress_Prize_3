# Private LB fairness: can we fix the problem order to reduce luck factor?

- Category: `community`
- Posted: ~`2026/02/05 UTC` (OP `c-number`, ~“2 months ago”)
- Latest comment: ~`2026/03/05 UTC` (OP thank-you, ~“a month ago”)
- Topic author: `c-number` (`101st`)

## Thread Summary

`c-number` argues that besides inference randomness, **problem order** materially affects scores for notebooks that use **adaptive time budgeting** (hard items early vs late get different compute). They ask hosts whether **private evaluation** could use a **standardized order across all teams**, while still using **two runs** with **different seeds** (and ideally different permutations) to preserve diversity. Public LB would stay randomized to limit probing.

**`@kaggleqrdl` (`650th`)** answers by quoting the competition **Overview / Submitting** text: the API serves items in **random order for the public leaderboard**, but uses a **fixed, random order for the private leaderboard**—implying **all teams share the same private permutation** (reducing order-luck variance across teams). They also note **tie-breaking by earlier submission time** as another “luck” lever, and speculate that **difficulty of late private items (e.g., 45–50)** could flatten everyone near a ceiling if there is a sharp step.

The OP **thanks** `@kaggleqrdl` and `@azakhtyamov` and says they are **relieved**.

**`Azat Akhtyamov` (`1171st`)** proposes an alternative norm: **same order for all submissions on a given day** (public), and **two different seeds** for the two private runs.

**`Navneet`** thanks `c-number` for raising fairness.

## Practical Takeaways

- Treat **“fixed, random order” on private** as **shared across competitors**, per official wording cited in-thread—but **re-verify** on current Kaggle pages before relying on it for strategy.
- **Submission-time tiebreaks** and **two-run penalized scoring** remain important non-order variance sources.

## Source Notes

- **No Competition Host reply** appears in the provided capture; community interpretation only.
- Timestamps normalized approximately to `2026/02/05 UTC` and `2026/03/05 UTC`.
