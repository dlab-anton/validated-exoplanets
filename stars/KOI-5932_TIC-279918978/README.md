# KOI-5932.01: a statistically validated planet, 7.6 Earth radii, 355.8550 days (TIC 279918978)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

KOI-5932.01 is a statistically validated planet around KOI-5932 (KIC 11803074, TIC 279918978), 2760 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5932.01 | 355.85498 | 7.57 | 0.67 % | 0.43 % | 0.64 % | validated |

![Folded light and single transits of KOI-5932.01, period 355.85498 days](KOI-5932.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5932.01 was first listed by Kepler project.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded three usable dips for KOI-5932.01 (period 355.85498 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.64 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, KOI-5932.01 still has a false-positive probability of 1.1 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-5932.01 an ExoMiner score of 0.0313 (below the 0.5 limit), using the same Kepler light. A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.902). My Kepler instrumental-noise test gives below 0.0001 percent (limit 1 percent). My test on false positives with such scores is still open.
- KOI-5932.01, [False Perfection in Exoplanet Habitability Classification](https://zenodo.org/records/25290507): a tentative 1.43±1.00 arcsecond light-centre shift, borderline odd-even hint, and few difference images.
- KOI-5932.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165), [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- KOI-5932.01, [Conza (2026)](https://zenodo.org/records/25624622): their score of 0.266 for a planet is low and unsure.
- KOI-5932.01, [Mullally et al. (2015)](https://ui.adsabs.harvard.edu/abs/2015ApJS..217...31M): the dip is pointed, scoring 0.742, though they kept it as a candidate.
- What I measure for KOI-5932.01: false-positive probability 0.64 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 15.2 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5932_TIC-279918978.json](KOI-5932_TIC-279918978.json).
- Public light-curve file list: [KOI-5932_TIC-279918978_light-curve-files.csv](KOI-5932_TIC-279918978_light-curve-files.csv).
- Folded light and transit tables: [KOI-5932.01_transit_folded_light.csv](KOI-5932.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5932.01_folded-light.csv](KOI-5932.01_folded-light.csv), [KOI-5932.01_transits.csv](KOI-5932.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5932, KIC 11803074, TIC 279918978, Gaia DR3 and DR4 2132160342858569216, 2MASS J19012107+5003580.
- Alternate spellings: KOI5932, KIC-11803074, KIC11803074, TIC-279918978, TIC279918978.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
