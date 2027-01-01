# TIC 350475802: 3 statistically validated planets, .91 (2.3714 days), .92 (4.4452 days), .93 (1.3917 days)

> Updated on 2026-12-31: corrected who listed the signal first.

> Updated on 2026-12-31: added Gaia's single velocity measurements of the star; checked candidate listings, known planets and dip descriptions.

TIC 350475802 (EPIC 201976005), 197 parsecs away, has 3 statistically validated planets, tested with public data from the Transiting Exoplanet Survey Satellite (TESS) and Gaia.

| Planet | Period (days) | Radius (Earth radii) | Public FPP | Gaia-limits FPP | Full FPP | Status |
|---|---|---|---|---|---|---|
| TIC 350475802.91 | 2.37137 | 2.18 | 3.6 % | 1.2 % | 0.63 % | validated |
| TIC 350475802.92 | 4.44520 | 2.31 | 3.4 % | 1.3 % | 0.68 % | validated |
| TIC 350475802.93 | 1.39172 | 1.92 | 5.8 % | 2.3 % | 1.2 % | validated |

![Folded light and single transits of TIC 350475802.91, period 2.37137 days](TIC-350475802.91_transit.svg)

![Folded light and single transits of TIC 350475802.92, period 4.44520 days](TIC-350475802.92_transit.svg)

![Folded light and single transits of TIC 350475802.93, period 1.39172 days](TIC-350475802.93_transit.svg)

## Who found it

- In the lists I searched, TIC 350475802.91 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 350475802.92 was first listed by eumemic/exoplanets on GitHub on 2026-10-09.
- In the lists I searched, TIC 350475802.93 was first listed by AClaybrook/tess-planet-candidates on GitHub on 2026-12-15.

A search of 52 public lists and archives on 2026-12-30 found no earlier validation. I count separate searches within one archive here. Full results are in [record/prior.json](record/prior.json). Semantic Scholar and Gemini did not answer on 2026-12-30.

## Why these pass as planets

- Public TESS light curves show 135 repeating dips across 3 signals, with periods from 1.39172 to 4.44520 days.
- Two independent programs found each period from the light curves without using any target list. In a blind test with planted planets in TESS light, 0 of 941 recovered periods were wrong.
- Telescope pixel images show that each dip comes from this star, not from a nearby star.
- TRICERATOPS (a statistical validation program) estimates a false-positive probability of 0.63 percent to 1.2 percent. All 24 validation rules pass ([RULES.md](RULES.md)). I count only the rules that apply to this mission and the available data.

## What is not established

- I did not measure planet masses. Statistical validation is not dynamical confirmation.
- This work has not been reviewed by referees for a journal.
- I used no observer uploads from the Exoplanet Follow-up Observing Program (ExoFOP), such as high-resolution images or spectra.
- An unseen companion star could still change the planet radius or refute the validation.
- Gaia's summary says that the star's velocity varies (the test of Katz et al. 2023). One of its 30 single speeds makes that (108.5 ± 7.7 km/s, 88 km/s from the others); the other 29 agree within their errors (goodness −0.3; a star varies above 4). So I do not take it for a sign of a companion.
- For .91: with public TRICERATOPS alone it would not pass (3.6 %); Gaia's limits on unseen companions bring it down.
- For .92: with public TRICERATOPS alone it would not pass (3.4 %); Gaia's limits on unseen companions bring it down.
- For .93: with public TRICERATOPS alone it would not pass (5.8 %); Gaia's limits on unseen companions bring it down.
- TIC 350475802.93 passes below 1.5 percent only through an unpublished step that checks Gaia epoch positions for orbits of unseen companions.

## What others doubted, and what I found

- TIC 350475802.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets), [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 350475802.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 350475802.91, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 350475802.91, [Patil (2026)](https://zenodo.org/records/25014343): their search rejected the signal as weak at 8.8 times the noise.
- TIC 350475802.91, [Claybrook (2026)](https://zenodo.org/records/25648885), [AClaybrook/tess-planet-candidates](https://github.com/AClaybrook/tess-planet-candidates): scattered speed measurements and the star’s image shape hint at a companion.
- TIC 350475802.91, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test is not clear.
- TIC 350475802.91, [Faschian (2026)](https://arxiv.org/abs/2612.26493): the odds of a false alarm lie above the limit, and the signal is weak.
- TIC 350475802.91, [Tannenbaum Media](https://exofop.ipac.caltech.edu/tess/edit_obsnotes.php?id=350475802): a companion within 1.5 arcseconds remains possible without sharper images.
- TIC 350475802.91, [Faschian (2026)](https://arxiv.org/abs/2612.26493): without sharper images, an unseen companion could still be a source of a false alarm.
- TIC 350475802.91, [Faschian (2026)](https://arxiv.org/abs/2612.26493): their false-alarm estimate was 3.7 per cent without sharp imaging.
- What I measure for TIC 350475802.91: false-positive probability 0.63 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.8 sigma (`fpp_91.json`). All rules hold, also those for the source of the light, the strength of the signal, the odds and the shape of the transit.
- TIC 350475802.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the centre of the light seemed to move away from the star.
- TIC 350475802.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): the signal is weak, and the centre of the light lies a few arcseconds away.
- TIC 350475802.92, [eumemic/exoplanets](https://github.com/eumemic/exoplanets): a neighbouring star is close enough to be the source of the dip.
- TIC 350475802.92, [Claybrook (2026)](https://zenodo.org/records/25648885): the odds of a false alarm came out above the limit.
- TIC 350475802.92, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test was unclear, and speed measurements and image shape hinted at a companion.
- TIC 350475802.92, [AClaybrook/tess-planet-candidates](https://github.com/AClaybrook/tess-planet-candidates): scattered speed measurements and the star’s image shape hint at a companion.
- TIC 350475802.92, [Faschian (2026)](https://arxiv.org/abs/2612.26493): without sharper images, an unseen companion could still be a source of a false alarm.
- TIC 350475802.92, [Faschian (2026)](https://arxiv.org/abs/2612.26493): their false-alarm estimate was 3.7 per cent without sharp imaging.
- What I measure for TIC 350475802.92: false-positive probability 0.68 percent, nearby false-positive probability 0 percent, on-target probability 1.0000, signal-to-noise 8.4 sigma (`fpp_92.json`). All rules hold, also those for the source of the light, the strength of the signal, the odds and the shape of the transit.
- TIC 350475802.93, [Claybrook (2026)](https://zenodo.org/records/25648885), [Planet Candidates](https://zenodo.org/records/25737370), [AClaybrook/tess-planet-candidates](https://github.com/AClaybrook/tess-planet-candidates): scattered speed measurements and the star’s image shape hint at a companion.
- TIC 350475802.93, [Claybrook (2026)](https://zenodo.org/records/25648885): their pixel test was unclear, and speed measurements and image shape hinted at a companion.
- TIC 350475802.93, [TESS and Kepler Exoplanet Candidates Catalog](https://zenodo.org/records/25696169) ([another record](https://zenodo.org/records/25752370)), [bapoliss/exoplanet-candidates](https://github.com/bapoliss/exoplanet-candidates): their 6.3 per cent false-alarm chance comes mostly from a planet around an unseen companion.
- TIC 350475802.93, [Faschian (2026)](https://arxiv.org/abs/2612.26493): without sharper images, an unseen companion could still be a source of a false alarm.
- TIC 350475802.93, [Faschian (2026)](https://arxiv.org/abs/2612.26493): their false-alarm estimate was 3.7 per cent without sharp imaging.
- What I measure for TIC 350475802.93: false-positive probability 1.2 percent, nearby false-positive probability 0 percent, on-target probability 0.9962, signal-to-noise 7.9 sigma (`fpp_93.json`). All rules hold, also those for the source of the light and the shape of the transit.

## Use of AI

Claude (Anthropic) and Gemini (Google) worked on the derivations, wrote and tested the programs, and drafted the text. Fixed programs with published rules decided every result; no AI model decides on a planet. The method was derived mathematically. Several AI agents then checked the derivation, the programs and the results independently of each other. I did not rerun the code or work through the steps in person.

The equations and published sources behind the rules are in [RULES.md](RULES.md) and [basis.json](../../programs/ee5be0c3caad/src/astronomy/basis.json).

## Check it

- Full rules table, all measurements, and star details: [RULES.md](RULES.md) and [TIC-350475802.json](TIC-350475802.json).
- Public light-curve file list: [TIC-350475802_light-curve-files.csv](TIC-350475802_light-curve-files.csv).
- Folded light and transit tables: [TIC-350475802.91_transit_folded_light.csv](TIC-350475802.91_transit_folded_light.csv) (the numbers of the picture), [TIC-350475802.91_folded-light.csv](TIC-350475802.91_folded-light.csv), [TIC-350475802.91_transits.csv](TIC-350475802.91_transits.csv), [TIC-350475802.92_transit_folded_light.csv](TIC-350475802.92_transit_folded_light.csv) (the numbers of the picture), [TIC-350475802.92_folded-light.csv](TIC-350475802.92_folded-light.csv), [TIC-350475802.92_transits.csv](TIC-350475802.92_transits.csv), [TIC-350475802.93_transit_folded_light.csv](TIC-350475802.93_transit_folded_light.csv) (the numbers of the picture), [TIC-350475802.93_folded-light.csv](TIC-350475802.93_folded-light.csv), [TIC-350475802.93_transits.csv](TIC-350475802.93_transits.csv).
- Recheck all values from local files (Python 3.12+ only): run [again.py](../../programs/ee5be0c3caad/src/astronomy/again.py) (`python3 ../../programs/ee5be0c3caad/src/astronomy/again.py .`).
- Repeat the published false-positive probability and verdict from the package and public archives in one command: `python3 ../../programs/ee5be0c3caad/src/astronomy/twice.py --odds .` (or [twice](../../programs/ee5be0c3caad/tools/twice)).
- Star identifiers: TIC 350475802, EPIC 201976005, Gaia DR3 and DR4 3911885595068731520, 2MASS J11475552+0904252, WISE J114755.48+090425.1.
- Alternate spellings: TIC-350475802, TIC350475802, EPIC-201976005, EPIC201976005.

Author: Anton Wilhelm Doos. Licence: CC-BY-4.0 (results); MIT (programs in `../../programs/`). Public data from TESS and Gaia (European Space Agency Gaia Data Processing and Analysis Consortium); candidate lists from ExoFOP and NASA.

Written in the format that Askully suggests (askully.org).

Version 4, updated 2027-01-01: said that a first listing is the first in the lists I searched. Earlier versions remain in the repository log.
