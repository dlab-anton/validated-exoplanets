# TIC 258632466: 2 statistically validated planets, .91 (19.2068 days), .92 (8.5408 days)

TIC 258632466, 137 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 258632466.91 | 19.20682 | 1.54 | 6.1 % | 1.9 % | 1.1 % | validated |
| TIC 258632466.92 | 8.54080 | 1.31 | 5.7 % | 1.6 % | 1 % | validated |

![Folded light and single transits of TIC 258632466.91, period 19.20682 days](TIC-258632466.91_transit.svg)

![Folded light and single transits of TIC 258632466.92, period 8.54080 days](TIC-258632466.92_transit.svg)

## Who found it

- In the lists I searched, TIC 258632466.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 258632466.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 19 dips of TIC 258632466.91 (19.20682 days) and 53 dips of TIC 258632466.92 (8.54080 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.1 percent and 1 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (6.1 % and 0.26 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (5.7 % and 0.34 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 258632466.91 and TIC 258632466.92 pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 258632466.92, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 258632466.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 258632466.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- What I measure for TIC 258632466.92: false-positive probability 1 percent, nearby false-positive probability 2.3e-10 percent, on-target probability 0.9997, signal-to-noise 9.4 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.
- TIC 258632466.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 258632466.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- What I measure for TIC 258632466.91: false-positive probability 1.1 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.6 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-258632466.json](TIC-258632466.json).
- Public light-curve file list: [TIC-258632466_light-curve-files.csv](TIC-258632466_light-curve-files.csv).
- Folded light and transit tables: [TIC-258632466.91_transit_folded_light.csv](TIC-258632466.91_transit_folded_light.csv) (the numbers of the picture), [TIC-258632466.91_folded-light.csv](TIC-258632466.91_folded-light.csv), [TIC-258632466.91_transits.csv](TIC-258632466.91_transits.csv), [TIC-258632466.92_transit_folded_light.csv](TIC-258632466.92_transit_folded_light.csv) (the numbers of the picture), [TIC-258632466.92_folded-light.csv](TIC-258632466.92_folded-light.csv), [TIC-258632466.92_transits.csv](TIC-258632466.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 258632466, Gaia DR3 and DR4 2246297655639989504, 2MASS J20254071+6606560, WISE J202540.70+660655.5, TYC 4245-01423-1.
- Alternate spellings: TIC-258632466, TIC258632466.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
