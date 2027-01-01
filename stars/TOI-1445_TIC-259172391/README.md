# TOI-1445: 2 statistically validated planets, .01 (9.8131 days), .02 (4.7842 days) (TIC 259172391)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

I first published these 2 planets around TOI-1445 (TIC 259172391), 214 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TOI-1445 (TIC 259172391), 214 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-1445.01 | 9.81307 | 3.03 | 1.3 % | 0.44 % | 0.18 % | validated |
| TOI-1445.02 | 4.78418 | 2.28 | 2.2 % | 0.77 % | 0.39 % | validated |

- TOI-1445.01: first published on 2026-12-13, [10.5281/zenodo.25165108](https://doi.org/10.5281/zenodo.25165108); measured again with the current program. Period 9.81307 days then, 9.81307 days now; radius 2.94 Earth radii then, 3.03 Earth radii now.
- TOI-1445.02: first published on 2026-12-13, [10.5281/zenodo.25165108](https://doi.org/10.5281/zenodo.25165108); measured again with the current program. Period 4.78418 days then, 4.78418 days now; radius 2.28 Earth radii then, 2.28 Earth radii now.

![Folded light and single transits of TOI-1445.01, period 9.81307 days](TOI-1445.01_transit.svg)

![Folded light and single transits of TOI-1445.02, period 4.78418 days](TOI-1445.02_transit.svg)

## Who found it

- In the lists I searched, TOI-1445.01 was first listed by TESS project on 2019-11-14.
- In the lists I searched, TOI-1445.02 was first listed by TESS project on 2020-07-16.

Earlier work was searched on 2026-12-13, before the first publication on 2026-12-13 ([10.5281/zenodo.25165108](https://doi.org/10.5281/zenodo.25165108)).

## Why these pass as planets

- Public TESS light curves show 82 dips of TOI-1445.01 (9.81307 days) and 173 dips of TOI-1445.02 (4.78418 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.18 percent and 0.39 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (2.2 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-1445.01 a false-positive probability of 0.05 (limit 0.015) and a nearby one of 0.0109 (limit 0.001). I use 29 newer TESS sectors (26 to 82 transits, signal-to-noise ratio 13.3 to 23.9), pixel images excluding 12 neighbours, and Gaia companion limits.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-1445_TIC-259172391.json](TOI-1445_TIC-259172391.json).
- Public light-curve file list: [TOI-1445_TIC-259172391_light-curve-files.csv](TOI-1445_TIC-259172391_light-curve-files.csv).
- Folded light and transit tables: [TOI-1445.01_transit_folded_light.csv](TOI-1445.01_transit_folded_light.csv) (the numbers of the picture), [TOI-1445.01_folded-light.csv](TOI-1445.01_folded-light.csv), [TOI-1445.01_transits.csv](TOI-1445.01_transits.csv), [TOI-1445.02_transit_folded_light.csv](TOI-1445.02_transit_folded_light.csv) (the numbers of the picture), [TOI-1445.02_folded-light.csv](TOI-1445.02_folded-light.csv), [TOI-1445.02_transits.csv](TOI-1445.02_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-1445, TIC 259172391, Gaia DR3 and DR4 2263555212190732160, 2MASS J19310423+7129506, WISE J193104.25+712950.5.
- Alternate spellings: TOI1445, TIC-259172391, TIC259172391.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
