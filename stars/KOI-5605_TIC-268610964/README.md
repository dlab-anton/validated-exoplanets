# KOI-5605.01: a statistically validated planet, 2.6 Earth radii, 9.0116 days (TIC 268610964)

KOI-5605.01 is a statistically validated planet around KOI-5605 (KIC 9047416, TIC 268610964), 587 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5605.01 | 9.01165 | 2.63 | 2.3 % | 1.3 % | 1 % | validated |

![Folded light and single transits of KOI-5605.01, period 9.01165 days](KOI-5605.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5605.01 was first listed by the Kepler project (reported in 2015); newly validated here. Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 9 usable dips for KOI-5605.01 (period 9.01165 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.3 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-5605.01 a false-positive probability of 0.04 (limit 0.015) from the same 9 transits.

Most of their number (0.0331) is an eclipsing binary on or bound to the target star. They used a star radius of 1.12 (+0.40/-0.17) solar radii, whereas Gaia gives me 0.87 ± 0.04 solar radii (more than the two errors apart). Odd and even depths agree (0.3 sigma), and noise gives as strong a second dip in 15.4 percent of searches. Public TRICERATOPS alone gives 2.31 percent, and with Gaia companion limits 1.32 percent, still different from their number.

- KOI-5605.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.401`. ([source](record/finding_sources.json))
- KOI-5605.01, [Morton et al. (2016)](<https://zenodo.org/records/23751525>) (4 findings, one shown): chance of another cause 0.04, above my limit of 0.015. Reported uncertainty 0.005. ([source](record/finding_sources.json))
- KOI-5605.01, [False positive probabilities for Q1-Q17 DR24 KOIs (Morton+, 2016)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6>): chance of another cause 0.04, above my limit of 0.015. Reported uncertainty 0.005. ([source](record/finding_sources.json))
- What I measure for KOI-5605.01: chance of another cause 1.026%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-5605.01 — 1 more finding (1 work) could count against it: the chance of another cause. My own measurements answer it. 3 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5605_TIC-268610964.json](KOI-5605_TIC-268610964.json).
- Public light-curve file list: [KOI-5605_TIC-268610964_light-curve-files.csv](KOI-5605_TIC-268610964_light-curve-files.csv).
- Folded light and transit tables: [KOI-5605.01_transit_folded_light.csv](KOI-5605.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5605.01_folded-light.csv](KOI-5605.01_folded-light.csv), [KOI-5605.01_transits.csv](KOI-5605.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5605, KIC 9047416, TIC 268610964, Gaia DR3 and DR4 2079234010633492864, 2MASS J19564601+4520367.
- Alternate spellings: KOI5605, KIC-9047416, KIC9047416, TIC-268610964, TIC268610964.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
