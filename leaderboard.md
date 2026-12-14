# Dev Headline Bench leaderboards (600 pairs)

## Default run (reasoning effort low, 3 runs)

Pairs: 600. Coin flip: 50%.

| # | Setup | Runs | Mean accuracy | 95% CI of the mean (cluster bootstrap) | Run range | Majority vote | Consistency |
|---|---|---|---|---|---|---|---|
| 1 | google_gemini-4-carbon | 3 | 71.9% | 67.3% to 76.3% | 71.5% to 72.5% | 72.8% | 91.0% |
| 2 | google_gemini-4-argon | 3 | 70.7% | 66.0% to 75.3% | 70.0% to 71.2% | 72.2% | 87.3% |
| 3 | openai_gpt-6.2-sol | 3 | 70.1% | 65.1% to 74.9% | 69.7% to 70.5% | 71.0% | 90.2% |
| 4 | openai_gpt-6.3-astra | 3 | 69.8% | 64.8% to 74.7% | 69.0% to 71.2% | 73.5% | 83.0% |
| 5 | anthropic_claude-fable-5.2 | 3 | 68.2% | 63.7% to 72.6% | 67.0% to 69.7% | 71.7% | 78.7% |
| 6 | google_gemini-4-hydrogen | 3 | 67.4% | 62.1% to 72.5% | 66.7% to 68.2% | 67.2% | 93.7% |
| 7 | qwen_qwen4-max | 3 | 67.1% | 62.1% to 72.0% | 66.7% to 67.3% | 67.3% | 89.3% |
| 8 | moonshotai_kimi-k3.1-pro | 3 | 66.4% | 60.7% to 72.1% | 65.7% to 67.0% | 67.0% | 88.2% |
| 9 | deepseek_deepseek-v4.1-flash-1017 | 3 | 66.0% | 60.8% to 71.3% | 65.7% to 66.7% | 66.7% | 82.5% |
| 10 | anthropic_claude-haiku-5.5 | 3 | 65.2% | 59.2% to 71.0% | 64.7% to 66.0% | 65.0% | 84.5% |
| 11 | anthropic_claude-sonnet-5.5 | 3 | 64.9% | 59.2% to 70.7% | 64.7% to 65.2% | 65.0% | 94.0% |
| 12 | x-ai_grok-4.7 | 3 | 64.4% | 59.0% to 69.7% | 64.3% to 64.5% | 64.8% | 87.3% |
| 13 | openai_gpt-6-luna | 3 | 63.9% | 59.3% to 68.4% | 63.7% to 64.3% | 64.0% | 83.5% |
| 14 | anthropic_claude-opus-5.5 | 3 | 63.6% | 58.7% to 68.3% | 62.8% to 64.3% | 64.7% | 80.7% |
| 15 | baseline:shorter-title | 1 | 61.5% | 56.9% to 66.0% | 61.5% to 61.5% | 61.5% | 100.0% |
| 16 | baseline:rule-score | 1 | 61.0% | 56.1% to 66.2% | 61.0% to 61.0% | 61.0% | 100.0% |
| 17 | z-ai_glm-5.4 | 3 | 59.8% | 54.6% to 65.0% | 59.3% to 60.5% | 60.8% | 70.5% |


## High reasoning effort (1 run)

Pairs: 600. Coin flip: 50%.

| # | Setup | Runs | Mean accuracy | 95% CI of the mean (cluster bootstrap) | Run range | Majority vote | Consistency |
|---|---|---|---|---|---|---|---|
| 1 | google_gemini-4-argon-high | 1 | 73.8% | 69.1% to 78.1% | 73.8% to 73.8% | 73.8% | 100.0% |
| 2 | anthropic_claude-fable-5.2-high | 1 | 71.2% | 66.4% to 75.8% | 71.2% to 71.2% | 71.2% | 100.0% |
| 3 | openai_gpt-6.3-astra-high | 1 | 68.5% | 63.3% to 73.6% | 68.5% to 68.5% | 68.5% | 100.0% |
| 4 | anthropic_claude-opus-5.5-high | 1 | 66.5% | 61.3% to 71.1% | 66.5% to 66.5% | 66.5% | 100.0% |
| 5 | anthropic_claude-sonnet-5.5-high | 1 | 64.7% | 59.2% to 70.1% | 64.7% to 64.7% | 64.7% | 100.0% |
| 6 | baseline:shorter-title | 1 | 61.5% | 56.9% to 66.0% | 61.5% to 61.5% | 61.5% | 100.0% |
| 7 | baseline:rule-score | 1 | 61.0% | 56.1% to 66.2% | 61.0% to 61.0% | 61.0% | 100.0% |


## Claude Code agent setups

Pairs: 600. Coin flip: 50%.

| # | Setup | Runs | Mean accuracy | 95% CI of the mean (cluster bootstrap) | Run range | Majority vote | Consistency |
|---|---|---|---|---|---|---|---|
| 1 | agent-opus-5.5 | 2 | 69.8% | 64.7% to 74.8% | 69.2% to 70.5% | 67.7% | 95.7% |
| 2 | agent-opus-5.5+coreyhaines-copywriting | 1 | 69.3% | 64.1% to 74.4% | 69.3% to 69.3% | 69.3% | 100.0% |
| 3 | agent-opus-5.5+kostja94-copywriting | 1 | 68.7% | 63.5% to 73.7% | 68.7% to 68.7% | 68.7% | 100.0% |
| 4 | agent-sonnet-5.5 | 1 | 62.0% | 57.1% to 66.8% | 62.0% to 62.0% | 62.0% | 100.0% |
| 5 | baseline:shorter-title | 1 | 61.5% | 56.9% to 66.0% | 61.5% to 61.5% | 61.5% | 100.0% |
| 6 | baseline:rule-score | 1 | 61.0% | 56.1% to 66.2% | 61.0% to 61.0% | 61.0% | 100.0% |
| 7 | agent-haiku-5.5 | 1 | 60.8% | 56.7% to 64.7% | 60.8% to 60.8% | 60.8% | 100.0% |

