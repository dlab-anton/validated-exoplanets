# TIC 278708716.91: a statistically validated planet, 4.3 Earth radii, 17.2143 days

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TIC 278708716.91 is a statistically validated planet around TIC 278708716, 194 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 278708716.91 | 17.21426 | 4.27 | 1.7 % | 0.65 % | 0.4 % | validated |

![Folded light and single transits of TIC 278708716.91, period 17.21426 days](TIC-278708716.91_transit.svg)

## Who found it

- In the lists I searched, TIC 278708716.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 5 repeating dips of TIC 278708716.91 every 17.21426 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.4 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (1.7 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 278708716.91, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test is not clear.
- TIC 278708716.91, [Patil (2026)](https://zenodo.org/records/25014343): the signal failed their automated brightness check, with weak dips and a possible second dip.
- TIC 278708716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 278708716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 278708716.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 278708716.91, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): a second star moves with this one and shares its TESS pixel.
- TIC 278708716.91, [Kaya (2026)](https://zenodo.org/records/24224943): their false-alarm estimate was about 7 per cent, and one transit looked shallower.
- TIC 278708716.91, [TIC 278708716](https://zenodo.org/records/24224944): a neighbouring star accounts for most of their 7 per cent false-alarm estimate.
- What I measure for TIC 278708716.91: false-positive probability 0.4 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 21.1 sigma (`fpp_91.json`). All rules hold, also those for a second dip, the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-278708716.json](TIC-278708716.json).
- Public light-curve file list: [TIC-278708716_light-curve-files.csv](TIC-278708716_light-curve-files.csv).
- Folded light and transit tables: [TIC-278708716.91_transit_folded_light.csv](TIC-278708716.91_transit_folded_light.csv) (the numbers of the picture), [TIC-278708716.91_folded-light.csv](TIC-278708716.91_folded-light.csv), [TIC-278708716.91_transits.csv](TIC-278708716.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 278708716, Gaia DR3 and DR4 6570676196189672320, 2MASS J22202157-3915247, WISE J222021.60-391526.4, APASS 19632479.
- Alternate spellings: TIC-278708716, TIC278708716.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
