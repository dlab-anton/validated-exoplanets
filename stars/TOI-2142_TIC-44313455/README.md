# TOI-2142.01: a statistically validated planet, 1.4 Earth radii, 9.3004 days (TIC 44313455)

TOI-2142.01 is a statistically validated planet around TOI-2142 (TIC 44313455), 28 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2142.01 | 9.30041 | 1.45 | 3.5 % | 0.37 % | 0.34 % | validated |

![Folded light and single transits of TOI-2142.01, period 9.30041 days](TOI-2142.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2142.01 was first listed by TESS project on 2020-08-07.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 7 repeating dips of TOI-2142.01 every 9.30041 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.34 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.5 % and 0.33 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TOI-2142.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-2142.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): the centre of the light seems to move, the signal is weak, and the neighbours had not been checked.
- TOI-2142.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-2142.01, [Hybrasil](https://github.com/CadeSummers/Hybrasil): the signal is weaker than the noise that they assume.
- TOI-2142.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-2142.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-2142.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-2142.01: false-positive probability 0.34 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 10.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2142_TIC-44313455.json](TOI-2142_TIC-44313455.json).
- Public light-curve file list: [TOI-2142_TIC-44313455_light-curve-files.csv](TOI-2142_TIC-44313455_light-curve-files.csv).
- Folded light and transit tables: [TOI-2142.01_transit_folded_light.csv](TOI-2142.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2142.01_folded-light.csv](TOI-2142.01_folded-light.csv), [TOI-2142.01_transits.csv](TOI-2142.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2142, TIC 44313455, Gaia DR3 and DR4 4501226503320682368, 2MASS J17481125+1558465, WISE J174811.21+155847.8.
- Alternate spellings: TOI2142, TIC-44313455, TIC44313455.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
