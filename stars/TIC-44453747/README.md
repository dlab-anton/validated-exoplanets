# TIC 44453747.71: a statistically validated planet, 1.3 Earth radii, 1.1066 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 44453747.71 is a statistically validated planet around TIC 44453747, 36 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 44453747.71 | 1.10664 | 1.26 | 6.5 % | 0.83 % | 0.8 % | validated |

![Folded light and single transits of TIC 44453747.71, period 1.10664 days](TIC-44453747.71_transit.svg)

## Who found it

- In the lists I searched, TIC 44453747.71 was first listed by eumemic/exoplanets on GitHub on 2026-10-08.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 57 repeating dips of TIC 44453747.71 every 1.10664 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.8 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.5 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 44453747.71, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 44453747.71, [Tannenbaum Media](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=44453747): they put the false-positive chance at about 9 per cent for this active star.
- TIC 44453747.71, [tess-planet-hunter](https://github.com/CemreMetin/tess-planet-hunter): the chance of a false alarm from a nearby star exceeded 0.1 per cent.
- What I measure for TIC 44453747.71: false-positive probability 0.8 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.9 sigma (`fpp_71.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-44453747.json](TIC-44453747.json).
- Public light-curve file list: [TIC-44453747_light-curve-files.csv](TIC-44453747_light-curve-files.csv).
- Folded light and transit tables: [TIC-44453747.71_transit_folded_light.csv](TIC-44453747.71_transit_folded_light.csv) (the numbers of the picture), [TIC-44453747.71_folded-light.csv](TIC-44453747.71_folded-light.csv), [TIC-44453747.71_transits.csv](TIC-44453747.71_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 44453747, Gaia DR3 and DR4 2859083622514903296, 2MASS J00275922+3006363, LHS 1083, LP 293-20.
- Alternate spellings: TIC-44453747, TIC44453747.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
