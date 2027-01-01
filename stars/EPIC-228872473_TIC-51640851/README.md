# EPIC 228872473: 2 statistically validated planets, .01 (10.5849 days), .91 (4.3964 days) (TIC 51640851)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

EPIC 228872473 (TIC 51640851), 949 parsecs away, has 2 statistically validated planets, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 228872473.01 | 10.58487 | 2.77 | 1.7 % | 0.99 % | 0.84 % | validated |
| EPIC 228872473.91 | 4.39642 | 2.56 | 2.2 % | 1.2 % | 1 % | validated |

![Folded light and single transits of EPIC 228872473.01, period 10.58487 days](EPIC-228872473.01_transit.svg)

![Folded light and single transits of EPIC 228872473.91, period 4.39642 days](EPIC-228872473.91_transit.svg)

## Who found it

- In the lists I searched, EPIC 228872473.01 was first listed by Zink et al. 2021.
- In the lists I searched, EPIC 228872473.91 was first listed by Nickolas Oberg on Skydex on 2026-12-26.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public K2 light curves show 5 dips of EPIC 228872473.01 (10.58487 days) and 11 dips of EPIC 228872473.91 (4.39642 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.84 percent and 1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (2.2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 228872473.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): one of their classifiers gives a false-positive score of 71.5 per cent.
- What I measure for EPIC 228872473.01: false-positive probability 0.84 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.9 sigma (`fpp_01.json`). All rules hold, also those for the odds.
- EPIC 228872473.91, [macrogrants/skydex](https://github.com/macrogrants/skydex): their repeated tests put the false-positive chance between 0.019 and 0.030.
- EPIC 228872473.91, [macrogrants/skydex](https://github.com/macrogrants/skydex): two consecutive transits are consistent with zero depth, well below the others.
- What I measure for EPIC 228872473.91: false-positive probability 1 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 9.1 sigma (`fpp_91.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-228872473_TIC-51640851.json](EPIC-228872473_TIC-51640851.json).
- Public light-curve file list: [EPIC-228872473_TIC-51640851_light-curve-files.csv](EPIC-228872473_TIC-51640851_light-curve-files.csv).
- Folded light and transit tables: [EPIC-228872473.01_transit_folded_light.csv](EPIC-228872473.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-228872473.01_folded-light.csv](EPIC-228872473.01_folded-light.csv), [EPIC-228872473.01_transits.csv](EPIC-228872473.01_transits.csv), [EPIC-228872473.91_transit_folded_light.csv](EPIC-228872473.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-228872473.91_folded-light.csv](EPIC-228872473.91_folded-light.csv), [EPIC-228872473.91_transits.csv](EPIC-228872473.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 228872473, TIC 51640851, Gaia DR3 and DR4 3681309244991296512, 2MASS J12380373-0344335, WISE J123803.72-034433.4.
- Alternate spellings: EPIC-228872473, EPIC228872473, TIC-51640851, TIC51640851.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
