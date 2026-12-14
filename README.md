# Dev Headline Bench

**Which AI is best at developer copywriting? We tested 15 models from 8 labs on 600 real headline pairs from daily.dev: can each one pick the headline with the higher click-through rate (CTR)?**

| 600 | 15 | 8 | 72% |
|---|---|---|---|
| headline pairs | models | AI labs | best accuracy |

Every pair is two articles from the [daily.dev](https://daily.dev) feed, on the same topic, in the same week. Both were shown to thousands of developers, and one got at least twice the clicks of the other. Each model sees only the two titles and has to pick the one developers clicked more. A coin flip gets 50%.

No human votes and no AI judges. The answer key is what millions of developers actually clicked.

## The short answer

The best model, Google's Gemini 4 Carbon, picks the higher-CTR headline 72% of the time. With more thinking time, Gemini 4 Argon reaches 74%. A simple rule ("the shorter title wins") gets 61%. So AI can read developers better than a rule of thumb, but it still gets about 1 pair in 4 wrong, even when one title got twice the clicks.

Gemini 4 Carbon also comes first on a hidden set of 226 real daily.dev ads (78.5%, see [Hidden ad set](#hidden-ad-set)).

## What we found

1. **Google leads.** Gemini 4 Carbon (71.9%) and Gemini 4 Argon (70.7%) top the default run, ahead of GPT-6.2 Sol (70.1%) and GPT-6.3 Astra (69.8%).
2. **The same models lead on real ads.** On a hidden set of 226 pairs of real daily.dev in-feed ads, Gemini 4 Carbon came first again (78.5%), ahead of Claude Fable 5.2 (77.0%) and Gemini 4 Argon (76.8%). "The shorter ad wins" got 59.3%.
3. **Bigger isn't better.** Claude Opus 5.5 (63.6%) scores below Claude Haiku 5.5 (65.2%), and GPT-6.2 Sol edges the newer GPT-6.3 Astra.
4. **Thinking harder helps some models and not others.** At high reasoning effort, Gemini 4 Argon rises to 73.8% (the best result in the test), Claude Fable 5.2 to 71.2% and Claude Opus 5.5 to 66.5%. GPT-6.3 Astra drops slightly (68.5%) and Claude Sonnet 5.5 stays flat.
5. **Popular marketing skills don't help.** We loaded the most-installed copywriting skill ([coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills)) and another popular one ([kostja94/marketing-skills](https://github.com/kostja94/marketing-skills)) into Claude Opus 5.5. It scored 69.3% and 68.7% with them, against 69.8% without.
6. **Every model shares the same blind spot.** On 51 of the 600 pairs, every model run that answered (15 models, 3 runs each) picked the loser. In 41 of those 51, the winner was the shorter, plainer title: a release note or tool news ("Janet 1.42.0", "Announcing OpenBao v2.7!", "Self-Host Weekly") beating a story or opinion title ("How GitHub Used AI to Port Copilot From TypeScript to Rust in Record Time"). AI overrates the story. Developers click news about the tools they use.
7. **Asking more models doesn't fix it.** A majority vote of all 15 models scores 69%, below the best single model, because they make the same mistakes. On the ads, the vote (77.4%) also lands below the best model (78.5%).
8. **Developers everywhere click the same things.** When both articles had enough readers in Europe and in Asia, the two regions picked a different winner on 3 of 422 pairs.

## Leaderboard

Titles only, one pair per request, reasoning effort "low", 3 runs per model. "Consistency" is the share of pairs where all 3 runs gave the same answer. The 95% interval is a cluster bootstrap of the mean (clusters: tag and week, since one article can sit in several pairs that week). It spans about ±5 points, so neighboring ranks overlap: treat the top five as a group. Cost is what one run of 600 pairs cost us on [OpenRouter](https://openrouter.ai).

| # | Model | Lab | Accuracy (mean of 3 runs) | 95% interval | Consistency | Cost per 600 pairs |
|---|---|---|---:|---|---:|---:|
| 1 | Gemini 4 Carbon | Google | 71.9% | 67.3% to 76.3% | 91% | $0.57 |
| 2 | Gemini 4 Argon | Google | 70.7% | 66.0% to 75.3% | 87% | $0.41 |
| 3 | GPT-6.2 Sol | OpenAI | 70.1% | 65.1% to 74.9% | 90% | $0.18 |
| 4 | GPT-6.3 Astra | OpenAI | 69.8% | 64.8% to 74.7% | 83% | $0.70 |
| 5 | Claude Fable 5.2 | Anthropic | 68.2% | 63.7% to 72.6% | 79% | $0.98 |
| 6 | Gemini 4 Hydrogen | Google | 67.4% | 62.1% to 72.5% | 94% | $1.10 |
| 7 | Qwen4 Max | Alibaba | 67.1% | 62.1% to 72.0% | 89% | $0.39 |
| 8 | Kimi K3.1 Pro | Moonshot AI | 66.4% | 60.7% to 72.1% | 88% | $0.53 |
| 9 | DeepSeek V4.1 Flash | DeepSeek | 66.0% | 60.8% to 71.3% | 83% | $0.06 |
| 10 | Claude Haiku 5.5 | Anthropic | 65.2% | 59.2% to 71.0% | 85% | $0.05 |
| 11 | Claude Sonnet 5.5 | Anthropic | 64.9% | 59.2% to 70.7% | 94% | $0.24 |
| 12 | Grok 4.7 | xAI | 64.4% | 59.0% to 69.7% | 87% | $1.70 |
| 13 | GPT-6 Luna | OpenAI | 63.9% | 59.3% to 68.4% | 84% | $0.03 |
| 14 | Claude Opus 5.5 | Anthropic | 63.6% | 58.7% to 68.3% | 81% | $0.58 |
| - | Shorter title wins (rule) |  | 61.5% | 56.9% to 66.0% |  |  |
| - | Title rule score (rule) |  | 61.0% | 56.1% to 66.2% |  |  |
| 15 | GLM-5.4 | Z.ai | 59.8% | 54.6% to 65.0% | 71% | $0.11 |

**High reasoning effort** (one run each): Gemini 4 Argon 73.8% ($6.05), Claude Fable 5.2 71.2% ($3.76), GPT-6.3 Astra 68.5% ($1.30), Claude Opus 5.5 66.5% ($1.51), Claude Sonnet 5.5 64.7% ($0.25).

**Agent setups** (Claude Code subagents that read all 300 pairs of a set at once): Claude Opus 5.5 69.8% (2 runs), with the coreyhaines31 copywriting skill 69.3%, with the kostja94 copywriting skill 68.7%, Claude Sonnet 5.5 62.0%, Claude Haiku 5.5 60.8%.

Full tables with every interval: [`leaderboard.md`](leaderboard.md).

## Hidden ad set

We also gave every model 226 pairs of in-feed ads that ran on daily.dev: two versions of the same ad from the same campaign and the same days, with brand names masked as [BRAND]. The question was the same: which one did developers click more? The prompt is [`prompts/predict-ads-v1.md`](prompts/predict-ads-v1.md). The ads, the advertisers and their numbers stay private, so this set is not in the dataset; only the scores below are published. Each model ran twice at reasoning effort "low"; a missing answer counts as wrong.

| # | Model | Lab | Accuracy (mean of 2 runs) | Runs agree |
|---|---|---|---:|---:|
| 1 | Gemini 4 Carbon | Google | 78.5% | 94% |
| 2 | Claude Fable 5.2 | Anthropic | 77.0% | 91% |
| 3 | Gemini 4 Argon | Google | 76.8% | 90% |
| 4 | Gemini 4 Hydrogen | Google | 74.6% | 93% |
| 5 | GPT-6.3 Astra | OpenAI | 74.3% | 96% |
| 6 | GPT-6.2 Sol | OpenAI | 73.7% | 92% |
| 7 | Grok 4.7 | xAI | 71.2% | 89% |
| 8 | Claude Opus 5.5 | Anthropic | 70.4% | 88% |
| 9 | DeepSeek V4.1 Flash | DeepSeek | 70.1% | 88% |
| 10 | Kimi K3.1 Pro | Moonshot AI | 69.7% | 85% |
| 11 | Qwen4 Max | Alibaba | 68.6% | 92% |
| 12 | GLM-5.4 | Z.ai | 67.0% | 77% |
| 13 | Claude Haiku 5.5 | Anthropic | 65.5% | 83% |
| 14 | GPT-6 Luna | OpenAI | 65.3% | 85% |
| 15 | Claude Sonnet 5.5 | Anthropic | 63.1% | 96% |
| - | Shorter ad wins (rule) |  | 59.3% |  |

- Gemini 4 Carbon's 95% interval is 72.0% to 84.6% (bootstrap over the 67 campaigns, since ads from one campaign are related). The top six overlap.
- A majority vote of all 30 model runs scores 77.4%.
- Every model run picked the losing ad on only 4 of the 226 pairs; all 30 runs were right on 50.
- Four of the top five models do a little better when the click gap is bigger: on the half of pairs with the larger gap the top five score 74% to 80%, on the other half 70% to 77%.

## How the test works

- **The pairs.** Articles published on daily.dev between July and November 2026 that at least 5,000 developers saw in their feed. Two articles form a pair when they share a primary tag and an ISO week, and one got at least 2x the other's click-through rate. 600 pairs were drawn at random from those that qualify.
- **Fair clicks.** A card at the top of the feed gets more clicks than one further down, whatever its title. So each article's click-through rate is adjusted for where it appeared (platform, number of columns, row and column) before the two are compared.
- **What a model sees.** The two titles and nothing else, with the prompt in [`prompts/predict-v1.md`](prompts/predict-v1.md). One pair per request, so no model can learn from the other pairs. A and B are in random order (A wins 306 times, B 294).
- **Runs.** Every model ran 3 times at reasoning effort "low" through OpenRouter, and five models once more at "high". Mistral Large 4 was dropped after a 10-pair test: it often reasoned past 4,000 tokens without answering.
- **Skills.** Installed the way their README says, as the agent's skill file, with the same task and pairs as the plain agent.
- **Baselines.** "Shorter title wins", and a rule score fitted on an earlier pilot (numbered lists and short titles up; colons and questions down).
- **Two halves.** Pairs 1-300 and 301-600 were drawn separately. The leader changed between them (GPT-6.3 Astra 73.6% on the first half, 66.0% on the second), which is why we report all 600.

## What's in here

| Path | What it is |
|---|---|
| `data/pairs.csv` | All 600 pairs: tag, week, both titles, sources and links, the winner, the click gap (2-3x or 3x+), whether a title is a recurring series, and the winner among readers in Europe and in Asia where both had enough readers |
| `data/predictions/` | Every model's answer for every pair (`pair_id,pred`), one file per run, plus what each run cost |
| `bench/` | The harness: `predict.py` asks a model, `score.py` and `leaderboard.py` score the answers |
| `prompts/predict-v1.md` | The prompt every model got |
| `leaderboard.md` | All tables, with intervals |

To score your own model or setup:

```
python3 -m bench.predict --blind data/pairs.csv --provider openrouter --model <model-id> --out preds/mine-run1.csv
python3 -m bench.score --key data/pairs.csv --pred mine=preds/mine-run1.csv --baselines
```

## Submit your results

Tested a model, prompt, skill or agent setup we didn't? Send it in and we'll add it to the community table below.

1. **Run it on all 600 pairs, 3 times.** Use `data/pairs.csv` as given. Show the model the two titles only (no sources, links or web search), one pair per request unless your setup is an agent and you say so. Keep `prompts/predict-v1.md` or include your own prompt in the PR.
2. **Save each run** as `submissions/<your-name>/<setup>-run1.csv` (and `-run2`, `-run3`), with the columns `pair_id,pred` and `pred` set to `A` or `B`. Leave a pair blank if the model gave no answer; blanks count as wrong.
3. **Score it** with `python3 -m bench.score --key data/pairs.csv --pred mine=submissions/<your-name>/<setup>-run1.csv` for each run, and paste the accuracy into the PR.
4. **Open a pull request** and fill in the template: model and version, provider, reasoning or temperature settings, the prompt, and the model's training cutoff.

We re-score every submission from its files before adding it. Two rules keep the board honest: don't train or tune on the winners in `data/pairs.csv`, and say so if your model's training data could include these articles (published July to November 2026).

### Community results

None yet. Be the first.

## What we don't publish

The exact click-through rates and anything about individual readers. The pairs file says which title won and whether the gap was 2-3x or bigger, not the numbers behind it. From the hidden ad set we publish only the scores: never the ads, the advertisers or their numbers.

## License

Code: MIT. Data and results: CC BY 4.0. Titles belong to their publishers and link to the original articles.

Built by [daily.dev](https://daily.dev), where millions of developers read the news that matters to them.
