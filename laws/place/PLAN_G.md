# The grid of where.py was too coarse: plan of the mend, written before its effect on any other signal is seen

28 December 2026. While looking at the one wrong planet of the second test (WASP-49 b; the count stays as it is) I found a numerical fault of mine: the integral over the error of the place is summed on places 1.31" apart (FINE), but the errors learned are .15" and .56", and the place of a deep dip is known to a few tenths of an arcsecond. So the sum can jump over the place where the light is. For this star the answer changes from OTHER STAR to ON TARGET (.9988) when the places are half as far apart, and stays there at a quarter and an eighth. In learn2.py I had written that finer places are not needed; that was wrong, and not tested.

1. **The step (accuracy, not a choice):** halved from 1.3125" until, on the 59 planets that taught the method, no chance moves by more than a tenth in ln odds at the next halving. The same is asked of the coarser grid of the images (STEP, 5.25").
2. **The widths:** they were learned with the coarse sum. They are learned again on the same 59 planets, with the same script and the same choice of laws (feet 1, 2, 4, normal), with the fine sum. No signal of the two tests has a part in it.
3. **One run** over the kept images of both tests (240 + 240 that counted), once, with the frozen form on the same images beside it. Nothing is changed afterwards.
4. The mended form is proposed for use if it is wrong in at most 2 of 120 in each set of the second test, as the line was. The first test is told beside it. These stars have been seen before; that is said wherever the numbers stand. But nothing was fitted to them.

Seen on the 59 while doing step 1 (before step 3): the coarse grid had also no place on the star itself (80/1.3125 is no whole number, so it began .6" beside it). The mended grid is centred on the star. "No chance moves" is asked where it can matter, ln odds within 15 (a word needs 5): STEP 2.625" has .09 against its half, 5.25" had .54.

## Result
STEP 2.625", FINE .328" (largest change at the next halving .09 and .075). Widths: common .14", each .59", feet 1 (before .15", .56", 1; cost lower by .02, so the law was right and only the sum was wrong). result3.txt, 480 counted signals: first test P 96/0/24, N 105/3/12; second test P 107/0/13, N 108/0/12 (right/wrong/undecided of 120). No counted answer that was right became wrong or undecided. Beyond the counted 120, among the last word NPC, one more is called ON TARGET (3885.01), and 7415.01 (NEB) was so in both forms.
