# The World in One Day — 26 November 2026 (36 stories)

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/bisnanjp01-spec/news-image-20261126-entry-v3/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/bisnanjp01-spec/news-image-20261126-entry-v3/reward.svg)](https://make.fun/bounty/news-image-20261126)

A dense one-page newspaper that sums up the world's news of Thursday
26 November 2026 in a single 1024×1024 image — built for the
[make.fun](https://make.fun/bounty/news-image-20261126) news-image
competition.

## What the image shows

- **36 real stories**, every one dated 26 November 2026, across
  **10 regions** (North America, Europe, Middle East, Gulf, Africa,
  East Asia, Southeast Asia, South Asia, Global, Space)
- **13 drawn scenes**, one per top story: the Kuwait drone strike, the
  US Thanksgiving storm, the Hormuz tanker mine, the Kyiv mall strike,
  Gaza, the first US biathlon World Cup win, the postponed Macy's
  parade, the new ECB chief, Ebola passing 12,000 cases, the Bogor
  mine flood, SpaceX's million satellites, the NFL Thanksgiving
  thrillers, and the DART crater
- **World map** with the story locations numbered
- **UTC timeline** of the day, 00:40 to 21:30 UTC
- **Date check** box: 36 of 36 stories dated 26 Nov 2026, none from
  before 13 Nov 2026

## How it is built

`main.py` (Python 3.13, standard library only) draws the whole page in
code: a hand-built 5×7 bitmap font, vector scenes, a hand-drawn world
map, and a from-scratch PNG writer (zlib). No network, no fonts, no
image files. Two runs write byte-identical output.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
