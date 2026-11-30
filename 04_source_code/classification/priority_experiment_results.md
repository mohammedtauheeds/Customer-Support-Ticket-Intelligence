# Priority Classification - Experiment Results

## 1. Objective
Investigate the low performance of the ticket priority classification model
and determine whether inconsistent priority labels in the dataset contribute
to the problem.

---

## 2. Baseline Model

Model: TF-IDF + Logistic Regression

Dataset: Original cleaned ticket dataset

| Metric | Result |
|---|---:|
| Dataset Size | 10,815 |
| Accuracy | 49.25% |
| Macro F1 | 0.50 |
| High Priority Precision | 0.45 |
| High Priority Recall | 0.59 |
| High Priority F1 | 0.51 |

---

## 3. Data Quality Investigation

Identical ticket bodies were grouped and checked for conflicting priority labels.

| Metric | Result |
|---|---:|
| Conflicting ticket body groups | 309 |
| Rows affected | 2,570 |
| Percentage affected | 23.76% |

This investigation identified potential inconsistencies in priority labels.
Identical ticket bodies may have different priority labels.

---

## 4. Clean Dataset Experiment

Ticket bodies associated with conflicting priority labels were excluded
from the experimental dataset.

| Metric | Result |
|---|---:|
| Original dataset | 10,815 |
| Clean experimental dataset | 8,159 |
| Removed rows | 2,656 |
| Training samples | 6,527 |
| Testing samples | 1,632 |

### Model Performance

| Metric | Result |
|---|---:|
| Accuracy | 48.59% |
| Macro Precision | 0.49 |
| Macro Recall | 0.51 |
| Macro F1 | 0.49 |
| Weighted F1 | 0.48 |

### Class-wise Performance

| Priority | Precision | Recall | F1-score |
|---|---:|---:|---:|
| High | 0.43 | 0.58 | 0.50 |
| Low | 0.48 | 0.55 | 0.51 |
| Medium | 0.55 | 0.39 | 0.46 |

---

## 5. Comparison

| Metric | Baseline | Clean Experiment |
|---|---:|---:|
| Dataset Size | 10,815 | 8,159 |
| Accuracy | 49.25% | 48.59% |
| Macro F1 | 0.50 | 0.49 |
| High Recall | 59% | 58% |
| High F1 | 0.51 | 0.50 |

Removing conflicting ticket-body groups did not improve priority classification
performance.

---

## 6. Conclusion

Priority classification remains a challenging task.

The investigation found potential label inconsistencies, but removing
conflicting ticket-body groups did not meaningfully improve the model.

Other possible contributing factors include:

- Ambiguous ticket descriptions
- Inconsistent priority assignment
- Missing contextual information
- Priority depending on factors beyond ticket text

The priority model is considered experimental and requires further improvement
and validation before production use.

---

## 7. Limitations

- Dataset labels may contain inconsistencies.
- Identical bodies do not necessarily represent identical circumstances.
- Removing conflicting groups reduces the training dataset.
- Priority may depend on customer impact, service outage scale, business
  context, and operational factors not captured in the ticket text.
- Experimental results should not be interpreted as proof that every
  conflicting label is incorrect.