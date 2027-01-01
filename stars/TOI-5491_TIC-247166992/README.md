# TOI-5491.01: a statistically validated planet, 2.7 Earth radii, 5.0287 days (TIC 247166992)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-5491.01.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

TOI-5491.01 is a statistically validated planet around TOI-5491 (TIC 247166992), 152 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5491.01 | 5.02870 | 2.72 | 4.9 % | 0.43 % | 0.24 % | validated |

![Folded light and single transits of TOI-5491.01, period 5.02870 days](TOI-5491.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5491.01 was first listed by TESS project on 2022-04-20.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 19 repeating dips of TOI-5491.01 every 5.02870 days. One dip of TOI-5491.01, on barycentric Julian day 2460236.16, reads 6,699 ± 652 parts per million where the others give 1,199. Something else may overlap it, or the dip may be missing.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.24 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.9 % and 3.5 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-5491.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the dip is too weak in the slow images to say which star it comes from.
- TOI-5491.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-5491.01, [lost-transits](https://zenodo.org/records/25645510): an automated check calls the signal inconsistent.
- What I measure for TOI-5491.01: false-positive probability 0.24 percent, nearby false-positive probability 0 percent, on-target probability 0.9989, signal-to-noise 11.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the strength of the signal.
- For TOI-5491.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.24 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5491_TIC-247166992.json](TOI-5491_TIC-247166992.json).
- Public light-curve file list: [TOI-5491_TIC-247166992_light-curve-files.csv](TOI-5491_TIC-247166992_light-curve-files.csv).
- Folded light and transit tables: [TOI-5491.01_transit_folded_light.csv](TOI-5491.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5491.01_folded-light.csv](TOI-5491.01_folded-light.csv), [TOI-5491.01_transits.csv](TOI-5491.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5491, TIC 247166992, Gaia DR3 and DR4 3169291109711533184, 2MASS J07342301+1717394, WISE J073422.98+171739.4.
- Alternate spellings: TOI5491, TIC-247166992, TIC247166992.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
