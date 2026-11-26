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
   India 25%, or 17% with a trade deal (second-highest, per
   The Hindu); Vietnam up to 35%; Taiwan 15% with semiconductors
   exempt; South Korea's 15% ceiling maintained; nothing in force
   yet, hearings open 25 January 2027.
   Sources: BBC News, The Hindu, Arirang News, USTR reporting via
   LexBlog, Flexport and HIDA.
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
   the Chinese station, on a five-day mission. Sources: The Guardian,
   AFP, One Turn News.
7. **Indonesian gold mine flood** — 13 confirmed dead; rescuers in
   Bogor regency, West Java, searched for 13 more trapped in a
   flooded illegal mine. Sources: Reuters, Daily Summary Of.
8. **AI sell-off / Nasdaq near bear market** — Nvidia fell 3.9% as
   AI jitters hit Wall Street, and S&P warned it may cut Nvidia's
   credit rating. Sources: Sky News, BBC Business, One Turn News.
9. Briefs — the day in numbers (14 economies tariffed, the €45bn
   loan, Brent crude topping $94, the Bank of Korea's rise to
   3.25%); Iran's claim that its mines hit two ships in the Strait
   of Hormuz, and Sunday's OPEC+ meeting on 2027 output (Reuters);
   the US telling its citizens to leave Iran as war fears grow
   (Euronews, Middle East Eye); Kim Jong Un inspecting North
   Korea's nuclear sites and urging wider tactical nuclear use,
   and Pyongyang expelling the Swiss envoy (KCNA via Arirang News,
   Aju Press); Ebola cases in DR Congo passing 12,000 in its worst
   outbreak (Al Jazeera); king tides and storms flooding
   California's coast and wrecking part of the Pacifica pier (The
   Guardian, Phys.org); Spain's snap election on Sunday
   29 November (Daily Summary Of); Champions League: Liverpool 3–0
   at Club Brugge, Lille 2–1 Bayern Munich, Roma 2–2 Paris,
   Barcelona 4–1 at Sabah (BBC Sport, UEFA); and Jennifer Barreto
   of Puerto Rico winning Miss Universe 2026, the pageant's first
   married winner (Euronews, ANSA).

A QA pass on 26 November re-checked every story against the day's
wires (Reuters, CNN, AP, UEFA, Forbes India): it fixed the headline
spelling "Hoothi" to "Houthi", dropped the lead's "on Thursday"
(the proposal was announced in Washington on Wednesday and reported
worldwide on Thursday), added Vietnam's 35% top rate, the Tuesday
drone strike on a Riyadh tower (11 injured), the Hormuz and OPEC+
briefs, and fuller football results.

A second, deeper pass the same evening re-read the whole day on
One Turn News (86 stories) and the USTR coverage, and widened the
page to the categories it had missed — health (DR Congo Ebola),
weather (California king tides) and culture (Miss Universe) —
plus the US leave-Iran advisory and the Bank of Korea rate rise.
It also sharpened the lead (India's 17% deal rate; nothing in
force, hearings 25 January — the "second-highest" framing was
re-verified against the USTR rate tables, where Vietnam's 35% is
the highest proposed rate and India's 25% the next), added the
S&P warning on Nvidia's credit rating and Tiangong's five-day
mission, and rebalanced the layout to the pixel: every story body
was measured with the renderer's own wrap function and trimmed to
an exact line count, the two top columns now bottom out within
9px of each other, and the page still ends at ink row 1013.

A third pass spot-checked the briefs' figures against Thursday's
wires (Bank of Korea to 3.25%: Reuters, the BoK's own release;
Brent: $94.71 in early Asian trade, Reuters) and found the next
layer. The lead gains South Korea's maintained 15% ceiling
(Arirang's USTR coverage) inside its existing five lines. Brent
crude tops $94 joins the numbers strip — it was one of the day's
most telling figures and had been buried in the Riyadh body.
The North Korea brief cut in the second pass is restored: KCNA
reported Thursday that Kim inspected nuclear material sites and
urged wider tactical nuclear use, and Pyongyang expelled the
Swiss envoy — a top story of the day the page had been missing
entirely; room was found by trimming words, not facts, and the
briefs still wrap to exactly seven lines. The Ukraine headline's
verb now matches the reported claim ("damaged", as Kyiv said,
not "hit"). And the footer credit line now names all eleven
outlets the page draws on — it previously omitted Sky News,
AFP, The Hindu and One Turn News, whose reporting the markets,
space, lead and Riyadh/Cairo stories rest on.

## Verification

- Two consecutive runs of `main.py` produce byte-identical output
  (sha256 `83bd0b12ab4be0f15f387fb5e328f610b42303243f04d9a3b822a7297d3363b7`
  at the time of writing).
- Output: PNG, 1024x1024, 103,012 bytes (limit: 1 MiB).
- Runtime: about half a second, standard library only, no network.
