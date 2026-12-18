Correction: the first answer missed that severe flu quarters are exactly the strike quarters, so the emergency distributor is unavailable in the severe-flu state. Therefore, with only up to 100 boxes borrowable from the university hospital, the order must satisfy the severe-flu demand using stock plus at most 100 borrowed boxes:

\[
Q+100 \ge 1300 \quad\Rightarrow\quad Q\ge 1200.
\]

For \(Q=1200\), normal demand 800 and flu demand 1100 are fully covered by stock. In severe flu, demand is 1300, so 100 boxes are borrowed at 350 EUR/box.

\[
\text{Expected cost}=200(1200)+0.15(100)(350)
=240000+5250=245250.
\]

Ordering more than 1200 only increases cost because it saves at most 350 EUR per extra box in the severe state, weighted by only 0.15, i.e. 52.5 EUR expected savings per additional box, which is less than the 200 EUR purchase cost.

```json
{
  "objective_value": 245250,
  "objective_label": "expected quarterly cost in EUR",
  "decision": { "order_quantity_boxes": 1200 },
  "sense": "min",
  "model_class": "single-period stochastic inventory model with emergency supplier unavailable in the severe-demand state",
  "assumptions": [
    "Orders and borrowed quantities are integer numbers of boxes.",
    "The quarterly order is placed before demand is realized.",
    "In severe flu quarters, the emergency distributor cannot deliver at all, but the hospital van can still collect up to 100 borrowed boxes.",
    "Leftover boxes expire with zero salvage value and no additional disposal cost.",
    "The no-patient-without-drug requirement is a hard constraint.",
    "Any shortage beyond stock plus the 100-box borrowing limit must be avoided by ordering enough stock, since emergency supply is unavailable in severe flu quarters."
  ]
}
```