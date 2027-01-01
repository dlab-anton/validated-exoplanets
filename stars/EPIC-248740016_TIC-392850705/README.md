# EPIC 248740016.01: a statistically validated planet, 2.4 Earth radii, 14.3935 days (TIC 392850705)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

EPIC 248740016.01 is a statistically validated planet around EPIC 248740016 (TIC 392850705), 187 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 248740016.01 | 14.39351 | 2.39 | 2.5 % | 0.82 % | 0.44 % | validated |

![Folded light and single transits of EPIC 248740016.01, period 14.39351 days](EPIC-248740016.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 248740016.01 was first listed by Dattilo et al. 2019.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded 5 usable dips for EPIC 248740016.01 (period 14.39351 days). TESS could not show their recurrence. One more dip of EPIC 248740016.01, on barycentric Julian day 2457953.40, reads 68 ± 120 parts per million where the others give 711. Something else may overlap it, or the dip may be missing. I do not count it as usable.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.44 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- EPIC 248740016.01, [Scaling K2. V. Statistical Validation of 60 (2022)](https://doi.org/10.3847/1538-3881/ac5c4c): the false-alarm chance exceeded their limit, likely because the star’s spin and pulsations distorted the signal.
- EPIC 248740016.01, [Scaling K2. V. Statistical Validation of 60 (2022)](https://doi.org/10.3847/1538-3881/ac5c4c): they put the chance of a false alarm at 3.6 per cent.
- EPIC 248740016.01, [Scaling K2. V. Statistical Validation of 60 (2022)](https://doi.org/10.3847/1538-3881/ac5c4c): their odds of a false alarm came out at 64 per cent.
- EPIC 248740016.01, [ogienet/marion-survey](https://github.com/ogienet/marion-survey): their dip depths differed by about 2.35 times the measurement uncertainty.
- EPIC 248740016.01, [A 15.5-day transit candidate in K2 Campaign](https://zenodo.org/records/25771084): their automated search flagged the shape of the dip.
- What I measure for EPIC 248740016.01: false-positive probability 0.44 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.5 sigma (`fpp_01.json`). All rules hold, also those for the source of the light, the strength of the signal, the odds and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-248740016_TIC-392850705.json](EPIC-248740016_TIC-392850705.json).
- Public light-curve file list: [EPIC-248740016_TIC-392850705_light-curve-files.csv](EPIC-248740016_TIC-392850705_light-curve-files.csv).
- Folded light and transit tables: [EPIC-248740016.01_transit_folded_light.csv](EPIC-248740016.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-248740016.01_folded-light.csv](EPIC-248740016.01_folded-light.csv), [EPIC-248740016.01_transits.csv](EPIC-248740016.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 248740016, TIC 392850705, Gaia DR3 and DR4 3869833394179651584, 2MASS J10363156+0914298, WISE J103631.55+091429.6.
- Alternate spellings: EPIC-248740016, EPIC248740016, TIC-392850705, TIC392850705.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
