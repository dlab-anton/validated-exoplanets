# TOI-4318.01: a statistically validated planet, 1.5 Earth radii, 1.1344 days (TIC 311130133)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-4318.01.

> Updated on 2026-12-30: says that one test, which is shown and does not decide, is not met.

TOI-4318.01 is a statistically validated planet around TOI-4318 (TIC 311130133), 120 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4318.01 | 1.13436 | 1.46 | 11 % | 2.8 % | 1.4 % | validated |

![Folded light and single transits of TOI-4318.01, period 1.13436 days](TOI-4318.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4318.01 was first listed by TESS project on 2021-07-19.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 41 repeating dips of TOI-4318.01 every 1.13436 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.4 percent. Full rule results are in [RULES.md](RULES.md).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (11 % and 1.6 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TOI-4318.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-4318.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak, and the star may vary.
- TOI-4318.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-4318.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- What I measure for TOI-4318.01: false-positive probability 1.4 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.5 sigma (`fpp_01.json`). All rules that decide hold, also those for the source of the light, the strength of the signal and the odds. One more test is shown and does not decide: the even transits do not come exactly halfway between the odd ones (see `RULES.md`). The pull of another planet can do this. So can a pair of stars at twice the period, and the odds count such pairs.
- For TOI-4318.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out more likely than a planet. I measure false-positive probability 1.4 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4318_TIC-311130133.json](TOI-4318_TIC-311130133.json).
- Public light-curve file list: [TOI-4318_TIC-311130133_light-curve-files.csv](TOI-4318_TIC-311130133_light-curve-files.csv).
- Folded light and transit tables: [TOI-4318.01_transit_folded_light.csv](TOI-4318.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4318.01_folded-light.csv](TOI-4318.01_folded-light.csv), [TOI-4318.01_transits.csv](TOI-4318.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4318, TIC 311130133, Gaia DR3 and DR4 3298069107012013056, 2MASS J03590521+0655285, WISE J035905.23+065528.2.
- Alternate spellings: TOI4318, TIC-311130133, TIC311130133.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
