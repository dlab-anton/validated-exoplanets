# TIC 52811061.01: a statistically validated planet, 2.5 Earth radii, 12.7790 days

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 52811061.01 is a statistically validated planet around TIC 52811061, 144 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 52811061.01 | 12.77899 | 2.51 | 5.2 % | 1.2 % | 0.72 % | validated |

![Folded light and single transits of TIC 52811061.01, period 12.77899 days](TIC-52811061.01_transit.svg)

## Who found it

- In the lists I searched, TIC 52811061.01 was first listed by Lafarga and co-authors in Zenodo record 19661443, posted on 2026-04-20. On 2026-08-27, the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro, from the same group, listed it again.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 3 earlier works for this signal, notably [Lafarga et al. 2026 (zenodo:19661442)](https://zenodo.org/records/19661443), and found no prior validation.

## Why it passes as a planet

- Public TESS light curves show 8 repeating dips of TIC 52811061.01 every 12.77899 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.72 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.2 % and 1.8 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TIC 52811061.01, [arXiv:2603.22597](https://zenodo.org/records/19661443) (2026-04-21) noted: a chance of only 0.60 that the dip lies on this star. I measure on-target probability 1.0000, nearby false-positive probability 0 (`planet_01.json; fpp_01.json; blind_apertures_pixels.json`). This answers it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-52811061.json](TIC-52811061.json).
- Public light-curve file list: [TIC-52811061_light-curve-files.csv](TIC-52811061_light-curve-files.csv).
- Folded light and transit tables: [TIC-52811061.01_transit_folded_light.csv](TIC-52811061.01_transit_folded_light.csv) (the numbers of the picture), [TIC-52811061.01_folded-light.csv](TIC-52811061.01_folded-light.csv), [TIC-52811061.01_transits.csv](TIC-52811061.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 52811061, Gaia DR3 and DR4 5608395233152838528, 2MASS J06472221-3029058, WISE J064722.22-302905.8, TYC 7088-01683-1.
- Alternate spellings: TIC-52811061, TIC52811061.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
