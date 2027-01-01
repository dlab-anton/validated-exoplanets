# TOI-7753: 2 statistically validated planets, .01 (10.6781 days), .02 (4.8633 days) (TIC 38579332)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-7753.01, TOI-7753.02.

TOI-7753 (TIC 38579332), 125 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7753.01 | 10.67811 | 3.15 | 2.4 % | 0.22 % | 0.11 % | validated |
| TOI-7753.02 | 4.86327 | 2.86 | 5.3 % | 0.6 % | 0.3 % | validated |

![Folded light and single transits of TOI-7753.01, period 10.67811 days](TOI-7753.01_transit.svg)

![Folded light and single transits of TOI-7753.02, period 4.86327 days](TOI-7753.02_transit.svg)

## Who found it

- In the lists I searched, TOI-7753.01 was first listed by TESS project on 2026-06-04.
- In the lists I searched, TOI-7753.02 was first listed by TESS project on 2026-06-04.

A search of 50 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why these pass as planets

- Public TESS light curves show 7 dips of TOI-7753.01 (10.67811 days) and 17 dips of TOI-7753.02 (4.86327 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.11 percent and 0.3 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 15 percent and 67 percent, so neither signal would pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (2.4 % and 1.6 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- For .02: with public TRICERATOPS alone it would not pass (5.3 % and 3.4 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-7753.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-7753.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- What I measure for TOI-7753.01: false-positive probability 0.11 percent, nearby false-positive probability 0 percent, on-target probability 0.9993, signal-to-noise 11.5 sigma (`fpp_01.json`). All rules hold, also those for the odds.
- TOI-7753.02, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- What I measure for TOI-7753.02: false-positive probability 0.3 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 12.2 sigma (`fpp_02.json`). All rules hold, also those for the odds.
- For TOI-7753.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.11 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.
- For TOI-7753.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.3 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7753_TIC-38579332.json](TOI-7753_TIC-38579332.json).
- Public light-curve file list: [TOI-7753_TIC-38579332_light-curve-files.csv](TOI-7753_TIC-38579332_light-curve-files.csv).
- Folded light and transit tables: [TOI-7753.01_transit_folded_light.csv](TOI-7753.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7753.01_folded-light.csv](TOI-7753.01_folded-light.csv), [TOI-7753.01_transits.csv](TOI-7753.01_transits.csv), [TOI-7753.02_transit_folded_light.csv](TOI-7753.02_transit_folded_light.csv) (the numbers of the picture), [TOI-7753.02_folded-light.csv](TOI-7753.02_folded-light.csv), [TOI-7753.02_transits.csv](TOI-7753.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7753, TIC 38579332, Gaia DR3 and DR4 3567089709355071744, 2MASS J12011761-1807510, WISE J120117.56-180751.2.
- Alternate spellings: TOI7753, TIC-38579332, TIC38579332.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: gave data.json back the pixel files that it had lost; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
