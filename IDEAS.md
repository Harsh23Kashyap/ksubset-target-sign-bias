# Ideas

## Candidates

1. Target probe (chosen). Run the Figure 1 pipeline with the text's b ~ N(0, I) and the code's b = |N(0, I)| on the same seeds. The closed form in GAP.md predicts lower SIMPLE bias under the text's target. Cost: about 1 s per seed and target.
2. Vary k at n = 10 (k = 1, 2, 3, 5, 7, 9). The bias term 2 J mu and the signal -2 J b change with k, so the claim that SIMPLE has the lowest bias of the biased estimators (O1) may not hold at every k. Cost: seconds per k.
3. A loss that is not linear on the support, for example (b . z)^2. SIMPLE's bias then has a second source besides the vertex gradient, which tests whether Figure 1's ordering depends on the loss being linear there.
4. Rewrite the same loss in its support-equivalent linear form -2 b . z. SIMPLE then returns -2 J b exactly, with zero bias and zero variance. This follows from the identity, so it belongs in the write-up as a sentence and does not need a run.

## Novelty check

- Not searched (quick depth). No citing papers or later work were looked up, and no novelty is claimed.
- Closest paper met in the reading: I-MLE (Niepert, Minervini and Franceschi, "Implicit MLE: Backpropagating Through Discrete Exponential Family Distributions", NeurIPS 2021), which SIMPLE builds on. In SIMPLE itself, Section 4 is the nearest analysis (the link to straight-through Gumbel-Softmax). Neither one, as read here, tests the target distribution or notes that the loss is linear on the support.

## Chosen hypothesis

- H1. On the paper's synthetic task, SIMPLE's cosine bias is lower with the text's target b ~ N(0, I) than with the code's b = |N(0, I)|, paired on the same theta and the same normal draw.
- Mechanism: the loss is linear on the support, so the bias is set by the angle between -J b and J (mu - b). J removes the mean of b, and the text's target has a larger spread, so the signal J b grows against the fixed bias term J mu.
- Mechanism check: the closed-form bias must match the measured 10,000-sample bias within 0.01 on at least 90% of evaluation rows. If it does not, H1 is not interpreted.
- Outcomes that can be told apart: supported (D above 0), tie (D within plus or minus 0.01), failed (D below 0), as defined in GAP.md and PROTOCOL.md.
