# TOI-5493: 2 statistically validated planets, .02 (9.4045 days), .91 (1.9526 days) (TIC 468979441)

> Updated on 2026-12-30: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-30: added signal 02.

> Updated on 2026-12-31: added known planets from NASA Exoplanet Archive.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

TOI-5493 (EPIC 211265282, TIC 468979441), 221 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia. I first published TOI-5493.91 in December 2026 (DOI below) and measure it again here with one program; nothing here is a new discovery.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5493.02 | 9.40454 | 2.40 | 2.7 % | 0.96 % | 0.47 % | validated |
| TOI-5493.91 | 1.95259 | 1.50 | 7.3 % | 2.8 % | 1.2 % | validated |

- TOI-5493.91: first published on 2026-12-08, [10.5281/zenodo.24969501](https://doi.org/10.5281/zenodo.24969501); measured again with the current program. Period 1.95259 days then, 1.95259 days now; radius 1.61 Earth radii then, 1.50 Earth radii now.

![Folded light and single transits of TOI-5493.02, period 9.40454 days](TOI-5493.02_transit.svg)

![Folded light and single transits of TOI-5493.91, period 1.95259 days](TOI-5493.91_transit.svg)

## Who found it

- In the lists I searched, TOI-5493.02 was first listed by TESS project on 2022-04-20.
- In the lists I searched, TOI-5493.91 was first listed by the Bayesian Exoplanets catalogue on 2026-09-24.

Another planet of this star is already known: TOI-5493 b, 14.56 days (Collier et al. 2026).

A search of 50 public lists and archives on 2026-12-29 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, DataCite, Semantic Scholar, DACE and Gemini did not answer on 2026-12-29. Earlier work was searched on 2026-12-03, before the first publication on 2026-12-08 ([10.5281/zenodo.24969501](https://doi.org/10.5281/zenodo.24969501)).

## Why these pass as planets

- Public TESS light curves show 17 dips of TOI-5493.02 (9.40454 days) and 78 dips of TOI-5493.91 (1.95259 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.47 percent and 1.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (2.7 %); Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (7.3 %); Gaia's limits on unseen companions bring it down.
- TOI-5493.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TOI-5493.02, [Machine-learned rankings of open TESS candidates](https://zenodo.org/records/25532749), [ExoMiner++ 2.0](https://zenodo.org/records/18355195): the score for a planet is low or unsure.
- TOI-5493.02, [The catalogue of the fast box search](https://zenodo.org/records/24093964): their automated check rejects it for a shifted light centre and weak signal.
- TOI-5493.02, [Collier and Derfer (2026)](https://auto-fpp.com/): odd and even transits seemed unequally deep.
- TOI-5493.02, [macrogrants/skydex](https://github.com/macrogrants/skydex): image asymmetry of 0.1889 hints at an unresolved companion, though other checks look single.
- TOI-5493.02, [Claybrook (2026)](https://zenodo.org/records/25737370): their study put the false-positive chance at 17 per cent in one test.
- TOI-5493.02, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-5493.02: false-positive probability 0.47 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 12.1 sigma (`fpp_02.json`). All rules hold, also those for odd and even transits, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5493_TIC-468979441.json](TOI-5493_TIC-468979441.json).
- Public light-curve file list: [TOI-5493_TIC-468979441_light-curve-files.csv](TOI-5493_TIC-468979441_light-curve-files.csv).
- Folded light and transit tables: [TOI-5493.02_transit_folded_light.csv](TOI-5493.02_transit_folded_light.csv) (the numbers of the picture), [TOI-5493.02_folded-light.csv](TOI-5493.02_folded-light.csv), [TOI-5493.02_transits.csv](TOI-5493.02_transits.csv), [TOI-5493.91_transit_folded_light.csv](TOI-5493.91_transit_folded_light.csv) (the numbers of the picture), [TOI-5493.91_folded-light.csv](TOI-5493.91_folded-light.csv), [TOI-5493.91_transits.csv](TOI-5493.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-5493, EPIC 211265282, TIC 468979441, Gaia DR3 and DR4 599682785775732480, 2MASS J08343365+0902073.
- Alternate spellings: TOI5493, EPIC-211265282, EPIC211265282, TIC-468979441, TIC468979441.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 7, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
