# TIC 29778632: 2 statistically validated planets, .93 (9.6994 days), .91 (25.6294 days)

TIC 29778632, 402 parsecs away, has 2 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 29778632.91 | 25.62943 | 4.36 | 0.61 % | 0.29 % | 0.18 % | validated |
| TIC 29778632.93 | 9.69944 | 2.72 | 0.37 % | 0.16 % | 0.097 % | validated |

![Folded light and single transits of TIC 29778632.91, period 25.62943 days](TIC-29778632.91_transit.svg)

![Folded light and single transits of TIC 29778632.93, period 9.69944 days](TIC-29778632.93_transit.svg)

## Who found it

- In the lists I searched, TIC 29778632.91 was first listed by Martinho and Valizadegan in Zenodo record 17707413 on 2025-12-10.
- In the lists I searched, TIC 29778632.93 was first listed by eumemic/exoplanets on GitHub on 2026-10-14.

A search of 43 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 36 dips of TIC 29778632.91 (25.62943 days) and 79 dips of TIC 29778632.93 (9.69944 days).
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.18 percent and 0.097 percent. Full rule results are in [RULES.md](RULES.md).
- Without the pixel-image check, both signals still have false-positive probabilities of 0.28 percent and 0.105 percent and pass validation.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- TIC 29778632 shows one more signal, at 16.8433 days. I do not validate it here. Jordan Craig withdrew a candidate at this period on 2026-12-19 ([Zenodo record 25420739](https://doi.org/10.5281/zenodo.25420739)): a pixel test there puts the dip most likely on the faint star TIC 684858859. That star is 110 arcseconds away. It cannot make the dips of the validated planets. The light of .91 is lost 3.6 ± 1.4 arcseconds from TIC 29778632, and TIC 684858859 would need 56 times its light in my aperture for this dip. The light of .93 is lost 6.2 ± 3.0 arcseconds from TIC 29778632, and TIC 684858859 would need 22 times its light in my aperture for this dip.

## What others doubted, and what I found

- TIC 29778632.93, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/products/measurements_allsky.csv>) (6 findings, one shown): chance the dip is on this star 0.8, below my limit of about 0.9933. Shift in the image 7.8 arcseconds. Distance to the nearest possible source 44.35 arcseconds. ([source](record/finding_sources.json))
- What I measure for TIC 29778632.93: chance of another cause 0.0973%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. Shift in the pixel image 6.181 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). ([source](record/finding_sources.json))

TIC 29778632.93 — 11 more findings (2 works) could count against it: the chance of another cause, the place of the dip and neighbouring stars. My own measurements answer each one. 8 more list it or say less than my own data. ([record](record/doubts.json))
- TIC 29778632.91, [eumemic/exoplanets](<https://github.com/eumemic/exoplanets/blob/e2eee928fd62/results_public/candidates_allsky.csv>) (4 findings, one shown): chance the dip is on this star 0.8, below my limit of about 0.9933. Shift in the image 7.8 arcseconds. Distance to the nearest possible source 44.35 arcseconds. ([source](record/finding_sources.json))
- What I measure for TIC 29778632.91: chance of another cause 0.1789%, below my limit of 1.5%. Chance of a nearby source 0%, below my limit of 0.1%. Shift in the pixel image 3.622 arcseconds. Chance the dip is on this star 1, above the threshold for a clear location (about 0.9933). ([source](record/finding_sources.json))

TIC 29778632.91 — 2 more findings (2 works) could count against it: the chance of another cause. My own measurements answer each one. 5 more list it or say less than my own data. ([record](record/doubts.json))
- TIC 29778632.91 — One more test is shown and does not decide: the even transits do not come exactly halfway between the odd ones (see `RULES.md`). The pull of another planet can do this. So can a pair of stars at twice the period, and the odds count such pairs.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-29778632.json](TIC-29778632.json).
- Public light-curve file list: [TIC-29778632_light-curve-files.csv](TIC-29778632_light-curve-files.csv).
- Folded light and transit tables: [TIC-29778632.91_transit_folded_light.csv](TIC-29778632.91_transit_folded_light.csv) (the numbers of the picture), [TIC-29778632.91_folded-light.csv](TIC-29778632.91_folded-light.csv), [TIC-29778632.91_transits.csv](TIC-29778632.91_transits.csv), [TIC-29778632.93_transit_folded_light.csv](TIC-29778632.93_transit_folded_light.csv) (the numbers of the picture), [TIC-29778632.93_folded-light.csv](TIC-29778632.93_folded-light.csv), [TIC-29778632.93_transits.csv](TIC-29778632.93_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 29778632, Gaia DR3 and DR4 4668621621028782976, 2MASS J04191719-6718011, WISE J041917.24-671801.1, APASS 32424953.
- Alternate spellings: TIC-29778632, TIC29778632.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
