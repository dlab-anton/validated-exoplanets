# TIC 160584310.71: a statistically validated planet, 1.5 Earth radii, 12.8520 days

TIC 160584310.71 is a statistically validated planet around TIC 160584310, 98 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 160584310.71 | 12.85199 | 1.45 | 6.3 % | 1.6 % | 0.86 % | validated |

![Folded light and single transits of TIC 160584310.71, period 12.85199 days](TIC-160584310.71_transit.svg)

## Who found it

- In the lists I searched, TIC 160584310.71 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 46 repeating dips of TIC 160584310.71 every 12.85199 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.86 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (6.3 %); Gaia's limits on unseen companions bring it down.
- TIC 160584310.71 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 160584310.71, [Patil (2026)](https://zenodo.org/records/25014343): the 12.852-day signal did not survive their nearby search.
- TIC 160584310.71, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 160584310.71, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): at one of the times a dip should be, none is seen.
- TIC 160584310.71, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): one dip in sector 53 measured 1185 parts per million, nearly 5 sigma deeper.
- TIC 160584310.71, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- What I measure for TIC 160584310.71: false-positive probability 0.86 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.0 sigma (`fpp_71.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-160584310.json](TIC-160584310.json).
- Public light-curve file list: [TIC-160584310_light-curve-files.csv](TIC-160584310_light-curve-files.csv).
- Folded light and transit tables: [TIC-160584310.71_transit_folded_light.csv](TIC-160584310.71_transit_folded_light.csv) (the numbers of the picture), [TIC-160584310.71_folded-light.csv](TIC-160584310.71_folded-light.csv), [TIC-160584310.71_transits.csv](TIC-160584310.71_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 160584310, Gaia DR3 and DR4 1704371017374149632, 2MASS J16123968+7636265, WISE J161239.62+763627.2, TYC 4567-00027-1.
- Alternate spellings: TIC-160584310, TIC160584310.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
