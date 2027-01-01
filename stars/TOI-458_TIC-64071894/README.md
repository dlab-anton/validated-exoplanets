# TOI-458.01: a statistically validated planet, 3.0 Earth radii, 17.5289 days (TIC 64071894)

> Updated on 2026-12-31: named refereed odds from published vetting tables.

> Updated on 2027-01-01: corrected who first listed the signal.

TOI-458.01 is a statistically validated planet around TOI-458 (TIC 64071894), 77 parsecs away, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TOI-458.01 | 17.52892 | 2.98 | 2.6 % | 0.69 % | 0.41 % | validated |

![Folded light and single transits of TOI-458.01, period 17.52892 days](TOI-458.01_transit.svg)

## Who found it

- In the lists I searched, TOI-458.01 was first listed by Dolorous_Edd on Zooniverse on 2019-02-07 (UTC, https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/2110/812135?comment=1453445); newly validated here. Also listed by TESS project, 2019-02-08 (UTC); Cacciapuoti et al. 2022; Martinho and Valizadegan in Zenodo record 17707413, 2025-12-10 (UTC). The TESS mission's own signal search detected the signal too.

A search of 50 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). SIMBAD, Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why it passes as a planet

- Public TESS light curves show 9 repeating dips of TOI-458.01 every 17.52892 days.
- Two independent programs found the period from the light curves without using any target list. In a blind test with planted planets in TESS 2-minute light, 1 of 812 recovered periods was wrong.
- Telescope pixel images show that the dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.41 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure a mass. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- With public TRICERATOPS alone it would not pass (2.6 %); Gaia's limits on unseen companions bring it down.

## What others doubted, and what I found

- Giacalone et al. (January 2021, TESS sectors 1 to 26) gave TOI-458.01 a false-positive probability of 0.03 (limit 0.015) and a nearby one of 0.00134 (limit 0.001). I use 6 newer TESS sectors (2 to 9 transits, signal-to-noise ratio 5.1 to 14.3), pixel images excluding 6 neighbours, and Gaia companion limits.
- TOI-458.01, [The note of the TESS project on ExoFOP](https://exofop.ipac.caltech.edu/tess/): two stars share the same pixel, risking light from a neighbour.
- TOI-458.01, [Collier and Derfer (2026)](https://auto-fpp.com/): the odds of a false alarm came out above the limit.
- TOI-458.01, [The TESS mission's own search](https://archive.stsci.edu/tess/bulk_downloads/bulk_downloads_tce.html): the centre of the light seemed to move away from the star.
- TOI-458.01, [Cacciapuoti et al. (2022)](https://ui.adsabs.harvard.edu/abs/2022MNRAS.513..102C): their catalogue flags a faint or field star in the central pixel.
- TOI-458.01, [Guerrero et al. (2021)](https://ui.adsabs.harvard.edu/abs/2021ApJS..254...39G): two stars lie in the same pixel, risking light from a neighbour.
- TOI-458.01, [Osborn et al. (2020)](https://ui.adsabs.harvard.edu/abs/2020A%26A...633A..53O): the neural network gives a low score for a planet.
- TOI-458.01, [Tey et al. (2023)](https://ui.adsabs.harvard.edu/abs/2023AJ....165...95T): their vetters mostly called it eclipsing, and one of six called it junk.
- TOI-458.01, [Osborn et al. (2020)](https://ui.adsabs.harvard.edu/abs/2020A%26A...633A..53O): their neural network gave an average planet score of 0.044 and high unknown scores.
- TOI-458.01, [ad_astra](https://github.com/mariyaholic/ad_astra): an automated check came to no result or did not find the signal again.
- TOI-458.01, [Observer note 23547 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=64071894): its line-of-sight speed shifted by 89 metres per second between observations, lowering priority.
- TOI-458.01, [Observer note 701 on ExoFOP](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=64071894): two stars share the same pixel, so the neighbour still needs an eclipsing-pair check.
- TOI-458.01, [The International Variable Star Index](https://www.aavso.org/vsx/): the star varies in brightness by 0.05 magnitudes as it rotates.
- TOI-458.01, [ad_astra](https://github.com/mariyaholic/ad_astra): their automated check closed the signal over a non-positive depth, with missing headers.
- TOI-458.01, [The Bayesian Exoplanets catalogue](https://bayesianexoplanets.github.io): from the folded light alone, other causes came out above the limit.
- What I measure for TOI-458.01: false-positive probability 0.41 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 14.3 sigma (`fpp_01.json`). All rules hold, also those for the source of the light and the odds.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TOI-458_TIC-64071894.json](TOI-458_TIC-64071894.json).
- Public light-curve file list: [TOI-458_TIC-64071894_light-curve-files.csv](TOI-458_TIC-64071894_light-curve-files.csv).
- Folded light and transit tables: [TOI-458.01_transit_folded_light.csv](TOI-458.01_transit_folded_light.csv) (the numbers of the picture), [TOI-458.01_folded-light.csv](TOI-458.01_folded-light.csv), [TOI-458.01_transits.csv](TOI-458.01_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TOI-458, TIC 64071894, Gaia DR3 and DR4 5125649915628660480, 2MASS J02363258-2214424, WISE J023632.67-221442.1.
- Alternate spellings: TOI458, TIC-64071894, TIC64071894.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 3, updated 2027-01-01: corrected who first listed the signal; said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
