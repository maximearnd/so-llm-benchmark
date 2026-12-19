{
  "objective_value": 245250,
  "objective_label": "minimum expected quarterly cost in EUR",
  "decision": { "order_quantity_boxes": 1200 },
  "sense": "min",
  "model_class": "single-period stochastic inventory model with two-tier shortage recourse, except emergency supply is unavailable in the severe-flu strike state",
  "assumptions": [
    "The severe-flu state is exactly the strike period, so emergency distributor supply is unavailable in that state.",
    "In the severe-flu/strike state, the only shortage recourse is borrowing up to 100 boxes from the university hospital using the hospital van.",
    "The no-patient-without-drug requirement is a hard constraint, so the order quantity must be at least 1300 - 100 = 1200 boxes.",
    "Boxes are ordered in integer units, and leftover boxes expire with no salvage value.",
    "In normal and flu states, emergency distributor supply remains available after borrowing up to 100 boxes, but at the optimal order quantity no shortage occurs in those states."
  ]
}