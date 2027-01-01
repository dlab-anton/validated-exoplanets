# KOI-4037.01: a statistically validated planet, 2.6 Earth radii, 215.9555 days (TIC 185058067)

KOI-4037.01 is a statistically validated planet around KOI-4037 (KIC 8264402, TIC 185058067), 587 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4037.01 | 215.95550 | 2.61 | 2.7 % | 1.4 % | 0.76 % | validated |

![Folded light and single transits of KOI-4037.01, period 215.95550 days](KOI-4037.01_transit.svg)

## Who found it

- In the lists I searched, KOI-4037.01 was first listed by the Kepler project (reported in 2014); newly validated here. Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 46 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-31.

## Why it passes as a planet

- Kepler recorded 7 usable dips 215.9555 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.76 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.7 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6229 kelvin), so that sample does not cover it directly.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-4037.01 a false-positive probability of 0.2 (limit 0.015) from the same 7 transits.

Most of their number (0.104) is an eclipsing binary on or bound to the target star. They used a star radius of 1.68 (+0.65/-0.35) solar radii, whereas Gaia gives me 1.23 ± 0.06 solar radii (more than the two errors apart). Odd and even depths agree (0.1 sigma), and noise gives as strong a second dip in 57.9 percent of searches. Public TRICERATOPS alone gives 2.71 percent, and with Gaia companion limits 1.45 percent, still different from their number.

- KOI-4037.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.384`. ([source](record/finding_sources.json))
- KOI-4037.01, [Zenodo record 23751525](<https://zenodo.org/records/23751525>): chance of another cause 0.2, above my limit of 0.015. Reported uncertainty 0.01. ([source](record/finding_sources.json))
- KOI-4037.01, [False positive probabilities for Q1-Q17 DR24 KOIs (Morton+, 2016)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6>) (2 findings, one shown): chance of another cause 0.2, above my limit of 0.015. Reported uncertainty 0.01. ([source](record/finding_sources.json))
- KOI-4037.01, [Morton et al. (2016)](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>) (2 findings, one shown): chance of another cause 0.2, above my limit of 0.015. Reported uncertainty 0.01. ([source](record/finding_sources.json))
- KOI-4037.01, [False positive probabilities for all Kepler Objects of Interest: 1284 newly validated…](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>) (3 findings, one shown): chance of another cause 0.2, above my limit of 0.015. Reported uncertainty 0.01. ([source](record/finding_sources.json))
- What I measure for KOI-4037.01: chance of another cause 0.7577%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-4037.01 — 5 more findings (4 works) could count against it: the chance of another cause. My own measurements answer each one. 4 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4037_TIC-185058067.json](KOI-4037_TIC-185058067.json).
- Public light-curve file list: [KOI-4037_TIC-185058067_light-curve-files.csv](KOI-4037_TIC-185058067_light-curve-files.csv).
- Folded light and transit tables: [KOI-4037.01_transit_folded_light.csv](KOI-4037.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4037.01_folded-light.csv](KOI-4037.01_folded-light.csv), [KOI-4037.01_transits.csv](KOI-4037.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-4037, KIC 8264402, TIC 185058067, Gaia DR3 and DR4 2076065419976368896, 2MASS J20034696+4409529.
- Alternate spellings: KOI4037, KIC-8264402, KIC8264402, TIC-185058067, TIC185058067.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
