# KOI-7905.01: a statistically validated planet, 0.9 Earth radii, 7.4753 days (TIC 272491864)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

KOI-7905.01 is a statistically validated planet around KOI-7905 (KIC 8702537, TIC 272491864), 656 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-7905.01 | 7.47529 | 0.92 | 0.37 % | 0.19 % | 0.16 % | validated |

![Folded light and single transits of KOI-7905.01, period 7.47529 days](KOI-7905.01_transit.svg)

## Who found it

- In the lists I searched, KOI-7905.01 was first listed by Kepler project.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 169 usable dips for KOI-7905.01 (period 7.47529 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, KOI-7905.01 still has a false-positive probability of 0.15 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-7905.01 an ExoMiner score of 0.0399 (below the 0.5 limit), using the same Kepler light. A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.924). This signal lies outside the Kepler instrumental-noise region (period 7.48 days, at most 12 days). My test on false positives with such scores is still open.
- KOI-7905.01, [The Kepler project's own table](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html): the dimming lies 1.83 arcseconds from the steady light centre.
- KOI-7905.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165), [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- KOI-7905.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- What I measure for KOI-7905.01: false-positive probability 0.16 percent, nearby false-positive probability 0 percent, on-target probability 0.9935, signal-to-noise 8.0 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-7905_TIC-272491864.json](KOI-7905_TIC-272491864.json).
- Public light-curve file list: [KOI-7905_TIC-272491864_light-curve-files.csv](KOI-7905_TIC-272491864_light-curve-files.csv).
- Folded light and transit tables: [KOI-7905.01_transit_folded_light.csv](KOI-7905.01_transit_folded_light.csv) (the numbers of the picture), [KOI-7905.01_folded-light.csv](KOI-7905.01_folded-light.csv), [KOI-7905.01_transits.csv](KOI-7905.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-7905, KIC 8702537, TIC 272491864, Gaia DR3 and DR4 2079731436563423104, 2MASS J19461145+4453529.
- Alternate spellings: KOI7905, KIC-8702537, KIC8702537, TIC-272491864, TIC272491864.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
