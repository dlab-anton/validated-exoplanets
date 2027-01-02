# KOI-7506.01: a statistically validated planet, 2.4 Earth radii, 11.8431 days (TIC 26885539)

KOI-7506.01 is a statistically validated planet around KOI-7506 (KIC 12016243, TIC 26885539), 1961 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-7506.01 | 11.84312 | 2.45 | 0.42 % | 0.27 % | 0.17 % | validated |

![Folded light and single transits of KOI-7506.01, period 11.84312 days](KOI-7506.01_transit.svg)

## Who found it

- In the lists I searched, KOI-7506.01 was first listed by the Kepler project (reported in 2016); newly validated here. Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 52 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Kepler recorded 51 usable dips for KOI-7506.01 (period 11.84312 days). TESS could not show their recurrence. Dip 96 of KOI-7506.01 is spoiled and does not count as usable.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images rule out 27 of 34 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.17 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, KOI-7506.01 still has a false-positive probability of 0.18 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One list names a star 2.57 arcsec away, 5.6 mag fainter in F146 ([source](https://github.com/macrogrants/skydex/blob/d02e3552e337/findings/code/roman-wfi-kepler-exoplanet-neighbors/verified_neighbors_final_vetted.csv)). I added it to the odds as a possible source. The measured place of the lost light argues against it (relative weight 0.016).

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-7506.01 an ExoMiner score of 0.0188 (below the 0.5 limit), using the same Kepler light.

A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 1.000). This signal lies outside the Kepler instrumental-noise region (period 11.84 days, at most 12 days). My test on false positives with such scores is still open.

- KOI-7506.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>) (2 findings, one shown): classification `ambiguous`. Prediction `AMBIGUOUS — score=0.457`. ([source](record/finding_sources.json))
- KOI-7506.01, [Robo-AO Kepler survey. IV. The effect of nearby stars on 3857 planetary…](<https://ui.adsabs.harvard.edu/abs/2018AJ....155..161Z>): “These observations reveal previously unknown nearby stars blended with the planetary candidate host star which alter the derived planetary radii or may be the source of an astrophysical false positive transit signal.” (10.3847/1538-3881/aab042). ([source](record/finding_sources.json))
- What I measure for KOI-7506.01: chance of another cause 0.1658%, below my limit of 1.5%. Chance of a nearby source 0.007491%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-7506.01 — 12 more findings (8 works) could count against it: the chance of another cause and neighbouring stars. My own measurements answer each one. 8 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-7506_TIC-26885539.json](KOI-7506_TIC-26885539.json).
- Public light-curve file list: [KOI-7506_TIC-26885539_light-curve-files.csv](KOI-7506_TIC-26885539_light-curve-files.csv).
- Folded light and transit tables: [KOI-7506.01_transit_folded_light.csv](KOI-7506.01_transit_folded_light.csv) (the numbers of the picture), [KOI-7506.01_folded-light.csv](KOI-7506.01_folded-light.csv), [KOI-7506.01_transits.csv](KOI-7506.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: KOI-7506, KIC 12016243, TIC 26885539, Gaia DR3 and DR4 2135881365085825664, 2MASS J19335894+5028503.
- Alternate spellings: KOI7506, KIC-12016243, KIC12016243, TIC-26885539, TIC26885539.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
