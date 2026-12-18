{
  "objective_value": 245250,
  "objective_label": "minimum expected quarterly cost in EUR",
  "decision": { "order_quantity_boxes": 1200 },
  "sense": "min",
  "model_class": "single-period stochastic inventory/newsvendor problem with emergency borrowing and a severe-season strike feasibility constraint",
  "assumptions": [
    "Boxes must be ordered in integer quantities.",
    "The purchase cost of 200 EUR per box is paid for all ordered boxes, and leftover boxes have zero salvage value.",
    "The first up to 100 boxes short can be borrowed at 350 EUR per box; any additional non-strike shortage costs 600 EUR per box via emergency distributor.",
    "No patient may go without the drug in any demand scenario, including the severe flu strike scenario, so the order must cover 1300 demand minus at most 100 borrowed boxes.",
    "Severe flu is exactly the strike scenario in which emergency distributor delivery is unavailable."
  ]
}