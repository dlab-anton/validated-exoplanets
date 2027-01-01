# TIC 231909373: 3 statistically validated planets, .91 (4.6271 days), .92 (14.4474 days), .93 (9.5781 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

TIC 231909373, 296 parsecs away, has 3 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 231909373.91 | 4.62708 | 2.45 | 2 % | 0.78 % | 0.43 % | validated |
| TIC 231909373.92 | 14.44743 | 2.95 | 1.1 % | 0.42 % | 0.22 % | validated |
| TIC 231909373.93 | 9.57807 | 2.24 | 4.6 % | 2 % | 1 % | validated |

![Folded light and single transits of TIC 231909373.91, period 4.62708 days](TIC-231909373.91_transit.svg)

![Folded light and single transits of TIC 231909373.92, period 14.44743 days](TIC-231909373.92_transit.svg)

![Folded light and single transits of TIC 231909373.93, period 9.57807 days](TIC-231909373.93_transit.svg)

## Who found it

- In the lists I searched, TIC 231909373.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 231909373.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.
- TIC 231909373.93 was not in any public candidate list I searched.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 67 repeating dips across 3 signals, with periods from 4.62708 to 14.44743 days.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.22 percent to 1 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.
- For .93: with public TRICERATOPS alone it would not pass (4.6 %); Gaia's limits on unseen companions bring it down.
- TIC 231909373.93 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 231909373.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 231909373.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 231909373.92: false-positive probability 0.22 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 10.6 sigma (`fpp_92.json`). All rules hold, also those for the source of the light.
- TIC 231909373.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 231909373.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal was not recovered in newer data, down from signal-to-noise 11.94.
- What I measure for TIC 231909373.91: false-positive probability 0.43 percent, nearby false-positive probability 1.8e-09 percent, on-target probability 1.0000, signal-to-noise 11.8 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the strength of the signal.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-231909373.json](TIC-231909373.json).
- Public light-curve file list: [TIC-231909373_light-curve-files.csv](TIC-231909373_light-curve-files.csv).
- Folded light and transit tables: [TIC-231909373.91_transit_folded_light.csv](TIC-231909373.91_transit_folded_light.csv) (the numbers of the picture), [TIC-231909373.91_folded-light.csv](TIC-231909373.91_folded-light.csv), [TIC-231909373.91_transits.csv](TIC-231909373.91_transits.csv), [TIC-231909373.92_transit_folded_light.csv](TIC-231909373.92_transit_folded_light.csv) (the numbers of the picture), [TIC-231909373.92_folded-light.csv](TIC-231909373.92_folded-light.csv), [TIC-231909373.92_transits.csv](TIC-231909373.92_transits.csv), [TIC-231909373.93_transit_folded_light.csv](TIC-231909373.93_transit_folded_light.csv) (the numbers of the picture), [TIC-231909373.93_folded-light.csv](TIC-231909373.93_folded-light.csv), [TIC-231909373.93_transits.csv](TIC-231909373.93_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 231909373, Gaia DR3 and DR4 4708315360884311424, 2MASS J00261370-6452588, WISE J002613.75-645258.8, APASS 29731562.
- Alternate spellings: TIC-231909373, TIC231909373.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
