# TIC 350861890: 2 statistically validated planets, .91 (16.5698 days), .92 (9.0953 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: says in the noise rule that the signal came from my own search.

> Updated on 2026-12-31: corrected who listed the signal first.

TIC 350861890, 197 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 350861890.91 | 16.56985 | 2.34 | 2.3 % | 0.71 % | 0.37 % | validated |
| TIC 350861890.92 | 9.09525 | 1.33 | 7 % | 2.4 % | 1.3 % | validated |

![Folded light and single transits of TIC 350861890.91, period 16.56985 days](TIC-350861890.91_transit.svg)

![Folded light and single transits of TIC 350861890.92, period 9.09525 days](TIC-350861890.92_transit.svg)

## Who found it

- In the lists I searched, TIC 350861890.91 was first listed by Martinho and Valizadegan on 2025-12-10 in Zenodo record 17707413, and again by Gilmore in Zenodo record 23827668 on 2026-10-31.
- In the lists I searched, TIC 350861890.92 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-13.

A search of 42 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 49 dips of TIC 350861890.91 (16.56985 days) and 101 dips of TIC 350861890.92 (9.09525 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.37 percent and 1.3 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, false-positive probabilities rise to 5 percent and 62 percent, so neither signal would pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (2.3 % and 0.19 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (7 % and 0.85 % for a neighbouring star); pixel images and Gaia's limits on unseen companions bring it down.
- TIC 350861890.92 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 350861890.91, [Zenodo record 24076497](https://zenodo.org/records/24076497): their test gives a false-alarm chance of 3.8 per cent.
- TIC 350861890.91, [jaspreetpsingh1-creator/planet-hunt](https://github.com/jaspreetpsingh1-creator/planet-hunt): their revised estimate puts the dimming 5.2 arcseconds from the steady light centre.
- What I measure for TIC 350861890.91: false-positive probability 0.37 percent, nearby false-positive probability 0 percent, on-target probability 0.9997, signal-to-noise 19.3 sigma (`fpp_91.json`). All rules hold, also those for the odds.
- TIC 350861890.92, [jaspreetpsingh1-creator/planet-hunt](https://github.com/jaspreetpsingh1-creator/planet-hunt): their revised estimate puts the dimming 5.2 arcseconds from the steady light centre.
- What I measure for TIC 350861890.92: false-positive probability 1.3 percent, nearby false-positive probability 0 percent, on-target probability 0.9994, signal-to-noise 8.4 sigma (`fpp_92.json`). All rules hold, also those for the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-350861890.json](TIC-350861890.json).
- Public light-curve file list: [TIC-350861890_light-curve-files.csv](TIC-350861890_light-curve-files.csv).
- Folded light and transit tables: [TIC-350861890.91_transit_folded_light.csv](TIC-350861890.91_transit_folded_light.csv) (the numbers of the picture), [TIC-350861890.91_folded-light.csv](TIC-350861890.91_folded-light.csv), [TIC-350861890.91_transits.csv](TIC-350861890.91_transits.csv), [TIC-350861890.92_transit_folded_light.csv](TIC-350861890.92_transit_folded_light.csv) (the numbers of the picture), [TIC-350861890.92_folded-light.csv](TIC-350861890.92_folded-light.csv), [TIC-350861890.92_transits.csv](TIC-350861890.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 350861890, Gaia DR3 and DR4 5495613072747467392, 2MASS J06020148-5801400, WISE J060201.51-580140.0, TYC 8529-00805-1.
- Alternate spellings: TIC-350861890, TIC350861890.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 5, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
