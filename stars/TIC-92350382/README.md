# TIC 92350382: 2 statistically validated planets, .91 (7.3667 days), .92 (2.9037 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-01: corrected who first listed the signal.

TIC 92350382, 41 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 92350382.91 | 7.36666 | 1.42 | 2.8 % | 0.4 % | 0.35 % | validated |
| TIC 92350382.92 | 2.90370 | 1.19 | 3 % | 0.4 % | 0.34 % | validated |

![Folded light and single transits of TIC 92350382.91, period 7.36666 days](TIC-92350382.91_transit.svg)

![Folded light and single transits of TIC 92350382.92, period 2.90370 days](TIC-92350382.92_transit.svg)

## Who found it

- In the lists I searched, TIC 92350382.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 92350382.92 was first listed by RaymondSmith on Zooniverse on 2026-10-21 (UTC, https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/2110/4160105?comment=6791411); newly validated here.

A search of 51 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 10 dips of TIC 92350382.91 (7.36666 days) and 26 dips of TIC 92350382.92 (2.90370 days). One dip of TIC 92350382.92, on barycentric Julian day 2458342.62, reads −1,330 ± 332 parts per million where the others give 486. Something else may overlap it, or the dip may be missing.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.35 percent and 0.34 percent. All 23 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2.8 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (3 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 92350382.92, [Claybrook (2026)](https://zenodo.org/records/25737370): the shape of the star in Gaia images hints at a second star.
- TIC 92350382.92, [macrogrants/skydex](https://github.com/macrogrants/skydex): an unresolved companion was not ruled out, with Gaia excess-noise score 30.8.
- What I measure for TIC 92350382.92: false-positive probability 0.34 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 9.0 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal, the odds and the shape of the transit.
- TIC 92350382.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- TIC 92350382.91, [Prakash (2026)](https://zenodo.org/records/25504222): their false-positive chance is 3.3 per cent, with unsure odd-even depths and possible alias.
- TIC 92350382.91, [Claybrook (2026)](https://zenodo.org/records/25737370): ranked tier 2 with a Gaia or light-curve question and no latest pixel test.
- TIC 92350382.91, [Claybrook (2026)](https://zenodo.org/records/25737370): the shape of the star in Gaia images hints at a second star.
- TIC 92350382.91, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test is not clear.
- TIC 92350382.91, [Prakash (2026)](https://zenodo.org/records/25504222): in one sector the light centre shifted 3.18 standard deviations, blamed on jitter.
- TIC 92350382.91, [macrogrants/skydex](https://github.com/macrogrants/skydex): their test leaves a 4.04 per cent chance the planet orbits an unseen companion.
- TIC 92350382.91, [macrogrants/skydex](https://github.com/macrogrants/skydex): another catalogue downgraded this signal from tier B to tier C.
- TIC 92350382.91, [macrogrants/skydex](https://github.com/macrogrants/skydex): an unresolved companion with Gaia excess-noise significance 30.8 or period alias was not ruled out.
- TIC 92350382.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- What I measure for TIC 92350382.91: false-positive probability 0.35 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 9.0 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal, the period and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-92350382.json](TIC-92350382.json).
- Public light-curve file list: [TIC-92350382_light-curve-files.csv](TIC-92350382_light-curve-files.csv).
- Folded light and transit tables: [TIC-92350382.91_transit_folded_light.csv](TIC-92350382.91_transit_folded_light.csv) (the numbers of the picture), [TIC-92350382.91_folded-light.csv](TIC-92350382.91_folded-light.csv), [TIC-92350382.91_transits.csv](TIC-92350382.91_transits.csv), [TIC-92350382.92_transit_folded_light.csv](TIC-92350382.92_transit_folded_light.csv) (the numbers of the picture), [TIC-92350382.92_folded-light.csv](TIC-92350382.92_folded-light.csv), [TIC-92350382.92_transits.csv](TIC-92350382.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 92350382, Gaia DR3 and DR4 6781415947755908864, 2MASS J20544412-3305407, APASS 17338252, GSC 07462-01395.
- Alternate spellings: TIC-92350382, TIC92350382.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
