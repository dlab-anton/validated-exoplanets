# TIC 149390648.91: a statistically validated planet, 1.1 Earth radii, 2.8369 days

TIC 149390648.91 is a statistically validated planet around TIC 149390648, 74 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 149390648.91 | 2.83687 | 1.08 | 9.6 % | 1.8 % | 1.4 % | validated |

![Folded light and single transits of TIC 149390648.91, period 2.83687 days](TIC-149390648.91_transit.svg)

## Who found it

- In the lists I searched, TIC 149390648.91 was first listed by the TESS mission's own signal search, and again by Aidenn8/tess-planet-search on GitHub on 2026-10-04.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 329 repeating dips of TIC 149390648.91 every 2.83687 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.4 percent. Full rule results are in [RULES.md](RULES.md).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (9.6 % and 1 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 149390648.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 149390648.91, [Faschian (2026)](https://arxiv.org/abs/2612.26493), [ExoFOP user of Tannenbaum Media](https://exofop.ipac.caltech.edu/tess/): the odds of a false alarm lie above the limit, and the signal is weak.
- TIC 149390648.91, [Mukesh (2026)](https://zenodo.org/records/23858324): the odds of a false alarm lie above the limit, also those for the neighbours.
- TIC 149390648.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm lie above the limit, and their pixel test is not clear.
- TIC 149390648.91, [Park (2026)](https://zenodo.org/records/24296306), [Aidenn8/tess-planet-search](https://github.com/Aidenn8/tess-planet-search): the odds of a false alarm came out above the limit.
- TIC 149390648.91, [transit-trials](https://github.com/derek/transit-trials): the dips hardly stand out from the other bumps in the light.
- TIC 149390648.91, [exofinder](https://github.com/colindm/exofinder): in two sectors the centre of the light seemed to move, but not in all of them together.
- TIC 149390648.91, [exofinder](https://github.com/colindm/exofinder): the signal is too weak to tell the shape of the dip.
- TIC 149390648.91, [Aidenn8/tess-planet-search](https://github.com/Aidenn8/tess-planet-search): the first half of the light does not show the period by itself.
- TIC 149390648.91, [Aidenn8/tess-planet-search](https://github.com/Aidenn8/tess-planet-search): the dip looks deeper in the pixels than in the light curve.
- TIC 149390648.91, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- What I measure for TIC 149390648.91: false-positive probability 1.4 percent, nearby false-positive probability 0 percent, on-target probability 0.9972, signal-to-noise 11.2 sigma (`fpp_91.json`). All rules that decide hold, also those for the source of the light, the strength of the signal, the period, the odds and the shape of the transit. One more test is shown and does not decide: one part of the light shows no clear dip where dips should be; the numbers are in `RULES.md`.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-149390648.json](TIC-149390648.json).
- Public light-curve file list: [TIC-149390648_light-curve-files.csv](TIC-149390648_light-curve-files.csv).
- Folded light and transit tables: [TIC-149390648.91_transit_folded_light.csv](TIC-149390648.91_transit_folded_light.csv) (the numbers of the picture), [TIC-149390648.91_folded-light.csv](TIC-149390648.91_folded-light.csv), [TIC-149390648.91_transits.csv](TIC-149390648.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 149390648, Gaia DR3 and DR4 4757656533594499840, 2MASS J05361762-6212152, WISE J053617.49-621215.1, APASS 29842450.
- Alternate spellings: TIC-149390648, TIC149390648.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
