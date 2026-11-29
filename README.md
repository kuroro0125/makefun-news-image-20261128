# The Daily Globe — Saturday, 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/kuroro0125/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/kuroro0125/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

One newspaper front page summing up the world's news of Saturday,
28 November 2026, as a single 1024×1024 image.

## What's on the page

- **Lead:** the explosion at a school in Asadabad, Kunar province,
  Afghanistan — seven pupils killed, about 100 people injured.
- **Secondaries:** Taiwan's local elections under Chinese military
  pressure; Zelensky rebuking Trump over calling Putin a "friend".
- **In brief:** the conservative landslide in Victoria, Germany's
  record €556bn budget, the Shakahola cult verdict in Kenya, the
  Thanksgiving storm blackouts in the US, the helicopter crash in
  Peru, and the Houthi missile intercepted over Riyadh — plus a
  markets strip (S&P 500 +1.6%, Nasdaq +2.3%, Nikkei +2.1%).

## How it is built

`draw28.py` renders the whole page with Pillow from a fixed layout
and fixed content: masthead, dateline, lead block with a drawn panel,
two secondary columns, a briefs strip and a markets line. The render
is deterministic — no timestamps, no randomness — so rendering twice
gives byte-identical PNGs. `main.py` (standard library only) copies
the shipped `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The output is `out/entry.png` (1024×1024, under 1 MiB).
