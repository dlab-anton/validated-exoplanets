# KOI-4773: 2 statistically validated planets, .01 (8.8494 days), .02 (11.1437 days) (TIC 272717129)

KOI-4773 (KIC 7906892, TIC 272717129), 1162 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-4773.01 | 8.84937 | 1.35 | 0.16 % | 0.099 % | 0.07 % | validated |
| KOI-4773.02 | 11.14371 | 1.39 | 0.28 % | 0.14 % | 0.11 % | validated |

![Folded light and single transits of KOI-4773.01, period 8.84937 days](KOI-4773.01_transit.svg)

![Folded light and single transits of KOI-4773.02, period 11.14371 days](KOI-4773.02_transit.svg)

## Who found it

- KOI-4773.01 was reported earlier by Petigura et al. 2013 and Kepler project (by 2014, exact date unknown). The order of the reports is unknown. Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.
- In the lists I searched, KOI-4773.02 was first listed by the Kepler project (reported in 2020); newly validated here.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Kepler recorded 132 usable dips for KOI-4773.01 (period 8.84937 days). TESS could not show their recurrence. Kepler recorded 100 usable dips for KOI-4773.02 (period 11.14371 days). TESS could not show their recurrence.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.07 percent and 0.11 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6255 kelvin), so that sample does not cover it directly.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-4773.01 a false-positive probability of 0.03 (limit 0.015) from the same 132 transits.

Most of their number (0.02) is their boxy part, an artificial test for dips with steeper sides than their simulated planets have, not an eclipsing binary. All their eclipsing-binary parts sum to 1.2e-05. My radius ratio (0.00599) and impact parameter (0.19) make ingress 0.62 percent of the transit, as a small planet near the middle of the star does. The signal is 9.2 times the noise, outside the Kepler instrumental-noise region (period 8.85 days); my probability (0.07 percent) still differs from theirs.

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-4773.02 an ExoMiner score of 0.102 (below the 0.5 limit), using the same Kepler light.

A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.989). This signal lies outside the Kepler instrumental-noise region (period 11.14 days, at most 12 days). My test on false positives with such scores is still open.

- KOI-4773.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.375`. ([source](record/finding_sources.json))
- KOI-4773.01, [Zenodo record 23751525](<https://zenodo.org/records/23751525>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.002. ([source](record/finding_sources.json))
- KOI-4773.01, [False positive probabilities for Q1-Q17 DR24 KOIs (Morton+, 2016)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.002. ([source](record/finding_sources.json))
- KOI-4773.01, [Morton et al. (2016)](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.002. ([source](record/finding_sources.json))
- KOI-4773.01, [False positive probabilities for all Kepler Objects of Interest: 1284 newly validated…](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.002. ([source](record/finding_sources.json))
- What I measure for KOI-4773.01: chance of another cause 0.07009%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-4773.01 — 19 more findings (14 works) could count against it: the chance of another cause and the place of the dip. My own measurements answer each one. Shift in the pixel image not measured. Chance the dip is on this star 0.9978, above the threshold for a clear location (about 0.9933). 18 more list it or say less than my own data. ([record](record/doubts.json))
- KOI-4773.02, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.409`. ([source](record/finding_sources.json))
- What I measure for KOI-4773.02: chance of another cause 0.1065%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-4773.02 — 8 more findings (5 works) could count against it: the chance of another cause. My own measurements answer each one. 20 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-4773_TIC-272717129.json](KOI-4773_TIC-272717129.json).
- Public light-curve file list: [KOI-4773_TIC-272717129_light-curve-files.csv](KOI-4773_TIC-272717129_light-curve-files.csv).
- Folded light and transit tables: [KOI-4773.01_transit_folded_light.csv](KOI-4773.01_transit_folded_light.csv) (the numbers of the picture), [KOI-4773.01_folded-light.csv](KOI-4773.01_folded-light.csv), [KOI-4773.01_transits.csv](KOI-4773.01_transits.csv), [KOI-4773.02_transit_folded_light.csv](KOI-4773.02_transit_folded_light.csv) (the numbers of the picture), [KOI-4773.02_folded-light.csv](KOI-4773.02_folded-light.csv), [KOI-4773.02_transits.csv](KOI-4773.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-4773, KIC 7906892, TIC 272717129, Gaia DR3 and DR4 2078802624118064512, 2MASS J19472237+4341507.
- Alternate spellings: KOI4773, KIC-7906892, KIC7906892, TIC-272717129, TIC272717129.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
