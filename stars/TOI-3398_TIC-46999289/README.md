# TOI-3398.01: a statistically validated planet, 4.0 Earth radii, 6.2106 days (TIC 46999289)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-3398.01.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-3398.01 is a statistically validated planet around TOI-3398 (TIC 46999289), 166 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-3398.01 | 6.21065 | 4.01 | 0.83 % | 0.26 % | 0.15 % | validated |

![Folded light and single transits of TOI-3398.01, period 6.21065 days](TOI-3398.01_transit.svg)

## Who found it

- In the lists I searched, TOI-3398.01 was first listed by TESS project on 2021-06-16.

A search of 48 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 18 repeating dips of TOI-3398.01 every 6.21065 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.15 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, TOI-3398.01 still has a false-positive probability of 0.078 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TOI-3398.01, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749): the score for a planet is low or unsure.
- TOI-3398.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): another star in the pixel is a possible source, and a variable star stands nearby.
- TOI-3398.01, [Hunt v2](https://zenodo.org/records/24571362): the neighbour TIC 46999291 fits the transit as well.
- TOI-3398.01, [Wide Binary Orbits](https://zenodo.org/records/14906878), [Observers on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=46999289), [transit-trials](https://github.com/derek/transit-trials), [Michel and Mugrauer (2023)](https://ui.adsabs.harvard.edu/abs/2023AN....34430055M), [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- TOI-3398.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- What I measure for TOI-3398.01: false-positive probability 0.15 percent, nearby false-positive probability 0 percent, on-target probability 0.9985, signal-to-noise 28.8 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.
- For TOI-3398.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.15 percent and nearby false-positive probability 0 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-3398_TIC-46999289.json](TOI-3398_TIC-46999289.json).
- Public light-curve file list: [TOI-3398_TIC-46999289_light-curve-files.csv](TOI-3398_TIC-46999289_light-curve-files.csv).
- Folded light and transit tables: [TOI-3398.01_transit_folded_light.csv](TOI-3398.01_transit_folded_light.csv) (the numbers of the picture), [TOI-3398.01_folded-light.csv](TOI-3398.01_folded-light.csv), [TOI-3398.01_transits.csv](TOI-3398.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-3398, TIC 46999289, Gaia DR3 and DR4 5742069428746130688, 2MASS J09340976-0725593, WISE J093409.79-072600.1.
- Alternate spellings: TOI3398, TIC-46999289, TIC46999289.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: gave data.json back the pixel files that it had lost; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
