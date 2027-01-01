# TOI-2083.01: a statistically validated planet, 2.6 Earth radii, 17.9696 days (TIC 233633993)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-2083.01.

TOI-2083.01 is a statistically validated planet around TOI-2083 (TIC 233633993), 147 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2083.01 | 17.96963 | 2.61 | 3.8 % | 0.57 % | 0.28 % | validated |

![Folded light and single transits of TOI-2083.01, period 17.96963 days](TOI-2083.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2083.01 was first listed by TESS project on 2020-07-15.

A search of 49 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 44 repeating dips of TOI-2083.01 every 17.96963 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.28 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.8 % and 1.9 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2083.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the field is crowded, and the centre of the light moves from sector to sector.
- TOI-2083.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-2083.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-2083.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-2083.01, [transit-trials](https://github.com/derek/transit-trials): a weak second dip away from the transits.
- TOI-2083.01, [transit-trials](https://github.com/derek/transit-trials): turned upside down, the light shows bumps that are almost as strong as the dips.
- TOI-2083.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): the centre of the light seemed to move, in a crowded field.
- What I measure for TOI-2083.01: false-positive probability 0.28 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 21.3 sigma (`fpp_01.json`). All rules hold, also those for a second dip, the source of the light, the strength of the signal and the odds.
- For TOI-2083.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.28 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2083_TIC-233633993.json](TOI-2083_TIC-233633993.json).
- Public light-curve file list: [TOI-2083_TIC-233633993_light-curve-files.csv](TOI-2083_TIC-233633993_light-curve-files.csv).
- Folded light and transit tables: [TOI-2083.01_transit_folded_light.csv](TOI-2083.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2083.01_folded-light.csv](TOI-2083.01_folded-light.csv), [TOI-2083.01_transits.csv](TOI-2083.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2083, TIC 233633993, Gaia DR3 and DR4 2155847637249690112, 2MASS J18590421+6009151, WISE J185904.24+600915.7.
- Alternate spellings: TOI2083, TIC-233633993, TIC233633993.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
