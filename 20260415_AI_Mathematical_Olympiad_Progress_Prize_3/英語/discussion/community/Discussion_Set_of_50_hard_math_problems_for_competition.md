# Set of 50 hard math problems for competition

- Discussion title: `Set of 50 hard math problems for competition`
- Topic author: `ZFTurbo`
- Topic author rank at capture: `526th`
- Latest visible comment time on captured page: `a day ago`
- English memo saved on: `2026/04/05 UTC`

## Post body
Dataset link: <https://www.kaggle.com/datasets/zfturbo/hard-math-problems-for-aimo-3>

File: `hard_50_math_problems_set_v6.csv`

The author says this dataset was used to test solutions locally. It consists of 50 problems from IMO, Nemotron Math v2, and ByteDance, plus the hardest sample problem from this contest. The author tested it with GPT-OSS-120B.

Per-problem success rates reported for GPT-OSS-120B:

```text
N00409: 90%
N00158: 55%
86e8e5: 50%
N00197: 70%
IMO081: 90%
N00018: 25%
IMO1131: 40%
N00005: 90%
N00267: 85%
IMO1477: 50%
N00017: 80%
N00239: 70%
IMO766: 10%
N00559: 55%
IMO548: 80%
IMO1546: 5%
IMO819: 95%
N00269: 50%
IMO435: 15%
N00016: 55%
N00490: 65%
N00906: 33%
N01721: 40%
N01418: 53%
N01236: 13%
N01525: 40%
N01545: 53%
N01479: 33%
N00787: 86%
N01509: 20%
N01434: 93%
N01455: 73%
N01476: 80%
N02003: 93%
N01445: 26%
N00806: 100%
N01223: 0%
BYTE17: 58%
BYTE66: 14%
N03976: 42%
N02560: 14%
BYTE92: 85%
N02533: 71%
BYTE64: 85%
BYTE70: 0%
N03954: 100%
N02414: 100%
N02457: 100%
N04506: 0%
N24737: 0%
```

Bonus datasets shared in AIMO 3 format:
- <https://www.kaggle.com/datasets/zfturbo/math-datasets-aimo-format>
- `bytedance_beyond_aime.csv` Source: <https://huggingface.co/datasets/ByteDance-Seed/BeyondAIME>
- `math_aime_imo_valid_data_full.csv` Source: <https://www.kaggle.com/datasets/dolbokostya/math-problems-with-answers-aime-imo>
- `nemotron_math_v2_good_answers.csv` Source: <https://huggingface.co/datasets/nvidia/Nemotron-Math-v2>
- `project_euler.csv` Source: <https://www.kaggle.com/datasets/dheerajmpai/projecteuler>

## Comment highlights
### konita (`339th`, visible time: `a month ago`)
- Thanked the author for sharing the dataset.
- Benchmarked the current top public notebook on this 50-problem set.
- Reported multiple runs:

```text
Version  Score(out of 50)  Time
1        36                3h 20m 35s
2        24                3h 28m 39s
3        30                3h 23m 14s
4        29                3h 13m 27s
5        29                3h 26m 10s
6        28                3h 14m 35s
7        29                2h 59m 31s
```

- Main point: there is considerable variance, and the dataset is useful for observing performance and stability on out-of-domain data.

### Kenleung Leung (`272nd`, visible times: `2 months ago`, `a day ago`)
- Suggested checking the comment section of test results because concept definition ranges can vary across contest levels.
- Later shared a model response indicating that the definition of `S(2)` appears missing, suggesting the problem may be incomplete.

### ZFTurbo (`526th`, visible time: `2 months ago`)
- Shared random-run results on this dataset:
  - `GPT-OSS-120B`: `25/50` (`50.0%`)
  - `GPT-OSS-20B`: `21/50` (`42.0%`)
  - `Qwen3 30B A3B thinking 2507 fp8`: `9/50` (`18.0%`)
- Clarified that the per-problem success rates were based on `10 to 20 runs` of the full set.

### Van-Phuc Huynh (`348th`, visible times: `2 months ago`, `a month ago`)
- Reported `28/50` with GPT-OSS-120B in `3h34min`.
- Later noted that many incorrect questions were not well-formed or were ambiguous, forcing the AI to interpret the question and producing mismatches with the labeled answer.
- Suggested that a cleaner set of around 50 well-defined questions would be more useful.

### @kaggleqrdl (`658th`, visible times: `2 months ago`, `a day ago`)
- Warned that the ByteDance dataset is full of errors.
- Later said they were skeptical about the value of this highly upvoted post after inspecting some hard cases.
- Gave an example where a problem involving `S(2)` seemed unjustified or incomplete.

### gguillard (`907th`, visible time: `a day ago`)
- Said that other datasets submitted for the math corpus prize also contain errors and should not be trusted too much.

### Chew Kok Wah (`57th`, visible time: `2 months ago`)
- Asked how many runs per problem were used to compute the success rates.

### Laureano Arcanio (`1094th`, visible time: `2 months ago`)
- Asked whether the list of failing problems under GPT-OSS was available.

### Yassine Alouini (`2237th`, visible times: `2 months ago`)
- Thanked the author.
- Asked whether another run had been done after the reported `28/50`.

## Practical takeaway
- Useful as a local stress-test and variance-check dataset.
- Not reliable enough to treat as a perfectly clean benchmark.
- Best used for behavior analysis, stability checks, and reviewer/heavy-solver triggering analysis rather than absolute score optimization.
