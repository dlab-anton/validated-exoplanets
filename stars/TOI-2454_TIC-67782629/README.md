# TOI-2454.01: a statistically validated planet, 2.3 Earth radii, 8.5081 days (TIC 67782629)

> Updated on 2026-12-30: added earlier doubt notes and measurements for TOI-2454.01.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-2454.01 is a statistically validated planet around TOI-2454 (TIC 67782629), 92 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-2454.01 | 8.50811 | 2.33 | 1.8 % | 0.39 % | 0.23 % | validated |

![Folded light and single transits of TOI-2454.01, period 8.50811 days](TOI-2454.01_transit.svg)

## Who found it

- In the lists I searched, TOI-2454.01 was first listed by TESS project on 2021-02-03.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TOI-2454.01 every 8.50811 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.8 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Valizadegan et al. (2025, TESS sector 32) gave TOI-2454.01 an ExoMiner score of 0.255 (below the 0.5 limit). A classifier score is not a false-positive probability. I also use 2 added TESS sectors (1 newer, 3 to 8 transits, signal-to-noise ratio 7.3 to 13.5), pixel images excluding 6 neighbours, and Gaia companion limits.
- TOI-2454.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): the signal is weak, and the star may vary.
- TOI-2454.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-2454.01, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-2454.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html), [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TOI-2454.01, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 189 arcseconds away moves with this one.
- What I measure for TOI-2454.01: false-positive probability 0.23 percent, nearby false-positive probability 4.5e-10 percent, on-target probability 0.9998, signal-to-noise 13.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.
- For TOI-2454.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io) noted: from the folded light alone, other causes came out above the limit. I measure false-positive probability 0.23 percent and nearby false-positive probability 4.5e-10 percent, with pixel images and Gaia data added.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-2454_TIC-67782629.json](TOI-2454_TIC-67782629.json).
- Public light-curve file list: [TOI-2454_TIC-67782629_light-curve-files.csv](TOI-2454_TIC-67782629_light-curve-files.csv).
- Folded light and transit tables: [TOI-2454.01_transit_folded_light.csv](TOI-2454.01_transit_folded_light.csv) (the numbers of the picture), [TOI-2454.01_folded-light.csv](TOI-2454.01_folded-light.csv), [TOI-2454.01_transits.csv](TOI-2454.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-2454, TIC 67782629, Gaia DR3 and DR4 3193008228357017856, 2MASS J04171746-0745564, WISE J041717.44-074557.2.
- Alternate spellings: TOI2454, TIC-67782629, TIC67782629.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
