# Substance

## What an expert learns

On SIMPLE's Figure 1 task the squared loss is linear on the k-subset support, so SIMPLE's bias has a closed form that matched the measurement on 42 of 42 rows, and switching from the released code's target |N(0, I)| to the text's N(0, I) lowered SIMPLE's mean bias from 0.0574 to 0.0166 with the direction holding on 21 of 21 seeds, though the cohort missed its precision floor (half-width 0.0198 against 0.005) and the size is reported as inconclusive.

## Strongest objection

The effect follows from the closed form, so the run mostly confirms algebra, and the sign of a synthetic target says nothing about the L2X, discrete VAE or sparse regression results. The size is also loose: the 10-seed development slice understated the spread by a factor of 4.2, and the 95% interval runs from 0.0244 to 0.0640. The SoftSub and SIMPLE reversal under the code's target is a 0.0084 gap inside the 0.01 tie margin and was never tested.

## Auditor verdict

Accept, not thin. Audited on 2026-12-02 at quick depth by a reviewer who did not build the package. 16 of 16 claims trace to their evidence and appear word for word on the built site. The question is concrete: the paper's text and its released code disagree on the target. The closed form explains the direction, and a sealed 21-seed run with a separate validator and a bit-exact rerun measures it. The objection above stands and is stated on the site. Two conditions carry forward: the size stays "inconclusive" beside "supported", and C10 and C11 stay in methods and limits.
