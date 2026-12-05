# Claims

Every sentence and number meant for the site or the email, with its evidence label and evidence pointers. claims.json holds the same list with display_values. C10 and C11 go in methods and limits only and are never a headline.

## C1

Section 5.1 of the paper says the target is b ~ N(0, I), and the released code draws b = |N(0, I)|.

- Label: authored diagnostic
- Placement: methods
- Evidence: PROTOCOL.md, SOURCES.md
- Display values: 5.1, 0

## C2

On 21 of 21 seeds, SIMPLE's bias was higher with the code's target than with the text's target.

- Label: actual local execution; separately implemented local validation; clean rerun
- Placement: primary
- Evidence: results/extension/analysis.json#/primary/seeds_with_d_positive, results/extension-validation.json#/recomputed/seeds_with_d_positive, results/rerun.json#/matched
- Display values: 21

## C3

The mean paired difference was 0.0408 (sd 0.0478, n = 21), with a 95% bootstrap interval of 0.0244 to 0.0640.

- Label: actual local execution; separately implemented local validation; clean rerun
- Placement: primary
- Evidence: results/extension/analysis.json#/primary/mean_d, results/extension/analysis.json#/primary/sd_d, results/extension/analysis.json#/primary/ci95_bootstrap, results/extension-validation.json#/recomputed/ci95_bootstrap_validator
- Display values: 0.0408, 0.0478, 21, 95, 0.0244, 0.0640

## C4

The exact two-sided sign-flip p over all 2^21 sign patterns is 9.5e-7.

- Label: separately implemented local validation
- Placement: primary
- Evidence: results/extension-validation.json#/recomputed/sign_flip_p_exact
- Display values: 2, 21, 9.5e-7

## C5

SIMPLE's mean bias over the 21 seeds was 0.0574 with the code's target and 0.0166 with the text's target.

- Label: actual local execution; clean rerun
- Placement: primary
- Evidence: results/extension/analysis.json#/figure_summary/abs/SIMPLE/bias_mean, results/extension/analysis.json#/figure_summary/normal/SIMPLE/bias_mean
- Display values: 21, 0.0574, 0.0166

## C6

The cohort missed its precision floor: the 95% half-width was 0.0198 against the planned 0.005, and about 351 seeds would be needed, so the result is reported as inconclusive.

- Label: actual local execution; separately implemented local validation
- Placement: primary
- Evidence: results/extension-validation.json#/recomputed/ci95_half_width_validator, results/extension/analysis.json#/primary/cohort_needed_for_precision_floor, PROTOCOL.md
- Display values: 95, 0.0198, 0.005, 351

## C7

The development check on 10 seeds gave an sd of 0.0115, and the 21-seed cohort gave 0.0478, 4.2 times larger.

- Label: actual local execution
- Placement: limits
- Evidence: results/devcheck/analysis.json#/primary/sd_d, results/extension/analysis.json#/primary/sd_d
- Display values: 10, 0.0115, 21, 0.0478, 4.2

## C8

A closed form for SIMPLE's bias on this loss matched the measured bias within 0.01 on 42 of 42 rows, with a largest gap of 0.0024.

- Label: authored diagnostic; actual local execution
- Placement: mechanism
- Evidence: GAP.md, results/extension/analysis.json#/mechanism_check/rows_within_tolerance, results/extension/analysis.json#/mechanism_check/max_abs_gap
- Display values: 0.01, 42, 0.0024

## C9

On the 10 seeds of the released plotting cell with the code's target, every Figure 1 value was within 0.003 of readings off the rendered figure, and orderings O1 to O6 all held.

- Label: actual local execution
- Placement: control
- Evidence: BASELINE_FIDELITY.md, results/baseline/analysis.json#/orderings/abs
- Display values: 10, 1, 0.003, 6

## C10

With the code's target on the 21-seed cohort, SoftSub's mean bias of 0.0490 was below SIMPLE's 0.0574, a gap of 0.0084 inside the 0.01 tie margin that was not tested; on the 10 seeds of the released plotting cell SIMPLE's was lower.

- Label: actual local execution; separately implemented local validation
- Placement: limits only; sensitive, never a headline
- Evidence: results/extension/analysis.json#/figure_summary/abs/SoftSub/bias_mean, results/extension/analysis.json#/figure_summary/abs/SIMPLE/bias_mean, results/extension-validation.json#/recomputed/orderings/abs, results/baseline/analysis.json#/orderings/abs
- Display values: 21, 0.0490, 0.0574, 0.0084, 0.01, 10

## C11

With the code's target on the 21-seed cohort, SoftSub's mean distance to the exact gradient was 0.2788 against SIMPLE's 0.3054.

- Label: actual local execution
- Placement: limits only; sensitive, never a headline
- Evidence: results/extension/analysis.json#/figure_summary/abs/SoftSub/distance_mean, results/extension/analysis.json#/figure_summary/abs/SIMPLE/distance_mean
- Display values: 21, 0.2788, 0.3054

## C12

Paired differences for the other five estimators, computed after the primary result was seen and reported without a decision: SoftSub 0.0089 (14 of 21 seeds above 0), IMLE 0.1652 (14 of 21), SFE -0.0067 (2 of 21), SIMPLE-F 0.1111 (16 of 21) and SIMPLE-B 0.1752 (18 of 21).

- Label: actual local execution; separately implemented local validation
- Placement: secondary
- Evidence: AMENDMENT-1.md, results/extension-secondary/paired.json#/estimators, results/extension-validation.json#/recomputed/secondary_paired
- Display values: 0.0089, 14, 21, 0, 0.1652, -0.0067, 2, 0.1111, 16, 0.1752, 18

## C13

A validator that imports nothing from the study code passed 46 of 46 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Placement: checks
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 46, 8

## C14

A clean rerun compared 1,649 fields at 1e-9 and the largest difference was 0.

- Label: clean rerun
- Placement: checks
- Evidence: results/rerun.json#/fields_compared, results/rerun.json#/max_abs_diff
- Display values: 1,649, 1e-9, 0

## C15

The study covers one n (10), one k (5) and one loss, with 10,000 one-sample gradients per estimator as in the paper.

- Label: locally frozen
- Placement: limits
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 10, 5, 10,000

## C16

Not run: a cohort of about 351 seeds, a paired test of the SoftSub and SIMPLE gap, varying k, and a loss that is not linear on the support.

- Label: unrun
- Placement: unrun
- Evidence: FINDINGS.md, IDEAS.md
- Display values: 351
