# The honesty exam: are the periods that we release right?

Written 27 December 2026, before any light of the pool was read by a program or a person. Later changes are added at the end with their reason, never made silently.

**Frozen: 2026-12-27T20:45:35Z, last step 8d6f8d1617c5970bb12c63c6d2416b3a850756a808042ed6873b854878c65408**

**Time of the seed: 2026-12-27T21:51:00Z, round 35201632**

Both are filled in by honest/freeze_all.py, which also adds the fingerprints at the end of this page.

## Question

C releases a period if it is settled and its corrected chance of error is below 1 per cent. **Are really fewer than 1 in 100 of them wrong?**

C finds nothing that B does not find. So nothing is asked about finding.

| Part of C | What it is | State |
|---|---|---|
| B | d1936ef, finds and settles (programs/B) | frozen |
| A | 8af3eb8, the old rules, blind on the same light (programs/A) | frozen |
| Last step | experiments/honest: corrects B's chance by the strength without the strongest dip, by closeness to a sibling's period, and by whether A settles the same period | **its law is refitted from the planting run, then frozen** (honest/freeze_all.py) |

If B is replaced by a faster program that gives the same answers to the last digit, it counts as the same version. The proof and the hash of that program are written here before the freeze.

**Done on 28 December 2026, 02:05, before the freeze:** programs/B is fastB_5 = d1936ef with the speed commits up to 7fac409. The whole answer, every number, is the same as that of d1936ef on 30 of 30 old stars at home (the three largest among them) and on 30 of 30 planted lights on the server's processor (AMD EPYC-Genoa). One line is different in effect: a light without any brightening made d1936ef stop with an error (numpy.repeat of an empty list) and gave no answer; that was 10 of 2,348 planted old lights. It is mended (experiments/fast/fastB_5/NOTE). It can only turn "no answer" into an answer.

**First freeze void, 28 December 2026, 02:50 (Bangkok time).** The plan was frozen at 19:38 UTC of 27 December with the seed of 20:46 UTC. More than an hour before that seed the author of fastB_2 to fastB_5 found an error in it: the C function that asks whether a period can be strong enough read one row beyond its table where a period fits 256 times into the span. It can crash or leave out a few periods near 1/256 of the span. The start was stopped; no seed was fetched, nothing was planted, no program read light of the pool. That first plan and its fingerprints are kept (honest/PLAN_HONEST_1_void.md, honest/FROZEN_1_void.json).

programs/B is now fastB_6 = commit 7e89b1f: fastB_5 with this one mend. gcc's checks for memory and undefined behaviour find nothing in 16 lights of all kinds, and the whole answer is the same as that of d1936ef on 30 of 30 old stars. Of the 2,348 planted old lights from which the law of C was learned, 792 could have been touched by the error; they were run again with fastB_6: 792 of 792 answers are the same to the last digit. So the law is unchanged. It was fitted when 2,337 of the 2,348 runs of A were there; the 11 late ones are not in it.

## Stars

All 1,478 stars of exam2_pool that can be read, each once: 860 hosts and 618 picked as empty. Of the 618, 12 have a listed planet or candidate after all (KOI and K2 tables). They stay and count as hosts: 872 hosts (59 per cent), 606 with nothing listed (41 per cent).

- **Why both:** a claim that we release can stand alone or beside other planets, and wrong periods come from neighbours. In the list most candidates are alone, so the hosts make this exam harder than the real work. Both parts are also reported for themselves.
- **Usable:** a light curve of TESS with more than 200 points, density and radius known. Decided by light.py before any run.
- **Converting is not reading:** light.py turns the files into ten-minute steps and counts them. It runs no search and prints no value of the light. It may run before the freeze; nothing else may.
- **Files that the archive does not give** after fetch.py has run three times are missing for both programs. They are listed here before the freeze.
- The law was learned on other stars. None of these was ever used.

## What is planted

One planet into each star's light, taken from **the list of open candidates** (experiments/bulk/pool, 27 December, copy: honest/signals_27dec.csv).

- **Rows:** TOI, CTOI and K2 signals below 8 Earth radii or without a size: 5,127. A period and a depth are needed, which leaves **4,568** (1,603 TOI, 2,317 CTOI, 648 K2).
- **Period, depth and length stay together.** Depth and period go over as they are. The length goes over relative to a transit through the middle of the star, because another star has another density. For 1,219 rows the list gives no length or no density; there the place on the star is drawn.
- **Bright rows go to bright stars.** Rows and stars are put in order of brightness, and the first goes to the first. So depth and noise belong together as in the list. Rows of stars fainter than our faintest one (12.78) are left out.
- **Weak ones are there as often as in the list, or a little more.** Played on old stars: half of the planted TOI rows have less than 25 sigma; for the open TOIs we estimate 60 per cent. Below 10 sigma it is 20 against 5 per cent (honest/like_list.txt).
- **Phase and limb darkening** are even (Kipping 2013).
- **Drawn again** if the planet would need more than 16 Earth radii, if its orbit touches the star, if no transit falls into the light, or if the period is near a listed one of the star, its half or its double. Limits as in exam 1.
- **Every light gets the planet,** and plant.py stops if one does not.

**Why one planet and one light for each star:** all stars are then independent, and the binomial test is exact. Errors of one star come together, so a second light of the same star adds little: played, the chance to pass rises from .80 to about .85 at 2 wrong in 1,000, for half as many runs again.

## Seed

A public random number that nobody can know at the freeze, and nobody can choose (honest/seed.py):

- **Source:** drand quicknet, chain 52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971. It gives a new number every 3 seconds, and every old one stays readable.
- **Which one:** the first round at or after the time of the seed, which is fixed at the freeze and at least one hour later. Round = ceil((Unix time - 1692803367) / 3) + 1.
- **Address:** `https://api.drand.sh/52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971/public/ROUND`, and the same at `https://drand.cloudflare.com`. Both must agree, and `randomness` must be the SHA-256 of `signature`.
- **Seed:** the first 8 hexadecimal digits of `randomness`, read as a whole number.
- **Order:** the hashes of FROZEN.json and of this page leave our computer before that time (private backup or the math agent). If an address does not answer, we ask again later; the number stays the same.

## Which periods count

Each settled period of C in the planted light is one of these:

| It is | When | Counts |
|---|---|---|
| Right | it matches the planted planet (rules of exam 1) | yes |
| Listed | a catalogue lists it for the star or within 84 arcsec (known.json) | no |
| The star's own | A or B held it for more likely than not in the untouched light | no, see below |
| Wrong | everything else, also half or twice the planted period | yes |

No answer (900 s of computing, 8 GB, a crash) of B means that nothing is released. Without an answer of A the last step works without it.

## The deciding test

The unit is the **star**. n = stars with at least one released period that counts. w = those with at least one wrong one. A star with one right and one wrong period is wrong.

**Passed if the chance of w or fewer among n is at most .025 when each has a chance of .01** (binomial, exact).

| Wrong stars | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Passed from this many stars on | 368 | 555 | 720 | 874 | 1,022 | 1,164 | 1,303 |

- **.025:** the first of two attempts, .05/(1 x 2). A second one would be tested at .0083 and needs new stars.
- **.01:** the promise that goes into a paper, the odds of 99 to 1 that a validation needs.
- Everything else is "not shown". One look, after all runs are there.

## Reported beside it, deciding nothing

1. **What share comes out:** planted, settled, released, and released with A agreeing, by strength and by number of transits.
2. **Are the stated chances right?** New settled periods by stated error (0.1, 1, 3, 10, 50 per cent): number, wrong as stated, really wrong with the exact 95 per cent range. For 1 to 50 per cent also the chance of so many or so few.
3. **The light as it is.** All releases in the untouched light: listed; 2, 3 or 3/2 times a listed candidate or the inverse (wrong, or the list is); in no list. The last kind may be real planets, so the share of wrong ones is given as a range. Each one is printed for a look at the pixels.
4. **Weak ones for themselves:** releases that C states with less than 10 and with less than 15 sigma: stars, stars with a wrong one, and the exact one-sided 95 per cent upper bound of that share. With 125 stars and none wrong the bound is 2.4 per cent.
5. The same test with only those releases that A settles too, and hosts and empty stars apart.
6. Number and share of wrong periods (not stars), time, memory, runs without an answer.

## What is expected (honest/size.txt)

About **870 stars** with a new released period (820 to 930).

| Really wrong in 1,000 | 0 | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|---|
| Chance to pass, 870 stars | 1.00 | .96 | .82 | .61 | .27 | .02 |
| If only 590 stars come out | 1.00 | .88 | .65 | .47 | .20 | .02 |

- More than half of the releases will be stronger than 25 sigma, as in the list. So a pass speaks for the list as a whole. For the weak ones alone it says less: about 125 releases below 10 sigma are expected.
- On the 261 old lights that A and B had answered, 304 of 511 planted planets are released, none wrong. The law had been learned from part of them, so this is no proof (honest/on_old.txt).

## What a pass does not show

- That the signal is a planet. It is about the period only.
- Anything about stars fainter than 12.78, or without two-minute light.
- Anything about periods that A or B already state wrongly in the untouched light. Point 3 above counts those as far as the lists allow.
- In the real run a period must also agree with the listed one. That is a further guard, which this exam does not use.

## How it runs

Everything that is large stays on the rented server where the pool was downloaded. Only programs and lists go there, only results come home.

```
honest/on_server.sh pool light                  # converts, as soon as the download is complete; allowed before the freeze
honest/freeze_all.py LAW.json 2026-..T..:..:00Z   # programs/C, the sums of everything that decides, the time of the seed
honest/on_server.sh pool all                    # seed, planting, runs of A and B, judge: chain.sh does one after the other
honest/on_server.sh pool status | get
```

- **chain.sh refuses** if the download is not complete, if a script, list or program differs from the freeze, if the time of the seed has not come, or if a run is missing. It goes on where it stopped.
- **5,912 runs** (1,478 stars, planted and untouched, A and B). **35 to 47 hours of computing:** B 21 to 28, A 15 to 19. The first number is from the 24 stars of the rehearsal, the second from the times of exam 1. The server's processor (AMD EPYC-Genoa) takes about as long as ours. With 8 at a time that is 5 to 6 hours.
- Both versions run on one star one after the other on the same computer. With several servers of one kind the stars are divided between them (work.py --part). The judge refuses if the processors differ or a run is missing.
- A fault of ours found before the judging is mended for both versions and written down here. After the judging nothing is mended.

## Dress rehearsal

27 December 2026, on 24 old stars (14 hosts, 10 empty), with the law of today (honest/rehearsal/result.txt). All 96 runs gave an answer. 24 planets planted, 18 settled, 16 released, all 16 right and all settled by A too; "not shown", as it must be with 16 stars. In the untouched light C releases 15 periods: 14 listed, one in no list (TOI-802.02, our own find). The rows came from an earlier cut of the list, without K2.

The scripts have 14 tests of their own (honest/test_honest.py) and the 30 of the first plan.

**On the server (a cloud server), the same evening:** the whole chain with one command on the same 24 stars, rows from the final list, seed from a past round of the beacon (honest/server_old/result.txt). 24 planted, 21 settled, 19 released, all right. The 48 answers on untouched light are the same as at home to the last digit, and so are the planets drawn. Three stars converted there from their files give the light of home to the last bit. A list changed after the freeze stopped the chain, and so did the unfinished download.

## Fingerprints

Source of the rows: honest/signals_27dec.csv 17c2d2b654216a0c... The rest is added by honest/freeze_all.py:


```
a4339ad96deaaf9a4dfc0269011d6f63b03226f26fde4ba1da5d752a6062ccc1  light.py
b6fd53c1372bc9f828c8c29194aec981ac959aec5023d68a4f02ea3725f2921e  plant.py
387d97a5ec098ba29abd6fdb0043f9d7168c17d21be5971dc4e1ffabab1deca6  score.py
f854c9012ebb7b81d43b4e184bc0ad41e42b33dd4d54596db4b22e8c5ed7d9f3  judge.py
e29b26fa5e50ab5badfec0e018fedf497a66aaf2b825a00fd24fa8723d5246e4  pack.py
79f760eedb327fe303a35540f6ae2e04f081192f2230465966d5d85eaf8edad3  work.py
860bef4d6570cc93cb8e95208d6bdebb2096662ec952116ecc119df2afe610b2  known.json
8d5e9b1b65e86014df26bb7ee0a6d460be440686bbba65d5416181ef50c59c65  picked.json
fe7733c07c12b2b5d4e909b52fe4d0212be5185298f17bfda8bceda364221459  honest/plant_rows.py
4d696710f51a7b820f94ae03c7eed4c44de6c1034e40b3d62d15ba72bf9361a7  honest/judge_honest.py
fe63a81e581a910cfc92526e78da4f974116857d82dab9917d2af95e28a4a48b  honest/seed.py
f8b63a834ce9e3c06f3324f28af322a85c5897d7061a9957ab4312da4337d847  honest/chain.sh
ba6097d19ddec359b3b21a625d33fff984bd49a7bdde99143358878bd7ca2886  honest/rows.json
abb1c36707a6e52d1122435aba06eeb162d6198153b3c6563a040513227e2b6c  honest/stars_pool.json
3326cbef565a6d8f7aaada9824db7255a591533c7e0d5c2f0d8ba45d50d3e8dd  programs/A
785e35ee38e2a09f8d075d7a56aeb880569dd88a3214e5846acf206436a39ed6  programs/B
8d6f8d1617c5970bb12c63c6d2416b3a850756a808042ed6873b854878c65408  last step
```

## Result, 28 December 2026, 09:35 (added after the judging; everything above is as it was frozen)

**PASSED.** 1,478 stars with one planted planet each. 812 stars gave a new released period, 1 of them a wrong one (TIC 460055375, 7.48498 d, 12.8 sigma, also settled by A). Chance of so few if 1 in 100 were wrong: .0026, level .025. Share of stars with a wrong one .12 %, 95 % range 0 to .68 %. Stated chances between 1 and 50 %: 18.7 wrong expected, 18 really wrong. Full text: honest/server_pool/result.txt.
