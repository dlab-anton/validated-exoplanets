# TIC 404736082: 2 statistically validated planets, .01 (8.9265 days), .91 (31.7641 days)

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

I first published these 2 planets around TIC 404736082, 157 parsecs away one by one in December 2026 (DOIs below). Here I measure them again with one program; nothing here is a new discovery. TIC 404736082, 157 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 404736082.01 | 8.92650 | 3.53 | 0.91 % | 0.27 % | 0.17 % | validated |
| TIC 404736082.91 | 31.76406 | 3.62 | 2.8 % | 1.4 % | 0.9 % | validated |

- TIC 404736082.01: first published on 2026-12-11, [10.5281/zenodo.25075178](https://doi.org/10.5281/zenodo.25075178); measured again with the current program. Period 8.92651 days then, 8.92650 days now; radius 3.50 Earth radii then, 3.53 Earth radii now.
- TIC 404736082.91: first published on 2026-12-11, [10.5281/zenodo.25075178](https://doi.org/10.5281/zenodo.25075178); measured again with the current program. Period 31.76416 days then, 31.76406 days now; radius 3.67 Earth radii then, 3.62 Earth radii now.

![Folded light and single transits of TIC 404736082.01, period 8.92650 days](TIC-404736082.01_transit.svg)

![Folded light and single transits of TIC 404736082.91, period 31.76406 days](TIC-404736082.91_transit.svg)

## Who found it

- In the lists I searched, TIC 404736082.01 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by the Exoplanet Follow-up Observing Program (ExoFOP) user lafargamagro on 2026-08-27.
- In the lists I searched, TIC 404736082.91 was first listed by Lafarga and co-authors and Salinas and co-authors, as unlinked dips on 2026-03-25.

Earlier work was searched on 2026-12-10, before the first publication on 2026-12-11 ([10.5281/zenodo.25075178](https://doi.org/10.5281/zenodo.25075178)).

## Why these pass as planets

- Public TESS light curves show 8 dips of TIC 404736082.01 (8.92650 days) and 3 dips of TIC 404736082.91 (31.76406 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images rule out most nearby stars as the source of the dips: 1 of 2 for .91. The false-positive probability counts the other one.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.17 percent and 0.9 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2.8 %); Gaia's limits on unseen companions bring it down.
- El-Badry et al. (2021) list a possible companion 5.094 arcseconds away. Gaia sees two separate stars. This pair alone cannot tell me whether another star is hidden.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-404736082.json](TIC-404736082.json).
- Public light-curve file list: [TIC-404736082_light-curve-files.csv](TIC-404736082_light-curve-files.csv).
- Folded light and transit tables: [TIC-404736082.01_transit_folded_light.csv](TIC-404736082.01_transit_folded_light.csv) (the numbers of the picture), [TIC-404736082.01_folded-light.csv](TIC-404736082.01_folded-light.csv), [TIC-404736082.01_transits.csv](TIC-404736082.01_transits.csv), [TIC-404736082.91_transit_folded_light.csv](TIC-404736082.91_transit_folded_light.csv) (the numbers of the picture), [TIC-404736082.91_folded-light.csv](TIC-404736082.91_folded-light.csv), [TIC-404736082.91_transits.csv](TIC-404736082.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 404736082, Gaia DR3 and DR4 77946720050797696, 2MASS J02012460+1444222, WISE J020124.60+144421.2, TYC 0629-00760-1.
- Alternate spellings: TIC-404736082, TIC404736082.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
