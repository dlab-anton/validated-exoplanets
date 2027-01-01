# KOI-5895.01: a statistically validated planet, 2.4 Earth radii, 11.8303 days (TIC 27084151)

KOI-5895.01 is a statistically validated planet around KOI-5895 (KIC 11407847, TIC 27084151), 2151 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5895.01 | 11.83033 | 2.44 | 0.038 % | 0.026 % | 0.025 % | validated |

![Folded light and single transits of KOI-5895.01, period 11.83033 days](KOI-5895.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5895.01 was first listed by the Kepler project (reported in 2015); newly validated here. Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 104 usable dips for KOI-5895.01 (period 11.83033 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.025 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-5895.01 a false-positive probability of 0.03 (limit 0.015) from the same 104 transits.

Their main part (0.023, long) is an artificial test for transits longer than their simulated planets have around that star. They used 0.81 (+0.06/-0.05) solar radii; Gaia gives me 2.09 ± 0.13, and my rule "the length of the transit fits this star" holds. My false-positive probability is 0.025 percent, which still differs from theirs.

- KOI-5895.01, [False positive probabilities for Q1-Q17 DR24 KOIs (Morton+, 2016)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.005. ([source](record/finding_sources.json))
- KOI-5895.01, [Morton et al. (2016)](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.005. ([source](record/finding_sources.json))
- KOI-5895.01, [False positive probabilities for all Kepler Objects of Interest: 1284 newly validated…](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.005. ([source](record/finding_sources.json))
- KOI-5895.01, [Zenodo record 23751525](<https://zenodo.org/records/23751525>): chance of another cause 0.03, above my limit of 0.015. Reported uncertainty 0.005. ([source](record/finding_sources.json))
- KOI-5895.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.354`. ([source](record/finding_sources.json))
- What I measure for KOI-5895.01: chance of another cause 0.02475%, below my limit of 1.5%. Chance of a nearby source 0.001344%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-5895.01 — 17 more findings (8 works) could count against it: the chance of another cause and neighbouring stars. My own measurements answer each one. 4 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5895_TIC-27084151.json](KOI-5895_TIC-27084151.json).
- Public light-curve file list: [KOI-5895_TIC-27084151_light-curve-files.csv](KOI-5895_TIC-27084151_light-curve-files.csv).
- Folded light and transit tables: [KOI-5895.01_transit_folded_light.csv](KOI-5895.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5895.01_folded-light.csv](KOI-5895.01_folded-light.csv), [KOI-5895.01_transits.csv](KOI-5895.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5895, KIC 11407847, TIC 27084151, Gaia DR3 and DR4 2135007528219858816, 2MASS J19371219+4914251.
- Alternate spellings: KOI5895, KIC-11407847, KIC11407847, TIC-27084151, TIC27084151.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
