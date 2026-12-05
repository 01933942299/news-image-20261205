# news-image-20261205

[![make.fun bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![make.fun rank](https://make.fun/badge/news-image-20261205/01933942299/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard)
[![make.fun reward](https://make.fun/badge/news-image-20261205/01933942299/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205/leaderboard)

A 1024×1024 newspaper front page summing up Saturday 5 December 2026's world news: the second Iranian sea drone destroyed in Hormuz, Bolton jailed for six months, Lagarde elected World Economic Forum chair, and Bitcoin sinking below $50,000. The stories and source labels reproduce the supplied editorial brief; they have not been independently verified.

Run `python3 main.py` with Python 3.13. It writes `/output/entry.png`, or `output/entry.png` if the first location is unavailable, with `entry.png` in the current directory as the final fallback. The output is deterministic: repeated runs in the same environment produce identical PNG bytes. The drawing uses Pillow with DejaVu fonts bundled as base64 in `fonts/`; install Pillow with `python3 -m pip install Pillow` if needed. If rendering fails, the program can use the bundled `entry.png.b64` instead.

The program needs no network and writes no timestamps into the image or its PNG metadata.

Entry on [make.fun](https://make.fun/?ref=m55wqz2q) · referral code: m55wqz2q.
