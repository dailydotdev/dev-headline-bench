---
license: cc-by-4.0
language:
- en
pretty_name: Dev Headline Bench
size_categories:
- n<1K
task_categories:
- text-classification
tags:
- benchmark
- headlines
- click-through-rate
- developers
- marketing
- llm-evaluation
- copywriting
- ad-copy
- ctr-prediction
configs:
- config_name: pairs
  data_files: data/pairs.csv
  default: true
---

# Dev Headline Bench

**An AI copywriting benchmark for developer audiences: 600 real headline pairs from the daily.dev feed, each with a winner that had at least twice the click-through rate (CTR), and the answers of 15 models from 8 labs.**

Each row is two articles that ran in the [daily.dev](https://daily.dev) feed on the same topic in the same week, shown to thousands of developers each. One got at least 2x the other's click-through rate, adjusted for where in the feed it appeared. The task: given only the two titles, pick the one developers clicked more. A coin flip gets 50%.

The best model, Gemini 4 Carbon, gets 71.9%. Gemini 4 Argon reaches 73.8% at high reasoning effort. "The shorter title wins" gets 61.5%. On a hidden set of 226 real daily.dev ad pairs (scores only, not in this dataset), Gemini 4 Carbon also comes first with 78.5%. Full results, findings and code: [github.com/dailydotdev/dev-headline-bench](https://github.com/dailydotdev/dev-headline-bench).

## Columns (`data/pairs.csv`)

| Column | Meaning |
|---|---|
| `pair_id` | 1-600 |
| `tag` | Shared primary tag on daily.dev |
| `week` | ISO week (Monday's date) both articles were published |
| `a_title`, `a_source`, `a_url` | Article A: title, publisher, link |
| `b_title`, `b_source`, `b_url` | Article B |
| `winner` | `A` or `B`: the one with the higher position-adjusted click-through rate |
| `ctr_gap` | `2-3x` or `3x+`: how much higher |
| `series` | `true` if A or B is a recurring series (weekly newsletter, release notes, episode) |
| `europe_winner`, `asia_winner` | The winner among readers in Europe / in Asia, where both articles had 2,000+ readers there (blank otherwise) |

Model answers for every pair and run are in `data/predictions/` (`pair_id,pred`).

## How it was built

- Articles published July to November 2026 with at least 5,000 unique feed viewers.
- Click-through rate adjusted for platform, number of feed columns, row and column, since position drives clicks as much as titles do.
- Pairs share a primary tag and an ISO week and are at least 2x apart. 600 pairs drawn at random; A/B order randomized (A wins 306, B 294).
- 94 pairs include a recurring series article.

## Intended use

Testing whether a model, prompt, skill or agent setup can predict developer interest from a headline. Use `pair_id` order as given; report accuracy over all 600 pairs (the two halves differ: one model scored 73.6% on pairs 1-300 and 66.0% on 301-600).

## Limits

- Observational, not a randomized test: the adjustment removes position effects but not every difference in how the feed ranked each article.
- Titles only. Cover images, sources and the article itself also drive clicks.
- One platform's audience: developers who read daily.dev.
- No exact click-through rates and no reader-level data are included. The hidden ad set is not included either: only its scores are published, in the README on GitHub.

## License and citation

CC BY 4.0. Titles belong to their publishers.

```
@misc{devheadlinebench2026,
  title  = {Dev Headline Bench: which AI is best at developer copywriting?},
  author = {daily.dev},
  year   = {2026},
  url    = {https://huggingface.co/datasets/dailydotdev/dev-headline-bench}
}
```
