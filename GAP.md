# Gap: SIMPLE synthetic bias and variance (Figure 1)

## Demonstrated

- Section 5.1 and Figure 1 of SIMPLE (ICLR 2023, arXiv 2210.01941v2): on a k-subset distribution with n = 10 and k = 5 (252 states), with loss ||z - b||^2 and 10,000 one-sample gradients per estimator, SIMPLE shows the lowest bias of the 5 biased estimators and low variance. SFE has the lowest bias overall (it is unbiased) but the highest variance, and IMLE has the highest bias.
- Assumptions: one n, one k and one loss, theta drawn from N(0, I), and items independent beyond the count constraint (the paper says so in the last paragraph of Related Work). The text says b ~ N(0, I), but the released code uses b = |N(0, I)|.

## Reproducible here

- Yes, fully, on a CPU. The fresh pipeline in src/ksubset.py ran the paper's 10 seeds in 7.2 s, and all 18 ten-seed means (6 estimators, 3 metrics) fall within 0.003 of the readings off Figure 1 (BASELINE_FIDELITY.md). Evidence label: actual local execution.

## Weakness

- On the k-subset support z_i^2 = z_i and sum z = k, so the squared loss is linear in z there: f(z) = k + ||b||^2 - 2 b . z. The exact gradient is therefore -2 J b, where J = Cov(z) is the Jacobian of the conditional marginals mu. The mean SIMPLE gradient is 2 J (mu - b). Its whole bias is the term 2 J mu, which comes from evaluating the loss gradient at a sampled vertex.
- J sends the all-ones vector to zero, so b enters the exact gradient only through its spread around its own mean. |N(0, 1)| has variance 1 - 2/pi (about 0.36) against 1 for N(0, 1), so the code's target gives a weaker signal against the same bias term than the text's target. The reported bias of SIMPLE therefore depends on a setting where the text and the code disagree.
- The closed form 1 - cos(-J b, J (mu - b)) matched the measured 10,000-sample bias within 0.0023 on 10 of 10 paper seeds, so this is a property of the benchmark and not of our implementation.
- The text says SIMPLE has "less bias" than all the other estimators, but SFE's bias is lower (ours: 0.006 against 0.037 over 10 seeds).
- Only n = 10, k = 5 and this one loss are tested.

## Prior work

- Not searched (quick depth). In the reading, the paper builds on I-MLE (Niepert, Minervini and Franceschi, NeurIPS 2021) for the identity treatment of dz / dmu, and on Domke (2010) for the symmetric Jacobian. Section 4 relates SIMPLE to straight-through Gumbel-Softmax. The reading did not show that the paper notes the loss is linear on the support or tests the N(0, I) target its text states.

## Outcomes

Primary endpoint D = SIMPLE bias with the code's target minus SIMPLE bias with the text's target, paired on seed (PROTOCOL.md).
- Useful: the mean of D is above 0, the 95% bootstrap interval excludes 0 and the sign-flip p-value is below 0.05. The reported bias then depends on the target distribution in the direction the closed form predicts.
- Tie: the 95% interval lies inside plus or minus 0.01. The setting difference does not matter at the paper's precision.
- Failure: the mean of D is below 0 with the interval excluding 0. The mechanism is wrong.
- Anything else is inconclusive.
