# TIC 469489006.91: a statistically validated planet, 2.6 Earth radii, 10.4902 days

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 469489006.91 is a statistically validated planet around TIC 469489006, 130 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 469489006.91 | 10.49021 | 2.64 | 4.9 % | 0.81 % | 0.39 % | validated |

![Folded light and single transits of TIC 469489006.91, period 10.49021 days](TIC-469489006.91_transit.svg)

## Who found it

- In the lists I searched, TIC 469489006.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 21 repeating dips of TIC 469489006.91 every 10.49021 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out 51 of 53 nearby stars as the source of the dip. The false-positive probability counts the others.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.39 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (4.9 % and 2.2 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the odds of a false alarm came out above the limit.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 15 their table lists a light-centre offset of 175.735, units unlabelled.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their unlabelled multi-sector light-centre summary lists offsets and a nearby star.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their unlabelled vetting table lists two nearby stars and a 3.01 figure.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 56 their table lists a light-centre offset of 12.612, units unlabelled.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): in sector 16 their table lists a light-centre offset of 6.462, units unlabelled.
- TIC 469489006.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): their headerless search table row leaves its trailing false flag and numbers unclear.
- What I measure for TIC 469489006.91: false-positive probability 0.39 percent, nearby false-positive probability 1e-09 percent, on-target probability 0.9217, signal-to-noise 10.7 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-469489006.json](TIC-469489006.json).
- Public light-curve file list: [TIC-469489006_light-curve-files.csv](TIC-469489006_light-curve-files.csv).
- Folded light and transit tables: [TIC-469489006.91_transit_folded_light.csv](TIC-469489006.91_transit_folded_light.csv) (the numbers of the picture), [TIC-469489006.91_folded-light.csv](TIC-469489006.91_folded-light.csv), [TIC-469489006.91_transits.csv](TIC-469489006.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 469489006, Gaia DR3 and DR4 2176522647743482368, 2MASS J21115309+5405582, WISE J211153.11+540558.3, APASS 56357819.
- Alternate spellings: TIC-469489006, TIC469489006.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
