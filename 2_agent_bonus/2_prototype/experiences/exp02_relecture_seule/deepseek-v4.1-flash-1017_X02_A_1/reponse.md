{
  "objective_value": 330177.5,
  "objective_label": "maximum expected seasonal margin (EUR)",
  "decision": {
    "cannons_rented_in_november": 6,
    "instructors_hired_at_end_december_if_good_snow": 12,
    "instructors_hired_at_end_december_if_poor_snow": 5
  },
  "sense": "max",
  "model_class": "finite-scenario stochastic optimization with conditional recourse",
  "assumptions": [
    "The 40 recorded winters are used as the empirical probability distribution for December snow and busy/quiet demand.",
    "Cannon attendance-recovery percentages add to the all-pistes-open attendance factor, using cannons in the listed descending order.",
    "Instructors are integer units, cost is paid regardless of unused capacity, and each permanent or agency instructor has a capacity of 600 lessons.",
    "Busy/quiet demand is independent of the cannon decision except through the reduced attendance factor in poor-snow winters.",
    "Agency instructors can be hired after busy/quiet is revealed and have the same 600-lesson capacity as permanent instructors."
  ]
}