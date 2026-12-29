"""Wilson score interval for a pass/fail proportion, and a CLI to print one.

1. Three numbers, all written as percentages
--------------------------------------------
Most of the confusion here comes from three different things sharing one unit.
Keep them apart and the rest follows.

    score      right answers on the cards you labelled   changes every run
                                                         known exactly

    real rate  right answers across every card the       never changes
               classifier will ever label                never observed

    target     the bar you want the real rate to clear   you choose it

The score is a fact about the cards in front of you. The real rate is a
property of the classifier itself — how good it is — and the score is what
that property happens to produce on one batch of cards. The classifier is the
cause; the score is the outcome.

So one classifier with one fixed rate still scores differently every run. At a
real rate of 78%, eighteen fresh cards come back with 12 right sometimes, 16
right other times, 14 most often. Nothing about the classifier changed between
those runs.

2. The situation
----------------
One document goes through the pipeline and produces 35 cards. You hand-label
18 of them, and the classifier's own labels match yours on 14. The score is
77.8%, and the natural thing to say is that the classifier is about 78% right.

3. Why the score is not the answer
----------------------------------
Because the claim you want to make is about the real rate, and the score is
only one sample of it:

  - A different 18 of the 35 would have scored differently.
  - Labelling 25 instead of 18 would have scored differently again, and more
    reliably.
  - The pipeline will not stop at these 35 cards. It keeps producing cards for
    documents nobody has written yet, and the real rate covers those too.

4. What the range is
--------------------
A list of candidates for the real rate. For 14 of 18, wilson() below returns
[55%, 91%], which says: a classifier right 55% of the time could have scored
14 of 18, so could one right 91% of the time, and so could anything in
between. Below 55% or above 91%, scoring 14 of 18 becomes too unlikely to take
seriously.

What it is not: a range of scores. 55% and 91% are not results you would ever
watch happen. Scores do vary from run to run — a classifier at 78% will score
anywhere from about 12 to 16 right on a fresh 18 — but that is a different
spread, about a rate that is standing still. The range here is ignorance about
a number that does not move at all.

5. Where the edges come from
----------------------------
"Too unlikely to take seriously" is a choice, not a law. A classifier at 50%
can produce 14 of 18; it just does so on about 1% of runs. The confidence
level is where you draw that line, and moving it moves the edges:

    95% confidence -> [55%, 91%]
    99% confidence -> [47%, 93%]

Same 14 of 18, same classifier. Demanding more confidence means entertaining
more candidates, so the range gets wider.

"95% confidence" also describes the method rather than this one range: repeat
the whole exercise many times, labelling a fresh 18 each time, and about 95 of
every 100 ranges built that way would contain the real rate. It is not a 95%
chance that this particular range is one of them.

One detail worth expecting: the range is not centred on the score. It reaches
23pp below 77.8% but only 13pp above, because a rate that close to 100% has
less room left above it than below.

6. What does not narrow it
--------------------------
Not the deck size. The standard adjustment for sampling out of a fixed pool is
a finite-population correction: the more of the pool you have seen, the less
is left unknown, so the range tightens as the sample approaches the pool size,
and at 35 of 35 it collapses to a single number with no range at all.

That fits when the pool is the whole story — when the 35 cards are all the
cards there will ever be. They are not, which is the third point in step 3. So
the correction is left out. The deck size never enters the formula: 14 of 18
gives [55%, 91%] whether the document made 35 cards or 35,000.

Not rerunning, either. The scorer compares the generated deck against the
hand-written labels, both already on disk, so every run gives the same
numbers. Checking how much a result wobbles will not help: it does not wobble.

7. What does narrow it
----------------------
Only more labels, and they buy less than you would hope. Each row is how far
the range reaches on either side of the score, in percentage points:

    18 labels   -> about +/-23pp
    100 labels  -> about +/-10pp
    400 labels  -> about +/-5pp
    1600 labels -> about +/-2.5pp

Halving the reach costs four times the labels, every time. A +/-2.5pp answer
means hand-labelling 1600 cards.

8. Using it as a gate
---------------------
A target like "80%" is a statement about the classifier, not about a batch of
cards: it says this classifier is good enough to get 80% of cards right in
general. That is its real rate. So the target is compared against the range of
candidate rates, never against the score.

Use whichever end of the range makes the system look worse — a claim that only
holds at the flattering end is not supported.

    higher-is-better (accuracy, recall, coverage)  -> check the lower bound
    lower-is-better  (error rate, hallucination)   -> check the upper bound

Worked through: to claim "at least 80%", check 55%, which does not clear it.
The other direction, an error rate of 2/50 = 4% with the range [1%, 13.5%]:
to claim "under 5%", check 13.5%, which does not clear it either.

Note what the first one does not say. 80% sits inside [55%, 91%], so 80% is
one of the candidates — these 18 labels cannot tell whether the classifier is
above the target or below it. That is why the CLI prints CANNOT CLAIM rather
than FAIL. A failure would be a range that sits entirely below 80%.

That leaves two honest ways to clear a gate: label enough cards for the range
to settle the question, which is the bill in step 7, or set a target far
enough from the score that the current range already clears it.

9. Why Wilson, not the textbook normal ("Wald") interval
--------------------------------------------------------
Wald is symmetric around the score, so at small n it can reach past 0% or
100%, and at 0/n or n/n it has no width at all.

Usage. The two arguments are k, how many were correct, and n, how many were
labelled:

    python -m eval.interval 14 18
        prints the percentage and its range, "14/18 = 77.8%  95% CI [55%, 91%]"

    python -m eval.interval 14 18 --target 80
        the same line, plus PASS or CANNOT CLAIM against an 80% target, and
        exit code 1 when the gating bound does not clear it

Add --direction lower for a metric where lower is better, which gates on the
upper bound instead.
"""

from __future__ import annotations

import argparse
import math
import sys

# Two-sided 95%: about two standard errors each way, which covers 95% of a
# normal distribution.
Z_95 = 1.959963985


def wilson(k: int, n: int, z: float = Z_95) -> tuple[float, float, float]:
    """Return (point estimate, lower bound, upper bound) as fractions 0..1."""
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= k <= n:
        raise ValueError(f"k={k} out of range for n={n}")

    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return p, max(0.0, centre - half), min(1.0, centre + half)


def half_width_for(n: int, p: float = 0.5, z: float = Z_95) -> float:
    """Return the approximate half-width of the interval at a given n.

    Used to choose how many labels to collect. Defaults to p=0.5, which is the
    widest case because p(1-p) peaks there.
    """
    return z * math.sqrt(p * (1 - p) / n)


def main(argv: list[str] | None = None) -> int:
    """Print the interval for k of n, and compare it to a target if given.

    Exit code is 1 when a target is given and the gating bound does not clear
    it, so this can be used as a check in a pipeline.
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("k", type=int, help="number correct")
    ap.add_argument("n", type=int, help="number labelled")
    ap.add_argument(
        "--target",
        type=float,
        default=None,
        help="target percent; exit 1 unless the gating bound clears it",
    )
    ap.add_argument(
        "--direction",
        choices=("higher", "lower"),
        default="higher",
        help="higher-is-better gates on the lower bound (default); "
        "lower-is-better gates on the upper bound",
    )
    args = ap.parse_args(argv)

    p, lo, hi = wilson(args.k, args.n)
    print(f"{args.k}/{args.n} = {p * 100:.1f}%   95% CI [{lo * 100:.0f}%, {hi * 100:.0f}%]")

    if args.target is None:
        return 0

    t = args.target / 100
    if args.direction == "higher":
        ok, bound, name, rel = lo >= t, lo, "lower", ">="
    else:
        ok, bound, name, rel = hi <= t, hi, "upper", "<="

    # "CANNOT CLAIM" rather than "FAIL": the target being inside the interval
    # means this n cannot tell pass from fail, which is not the same as the
    # system missing the target.
    verdict = "PASS" if ok else "CANNOT CLAIM"
    print(
        f"target {args.target:.0f}%  |  {name} bound {bound * 100:.0f}% "
        f"{rel if ok else '!' + rel} {args.target:.0f}%  ->  {verdict}"
    )
    if not ok:
        print(
            f"  note: the target sits inside [{lo * 100:.0f}%, {hi * 100:.0f}%], "
            f"so n={args.n} cannot distinguish pass from fail here.\n"
            f"  Halving the interval needs about 4x the labels."
        )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
