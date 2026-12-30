# TOI-5493.91: a statistically validated planet, 1.5 Earth radii, 1.9526 days (TIC 468979441)

I first published TOI-5493.91 on 2026-12-08 ([10.5281/zenodo.24969501](https://doi.org/10.5281/zenodo.24969501), December 2026). Here I measure it again with one program; it is not a new discovery. TOI-5493.91 is a statistically validated planet around TOI-5493 (EPIC 211265282, TIC 468979441), 221 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5493.91 | 1.95259 | 1.50 | 7.3 % | 2.8 % | 1.2 % | validated |

- TOI-5493.91: first published on 2026-12-08, [10.5281/zenodo.24969501](https://doi.org/10.5281/zenodo.24969501); measured again with the current program. Period 1.95259 days then, 1.95259 days now; radius 1.61 Earth radii then, 1.50 Earth radii now.

![Folded light and single transits of TOI-5493.91, period 1.95259 days](TOI-5493.91_transit.svg)

## Who found it

- TOI-5493.91 was first listed by the TESS mission's own signal search.

Earlier work was searched on 2026-12-03, before the first publication on 2026-12-08 ([10.5281/zenodo.24969501](https://doi.org/10.5281/zenodo.24969501)).

## Why it passes as a planet

- Public TESS light curves show 78 repeating dips of TOI-5493.91 every 1.95259 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.2 percent. All 22 validation rules pass ([RULES.md](RULES.md)).

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (7.3 %); Gaia's limits on unseen companions bring it down.
- TOI-5493.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/33e14eeeccda/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5493_TIC-468979441.json](TOI-5493_TIC-468979441.json).
- Public light-curve file list: [TOI-5493_TIC-468979441_light-curve-files.csv](TOI-5493_TIC-468979441_light-curve-files.csv).
- Folded light and transit tables: [TOI-5493.91_folded-light.csv](TOI-5493.91_folded-light.csv), [TOI-5493.91_transits.csv](TOI-5493.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/33e14eeeccda/src/astronomy/again.py) (`python3 ../../programs/33e14eeeccda/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/33e14eeeccda/src/astronomy/twice.py --odds .` (or [twice](../../programs/33e14eeeccda/tools/twice)).
- Star identifiers: TOI-5493, EPIC 211265282, TIC 468979441, Gaia DR3 and DR4 599682785775732480, 2MASS J08343365+0902073.
- Alternate spellings: TOI5493, EPIC-211265282, EPIC211265282, TIC-468979441, TIC468979441.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2026-12-30: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
