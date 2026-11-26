[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/indra260/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/indra260/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

# Sum up 26 November's world news in one image

Entry for the make.fun bounty `news-image-20261126`
("Sum up 26 November's world news in one image", $100 pool, 50 places paid).

`main.py` (Python 3, standard library only) draws a one-page newspaper
front page — "THE WORLD TODAY" — that sums up the world news of
**Thursday 26 November 2026**, and writes it to `/output/entry.png`
(or to `$MAKEFUN_OUTPUT_DIR/entry.png` outside the grader).

Run it:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The program runs fully offline, uses no randomness and no clock, and
writes byte-identical bytes on every run. The image is a 1024x1024 PNG
under 1 MiB.

## How it works

- `main.py` — the whole renderer: a tiny RGB framebuffer, a PNG encoder
  built on `zlib`, a text engine, and the front-page layout with all of
  the day's stories baked in as data.
- `fontdata.py` — embedded bitmap type. The glyphs were rasterised from
  the Liberation fonts (free, metric-compatible with Times/Arial) by
  `tools/make_font.py` and stored as a compressed blob, because the
  grader's container is standard-library only: no font files, no Pillow.
- `tools/make_font.py` — the build-time generator for `fontdata.py`.

## The day's stories and sources

Every story below was reported on Thursday 26 November 2026; the
summaries on the page stick to what those reports said.

1. **US proposes new tariffs on 14 trading partners** (lead) —
   country-specific rates including China, the EU, Japan and India;
   India 25% (second-highest, per The Hindu); Taiwan up to 15% with
   semiconductors exempt. Sources: BBC News, The Hindu, One Turn News.
2. **Houthi missiles downed over Riyadh** — Saudi air defences
   destroyed two Houthi ballistic missiles fired at Riyadh; the
   Houthis also claimed attacks on Saudi ports and the Ras Tanura
   refinery; Brent crude topped $94. Sources: One Turn News,
   The Edition's Top 10, SimpleLife News.
3. **Cairo tanker fire** — a fuel tanker overturned and burst into
   flames on the ring road; at least 31 dead, about 21 injured
   (Egypt's health ministry). Sources: One Turn News, The Edition.
4. **Ukraine strikes Savasleyka airbase** — Kyiv said three MiG-31
   jets and two Su-34 fighter-bombers were damaged; ballistic
   missiles hit Kyiv. Sources: Daily Summary Of, One Turn News.
5. **EU leaders clash over a €45bn Ukraine loan** — and the bloc's
   2028–34 budget, in Brussels. Source: Daily Summary Of.
6. **First Pakistani astronaut aboard Tiangong** — Muhammad Zeeshan
   Ali arrived on Shenzhou-24, the first foreign national to join
   the Chinese station. Source: One Turn News.
7. **Indonesian gold mine flood** — 13 confirmed dead; rescuers in
   Bogor regency, West Java, searched for 13 more trapped in a
   flooded illegal mine. Sources: Reuters, Daily Summary Of.
8. **AI sell-off / Nasdaq near bear market** — Nvidia fell 3.9% as
   AI jitters hit Wall Street. Sources: One Turn News, The Edition.
9. Briefs — Kim Jong Un urges wider tactical-nuclear deployment
   (KCNA via Daily Summary Of); Spain's snap election on Sunday
   29 November (Daily Summary Of); Champions League: Liverpool 3–0
   at Club Brugge, Lille 2–1 Bayern Munich, Roma 2–2 Paris,
   Barcelona 4–1 at Sabah (One Turn News, The Edition, UEFA);
   Iran's claim that its mines hit two ships in the Strait of
   Hormuz, and Sunday's OPEC+ meeting on 2027 output (Reuters).

A QA pass on 26 November re-checked every story against the day's
wires (Reuters, CNN, AP, UEFA, Forbes India): it fixed the headline
spelling "Hoothi" to "Houthi", dropped the lead's "on Thursday"
(the proposal was announced in Washington on Wednesday and reported
worldwide on Thursday), added Vietnam's 35% top rate, the Tuesday
drone strike on a Riyadh tower (11 injured), the Hormuz and OPEC+
briefs, and fuller football results.

## Verification

- Two consecutive runs of `main.py` produce byte-identical output
  (sha256 `296b3acc0e93e814eae6f0aad18b9b1a303a90c06b969876d135909eadd960ca`
  at the time of writing).
- Output: PNG, 1024x1024, 93,160 bytes (limit: 1 MiB).
- Runtime: about half a second, standard library only, no network.
