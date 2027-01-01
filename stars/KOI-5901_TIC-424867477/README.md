# KOI-5901.01: a statistically validated planet, 1.5 Earth radii, 61.6142 days (TIC 424867477)

> Updated on 2026-12-31: corrected which telescope recorded the dips.

I first published KOI-5901.01 on 2026-12-18 ([10.5281/zenodo.25386104](https://doi.org/10.5281/zenodo.25386104), December 2026). Here I measure it again with one program; it is not a new discovery. KOI-5901.01 is a statistically validated planet around KOI-5901 (KIC 11456256, TIC 424867477), 661 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS), Kepler and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| KOI-5901.01 | 61.61420 | 1.52 | 1.1 % | 0.62 % | 0.31 % | validated |

- KOI-5901.01: first published on 2026-12-18, [10.5281/zenodo.25386104](https://doi.org/10.5281/zenodo.25386104); measured again with the current program. Period 61.61197 days then, 61.61420 days now; radius 1.72 Earth radii then, 1.52 Earth radii now.

![Folded light and single transits of KOI-5901.01, period 61.61420 days](KOI-5901.01_transit.svg)

## Who found it

- In the lists I searched, KOI-5901.01 was first listed by Kepler project.

Earlier work was searched on 2026-12-18, before the first publication on 2026-12-18 ([10.5281/zenodo.25386104](https://doi.org/10.5281/zenodo.25386104)).

## Why it passes as a planet

- Kepler recorded 21 usable dips for KOI-5901.01 (period 61.61420 days). TESS could not show their recurrence.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in Kepler light, 2 of 1343 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.31 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- I checked KOI-5901.01 against Kepler instrumental noise using Burke et al. (2019). With their wider signal-strength scatter test, the 95th-percentile noise chance rises to 10 percent, above my 1 percent limit.
- Burke et al. (2019) built their Kepler noise sample on quiet G- and K-type dwarf stars (3900 to 6000 kelvin, log g above 3.8). This star is hotter (6297 kelvin), so that sample does not cover it directly.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [KOI-5901_TIC-424867477.json](KOI-5901_TIC-424867477.json).
- Public light-curve file list: [KOI-5901_TIC-424867477_light-curve-files.csv](KOI-5901_TIC-424867477_light-curve-files.csv).
- Folded light and transit tables: [KOI-5901.01_transit_folded_light.csv](KOI-5901.01_transit_folded_light.csv) (the numbers of the picture), [KOI-5901.01_folded-light.csv](KOI-5901.01_folded-light.csv), [KOI-5901.01_transits.csv](KOI-5901.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: KOI-5901, KIC 11456256, TIC 424867477, Gaia DR3 and DR4 2129804948434695296, 2MASS J19294352+4922068.
- Alternate spellings: KOI5901, KIC-11456256, KIC11456256, TIC-424867477, TIC424867477.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS, Kepler and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
