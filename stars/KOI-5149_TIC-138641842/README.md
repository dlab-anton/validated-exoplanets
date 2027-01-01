# KOI-5149.01: a statistically validated planet, 3.4 Earth radii, 43.6819 days (TIC 138641842)

KOI-5149.01 is a statistically validated planet around KOI-5149 (KIC 5283728, TIC 138641842), 2527 parsecs away, tested with public data from Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5149.01 | 43.68193 | 3.39 | 0.26 % | 0.15 % | 0.16 % | validated |

![Folded light and single transits of KOI-5149.01, period 43.68193 days](KOI-5149.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5149.01 was first listed by the Kepler project (reported in 2015). Thompson et al. 2015 and Coughlin et al. 2016 detected the signal too.

A search of 53 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public Kepler light curves show 20 repeating dips of KOI-5149.01 every 43.68193 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent. All 25 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- One external automated catalogue flagged a signal here as doubtful without settling it.
- I checked KOI-5149.01 against Kepler instrumental noise using Burke et al. (2019). With their wider signal-strength scatter test, the 95th-percentile noise chance rises to 39 percent, above my 1 percent limit.

## What others doubted, and what I found

- Valizadegan et al. (July 2023, Kepler quarters 1 to 17) gave KOI-5149.01 an ExoMiner score of 0.127 (below the 0.5 limit), using the same Kepler light.

A classifier score is not a false-positive probability, and Kepler final vetting lists it as a candidate (score 0.999). My Kepler instrumental-noise test gives 0.33 percent (limit 1 percent). My test on false positives with such scores is still open.

- Morton et al. (May 2016, Kepler quarters 1 to 17) gave KOI-5149.01 a false-positive probability of 0.02 (limit 0.015) from the same 20 transits.

Most of their number (0.022, including 0.002 at double period) is a background eclipsing binary. My pixel test places the dip on target (share 0.996, 89 neighbours excluded), and odd and even depths agree (0.8 sigma). My false-positive probability is 0.16 percent, which still differs from theirs.

- KOI-5149.01, [Sicoli (2026)](<https://zenodo.org/records/20557165>) (2 findings, one shown): prediction `PREDICTED FALSE POSITIVE — score=0.349`. ([source](record/finding_sources.json))
- KOI-5149.01, [Zenodo record 23751525](<https://zenodo.org/records/23751525>): chance of another cause 0.02, above my limit of 0.015. Reported uncertainty 0.007. ([source](record/finding_sources.json))
- KOI-5149.01, [False positive probabilities for Q1-Q17 DR24 KOIs (Morton+, 2016)](<https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/822/86/table6>): chance of another cause 0.02, above my limit of 0.015. Reported uncertainty 0.007. ([source](record/finding_sources.json))
- KOI-5149.01, [False positive probabilities for all Kepler Objects of Interest: 1284 newly validated…](<https://ui.adsabs.harvard.edu/abs/2016ApJ...822...86M>) (2 findings, one shown): chance of another cause 0.02, above my limit of 0.015. Reported uncertainty 0.007. ([source](record/finding_sources.json))
- What I measure for KOI-5149.01: chance of another cause 0.1632%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. ([source](record/finding_sources.json))

KOI-5149.01 — 2 more findings (2 works) could count against it: the chance of another cause. My own measurements answer each one. 12 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5149_TIC-138641842.json](KOI-5149_TIC-138641842.json).
- Public light-curve file list: [KOI-5149_TIC-138641842_light-curve-files.csv](KOI-5149_TIC-138641842_light-curve-files.csv).
- Folded light and transit tables: [KOI-5149.01_transit_folded_light.csv](KOI-5149.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5149.01_folded-light.csv](KOI-5149.01_folded-light.csv), [KOI-5149.01_transits.csv](KOI-5149.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5149, KIC 5283728, TIC 138641842, Gaia DR3 and DR4 2076544399034579328, 2MASS J19370575+4027434.
- Alternate spellings: KOI5149, KIC-5283728, KIC5283728, TIC-138641842, TIC138641842.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
