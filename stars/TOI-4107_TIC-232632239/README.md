# TOI-4107.01: a statistically validated planet, 3.0 Earth radii, 3.5323 days (TIC 232632239)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-4107.01.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-4107.01 is a statistically validated planet around TOI-4107 (TIC 232632239), 153 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-4107.01 | 3.53231 | 3.01 | 7.3 % | 0.35 % | 0.19 % | validated |

![Folded light and single transits of TOI-4107.01, period 3.53231 days](TOI-4107.01_transit.svg)

## Who found it

- In the lists I searched, TOI-4107.01 was first listed by TESS project on 2021-06-23.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 245 repeating dips of TOI-4107.01 every 3.53231 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.19 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 25 percent, so TOI-4107.01 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.3 % and 6.2 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-4107.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-4107.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): three neighbours are possible sources, and a variable star stands nearby.
- TOI-4107.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=232632239): two stars share one pixel, and the signal also fits the neighbour TIC 232632236.
- TOI-4107.01, [Hunt v2](https://zenodo.org/records/24571362): several neighbours are bright enough to make the dip.
- TOI-4107.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-4107.01, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TOI-4107.01, [transit-trials](https://github.com/derek/transit-trials), [Michel and Mugrauer (2023)](https://ui.adsabs.harvard.edu/abs/2023AN....34430055M), [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- TOI-4107.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-4107.01, [Observers with a spectrograph, on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=232632239): four spectra give a very tentative velocity change, small enough for a planet.
- What I measure for TOI-4107.01: false-positive probability 0.19 percent, nearby false-positive probability 0 percent, on-target probability 0.9995, signal-to-noise 32.6 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the odds and a heavy companion.
- For TOI-4107.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out more likely than a planet. I measure false-positive probability 0.19 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-4107_TIC-232632239.json](TOI-4107_TIC-232632239.json).
- Public light-curve file list: [TOI-4107_TIC-232632239_light-curve-files.csv](TOI-4107_TIC-232632239_light-curve-files.csv).
- Folded light and transit tables: [TOI-4107.01_transit_folded_light.csv](TOI-4107.01_transit_folded_light.csv) (the numbers of the picture), [TOI-4107.01_folded-light.csv](TOI-4107.01_folded-light.csv), [TOI-4107.01_transits.csv](TOI-4107.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-4107, TIC 232632239, Gaia DR3 and DR4 1422770627618803328, 2MASS J17565779+5852574, WISE J175657.77+585257.4.
- Alternate spellings: TOI4107, TIC-232632239, TIC232632239.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
