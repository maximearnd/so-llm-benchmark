{
  "objective_value": 29015,
  "decision": { "tickets_on_sale": 331 },
  "sense": "max",
  "model_class": "discrete overbooking newsvendor expected-profit model",
  "assumptions": [
    "The no-show distribution is independent of the number of tickets put on sale.",
    "All offered tickets are sold, as stated.",
    "Turned-away passengers cost 240 EUR each in total, while ticket revenue is retained.",
    "The number of tickets must be an integer.",
    "The objective is to maximize expected operating profit from ticket sales minus denied-passenger costs."
  ]
}