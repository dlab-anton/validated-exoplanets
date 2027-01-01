# EPIC 212526681: 2 statistically validated planets, .92 (7.0831 days), .91 (13.0162 days) (TIC 297175792)

EPIC 212526681 (TIC 297175792), 293 parsecs away, has 2 statistically validated planets, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 212526681.91 | 13.01624 | 1.58 | 6.6 % | 2.8 % | 1.4 % | validated |
| EPIC 212526681.92 | 7.08306 | 1.37 | 4 % | 1.8 % | 1 % | validated |

![Folded light and single transits of EPIC 212526681.91, period 13.01624 days](EPIC-212526681.91_transit.svg)

![Folded light and single transits of EPIC 212526681.92, period 7.08306 days](EPIC-212526681.92_transit.svg)

## Who found it

- In the lists I searched, EPIC 212526681.91 was first listed by Vidar87 on Zooniverse on 2017-10-14 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=758840); newly validated here. Also listed by the Marion Survey (Jason Peyton) on GitHub, 2026-12-25 (UTC).
- In the lists I searched, EPIC 212526681.92 was first listed by Vidar87 on Zooniverse on 2017-10-14 (UTC, https://www.zooniverse.org/projects/ianc2/exoplanet-explorers/talk/821/320198?comment=758840); newly validated here. Also listed by the Marion Survey (Jason Peyton) on GitHub, 2026-12-25 (UTC).

A search of 45 public lists and archives on 2027-01-01 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2027-01-01.

## Why these pass as planets

- Public K2 light curves show 3 dips of EPIC 212526681.91 (13.01624 days) and 9 dips of EPIC 212526681.92 (7.08306 days). I left out 2 K2 measurements because extra light across the whole image added more brightness inside the star's patch than one dip can bear.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.4 percent and 1 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (6.6 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (4 %); Gaia's limits on unseen companions bring it down.
- EPIC 212526681.91 and EPIC 212526681.92 pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found


EPIC 212526681.92 — 2 more findings (1 work) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 1.04%, below my limit of 1.5%. ([record](record/doubts.json))

EPIC 212526681.91 — 2 more findings (1 work) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 1.442%, below my limit of 1.5%. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-212526681_TIC-297175792.json](EPIC-212526681_TIC-297175792.json).
- Public light-curve file list: [EPIC-212526681_TIC-297175792_light-curve-files.csv](EPIC-212526681_TIC-297175792_light-curve-files.csv).
- Folded light and transit tables: [EPIC-212526681.91_transit_folded_light.csv](EPIC-212526681.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-212526681.91_folded-light.csv](EPIC-212526681.91_folded-light.csv), [EPIC-212526681.91_transits.csv](EPIC-212526681.91_transits.csv), [EPIC-212526681.92_transit_folded_light.csv](EPIC-212526681.92_transit_folded_light.csv) (the numbers of the picture), [EPIC-212526681.92_folded-light.csv](EPIC-212526681.92_folded-light.csv), [EPIC-212526681.92_transits.csv](EPIC-212526681.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 212526681, TIC 297175792, Gaia DR3 and DR4 3610193107784549760, 2MASS J13302223-1210075, WISE J133022.22-121008.5.
- Alternate spellings: EPIC-212526681, EPIC212526681, TIC-297175792, TIC297175792.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
