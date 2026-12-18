```json
{
  "objective_value": 5436.3545645463,
  "decision": { "shuttles": 10 },
  "sense": "min",
  "model_class": "chance-constrained stochastic integer programming",
  "assumptions": [
    "Each shuttle provides 88 passenger spaces in the evening peak (22 passengers per rotation x 4 rotations).",
    "Flight on-time events are independent with probability 0.7.",
    "Passengers on late flights require no evening-peak shuttle capacity.",
    "If demand exceeds shuttle capacity, all excess passengers are transported by taxi at 26 EUR each.",
    "The objective is to minimize expected total cost (shuttle charter cost plus expected taxi reimbursement) subject to the 95% no-taxi chance constraint."
  ]
}
```