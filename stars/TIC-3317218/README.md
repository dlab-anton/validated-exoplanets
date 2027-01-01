# TIC 3317218.01: a statistically validated planet, 2.4 Earth radii, 2.7748 days

TIC 3317218.01 is a statistically validated planet around TIC 3317218, 163 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 3317218.01 | 2.77477 | 2.43 | 0.19 % | 0.032 % | 0.017 % | validated |

![Folded light and single transits of TIC 3317218.01, period 2.77477 days](TIC-3317218.01_transit.svg)

## Who found it

- In the lists I searched, TIC 3317218.01 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user bryant on 2025-11-07.

A search of 49 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28. AI readers also checked 5 earlier works for this signal, notably Bryant & Van Eylen 2025, [Dutta & Chaturvedi 2026](https://doi.org/10.1051/0004-6361/202659648), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 65 repeating dips of TIC 3317218.01 every 2.77477 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.017 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Dutta & Chaturvedi (2026, doi:10.1051/0004-6361/202659648, Appendix B) found a chance of 0.045 +/- 0.00015 from sectors 43 and 44 and did not validate it; this result uses 9 sectors.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-3317218.json](TIC-3317218.json).
- Public light-curve file list: [TIC-3317218_light-curve-files.csv](TIC-3317218_light-curve-files.csv).
- Folded light and transit tables: [TIC-3317218.01_transit_folded_light.csv](TIC-3317218.01_transit_folded_light.csv) (the numbers of the picture), [TIC-3317218.01_folded-light.csv](TIC-3317218.01_folded-light.csv), [TIC-3317218.01_transits.csv](TIC-3317218.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 3317218, Gaia DR3 and DR4 182602600474269312, 2MASS J05300648+3421358, WISE J053006.53+342135.8, TYC 2411-02259-1.
- Alternate spellings: TIC-3317218, TIC3317218.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
