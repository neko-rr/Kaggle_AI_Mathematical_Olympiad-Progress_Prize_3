# AI Mathematical Olympiad - Progress Prize 3

## Dataset Description

The competition data comprises `110` mathematics problems similar in style to those of the AIME.

- Each answer is a non-negative integer between `0` and `99999`, inclusive.
- Problems range roughly from national olympiad difficulty to IMO difficulty, with some slightly easier and some slightly harder.
- All problems are text-only and use mathematical notation in `LaTeX`.
- Some problems may involve geometry, but no diagrams are used.

The public test set contains exactly `50` problems, and the private test set contains a further distinct set of `50` problems. An additional `10` problems are provided as reference data.

A PDF containing full solutions for the reference data is also provided.

## Competition Data Notes

This is a Code Competition. Submissions must use the provided Python evaluation API, which serves test questions one by one in random order.

The publicly visible `test.csv` contains only placeholder problems to help competitors author their submissions. These visible problems are not representative of the actual scoring set.

When a submission is scored, the placeholder test data is replaced with the real test data.

## Private Set Rerun

Because the number of available problems is limited, the competition uses special precautions to prevent test-set probing.

- During the submission period, scoring uses only the `50` public-set problems.
- After the competition ends, all model submissions are rerun twice on the `50` private-set problems.
- The final score is based on the evaluation metric described on the Evaluation page.
- A submission must complete successfully on both private reruns or it will not be scored.

Competitors should make sure their solutions are robust to unexpected inputs and remain within runtime and memory limits.

## Files

### `reference.csv`

Contains `10` problems for use as reference data.

### `test.csv`

Contains `50` problems, but the visible problems are placeholders only. During scoring, the submission receives the actual test data.

### `sample_submission.csv`

A sample submission file in the correct format. See the Evaluation page for details on the submission format.

### `AIMO3_Reference_Problems.pdf`

Contains full solutions to the reference problems.

### `kaggle_evaluation`

Evaluation API resources used for the Code Competition submission flow.

## Fields

- `id`: a unique identifier for each problem
- `problem`: a LaTeX statement of the problem to be solved
- `answer`: an integer from `0` to `99999`, inclusive

## Metadata

- Files: `15`
- Size: `741.26 kB`
- Type: `py, csv, pdf + 1 other`
- License: `CC BY-SA 4.0`
