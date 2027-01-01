# TIC 322705950.91: a statistically validated planet, 2.1 Earth radii, 10.8666 days

TIC 322705950.91 is a statistically validated planet around TIC 322705950, 60 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 322705950.91 | 10.86659 | 2.14 | 2.7 % | 0.41 % | 0.31 % | validated |

![Folded light and single transits of TIC 322705950.91, period 10.86659 days](TIC-322705950.91_transit.svg)

## Who found it

- In the lists I searched, TIC 322705950.91 was first listed by the TESS mission's own signal search, and again by eumemic/exoplanets on GitHub on 2026-10-08.

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-29.

## Why it passes as a planet

- Public TESS light curves show 6 repeating dips of TIC 322705950.91 every 10.86659 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.31 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 19 percent, so TIC 322705950.91 would not pass validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.7 % and 0.33 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 322705950.91, [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TIC 322705950.91, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TIC 322705950.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 322705950.91, [transit-trials](https://github.com/derek/transit-trials): from one sector, the signal does not look like a planet.
- TIC 322705950.91, [PlanetFinder](https://github.com/desenyon/PlanetFinder): a weak second dip half an orbit later, and several stars near the aperture.
- TIC 322705950.91, [The page of the star on ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=322705950): the odds of a false alarm came out above the limit.
- What I measure for TIC 322705950.91: false-positive probability 0.31 percent, nearby false-positive probability 0.00061 percent, on-target probability 0.9982, signal-to-noise 11.0 sigma (`fpp_91.json`). All rules hold, also those for a second dip, the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-322705950.json](TIC-322705950.json).
- Public light-curve file list: [TIC-322705950_light-curve-files.csv](TIC-322705950_light-curve-files.csv).
- Folded light and transit tables: [TIC-322705950.91_transit_folded_light.csv](TIC-322705950.91_transit_folded_light.csv) (the numbers of the picture), [TIC-322705950.91_folded-light.csv](TIC-322705950.91_folded-light.csv), [TIC-322705950.91_transits.csv](TIC-322705950.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 322705950, Gaia DR3 and DR4 4536955481565831680, 2MASS J18364606+2523544, WISE J183646.05+252355.4, APASS 47611614.
- Alternate spellings: TIC-322705950, TIC322705950.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
