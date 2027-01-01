# EPIC 220651921: 2 statistically validated planets, .91 (7.0269 days), .93 (15.8906 days) (TIC 266013123)

EPIC 220651921 (TIC 266013123), 207 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 220651921.91 | 7.02694 | 2.07 | 6.2 % | 2 % | 1.1 % | validated |
| EPIC 220651921.93 | 15.89064 | 1.90 | 4.8 % | 1.9 % | 1.1 % | validated |

![Folded light and single transits of EPIC 220651921.91, period 7.02694 days](EPIC-220651921.91_transit.svg)

![Folded light and single transits of EPIC 220651921.93, period 15.89064 days](EPIC-220651921.93_transit.svg)

## Who found it

- In the lists I searched, EPIC 220651921.91 was first listed by Vidar87 on Zooniverse on 2017-09-04 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=718693); newly validated here. Also listed by the Marion Survey (Jason Peyton) on GitHub, 2026-12-25 (UTC).
- In the lists I searched, EPIC 220651921.93 was first listed by Vidar87 on Zooniverse on 2017-09-04 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=718693); newly validated here.

A search of 45 public lists and archives on 2027-01-01 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2027-01-01.

## Why these pass as planets

- K2 recorded 7 usable dips for EPIC 220651921.91 (period 7.02694 days). TESS could not show their recurrence. K2 recorded 5 usable dips for EPIC 220651921.93 (period 15.89064 days). TESS could not show their recurrence. I left out 1 K2 measurement because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (6.2 %); Gaia's limits on unseen companions bring it down.
- For .93: with public TRICERATOPS alone it would not pass (4.8 %); Gaia's limits on unseen companions bring it down.
- EPIC 220651921.91 and EPIC 220651921.93 pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found


EPIC 220651921.91 — 2 more findings (1 work) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 1.116%, below my limit of 1.5%. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-220651921_TIC-266013123.json](EPIC-220651921_TIC-266013123.json).
- Public light-curve file list: [EPIC-220651921_TIC-266013123_light-curve-files.csv](EPIC-220651921_TIC-266013123_light-curve-files.csv).
- Folded light and transit tables: [EPIC-220651921.91_transit_folded_light.csv](EPIC-220651921.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-220651921.91_folded-light.csv](EPIC-220651921.91_folded-light.csv), [EPIC-220651921.91_transits.csv](EPIC-220651921.91_transits.csv), [EPIC-220651921.93_transit_folded_light.csv](EPIC-220651921.93_transit_folded_light.csv) (the numbers of the picture), [EPIC-220651921.93_folded-light.csv](EPIC-220651921.93_folded-light.csv), [EPIC-220651921.93_transits.csv](EPIC-220651921.93_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 220651921, TIC 266013123, Gaia DR3 and DR4 2582169664461920000, 2MASS J00510516+1013341, WISE J005105.13+101333.9.
- Alternate spellings: EPIC-220651921, EPIC220651921, TIC-266013123, TIC266013123.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
