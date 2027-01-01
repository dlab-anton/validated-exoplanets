# TIC 141522719: 2 statistically validated planets, .91 (5.1728 days), .92 (15.0518 days)

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 141522719, 132 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 141522719.91 | 5.17277 | 2.25 | 9.7 % | 1.4 % | 0.87 % | validated |
| TIC 141522719.92 | 15.05176 | 2.62 | 5.7 % | 0.49 % | 0.28 % | validated |

![Folded light and single transits of TIC 141522719.91, period 5.17277 days](TIC-141522719.91_transit.svg)

![Folded light and single transits of TIC 141522719.92, period 15.05176 days](TIC-141522719.92_transit.svg)

## Who found it

- In the lists I searched, TIC 141522719.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 141522719.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 35 dips of TIC 141522719.91 (5.17277 days) and 13 dips of TIC 141522719.92 (15.05176 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.87 percent and 0.28 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (9.7 % and 5.7 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (5.7 % and 4.1 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 141522719.92, [Patil (2026)](https://zenodo.org/records/25014343): their search found another period for this star.
- TIC 141522719.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 141522719.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their table places the signal in the low 7.5 to 9 signal-to-noise bin.
- TIC 141522719.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 141522719.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in several sectors, their unlabelled dimming-centre check gave noisy offsets or no result.
- TIC 141522719.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the dimming lay 13.8 arcseconds from the steady light centre, within noise.
- TIC 141522719.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their test gave a 2.5 per cent false-positive chance before extra limits.
- What I measure for TIC 141522719.92: false-positive probability 0.28 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 9.3 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal, the period and the odds.
- TIC 141522719.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 141522719.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- TIC 141522719.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in several sectors, their unlabelled dimming-centre check gave noisy offsets or no result.
- TIC 141522719.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the dimming lay 13.8 arcseconds from the steady light centre, within noise.
- TIC 141522719.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their test gave a 2.5 per cent false-positive chance before extra limits.
- What I measure for TIC 141522719.91: false-positive probability 0.87 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 9.2 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-141522719.json](TIC-141522719.json).
- Public light-curve file list: [TIC-141522719_light-curve-files.csv](TIC-141522719_light-curve-files.csv).
- Folded light and transit tables: [TIC-141522719.91_transit_folded_light.csv](TIC-141522719.91_transit_folded_light.csv) (the numbers of the picture), [TIC-141522719.91_folded-light.csv](TIC-141522719.91_folded-light.csv), [TIC-141522719.91_transits.csv](TIC-141522719.91_transits.csv), [TIC-141522719.92_transit_folded_light.csv](TIC-141522719.92_transit_folded_light.csv) (the numbers of the picture), [TIC-141522719.92_folded-light.csv](TIC-141522719.92_folded-light.csv), [TIC-141522719.92_transits.csv](TIC-141522719.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 141522719, Gaia DR3 and DR4 1141110726796918400, 2MASS J06460483+7836154, WISE J064604.86+783615.1, APASS 60860642.
- Alternate spellings: TIC-141522719, TIC141522719.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
