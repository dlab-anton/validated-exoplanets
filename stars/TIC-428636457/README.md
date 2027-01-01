# TIC 428636457.91: a statistically validated planet, 3.6 Earth radii, 3.1385 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected what a score of Lafarga et al. (2026) means; I had misread it.

TIC 428636457.91 is a statistically validated planet around TIC 428636457, 251 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 428636457.91 | 3.13850 | 3.59 | 3.7 % | 1.4 % | 0.9 % | validated |

![Folded light and single transits of TIC 428636457.91, period 3.13850 days](TIC-428636457.91_transit.svg)

## Who found it

- In the lists I searched, TIC 428636457.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 27 repeating dips of TIC 428636457.91 every 3.13850 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.9 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 49 percent, so TIC 428636457.91 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.7 % and 1.1 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 428636457.91, [TESS and Kepler Exoplanet Candidates Catalog](https://zenodo.org/records/25752370), [bapoliss/exoplanet-candidates](https://github.com/bapoliss/exoplanet-candidates): an unvetted signal with a 1.6 per cent false-positive chance and no sharp image.
- TIC 428636457.91, [Lafarga et al. (2026)](https://zenodo.org/records/19661443): they give it a score of 0.997 on a scale where 1 means a planet and 0 a false positive of the kind they did not simulate.
- What I measure for TIC 428636457.91: false-positive probability 0.9 percent, nearby false-positive probability 0 percent, on-target probability 0.8898, signal-to-noise 12.3 sigma (`fpp_91.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-428636457.json](TIC-428636457.json).
- Public light-curve file list: [TIC-428636457_light-curve-files.csv](TIC-428636457_light-curve-files.csv).
- Folded light and transit tables: [TIC-428636457.91_transit_folded_light.csv](TIC-428636457.91_transit_folded_light.csv) (the numbers of the picture), [TIC-428636457.91_folded-light.csv](TIC-428636457.91_folded-light.csv), [TIC-428636457.91_transits.csv](TIC-428636457.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 428636457, Gaia DR3 and DR4 1864979803285209600, 2MASS J21004761+3215165, WISE J210047.61+321516.4, APASS 48785516.
- Alternate spellings: TIC-428636457, TIC428636457.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
