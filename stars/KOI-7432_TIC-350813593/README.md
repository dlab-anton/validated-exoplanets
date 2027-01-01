# KOI-7432.01: a statistically validated planet, 2.3 Earth radii, 13.1538 days (TIC 350813593)

KOI-7432.01 is a statistically validated planet around KOI-7432 (KIC 11286311, TIC 350813593), 1887 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-7432.01 | 13.15382 | 2.29 | 0.021 % | 0.016 % | 0.013 % | validated |

![Folded light and single transits of KOI-7432.01, period 13.15382 days](KOI-7432.01_transit.svg)

## Who found it

- In the lists I searched, KOI-7432.01 was first listed by the Kepler project (reported in 2016); newly validated here. Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 53 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 75 usable dips for KOI-7432.01 (period 13.15382 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.013 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- I checked KOI-7432.01 against Kepler instrumental noise using Burke et al. (2019). With their wider signal-strength scatter test, the 95th-percentile noise chance rises to 8.9 percent, above my 1 percent limit.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star has lower surface gravity (log g 3.79), so that sample does not cover it directly.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-7432.01 an ExoMiner score of 0.303 (below the 0.5 limit), using the same Kepler light.

A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.635). My Kepler instrumental-noise test gives 0.0041 percent (limit 1 percent). My test on false positives with such scores is still open.

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-7432.01 a false-positive probability of 0.7 (limit 0.015) from the same 75 transits.

Their main part (0.62, long) is an artificial test for transits longer than their simulated planets have around that star. They used 0.79 ± 0.05 solar radii; Gaia gives me 2.24 ± 0.13, and my rule "the length of the transit fits this star" holds. My false-positive probability is 0.013 percent, which still differs from theirs.

- KOI-7432.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.370`. ([source](record/finding_sources.json))
- KOI-7432.01, [Zenodo record 23751525](<https://zenodo.org/records/23751525>): chance of another cause 0.7, above my limit of 0.015. Reported uncertainty 0.08. ([source](record/finding_sources.json))
- KOI-7432.01, [False positive probabilities for Q1-Q17 DR24 KOIs (Morton+, 2016)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6>): chance of another cause 0.7, above my limit of 0.015. Reported uncertainty 0.08. ([source](record/finding_sources.json))
- KOI-7432.01, [Morton et al. (2016)](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>): chance of another cause 0.7, above my limit of 0.015. Reported uncertainty 0.08. ([source](record/finding_sources.json))
- KOI-7432.01, [False positive probabilities for all Kepler Objects of Interest: 1284 newly validated…](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>): chance of another cause 0.7, above my limit of 0.015. Reported uncertainty 0.08. ([source](record/finding_sources.json))
- What I measure for KOI-7432.01: chance of another cause 0.01306%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-7432.01 — I found 6 other entries. None raises a further objection. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-7432_TIC-350813593.json](KOI-7432_TIC-350813593.json).
- Public light-curve file list: [KOI-7432_TIC-350813593_light-curve-files.csv](KOI-7432_TIC-350813593_light-curve-files.csv).
- Folded light and transit tables: [KOI-7432.01_transit_folded_light.csv](KOI-7432.01_transit_folded_light.csv) (the numbers of the picture), [KOI-7432.01_folded-light.csv](KOI-7432.01_folded-light.csv), [KOI-7432.01_transits.csv](KOI-7432.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-7432, KIC 11286311, TIC 350813593, Gaia DR3 and DR4 2131952054124268928, 2MASS J19023283+4900328.
- Alternate spellings: KOI7432, KIC-11286311, KIC11286311, TIC-350813593, TIC350813593.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
