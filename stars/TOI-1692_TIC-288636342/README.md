# TOI-1692: 2 statistically validated planets, .01 (17.7288 days), .02 (32.2079 days) (TIC 288636342)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published these 2 planets around TOI-1692 (TIC 288636342), 332 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-1692 (TIC 288636342), 332 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1692.01 | 17.72876 | 5.31 | 2.6 % | 1.1 % | 0.86 % | validated |
| TOI-1692.02 | 32.20792 | 7.42 | 0.95 % | 0.43 % | 0.053 % | validated |

- TOI-1692.01: first published on 2026-12-16, [10.5281/zenodo.25306768](https://doi.org/10.5281/zenodo.25306768); measured again with the current program. Period 17.72873 days then, 17.72876 days now; radius 5.26 Earth radii then, 5.31 Earth radii now.
- TOI-1692.02: first published on 2026-12-16, [10.5281/zenodo.25306768](https://doi.org/10.5281/zenodo.25306768); measured again with the current program. Period 32.20790 days then, 32.20792 days now; radius 7.66 Earth radii then, 7.42 Earth radii now.

![Folded light and single transits of TOI-1692.01, period 17.72876 days](TOI-1692.01_transit.svg)

![Folded light and single transits of TOI-1692.02, period 32.20792 days](TOI-1692.02_transit.svg)

## Who found it

- In the lists I searched, TOI-1692.01 was first listed by TESS project on 2020-01-30.
- In the lists I searched, TOI-1692.02 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user kruse on 2020-04-01.

Earlier work was searched on 2026-12-16, before the first publication on 2026-12-16 ([10.5281/zenodo.25306768](https://doi.org/10.5281/zenodo.25306768)).

## Why these pass as planets

- Public TESS light curves show 42 dips of TOI-1692.01 (17.72876 days) and 22 dips of TOI-1692.02 (32.20792 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.86 percent and 0.053 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1692.01 a false-positive probability of 0.03 (limit 0.015) and a nearby one of 0.00777 (limit 0.001). I use 25 newer TESS sectors (13 to 42 transits, signal-to-noise ratio 7.8 to 51.8), pixel images excluding 6 neighbours, and Gaia companion limits.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1692_TIC-288636342.json](TOI-1692_TIC-288636342.json).
- Public light-curve file list: [TOI-1692_TIC-288636342_light-curve-files.csv](TOI-1692_TIC-288636342_light-curve-files.csv).
- Folded light and transit tables: [TOI-1692.01_transit_folded_light.csv](TOI-1692.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1692.01_folded-light.csv](TOI-1692.01_folded-light.csv), [TOI-1692.01_transits.csv](TOI-1692.01_transits.csv), [TOI-1692.02_transit_folded_light.csv](TOI-1692.02_transit_folded_light.csv) (the numbers of the picture), [TOI-1692.02_folded-light.csv](TOI-1692.02_folded-light.csv), [TOI-1692.02_transits.csv](TOI-1692.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1692, TIC 288636342, Gaia DR3 2294040679602868736, Gaia DR4 2294040683899770752, 2MASS J18375149+7836401.
- Alternate spellings: TOI1692, TIC-288636342, TIC288636342.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
