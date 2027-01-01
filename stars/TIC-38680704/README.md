# TIC 38680704: 2 statistically validated planets, .91 (26.1705 days), .92 (15.3536 days)

> Updated on 2026-12-31: corrected what other works say about the signal.

> Updated on 2026-12-31: wrote down that the star is listed in a wide pair.

TIC 38680704, 342 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 38680704.91 | 26.17047 | 3.08 | 1.3 % | 0.52 % | 0.28 % | validated |
| TIC 38680704.92 | 15.35357 | 2.62 | 0.51 % | 0.22 % | 0.15 % | validated |

![Folded light and single transits of TIC 38680704.91, period 26.17047 days](TIC-38680704.91_transit.svg)

![Folded light and single transits of TIC 38680704.92, period 15.35357 days](TIC-38680704.92_transit.svg)

## Who found it

- In the lists I searched, TIC 38680704.91 was first listed by Tey and co-authors in a list of transit-like signals in The Astronomical Journal 165, 95 on 2023-02-09.
- In the lists I searched, TIC 38680704.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-10.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 34 dips of TIC 38680704.91 (26.17047 days) and 61 dips of TIC 38680704.92 (15.35357 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.28 percent and 0.15 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found

- TIC 38680704.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- TIC 38680704.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): at one of the times a dip should be, none is seen.
- TIC 38680704.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 38680704.92, [Planodia transit search](https://zenodo.org/records/23680647): their search found a weak dip at a shorter period, with a signal-to-noise ratio of 5.88.
- TIC 38680704.92, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 53 arcseconds away moves with this one.
- What I measure for TIC 38680704.92: false-positive probability 0.15 percent, nearby false-positive probability 0.00012 percent, on-target probability 0.9973, signal-to-noise 14.9 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal and the period.
- TIC 38680704.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in the light taken every two minutes the signal is weak.
- TIC 38680704.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): at one of the times a dip should be, none is seen.
- TIC 38680704.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 38680704.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 38680704.91, [El-Badry et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021MNRAS.506.2269E): another star 53 arcseconds away moves with this one.
- What I measure for TIC 38680704.91: false-positive probability 0.28 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 16.0 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-38680704.json](TIC-38680704.json).
- Public light-curve file list: [TIC-38680704_light-curve-files.csv](TIC-38680704_light-curve-files.csv).
- Folded light and transit tables: [TIC-38680704.91_transit_folded_light.csv](TIC-38680704.91_transit_folded_light.csv) (the numbers of the picture), [TIC-38680704.91_folded-light.csv](TIC-38680704.91_folded-light.csv), [TIC-38680704.91_transits.csv](TIC-38680704.91_transits.csv), [TIC-38680704.92_transit_folded_light.csv](TIC-38680704.92_transit_folded_light.csv) (the numbers of the picture), [TIC-38680704.92_folded-light.csv](TIC-38680704.92_folded-light.csv), [TIC-38680704.92_transits.csv](TIC-38680704.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 38680704, Gaia DR3 4675680107720307584, Gaia DR4 4675680107722872448, 2MASS J04223981-6318252, WISE J042239.77-631825.4.
- Alternate spellings: TIC-38680704, TIC38680704.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
