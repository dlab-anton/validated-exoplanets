# EPIC 228834632.01: a statistically validated planet, 2.5 Earth radii, 11.7323 days (TIC 175371660)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

EPIC 228834632.01 is a statistically validated planet around EPIC 228834632 (TIC 175371660), 284 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 228834632.01 | 11.73233 | 2.54 | 3.8 % | 1.53 % | 0.76 % | validated |

![Folded light and single transits of EPIC 228834632.01, period 11.73233 days](EPIC-228834632.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 228834632.01 was first listed by Livingston et al. 2018.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- K2 recorded three usable dips 11.7323 days apart. TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.76 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (3.8 %); Gaia's limits on unseen companions bring it down.
- EPIC 228834632.01 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- Livingston et al. (2018a, K2 campaign 10) gave EPIC 228834632.01 a false-positive probability of 0.02 (limit 0.015) from the same 3 transits. In their unnormalised likelihood table, 99.9 percent of false-positive likelihood is a background eclipsing binary (70 percent at double period). My pixel test places the dip on target (share 1, 4 neighbours excluded), and odd and even depths agree (0.2 sigma). Public TRICERATOPS alone gives 0.0383; Gaia companion limits and Gaia epoch positions bring my probability to 0.00762, still different from theirs.
- EPIC 228834632.01, [Livingston et al. (2018)](https://zenodo.org/records/23751525): their test put the false-positive chance at 2.2 per cent, above the limit.
- EPIC 228834632.01, [Livingston et al. (2018)](https://ui.adsabs.harvard.edu/abs/2018AJ....156...78L): their test gives a 2 per cent false-positive chance, listing it only as a candidate.
- EPIC 228834632.01, [Kostov et al. (2019)](https://ui.adsabs.harvard.edu/abs/2019AJ....157..124K): their automated check calls the dip too weak.
- EPIC 228834632.01, [frantorres14/exoplanets-classification-nasa-space-apps-challenge](https://github.com/frantorres14/exoplanets-classification-nasa-space-apps-challenge): their classifier gives a false-positive chance of 34.6 per cent.
- What I measure for EPIC 228834632.01: false-positive probability 0.76 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.9 sigma (`fpp_01.json`). All rules hold, also those for the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-228834632_TIC-175371660.json](EPIC-228834632_TIC-175371660.json).
- Public light-curve file list: [EPIC-228834632_TIC-175371660_light-curve-files.csv](EPIC-228834632_TIC-175371660_light-curve-files.csv).
- Folded light and transit tables: [EPIC-228834632.01_transit_folded_light.csv](EPIC-228834632.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-228834632.01_folded-light.csv](EPIC-228834632.01_folded-light.csv), [EPIC-228834632.01_transits.csv](EPIC-228834632.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 228834632, TIC 175371660, Gaia DR3 and DR4 3679911353395607168, 2MASS J12361236-0520069, WISE J123612.37-052007.2.
- Alternate spellings: EPIC-228834632, EPIC228834632, TIC-175371660, TIC175371660.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
