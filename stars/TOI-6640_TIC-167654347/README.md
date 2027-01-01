# TOI-6640: 3 statistically validated planets, .01 (16.9358 days), .02 (28.3438 days), .91 (47.5144 days) (TIC 167654347)

> Updated on 2026-12-29: corrected who first listed the signal.

> Updated on 2026-12-30: corrected who first listed the signal.

> Updated on 2026-12-30: added signal 02.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

TOI-6640 (TIC 167654347), 201 parsecs away, has 3 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-6640.01 | 16.93579 | 3.38 | 0.78 % | 0.26 % | 0.16 % | validated |
| TOI-6640.02 | 28.34384 | 3.66 | 2 % | 0.79 % | 0.49 % | validated |
| TOI-6640.91 | 47.51436 | 2.83 | 4.3 % | 0.67 % | 0.37 % | validated |

![Folded light and single transits of TOI-6640.01, period 16.93579 days](TOI-6640.01_transit.svg)

![Folded light and single transits of TOI-6640.02, period 28.34384 days](TOI-6640.02_transit.svg)

![Folded light and single transits of TOI-6640.91, period 47.51436 days](TOI-6640.91_transit.svg)

## Who found it

- In the lists I searched, TOI-6640.01 was first listed by TESS project on 2023-08-15.
- In the lists I searched, TOI-6640.02 was first listed by the Exoplanet Follow-up Observing Program (ExoFOP) user munavarhussain on 2023-12-02.
- In the lists I searched, TOI-6640.91 was first listed by the TESS mission's own signal search, then the Bayesian Exoplanets catalogue on 2026-09-24, and in a report by Zacharopoulos on 2026-12-17 in Zenodo record 25327939.

A search of 41 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, ESO and Gemini did not answer on 2026-12-28. AI readers also checked 23 earlier works for this signal, notably [zenodo:25446285](https://zenodo.org/records/25446286), [github:mariyaholic/ad_astra](https://github.com/mariyaholic/ad_astra/blob/f22b96861b596d63ea79453c6cdeea85bc05b2b2/reports/handback-cloud-a6595fee2744ffc9/REPORT.md), and found no prior validation.

## Why these pass as planets

- Public TESS light curves show 84 repeating dips across 3 signals, with periods from 16.93579 to 47.51436 days.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.16 percent to 0.49 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, nearby stars raise the chance of a nearby false positive to 0.41 percent, so TOI-6640.02 would not pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (4.3 % and 2.7 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- For TOI-6640.01, [zenodo:25532748](https://zenodo.org/records/25532749) (2026-12-23) noted: a middling score (0.46) in a machine-learning ranking. I measure false-positive probability 0.16 percent, nearby false-positive probability 0 percent, signal-to-noise 28.2 sigma (`fpp_01.json`). These data cannot settle it.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-6640_TIC-167654347.json](TOI-6640_TIC-167654347.json).
- Public light-curve file list: [TOI-6640_TIC-167654347_light-curve-files.csv](TOI-6640_TIC-167654347_light-curve-files.csv).
- Folded light and transit tables: [TOI-6640.01_transit_folded_light.csv](TOI-6640.01_transit_folded_light.csv) (the numbers of the picture), [TOI-6640.01_folded-light.csv](TOI-6640.01_folded-light.csv), [TOI-6640.01_transits.csv](TOI-6640.01_transits.csv), [TOI-6640.02_transit_folded_light.csv](TOI-6640.02_transit_folded_light.csv) (the numbers of the picture), [TOI-6640.02_folded-light.csv](TOI-6640.02_folded-light.csv), [TOI-6640.02_transits.csv](TOI-6640.02_transits.csv), [TOI-6640.91_transit_folded_light.csv](TOI-6640.91_transit_folded_light.csv) (the numbers of the picture), [TOI-6640.91_folded-light.csv](TOI-6640.91_folded-light.csv), [TOI-6640.91_transits.csv](TOI-6640.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-6640, TIC 167654347, Gaia DR3 and DR4 5286334331619918336, 2MASS J06500974-6327568, WISE J065009.75-632756.3.
- Alternate spellings: TOI6640, TIC-167654347, TIC167654347.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 6, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
