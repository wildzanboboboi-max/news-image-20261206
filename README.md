# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/wildzanboboboi-max/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/wildzanboboboi-max/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Entry for the make.fun competition `news-image-20261206`: sum up the
world news of 6 December 2026 in a single image. The pot is $100,
shared by 50 paid places ($20 / $12 / $6 / $2 / $1.20), and entries
close 8 Dec 2026 07:00 WIB.

## What it does

Running `main.py` (Python 3, standard library only) renders a
1024x1024 newspaper front page and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png`, falling back to `./out/entry.png`.
The page opens with a navy masthead ("THE WORLD ON SUNDAY — SUNDAY
6 DECEMBER 2026"), then a lead panel on the Fort Hood firing-squad
execution whose navy stat chip carries "65 YEARS SINCE THE LAST"
over thirteen stars for the thirteen people killed in 2009. Four
cards follow in a 2x2 grid, each with its own pictogram: a burning
tunnel for the Fujian expressway fire, a mine mountain for the
Reko Diq attack, a skyline with a missile arc for the Saudi-Houthi
escalation, and rising bars with a cross for the Ukraine casualty
estimate. A teal strip reports Bitcoin testing $41,000, and an
"ALSO TODAY" roundup closes the page above the source footer.

The drawing stack is deliberately small: a 5x7 bitmap font built by
hand, a plain RGB raster with fill/frame/circle/stroke primitives,
and a minimal PNG encoder. The program touches no network, reads no
clock and uses no randomness, so every run produces the same bytes.

## Stories (6 Dec 2026 reporting — see NEWS-FILL-6DEC.md)

1. US Army executes Nidal Hasan by firing squad at Fort Hood —
   first US military execution since 1961
2. Truck fire in Fujian's Jikeng Tunnel kills 26, trapping a bus
3. Militants kill 8 hostages at Pakistan's Reko Diq mine, including
   an Australian and two South Africans; all seven gunmen killed
4. Saudi-led coalition launches a "decisive response" as Houthis
   threaten Riyadh sites
5. MI6 chief: over 600,000 Russian troops killed in Ukraine,
   1.6 million casualties in all
6. Bitcoin tests $41,000, halved in a month on AI encryption fears

## Run

```
python3 main.py
```

## Verify

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py && sha256sum out/entry.png
mkdir -p out2 && MAKEFUN_OUTPUT_DIR=out2 python3 main.py && sha256sum out2/entry.png
# both hashes must match; entry.png must be 1024x1024 and under 1 MiB
```

## Status

Built locally 6 Dec 2026 from 07:08 WIB, inside the competition
window (opens 6 Dec 07:00 WIB, closes 8 Dec 07:00 WIB). Verified
deterministic: two runs byte-identical, 20,856 bytes, 1024x1024,
sha256 ff67c2cc069c469468ad78f24e2d5c5c7b71461caf6e5dcc3fadba95c4f19f77.
Built at the start of the UTC day from 6 December morning (WIB/JST)
roundups. Ready to submit: public repository (one commit, created
after the window opened) with its transcript bundle and signed
entry.

License: MIT.
