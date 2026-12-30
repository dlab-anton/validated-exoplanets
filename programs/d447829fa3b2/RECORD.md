# The record of one star

Every program of the new pipeline reads and writes one folder: the record. It is what goes to GitHub. The short paper, the page there and the post are drawn from it by `tools/short`. Nothing is written twice by hand.

| File | Made by | Holds |
|---|---|---|
| `star.txt` | `tools/fetch` | the name that was asked for |
| `identity.json` | `tools/fetch` | every name of the star, place, motion, and from where each is known |
| `catalogues.json` | `tools/fetch` | the rows of Gaia, TIC, 2MASS and others, as the archive sent them, with address, time and checksum |
| `signals.json` | `tools/fetch` | each candidate: name, period, epoch, duration, depth, who listed it |
| `gaia_dr4_neighbours.csv`, `gaia_dr3_neighbours.csv`, `tic_neighbours.csv` | `tools/fetch` | all stars within 150 arcsec, nearest first |
| `exofop_NNN.json`, `answers/` | `tools/fetch` | every answer as it came. `answers/` is not copied to GitHub |
| `data/` | `tools/fetch` | light curves and pixel files. Not copied to GitHub: `data.json` says where each came from, with size and checksum. `full_images`: each sector of which the mission has no light curve but QLP has one, whether it was fetched, and for which signal |
| `followup.json`, `followup/` | `tools/followup` | images with their contrast curves, spectra, and every observation from the ground with what the observer wrote. The files of the observers are not copied to GitHub: `not_copied.csv` gives the address of each |
| `prior.json` | `tools/prior` | the search for earlier work: every source, its state, its proof. `hits[].against`: a source speaks against a planet without settling it, with its words. `to_read`: what only a person can judge; `members` names every paper of a group |
| `screening.json` | `tools/prior --screen` | an early end of the search for earlier work: the question, NOT A PLANET, NOT NEW or OPEN with the reasons, what was asked and what was not. No other program reads it as a search |
| `star.json` | `tools/star` | distance, dust, temperature, radius, mass of the star |
| `explanation.json` | `tools/explain` | which signals explain the light of the whole star: the ending of each (settled, open, one dip, not explained, not seen, not asked because the period is shorter than half a day, same as another, a wave of the star, second dips of another), how likely it is (`chance`, and `chance_of_error`, which is not rounded to 0 where the first is 1; both corrected for what the equation cannot weigh, and `honest` says what the equation alone gave and why), periods that count as the same (`same_clock`), its period and day, the other periods for the same dips with their chances (`others`), how likely each of its dips came only once (`came_once`), which dips come early or late (`swing_hours`), the sectors that speak against it (`against`), and dips that no list has (`DESIGN_CORE.md`). `tools/measure` begins there and has to end there |
| `planet_NN.json`, `planet_NN_chain.csv`, `planet_NN_fold.csv`, `planet_NN_model.csv` | `tools/measure` | the measured planet: fit, single transits, noise, images, neighbours. The last two are what a figure is drawn from |
| `fpp_NN.json`, `fpp_NN_trials.csv` | `tools/fpp` | the chance of another cause: every run, every trial, and what happens without each piece of evidence |
| `background.csv` | `tools/fpp` | background stars around the target, from Gaia, unless a file of TRILEGAL is there |
| `verdict.json` | `tools/verdict` | VALIDATED, CANDIDATE or FALSE POSITIVE by fixed rules, with every reason, and what the rules would say with one piece switched off (`switched_off`) |
| `words.json`, `words.program.json` | `tools/words`, then perhaps one writer | the text of the short paper. Every number is a mark that names its place here |
| `again.json` | `tools/again` | whether the finished repository says what its own files say |
| `public_odds_NN.json` | `tools/public_odds` | what the public TRICERATOPS says by itself about the same light and star, beside our odds |
| `how.json`, `status.json` | `tools/findings` | only in a public folder: which versions made it, who listed the signal first, which exam covers it; and whether something was corrected or withdrawn, when and why |
| `log.txt` | all | one line per step: program, version, start, seconds, result |

Rules for every program
- NN is the number of the candidate as the mission gives it (`01`, `02`).
- Layout of values: `{"values": {name: {"value", "err_plus", "err_minus", "unit", "how", "source"}}, "checks": [{"what", "state", "why", ...}]}`. An error that is not known is null and never 0. States of checks are OK, DIFFERS and NOT DONE. A part that could not be done says why. It is never an empty result.
- E-mail addresses are taken out of observers' notes, and the checksum of the original is kept. `followup/requests.json` keeps every request, and a second run asks only for what failed.
- A program can run again at any time. It takes what is there, keeps what did not change, and writes the same bytes from the same input.
- An answer of an archive is kept as it came, and only if it is whole (`archives.py`). A failed question is a failed question, never "nothing found".
- No program decides what another one is for. Only `tools/verdict` says what the signal is.
- Every value that a person reads later has its place here first.

- A planet seen in two or three transits may leave several periods. `periods` in `planet_NN.json` and `fpp_NN.json` lists each with its share of the chance, and `periods_left` counts them. While there is more than one, no table, headline or prediction prints one as the period: it is "one of N that fit" (`open_period` in `verdict.py`), and `result.json` has `one_of`. `values.period` is then the one that was fitted.
- `blind_NN.json`: did the search that was not told of the signal find it? `found` is true, false, or null where the search could not have found it (too few transits, or a period outside of its range). Null speaks neither for nor against.

## What `tools/verdict` reads by name

- `planet_NN.json` values: `signal_to_noise` (only where several lengths of the dip were tried: then this is the depth over its error, less what so many looks find by chance), `transits_used`, `depth_mean` with its error, `odd_even_sigma`, `eclipse_chance`, `eclipse_strongest_sigma`, `eclipse_strongest_depth`, `eclipse_orbits`, `stellar_density_from_transit_low` and `_high`, `star_density`, `neighbours_excluded`, `neighbours_not_excluded`, `neighbours_not_testable`, `offset_sigma`, `planet_radius`. Sectors with `cadence_s`. `neighbours`: one line for every star in the list, as the odds take the verdict of its pixels from there. A line with `beyond` is of a star too far and too faint to matter. It is in none of the counts, and no rule but the odds reads it. The checks "the lost light comes from the star" and "convergence of the joint fit" (then no size counts).
- `fpp_NN.json` values: `fpp`, `fpp_upper_95`, `nfpp`. `depends_on`: a list of `{"what", "kind", "fpp", "range", "sentence"}`. `kind` is "assumption" for a run where something is a little different, and "without evidence" for a run that leaves a piece of evidence out, and "against the data" for an assumption with which the light curve fits far worse. The check "first look" means that nothing may be said yet.
- `star.json`: the checks "star: signs of a companion" and "star: G against Ks".
- `followup.json` (or `followup_NN.json` for one planet): `observations`, each with `seen` ("on target", "not seen", "unclear", "not covered") `neighbours_in_aperture` (a number or null) and `depth_ratio` (against the depth from space). `companions`: every star that the archive lists beside the target, whichever image it belongs to. `images`, each with `contrast_curve` (a file of the record) and `companion` (what was seen, or null). An image without a row in the archive is built from its curve. Where nobody names the filter, `filter` is null and `filter_may_be` has those of the camera, and the odds keep the worst. `contrast_also_from`: a second curve of the same image, of which the poorer limit counts at each separation. `checks`, with `"serious": true` where an observation contradicts the planet. `contradictions` with `cleared_by`: a later note on the same night takes it back.
- `prior.json`: `code`, 0 complete, 2 a source that matters is missing, 3 somebody has already validated, confirmed or rejected the signal. `hits` with `what` "FALSE POSITIVE" for this signal.
