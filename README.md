[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Ikball53/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Ikball53/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# Global Briefing — Thursday 3 December 2026

A 1024×1024 news poster built for make.fun's "news-image-20261203" bounty, $100 in USDC.

Thirty stories from Thursday 3 December 2026: three lead cards, ten smaller
cards, and a 17-item one-line brief. Every story carries a named source and a
status chip (CONFIRMED / OFFICIAL / REPORTED / FORECAST), numbered pins on a
world map match the thirteen cards, and a closing line lists what was
excluded because it did not happen on 3 December.

- `entry.png` — the finished 1024×1024 poster
- `render.py` — local Pillow renderer that draws the poster
- `main.py` — pure-stdlib entrypoint that byte-copies `entry.png` to the output
- `owner.json` — payout wallet for the entry

Run it with:

```sh
python3 main.py output.png
```
