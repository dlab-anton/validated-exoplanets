# EPIC 249361250: 2 statistically validated planets, .91 (12.2760 days), .92 (17.8674 days) (TIC 371223580)

EPIC 249361250 (TIC 371223580), 308 parsecs away, has 2 statistically validated planets, tested with public data from K2 and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| EPIC 249361250.91 | 12.27601 | 1.87 | 3.6 % | 1.6 % | 0.92 % | validated |
| EPIC 249361250.92 | 17.86742 | 1.90 | 3.2 % | 1.4 % | 0.87 % | validated |

![Folded light and single transits of EPIC 249361250.91, period 12.27601 days](EPIC-249361250.91_transit.svg)

![Folded light and single transits of EPIC 249361250.92, period 17.86742 days](EPIC-249361250.92_transit.svg)

## Who found it

- In the lists I searched, EPIC 249361250.91 was first listed by the Marion Survey (Jason Peyton) on GitHub on 2026-12-25 (UTC); newly validated here.
- In the lists I searched, EPIC 249361250.92 was first listed by the Marion Survey (Jason Peyton) on GitHub on 2026-12-25 (UTC); newly validated here.

A search of 45 public lists and archives on 2026-12-31 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). OpenAlex, HAL, NASA Technical Reports Server, DataCite, Europe PMC, Semantic Scholar, ESO, DACE and Gemini did not answer on 2026-12-31.

## Why these pass as planets

- Public K2 light curves show 7 dips of EPIC 249361250.91 (12.27601 days) and 5 dips of EPIC 249361250.92 (17.86742 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in K2 light, 1 of 1693 recovered periods was wrong.
- Light curves measured in apertures of several sizes show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.92 percent and 0.87 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- For .91: with public TRICERATOPS alone it would not pass (3.6 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (3.2 %); Gaia's limits on unseen companions bring it down.
- EPIC 249361250.91 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found


EPIC 249361250.92 — 11 more findings (3 works) could count against it: the chance of another cause and the place of the dip. My own measurements answer each one. Chance of another cause 0.8714%, below my limit of 1.5%. Shift in the pixel image not measured. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). ([record](record/doubts.json))

EPIC 249361250.91 — 7 more findings (3 works) could count against it: the chance of another cause. My own measurements answer each one. Chance of another cause 0.9247%, below my limit of 1.5%. ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/4209a4bd0966/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [EPIC-249361250_TIC-371223580.json](EPIC-249361250_TIC-371223580.json).
- Public light-curve file list: [EPIC-249361250_TIC-371223580_light-curve-files.csv](EPIC-249361250_TIC-371223580_light-curve-files.csv).
- Folded light and transit tables: [EPIC-249361250.91_transit_folded_light.csv](EPIC-249361250.91_transit_folded_light.csv) (the numbers of the picture), [EPIC-249361250.91_folded-light.csv](EPIC-249361250.91_folded-light.csv), [EPIC-249361250.91_transits.csv](EPIC-249361250.91_transits.csv), [EPIC-249361250.92_transit_folded_light.csv](EPIC-249361250.92_transit_folded_light.csv) (the numbers of the picture), [EPIC-249361250.92_folded-light.csv](EPIC-249361250.92_folded-light.csv), [EPIC-249361250.92_transits.csv](EPIC-249361250.92_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/4209a4bd0966/src/astronomy/again.py) (`python3 ../../programs/4209a4bd0966/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/4209a4bd0966/src/astronomy/twice.py --odds .` (or [twice](../../programs/4209a4bd0966/tools/twice)).
- Star identifiers: EPIC 249361250, TIC 371223580, Gaia DR3 and DR4 6251302604159482240, 2MASS J15190825-2334073, WISE J151908.24-233407.3.
- Alternate spellings: EPIC-249361250, EPIC249361250, TIC-371223580, TIC371223580.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from K2 and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 2 planets. Earlier versions remain in the repository log.
