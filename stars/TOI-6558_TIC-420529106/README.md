# TOI-6558: 2 statistically validated planets, .01 (9.5327 days), .91 (21.9586 days) (TIC 420529106)

> Updated on 2026-12-30: added signal 91.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2026-12-31: corrected who listed the signal first.

TOI-6558 (TIC 420529106), 70 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia. I first published TOI-6558.91 in December 2026 (DOI below) and measure it again here with one program; nothing here is a new discovery.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6558.01 | 9.53268 | 2.53 | 1.7 % | 0.33 % | 0.24 % | validated |
| TOI-6558.91 | 21.95857 | 2.17 | 2.7 % | 0.43 % | 0.3 % | validated |

- TOI-6558.91: first published on 2026-12-06, [10.5281/zenodo.24891547](https://doi.org/10.5281/zenodo.24891547); measured again with the current program. Period 21.95854 days then, 21.95857 days now; radius 2.24 Earth radii then, 2.17 Earth radii now.

![Folded light and single transits of TOI-6558.01, period 9.53268 days](TOI-6558.01_transit.svg)

![Folded light and single transits of TOI-6558.91, period 21.95857 days](TOI-6558.91_transit.svg)

## Who found it

- In the lists I searched, TOI-6558.01 was first listed by TESS project on 2023-07-20.
- In the lists I searched, TOI-6558.91 was first listed by the Bayesian Exoplanets catalogue on 2026-09-24, and again by eumemic/exoplanets on GitHub on 2026-10-08, and by Gilmore on 2026-11-09 in Zenodo record 24076497.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28. Earlier work was searched on 2026-12-06, before the first publication on 2026-12-06 ([10.5281/zenodo.24891547](https://doi.org/10.5281/zenodo.24891547)).

## Why these pass as planets

- Public TESS light curves show 10 dips of TOI-6558.01 (9.53268 days) and 6 dips of TOI-6558.91 (21.95857 days). One dip of TOI-6558.01, on barycentric Julian day 2461119.82, reads 2,908 ± 284 parts per million where the others give 1,363. Something else may overlap it, or the dip may be missing.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.24 percent and 0.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (1.7 % and 0.15 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (2.7 % and 0.25 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-6558.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-6558.01: false-positive probability 0.24 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 19.5 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6558_TIC-420529106.json](TOI-6558_TIC-420529106.json).
- Public light-curve file list: [TOI-6558_TIC-420529106_light-curve-files.csv](TOI-6558_TIC-420529106_light-curve-files.csv).
- Folded light and transit tables: [TOI-6558.01_transit_folded_light.csv](TOI-6558.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6558.01_folded-light.csv](TOI-6558.01_folded-light.csv), [TOI-6558.01_transits.csv](TOI-6558.01_transits.csv), [TOI-6558.91_transit_folded_light.csv](TOI-6558.91_transit_folded_light.csv) (the numbers of the picture), [TOI-6558.91_folded-light.csv](TOI-6558.91_folded-light.csv), [TOI-6558.91_transits.csv](TOI-6558.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6558, TIC 420529106, Gaia DR3 and DR4 5897837790828316672, 2MASS J14243214-5249528, WISE J142432.15-524953.6.
- Alternate spellings: TOI6558, TIC-420529106, TIC420529106.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
