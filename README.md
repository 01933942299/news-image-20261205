# news-image-20261205

[![make.fun bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![make.fun rank](https://make.fun/badge/news-image-20261205/01933942299/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard)
[![make.fun reward](https://make.fun/badge/news-image-20261205/01933942299/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205/leaderboard)

A 1024×1024 newspaper front page summing up Saturday 5 December 2026's world news: U.S. forces destroy a second Iranian sea drone in the Strait of Hormuz, Bolton is jailed for six months, Lagarde is elected chair of the World Economic Forum, and Bitcoin sinks below $50,000. The image names its day, shows the day's most consequential stories across regions and fields, and reads at a glance from its headlines and pictures.

## Run it

Run `python3 main.py`; it writes `/output/entry.png`, or `output/entry.png` if that directory is unavailable, with `entry.png` in the current directory as a final fallback. The output is deterministic. The drawing uses Pillow (`python3 -m pip install Pillow`) with DejaVu fonts bundled as base64 in `fonts/`. Python 3.13 is supported. If rendering fails, a bundled `entry.png` or `entry.png.b64` is used when available. The program verifies the PNG dimensions and prints its byte size and output path.

The program needs no network access and writes no timestamps into the image, so the output is byte-identical on every run in the same environment.

Entry on [make.fun](https://make.fun/?ref=m55wqz2q) · referral code: m55wqz2q
