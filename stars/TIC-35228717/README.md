# TIC 35228717.01: a statistically validated planet, 2.6 Earth radii, 11.6759 days

TIC 35228717.01 is a statistically validated planet around TIC 35228717 (EPIC 251259969), 80 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 35228717.01 | 11.67590 | 2.55 | 1.6 % | 0.32 % | 0.22 % | validated |

![Folded light and single transits of TIC 35228717.01, period 11.67590 days](TIC-35228717.01_transit.svg)

## Who found it

- TIC 35228717.01 was also reported by Valizadegan et al. 2025, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro (community candidate) (by 2027-01-01, exact date unknown) and ExoFOP (date unknown). The order of the reports is unknown. eumemic/exoplanets on GitHub (2026) and the TESS mission's own signal search detected the signal too.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TIC 35228717.01 every 11.67590 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.22 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found


TIC 35228717.01 — 2 more findings (2 works) could count against it: the chance of another cause and the place of the dip. My own measurements answer each one. Chance of another cause 0.2175%, below my limit of 1.5%. Shift in the pixel image 2.051 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). 7 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-35228717.json](TIC-35228717.json).
- Public light-curve file list: [TIC-35228717_light-curve-files.csv](TIC-35228717_light-curve-files.csv).
- Folded light and transit tables: [TIC-35228717.01_transit_folded_light.csv](TIC-35228717.01_transit_folded_light.csv) (the numbers of the picture), [TIC-35228717.01_folded-light.csv](TIC-35228717.01_folded-light.csv), [TIC-35228717.01_transits.csv](TIC-35228717.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: TIC 35228717, EPIC 251259969, Gaia DR3 and DR4 593719962418796928, 2MASS J09115614+1156447, WISE J091155.98+115643.7.
- Alternate spellings: TIC-35228717, TIC35228717, EPIC-251259969, EPIC251259969.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
