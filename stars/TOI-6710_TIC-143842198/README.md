# TOI-6710: 2 statistically validated planets, .01 (2.0671 days), .02 (34.1582 days) (TIC 143842198)

> Updated on 2026-12-29: added signal 02.

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-6710.01.

TOI-6710 (TIC 143842198), 75 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6710.01 | 2.06712 | 1.41 | 7.7 % | 1.7 % | 1.2 % | validated |
| TOI-6710.02 | 34.15824 | 2.83 | 0.98 % | 0.17 % | 0.14 % | validated |

![Folded light and single transits of TOI-6710.01, period 2.06712 days](TOI-6710.01_transit.svg)

![Folded light and single transits of TOI-6710.02, period 34.15824 days](TOI-6710.02_transit.svg)

## Who found it

- In the lists I searched, TOI-6710.01 was first listed by TESS project on 2023-10-05.
- In the lists I searched, TOI-6710.02 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user spencer on 2023-12-04.

A search of 45 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28.

## Why these pass as planets

- Public TESS light curves show 87 dips of TOI-6710.01 (2.06712 days) and 3 dips of TOI-6710.02 (34.15824 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent and 0.14 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .01: with public TRICERATOPS alone it would not pass (7.7 % and 1.2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-6710.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-6710.02, [ExoFOP user spencer](https://exofop.ipac.caltech.edu/tess/target.php?id=143842198): only two transits were known, and the period was open.
- What I measure for TOI-6710.02: false-positive probability 0.14 percent, nearby false-positive probability 3.9e-09 percent, on-target probability 0.9979, signal-to-noise 15.4 sigma (`fpp_02.json`). All rules hold, also those for the period.
- For TOI-6710.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 1.2 percent and nearby false-positive probability 7.7e-05 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6710_TIC-143842198.json](TOI-6710_TIC-143842198.json).
- Public light-curve file list: [TOI-6710_TIC-143842198_light-curve-files.csv](TOI-6710_TIC-143842198_light-curve-files.csv).
- Folded light and transit tables: [TOI-6710.01_transit_folded_light.csv](TOI-6710.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6710.01_folded-light.csv](TOI-6710.01_folded-light.csv), [TOI-6710.01_transits.csv](TOI-6710.01_transits.csv), [TOI-6710.02_transit_folded_light.csv](TOI-6710.02_transit_folded_light.csv) (the numbers of the picture), [TOI-6710.02_folded-light.csv](TOI-6710.02_folded-light.csv), [TOI-6710.02_transits.csv](TOI-6710.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6710, TIC 143842198, Gaia DR3 and DR4 5532298102112804480, 2MASS J07553989-4321238, WISE J075539.89-432124.0.
- Alternate spellings: TOI6710, TIC-143842198, TIC143842198.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
