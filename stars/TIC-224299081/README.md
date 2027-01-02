# TIC 224299081: 2 statistically validated planets, .91 (5.2209 days), .02 (21.0588 days)

> Updated on 2027-01-02: corrected who first listed the signal.

TIC 224299081, 269 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 224299081.02 | 21.05885 | 4.56 | 5.7 % | 2.7 % | 1.4 % | validated |
| TIC 224299081.91 | 5.22086 | 2.30 | 2.2 % | 0.88 % | 0.48 % | validated |

![Folded light and single transits of TIC 224299081.02, period 21.05885 days](TIC-224299081.02_transit.svg)

![Folded light and single transits of TIC 224299081.91, period 5.22086 days](TIC-224299081.91_transit.svg)

## Who found it

- TIC 224299081.02 was also reported by the Exoplanet Follow-up Observing Program (ExoFOP) user eisner (2022) and ExoFOP (date unknown). The order of the reports is unknown. bayesianexoplanets/bayesianexoplanets.github.io on GitHub (2026), eumemic/exoplanets on GitHub (2026) and Brown in Zenodo record 23285522 (2026) detected the signal too.
- TIC 224299081.91 was not in any public candidate list I searched. eumemic/exoplanets on GitHub (2026) detected the signal. I know of no earlier report of it as a planet candidate.

A search of 47 public lists and archives on 2026-12-28 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar, SOPHIE, ELODIE and Gemini did not answer on 2026-12-28.

## Why these pass as planets

- Public TESS light curves show 5 dips of TIC 224299081.02 (21.05885 days) and 26 dips of TIC 224299081.91 (5.22086 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 1.4 percent and 0.48 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from ExoFOP (such as high-resolution images or spectra).
- An unseen companion star could still change the planet radius or refute the validation.
- For .02: with public TRICERATOPS alone it would not pass (5.7 % and 0.52 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .91: with public TRICERATOPS alone it would not pass (2.2 %); Gaia's limits on unseen companions bring it down.
- TIC 224299081.02 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found


TIC 224299081.91 — 4 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 0.4803%, below my limit of 1.5%. 5 more list it or say less than my own data. ([record](record/doubts.json))

TIC 224299081.02 — 4 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 1.365%, below my limit of 1.5%. 5 more list it or say less than my own data. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4a8a563e39dd/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-224299081.json](TIC-224299081.json).
- Public light-curve file list: [TIC-224299081_light-curve-files.csv](TIC-224299081_light-curve-files.csv).
- Folded light and transit tables: [TIC-224299081.02_transit_folded_light.csv](TIC-224299081.02_transit_folded_light.csv) (the numbers of the picture), [TIC-224299081.02_folded-light.csv](TIC-224299081.02_folded-light.csv), [TIC-224299081.02_transits.csv](TIC-224299081.02_transits.csv), [TIC-224299081.91_transit_folded_light.csv](TIC-224299081.91_transit_folded_light.csv) (the numbers of the picture), [TIC-224299081.91_folded-light.csv](TIC-224299081.91_folded-light.csv), [TIC-224299081.91_transits.csv](TIC-224299081.91_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4a8a563e39dd/src/astronomy/again.py) (`python3 ../../programs/4a8a563e39dd/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4a8a563e39dd/src/astronomy/twice.py --odds .` (or [twice](../../programs/4a8a563e39dd/tools/twice)).
- Star identifiers: TIC 224299081, TOI-5619, Gaia DR3 and DR4 1574305388878120320, 2MASS J12220120+5533342, WISE J122201.12+553334.3.
- Alternate spellings: TIC-224299081, TIC224299081, TOI5619.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 2, updated 2027-01-02: corrected who first listed the signal. Earlier versions remain in the repository log.
