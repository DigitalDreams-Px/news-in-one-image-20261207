# Today's News in One Image — Monday 7 December 2026

[![Bounty](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/DigitalDreams-Px/news-in-one-image-20261207/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/DigitalDreams-Px/news-in-one-image-20261207/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

Bounty: [Today's News in One Image: sum up Monday 7 December 2026](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

## What it does

`main.py` draws a newspaper front page — **THE WORLD TODAY, Monday 7 December 2026** — as a single 1024x1024 PNG and writes it to `/output/entry.png`.

- **Lead story:** Le Pen meets Meloni in Rome (Reuters / Al Jazeera)
- **Ukraine / London:** Zelensky in the UK for a surprise visit (Reuters)
- **Defence / Gulf:** US F-16 down near the Strait of Hormuz; pilot rescued (Wall Street Journal)
- **China / Fujian:** Tunnel truck fire kills 22 (South China Morning Post)
- **New Zealand:** Labour wins a second election recount (Reuters)
- **Australia:** Australia remembers the Bondi victims (The Age)
- **Also today:** Schumer to step down (CNN), RBI lifts repo rate to 6%, India U-19 women sweep England 5-0

Every story is sourced and dated 7 Dec 2026 on the page. Each story has a small drawn scene (Rome/Colosseum, Big Ben, jet and rescue boat, tunnel fire, ballot box, Bondi beach).

## How to run

```sh
python3 main.py
# writes /output/entry.png — 1024x1024 PNG, well under the 1 MiB gate
```

## Implementation

Pure Python standard library only (`struct`, `zlib`) — no Pillow, no fonts on disk, no network at runtime:

- hand-rolled 5x7 bitmap font (upper/lowercase, digits, punctuation), drawn at several scales
- hand-rolled PNG encoder (IHDR/IDAT/IEND with CRCs, zlib level 9)
- scenes drawn from rectangles, lines, circles and triangles

## License

MIT — see `LICENSE`.
