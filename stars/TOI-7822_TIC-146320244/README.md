# TOI-7822.01: a statistically validated planet, 5.1 Earth radii, 4.4981 days (TIC 146320244)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TOI-7822.01 is a statistically validated planet around TOI-7822 (TIC 146320244), 196 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-7822.01 | 4.49814 | 5.08 | 2.5 % | 0.45 % | 0.27 % | validated |

![Folded light and single transits of TOI-7822.01, period 4.49814 days](TOI-7822.01_transit.svg)

## Who found it

- In the lists I searched, TOI-7822.01 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 46 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 32 repeating dips of TOI-7822.01 every 4.49814 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.27 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 % and 1.1 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.

## What others doubted, and what I found

- TOI-7822.01, [The TESS-Gaia hybrid catalogue](https://zenodo.org/records/25446286): a neighbouring star is close enough to be the source of the dip.
- TOI-7822.01, [The catalogue of the fast box search](https://zenodo.org/records/24093964): the field is crowded.
- TOI-7822.01, [transit-trials](https://github.com/derek/transit-trials), [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- TOI-7822.01, [tess-open-tois](https://github.com/nrolabs/tess-open-tois): the odds of a false alarm came out at 26 per cent, 20 of them for a neighbour.
- TOI-7822.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-7822.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out more likely than a planet.
- What I measure for TOI-7822.01: false-positive probability 0.27 percent, nearby false-positive probability 0 percent, on-target probability 0.9991, signal-to-noise 41.8 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-7822_TIC-146320244.json](TOI-7822_TIC-146320244.json).
- Public light-curve file list: [TOI-7822_TIC-146320244_light-curve-files.csv](TOI-7822_TIC-146320244_light-curve-files.csv).
- Folded light and transit tables: [TOI-7822.01_transit_folded_light.csv](TOI-7822.01_transit_folded_light.csv) (the numbers of the picture), [TOI-7822.01_folded-light.csv](TOI-7822.01_folded-light.csv), [TOI-7822.01_transits.csv](TOI-7822.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-7822, TIC 146320244, Gaia DR3 and DR4 5368194862093264384, 2MASS J10335240-4241580, WISE J103352.34-424158.0.
- Alternate spellings: TOI7822, TIC-146320244, TIC146320244.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
