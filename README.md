# 27 November 2026 — World News in One Image

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/joyrichh/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/joyrichh/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Make.Fun competition entry ([`news-image-20261127`](https://make.fun/bounty/news-image-20261127)) by [@joyrichh](https://github.com/joyrichh).
A program that writes one image summing up the world's news of Friday,
27 November 2026, to `/output/entry.png`.

## The image

A 1024×1024 PNG infographic matching the reference's navy-and-gold masthead,
with "27 November 2026", "WORLD NEWS • FRIDAY", a NOV / 27 badge, six story
cards in a two-column, three-row grid, and an "ALSO TODAY" strip:

1. **PAKISTAN** — Pakistan, Saudi Arabia and Turkey open Mecca alliance talks
   Foreign ministers of Saudi Arabia and Turkey arrive in Islamabad for two days of talks, on Friday and Saturday, on the three countries' mutual defence agreement.
2. **POLAND** — Poland to sign Palantir AI deal for military decisions
   Poland's defence ministry signs an agreement with Palantir on Friday to buy software that uses AI to support military decision-making, the ministry said on Thursday.
3. **NEW ZEALAND** — New Zealand's final vote count due, majority on a knife-edge
   The official count is due later on Friday and is expected to confirm whether the centre-right government can hold on to its razor-slim majority.
4. **JAPAN** — Japan's JERA in talks with Anthropic and Meta on data centres
   Japan's largest power generator has entered talks with Anthropic, Meta and other US tech giants to build data centres near power plants in the Tokyo area, Nikkei reported on Friday.
5. **FRANCE** — Macron slams Le Pen 'arrogance' for acting as if already in charge
   President Emmanuel Macron accused Marine Le Pen of arrogance for behaving as if she were already in charge, AFP reported.
6. **UK** — Man convicted of attempted murder of 14 on London train
   A court found a man guilty of the attempted murders of 14 people, including 10 on a London-bound train, after a knife attack, AP reported.

Also today:

- Blast at Bangkok refinery injures nine; Bangchak shuts all units.
- Russia hits two grain ships near Odesa, Ukraine says.
- Guinea-Bissau delays elections to 2028, extending military rule.

The supplied stories were verified on 27 November 2026 against Reuters,
AP, AFP and CNN reporting. `news.json` preserves every supplied headline and
summary verbatim, with no additional stories. The image footer reads:

> Sources: Reuters · AP · AFP · CNN  —  27 November 2026

## How it works

- `main.py` targets Python 3.13 and uses only `base64`, `os` and `sys` from
  the standard library. It finds `entry.png.b64` beside itself, decodes the
  bundle, verifies the PNG signature `89504e470d0a1a0a`, and writes
  `/output/entry.png`. `MAKEFUN_OUTPUT_DIR` overrides the output directory;
  the bundle remains discoverable when launched from another directory.
- `news.json` stores the date, weekday, six stories in display order, their
  exact tag colors, the three also-today stories, sources and verification note.
- `build_image.py` uses Pillow 10.2.0 and local DejaVu fonts. It measures the
  advance and ink bounding box of every line, including negative glyph
  bearings, and fits complete headlines to at most two lines and complete
  summaries to at most three. Assertions keep every line within its section,
  its story card and the image. No words are shortened or replaced by ellipses.
  `MEASUREMENTS` and `CARD_LAYOUTS` expose the results after `build()`.
- After the first complete build and visual review, a typography revision
  increased the usable card text width from 456 to 460 pixels. This raised
  the Poland summary from 15 to 16 pixels without moving the cards or
  shortening any text. The source footer also increased from 15 to 17 pixels.
- The renderer and runtime use no network, randomness, timestamps, paid APIs
  or AI image generation. Builds in the same rendering environment are
  deterministic, and runtime decoding always produces identical bytes.
- `.makefun/owner.json` supplies the required wallet claim. The code and
  bundled image are MIT licensed. Git ignores `entry.png` and local output
  directories; `entry.png.b64` is the portable, tracked image asset.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This creates `out/entry.png`: **1024×1024 pixels, 147,795 bytes**, below the
1 MiB (1,048,576-byte) limit. Without the override, the destination is
`/output/entry.png`. Running `main.py` requires no third-party dependencies.

Rebuild with Pillow 10.2.0 and DejaVu fonts already installed at
`/usr/share/fonts/truetype/dejavu/`:

```sh
python3 build_image.py
base64 -w0 entry.png > entry.png.b64
```

Check runtime determinism:

```sh
MAKEFUN_OUTPUT_DIR=out1 python3 main.py
MAKEFUN_OUTPUT_DIR=out2 python3 main.py
sha256sum entry.png out1/entry.png out2/entry.png
```

All three hashes must match. The renderer also checks dimensions, the file
size limit, complete text preservation, line counts and text bounds.

## License

MIT — see [LICENSE](LICENSE).
