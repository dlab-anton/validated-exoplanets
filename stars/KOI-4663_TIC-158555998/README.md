# KOI-4663.01: a statistically validated planet, 1.2 Earth radii, 5.6568 days (TIC 158555998)

KOI-4663.01 is a statistically validated planet around KOI-4663 (KIC 7515336, TIC 158555998), 705 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4663.01 | 5.65684 | 1.16 | 2.5 % | 1.4 % | 0.93 % | validated |

![Folded light and single transits of KOI-4663.01, period 5.65684 days](KOI-4663.01_transit.svg)

## Who found it

- In the lists I searched, KOI-4663.01 was first listed by the Kepler project (reported in 2014). Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Kepler recorded 194 usable dips for KOI-4663.01 (period 5.65684 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.93 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.5 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-4663.01 a false-positive probability of 0.1 (limit 0.015) from the same 194 transits.

Most of their number (0.11, including 0.1 at double period) is a background eclipsing binary. My pixel test places the dip on target (share 0.9996, 31 neighbours excluded), and odd and even depths agree (0.1 sigma). Public TRICERATOPS alone gives 0.0253; Gaia companion limits bring my probability to 0.00932, still different from theirs.

- KOI-4663.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.604`. ([source](record/finding_sources.json))
- KOI-4663.01, [Morton et al. (2016)](<https://zenodo.org/records/23751525>) (3 findings, one shown): chance of another cause 0.1, above my limit of 0.015. Reported uncertainty 0.04. ([source](record/finding_sources.json))
- KOI-4663.01, [False positive probabilities for Q1-Q17 DR24 KOIs (Morton+, 2016)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6>): chance of another cause 0.1, above my limit of 0.015. Reported uncertainty 0.04. ([source](record/finding_sources.json))
- What I measure for KOI-4663.01: chance of another cause 0.9322%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-4663.01 — 2 more findings (1 work) could count against it: the chance of another cause. My own measurements answer each one. 2 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4663_TIC-158555998.json](KOI-4663_TIC-158555998.json).
- Public light-curve file list: [KOI-4663_TIC-158555998_light-curve-files.csv](KOI-4663_TIC-158555998_light-curve-files.csv).
- Folded light and transit tables: [KOI-4663.01_transit_folded_light.csv](KOI-4663.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4663.01_folded-light.csv](KOI-4663.01_folded-light.csv), [KOI-4663.01_transits.csv](KOI-4663.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-4663, KIC 7515336, TIC 158555998, Gaia DR3 and DR4 2102612136095418240, 2MASS J19104093+4311500.
- Alternate spellings: KOI4663, KIC-7515336, KIC7515336, TIC-158555998, TIC158555998.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
