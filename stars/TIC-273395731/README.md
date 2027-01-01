# TIC 273395731: 3 statistically validated planets, .91 (9.1389 days), .92 (2.9178 days), .93 (4.6172 days)

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

TIC 273395731, 165 parsecs away, has 3 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 273395731.91 | 9.13894 | 2.27 | 5.3 % | 2 % | 0.99 % | validated |
| TIC 273395731.92 | 2.91783 | 1.57 | 6.1 % | 2 % | 0.95 % | validated |
| TIC 273395731.93 | 4.61723 | 1.51 | 7.5 % | 2.5 % | 1.2 % | validated |

![Folded light and single transits of TIC 273395731.91, period 9.13894 days](TIC-273395731.91_transit.svg)

![Folded light and single transits of TIC 273395731.92, period 2.91783 days](TIC-273395731.92_transit.svg)

![Folded light and single transits of TIC 273395731.93, period 4.61723 days](TIC-273395731.93_transit.svg)

## Who found it

- In the lists I searched, TIC 273395731.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 273395731.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.
- TIC 273395731.93 was not in any public candidate list I searched.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 133 repeating dips across 3 signals, with periods from 2.91783 to 9.13894 days.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.95 percent to 1.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (5.3 % and 0.16 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (6.1 %); Gaia's limits on unseen companions bring it down.
- For .93: with public TRICERATOPS alone it would not pass (7.5 % and 0.41 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 273395731.91, TIC 273395731.92 and TIC 273395731.93 pass below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 273395731.92, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 273395731.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 273395731.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their classifier rated the signal real, with the light’s position shift left unchecked.
- What I measure for TIC 273395731.92: false-positive probability 0.95 percent, nearby false-positive probability 0 percent, on-target probability 0.9998, signal-to-noise 11.6 sigma (`fpp_92.json`). All rules hold, also those for the source of the light and the odds.
- TIC 273395731.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 273395731.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 273395731.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their classifier rated the signal real, with the light’s position shift left unchecked.
- What I measure for TIC 273395731.91: false-positive probability 0.99 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.5 sigma (`fpp_91.json`). All rules hold, also those for the source of the light and the odds.
- TIC 273395731.93, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their classifier rated the signal real, with the light’s position shift left unchecked.
- What I measure for TIC 273395731.93: false-positive probability 1.2 percent, nearby false-positive probability 0 percent, on-target probability 0.9999, signal-to-noise 8.9 sigma (`fpp_93.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-273395731.json](TIC-273395731.json).
- Public light-curve file list: [TIC-273395731_light-curve-files.csv](TIC-273395731_light-curve-files.csv).
- Folded light and transit tables: [TIC-273395731.91_transit_folded_light.csv](TIC-273395731.91_transit_folded_light.csv) (the numbers of the picture), [TIC-273395731.91_folded-light.csv](TIC-273395731.91_folded-light.csv), [TIC-273395731.91_transits.csv](TIC-273395731.91_transits.csv), [TIC-273395731.92_transit_folded_light.csv](TIC-273395731.92_transit_folded_light.csv) (the numbers of the picture), [TIC-273395731.92_folded-light.csv](TIC-273395731.92_folded-light.csv), [TIC-273395731.92_transits.csv](TIC-273395731.92_transits.csv), [TIC-273395731.93_transit_folded_light.csv](TIC-273395731.93_transit_folded_light.csv) (the numbers of the picture), [TIC-273395731.93_folded-light.csv](TIC-273395731.93_folded-light.csv), [TIC-273395731.93_transits.csv](TIC-273395731.93_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 273395731, Gaia DR3 6382483000000566016, Gaia DR4 6382483000002899584, 2MASS J22431358-7235000, WISE J224313.52-723500.4.
- Alternate spellings: TIC-273395731, TIC273395731.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
