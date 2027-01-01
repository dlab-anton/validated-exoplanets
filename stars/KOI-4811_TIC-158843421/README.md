# KOI-4811.01: a statistically validated planet, 2.5 Earth radii, 21.7420 days (TIC 158843421)

KOI-4811.01 is a statistically validated planet around KOI-4811 (KIC 8811490, TIC 158843421), 1186 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4811.01 | 21.74198 | 2.48 | 0.59 % | 0.069 % | 0.31 % | validated |

![Folded light and single transits of KOI-4811.01, period 21.74198 days](KOI-4811.01_transit.svg)

## Who found it

- In the lists I searched, KOI-4811.01 was first listed by the Kepler project (reported in 2014); newly validated here. Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 46 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Kepler recorded 36 usable dips for KOI-4811.01 (period 21.74198 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.31 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (0.47 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- I checked KOI-4811.01 against Kepler instrumental noise using Burke et al. (2019). With their wider signal-strength scatter test, the 95th-percentile noise chance rises to 9.1 percent, above my 1 percent limit.

## What others doubted, and what I found

- KOI-4811.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.375`. ([source](record/finding_sources.json))
- What I measure for KOI-4811.01: chance of another cause 0.3135%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-4811.01 — 5 more findings (4 works) could count against it: the chance of another cause. My own measurements answer each one. 12 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4811_TIC-158843421.json](KOI-4811_TIC-158843421.json).
- Public light-curve file list: [KOI-4811_TIC-158843421_light-curve-files.csv](KOI-4811_TIC-158843421_light-curve-files.csv).
- Folded light and transit tables: [KOI-4811.01_transit_folded_light.csv](KOI-4811.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4811.01_folded-light.csv](KOI-4811.01_folded-light.csv), [KOI-4811.01_transits.csv](KOI-4811.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-4811, KIC 8811490, TIC 158843421, Gaia DR3 and DR4 2127167116961134976, 2MASS J19152581+4505516.
- Alternate spellings: KOI4811, KIC-8811490, KIC8811490, TIC-158843421, TIC158843421.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
