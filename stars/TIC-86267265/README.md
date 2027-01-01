# TIC 86267265: 2 statistically validated planets, .91 (7.2708 days), .92 (4.0250 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TIC 86267265, 183 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 86267265.91 | 7.27078 | 3.00 | 1.6 % | 0.37 % | 0.2 % | validated |
| TIC 86267265.92 | 4.02504 | 1.97 | 5.8 % | 1.6 % | 0.86 % | validated |

![Folded light and single transits of TIC 86267265.91, period 7.27078 days](TIC-86267265.91_transit.svg)

![Folded light and single transits of TIC 86267265.92, period 4.02504 days](TIC-86267265.92_transit.svg)

## Who found it

- In the lists I searched, TIC 86267265.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 86267265.92 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 17 dips of TIC 86267265.91 (7.27078 days) and 30 dips of TIC 86267265.92 (4.02504 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.2 percent and 0.86 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (1.6 % and 0.49 % for a neighbouring star); pixel images that exclude neighbouring stars bring it down.
- For .92: with public TRICERATOPS alone it would not pass (5.8 % and 1.55 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 86267265.92 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 86267265.91, [Claybrook (2026)](https://zenodo.org/records/25648885), [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 86267265.91, [Patil (2026)](https://zenodo.org/records/25014343): their search cut this signal as weak (7.66) with unequal odd and even transits.
- TIC 86267265.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): at one of the times a dip should be, none is seen.
- TIC 86267265.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 86267265.91: false-positive probability 0.2 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 13.1 sigma (`fpp_91.json`). All rules hold, also those for odd and even transits, the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-86267265.json](TIC-86267265.json).
- Public light-curve file list: [TIC-86267265_light-curve-files.csv](TIC-86267265_light-curve-files.csv).
- Folded light and transit tables: [TIC-86267265.91_transit_folded_light.csv](TIC-86267265.91_transit_folded_light.csv) (the numbers of the picture), [TIC-86267265.91_folded-light.csv](TIC-86267265.91_folded-light.csv), [TIC-86267265.91_transits.csv](TIC-86267265.91_transits.csv), [TIC-86267265.92_transit_folded_light.csv](TIC-86267265.92_transit_folded_light.csv) (the numbers of the picture), [TIC-86267265.92_folded-light.csv](TIC-86267265.92_folded-light.csv), [TIC-86267265.92_transits.csv](TIC-86267265.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 86267265, Gaia DR3 and DR4 1067485675853881216, 2MASS J09211429+6438400, WISE J092114.24+643839.5, APASS 59233642.
- Alternate spellings: TIC-86267265, TIC86267265.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
