"""Where every rule of the verdict comes from. A rule without a published source for the telescope at hand is shown and never decides: a referee would not accept it, and neither do we.

The owner's order of 25 December 2026: no arbitrary limits, every rule linked to its source, TESS and Kepler and K2 never mixed.

A new rule: read the passage in the paper itself, add the paper to more.bib, and add an entry here. tests/test_rulebook.py refuses a verdict with a rule that has no entry.

If sources disagree, `choose` picks one, by weights that were fixed before any star was looked at, and never star by star. In this order:
  1. made for this telescope. A source for another one is not weighed at all
  2. says how such a signal is validated, before one that says how a search sorts its finds
  3. read by referees, before a preprint
  4. the project of the telescope, or the author of the method
  5. newer
  6. looser, if everything else is the same: a rule stricter than what journals accept keeps real planets out and proves nothing
What was not chosen stays in the entry with its limit, so that a referee sees the choice."""

ORDER = ("validation", "refereed", "authority", "year", "looser")


def entry(paper, place, says, limit=None, year=0, validation=False, refereed=True, authority=False, looser=0, ours=""):
    """ours: what our program does differently from the words of the paper."""
    return dict(paper=paper, place=place, says=says, limit=limit, year=year, validation=validation, refereed=refereed, authority=authority, looser=looser, ours=ours)


COLLIER = dict(year=2026, validation=True, authority=True)    # Giacalone, who made the method, is one of the authors
GIACALONE = dict(year=2021, validation=True, authority=True)
KUNIMOTO = dict(year=2025)
THOMPSON = dict(year=2018, authority=True)
ZINK = dict(year=2021)    # the uniform sample of K2
CHRISTIANSEN = dict(year=2022, validation=True)    # 60 planets of K2 validated
MAYO = dict(year=2018, validation=True)    # 149 planets of K2 validated
ODDS = [entry("Giacalone2021", "section 4", "a planet is validated below an FPP of 0.015", .015, **GIACALONE), entry("Collier2026", "section 4.7", "the same limit, of the mean of 20 runs", .015, **COLLIER)]
NEAR = [entry("Giacalone2021", "section 4.1", "and below an NFPP of 0.001", .001, **GIACALONE), entry("Collier2026", "section 4.7", "the same limit", .001, **COLLIER)]

# What the odds of another cause do not ask: is this period the right one? Burke et al. hold a separate false-alarm chance against the 99 per cent convention by itself; our period exams plant planets and measure wrong periods, not instrumental noise (which for Kepler is tested separately by "the dip is not instrumental noise").
PERIOD = entry("Burke2019", "section 7", "by convention a planet is confirmed if that is favoured at the 99 per cent level, held separately from astrophysical false-positive odds", .01, year=2019, validation=True, authority=True,
               ours="tested here only for wrong periods on planted planets, with the period settled; instrumental noise that mimics a planet is not measured by the period exams and is tested separately for Kepler by 'the dip is not instrumental noise'")

# (how the rule begins in verdict.py, {telescope: its sources}). An empty list: nobody is known who asks for it, so it is only shown.
PIXEL_SURE = 10.    # 2 ln B, "very strong" in Kass and Raftery (1995): 1 in 149
# Additional diagnostics for the existing companion rule. Limits are strict.
RUWE = 1.4  # RAVEN, Hadjigeorghiou et al. 2026 §2.7.2 (DR3). Existing policy also on DR4.
APOGEE_SCATTER = (1., 10.)  # SDSS DR17, Using APOGEE radial velocities, eclipsing binary example
LK_MRS = 3.  # Qin et al. 2025 §4.3 and Table 6, standard deviation / mean uncertainty
RAVE_SNR = 20.  # Birko et al. §2, average SPARV signal-to-noise
RAVE_PLOG = 6.  # Birko et al. 2019 §§2–4 Table 1, least restrictive on the star

RULES = [
    ("mean transit depth over median is at most", {
        "TESS": [entry("Kunimoto2025", "section 3.6", "fail for depth mean-to-median ratio above 1.5", 1.5,
                       ours="single depths fitted with the joint shape in place of boxes, before downweighting", **KUNIMOTO)]}),
    ("at least three transits were seen", {
        "TESS": [entry("Kunimoto2025", "section 3.13", "at least three transits are left after the bad ones are thrown out", 3, **KUNIMOTO),
                 entry("Collier2026", "section 4.7", "fewer than three transits are left out if their depths do not agree", 2, **COLLIER, ours="read the other way round: two that agree are enough if no other period fits or the odds hold for all that do, as Mantovan et al. (2022, appendix B) ask for each period of TOI-4361.01; they call it vetted then, and not validated")],
        "Kepler": [entry("Thompson2018", "appendix A.3.7", "at least three valid transits, and one is valid if 75 per cent of the points of two transit lengths are there (A.3.7.1)", 3, **THOMPSON, ours="a transit counts if at least half of it was watched, as in our exam with planted planets")],
        "K2": [entry("Zink2021", "section 3.3", "a period at which three transits can be seen", 3, **ZINK)]}),
    ("the signal is at least", {
        "TESS": [entry("Collier2026", "section 4.1", "a formal strength of 7", 7., **COLLIER), entry("Kunimoto2025", "section 3.1", "a strength of 6.2 with the red noise in it", 6.2, **KUNIMOTO)],
        "Kepler": [entry("Thompson2018", "appendix A.3.7", "a strength of 7.1", 7.1, **THOMPSON)],
        "K2": [entry("Zink2021", "section 3.3", "a strength of 8.68; the authors write themselves that they chose it to have fewer signals to look at", 8.68, **ZINK), entry("Mayo2018", "section 2", "signals above 9 were looked at", 9., **dict(MAYO, validation=False))]}),
    ("there is a dip wherever one should be", {}),
    ("odd and even transits are equally deep", {
        "TESS": [entry("Collier2026", "section 4.2.1", "out above 3 sigma, if the formal and the red noise both say so; 10 sigma where the second needs more than three transits on each side", 3., **COLLIER, ours="our first measurement has the measured noise in it, and the second is the scatter of the single depths")],
        "Kepler": [entry("Rowe2014", "section 5.5", "above 3 sigma the transits were looked at, to be sure that the effect is real", 3., year=2014, validation=True, authority=True), entry("Thompson2018", "appendix A.4.1.4", "the difference over its error, equation A16: 1.1 with the scatter of the points, 11.2 or 19.8 with the whole transit", 11.2, **THOMPSON)],
        "K2": [entry("Zink2021", "section 3.4.5", "a false positive if odd and even depths differ by more than 5 sigma", 5., **ZINK)]}),
    ("the times of odd and even transits fit one period", {}),    # see SHOWN
    ("no second eclipse", {
        "TESS": [entry("Collier2026", "section 4.2.2", "out if deeper than a tenth of the transit and above 3 sigma", 3., **COLLIER)],
        "Kepler": [entry("Thompson2018", "appendix A.4.1.2", "a second event that is significant and unique", None, **THOMPSON)],
        "K2": [entry("Zink2021", "section 3.4.7", "out if significant, unless it is below a tenth of the transit or the impact parameter is below 0.8", .1, **ZINK)]}),
    ("no waves beside the dip", {t: [entry("Thompson2018", "appendix A.3.1 and A.3.4", "quasi-sinusoidal waves beside the transit (LPP and Model-Shift) are flagged for review", None, **THOMPSON, ours="one-sided permutation test of within-wing lag-1 serial correlation of folded out-of-transit bins (fixed seed 145, p < 0.00135 = 3 sigma); asks for a look (TO BE EXPLAINED), never kills")] for t in ("TESS", "Kepler", "K2")}),
    ("no neighbour can be the source", {t: NEAR for t in ("TESS", "Kepler", "K2")}),
    # Rowe et al. (2014) for Kepler and Christiansen et al. (2022) for K2 ask for a measured place, those who made the method do not: the looser one is taken (owner, 28 December 2026). Only a star that the pixels name instead stops it
    ("the lost light comes from the star", {t: NEAR for t in ("TESS", "Kepler", "K2")}),
    ("the length of the transit fits this star", {}),
    ("the chance of another cause is below", {t: ODDS for t in ("TESS", "Kepler", "K2")}),
    ("no other period", {t: [PERIOD] for t in ("TESS", "Kepler", "K2")}),
    ("the dip is not instrumental noise", {
        "Kepler": [entry("Burke2019", "sections 3 and 7", "by convention a planet is confirmed if that is favoured at the 99 per cent level against systematic false alarms of the Kepler light, measured from the DR25 inverted and scrambled kernel density ratio in transit count and MES (P > 12 d, fewer than 100 transits, MES < 15)", .01, year=2019, validation=True, authority=True)]}),
    ("that is sure, also at the upper end", {t: [entry("Collier2026", "section 4.7", "the mean of 20 runs is held against the limit", None, **COLLIER)] for t in ("TESS", "Kepler", "K2")}),
    ("the part of known neighbours is below", {t: NEAR for t in ("TESS", "Kepler", "K2")}),
    ("the odds were worked out in full", {t: [entry("Collier2026", "section 4.7", "20 runs", 20, **COLLIER)] for t in ("TESS", "Kepler", "K2")}),
    ("the data are fast enough for the method", {
        "TESS": [entry("Giacalone2021", "section 4.2", "with 30-minute TESS data no region was found where planets can be confidently validated", 600., **GIACALONE,
                       ours="10-minute (600 s) and faster TESS light is allowed (Collier et al. 2026 section 3.1 falls back to TESS-SPOC FFI light when 2-minute data are absent; Hadjigeorghiou et al. 2026 section 2.1 and Lafarga et al. 2026 section 2 validate on TESS-SPOC FFIs up to sector 55, including 10-minute sectors 28-55; Mireles et al. 2023 is not cited here because TOI-4600 also had 2-minute light in sectors 40-41 and 47-49); 30-minute TESS light is held out")],
        "Kepler": [entry("Rowe2014", "section 2", "planets validated from 29.4-minute Kepler long-cadence light curves", 1800., year=2014, validation=True, authority=True)],
        "K2": [entry("delSer2022", "sections 2 and 4", "six planets validated with TRICERATOPS from 30-minute K2 light curves", 1800., year=2022, validation=True)]}),
    ("it is smaller than", {t: [entry("Giacalone2021", "on planets above 8 Earth radii", "brown dwarfs and small stars have the same size, so the odds alone do not hold there", 8., **GIACALONE),
                                entry("Kunimoto2025", "section 7.2", "the same limit, after Giacalone et al.", 8., **KUNIMOTO),
                                entry("Mayo2018", "section 5", "above it only if speeds of the star rule out a pair of stars", 8., **dict(MAYO, validation=False)), entry("Mireles2023", "section 3.3", "a planet of 9.4 Earth radii validated with a 3-sigma circular upper mass limit of 9.27 Jupiter masses from speeds", None, year=2023),
                                entry("Christiansen2025", "section 2.1.1", "up to 30 Jupiter masses the archive calls it a planet", 30., year=2025, authority=True, ours="3-sigma circular upper mass limit from Gaia DR4 speeds at star mass +1 sigma below 30 Jupiter masses, AND combined FPP below 0.015 with our open-list prior (15:4:65) and host star mass error integrated over")] for t in ("TESS", "Kepler", "K2")}),
    ("the star shows no sign of a companion", {t: [entry("Collier2026", "section 4.7", "RUWE of at most 1.4", RUWE, **COLLIER, ours="above it, or with any other sign, the odds have to hold with a companion taken for certain, as RAVEN takes it"), entry("Hadjigeorghiou2026", "section 2.7.2", "the fraction of double stars is set to 1 for a RUWE above 1.4, and the star is not left out", RUWE, year=2026, validation=True, looser=1)] for t in ("TESS", "Kepler", "K2")}),
    ("a sharp image shows no companion", {t: [entry("Collier2026", "section 4.7", "no listed companion that is not a star of the field within 1.5 arcsec", 1.5, **COLLIER)] for t in ("TESS", "Kepler", "K2")}),
    ("no observation contradicts it", {t: [] for t in ("TESS", "Kepler", "K2")}),
    ("nobody has shown that it is a false alarm", {t: [] for t in ("TESS", "Kepler", "K2")}),
    ("others' refereed odds", {t: [] for t in ("TESS", "Kepler", "K2")}),
    ("the search for earlier work was complete", {t: [] for t in ("TESS", "Kepler", "K2")}),
    ("every archive that was asked", {t: [] for t in ("TESS", "Kepler", "K2")}),
    ("image requests for this star are settled", {}),
    ("our answer explains all the light", {t: [] for t in ("TESS", "Kepler", "K2")})]

# How many times less often the signals of a star with several are false. Each telescope has its own, for it depends on how crowded its fields and how large its pixels are.
# EPIC 212422536.02 of K2 was judged with the 54 of TESS until 25 December 2026. For its campaign it is 11.9.
K2_CAMPAIGNS = {1: 25.9251, 2: 8.1286, 3: 15.9445, 4: 13.1029, 5: 9.0566, 6: 11.8727, 7: 5.5419, 8: 13.6017, 10: 35.6843, 12: 70.3960, 13: 21.1136, 14: 67.4368, 15: 44.0871, 16: 13.9069, 18: 50.3128}


def family_factor(names, small, signals):
    """(factor or None, its source). small: this signal and a sound partner are below 6 Earth radii. signals: how many the star has, with this one. With several telescopes the smallest factor counts."""
    out = []
    for tel in str(telescope(names)).split("+"):
        if tel == "TESS":
            out.append((54. if small else 20., entry("Guerrero2021", "section on systems with several candidates", "20 for all signals, 54 below 6 Earth radii", **dict(year=2021, authority=True, validation=True))))
        elif tel == "Kepler":
            out.append((50. if signals > 2 else 25., entry("Lissauer2012", "section 4", "25 for two signals, 50 for three and more", year=2012, authority=True, validation=True)))
        elif tel == "K2":
            here = [K2_CAMPAIGNS.get(int("".join(ch for ch in n.split("C")[-1] if ch.isdigit()) or 0)) for n in names if n.upper().startswith("K2")]
            out.append((min(here) if here and all(here) else None, entry("Christiansen2022", "table 3", "a factor for each campaign", **CHRISTIANSEN)))
        else:
            out.append((None, None))
    return (None, None) if any(f is None for f, _ in out) else min(out, key=lambda x: x[0])


# These ask whether our own work is finished and honest. They hold no limit that somebody could have invented: a contradiction, a rejection by others or a silent archive has to be cleared up before anything is said.
DILIGENCE = ("our answer explains all the light", "no observation contradicts it", "nobody has shown that it is a false alarm", "others' refereed odds", "the search for earlier work was complete", "every archive that was asked", "the odds were worked out in full")
# Without a source for one of these nothing can be validated with this telescope.
CORE = ("at least three transits were seen", "the signal is at least", "the chance of another cause is below", "the part of known neighbours is below", "it is smaller than")


# Asked and shown, with the reason why it does not decide although somebody published the idea.
SHOWN = {"the times of odd and even transits fit one period": "Twicken et al. (2018, section 3.3) ask this for Kepler, but take the length of a transit as the error, which only a shift of hours can miss. With the errors of the times it is much sharper than anything published, and a planet near twice the period can make such a shift too. So it is shown, and a person looks"}


def choose(sources):
    """The one that decides, and the others. The weights are compared one after the other, in the order of ORDER."""
    best = sorted(sources, key=lambda s: tuple(s[k] for k in ORDER), reverse=True)
    return (best[0], best[1:]) if best else (None, [])


def telescope(names):
    """TESS, Kepler or K2, from the names of the light curves. If several saw the star, all of them, joined by a plus: then every rule has to have a source for each."""
    kinds = {k for n in names for k, sign in (("TESS", "TESS"), ("K2", "K2"), ("Kepler", "KEPLER")) if str(n).upper().startswith(sign)}
    return "+".join(sorted(kinds)) or None


def source_of(rule, tel):
    """(does it decide, the source, the others, a word if something is missing)"""
    head, by = next(((h, b) for h, b in RULES if rule.startswith(h)), (None, None))
    if head is None:
        raise ValueError(f"the rule '{rule}' has no entry in rulebook.py")
    if head == "image requests for this star are settled":
        return True, dict(paper=None, place=None, says="image permissions"), [], ""
    if head in DILIGENCE:
        return True, dict(paper=None, place=None, says="a duty of whoever publishes, without a limit"), [], ""
    if head in SHOWN:
        return False, None, [], SHOWN[head]
    if not by:
        return False, None, [], "no published source asks for this, so it is shown and does not decide"
    each = {t: choose(by.get(t) or []) for t in str(tel).split("+")}
    lacking = [t for t, (best, _) in each.items() if best is None]
    if lacking:
        return False, None, [], f"no published source for {' and '.join(lacking) if tel else 'an unknown telescope'} is known here, so it is shown and does not decide"
    if len(each) == 1:
        return True, *each[tel], ""
    return True, dict(next(iter(each.values()))[0], each={t: b for t, (b, _) in each.items()}), [s for _, r in each.values() for s in r], ""
