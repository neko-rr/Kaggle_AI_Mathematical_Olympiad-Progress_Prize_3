# Are you a grandmaster avoiding this comp because of too much luck?

- Category: `community`
- Posted: ~`2026/03/28 UTC` (OP `@kaggleqrdl`)
- Latest comment: ~`2026/04/01 UTC` (`Simon Frieder`, Competition Host)
- Topic author: `@kaggleqrdl` (`650th`)

## Thread Summary

Opening post asks whether strong Kagglers avoid AIMO3 due to perceived **luck dominance**, and suggests politely asking hosts for **more private reruns averaged**, **difficulty-aware ordering** for evaluation, or similar mitigations.

Discussion covers: whether AIMO2 winners “deserved” wins (technical depth vs cloning), how AIMO3 differs (**two-run penalized scoring**, **gpt-oss-120b**, tooling), whether **forcing `temperature = 0`** would make metrics more “trustworthy,” and whether **random problem order + time budgeting** is the dominant luck source.

**Competition Host (`Simon Frieder`, ~`2026/04/01 UTC`)** states:

- Answer space grew from **10^3 (AIMO2)** to **10^5 (AIMO3)**; a naive **uniform-random guesser** model of submissions makes “lucking into the top” effectively impossible (while noting LLMs are **not** uniform—they concentrate mass on a small set of plausible answers).
- For **AIMO2**, public vs private gap was about **one point** (memory); points to `https://aimoprize.com/updates/2025-09-05-the-gap-is-shrinking`.
- Expresses satisfaction with the winning solution trajectory; notes the paper has **100+ citations**, arguing community demand for this kind of documentation.
- A **third private run** was **not feasible** due to **Kaggle constraints** and a **tight GPU market**.

## Notable Comments (selected)

- **`Tong Hui Kang` (`278th`)**: AIMO2 gold solutions involved real engineering (quantization, generation, evaluation), not just prompting; contrasts AIMO3 setup and tooling landscape.
- **`JK-Piece` (`362th`)**: proposes mandatory **`temperature = 0.0`** for determinism; worries score instability (claims a `46/50` notebook might also land `32–35/50`).
- **`ducnh279` (`754th`)**: argues **determinism ≠ intelligence**; stochastic decoding can enable exploration.
- **`Subarno Sadat Barno` (`30th`)**: stochastic failure rate reflects model strength; attributes leaderboard “luck” more to **random ordering** and **budgeting** than decoding alone.
- **`Tong Hui Kang`**: Nemotron-style **adapter** submissions differ from **end-to-end** notebooks; enforcing `temperature=0` may be impractical here; floats **min over multiple runs** as a way to penalize YOLO solutions.
- **`Laureano Arcanio` (`1075th`)**: frames the competition as a **hard optimization problem**; public notebook variance may not imply winners are “only lucky.”

## Practical Takeaways

- Treat the host message as authoritative: **no third averaged run** under current constraints.
- The **10^5 answer space** argument is about **random-guess baselines**, not a claim that all variance disappears for LLM systems.
- Teams should still optimize under **two private runs**, **randomized serving**, and **GPU time limits**.

## Source Notes

- Relative timestamps on Kaggle are normalized here as `2026/03/28 UTC` and `2026/04/01 UTC` approx.
- Minor typos appear in the host message in the provided capture; interpretation above follows intended meaning.
