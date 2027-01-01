# EPIC 201512465.01: a statistically validated planet, 2.8 Earth radii, 2.3330 days (TIC 380543172)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2026-12-31: corrected who listed the signal first.

EPIC 201512465.01 is a statistically validated planet around EPIC 201512465 (TIC 380543172), 163 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 201512465.01 | 2.33303 | 2.77 | 1.3 % | 1.2 % | 1.1 % | validated |

![Folded light and single transits of EPIC 201512465.01, period 2.33303 days](EPIC-201512465.01_transit.svg)

## Who found it

- In the lists I searched, EPIC 201512465.01 was first listed by Vanderburg et al. 2016.

A search of 51 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- K2 recorded 27 usable dips for EPIC 201512465.01 (period 2.33303 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- Crossfield et al. (September 2016, K2 first year) gave EPIC 201512465.01 a false-positive probability of 0.23 (limit 0.015) from the same 27 transits. In their unnormalised likelihood table, 88 percent of false-positive likelihood is a background eclipsing binary (72 percent at double period). My pixel test places the dip on target (share 1, 2 neighbours excluded), and odd and even depths agree (0.7 sigma). My false-positive probability is 1.08 percent, which still differs from theirs.
- EPIC 201512465.01, [Observers on ExoFOP](https://exofop.ipac.caltech.edu/k2/edit_target.php?id=201512465): a star 101 arcseconds away seemed to lose a fifth of its light.
- What I measure for EPIC 201512465.01: false-positive probability 1.1 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 18.0 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-201512465_TIC-380543172.json](EPIC-201512465_TIC-380543172.json).
- Public light-curve file list: [EPIC-201512465_TIC-380543172_light-curve-files.csv](EPIC-201512465_TIC-380543172_light-curve-files.csv).
- Folded light and transit tables: [EPIC-201512465.01_transit_folded_light.csv](EPIC-201512465.01_transit_folded_light.csv) (the numbers of the picture), [EPIC-201512465.01_folded-light.csv](EPIC-201512465.01_folded-light.csv), [EPIC-201512465.01_transits.csv](EPIC-201512465.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: EPIC 201512465, TIC 380543172, Gaia DR3 and DR4 3799072536667645440, 2MASS J11341510+0042502, WISE J113415.03+004249.9.
- Alternate spellings: EPIC-201512465, EPIC201512465, TIC-380543172, TIC380543172.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
