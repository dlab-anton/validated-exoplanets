# TIC 363011774.91: a statistically validated planet, 2.4 Earth radii, 7.0008 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TIC 363011774.91 is a statistically validated planet around TIC 363011774, 105 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 363011774.91 | 7.00077 | 2.35 | 7.9 % | 0.6 % | 0.38 % | validated |

![Folded light and single transits of TIC 363011774.91, period 7.00077 days](TIC-363011774.91_transit.svg)

## Who found it

- In the lists I searched, TIC 363011774.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by Lafarga and co-authors in Zenodo record 19661443 on 2026-03-25.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 19 repeating dips of TIC 363011774.91 every 7.00077 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.38 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 47 percent, so TIC 363011774.91 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.9 % and 5.9 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 363011774.91, [TESS and Kepler Exoplanet Candidates Catalog](https://zenodo.org/records/25752370), [bapoliss/exoplanet-candidates](https://github.com/bapoliss/exoplanet-candidates): a very faint star 2.5 arcseconds away was not ruled out.
- TIC 363011774.91, [TESS and Kepler Exoplanet Candidates Catalog](https://zenodo.org/records/25752370), [bapoliss/exoplanet-candidates](https://github.com/bapoliss/exoplanet-candidates): their test gives a false-positive chance of 2.5 per cent.
- TIC 363011774.91, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 52 arcseconds away moves with this one.
- What I measure for TIC 363011774.91: false-positive probability 0.38 percent, nearby false-positive probability 0 percent, on-target probability 0.9996, signal-to-noise 13.5 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-363011774.json](TIC-363011774.json).
- Public light-curve file list: [TIC-363011774_light-curve-files.csv](TIC-363011774_light-curve-files.csv).
- Folded light and transit tables: [TIC-363011774.91_transit_folded_light.csv](TIC-363011774.91_transit_folded_light.csv) (the numbers of the picture), [TIC-363011774.91_folded-light.csv](TIC-363011774.91_folded-light.csv), [TIC-363011774.91_transits.csv](TIC-363011774.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 363011774, Gaia DR3 and DR4 5257039940272116736, 2MASS J09473509-6038427, WISE J094735.12-603843.0, APASS 30158729.
- Alternate spellings: TIC-363011774, TIC363011774.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
