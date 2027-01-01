# TIC 164767175.91: a statistically validated planet, 1.4 Earth radii, 5.8393 days

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

I first published HIP 8152 d (TIC 164767175.91) on 2026-12-07 ([10.5281/zenodo.24923376](https://doi.org/10.5281/zenodo.24923376), December 2026). Here I measure it again with one program; it is not a new discovery. TIC 164767175.91 is a statistically validated planet around TIC 164767175, 102 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 164767175.91 | 5.83928 | 1.41 | 5.5 % | 1.3 % | 0.69 % | validated |

- TIC 164767175.91: first published on 2026-12-07, [10.5281/zenodo.24923376](https://doi.org/10.5281/zenodo.24923376); measured again with the current program. Period 5.83928 days then, 5.83928 days now; radius 1.39 Earth radii then, 1.41 Earth radii now.

![Folded light and single transits of TIC 164767175.91, period 5.83928 days](TIC-164767175.91_transit.svg)

## Who found it

- In the lists I searched, TIC 164767175.91 was first listed by the Bayesian Exoplanets catalogue on 2026-09-24, and again by Raj on 2026-11-22 in Zenodo record 24422473.

Other planets of this star are already known: HIP 8152 b, 10.75 days (Akana Murphy et al. 2023); HIP 8152 c, 19.61 days (Akana Murphy et al. 2023).

Earlier work was searched on 2026-12-07, before the first publication on 2026-12-07 ([10.5281/zenodo.24923376](https://doi.org/10.5281/zenodo.24923376)).

## Why it passes as a planet

- Public TESS light curves show 20 repeating dips of TIC 164767175.91 every 5.83928 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.69 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (5.5 %); Gaia's limits on unseen companions bring it down.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-164767175.json](TIC-164767175.json).
- Public light-curve file list: [TIC-164767175_light-curve-files.csv](TIC-164767175_light-curve-files.csv).
- Folded light and transit tables: [TIC-164767175.91_transit_folded_light.csv](TIC-164767175.91_transit_folded_light.csv) (the numbers of the picture), [TIC-164767175.91_folded-light.csv](TIC-164767175.91_folded-light.csv), [TIC-164767175.91_transits.csv](TIC-164767175.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 164767175, TOI-266, HIP 8152, Gaia DR3 and DR4 5140454049422547200, 2MASS J01445032-1824032.
- Alternate spellings: TIC-164767175, TIC164767175, TOI266, HIP-8152, HIP8152.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
