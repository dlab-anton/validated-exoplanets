# TOI-2419.01: a statistically validated planet, 4.7 Earth radii, 18.8811 days (TIC 358248442)

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-2419.01 is a statistically validated planet around TOI-2419 (TIC 358248442), 247 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2419.01 | 18.88112 | 4.70 | 0.55 % | 0.19 % | 0.094 % | validated |

![Folded light and single transits of TOI-2419.01, period 18.88112 days](TOI-2419.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2419.01 was first listed by TESS project on 2020-11-25.

A search of 43 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 11 repeating dips of TOI-2419.01 every 18.88112 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 7 of 8 nearby stars as the source of the dip. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.094 percent. Full rule results are in [RULES.md](RULES.md).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-2419.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-2419.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): the star 1.7 arcseconds away may be the source, and it may vary.
- TOI-2419.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the odd and even transits may differ in depth, perhaps from smoothing the light.
- TOI-2419.01, [TESS candidates and Gaia's eclipsing pairs](https://zenodo.org/records/24857121): a word in the note on ExoFOP hints at two stars.
- TOI-2419.01, [Ziegler et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021AJ....162..192Z): a sharp image shows a second star 1.7 arcseconds away.
- TOI-2419.01, [Mugrauer and Michel (2021)](https://ui.adsabs.harvard.edu/abs/2021AN....342..840M): a second star moves with this one, and TESS sees both in one pixel.
- TOI-2419.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-2419.01: false-positive probability 0.094 percent, nearby false-positive probability 3e-05 percent, on-target probability 0.7016, signal-to-noise 33.0 sigma (`fpp_01.json`). All rules that decide hold, also those for odd and even transits, the source of the light and the odds. One more test is shown and does not decide: the even transits do not come exactly halfway between the odd ones (see `RULES.md`). The pull of another planet can do this. So can a pair of stars at twice the period, and the odds count such pairs.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2419_TIC-358248442.json](TOI-2419_TIC-358248442.json).
- Public light-curve file list: [TOI-2419_TIC-358248442_light-curve-files.csv](TOI-2419_TIC-358248442_light-curve-files.csv).
- Folded light and transit tables: [TOI-2419.01_transit_folded_light.csv](TOI-2419.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2419.01_folded-light.csv](TOI-2419.01_folded-light.csv), [TOI-2419.01_transits.csv](TOI-2419.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2419, TIC 358248442, Gaia DR3 4730528077040687616, Gaia DR3 and DR4 4730528077041899136, 2MASS J03330490-5635180.
- Alternate spellings: TOI2419, TIC-358248442, TIC358248442.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
