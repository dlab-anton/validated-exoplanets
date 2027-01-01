# TOI-5495: 2 statistically validated planets, .01 (9.6571 days), .91 (5.5758 days) (TIC 380671216)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-5495.01.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TOI-5495 (EPIC 202043133, TIC 380671216), 189 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5495.01 | 9.65710 | 3.28 | 3.3 % | 0.34 % | 0.19 % | validated |
| TOI-5495.91 | 5.57577 | 2.31 | 9.7 % | 1.1 % | 0.61 % | validated |

![Folded light and single transits of TOI-5495.01, period 9.65710 days](TOI-5495.01_transit.svg)

![Folded light and single transits of TOI-5495.91, period 5.57577 days](TOI-5495.91_transit.svg)

## Who found it

- In the lists I searched, TOI-5495.01 was first listed by TESS project on 2022-04-20.
- In the lists I searched, TOI-5495.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why these pass as planets

- Public TESS light curves show 11 dips of TOI-5495.01 (9.65710 days) and 19 dips of TOI-5495.91 (5.57577 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.19 percent and 0.61 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (3.3 % and 2.3 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- For .91: with public TRICERATOPS alone it would not pass (9.7 % and 6.7 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-5495.91, [Brown (2026)](https://zenodo.org/records/23297362): the signal stays below the limit of their search, and some dips fall where the telescope was disturbed.
- TOI-5495.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TOI-5495.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TOI-5495.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the depth differs from sector to sector.
- What I measure for TOI-5495.91: false-positive probability 0.61 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 7.9 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.
- For TOI-5495.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.19 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5495_TIC-380671216.json](TOI-5495_TIC-380671216.json).
- Public light-curve file list: [TOI-5495_TIC-380671216_light-curve-files.csv](TOI-5495_TIC-380671216_light-curve-files.csv).
- Folded light and transit tables: [TOI-5495.01_transit_folded_light.csv](TOI-5495.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5495.01_folded-light.csv](TOI-5495.01_folded-light.csv), [TOI-5495.01_transits.csv](TOI-5495.01_transits.csv), [TOI-5495.91_transit_folded_light.csv](TOI-5495.91_transit_folded_light.csv) (the numbers of the picture), [TOI-5495.91_folded-light.csv](TOI-5495.91_folded-light.csv), [TOI-5495.91_transits.csv](TOI-5495.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5495, EPIC 202043133, TIC 380671216, Gaia DR3 and DR4 3919410343412442240, 2MASS J11582277+1143548.
- Alternate spellings: TOI5495, EPIC-202043133, EPIC202043133, TIC-380671216, TIC380671216.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
