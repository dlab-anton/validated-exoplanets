# KOI-5632.01: a statistically validated planet, 3.2 Earth radii, 264.4647 days (TIC 272366788)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

KOI-5632.01 is a statistically validated planet around KOI-5632 (KIC 9166700, TIC 272366788), 304 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5632.01 | 264.46474 | 3.24 | 0.38 % | 0.27 % | 0.26 % | validated |

![Folded light and single transits of KOI-5632.01, period 264.46474 days](KOI-5632.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5632.01 was first listed by Kepler project.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 5 usable dips for KOI-5632.01 (period 264.46474 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.26 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6498 kelvin), so that sample does not cover it directly.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-5632.01 a false-positive probability of 0.03 (limit 0.015) from the same 5 transits. All of their number (parts summing to 0.032) is an eclipsing binary on or bound to the target star. They used a star radius of 1.82 (+0.63/-0.36) solar radii, whereas Gaia gives me 1.30 ± 0.06 solar radii (more than the two errors apart). Odd and even depths agree (1.8 sigma), and noise gives as strong a second dip in 79.9 percent of searches. Public TRICERATOPS alone gives 0.38 percent, and with Gaia companion limits 0.27 percent, still different from their number.
- KOI-5632.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165), [Virtual Lab: Eksoplanet](https://zenodo.org/records/25200670): the score for a planet is low or unsure.
- KOI-5632.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-5632.01, [Mullally et al. (2015)](https://ui.adsabs.harvard.edu/abs/2015ApJS..217...31M): the dip is pointed, as a grazing pair of stars would make it.
- What I measure for KOI-5632.01: false-positive probability 0.26 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 24.7 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5632_TIC-272366788.json](KOI-5632_TIC-272366788.json).
- Public light-curve file list: [KOI-5632_TIC-272366788_light-curve-files.csv](KOI-5632_TIC-272366788_light-curve-files.csv).
- Folded light and transit tables: [KOI-5632.01_transit_folded_light.csv](KOI-5632.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5632.01_folded-light.csv](KOI-5632.01_folded-light.csv), [KOI-5632.01_transits.csv](KOI-5632.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5632, KIC 9166700, TIC 272366788, Gaia DR3 and DR4 2080175085205622656, 2MASS J19452114+4532424.
- Alternate spellings: KOI5632, KIC-9166700, KIC9166700, TIC-272366788, TIC272366788.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
