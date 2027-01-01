# TIC 298092113: 2 statistically validated planets, .91 (1.8550 days), .92 (5.3523 days)

TIC 298092113, 254 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 298092113.91 | 1.85505 | 2.39 | 2.3 % | 0.81 % | 0.43 % | validated |
| TIC 298092113.92 | 5.35235 | 2.33 | 3.2 % | 1 % | 0.54 % | validated |

![Folded light and single transits of TIC 298092113.91, period 1.85505 days](TIC-298092113.91_transit.svg)

![Folded light and single transits of TIC 298092113.92, period 5.35235 days](TIC-298092113.92_transit.svg)

## Who found it

- In the lists I searched, TIC 298092113.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 298092113.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 103 dips of TIC 298092113.91 (1.85505 days) and 35 dips of TIC 298092113.92 (5.35235 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.43 percent and 0.54 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2.3 % and 0.2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (3.2 % and 0.6 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- TIC 298092113.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 298092113.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 298092113.91, [Erratum and recomputation of the centroid criterion](https://zenodo.org/records/25244559): their recomputed centre-of-light check for the 1.86-day signal was inconclusive.
- What I measure for TIC 298092113.91: false-positive probability 0.43 percent, nearby false-positive probability 0 percent, on-target probability 0.9996, signal-to-noise 14.7 sigma (`fpp_91.json`). All rules hold, also those for the source of the light.
- TIC 298092113.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 298092113.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 298092113.92, [Erratum and recomputation of the centroid criterion](https://zenodo.org/records/25244559): their recomputed centre-of-light check for the 1.86-day signal was inconclusive.
- What I measure for TIC 298092113.92: false-positive probability 0.54 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 9.5 sigma (`fpp_92.json`). All rules hold, also those for the source of the light.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-298092113.json](TIC-298092113.json).
- Public light-curve file list: [TIC-298092113_light-curve-files.csv](TIC-298092113_light-curve-files.csv).
- Folded light and transit tables: [TIC-298092113.91_transit_folded_light.csv](TIC-298092113.91_transit_folded_light.csv) (the numbers of the picture), [TIC-298092113.91_folded-light.csv](TIC-298092113.91_folded-light.csv), [TIC-298092113.91_transits.csv](TIC-298092113.91_transits.csv), [TIC-298092113.92_transit_folded_light.csv](TIC-298092113.92_transit_folded_light.csv) (the numbers of the picture), [TIC-298092113.92_folded-light.csv](TIC-298092113.92_folded-light.csv), [TIC-298092113.92_transits.csv](TIC-298092113.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 298092113, Gaia DR3 and DR4 1665830038148314240, 2MASS J13383876+6419334, WISE J133838.71+641933.4, APASS 58874862.
- Alternate spellings: TIC-298092113, TIC298092113.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
