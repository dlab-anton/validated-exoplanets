# TIC 454014013: 2 statistically validated planets, .91 (15.2832 days), .92 (25.8990 days)

TIC 454014013, 179 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 454014013.91 | 15.28317 | 3.19 | 0.31 % | 0.3 % | 0.25 % | validated |
| TIC 454014013.92 | 25.89896 | 3.61 | 0.28 % | 0.28 % | 0.24 % | validated |

![Folded light and single transits of TIC 454014013.91, period 15.28317 days](TIC-454014013.91_transit.svg)

![Folded light and single transits of TIC 454014013.92, period 25.89896 days](TIC-454014013.92_transit.svg)

## Who found it

- In the lists I searched, TIC 454014013.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 454014013.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 10 dips of TIC 454014013.91 (15.28317 days) and 8 dips of TIC 454014013.92 (25.89896 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.25 percent and 0.24 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 454014013.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 454014013.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 454014013.92: false-positive probability 0.24 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 17.4 sigma (`fpp_92.json`). All rules hold, also those for the source of the light.
- TIC 454014013.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 454014013.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 454014013.91: false-positive probability 0.25 percent, nearby false-positive probability 0 percent, on-target probability 0.9995, signal-to-noise 15.5 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-454014013.json](TIC-454014013.json).
- Public light-curve file list: [TIC-454014013_light-curve-files.csv](TIC-454014013_light-curve-files.csv).
- Folded light and transit tables: [TIC-454014013.91_transit_folded_light.csv](TIC-454014013.91_transit_folded_light.csv) (the numbers of the picture), [TIC-454014013.91_folded-light.csv](TIC-454014013.91_folded-light.csv), [TIC-454014013.91_transits.csv](TIC-454014013.91_transits.csv), [TIC-454014013.92_transit_folded_light.csv](TIC-454014013.92_transit_folded_light.csv) (the numbers of the picture), [TIC-454014013.92_folded-light.csv](TIC-454014013.92_folded-light.csv), [TIC-454014013.92_transits.csv](TIC-454014013.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 454014013, Gaia DR3 and DR4 5384940699065266304, 2MASS J11413505-3847461, WISE J114135.04-384746.4, TYC 7741-01092-1.
- Alternate spellings: TIC-454014013, TIC454014013.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
