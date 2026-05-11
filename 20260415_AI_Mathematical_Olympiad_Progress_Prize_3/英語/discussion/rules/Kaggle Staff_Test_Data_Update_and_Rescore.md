# Test Data Update and Rescore

- Category: `rules`
- Posted: `2026/01/29 UTC` approx.
- Latest comment: `2026/01/29 UTC` approx.
- Topic author: `Ryan Holbrook` (Kaggle Staff)

## Original Thread Summary

This thread is an official Kaggle Staff announcement about a `test data update` and `rescore`.

Main points:

- there were errors in part of the hidden/public scoring setup
- Kaggle updated the hidden test set and corrected the affected answers
- existing submissions were rescored using the already generated prediction files
- existing notebooks were `not rerun`
- only submissions made after the data update would run against the updated test data

`Ryan Holbrook` posted progress updates and later confirmed that the rescore was complete.

## Key Discussion Points

- `Simon Frieder` posted a pinned host clarification explaining that:
  - `Problem A` had an incorrect answer
  - `Problem B` had an invalid requested answer format in the problem statement
  - leaderboard standings and `Longest Leader Prize` calculations would reflect the corrections
  - the impact on standings was expected to be limited because both problems were relatively hard

- `gguillard` asked the host to also check for hidden assumptions in other problems.
- `Simon Frieder` replied that he had made a detailed response intended to address those concerns.

- `Tong Hui Kang` questioned whether the issue really affected only "very few teams".
- `Simon Frieder` answered that highly active top contestants are more likely to notice such changes, while across all submissions the affected share for the more impactful problem was still under `6%`. He also noted that benchmark error rates are hard to eliminate completely and referenced comparable benchmarks.

- `Nadine Squires` described persistent `Kaggle Error` submission failures and asked for help.
- `Chew Kok Wah` suggested starting from the official demo notebook and checking only the changes introduced afterward.
- `Nir Aberman` proposed that the problem might be related to image/evaluator mismatch.
- `Ryan Holbrook` replied that the demo submission still worked on the latest image, and suggested forking the demo notebook if access to the older image was needed.
- `Nadine Squires` later confirmed that using the demo notebook worked, and said that copying and editing a working notebook was the key.

## Practical Takeaways

- This is an official rules/update thread that directly affects leaderboard interpretation.
- Existing submissions were rescored, but they were not rerun, so adapting to the updated problem statement or updated data requires a `new submission`.
- For submission failures, the safest debugging approach is to fork the official demo notebook and test changes incrementally.

## Source Notes

The timestamps on the page are relative, so exact timestamps are not available from the provided capture. This note normalizes them approximately as `2026/01/29 UTC`.
