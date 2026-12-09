# Phase 4 — Statistical Validation

## Objective

Phase 3 identified a pronounced pattern in adjacent **Resolved → Closed** event timestamps. Phase 4 tests whether that pattern differs across recorded product and impact categories, while reducing repeated observations from the same incident.

## Unit of analysis

The source event log contains 5,704 adjacent Resolved → Closed pairs across 5,574 cases. To avoid treating every pair as an independent incident, the statistical dataset contains **one row per case**: the median gap for that case. There are 5,455 cases with one pair, 108 with two pairs, and 11 with three pairs. Product and impact were constant within each case in the analyzed data.

The binary outcome is whether the case-level median gap is at least 144 hours (six days). This is an analytical threshold, not a validated SLA threshold. The measured quantity remains an inter-event timestamp difference; it is not confirmed waiting time, active handling time, or proof of delayed service.

## Group comparisons

Kruskal–Wallis tests were used because the gap distribution is highly skewed and the analysis does not assume normally distributed gaps.

| Grouping | Groups compared | N | H statistic | p-value | Epsilon-squared |
|---|---:|---:|---:|---:|---:|
| Impact (Low, Medium, High) | 3 | 5,571 | 62.55 | 2.62 × 10⁻¹⁴ | 0.0109 |
| Product (12 most frequent codes + pooled Other) | 13 | 5,574 | 459.93 | 7.35 × 10⁻⁹¹ | 0.0805 |

The impact association is statistically detectable but has a small effect-size estimate. Product-group differences are more pronounced in this dataset. These are unadjusted group comparisons; they do not identify mechanisms or establish causality.

The three Major-impact cases were excluded from the impact comparison because the group is too small for a meaningful standalone comparison.

## Exploratory adjusted logistic model

A binomial logistic regression was fitted at the case level. The outcome was a median gap of at least six days. Predictors were product group (top 12 codes plus pooled Other) and impact. HC3 robust standard errors were used. Three Major-impact cases were excluded because the group had only three observations.

**Reference categories:** Other products and Low impact. The following are adjusted odds ratios from the case-level model.

| Predictor | Adjusted odds ratio | 95% CI | p-value |
|---|---:|---:|---:|
| PROD235 | 0.11 | 0.06–0.19 | 5.06 × 10⁻¹⁴ |
| PROD236 | 0.40 | 0.26–0.64 | 0.000119 |
| PROD253 | 0.69 | 0.51–0.93 | 0.0141 |
| PROD267 | 0.90 | 0.59–1.35 | 0.599 |
| PROD383 | 36.67 | 11.69–115.01 | 6.58 × 10⁻¹⁰ |
| PROD424 | 0.38 | 0.32–0.46 | 1.49 × 10⁻²⁴ |
| PROD455 | 2.57 | 1.41–4.69 | 0.00212 |
| PROD494 | 0.40 | 0.26–0.62 | 3.07 × 10⁻⁵ |
| PROD542 | 1.00 | 0.61–1.64 | 0.984 |
| PROD607 | 36.62 | 5.08–264.06 | 0.000355 |
| PROD660 | 23.69 | 10.50–53.44 | 2.46 × 10⁻¹⁴ |
| PROD698 | 0.55 | 0.39–0.80 | 0.00145 |
| High impact | 2.42 | 1.71–3.43 | 6.7 × 10⁻⁷ |
| Medium impact | 0.96 | 0.84–1.09 | 0.512 |

Odds ratios above one indicate higher adjusted odds of the defined six-day gap outcome relative to the reference category; below one indicate lower adjusted odds. These are associations within this historical event log, not causal effects or predictions of future incident performance.

## Interpretation and limitations

1. **Product codes are opaque identifiers.** The source data does not provide product descriptions, so the model cannot explain why a code differs.
2. **Post-selection risk:** the 12 product codes were selected by frequency after exploratory inspection. The reported p-values do not correct for that selection process.
3. **Potential confounding:** calendar period, process policy, organizational routing, incident complexity, and other unobserved factors are not fully controlled.
4. **Timestamp semantics:** a near-weekly gap pattern may reflect a logging or closure convention rather than a true operational wait. The source-system rule needs validation.
5. **Outcome definition:** six days is an exploratory cut-off, not a documented SLA.
6. **No causal claim:** neither the group tests nor the regression establishes that product or impact causes a longer gap.
7. **Historical scope:** the analysis describes the supplied 2010–2012 event log and should not be generalized to current operations without external validation.

## Conclusion

The case-level analysis confirms that Resolved → Closed timestamp gaps vary across product categories, while impact has a smaller but detectable association. The next research step should validate the event semantics with source documentation and investigate calendar/time effects before building any risk prediction model.

## Reproducibility

The implementation is in `orbit/analytics/statistics.py`; unit tests are in `tests/test_statistics.py`. The dashboard exposes the case-level dataset, non-parametric comparisons, and an exploratory adjusted model when the required columns are available.
