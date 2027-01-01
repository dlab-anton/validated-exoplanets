# TOI-4460.01: a statistically validated planet, 2.4 Earth radii, 28.6649 days (TIC 461635621)

TOI-4460.01 is a statistically validated planet around TOI-4460 (TIC 461635621), 82 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4460.01 | 28.66492 | 2.37 | 3.7 % | 0.62 % | 0.4 % | validated |

![Folded light and single transits of TOI-4460.01, period 28.66492 days](TOI-4460.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4460.01 was first listed by TESS project on 2021-09-09.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-4460.01 every 28.66492 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.7 % and 0.98 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-4460.01, [transit-trials](https://github.com/derek/transit-trials): the dips hardly stand out from the other bumps in the light.
- TOI-4460.01, [transit-trials](https://github.com/derek/transit-trials): a weak second dip away from the transits.
- TOI-4460.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the light of a red giant falls into the same pixels.
- TOI-4460.01, [transit-trials](https://github.com/derek/transit-trials): the centre of the light seemed to move away from the star.
- TOI-4460.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-4460.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move at a multiple of the period.
- TOI-4460.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-4460.01: false-positive probability 0.4 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 17.8 sigma (`fpp_01.json`). All rules hold, also those for a second dip, the source of the light, the strength of the signal, the period and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4460_TIC-461635621.json](TOI-4460_TIC-461635621.json).
- Public light-curve file list: [TOI-4460_TIC-461635621_light-curve-files.csv](TOI-4460_TIC-461635621_light-curve-files.csv).
- Folded light and transit tables: [TOI-4460.01_transit_folded_light.csv](TOI-4460.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4460.01_folded-light.csv](TOI-4460.01_folded-light.csv), [TOI-4460.01_transits.csv](TOI-4460.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4460, TIC 461635621, Gaia DR3 and DR4 573760974517862016, 2MASS J01193911+8508040, WISE J011938.65+850803.9.
- Alternate spellings: TOI4460, TIC-461635621, TIC461635621.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
