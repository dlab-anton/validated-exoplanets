# TIC 71503196.91: a statistically validated planet, 3.0 Earth radii, 1.5699 days

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 71503196.91 is a statistically validated planet around TIC 71503196, 61 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 71503196.91 | 1.56990 | 2.98 | 0.7 % | 0.67 % | 0.65 % | validated |

![Folded light and single transits of TIC 71503196.91, period 1.56990 days](TIC-71503196.91_transit.svg)

## Who found it

- In the lists I searched, TIC 71503196.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by eumemic/exoplanets on GitHub on 2026-10-08, and by Barve on 2026-11-04 in Zenodo record 23957922.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 36 repeating dips of TIC 71503196.91 every 1.56990 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.65 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, nearby stars raise the chance of a nearby false positive to 0.45 percent, so TIC 71503196.91 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 71503196.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 71503196.91, [Barve (2026)](https://zenodo.org/records/23957922): a neighbouring star 10.5 arcseconds away could reproduce the dip.
- TIC 71503196.91, [Barve (2026)](https://zenodo.org/records/23957921): their 0.9 per cent false-positive chance passed, alongside a marginal second dip.
- TIC 71503196.91, [Barve (2026)](https://zenodo.org/records/23957922): depth differed somewhat across sectors in their check, giving a p-value of 0.02.
- TIC 71503196.91, [Barve (2026)](https://zenodo.org/records/23957922): their dimming-position check matched the target but remained inconclusive.
- TIC 71503196.91, [Barve (2026)](https://zenodo.org/records/23957921): their inconclusive 4.47 ± 3.47 arcsecond light-centre offset fits the star and a neighbour.
- TIC 71503196.91, [Claybrook (2026)](https://zenodo.org/records/25737370): known neighbours cause more of the false-positive chance than their limit allows.
- What I measure for TIC 71503196.91: false-positive probability 0.65 percent, nearby false-positive probability 0 percent, on-target probability 0.9987, signal-to-noise 17.1 sigma (`fpp_91.json`). All rules hold, also those for a second dip, the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-71503196.json](TIC-71503196.json).
- Public light-curve file list: [TIC-71503196_light-curve-files.csv](TIC-71503196_light-curve-files.csv).
- Folded light and transit tables: [TIC-71503196.91_transit_folded_light.csv](TIC-71503196.91_transit_folded_light.csv) (the numbers of the picture), [TIC-71503196.91_folded-light.csv](TIC-71503196.91_folded-light.csv), [TIC-71503196.91_transits.csv](TIC-71503196.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 71503196, Gaia DR3 and DR4 6881482024264027136, 2MASS J20153043-0948002, WISE J201530.45-094800.7, Gaia DR2 6881482019963506560.
- Alternate spellings: TIC-71503196, TIC71503196.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
