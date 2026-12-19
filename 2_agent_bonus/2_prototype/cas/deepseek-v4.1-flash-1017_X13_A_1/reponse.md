```json
{
  "objective_value": null,
  "objective_label": "no feasible minimum cost: required 608000 EUR exceeds the 600000 EUR budget",
  "decision": {},
  "sense": "min",
  "model_class": "infeasible robust ventilator procurement with a hard budget constraint",
  "assumptions": [
    "The 600000 EUR equipment budget is a hard cap and cannot be exceeded.",
    "The army lends exactly 2 ventilators only when the peak exceeds 20 patients, i.e. in the severe 21-patient winter.",
    "No other ventilators can be obtained during an epidemic.",
    "The no-patient-left-without-a-ventilator rule must hold for every possible winter scenario.",
    "Satisfying the rule requires 19 purchased ventilators because the severe winter needs 21 patients minus 2 army ventilators, but 19 ventilators cost 608000 EUR, which exceeds the budget; therefore no feasible solution exists."
  ]
}
```