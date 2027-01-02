# TOI-5749.01: a statistically validated planet, 15.3 Earth radii, 5.4328 days (TIC 387329912)

TOI-5749.01 is a statistically validated planet around TOI-5749 (TIC 387329912), 594 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-5749.01 | 5.43279 | 15.32 | 0.071 % | 0.043 % | below 0.0001 % | validated |

I use Gaia Data Release 4 (DR4) and the International Astronomical Union (IAU) boundary.

TOI-5749.01 has 15.32 Earth radii. From 8 Earth radii on, size alone does not tell a planet from a brown dwarf or a small star. So I need a limit on its mass. The NASA Exoplanet Archive lists planets up to 30 Jupiter masses ([Christiansen et al. 2025](https://doi.org/10.3847/PSJ/ade3c2)).

TOI-5749.01. Because giant planets, brown dwarfs, and small stars overlap in size above 8 Earth radii, transit odds alone cannot separate them. Using Gaia DR4 epoch radial velocities on a circular orbit (with host-star mass at +1σ), I place a 3σ upper mass limit below 30 Jupiter masses, within the NASA Exoplanet Archive planetary ceiling, though above the 13 Jupiter-mass IAU deuterium-burning boundary, and report the residual probability of a heavier or eccentric companion. The limit is 18.78 Jupiter masses. Including eccentric orbits, the probability of at least 30 Jupiter masses is 1.5e-08.

![Folded light and single transits of TOI-5749.01, period 5.43279 days](TOI-5749.01_transit.svg)

## Who found it

- In the lists I searched, TOI-5749.01 was first listed by the TESS project on 2022-09-01 (UTC); newly validated here. Also listed by Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC); Zenodo record 25434933, 2026-12-20 (UTC); Zenodo record 25446286, 2026-12-20 (UTC); 1 more in the star's record. The TESS mission's own signal search detected the signal too.

A search of 48 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, OpenAlex, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 69 repeating dips of TOI-5749.01 every 5.43279 days.
- Two independent programs found the period from the light curves without using any target list.
- TOI-5749.01 has the size of a giant planet. In a blind test with planted giant planets in TESS light, 1 of 1643 recovered periods was wrong. In another blind test my rules stopped the false giants, but they stop many real ones too ([RULES.md](RULES.md)).
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of below 0.0001 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.
- Without the pixel-image check, TOI-5749.01 still has a false-positive probability of below 0.0001 percent and passes validation.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.

## What others doubted, and what I found


TOI-5749.01 — 1 more finding (1 work) could count against it: a companion. My own measurements answer it. Gaia motion error for one star 0.9455, below my limit of 1.4. 33 Gaia speeds with a median of -37.46 kilometres per second. The speeds are consistent with the timing of the dips (fitted swing 0.1408 ± 0.452 kilometres per second). ([record](record/doubts.json))

## Use of AI

Claude (Anthropic), Gemini (Google) and Codex (OpenAI) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ce31ddf8fef5/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-5749_TIC-387329912.json](TOI-5749_TIC-387329912.json).
- Public light-curve file list: [TOI-5749_TIC-387329912_light-curve-files.csv](TOI-5749_TIC-387329912_light-curve-files.csv).
- Folded light and transit tables: [TOI-5749.01_transit_folded_light.csv](TOI-5749.01_transit_folded_light.csv) (the numbers of the picture), [TOI-5749.01_folded-light.csv](TOI-5749.01_folded-light.csv), [TOI-5749.01_transits.csv](TOI-5749.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ce31ddf8fef5/src/astronomy/again.py) (`python3 ../../programs/ce31ddf8fef5/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ce31ddf8fef5/src/astronomy/twice.py --odds .` (or [twice](../../programs/ce31ddf8fef5/tools/twice)).
- Star identifiers: TOI-5749, TIC 387329912, Gaia DR3 and DR4 2247206157184742528, 2MASS J20394898+6843122, WISE J203949.00+684312.5.
- Alternate spellings: TOI5749, TIC-387329912, TIC387329912.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 1, updated 2027-01-02: initial statistical validation of 1 planet. Earlier versions remain in the repository log.
