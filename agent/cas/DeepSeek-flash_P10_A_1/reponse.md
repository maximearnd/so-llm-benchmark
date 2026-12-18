Using the uniform-proportional inspection model, the optimal allocation is to inspect all 70 km in the city centre and all 50 km in the industrial zone, and not inspect the residential outskirts. This spends €312,000, leaving €108,000 unspent. The resulting mean annual cost is €610,650; the weighted mean–upper-semideviation objective is €779,062.50.

```json
{
  "objective_value": 779062.5,
  "decision": {
    "city_centre_km_inspected": 70,
    "industrial_zone_km_inspected": 50,
    "residential_outskirts_km_inspected": 0,
    "city_centre_spend_EUR": 217000,
    "industrial_zone_spend_EUR": 95000,
    "residential_outskirts_spend_EUR": 0
  },
  "sense": "min",
  "model_class": "Two-stage stochastic linear programming with mean-upper-semideviation risk",
  "assumptions": [
    "Failures are uniformly distributed within each zone, so inspecting a fraction of a zone detects that same expected fraction of failures.",
    "The annual budget of EUR 420,000 is an upper limit; unspent inspection budget is allowed.",
    "Emergency failure cost replaces planned repair cost when a failure is not detected; detection reduces the cost by emergency cost minus EUR 11,000 planned repair cost.",
    "The board's risk penalty is three times the expected positive excess of annual cost above its mean.",
    "Objective value is reported in EUR and inspection decision variables are in kilometres."
  ]
}
```