# TIC 120444365: 2 statistically validated planets, .91 (5.1482 days), .92 (22.1123 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: checked candidate listings, known planets and dip descriptions.

> Updated on 2027-01-02: corrected who first listed the signal.

TIC 120444365, 129 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 120444365.91 | 5.14817 | 2.09 | 3.4 % | 0.96 % | 0.52 % | validated |
| TIC 120444365.92 | 22.11229 | 2.54 | 2 % | 0.62 % | 0.35 % | validated |

![Folded light and single transits of TIC 120444365.91, period 5.14817 days](TIC-120444365.91_transit.svg)

![Folded light and single transits of TIC 120444365.92, period 22.11229 days](TIC-120444365.92_transit.svg)

## Who found it

- In the lists I searched, TIC 120444365.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- TIC 120444365.92 was not in any public candidate list I searched. Molina in Zenodo record 23508864 (2026) detected the signal. I know of no earlier report of it as a planet candidate.

A search of 49 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 19 dips of TIC 120444365.91 (5.14817 days) and 4 dips of TIC 120444365.92 (22.11229 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.52 percent and 0.35 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (3.4 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (2 %); Gaia's limits on unseen companions bring it down.
- One external automated catalogue flagged a signal here as doubtful without settling it.

## What others doubted, and what I found

- TIC 120444365.92, [Claybrook (2026)](https://zenodo.org/records/25737370): their false-positive chance was 2.3 per cent, and 12.9 per cent in another check.
- TIC 120444365.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a star 101.9 arcseconds away could mimic it, and their offset rating is 8.6.
- What I measure for TIC 120444365.92: false-positive probability 0.35 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.8 sigma (`fpp_92.json`). All rules hold, also those for the source of the light.
- TIC 120444365.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 120444365.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 120444365.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- TIC 120444365.91, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 120444365.91, [Claybrook (2026)](https://zenodo.org/records/25737370): their false-positive chance was 2.3 per cent, and 12.9 per cent in another check.
- TIC 120444365.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a star 101.9 arcseconds away could mimic it, and their offset rating is 8.6.
- What I measure for TIC 120444365.91: false-positive probability 0.52 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 11.8 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-120444365.json](TIC-120444365.json).
- Public light-curve file list: [TIC-120444365_light-curve-files.csv](TIC-120444365_light-curve-files.csv).
- Folded light and transit tables: [TIC-120444365.91_transit_folded_light.csv](TIC-120444365.91_transit_folded_light.csv) (the numbers of the picture), [TIC-120444365.91_folded-light.csv](TIC-120444365.91_folded-light.csv), [TIC-120444365.91_transits.csv](TIC-120444365.91_transits.csv), [TIC-120444365.92_transit_folded_light.csv](TIC-120444365.92_transit_folded_light.csv) (the numbers of the picture), [TIC-120444365.92_folded-light.csv](TIC-120444365.92_folded-light.csv), [TIC-120444365.92_transits.csv](TIC-120444365.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: TIC 120444365, Gaia DR3 and DR4 4995962239959504256, 2MASS J00040729-4142335, WISE J000407.31-414234.0, APASS 19673251.
- Alternate spellings: TIC-120444365, TIC120444365.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
