# TIC 54752743.91: a statistically validated planet, 2.5 Earth radii, 13.3006 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 54752743.91 is a statistically validated planet around TIC 54752743, 105 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 54752743.91 | 13.30058 | 2.46 | 1.9 % | 0.42 % | 0.23 % | validated |

![Folded light and single transits of TIC 54752743.91, period 13.30058 days](TIC-54752743.91_transit.svg)

## Who found it

- In the lists I searched, TIC 54752743.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by AClaybrook/tess-planet-candidates on GitHub on 2026-12-02.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 4 repeating dips of TIC 54752743.91 every 13.30058 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.23 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 9.9 percent, so TIC 54752743.91 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.9 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-54752743.json](TIC-54752743.json).
- Public light-curve file list: [TIC-54752743_light-curve-files.csv](TIC-54752743_light-curve-files.csv).
- Folded light and transit tables: [TIC-54752743.91_transit_folded_light.csv](TIC-54752743.91_transit_folded_light.csv) (the numbers of the picture), [TIC-54752743.91_folded-light.csv](TIC-54752743.91_folded-light.csv), [TIC-54752743.91_transits.csv](TIC-54752743.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 54752743, Gaia DR3 and DR4 6013697144962889600, 2MASS J15301708-3522140, WISE J153016.97-352215.3, TYC 7322-00259-1.
- Alternate spellings: TIC-54752743, TIC54752743.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
