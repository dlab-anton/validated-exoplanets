# KOI-4551: 2 statistically validated planets, .01 (14.7186 days), .91 (3.0394 days) (TIC 27396862)

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2027-01-02: corrected who first listed the signal.

KOI-4551 (KIC 11769689, TIC 27396862), 1644 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4551.01 | 14.71856 | 2.04 | 0.7 % | 0.44 % | 0.45 % | validated |
| KOI-4551.91 | 3.03937 | 1.33 | 1.1 % | 0.74 % | 0.66 % | validated |

![Folded light and single transits of KOI-4551.01, period 14.71856 days](KOI-4551.01_transit.svg)

![Folded light and single transits of KOI-4551.91, period 3.03937 days](KOI-4551.91_transit.svg)

## Who found it

- In the lists I searched, KOI-4551.01 was first listed by Kepler project.
- In the lists I searched, KOI-4551.91 was first listed by Zenodo record 25482932 on 2026-12-21 (UTC); newly validated here.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Kepler recorded 71 usable dips for KOI-4551.01 (period 14.71856 days). TESS could not show their recurrence. Kepler recorded 384 usable dips for KOI-4551.91 (period 3.03937 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images rule out most nearby stars as the source of the dips: 46 of 64 for .91. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.45 percent and 0.66 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- KOI-4551.01, [A synthetic classifier of Kepler candidates](https://zenodo.org/records/20557165): the score for a planet is low or unsure.
- KOI-4551.01, [A calibrated regression on Kepler candidates](https://zenodo.org/records/25624622): the score for a planet lies in its uncertain range.
- KOI-4551.01, [Morton et al. (2016)](https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M): they give a false-positive probability of 0.2 percent and keep it a candidate.
- What I measure for KOI-4551.01: false-positive probability 0.45 percent, nearby false-positive probability 0 percent, on-target probability 0.9974, signal-to-noise 9.2 sigma (`fpp_01.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4551_TIC-27396862.json](KOI-4551_TIC-27396862.json).
- Public light-curve file list: [KOI-4551_TIC-27396862_light-curve-files.csv](KOI-4551_TIC-27396862_light-curve-files.csv).
- Folded light and transit tables: [KOI-4551.01_transit_folded_light.csv](KOI-4551.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4551.01_folded-light.csv](KOI-4551.01_folded-light.csv), [KOI-4551.01_transits.csv](KOI-4551.01_transits.csv), [KOI-4551.91_transit_folded_light.csv](KOI-4551.91_transit_folded_light.csv) (the numbers of the picture), [KOI-4551.91_folded-light.csv](KOI-4551.91_folded-light.csv), [KOI-4551.91_transits.csv](KOI-4551.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ce31ddf8fef5/src/astronomy/again.py) (`python3 ../../programs/ce31ddf8fef5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ce31ddf8fef5/src/astronomy/twice.py --odds .` (or [twice](../../programs/ce31ddf8fef5/tools/twice)).
- Star identifiers: KOI-4551, KIC 11769689, TIC 27396862, Gaia DR3 and DR4 2135137335013008000, 2MASS J19402207+4956242.
- Alternate spellings: KOI4551, KIC-11769689, KIC11769689, TIC-27396862, TIC27396862.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
